"""
How a 3.0 account keeps its Secret Key on this device.

The Secret Key is typed once per device, from the Emergency Kit, and kept
here afterwards, so unlocking needs only the master password (as in
1Password). It is never stored in the clear:

* **Windows -- DPAPI** (``CryptProtectData``), tied to the Windows user. A
  copy of the account folder taken to another PC, or opened by another
  Windows user, cannot read it back; that device asks for the Emergency Kit
  once and stores the key its own way.
* **Linux with a login keyring -- master password AND device key**: Argon2id
  of the password, then HKDF together with 32 random bytes that only this
  computer's login keyring holds (device_key), then AES-GCM. A copy of the
  account folder gives no way to test a guessed password: the device key is
  not in it. The record names the key by a short hash (``key``), so a lost
  or changed keyring item is told apart from a wrong password.
* **Anywhere else -- under the master password**: Argon2id with its own salt,
  then AES-GCM. Used when no keyring can be used (no desktop, no daemon, the
  unlock prompt dismissed). A stolen account folder is then as strong as the
  master password (and Argon2id), never weaker -- the Secret Key's extra 128
  bits protect what is on the *server*. The next unlock that finds an open
  keyring turns it into the scheme above (accounts._upgrade_secret).

A record is a small dict stored in ``account.json``; ``scheme`` says which
of the three it is, so a file written on one OS (or by a newer version) is
recognised, and refused cleanly, on the other. ``v`` says how the record is
bound to its account: 2 is the current way; a record without it was written
by SecretSpace 3, under the project's old name (legacy_names), and is read
so the account can be converted -- ``protect`` only ever writes the current
one.
"""

import os
import sys
import unicodedata

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

import account_crypto
import device_key
import legacy_names
from account_crypto import CryptoError, _b64, _unb64

SCHEME_DPAPI = "dpapi"
SCHEME_PASSWORD = "password"
SCHEME_DEVICE = "device"
RECORD_VERSION = 2
#: Keeps the "device" scheme's key apart from any other made of the same parts.
DEVICE_LABEL = b"SecretSpace4 secret key|password and device key|v1"
#: What Windows shows as the description of the protected data.
DPAPI_DESCRIPTION = "SecretSpace Secret Key"


class Unavailable(Exception):
    """This device cannot read the stored Secret Key: ask for the Emergency Kit."""


class KeyringNotReady(Unavailable):
    """
    The login keyring holds half of what opens the record and cannot be read
    now: locked, its prompt dismissed, not running, not answering. Nothing
    is lost: unlock it and try again. The text is a sentence for the user.
    """


def default_scheme() -> str:
    """The scheme when there is no keyring to use (see :func:`protect`)."""
    return SCHEME_DPAPI if sys.platform == "win32" else SCHEME_PASSWORD


def _context(username: str, version: int = RECORD_VERSION) -> bytes:
    # Binds a record to its account, so one copied into another account's
    # file does not open there.
    start = b"SecretSpace 4 Secret Key\x00" if version >= RECORD_VERSION \
        else legacy_names.DEVICE_CONTEXT
    return start + username.encode("utf-8")


def record_version(record) -> int:
    """How a stored record is bound to its account (1: by SecretSpace 3)."""
    try:
        return int(record.get("v", 1))
    except (AttributeError, TypeError, ValueError):
        return 1


# ---------------------------------------------------------------------------
# DPAPI (Windows)
# ---------------------------------------------------------------------------
def _dpapi(data: bytes, entropy: bytes, protect: bool) -> bytes:
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD),
                    ("pbData", ctypes.POINTER(ctypes.c_char))]

    def blob(raw):
        buf = ctypes.create_string_buffer(raw, len(raw))
        return Blob(len(raw), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf

    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    data_in, keep1 = blob(data)
    extra, keep2 = blob(entropy)
    out = Blob()
    ui_forbidden = 0x1
    if protect:
        ok = crypt32.CryptProtectData(ctypes.byref(data_in), DPAPI_DESCRIPTION,
                                      ctypes.byref(extra), None, None,
                                      ui_forbidden, ctypes.byref(out))
    else:
        ok = crypt32.CryptUnprotectData(ctypes.byref(data_in), None,
                                        ctypes.byref(extra), None, None,
                                        ui_forbidden, ctypes.byref(out))
    if not ok:
        raise Unavailable("Windows could not read the stored Secret Key "
                          "(another PC or another Windows user).")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))


# ---------------------------------------------------------------------------
# Under the master password (everywhere else)
# ---------------------------------------------------------------------------
def _password_key(password: str, salt: bytes, passes: int, memory_kib: int,
                  lanes: int) -> bytes:
    account_crypto._check_cost(passes, memory_kib, lanes)
    pw = unicodedata.normalize("NFKC", password).encode("utf-8")
    return account_crypto.argon2id(pw, salt, passes, memory_kib, lanes)


# ---------------------------------------------------------------------------
def _device_key_mix(password_key: bytes, device: bytes) -> bytes:
    return account_crypto._hkdf(password_key + device, None, DEVICE_LABEL)


def _seal(scheme: str, secret: bytes, username: str, password: str,
          device: bytes = None) -> dict:
    """A record under the password, and the device key if there is one."""
    salt = os.urandom(account_crypto.SALT_LEN)
    nonce = os.urandom(account_crypto.NONCE_LEN)
    cost = (account_crypto.ARGON2_PASSES, account_crypto.ARGON2_MEMORY_KIB,
            account_crypto.ARGON2_LANES)
    key = _password_key(password, salt, *cost)
    record = {"scheme": scheme, "v": RECORD_VERSION, "salt": _b64(salt),
              "nonce": _b64(nonce), "passes": cost[0],
              "memory_kib": cost[1], "lanes": cost[2]}
    if device is not None:
        key = _device_key_mix(key, device)
        record["key"] = device_key.key_id(device)
    record["sealed"] = _b64(AESGCM(key).encrypt(nonce, secret,
                                                _context(username)))
    return record


def protect_with_device(secret: bytes, username: str, password: str,
                        prompt: bool = True):
    """A record under password and device key, or None when this computer has
    no keyring that can be used now. ``prompt``: a locked one may ask."""
    try:
        device = device_key.get_or_create(username, prompt)
    except (device_key.NotReady, device_key.Missing):
        return None
    return _seal(SCHEME_DEVICE, secret, username, password, device)


def protect(secret: bytes, username: str, password: str,
            scheme: str = None, prompt: bool = True) -> dict:
    """
    A record that gives ``secret`` back to this device (see the module doc).
    Without a ``scheme``, the best one this device can do now: a missing or
    locked keyring never makes it fail. ``prompt``: a locked one may ask.
    """
    if scheme is None:
        scheme = default_scheme()
        if scheme == SCHEME_PASSWORD:
            record = protect_with_device(secret, username, password, prompt)
            if record is not None:
                return record
    if scheme == SCHEME_DPAPI:
        return {"scheme": SCHEME_DPAPI, "v": RECORD_VERSION,
                "blob": _b64(_dpapi(secret, _context(username), True))}
    if scheme == SCHEME_PASSWORD:
        return _seal(SCHEME_PASSWORD, secret, username, password)
    raise ValueError(f"Unknown Secret Key scheme {scheme!r}")


def unprotect(record, username: str, password: str) -> bytes:
    """
    The Secret Key, or :class:`Unavailable` when this device cannot read the
    record (none stored, another PC's DPAPI, a scheme this OS lacks, a device
    key that is gone) -- :class:`KeyringNotReady` when it only cannot *now*.
    A wrong master password under the password or device scheme is a
    :class:`CryptoError`, worded like the keyset's own, so the failures read
    the same.
    """
    if not isinstance(record, dict):
        raise Unavailable("This PC does not hold the Secret Key yet.")
    scheme = record.get("scheme")
    context = _context(username, record_version(record))
    if scheme == SCHEME_DPAPI:
        if sys.platform != "win32":
            raise Unavailable("The Secret Key was stored by Windows.")
        try:
            blob = _unb64(record.get("blob"), "Secret Key")
        except CryptoError:
            raise Unavailable("The stored Secret Key is damaged.") from None
        raw = _dpapi(blob, context, False)
    elif scheme in (SCHEME_PASSWORD, SCHEME_DEVICE):
        try:
            salt = _unb64(record["salt"], "Secret Key")
            nonce = _unb64(record["nonce"], "Secret Key")
            sealed = _unb64(record["sealed"], "Secret Key")
            cost = (int(record["passes"]), int(record["memory_kib"]),
                    int(record["lanes"]))
            key_id = str(record["key"]) if scheme == SCHEME_DEVICE else None
        except (KeyError, TypeError, ValueError):   # CryptoError is a ValueError
            raise Unavailable("The stored Secret Key is damaged.") from None
        device = None
        if scheme == SCHEME_DEVICE:
            if not password:
                # A recovery asks without the (forgotten) password: it cannot
                # open the record, so the keyring is not bothered for it.
                raise CryptoError("Wrong master password or Secret Key.")
            try:
                device = device_key.get(username, key_id)
            except device_key.NotReady as e:
                raise KeyringNotReady(str(e)) from None
            except device_key.Missing as e:
                raise Unavailable(str(e)) from None
        key = _password_key(password, salt, *cost)
        if device is not None:
            key = _device_key_mix(key, device)
        try:
            raw = AESGCM(key).decrypt(nonce, sealed, context)
        except Exception:
            raise CryptoError("Wrong master password or Secret Key.") from None
    else:
        raise Unavailable("The stored Secret Key is in a form this SecretSpace "
                          "does not know.")
    if len(raw) != account_crypto.SECRET_KEY_LEN:
        raise Unavailable("The stored Secret Key is damaged.")
    return raw
