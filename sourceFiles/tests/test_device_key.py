"""
SEC-47: on Linux the stored Secret Key needs the master password AND a key
from the login keyring (device_key, secret_store's "device" scheme).

The keyring here is a stand-in for the ``secretstorage`` module; the real
one is met in CI by deb/tests/keyring_round_trip.py.
"""

import base64
import json
import os
import shutil
import threading
import time
import types

import pytest

import account_crypto
import accounts
import cli
import device_key
import recovery
import secret_store
from account_crypto import CryptoError

PW = "correct horse battery staple"
SECRET = bytes(range(16))


class FakeKeyring:
    """What the app uses of ``secretstorage``, over a list of items."""

    class SecretStorageException(Exception):
        pass

    class ItemNotFoundException(SecretStorageException):
        pass

    class LockedException(SecretStorageException):
        pass

    class PromptDismissedException(SecretStorageException):
        pass

    class SecretServiceNotAvailableException(SecretStorageException):
        pass

    def __init__(self):
        self.items = []
        self.locked = False
        self.answer = True          # what a person does at the prompt
        self.prompts = 0
        self.running = True
        self.path = "/org/freedesktop/secrets/collection/login"
        self.hides_when_locked = False      # as KWallet does
        self.hang = threading.Event()       # set: the daemon answers
        self.hang.set()
        self.keep = lambda value: value     # what the keyring really stores
        self.broken = None
        self.visits = 0
        self.closed = 0

    # -- the module's functions
    def dbus_init(self):
        self.visits += 1
        if self.broken:
            raise self.broken

        def close():
            self.closed += 1
        return types.SimpleNamespace(close=close, sock=types.SimpleNamespace(
            shutdown=lambda how: self.hang.set()))

    def check_service_availability(self, connection):
        return self.running

    def get_collection_by_alias(self, connection, alias):
        assert alias == "default"
        if self.path is None:
            raise self.ItemNotFoundException("no such alias")
        return self

    def search_items(self, connection, attributes):
        self.hang.wait(30)
        if self.locked and self.hides_when_locked:
            return iter(())
        return iter([i for i in self.items
                     if attributes.items() <= i.attributes.items()])

    # -- the default collection
    @property
    def collection_path(self):
        return self.path

    def is_locked(self):
        return self.locked

    def unlock(self):
        self.prompts += 1
        if self.answer == "wait":
            self.hang.clear()
            self.hang.wait(30)
            return True
        if self.answer:
            self.locked = False
        return not self.answer

    def create_item(self, label, attributes, secret, replace=False):
        assert replace is False
        if self.locked:
            raise self.LockedException("locked")
        self.items.append(FakeItem(self, label, dict(attributes),
                                   self.keep(secret)))


class FakeItem:
    def __init__(self, ring, label, attributes, value):
        self.ring, self.label = ring, label
        self.attributes, self.value = attributes, value
        self.is_locked, self.unlock = ring.is_locked, ring.unlock

    def get_secret(self):
        if self.ring.locked:
            raise self.ring.LockedException("locked")
        return self.value


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(account_crypto, "ARGON2_PASSES", 1)
    monkeypatch.setattr(account_crypto, "ARGON2_MEMORY_KIB", 1024)
    # Linux's way, also when these tests run on Windows.
    monkeypatch.setattr(secret_store, "default_scheme",
                        lambda: secret_store.SCHEME_PASSWORD)


@pytest.fixture
def ring(monkeypatch):
    fake = FakeKeyring()
    monkeypatch.setattr(device_key, "_library", lambda: fake)
    return fake


@pytest.fixture
def no_ring(monkeypatch):
    def none():
        raise device_key.NotReady(device_key.NO_LIBRARY)
    return lambda: monkeypatch.setattr(device_key, "_library", none)


def stored(username="alice"):
    with open(accounts._path(username, accounts.ACCOUNT_FILE)) as f:
        return json.load(f)


def file_bytes(username="alice"):
    with open(accounts._path(username, accounts.ACCOUNT_FILE), "rb") as f:
        return f.read()


def make(username="alice"):
    new = accounts.prepare_account(username, PW)
    new.save()
    return new


@pytest.fixture
def old_account():
    """An account from before 5.3.6: under the password alone."""
    new = make()
    assert stored()["secret_key"]["scheme"] == "password"
    return new


# --- the record --------------------------------------------------------------
def test_a_record_needs_password_and_device_key(ring):
    record = secret_store.protect(SECRET, "alice", PW)
    assert record["scheme"] == "device"
    assert secret_store.unprotect(record, "alice", PW) == SECRET
    assert set(record) == {"scheme", "v", "salt", "nonce", "passes",
                           "memory_kib", "lanes", "sealed", "key"}
    (item,) = ring.items
    assert item.label == "SecretSpace device key (alice)"
    # The device key is nowhere in the record, nor is it the password's key.
    assert item.value.decode() not in json.dumps(record)
    as_password = dict(record, scheme="password")
    with pytest.raises(CryptoError):
        secret_store.unprotect(as_password, "alice", PW)
    assert ring.closed == ring.visits


def test_the_key_is_made_of_exactly_these_parts(ring):
    """Pins the format: argon2id, then HKDF-SHA256 with the device key."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    r = secret_store.protect(SECRET, "alice", PW)
    un = base64.b64decode
    stretched = account_crypto.argon2id(PW.encode(), un(r["salt"]), r["passes"],
                                        r["memory_kib"], r["lanes"])
    key = HKDF(hashes.SHA256(), 32, None,
               b"SecretSpace4 secret key|password and device key|v1").derive(
                   stretched + un(ring.items[0].value))
    assert AESGCM(key).decrypt(un(r["nonce"]), un(r["sealed"]),
                               b"SecretSpace 4 Secret Key\x00alice") == SECRET


def test_a_wrong_password_reads_as_before(ring):
    record = secret_store.protect(SECRET, "alice", PW)
    with pytest.raises(CryptoError, match="^Wrong master password or Secret Key.$"):
        secret_store.unprotect(record, "alice", PW + "x")


def test_a_record_does_not_open_for_another_account(ring):
    record = secret_store.protect(SECRET, "alice", PW)
    ring.items[0].attributes["username"] = "bob"
    with pytest.raises(CryptoError):
        secret_store.unprotect(record, "bob", PW)


def test_a_damaged_record(ring):
    record = secret_store.protect(SECRET, "alice", PW)
    del record["key"]
    with pytest.raises(secret_store.Unavailable, match="damaged") as e:
        secret_store.unprotect(record, "alice", PW)
    assert not isinstance(e.value, secret_store.KeyringNotReady)


# --- no keyring to use: as before 5.3.6 --------------------------------------
@pytest.mark.parametrize("trouble", [
    "library", "daemon", "bus", "dismissed", "no default", "session only",
    "does not keep it", "keeps another", "unknown error"])
def test_without_a_usable_keyring_the_password_alone_is_used(
        ring, no_ring, trouble):
    if trouble == "library":
        no_ring()
    elif trouble == "daemon":
        ring.running = False
    elif trouble == "bus":
        ring.broken = ring.SecretServiceNotAvailableException("no bus")
    elif trouble == "dismissed":
        ring.locked, ring.answer = True, False
    elif trouble == "no default":
        ring.path = None
    elif trouble == "session only":
        ring.path = "/org/freedesktop/secrets/collection/session"
    elif trouble == "does not keep it":
        ring.keep = lambda value: b"\x00" + value
    elif trouble == "keeps another":
        ring.keep = lambda value: base64.b64encode(b"w" * 32)
    else:
        ring.broken = AssertionError("anything")
    record = secret_store.protect(SECRET, "alice", PW)
    assert record["scheme"] == "password" and "key" not in record
    assert secret_store.unprotect(record, "alice", PW) == SECRET


def test_a_locked_keyring_is_opened_by_its_prompt(ring):
    ring.locked = True
    assert secret_store.protect(SECRET, "alice", PW)["scheme"] == "device"
    assert ring.prompts == 1


# --- the keyring cannot be read now ------------------------------------------
def not_ready(record):
    with pytest.raises(secret_store.KeyringNotReady) as e:
        secret_store.unprotect(record, "alice", PW)
    return str(e.value)


@pytest.mark.parametrize("hides", [False, True])
def test_locked_is_not_gone(ring, hides):
    record = secret_store.protect(SECRET, "alice", PW)
    ring.locked, ring.answer, ring.hides_when_locked = True, False, hides
    assert not_ready(record) == device_key.LOCKED
    assert ring.prompts == 1
    ring.answer = True
    assert secret_store.unprotect(record, "alice", PW) == SECRET


def test_not_running_is_not_gone(ring, no_ring):
    record = secret_store.protect(SECRET, "alice", PW)
    ring.running = False
    assert not_ready(record) == device_key.NOT_RUNNING
    ring.running, ring.broken = True, RuntimeError("secret detail")
    assert "secret detail" not in not_ready(record)
    no_ring()
    assert "python3-secretstorage" in not_ready(record)


def test_a_daemon_that_does_not_answer_is_given_up(ring, monkeypatch):
    record = secret_store.protect(SECRET, "alice", PW)
    monkeypatch.setattr(device_key, "CALL_SECONDS", 0.3)
    ring.hang.clear()
    start = time.monotonic()
    assert not_ready(record) == device_key.NO_ANSWER
    assert time.monotonic() - start < 5
    assert ring.hang.is_set()               # the connection was cut


def test_a_person_gets_longer_than_a_program(ring, monkeypatch):
    record = secret_store.protect(SECRET, "alice", PW)
    monkeypatch.setattr(device_key, "CALL_SECONDS", 0.2)
    monkeypatch.setattr(device_key, "PROMPT_SECONDS", 1.5)
    ring.locked, ring.answer = True, "wait"
    start = time.monotonic()
    assert not_ready(record) == device_key.LOCKED
    assert 1.4 < time.monotonic() - start < 8


# --- the keyring was read, and the key is gone or changed --------------------
def test_a_lost_item_asks_for_the_kit(ring):
    record = secret_store.protect(SECRET, "alice", PW)
    ring.items.clear()
    with pytest.raises(secret_store.Unavailable) as e:
        secret_store.unprotect(record, "alice", PW)
    assert not isinstance(e.value, secret_store.KeyringNotReady)


@pytest.mark.parametrize("value", [
    b"", b"not a key", base64.b64encode(b"short"), base64.b64encode(b"x" * 32)])
def test_a_changed_value_is_not_a_wrong_password(ring, value):
    record = secret_store.protect(SECRET, "alice", PW)
    ring.items[0].value = value
    with pytest.raises(secret_store.Unavailable, match="another device key"):
        secret_store.unprotect(record, "alice", PW)


# --- one key per account name, never replaced --------------------------------
def test_an_existing_key_is_reused(ring):
    first = secret_store.protect(SECRET, "alice", PW)
    value = ring.items[0].value
    second = secret_store.protect(SECRET, "alice", "another password")
    assert len(ring.items) == 1 and ring.items[0].value == value
    assert first["key"] == second["key"]
    assert secret_store.unprotect(first, "alice", PW) == SECRET
    secret_store.protect(SECRET, "bob", PW)
    assert len(ring.items) == 2 and ring.items[0].value == value


@pytest.mark.parametrize("value", [b"damaged", base64.b64encode(b"short")])
def test_a_damaged_item_is_left_alone(ring, value):
    secret_store.protect(SECRET, "alice", PW)
    ring.items[0].value = value
    record = secret_store.protect(SECRET, "alice", PW)
    assert ring.items[0].value == value
    assert len(ring.items) == 2
    assert secret_store.unprotect(record, "alice", PW) == SECRET


def test_the_right_one_of_several_keys_is_taken(ring):
    record = secret_store.protect(SECRET, "alice", PW)
    other = FakeItem(ring, "x", dict(ring.items[0].attributes),
                     base64.b64encode(b"y" * 32))
    ring.items.insert(0, other)
    assert secret_store.unprotect(record, "alice", PW) == SECRET


def test_two_folders_share_the_key(ring, tmp_path, monkeypatch):
    make()
    copy = tmp_path / "copy"
    shutil.copytree(accounts.accounts_dir(), copy)
    account = accounts.unlock("alice", PW)
    account.change_password("a new password")       # seals its record again
    assert len(ring.items) == 1
    monkeypatch.setattr(accounts, "accounts_dir", lambda: str(copy))
    assert accounts.unlock("alice", PW).username == "alice"


# --- accounts from before: the upgrade at an unlock --------------------------
def test_an_unlock_adds_the_device_key(old_account, ring):
    account = accounts.unlock("alice", PW)
    record = stored()["secret_key"]
    assert record["scheme"] == "device" == \
        account.info["secret_key"]["scheme"]
    assert account.keyring_notice_due
    before = file_bytes()
    again = accounts.unlock("alice", PW)            # done once
    assert file_bytes() == before
    again.keyring_notice_shown()
    assert not accounts.unlock("alice", PW).keyring_notice_due


def test_the_notice_comes_once_even_after_a_fallback(old_account, ring):
    accounts.unlock("alice", PW).keyring_notice_shown()
    ring.running = False
    accounts.unlock("alice", PW, old_account.secret_key_text)
    assert stored()["secret_key"]["scheme"] == "password"
    ring.running = True
    again = accounts.unlock("alice", PW)
    assert stored()["secret_key"]["scheme"] == "device"
    assert not again.keyring_notice_due


def test_a_new_account_has_no_notice(ring):
    make()
    assert stored()["secret_key"]["scheme"] == "device"
    assert not accounts.unlock("alice", PW).keyring_notice_due


def test_the_upgrade_asks_nothing(old_account, ring):
    ring.locked = True
    before = file_bytes()
    assert accounts.unlock("alice", PW).username == "alice"
    assert ring.prompts == 0 and file_bytes() == before


def test_a_wrong_password_upgrades_nothing(old_account, ring):
    before = file_bytes()
    with pytest.raises(CryptoError):
        accounts.unlock("alice", PW + "x")
    assert file_bytes() == before and not ring.items


@pytest.mark.parametrize("failure", ["write", "check", "check raises", "raced"])
def test_a_failed_upgrade_keeps_the_old_record(old_account, ring, monkeypatch,
                                               failure):
    before = file_bytes()
    if failure == "write":
        def full(username, info, keyset):
            raise OSError("disk full")
        monkeypatch.setattr(accounts, "_write_info", full)
    elif failure == "raced":
        real, reads = accounts._read_any_info, []

        def raced(username):
            reads.append(username)
            raw = real(username)
            return raw if len(reads) == 1 else dict(raw, server={"url": "x"})
        monkeypatch.setattr(accounts, "_read_any_info", raced)
    else:
        real = secret_store.unprotect

        def bad(record, username, password):
            if record["scheme"] == "device":
                if failure == "check raises":
                    raise secret_store.KeyringNotReady("locked")
                return b"z" * 16
            return real(record, username, password)
        monkeypatch.setattr(secret_store, "unprotect", bad)
    account = accounts.unlock("alice", PW)
    assert account.load_vault() == {"accounts": []}
    assert account.info["secret_key"]["scheme"] == "password"
    assert file_bytes() == before


# --- unlocking when the keyring is in the way --------------------------------
def test_unlock_tells_locked_from_lost(ring):
    new = make()
    ring.locked, ring.answer = True, False
    with pytest.raises(accounts.SecretKeyNeeded) as e:
        accounts.unlock("alice", PW)
    assert e.value.reason == device_key.LOCKED
    # The Emergency Kit opens it all the same, with no second question.
    asked = ring.prompts
    accounts.unlock("alice", PW, new.secret_key_text)
    assert ring.prompts == asked
    assert stored()["secret_key"]["scheme"] == "password"


def test_a_lost_key_needs_the_kit_once(ring):
    new = make()
    ring.items.clear()
    with pytest.raises(accounts.SecretKeyNeeded) as e:
        accounts.unlock("alice", PW)
    assert e.value.reason == ""
    accounts.unlock("alice", PW, new.secret_key_text)
    assert stored()["secret_key"]["scheme"] == "device" and len(ring.items) == 1
    accounts.unlock("alice", PW)


def test_a_sign_in_tells_locked_from_lost(ring):
    make()
    ring.locked, ring.answer = True, False
    with pytest.raises(accounts.SecretKeyNeeded) as e:
        accounts.stored_secret("alice", PW)
    assert e.value.reason == device_key.LOCKED


def test_the_command_line_says_unlock_the_keyring(ring):
    make()
    ring.locked, ring.answer = True, False
    term = types.SimpleNamespace(ask_hidden=lambda text: PW)
    with pytest.raises(cli.Problem) as e:
        cli.unlock_with_password(term, "alice")
    assert "keyring is locked" in str(e.value)
    assert "Emergency" not in str(e.value)
    import lockout
    assert lockout.failures("alice") == 0


def test_a_new_password_keeps_the_device_key(ring):
    make()
    accounts.unlock("alice", PW).change_password("a new password")
    assert stored()["secret_key"]["scheme"] == "device"
    accounts.unlock("alice", "a new password")
    with pytest.raises(CryptoError):
        accounts.unlock("alice", PW)
    assert len(ring.items) == 1


def test_the_keyring_is_asked_before_the_server_is_told(ring):
    make()
    account = accounts.unlock("alice", PW)
    seen = []
    visits = ring.visits
    account.change_password("a new password", before_write=lambda *a:
                            seen.append(ring.visits))
    assert seen == [ring.visits] and ring.visits > visits


def test_an_older_version_asks_for_the_kit(ring):
    """An app that does not know a scheme -- 5.3.5 and "device" -- says so
    and takes the Emergency Kit. (The same code answered in 5.3.5.)"""
    new = make()
    info = stored()
    info["secret_key"]["scheme"] = "from the future"
    accounts._write_raw("alice", info)
    with pytest.raises(secret_store.Unavailable, match="does not know"):
        secret_store.unprotect(info["secret_key"], "alice", PW)
    with pytest.raises(accounts.SecretKeyNeeded):
        accounts.unlock("alice", PW)
    accounts.unlock("alice", PW, new.secret_key_text)
    accounts.unlock("alice", PW)


# --- recovery ----------------------------------------------------------------
def test_a_recovery_does_not_ask_the_keyring(ring):
    new = make()
    ring.locked, visits = True, ring.visits
    opened = recovery.open_with_phrase("alice", new.recovery_phrase)
    pending = recovery.prepare(opened, "a new password")
    assert pending.new_secret and ring.visits == visits and not ring.prompts
    ring.locked = False
    account, _ = pending.save()
    assert stored()["secret_key"]["scheme"] == "device"
    assert account.secret_key_text != new.secret_key_text


# --- the window --------------------------------------------------------------
def test_no_test_can_reach_a_real_keyring():
    with pytest.raises(device_key.NotReady):
        device_key._library()
    assert "nonexistent" in os.environ["DBUS_SESSION_BUS_ADDRESS"]


class LoginWindow:
    """gui's unlock, without the widgets."""

    def __init__(self):
        import gui
        self.gui, self.errors = gui, []
        self._login_user, self.account, self._session = "alice", None, 0
        self.password_entry = types.SimpleNamespace(get=lambda: PW)
        self._login_error = self.errors.append
        self.root = types.SimpleNamespace(after=lambda ms, f: f(),
                                          update=lambda: None)
        self.toasts, self.toast = [], lambda *a: self.toasts.append(a[0])
        self.unlock_button = types.SimpleNamespace(configure=lambda **k: None)
        self.login_error = types.SimpleNamespace(
            grab_set=lambda: None, grab_release=lambda: None)
        self._unlock_text = lambda: "Unlock"
        for name in ("_unlock_vault", "_while_drawing", "_offer_keyring_notice"):
            method = getattr(gui.PasswordManagerGUI, name)
            setattr(self, name, types.MethodType(method, self))
        self.unlock_vault = self._unlock_vault

    def open_account(self, account, loaded, password):
        self.account = account


@pytest.fixture
def dialogs_seen(monkeypatch):
    pytest.importorskip("customtkinter")
    import dialogs
    seen = []
    monkeypatch.setattr(dialogs, "keyring_notice", lambda app: seen.append("notice"))
    return seen


def test_the_window_retries_when_the_keyring_is_unlocked(ring, dialogs_seen,
                                                         monkeypatch):
    make()
    import dialogs
    import lockout
    ring.locked, ring.answer = True, False

    def ask(app, username, reason):
        dialogs_seen.append(reason)
        ring.answer = True
        return "retry"
    monkeypatch.setattr(dialogs, "keyring_dialog", ask)
    w = LoginWindow()
    w.unlock_vault()
    assert w.account and dialogs_seen == [device_key.LOCKED]
    assert lockout.failures("alice") == 0


def test_the_window_still_takes_the_kit(ring, dialogs_seen, monkeypatch):
    new = make()
    import dialogs
    ring.locked, ring.answer = True, False
    monkeypatch.setattr(dialogs, "keyring_dialog", lambda *a: "kit")
    monkeypatch.setattr(dialogs, "ask_secret_key", lambda app, u, keyring:
                        new.secret_key_text if keyring else None)
    w = LoginWindow()
    w.unlock_vault()
    assert w.account


def test_closing_the_question_leaves_it_locked(ring, dialogs_seen, monkeypatch):
    make()
    import dialogs
    ring.locked, ring.answer = True, False
    monkeypatch.setattr(dialogs, "keyring_dialog", lambda *a: None)
    w = LoginWindow()
    w.unlock_vault()
    assert w.account is None and not w.errors


def test_the_window_shows_the_notice_once(old_account, ring, dialogs_seen):
    for _ in range(2):
        w = LoginWindow()
        w.unlock_vault()
        assert w.account
    assert dialogs_seen == ["notice"]


def test_enter_during_the_wait_starts_nothing(ring, dialogs_seen):
    make()
    w = LoginWindow()
    tries = []
    w.unlock_vault = types.MethodType(w.gui.PasswordManagerGUI.unlock_vault, w)
    w._hold_account = lambda name: tries.append(name) or True
    w._release_account = lambda: tries.append("released")
    w._waiting = False
    w.root.update = lambda: w.unlock_vault()
    w.unlock_vault()
    assert w.account and tries == ["alice"] and w._waiting is False


def test_a_window_closed_during_the_wait(ring, dialogs_seen):
    make()
    w = LoginWindow()

    def closed():
        raise w.gui.tk.TclError("application has been destroyed")
    w.root.update = closed
    w.unlock_vault()
    assert w.account is None and not w.errors


@pytest.fixture
def real_window():
    tk = pytest.importorskip("tkinter")
    pytest.importorskip("customtkinter")
    import customtkinter as ctk
    try:
        root = ctk.CTk()
    except tk.TclError:
        pytest.skip("no display")
    yield root
    root.destroy()


def test_the_window_lives_while_the_keyring_waits(real_window):
    """The Tk side for real: timers run during the wait, clicks are held
    back, and both what comes back and what is raised gets through."""
    import customtkinter as ctk
    import gui
    app = types.SimpleNamespace(
        root=real_window, unlock_button=ctk.CTkButton(real_window),
        login_error=ctk.CTkLabel(real_window, text=""),
        _unlock_text=lambda: "Unlock")
    app.unlock_button.pack()
    app.login_error.pack()
    real_window.update()
    ticks, go = [], threading.Event()

    def tick():
        ticks.append((app.unlock_button.cget("state"),
                      real_window.grab_current() is not None))
        go.set() if len(ticks) > 2 else real_window.after(20, tick)
    real_window.after(20, tick)
    draw = gui.PasswordManagerGUI._while_drawing
    assert draw(app, lambda: go.wait(20) and 42) == 42
    assert ticks[0] == ("disabled", True)
    assert app.unlock_button.cget("state") == "normal"
    assert real_window.grab_current() is None

    def fail():
        raise accounts.SecretKeyNeeded("alice", "reason")
    with pytest.raises(accounts.SecretKeyNeeded):
        draw(app, fail)


def labels(widget):
    out = []
    for child in widget.winfo_children():
        try:
            out.append(str(child.cget("text")))
        except Exception:                   # not every widget has a text
            pass
        out.append(labels(child))
    return " ".join(out)


def test_the_two_windows_say_what_is_so(real_window, monkeypatch):
    import dialogs
    import widgets
    app = types.SimpleNamespace(
        root=real_window, _ghost_button=widgets.ghost_button,
        _accent_button=widgets.accent_button,
        _modal=lambda title, w, h: widgets.modal(real_window, title, w, h, None))
    top = dialogs.keyring_notice(app)
    text = labels(top)
    assert "locked to this computer" in text and "Save kit…" in text
    top.destroy()
    seen = []
    monkeypatch.setattr(real_window, "wait_window",
                        lambda top: (seen.append(labels(top)), top.destroy()))
    assert dialogs.keyring_dialog(app, "alice", device_key.LOCKED) is None
    assert "Nothing is lost" in seen[0] and "Emergency Kit" in seen[0]
    assert "Try again" in seen[0]
