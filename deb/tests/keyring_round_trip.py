"""
CI: the device key (sourceFiles/device_key.py) against a real GNOME Keyring,
with the system's own python3-secretstorage. Run it with nothing of yours in
reach -- a throwaway HOME and its own session bus:

    export HOME=$(mktemp -d); unset XDG_DATA_HOME XDG_RUNTIME_DIR
    dbus-run-session -- /usr/bin/python3 -I deb/tests/keyring_round_trip.py DIR

DIR holds sourceFiles/ and lib/ (/usr/lib/secretspace when installed). It
starts the keyring daemon itself, with a password made for this run.
"""

import json
import os
import secrets
import signal
import subprocess
import sys
import tempfile
import time

APP = sys.argv[1]
sys.path[:0] = [os.path.join(APP, "sourceFiles"), os.path.join(APP, "lib")]

HOME = os.environ["HOME"]
if os.path.exists(os.path.join(HOME, ".local", "share", "keyrings")):
    sys.exit(f"{HOME} has keyrings already: use a throwaway HOME")
os.environ["SECRETSPACE_DATA_DIR"] = os.path.join(HOME, "data")
os.environ["XDG_RUNTIME_DIR"] = tempfile.mkdtemp(dir=HOME)
# No desktop: a prompt cannot show, which reads as "still locked".
for name in ("DISPLAY", "WAYLAND_DISPLAY"):
    os.environ.pop(name, None)

import secretstorage  # noqa: E402
from jeepney import DBusErrorResponse, message_bus  # noqa: E402
from jeepney.io.blocking import Proxy  # noqa: E402

import account_crypto  # noqa: E402
import accounts  # noqa: E402
import device_key  # noqa: E402
import secret_store  # noqa: E402

account_crypto.ARGON2_PASSES = 1
account_crypto.ARGON2_MEMORY_KIB = 1024
PASSWORD = secrets.token_hex(8)
BUS_NAME = "org.freedesktop.secrets"


def check(what, ok):
    print("ok  " if ok else "FAIL", what, flush=True)
    if not ok:
        sys.exit(1)


def scheme():
    with open(accounts._path("ci", accounts.ACCOUNT_FILE)) as f:
        return json.load(f)["secret_key"]["scheme"]


def items():
    connection = secretstorage.dbus_init()
    try:
        return [(i.get_label(), i.get_secret()) for i in
                secretstorage.search_items(connection,
                                           device_key.attributes("ci"))]
    finally:
        connection.close()


def lock():
    connection = secretstorage.dbus_init()
    try:
        secretstorage.get_collection_by_alias(connection, "default").lock()
    finally:
        connection.close()


def needs_kit():
    """What an unlock asks for: "" is the kit, else the keyring's reason."""
    try:
        accounts.unlock("ci", PASSWORD)
    except accounts.SecretKeyNeeded as e:
        return e.reason
    return None


print("secretstorage", secretstorage.__version_tuple__)
new = accounts.prepare_account("ci", PASSWORD)
new.save()
check("without a login keyring: under the password alone",
      scheme() == "password")

KEYRING_PASSWORD = secrets.token_hex(8)


def daemon():
    """The process id behind the Secret Service, or None. Asks the bus, not
    the service: a call to the service would start one."""
    connection = secretstorage.dbus_init()
    try:
        return Proxy(message_bus, connection).GetConnectionUnixProcessID(
            BUS_NAME)[0]
    except DBusErrorResponse as e:
        if e.name.endswith(".NameHasNoOwner"):
            return None
        raise
    finally:
        connection.close()


def wait_for(what, true):
    for _ in range(100):
        if true():
            return
        time.sleep(0.1)
    check(what, False)


def log_in():
    """What a desktop login does: a daemon with the login keyring open. The
    one before it (the app made the bus start one) is stopped first."""
    running = daemon()
    if running:
        os.kill(running, signal.SIGTERM)
        wait_for("the old keyring daemon stopped", lambda: not daemon())
    done = subprocess.run(["gnome-keyring-daemon", "--unlock",
                           "--components=secrets"], input=KEYRING_PASSWORD,
                          text=True, capture_output=True, timeout=30)
    check("the keyring daemon started", done.returncode == 0)
    wait_for("the keyring daemon is on the bus", daemon)
    connection = secretstorage.dbus_init()
    try:
        check("the login keyring is open", not
              secretstorage.get_collection_by_alias(
                  connection, "default").is_locked())
    finally:
        connection.close()


log_in()
account = accounts.unlock("ci", PASSWORD)
check("an unlock adds the device key", scheme() == "device")
check("and the user is to be told", account.keyring_notice_due)
(found,) = items()
check("one item, with its label", found[0] == device_key.label("ci"))
accounts.unlock("ci", PASSWORD).change_password(PASSWORD)
check("the key is reused", items() == [found] and scheme() == "device")
try:
    accounts.unlock("ci", PASSWORD + "x")
    check("a wrong password is refused", False)
except account_crypto.CryptoError as e:
    check("a wrong password is refused", str(e).startswith("Wrong master"))

log_in()
accounts.unlock("ci", PASSWORD)
check("the key is there after the next login",
      items() == [found] and scheme() == "device")

lock()
started = time.monotonic()
reason = needs_kit()
check(f"locked: says so ({reason})",
      bool(reason) and time.monotonic() - started < device_key.CALL_SECONDS)
accounts.unlock("ci", PASSWORD, new.secret_key_text)
check("the Emergency Kit opens it meanwhile", scheme() == "password")
check("no key is made in a locked keyring",
      secret_store.protect_with_device(b"k" * 16, "other", PASSWORD) is None)

log_in()
accounts.unlock("ci", PASSWORD)
check("with the keyring open again, the same key is used",
      items() == [found] and scheme() == "device")
print("done")
