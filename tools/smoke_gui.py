"""
Start the real app on a display, unlock a throwaway SecretSpace 3 account, copy
a password, and save screenshots -- the check that the unit tests cannot
make.

CI runs it under a virtual display:

    xvfb-run -s "-screen 0 1280x800x24" python tools/smoke_gui.py OUT_DIR

It writes login.png, main.png, settings.png and entry.png to OUT_DIR, and
list-*.png: the list of ~60 entries in two vaults, dark and light (All
vaults with each row's vault name, one vault without, a selected row, the
list scrolled to the middle, the last entry picked with the keyboard). It
exits non-zero if a step failed. It never touches a real vault: everything
lives in a temporary folder.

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
import appconfig                                               # noqa: E402
import clipboard                                               # noqa: E402
import vault                                                   # noqa: E402
from gui import PasswordManagerGUI, make_root                  # noqa: E402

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
    # A list long enough to scroll: ~60 entries in two vaults, some with a
    # note or a 2FA code (the marks under the name).
    for n in range(32):
        vault.add_account(data, f"Service {n:02d}.example", f"user{n}",
                          "pw", notes="note" if n % 4 == 0 else "")
    account.save_vault(data)
    work = account.create_vault("Work").hex
    file = account.vault_file(work)
    work_data = file.load()
    for n in range(26):
        vault.add_account(work_data, f"Work tool {n:02d}", f"alice.w{n}", "pw",
                          totp="JBSWY3DPEHPK3PXP" if n % 5 == 0 else "")
    file.save(work_data)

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
        root.after(300, step_list)

    def step_list():
        """The list on a real display (5.1.4: only the rows on screen are
        built), dark and light, each view saved as a picture."""
        import entry_list
        from gui import ALL_VAULTS
        from theme import apply_appearance
        lst = app.entry_list
        rows = lambda: [s.row for s in lst.slots if s.row is not None]
        check("the list has all 61 entries", len(lst.items) == 61)
        check("only the rows on screen are built",
              0 < len(rows()) < 40 and len(rows()) <= len(lst.rows_on_screen())
              + entry_list.SPARE_ROWS)
        middle = len(lst.items) * lst._slot_height() // 2

        def all_vaults():
            app._on_vault_pick(ALL_VAULTS)
            check("All vaults shows each row's vault name",
                  all(r.where_label.winfo_manager() for _, _, r in
                      lst.rows_on_screen()))

        def one_vault():
            app._on_vault_pick("Work")
            check("one vault shows no vault name",
                  not any(r.where_label.winfo_manager() for _, _, r in
                          lst.rows_on_screen()))

        def pick_third():
            lst.scroll_to(0)
            app._select(lst.items[2]["id"])
            check("the picked row is painted selected",
                  [e for _, e, r in lst.rows_on_screen() if r.selected]
                  == [lst.items[2]["id"]])

        def to_middle():
            lst.scroll_to(middle)
            check("scrolled to the middle", lst.offset > 0
                  and lst.rows_on_screen()[0][0] > 0)

        def to_end():
            lst.view.focus_set()
            lst.move_selection("end")
            check("End picks the last entry and shows it",
                  lst.rows_on_screen()[-1][1] == lst.items[-1]["id"]
                  == app._selected_id)

        shots = []
        for mode in ("dark", "light"):
            shots += [
                (lambda m=mode: ctk.set_appearance_mode(m), None),
                (all_vaults, f"list-all-vaults-{mode}.png"),
                (pick_third, f"list-selected-{mode}.png"),
                (to_middle, f"list-scrolled-middle-{mode}.png"),
                (one_vault, f"list-one-vault-{mode}.png"),
                (to_end, f"list-end-key-{mode}.png"),
            ]
        shots.append((lambda: (apply_appearance(appconfig.appearance()),
                               app._on_vault_pick(ALL_VAULTS)), None))

        def run(i=0):
            if i == len(shots):
                app.settings_dialog()
                root.after(1500, step_settings)
                return
            act, name = shots[i]
            act()
            if name:
                root.after(400, guarded(lambda: (
                    check(name, screenshot(root, os.path.join(out_dir, name))),
                    run(i + 1))))
            else:
                root.after(400, guarded(lambda: run(i + 1)))
        run()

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
    step_list = guarded(step_list)
    step_settings = guarded(step_settings)
    step_entry = guarded(step_entry)
    root.after(2000, guarded(step_login))
    root.after(90000, root.destroy)              # never hang CI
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
