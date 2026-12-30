# Contributing to SecretSpace

Thank you for your interest in SecretSpace. Questions, bug reports, ideas and
code are all welcome. SecretSpace is a one-person project, so answers can take
a while; please be patient.

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Questions

Ask in this repository's **Discussions** tab. Each SecretSpace app has its own
Discussions, so ask in the repository of the app you use.

## Bugs and ideas

Open an **issue** with one of the templates (bug report or feature request).
Search the existing issues first; adding to one that is already there helps
more than a new one.

## Never share real secrets

SecretSpace holds passwords, so please be careful in everything you post:

- **Never** paste real passwords, 2FA secrets, Secret Keys, recovery phrases,
  vault files, account folders, server stores, tokens or certificates' private
  keys, yours or anyone else's.
- Use a test account with made-up entries to show a problem.
- Check screenshots and logs before you post them. Remove usernames, server
  addresses and anything personal you do not want to be public.

## Security problems

Do **not** report a security problem in an issue, a discussion or a pull
request. Follow [SECURITY.md](SECURITY.md): report it privately through the
repository's **Security** tab.

## Pull requests

1. **Fork** the repository and make a **branch** for your change.
2. Keep to **one change per pull request**. A small, focused pull request is
   much easier to review than a large one.
3. For a larger change, open an issue or a discussion first, so we can agree
   on the approach before you spend time on it.
4. Add or update **tests** for what you change. **All tests must pass**, on
   your machine and in the pull request's checks.
5. Update the README if your change affects what users see or do.
6. Describe in the pull request what you changed and why, and how you tested
   it.

**Licence.** This repository is under the GNU General Public License (see
[LICENSE](LICENSE)). By sending a pull request you agree that your
contribution is published under the same licence.

## Style

- Match the code around your change: its naming, its layout, its way of
  writing comments and messages.
- User-facing text is plain English with short sentences.
- Do not add a dependency without a good reason. Each new library is more code
  to trust in a password manager.
- Do not weaken a security check to make something work. If a check is in your
  way, explain why in the pull request.

## Versions across the apps

The SecretSpace apps (Windows, Linux, Android, iPhone) and the servers
(Windows, Linux) share **one version number** (6.x). Apps and a server with the
same major and minor version (x.y) always work together; the Compatibility
section of each README says which other combinations do. The browser extension has its
own version and talks only to the desktop app. A change to a shared format or to
the sync protocol usually needs matching changes in the other repositories;
say so in your pull request, and the maintainer will coordinate it.

## This repository

The Linux desktop app, in Python (CustomTkinter). You need Python 3.10 or newer
and Tk; CI tests 3.10, 3.12 and 3.13 on Ubuntu.

```bash
sudo apt install python3-tk python3-venv
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q          # the tests (sourceFiles/tests, deb/tests); headless: xvfb-run -a ...
.venv/bin/python sourceFiles/gui.py    # run the app from source
python3 deb/build_deb.py               # build the .deb into build/ (on Ubuntu or Debian)
```

- Running from source keeps its data beside `sourceFiles/`, not in
  `~/.local/share/secretspace`. The tests never touch a real vault.
- `SECRETSPACE_PQ_BACKEND=fallback` runs the post-quantum code on the bundled
  pure-Python libraries, as on Ubuntu 22.04 and 24.04.
- Libraries bundled into the .deb are pinned by hash in `deb/vendor.txt`.
- Most modules are shared with SecretSpace-Client-Windows. A fix to shared
  logic (vault, sync, importers, cryptography) belongs in both repositories.
- `sourceFiles/tests/sync_server/` is a copy of the server for the sync tests
  (`sync_server_old/`: those of 5.1.7 and 5.4.0, which stay as they are);
  refresh it when the server changes.
