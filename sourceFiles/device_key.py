"""
The device key: 32 random bytes in the login keyring (the Secret Service of
GNOME Keyring, KWallet or KeePassXC), one per account name. secret_store
mixes it with the master password, so a copy of the account folder is not
enough to guess the password against.

Rules this module keeps:

* An item is only ever read or created. It is never changed or deleted:
  another copy of the account folder on this computer may depend on it.
* "The keyring cannot be read now" (:class:`NotReady`) is never reported as
  "the key is not there" (:class:`Missing`), so the user is told to unlock
  the keyring and not that something is lost.
* No call hangs. The D-Bus work runs on a thread of its own: a daemon that
  does not answer is given up after ``CALL_SECONDS``, a person in front of
  an unlock prompt has ``PROMPT_SECONDS``.

The library is python3-secretstorage: 3.3.1 on Ubuntu 22.04, 3.3.3 on 24.04.
It is imported only when a keyring is needed.
"""

import base64
import hashlib
import os
import socket
import sys
import threading
import time

KEY_LEN = 32
#: How the item is found again. "xdg:schema" is what other programs put
#: there, and what Seahorse shows.
APPLICATION = "io.github.usermanegermane.secretspace"
PURPOSE = "device-key"

CALL_SECONDS = 10
#: For a try the user did not ask for (the upgrade at an unlock).
QUIET_SECONDS = 3
PROMPT_SECONDS = 120

LOCKED = "The login keyring is locked."
NO_ANSWER = "The login keyring does not answer."
NOT_RUNNING = "The login keyring is not running."
NO_LIBRARY = ("The login keyring cannot be read: python3-secretstorage is "
              "not installed.")


class NotReady(Exception):
    """The keyring cannot be read (or written) now; the key may be there."""


class Missing(Exception):
    """The keyring was read, and does not hold the key that was asked for."""


def key_id(key: bytes) -> str:
    """Tells device keys apart without giving anything away: the key is 32
    random bytes, so its hash cannot be searched back."""
    return hashlib.sha256(b"SecretSpace device key id\x00" + key).hexdigest()[:16]


def label(username: str) -> str:
    return f"SecretSpace device key ({username})"


def attributes(username: str) -> dict:
    return {"xdg:schema": APPLICATION, "application": APPLICATION,
            "purpose": PURPOSE, "username": username}


# ---------------------------------------------------------------------------
# What the app uses
# ---------------------------------------------------------------------------
def get(username: str, wanted_id: str, prompt: bool = True) -> bytes:
    """The device key with this id. Missing or NotReady when there is none
    to be had; ``prompt`` allows the desktop to ask for the keyring's
    password."""
    return _run(lambda call: _find(
        call, username, prompt, lambda key: key_id(key) == wanted_id))


def is_gone(username: str, wanted_id: str) -> bool:
    """Was the keyring read, and does it not hold this key? Nobody is asked
    anything, and "cannot be read now" is no yes."""
    try:
        _run(lambda call: _find(
            call, username, False, lambda key: key_id(key) == wanted_id),
            QUIET_SECONDS)
    except Missing:
        return True
    except NotReady:
        pass
    return False


def get_or_create(username: str, prompt: bool = True) -> bytes:
    """
    The account's device key, made now if the keyring has none. A new one
    is used only after it was read back. NotReady when that is not possible.
    """
    return _run(lambda call: _find_or_create(call, username, prompt),
                CALL_SECONDS if prompt else QUIET_SECONDS)


# ---------------------------------------------------------------------------
# The Secret Service (on the worker thread)
# ---------------------------------------------------------------------------
def _library():
    if not sys.platform.startswith("linux"):
        raise Missing("Only SecretSpace for Linux keeps a device key.")
    try:
        import secretstorage
    except ImportError:
        raise NotReady(NO_LIBRARY) from None
    return secretstorage


def _encode(key: bytes) -> bytes:
    # As text: KWallet stores a text/plain secret as a string, which raw
    # bytes would not survive.
    return base64.b64encode(key)


def _decode(value):
    """The key, or None for a value that is not one."""
    try:
        key = base64.b64decode(bytes(value), validate=True)
    except (TypeError, ValueError):
        return None
    return key if len(key) == KEY_LEN else None


def _open(call, thing, prompt: bool) -> None:
    """Make sure an item or a collection is unlocked, or NotReady."""
    if not thing.is_locked():
        return
    if not prompt:
        raise NotReady(LOCKED)
    with call.person():
        dismissed = thing.unlock()
    if dismissed or thing.is_locked():
        raise NotReady(LOCKED)


def _default_collection(call):
    """The default keyring, or None. Never created here: that would ask the
    user to choose a password for it, out of the blue."""
    try:
        return call.library.get_collection_by_alias(call.connection, "default")
    except call.library.ItemNotFoundException:
        return None


def _search(call, username, prompt, fits):
    """(the first key that fits or None, how many items there were)."""
    items = list(call.library.search_items(call.connection,
                                           attributes(username)))
    locked = None
    for item in items:
        try:
            # One question at most: after a "no" only open items are read.
            _open(call, item, prompt and locked is None)
        except NotReady as e:
            locked = e
            continue
        key = _decode(item.get_secret())
        if key is not None and fits(key):
            return key, len(items)
    if locked is not None:
        raise locked
    return None, len(items)


def _find(call, username, prompt, fits):
    key, count = _search(call, username, prompt, fits)
    if key is None and not count:
        # A locked KWallet does not say what it holds: open it, look again.
        collection = _default_collection(call)
        if collection is not None and collection.is_locked():
            _open(call, collection, prompt)
            key, count = _search(call, username, prompt, fits)
    if key is not None:
        return key
    if count:
        raise Missing("The login keyring holds another device key than the "
                      "one this account was locked with.")
    raise Missing("The login keyring does not hold this account's device key.")


def _find_or_create(call, username, prompt):
    try:
        return _find(call, username, prompt, lambda key: True)
    except Missing:
        pass                    # none, or a damaged one, which is left alone
    collection = _default_collection(call)
    if collection is None or collection.collection_path.endswith("/session"):
        # "session" is forgotten at logout.
        raise NotReady("There is no login keyring to keep a key in.")
    _open(call, collection, prompt)
    key = os.urandom(KEY_LEN)
    call.check()
    collection.create_item(label(username), attributes(username),
                           _encode(key), replace=False)
    try:
        return _find(call, username, False, lambda found: found == key)
    except Missing:
        raise NotReady("The login keyring did not keep the new key.") from None


# ---------------------------------------------------------------------------
# Never waiting for ever
# ---------------------------------------------------------------------------
class _Call:
    """One visit to the keyring, on its own thread."""

    def __init__(self, library):
        self.library = library
        self.connection = None
        self.abandoned = False
        self.finished = threading.Event()
        self.key = self.error = None
        self._asking = False
        self._since = time.monotonic()

    def person(self):
        """Around a step that waits for a person, not for a program."""
        call = self

        class Asking:
            def __enter__(self):
                call._since, call._asking = time.monotonic(), True

            def __exit__(self, *_):
                call._since, call._asking = time.monotonic(), False
        return Asking()

    def check(self):
        if self.abandoned:
            raise NotReady(NO_ANSWER)

    def overdue(self, seconds):
        limit = PROMPT_SECONDS if self._asking else seconds
        return time.monotonic() - self._since > limit

    def why_overdue(self):
        return LOCKED if self._asking else NO_ANSWER

    def work(self, job):
        try:
            self.connection = self.library.dbus_init()
            try:
                self.check()
                if not self.library.check_service_availability(self.connection):
                    raise NotReady(NOT_RUNNING)
                self.key = job(self)
            finally:
                self.connection.close()
        except (NotReady, Missing) as e:
            self.error = e
        except Exception as e:                  # noqa: BLE001 - see below
            # D-Bus, the library and the daemon fail in many ways; none of
            # them says that the key is gone.
            self.error = self._explained(e)
        finally:
            self.finished.set()

    def _explained(self, error):
        lib = self.library
        if isinstance(error, (lib.LockedException,
                              lib.PromptDismissedException)):
            return NotReady(LOCKED)
        if isinstance(error, lib.SecretServiceNotAvailableException):
            return NotReady(NOT_RUNNING)
        return NotReady("The login keyring could not be read "
                        f"({type(error).__name__}).")

    def abandon(self):
        self.abandoned = True
        try:                    # wakes the thread, and closes the prompt
            self.connection.sock.shutdown(socket.SHUT_RDWR)
        except Exception:       # noqa: BLE001 - it is a daemon thread anyway
            pass


def _run(job, seconds=None) -> bytes:
    seconds = CALL_SECONDS if seconds is None else seconds
    call = _Call(_library())
    threading.Thread(target=call.work, args=(job,), daemon=True,
                     name="keyring").start()
    try:
        while not call.finished.wait(0.1):
            if call.overdue(seconds):
                raise NotReady(call.why_overdue())
    finally:
        if not call.finished.is_set():      # given up, or Ctrl+C
            call.abandon()
    if call.error is not None:
        raise call.error
    return call.key
