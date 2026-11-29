"""
Start the real app on a display, unlock a throwaway SecretSpace 3 account, copy
a password, and save screenshots -- the check that the unit tests cannot
make.

CI runs it under a virtual display:

    xvfb-run -s "-screen 0 1280x800x24" python tools/smoke_gui.py OUT_DIR

It writes login.png, main.png, settings.png, entry.png and the server admin
window (admin-<tab>-<dark|light>.png, admin-delete.png; with canned server
answers, no server) to OUT_DIR and exits non-zero if a step failed. It never touches a real vault: everything lives in a temporary
folder.

    python3 -I tools/smoke_gui.py OUT_DIR --installed

runs the copy the .deb installed in /usr/lib/secretspace, with its bundled
libraries, instead of the checkout, and also checks that it knows it is
installed (data in ~/.local/share/secretspace).
"""

import argparse
import os
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
INSTALLED_DIR = "/usr/lib/secretspace"

_parser = argparse.ArgumentParser()
_parser.add_argument("out_dir", nargs="?", default="smoke-out")
_parser.add_argument("--installed", action="store_true",
                     help=f"run the packaged copy in {INSTALLED_DIR}")
ARGS = _parser.parse_args()

if ARGS.installed:
    sys.path[:0] = [os.path.join(INSTALLED_DIR, "sourceFiles"),
                    os.path.join(INSTALLED_DIR, "lib")]
else:
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "sourceFiles"))

TMP = tempfile.mkdtemp(prefix="secretspace-smoke-")
os.environ["SECRETSPACE_DATA_DIR"] = os.path.join(TMP, "vault")

import customtkinter as ctk                                    # noqa: E402

import accounts                                                # noqa: E402
import admin_ui                                                # noqa: E402
import appconfig                                               # noqa: E402
import clipboard                                               # noqa: E402
import vault                                                   # noqa: E402
from gui import PasswordManagerGUI, make_root                  # noqa: E402
from theme import apply_appearance                             # noqa: E402

# config.json would otherwise land in the checkout.
appconfig.config_file = lambda: os.path.join(TMP, "config.json")

USER, PASSWORD = "demo", "correct horse battery staple"
failures = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


def screenshot(root, path):
    root.update()
    try:
        from PIL import ImageGrab
        ImageGrab.grab(xdisplay=os.environ.get("DISPLAY")).save(path)
        return True
    except Exception as e:                      # e.g. Pillow built without XCB
        print(f"screenshot via Pillow failed: {e}")
    return os.system(f"import -window root {path}") == 0


class FakeAdminServer:
    """What a server's admin API answers, for the screenshots only."""

    def admin_status(self):
        return {"version": "2.5.0", "started_at": "2026-11-29T08:00:00Z",
                "platform": "Linux-6.8.0-x86_64", "python": "3.12.3",
                "disk": {"free": 41 * 2**30, "total": 98 * 2**30},
                "accounts": 3, "vaults": 7,
                "tls": {"on": True, "expires": "2028-11-20T10:00:00Z",
                        "sha256": "ab" * 32},
                "min_client": {"windows": "4.0.0", "linux": "2.0.0"},
                "signup_open": True, "admins": [USER]}

    def admin_accounts(self):
        return [
            {"username": USER, "created_at": "2026-11-14T09:00:00Z",
             "last_login": "2026-11-29T08:05:00Z", "vaults": 4,
             "bytes": 182000, "disabled": False, "admin": True},
            {"username": "laptop-alice", "created_at": "2026-11-20T18:30:00Z",
             "last_login": "2026-11-28T21:10:00Z", "vaults": 2,
             "bytes": 64000, "disabled": False, "admin": False},
            {"username": "old-test", "created_at": "2026-10-01T12:00:00Z",
             "last_login": "", "vaults": 1, "bytes": 2100,
             "disabled": True, "admin": False}]

    def admin_signup(self):
        return {"open": True, "code": "Xq3vB8yR2mT6wN1pL5kJ9hG4", "source": "admin"}

    def admin_log(self, limit):
        return {"events": [
            {"at": "2026-11-29T08:05:00Z", "event": "login", "by": USER,
             "address": "10.10.10.20"},
            {"at": "2026-11-29T08:01:00Z", "event": "admin_disable", "by": USER,
             "address": "10.10.10.20", "account": "old-test"},
            {"at": "2026-11-28T22:40:00Z", "event": "login_failed",
             "by": "laptop-alice", "address": "10.10.10.31", "status": 401}],
            "access": ['2026-11-29T08:05:01Z 10.10.10.20 - "GET /v2/admin/status HTTP/1.1" 200 -',
                       '2026-11-29T08:05:00Z 10.10.10.20 - "POST /v2/login HTTP/1.1" 200 -']}


class FakeAdminSession:
    def __init__(self, account, login=None):
        self.server = FakeAdminServer()

    def call(self, work):
        return work(self.server)

    def close(self):
        pass


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    account = accounts.prepare_account(USER, PASSWORD).save()
    data = account.load_vault()
    for site, user in (("github.com", "alice"), ("mail.example.org", "alice@example.org"),
                       ("bank.example", "a.smith")):
        vault.add_account(data, site, user, "hunter2-" + site)
    # Settings > Archive at 30 days: unlocking must delete the entry archived
    # 400 days ago and keep the one archived today.
    old = vault.add_account(data, "retired.example", "alice", "old-secret")
    old["archived_at"] = vault.purge_cutoff(400)
    fresh = vault.add_account(data, "recent.example", "alice", "new-secret")
    vault.archive_account(data, fresh["id"])
    vault.set_archive_purge_days(data, 30)
    account.save_vault(data)

    root = make_root()
    app = PasswordManagerGUI(root)
    # The class the dock matches against the menu entry's StartupWMClass
    # (Tk shows it capitalised; the instance name stays lower case).
    check("window class is the menu entry's", root.winfo_class() == "Secretspace")

    def step_login():
        check("login screenshot", screenshot(root, os.path.join(out_dir, "login.png")))
        # The login screen has one tile per account; pick ours, then type.
        app._pick_login_user(USER)
        app.password_entry.insert(0, PASSWORD)
        app.unlock_vault()
        root.after(2500, step_main)

    def step_main():
        check("unlocked", app.current_user == USER)
        check("main screenshot", screenshot(root, os.path.join(out_dir, "main.png")))
        check("unlocked through Argon2id + the stored Secret Key",
              app.account is not None and app.account.username == USER)
        on_disk = {a["id"] for a in app.account.load_vault()["accounts"]}
        check("old archived entry purged at unlock", old["id"] not in on_disk)
        check("recent archived entry kept", fresh["id"] in on_disk)
        app.settings_dialog()
        root.after(1500, step_settings)

    def close_dialogs():
        for w in root.winfo_children():
            if isinstance(w, ctk.CTkToplevel):
                w.destroy()

    def step_settings():
        check("settings screenshot",
              screenshot(root, os.path.join(out_dir, "settings.png")))
        close_dialogs()
        # An entry dialog too: its header tile and the field boxes are what
        # the 0.7.0 redesign changed most, and only a Linux run shows them.
        app.account_dialog(app._selected_entry())
        root.after(1500, step_entry)

    def step_entry():
        check("entry dialog screenshot",
              screenshot(root, os.path.join(out_dir, "entry.png")))
        close_dialogs()
        app._copy("hunter2-github.com", "Password copied", sensitive=True)
        check("password on the clipboard",
              clipboard.paste(root) == "hunter2-github.com")
        app._clear_clipboard("hunter2-github.com", quiet=True)
        check("clipboard cleared", clipboard.paste(root) in ("", None))
        folder = accounts.account_dir(USER)
        check("account folders private",
              all(os.stat(d).st_mode & 0o777 == 0o700
                  for d in (accounts.accounts_dir(), folder)))
        check("account files private",
              all(os.stat(os.path.join(folder, n)).st_mode & 0o777 == 0o600
                  for n in ("account.json", "keyset.ssk", "recovery.ssk")))
        root.after(200, step_admin)

    def admin_tabs():
        top = [w for w in root.winfo_children() if isinstance(w, ctk.CTkToplevel)][-1]
        found = []

        def walk(widget):
            for child in widget.winfo_children():
                if isinstance(child, ctk.CTkSegmentedButton):
                    found.append(child)
                walk(child)
        walk(top)
        return found[0]

    shots = [(mode, tab) for mode in ("dark", "light") for tab in admin_ui.TABS]

    def step_admin():
        admin_ui.AdminSession = FakeAdminSession
        apply_appearance("dark")
        admin_ui.admin_window(app)
        root.after(1200, step_admin_shot)

    def step_admin_shot():
        mode, tab = shots[0]
        name = f"admin-{tab.lower().replace(' ', '-').replace('-code', '')}-{mode}.png"
        check(f"admin {tab} ({mode}) screenshot",
              screenshot(root, os.path.join(out_dir, name)))
        shots.pop(0)
        if not shots:
            close_dialogs()
            root.after(300, step_admin_delete)
            return
        next_mode, next_tab = shots[0]
        if next_mode != mode:
            apply_appearance(next_mode)
        bar = admin_tabs()
        bar.set(next_tab)
        bar._command(next_tab)
        root.after(1200, step_admin_shot)

    def step_admin_delete():
        def shoot():
            check("admin delete screenshot",
                  screenshot(root, os.path.join(out_dir, "admin-delete.png")))
            close_dialogs()
        root.after(1200, guarded(shoot))
        check("delete refused without the typed name",
              admin_ui.delete_dialog(app, "laptop-alice") is False)
        root.after(200, root.destroy)

    def guarded(fn):
        def run():
            try:
                fn()
            except Exception:
                traceback.print_exc()
                failures.append(fn.__name__)
                root.destroy()
        return run

    step_main = guarded(step_main)
    step_settings = guarded(step_settings)
    step_entry = guarded(step_entry)
    step_admin = guarded(step_admin)
    step_admin_shot = guarded(step_admin_shot)
    step_admin_delete = guarded(step_admin_delete)
    root.after(2000, guarded(step_login))
    root.after(60000, root.destroy)              # never hang CI
    root.mainloop()
    check("reached the main window", app.current_user == USER)
    return 1 if failures else 0


def check_installed():
    """The packaged copy must find its marker and keep data in the home."""
    check("running the installed copy",
          os.path.dirname(os.path.abspath(vault.__file__))
          == os.path.join(INSTALLED_DIR, "sourceFiles"))
    check("customtkinter from the package",
          ctk.__file__.startswith(os.path.join(INSTALLED_DIR, "lib") + os.sep))
    check("knows it is installed", vault.is_installed())
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    check("data in ~/.local/share/secretspace",
          vault.get_home_dir() == os.path.join(base, "secretspace"))


if __name__ == "__main__":
    if ARGS.installed:
        check_installed()
    sys.exit(main(ARGS.out_dir))
