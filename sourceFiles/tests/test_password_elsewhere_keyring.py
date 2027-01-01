"""
"Changed it on another device?" on Linux, where the Secret Key opens with the
old master password and a key in the login keyring: what is asked for, and
what is said when the keyring is in the way. (Linux only: the rest of the
dialog is in test_password_elsewhere, the same in both desktop apps.)
"""

import pytest

import account_sync
import accounts
import device_key
import lockout
import secret_store

gui = pytest.importorskip("gui", reason="needs tkinter")

from test_account_sync import PW, cheap_argon2, device, server  # noqa: E402,F401
from test_device_key import FakeKeyring  # noqa: E402
from test_list_speed import app, list_height, root  # noqa: E402,F401
from test_new_look import frame_modal  # noqa: E402,F401
from test_no_lost_edits import names, press, window  # noqa: E402,F401
from test_password_elsewhere import (NEW, dialog, files, fill_in,  # noqa: E402,F401
                                     locked, refused, text_of, try_password)


@pytest.fixture
def ring(monkeypatch):
    fake = FakeKeyring()
    monkeypatch.setattr(device_key, "_library", lambda: fake)
    monkeypatch.setattr(secret_store, "default_scheme",
                        lambda: secret_store.SCHEME_PASSWORD)
    return fake


@pytest.fixture
def kept(ring, locked):                                         # noqa: F811
    """The locked window; its Secret Key needs the keyring, too."""
    record = accounts._read_any_info("alice")["secret_key"]
    assert record["scheme"] == secret_store.SCHEME_DEVICE
    return locked


def test_the_old_password_is_asked_for_and_enough(kept, ring):
    assert accounts.secret_needs("alice") == accounts.OLD_PASSWORD
    try_password(kept, NEW)
    top, fields = dialog(kept, NEW, PW)
    assert len(fields) == 3
    press(top, "Unlock")
    assert kept.account is not None and "Only here" in names(kept.vault)
    # Locked to this computer as before, now under the new password.
    record = accounts._read_any_info("alice")["secret_key"]
    assert record["scheme"] == secret_store.SCHEME_DEVICE
    assert accounts.unlock("alice", NEW) and ring.prompts == 0


def test_a_wrong_old_password_is_said_as_that(kept, error_boxes):
    before = files(accounts.account_dir("alice"))
    try_password(kept, NEW)
    top, fields = dialog(kept, NEW, "not the old one")
    failures = lockout.failures("alice")
    press(top, "Unlock")
    assert "The old master password is not right." in refused(kept, error_boxes)
    assert lockout.failures("alice") == failures + 1
    assert files(accounts.account_dir("alice")) == before


def test_a_locked_keyring_is_not_a_wrong_password(kept, ring, error_boxes):
    try_password(kept, NEW)
    ring.locked, ring.answer = True, False
    assert accounts.secret_needs("alice") == accounts.OLD_PASSWORD
    assert ring.prompts == 0                    # looking asks nothing
    top, fields = dialog(kept, NEW, PW)
    assert len(fields) == 3
    failures = lockout.failures("alice")
    press(top, "Unlock")
    said = refused(kept, error_boxes)
    assert device_key.LOCKED in said and "Unlock it and try again" in said
    assert "not right" not in said and lockout.failures("alice") == failures
    ring.answer = True                          # the prompt is answered
    press(top, "Unlock")
    assert kept.account is not None


def test_a_locked_keyring_and_the_kit(kept, ring):
    try_password(kept, NEW)
    ring.locked, ring.answer = True, False
    top, _ = dialog(kept, NEW, "", kept.kit)
    press(top, "Unlock")
    assert kept.account is not None


@pytest.mark.parametrize("lost", ["gone", "another"])
def test_a_key_the_keyring_lost_needs_the_kit(kept, ring, lost):
    """The old password cannot open it any more, so it is not asked for."""
    try_password(kept, NEW)
    if lost == "gone":
        ring.items.clear()
    else:
        ring.items[0].value = device_key._encode(b"x" * 32)
    assert accounts.secret_needs("alice") == accounts.KIT
    top, fields = dialog(kept, NEW)
    assert len(fields) == 2 and "Old master password" not in text_of(top)
    fields[1].insert(0, kept.kit)
    press(top, "Unlock")
    assert kept.account is not None and "Only here" in names(kept.vault)


def test_a_folder_from_windows_needs_the_kit(kept, monkeypatch):
    info = accounts._read_any_info("alice")
    monkeypatch.setattr(accounts, "_read_any_info", lambda name: dict(
        info, secret_key={"scheme": "dpapi", "v": 2, "blob": "AAAA"}))
    assert accounts.secret_needs("alice") == accounts.KIT
    monkeypatch.setattr(accounts, "_read_any_info", lambda name: dict(
        info, secret_key={"scheme": "from the future"}))
    assert accounts.secret_needs("alice") == accounts.KIT
    with pytest.raises(accounts.SecretKeyNeeded):
        account_sync.sign_in_again("alice", NEW, PW)
