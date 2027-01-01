# SecretSpace for Linux

[![Latest release](https://img.shields.io/github/v/release/usermaneGermane/SecretSpace-Client-Linux?label=release)](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/latest)
[![Licence](https://img.shields.io/github/license/usermaneGermane/SecretSpace-Client-Linux?label=licence)](LICENSE)
[![tests](https://img.shields.io/github/actions/workflow/status/usermaneGermane/SecretSpace-Client-Linux/tests.yml?branch=main&label=tests)](https://github.com/usermaneGermane/SecretSpace-Client-Linux/actions/workflows/tests.yml)
![Platform: Ubuntu 22.04+ | Debian 12+](https://img.shields.io/badge/platform-Ubuntu%2022.04%2B%20%7C%20Debian%2012%2B-blue)

**SecretSpace is an open-source password manager, and this is its app for
Linux.** Your vaults are encrypted on your own PC and it works offline,
with no online account; if you want your devices in step, or a vault shared
with other people, it syncs through a SecretSpace server you run yourself.
Vault keys are protected with post-quantum encryption, and the same account
opens on Linux, Windows, Android and iPhone.

| | |
|---|---|
| ![The main window, dark, with made-up test data](docs/screenshots/main-dark.png) | ![Browser autofill on a demo page: the SecretSpace list in a login field](docs/images/browser-autofill.png) |

**Install** with apt, on Ubuntu 22.04 or newer or Debian 12 or newer:

```bash
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://usermanegermane.github.io/SecretSpace-apt/secretspace.gpg \
  | sudo tee /etc/apt/keyrings/secretspace.gpg > /dev/null
echo "deb [signed-by=/etc/apt/keyrings/secretspace.gpg] https://usermanegermane.github.io/SecretSpace-apt stable main" \
  | sudo tee /etc/apt/sources.list.d/secretspace.list
sudo apt update
sudo apt install secretspace
```

Or a `.deb` from Releases: see [Installing it](#installing-it).

| SecretSpace app | Repository | How you get it |
|---|---|---|
| Windows | [SecretSpace-Client-Windows](https://github.com/usermaneGermane/SecretSpace-Client-Windows) | installer from Releases |
| **Linux** | **SecretSpace-Client-Linux** (this one) | apt, or a .deb from Releases |
| Android | [SecretSpace-Android](https://github.com/usermaneGermane/SecretSpace-Android) | APK from Releases |
| iPhone | [SecretSpace-iOS](https://github.com/usermaneGermane/SecretSpace-iOS) | work in progress: build it yourself |
| Browser extension (Chrome, Edge, Brave, Firefox) | [SecretSpace-Browser](https://github.com/usermaneGermane/SecretSpace-Browser) | fills from the Windows or Linux app |
| Sync server for Windows | [SecretSpace-Server-Windows](https://github.com/usermaneGermane/SecretSpace-Server-Windows) | installer from Releases (optional) |
| Sync server for Linux | [SecretSpace-Server-Linux](https://github.com/usermaneGermane/SecretSpace-Server-Linux) | apt, or a .deb from Releases (optional) |

## SecretSpace and other password managers

A rough guide to a few facts side by side (December 2026). They
change, so check each project's own website before you choose.

| | SecretSpace | Bitwarden | KeePassXC | 1Password |
|---|---|---|---|---|
| Open source | yes (GPL-3.0) | yes (GPL-3.0 and AGPL-3.0; some parts under its own licence) | yes (GPL) | no |
| Sync between devices | optional, through a server you run yourself | Bitwarden's cloud, or a server you host yourself | no server: you sync the database file yourself | 1Password's cloud |
| Online account needed | no: the account lives on your device | yes | no | yes |
| Platforms | Windows, Linux, Android, iPhone (in progress), browser extension | Windows, macOS, Linux, Android, iOS, browser extensions, web | Windows, macOS, Linux, browser extension; phones through other KeePass apps | Windows, macOS, Linux, Android, iOS, browser extensions, web |
| Price | free | free plan and paid plans | free | paid subscription |

**Help and contributing:** [questions and ideas (Discussions)](https://github.com/usermaneGermane/SecretSpace-Client-Linux/discussions) · [reporting a security problem](SECURITY.md) · [contributing](CONTRIBUTING.md) · [what changed in each version](CHANGELOG.md).

## In more detail

A desktop password manager that you run entirely yourself. Your passwords
are in encrypted vaults on your own PC (AES-256-GCM; the key comes from your
master password and a Secret Key, through Argon2id). There is no online
service behind it: it works offline, and if you want several devices in
step, or a vault shared with other people, you run the sync server yourself,
on your own hardware. (The one other address it can contact is github.com,
to see whether a newer version is out — only when you ask it to; see
[Updates](#updates).)

**This README describes SecretSpace 5 for Linux** (5.3.2): SecretSpace 4
made [post-quantum only](#secretspace-50-post-quantum-only), the same
release as SecretSpace for Windows 5.0.0 (less Windows Hello); in 5.1
[server admin moved to the server's web page](#new-in-51-server-admin-moved-to-the-servers-web-page),
as in SecretSpace for Windows 5.1.0; in 5.2
[browser autofill](#new-in-520-browser-autofill) (Chrome, Edge, Brave, Firefox);
from 5.2.1 the [Address field](#new-in-521-the-address-field-takes-ssh-sftp-and-rdp)
also takes `ssh://`, `sftp://` and `rdp://` (copy only: never opened, never
autofilled); 5.3.0 has [a new look](#new-in-530-the-new-look), 5.3.1
[a clearer window for AI agents' requests](#new-in-531-a-clearer-ai-approval-window),
and 5.3.2 [a small window for Check now](#new-in-532-check-now-opens-a-small-window). From 5.0
every SecretSpace app and server has the same version number. Coming from 1.x? Read
[Upgrading from 1.x](#upgrading-from-1x) first: your account is converted
the first time you unlock it. Coming from 0.x? Read
[Upgrading from 0.x](#upgrading-from-0x). The 0.x line — one vault file per
user, last release
[0.11.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.11.0) —
is finished; its README is on the branch
[`release-0.x`](https://github.com/usermaneGermane/SecretSpace-Client-Linux/tree/release-0.x).

It installs with apt (or from a `.deb`) on Ubuntu 22.04 or newer, or runs
from source. CI tests it on Ubuntu 22.04 and 24.04 on a virtual display,
and 2.2.0 has been used on an Ubuntu desktop with a real account.

| Light | Dark |
|---|---|
| ![The main window, light](docs/screenshots/main-light.png) | ![The main window, dark](docs/screenshots/main-dark.png) |
| ![The members of a shared vault](docs/screenshots/members-light.png) | ![The unlock screen](docs/screenshots/login-dark.png) |

*Pictures of SecretSpace for Linux 5.3.0 (the members of a shared vault: 2.3) with made-up test data.*

| Repository | What it holds |
|---|---|
| [SecretSpace-Client-Windows](https://github.com/usermaneGermane/SecretSpace-Client-Windows) | the app for Windows |
| **SecretSpace-Client-Linux** (this one) | the app for Linux |
| [SecretSpace-Server-Windows](https://github.com/usermaneGermane/SecretSpace-Server-Windows) | the sync server for Windows, with an installer |
| [SecretSpace-Server-Linux](https://github.com/usermaneGermane/SecretSpace-Server-Linux) | the sync server for Linux, run by systemd |

**The same as on Windows.** The account and vault files, the sync protocol
and the features match SecretSpace for Windows (see the version table under
*What is different from Windows*): 1.0.0 = Windows 3.0.0, 1.1.0 =
Windows 3.1.0, 2.0.0 = Windows 4.0.0, and from 5.0.0 the numbers are
the same. An account moves
between a Windows PC and a Linux PC through the server, and both sync with
either server.

## What SecretSpace is

1.0.0 is the same release as [SecretSpace for Windows
3.0.0](https://github.com/usermaneGermane/SecretSpace-Client-Windows#what-secretspace-3-is), whose README
describes each part in full:

- **Accounts** instead of one vault file per user, with a **Secret Key**
  (in your Emergency Kit) and a **12-word recovery phrase**; the key comes
  from the master password and the Secret Key through Argon2id.
- **Several vaults** in one account (*Vaults* above the list), each with its
  own key.
- **Sync** through your own SecretSpace Server **6.0.0** or newer
  (*Settings → Sync and server → Set up…*; on another device *Sign in from a server*).
  Every change is synced by itself *(6.0.1)*, and the **Sync** button does it
  at once.
- **Changing the server's address or certificate:** *Settings → Sync and server →
  Edit…* has them filled in; change one or both, *Save & sync*. No need to
  disconnect and no token (the token only creates an account on a server).
- **HTTPS** once the server has it (its `tls` command): copy the server's
  `server.crt` here, then in *Settings → Sync and server → Edit…* change `http://` to
  `https://` — same address and port — and choose that file as the
  certificate file. It is the same server, so every vault keeps its sync
  state; the app trusts that certificate only.
  The account and its vaults are files on this PC, so they open with no
  network at all.
- **Sharing a vault** with other accounts of the same server (*Vaults →
  Members*: owner, editor or reader, a fingerprint check before the first
  share, and *Remove* gives the vault a new key and takes the copy off the
  removed member's devices at their next sync). Vault keys are signed, so
  a dishonest server cannot slip in a key of its own. A new key goes only to
  members you shared this vault with or confirmed on this PC; *Check the
  members of this vault* in **Vaults** means the server names someone else.
- **The server does not decide about your vaults.** A vault you made or own
  that the server no longer has stays on this PC, marked *Not on the server
  any more*: put it back or delete it, as you like.
- **Who changed what** (*Vaults → Activity*), a signed record in every
  vault — never of who viewed or copied a password.
- **Recovery:** *Forgot your master password?* on the login screen opens the
  account with the 12-word phrase, sets a new password and makes a new
  phrase.
- **Importing 0.x / 2.x vaults** with their history and archive.

Not in 1.0: a company setup (admin console, invites), adding someone before
they have an account, and moving an entry between vaults. (Moving came in a
later version, and so did *Sync when I unlock* and *Sync after every change*.)

On Linux:

- **The Secret Key is locked with your master password and a key in your
  login keyring** (5.3.6; GNOME Keyring, KWallet), so a copy of the account
  folder does not open on another PC and gives nothing to guess the master
  password against. (A copy of your whole home folder also holds the
  keyring, which is locked by your Linux login password.) **Keep your
  Emergency Kit:** you need it if the login keyring is lost, for example
  after your Linux login password was reset.
  Without a login keyring that can be used, the Secret Key is kept under the
  master password alone, as before 5.3.6: a copy of the folder then opens
  with the master password, so keep your backups private. The same goes for
  backups made before 5.3.6.
- **After a recovery the account gets a new Secret Key** (the stored one is
  sealed under the forgotten password): save the new Emergency Kit the
  recovery shows you.
- The account folders are `700` and their files `600`, like the vault
  folder; a saved Emergency Kit is `600` too.
- *Settings → Backup and export → Backup → Open folder* opens the folder with `xdg-open`.

| File | What it is |
| --- | --- |
| `accounts/<name>/account.json` | your username, the personal vault's id, the server's address and the Secret Key as this PC keeps it (under your master password and the key in your login keyring); sealed under a key from your personal vault: the vaults' names, the contacts and the settings *(5.3.7)* |
| `accounts/<name>/keyset.ssk` | the account's keys, under master password + Secret Key |
| `accounts/<name>/recovery.ssk` | the same keys, under the 12-word recovery phrase |
| `accounts/<name>/vaults/<id>.ssv` | one vault's entries (+ `.bak`) |

They sit beside the `vault` folder described under *Where your data lives*,
which holds 0.x vaults and is only read, for *Import*.

## New in 6.0.1: syncs by itself

- **A sync after every change.** Three seconds after you add, edit, archive, restore, delete, move or import something, SecretSpace syncs by itself. It does so quietly: only the *Synced* time moves on. *Settings → Sync and server → Sync after every change*, on until you turn it off, on this PC only.
- **It never asks in the middle of your work.** When the same entry was changed on two devices, the question waits until you press **Sync**. When the server cannot be reached, the status says *Not synced yet, will try again*, and SecretSpace tries again every five minutes and after the next unlock.
- **No edit is lost to a sync.** Something you saved while a sync was running could be overwritten by what the sync brought. That is fixed for every sync, also the one behind the button.
- **Log out of this device** takes the place of *Delete this account* for an account on a server (*Settings → Backup and export*). It syncs first. If something is only on this PC, it says what would be lost before anything is removed. The account stays on your server and on your other devices.
- **Changed your master password on another device?** After a wrong master password the login screen offers **Changed it on another device?**: enter the new one, and SecretSpace gets it from your server. It may ask for the old one too, or for the Secret Key. You no longer have to remove the account and sign in again.

The server stays on 6.0.0 and the browser extension on 5.4.0.

**When it syncs.** By itself, three seconds after the last change you made, and
whenever you press **Sync**. *Settings → Sync and server* has two switches, both
for this PC only: *Sync after every change* (on until you turn it off) and
*Sync when I unlock* (off until you turn it on), which also brings what your
other devices changed. While the server cannot be reached, the status next to
your account's name says *Not synced yet, will try again*. When the server
refuses the login, SecretSpace says so once and does not try again by itself
until the next unlock or until you press **Sync**.

**Log out of this device** *(6.0.1)*. *Settings → Backup and export → Log out…*
removes an account that is on a server from this PC. It asks for the master
password, syncs, and compares every vault with the server's. Is something only
on this PC, or did the sync fail, then it says what would be lost and removes
nothing until you choose **Log out anyway**. To come back, *Sign in from a
server* with your Secret Key.

**The master password was changed on another device** *(6.0.1)*. This PC still
knows the old one. Enter the new one, and after the refusal choose **Changed
it on another device?**: SecretSpace gets the change from your server. What
you had not synced yet is still there and goes up afterwards. SecretSpace may
ask for the old master password too, as the Secret Key kept on this PC opens
with it, or for the Secret Key from your Emergency Kit instead. If the account
was recovered with its 12 words and got a new Secret Key, enter that one.

## New in 6.0.0: a login for one server only

**Update the server and every device.** SecretSpace 6.0 syncs only with SecretSpace Server 6.0 or newer, and that server takes only apps from 6.0 on. Until both are updated a sync says so and changes nothing. Your vaults open as always.

- **A login is now good for one server only.** The app signs which server it is really connected to, and the server checks that. What this app sends to one server is of no use at another.
- **A new master password and a recovery are signed too**, by your account's own key, which only your devices have.
- **Your account moves by itself** at the first sync with 6.0. There is nothing to type and nothing to choose. The other devices need no new sign-in.
- **SecretSpace does not go back to the old login.** If a server says that it does not know your login any more, the app stops and asks you. That is right only when the server's admin put back a backup from before 6.0; then choose **Register again**. If nobody did, choose **Cancel**.
- **Behind a reverse proxy** the server's admin enters the address you use, once. Until then the app shows what the server says about it.

How it works is in the Windows app's README, under [Logging in to the
server](https://github.com/usermaneGermane/SecretSpace-Client-Windows#logging-in-to-the-server-600):
it is the same here. The signature is Ed25519, which every Ubuntu's
`cryptography` has.

## New in 5.4.0: a security release

A review of the whole of SecretSpace found weak points, and this version fixes them. We know of nobody who used them. **Please update every device and the server.**

- **A sync server can no longer slip a stranger into a shared vault.** A vault's new key now goes only to people you confirmed for that vault on this computer. For a vault you shared before 5.4 SecretSpace asks once, under *Vaults*: **Check the members of this vault**. Compare the fingerprint with each person, or remove them.
- **A sync server can no longer make this app delete your own vaults**, hand back an old key or an old password, or replace your recovery copy with a false one. A vault of yours that disappears from the server stays on this computer, and you choose: put it back, or delete it.
- **AI agents:** the window shows the exact program that will run, and that file is the one that runs. A program in the current folder never takes the place of the one you meant. *Allow* waits until you have seen the end of a long command, and secrets are also taken out of encoded output.
- **Exporting without a password asks for your master password first.**
- **Smaller things:** no redirects are followed with your login, answers of a server have a size limit, only you can open the app's local connections, and the releases are built from fixed versions of everything they use.

## New in 5.3.10: the entry list scrolls cleanly, however fast

The whole entry list is now drawn as one picture instead of many small
windows, so a fast scroll no longer leaves pieces of rows behind. A thin line
separates the rows. A vault whose file on this computer is damaged no longer
stops the sync of the others.

## New in 5.3.9: one vault that fails no longer stops the sync

A sync used to end at the first vault with a problem, and the vaults after
it were not synced. Now that vault is left alone, the others are synced, and
SecretSpace says which vault was not synced and why. A sync at unlock and
`secretspace-cli sync` do the same.

## New in 5.3.8: the entry list scrolls cleanly

Turning the mouse wheel quickly or dragging the scrollbar left rows empty
or half drawn until the list stood still. It now moves as one
piece. After a change between the light and the dark look, the old colour no
longer shows behind rows that scroll into view.

## New in 5.3.7: autofill, AI agents and names in the account file

- **Autofill** offers a login on its own site and the sites under it, no
  longer on the parent site: one saved for `login.example.com` is not offered
  on `example.com`. Missing one? Shorten the entry's address. Details:
  [browser autofill](#new-in-520-browser-autofill).
- **AI agents:** you are asked before a list of your entries is sent, and
  *Names only* leaves out the usernames and web addresses. Details:
  [AI agents](#new-in-29-ai-agents-mcp).
- **`account.json`** no longer shows vault names, contacts and settings: they
  are encrypted at your next unlock. If that part is damaged, SecretSpace
  says so and asks before it goes on without your checked contacts.
- **Post-quantum:** *Settings → Security* and `secretspace-cli status` say
  which code does it. Details:
  [Post-quantum on Ubuntu's cryptography](#post-quantum-on-ubuntus-cryptography).
- **No simple way back:** 5.3.6 and older do not open an account that 5.3.7
  has opened. Copy the account folder first if you want to be able to.

## New in 5.3.6: your Secret Key is locked to this computer

SecretSpace kept your Secret Key in the account folder under your master
password alone, so someone who copied the folder could try passwords on it.
Now it also needs a key from your login keyring (GNOME Keyring, KWallet).
This happens at your next unlock, and SecretSpace tells you once. You unlock
as before. **Keep your Emergency Kit:** you need it if the login keyring is
lost (a reset of the Linux login password can do that), or if you go back to
an older version. Without a login keyring nothing changes. Details:
*How this PC keeps your Secret Key* under
[What is different from Windows](#what-is-different-from-windows).

## New in 5.3.5: entries without a password

An entry can now be saved without a password: only its name is
needed, for a login that uses a passkey, a code by e-mail or another
sign-in, or for a note with a username. The phones (Android, iPhone)
already allowed it. Such an entry has no Password row in its details
(and no Strength), as there is no Address row without an address; on
the command line `add --no-password` saves one. Editing an entry can
remove its password too; the old one is kept in its history.
The same change as in [SecretSpace for
Windows](https://github.com/usermaneGermane/SecretSpace-Client-Windows) 5.3.5.

## New in 5.3.4: the extension from Edge Add-ons

Browser autofill also accepts the SecretSpace extension installed from
Microsoft Edge Add-ons (ID `eccjkmopnhafabfccclmionmdfmaelec`).
Nothing else changed. The same change as in SecretSpace for Windows 5.3.4.

## New in 5.3.3: the extension from the Chrome Web Store

Browser autofill also accepts the SecretSpace extension installed from
the Chrome Web Store (ID `nmgbfjeaalhmapaagdhcfhjodihjmohh`), as well as
the one loaded with *Load unpacked* (ID `jkeciohlhokpbbenpjfkdliecelbapfm`).
Nothing else changed. The same change as in SecretSpace for Windows 5.3.3.

## New in 5.3.2: Check now opens a small window

Small changes to the look; the vaults, sync and the cryptography are as in
5.3.1. The same changes as in SecretSpace for Windows 5.3.2.

- **Check now** (*Settings → About*) opens a small window instead of only
  a passing message: *Checking for a new version…* while it asks
  github.com (Close works meanwhile), then *You have the newest version*
  with the version, or *Could not reach github.com* with the reason and
  **Try again**. Esc closes it. A newer version opens the box below. The
  quiet check at start is unchanged.
- **The new-version box** says *SecretSpace 5.x.y is available. You have
  5.x.y. Installing it keeps your accounts and vaults.*, with *Later* at
  the left and **Open the download page** at the right. Nothing is
  downloaded or installed by the app.
- **Copy password moved into the Password row.** An open entry's header
  has only *Edit* and *Archive*; the Password row has *Copy* and *Show*,
  like the Username and Address rows' *Copy*. A copied password is still
  cleared from the clipboard after 30 seconds.

## New in 5.3.1: a clearer AI approval window

The window that asks you about an [AI agent's](#new-in-29-ai-agents-mcp)
command was redrawn to the owner's chosen mock-up ("minimal, details
folded"). The same window as in SecretSpace for Windows 5.3.1. What it
asks and what *Allow once* does are unchanged.

- **What is used, first:** the entry's letter tile and name, and under it
  the field (password, username, address, notes or 2FA code), the
  username and the vault. A request for several fields of one entry names
  them (*password and 2FA code*); a request for several entries names up
  to three of them with their fields, and counts the rest (*and 2 more*).
- **The command on one line**, quoted with `shlex.join`, as a shell reads it,
  in a monospace box; a long one wraps and scrolls in the box, it is never
  cut off. Characters that could hide something are shown as `\uXXXX`.
- **An amber warning:** refuse unless you asked for this; the command gets
  the secret and can do anything with it, and the agent sees only the
  output.
- **Show details** (folded at first): the agent's reason, in its own words
  and not checked, the folder it runs in, the command one part per line,
  and every variable with the field, entry and vault it gets.
- As before: **Refuse** at the left, *Allow once* at the right, which can
  be pressed only after a moment; *Refused in 60 s* counts down, and
  closing the window, Esc or no answer is a no. Nothing is remembered.

## New in 5.3.0: the new look

The screens were redrawn to the owner's chosen mock-ups, as in SecretSpace
for Windows 5.3.0. Only the look changed: the vaults, their format, sync
and the cryptography are as in 5.2.1, and every 5.x app works with them.

- **The list of entries** is a dense list with a thin line between the
  rows instead of a column of cards, so about twice as many fit. A row has
  no coloured letter tile any more: the name in bold, the username under
  it, and at the right when it changed and the vault it is in (a small dot
  in the vault's colour and its name). The side bar shows the vaults the
  same way, the account with *Synced 07:31* (press it to sync) and *Lock*,
  and Archive, Password generator, Import and Settings as quiet words.
- **The open entry** has a compact header: the name, one line with the
  vault and when it changed, and *Edit* and *Archive*. The fields are one
  panel of rows (Username, Password, Address, 2FA code with the seconds it
  has left), then the strength, then Notes and History. The Password row
  has *Copy* and *Show*, like the Username and Address rows' *Copy* (a
  copied password is still cleared from the clipboard after 30 seconds). In a narrow window the buttons go under
  the name, which wraps instead of being cut off.
- **The edit window** has the vault picker beside the Name (no longer
  between Cancel and Save), bold labels, and Cancel and *Save changes*
  together at the right. **The 2FA secret is now hidden like the
  password**, with *Show* beside it (it used to show in clear text while
  you edit). Showing a saved secret asks for your master password every
  time, as showing the 2FA code does; a
  secret you are typing, in a new entry or after emptying the field,
  shows without asking.
- **The unlock screen** is plain: *Unlock SecretSpace*, your accounts as
  cards (*Synced …* or *This PC only*), the master password, *Unlock*.
  Creating an account and signing in from a server are behind the
  **Add account** card.
- **Settings is a page** in the main window, with *← Back to entries* and
  its sections down the left: Security, Sync and server, AI agents (MCP),
  Browser autofill, Look, Backup and export, About. Every setting is still
  there, as a row (what it is in bold, a line of help, the control at the
  right); the windows a setting opens (such as browser autofill's
  *Configure…*) are unchanged.
- Names are bold, values semi-bold, everything else regular: the app now
  brings Manrope SemiBold too (the same font, licence and version as the
  other two).

## New in 5.2.1: the Address field takes ssh://, sftp:// and rdp://

The entry's *Web address* field is now called **Address**, and besides a web
address (`https://…`, `http://…`, or a bare `github.com/login`, which gets
`https://` put in front) it takes the address of an SSH, SFTP or
remote-desktop login: `ssh://192.168.222.133`, `ssh://user@host:2222`,
`sftp://host/path`, `rdp://10.0.0.5`. Such an address is kept as you typed
it and shown in full on the details card, with *Copy* only:

- **copy only, never opened:** SecretSpace never hands an `ssh://`,
  `sftp://` or `rdp://` address to the system (no browser, no other app is
  started by a click); only `http://` and `https://` addresses open;
- **never autofilled:** browser autofill never offers such an entry, and
  never updates its password, on any web page — not even a page on the same
  host or IP address;
- **nothing else:** any other scheme (`ftp:`, `file:`, `mailto:`,
  `javascript:` and the like) is refused, as before, and every address needs
  a host.

The stored field is unchanged (`url`, as in exports, imports, `--url` on the
command line and the AI agents' `list_entries`), so a vault stays readable by
every 5.x app. An older app shows such an address without opening it, but
its edit form will not save the entry until the address is changed, and the
browser autofill of 5.2.0 does not know the new rule: update every PC that
uses autofill to 5.2.1.

## New in 5.2.0: browser autofill

The SecretSpace extension for **Chrome, Edge, Brave and Firefox** fills your
logins from this app, and offers to save a new login or a changed password.
There is no account in the browser and no server in between: the extension
talks only to the SecretSpace app running on this PC (the browser's *native
messaging*), and passwords never leave the PC.

**Connect it, once per browser:**

1. In the app: *Settings → Browser autofill → Configure…*, turn on *Let
   browsers fill* (asks your master password) and press *Connect browsers*.
   The package already tells Firefox, Google Chrome, Chromium and Microsoft Edge where SecretSpace's helper is (system-wide host files, removed with the package); *Connect browsers* writes them for this user too, also for Brave, and for a copy run from source. Restart a browser that was open.
2. Add the extension:
   - Firefox (142 or newer): [add it from Firefox Add-ons](https://addons.mozilla.org/firefox/addon/secretspace/).
   - Chrome, Brave: [add it from the Chrome Web Store](https://chromewebstore.google.com/detail/secretspace/nmgbfjeaalhmapaagdhcfhjodihjmohh).
     It needs SecretSpace 5.3.3 or newer.
   - Edge: [add it from Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/eccjkmopnhafabfccclmionmdfmaelec).
     It needs SecretSpace 5.3.4 or newer.
3. Pair: press the SecretSpace button in the browser's toolbar, then *Pair*.
   The app shows "*Chrome wants to fill from SecretSpace*" with a four-digit
   code; press *Allow* only if the extension shows the same code. Each
   browser profile pairs once; *Settings → Browser autofill* lists the
   paired browsers, with *Remove*.

**How it fills, and what it never does:**

- **Only when you click**, never when a page loads: the SecretSpace icon in
  a login field, then an entry of its list; or the toolbar button (or
  Alt+Shift+L) and an entry there. A field you cannot see is never filled.
- **The site comes from the browser** (the address of the tab, or of the
  frame the form is in), not from anything the page says. An entry is
  offered when its address is the page's host or a parent of it: an entry
  for `example.com` (or `www.example.com`) also on `login.example.com`,
  never the other way round *(5.3.7)*. An entry for an ending that many
  owners share (`github.io`, `co.uk`) is offered on exactly that host; the
  bundled [Public Suffix List](https://publicsuffix.org) says which these
  are, and nothing is looked up online. An `http://` page
  only gets an entry whose address is `http://`. An entry whose address
  is `ssh://`, `sftp://` or `rdp://` is never offered, on any page
  *(5.2.1)*. A login form in a frame of another site is matched by that
  frame's own address.
- **Two steps:** the list has names and usernames only; the password of one
  entry goes to the page when you pick it, and only for that site. Archived
  entries are never offered.
- **2FA codes:** in a 2FA field the icon offers the code; the app asks
  your master password every time.
- **Locked?** The app comes to the front and asks you to unlock it
  (your master password); the fill goes on then.
- **Noted:** every fill is a line in an encrypted log on this device (site,
  entry, browser, time; never a value), in *Settings → Browser autofill*.
- **Paired, then sealed:** each browser profile has its own key pair; every
  message after the pairing is encrypted between the extension and the app
  (X25519, AES-GCM) with a counter and a time against replay. The helper the
  browser starts (`secretspace-cli`) only hands messages on and reads none.

**Saving and updating:**

- **When you sign in** with a login SecretSpace does not have yet, or with
  a new password (a sign-in with a known username, or a site's *change
  password* form), the SecretSpace button in the toolbar gets a mark: **+**
  to save, **↻** to update. Its window asks "*Save this login for …?*" or
  "*Update the password of …?*". Never a prompt inside the page, and
  nothing at all for a login SecretSpace just filled or already has.
- **Nothing is stored until you say so twice:** the extension sends the
  login to the app only when you press *Save* or *Update* in its window,
  and the app then shows its own window: for a save the vault (only vaults
  you may change; a vault shared with you for reading is never offered),
  the name and the username, the password not shown; for an update which
  of this site's entries gets the new password (the one with that username
  is picked). Locked? It asks you to unlock first (your master password).
- **The app's own save:** the entry is added or changed as when you edit
  it in the app: the old password stays in the entry's history, the change
  is in the vault's change log (who, when, which fields; never a value) and
  goes to the server with the next sync. An entry of another site is never
  updated. The log in *Settings → Browser autofill* notes each save and
  update (never a value).
- **Kept briefly:** what you typed stays only in the extension's memory
  (not on disk, not visible to pages) for at most five minutes, or until
  you answer or close the tab.
- **The limit:** like any password manager, this is no wall against malware
  that already runs as you: it can read what the app or the browser shows.
- **Firefox from Snap** (Ubuntu's default Firefox) cannot start helpers the
  usual way: it reaches them only through the desktop portal, and that is
  known trouble. Not tested yet. Firefox from Mozilla's own .deb or tarball,
  and Chrome, Chromium, Edge and Brave from their .deb packages, read the
  usual folders (`~/.mozilla/native-messaging-hosts`,
  `~/.config/<browser>/NativeMessagingHosts`).

## New in 5.1.4: the list is there at once, and a faster sync

The list of entries no longer fills in chunk after chunk. It builds only the
rows that fit on screen (about a dozen) and shows in them whatever entries
you scroll to, so a long account is listed at once: on 464 entries in four
vaults, unlocking to a full list took 8-17 s and now takes under half a
second, and 2000 entries cost the same. The rows look as before, and
search, sort, the vault picker, the shared mark and each row's vault name
work as before.

- **The keyboard** moves through the list once a row was clicked: Up and
  Down, Page Up and Page Down, Home and End; the picked entry is scrolled
  into view. A letter typed there goes on in the search box.
- **The list follows the selected entry:** after a save, a sync or a search
  the selected row stays where it was on screen; an entry that moved (an
  edit puts it first in *Recently modified*) is followed. Picking another
  vault starts at the top.
- **A faster sync.** A vault that changed neither here nor on the server
  since the last sync is no longer downloaded: the server's list of vaults
  (asked once per sync) says each one's revision, and when that is the
  revision this device last agreed on and nothing changed here, the vault
  is skipped. Anything else — a change on either side, a new key, other
  members, a first sync — downloads it as before, with the same result.
  And one connection now carries the whole sync, so the TLS handshake
  happens once instead of once per request (with SecretSpace Server 5.1.7;
  an older server still gets one connection per request, and works as
  before). Measured on 464 entries in four vaults over a 40 ms round trip:
  a sync with nothing to do went from 11 requests on 11 connections,
  2 MB and 1.9 s to 7 requests on one connection, 70 KB and 0.7 s; a sync
  of one edited entry from 2 MB and 2.1 s to 0.57 MB and 0.9 s.

## New in 5.1.3: faster

The same app, with less waiting on an account with many entries (measured on
464 entries in four vaults). It is the same change as in SecretSpace for
Windows 5.1.3.

- **Search, sort and the end of a sync** no longer repaint every row of the
  list: only the rows whose selection changed are painted again.
- **Saving an entry, or a sync that brought a change,** builds again only the
  rows of entries that changed, not every row of the vault.
- **Picking a vault** in the list on the left hides the rows of the others
  instead of throwing them away, so going back to *All vaults* (or to a
  vault already shown) is immediate.
- **Opening an entry** no longer builds its earlier versions:
  *Show history (N)* under *History* unfolds them.
- **A sync logs in once.** It used to log in again for every vault (a
  health check, a login and a session left open on the server each time);
  now one session serves the whole sync and is logged out at its end. A
  session that ends half-way (it expired, or another device ended it) is
  logged in again once, and the sync carries on. A shared vault's member
  list is asked for once per sync instead of twice; nothing of it is kept
  from one sync to the next.

## New in 5.1: server admin moved to the server's web page

The *Server admin* window is gone from the app (it was there from 2.12 to
5.0). The server is now managed on its own web page, which SecretSpace
Server 5.1 serves on port 443 of the same machine, with its own admin
passwords (`secretspace-setup admin password NAME` on the server); the
server's command-line administration stays as it was. It is the same
change as in SecretSpace for Windows 5.1.0.

*Settings → Sync and server → Server admin → **Open server admin page*** opens
`https://<your server>/admin` in your default browser: the host of the
account's sync address, always https, port 443 (from 5.1.2: the port
the server gives, see below). Like an entry's web
address, only an http/https address is ever handed to the browser. The app
no longer calls the server's admin API (`/v2/admin`) at all. A 5.0 app that
still has the window gets a 410 from a 5.1 server, telling it where the
page is; syncing is not affected. 5.1 works with server 5.0 and 5.1
alike: only the page needs 5.1.

**Each vault's short id (5.1.1).** The admin page lists vaults by a short
id — the first 8 characters of the vault's id, such as `4c7f7ed9` — because
a vault's name is encrypted and the server never sees it. So the
**Vaults** window shows that same id, quietly, under every vault that is on
the account's server: *Vault ID  4c7f7ed9*. Hover over it for the whole
id; click it to copy the whole id. A vault only on this PC (no server yet,
or not synced yet, or gone from the server) shows none.
`secretspace-cli vaults` adds it to each line too:
`Work  (3 entries, shared, Vault ID 4c7f7ed9)`. It is the same change as in
SecretSpace for Windows 5.1.1.

**The admin page's port (5.1.2).** The button now opens the page on the
port the server says it runs on: SecretSpace Server 5.1.6 gives it in its
`/health` reply, and the address leaves out `:port` when it is 443
(`https://<your server>:8443/admin` otherwise). When the server says its
page is off, the row says *The server's admin page is off* and its button
opens nothing. An older server does not say, and the app assumes 443 as
before. The row is there only for a server that has an admin page (one that
lists `admin-web` among its features, 5.1.0 or newer); before a sync since
the unlock has asked, pressing the button asks the server first. It is the same
change as in SecretSpace for Windows 5.1.2.

## SecretSpace 5.0: post-quantum only

From 5.0 every vault key SecretSpace writes is protected against quantum
computers, with no switch to turn on. 5.0 needs **SecretSpace Server 5.0**,
and the server takes nothing else; an older SecretSpace on another device
has to be updated to 5.0 before it can sync with that server. It is the same
as SecretSpace for Windows 5.0, and it jumps straight from 2.15 to 5.0: from
now on every SecretSpace app and server has the same version number.

- **Always on.** The 2.13 - 2.15 *Post-quantum protection* switch is gone:
  *Settings → Security → Post-quantum protection* is a status line. Your post-quantum keys are
  published at the first sync with the server (or when the account is made
  on it), if they are not there yet. An account file that had the switch
  off still opens as it is.
- **Only post-quantum wraps.** New vaults, sharing and **Change key** write
  only the hybrid wrap (X25519 + ML-KEM-768), always signed twice (Ed25519 +
  ML-DSA-65). Every change-log batch of yours gets its post-quantum seal at
  the sync.
- **Your vaults upgrade themselves.** A vault you own whose key is still
  wrapped the classic way for someone gets a new, post-quantum key at your
  sync by itself, once every member has post-quantum keys (and, since 5.4,
  is confirmed for that vault on this PC): the same as
  **Change key**, and the sync summary names it (*new post-quantum key
  for: …*). The *Upgrade to post-quantum* card in *Members* is gone.
- **Signatures are required.** A vault key signed by someone whose
  post-quantum keys this PC knows (you, once your keys are on the server,
  or a contact whose keys it holds) must carry a valid post-quantum
  signature, or it is refused. Keys from before that get theirs with their
  signer's next sync, which adds it to every copy it signed.
- **Activity.** A line is marked **· post-quantum** when its author's seal
  checks it, **· not sealed yet** (muted, not an error) when its author has
  post-quantum keys and the seal comes with their next sync, and
  **· classic** when its author has no post-quantum keys.
- **Fingerprint v2.** The fingerprint now covers all four public keys
  (X25519, Ed25519, ML-KEM-768, ML-DSA-65), in the same 6 × 4 digits, so
  it reads differently from 2.x. People you checked before stay checked:
  their post-quantum keys were vouched for by the key you compared. The
  fingerprint window says the number changed and suggests comparing once
  more.
- **Sharing** needs post-quantum keys: an account without them (an app
  older than 5.0 that never published them) cannot be added until it has
  updated to 5.0 and synced once.
- **Straight from any older version.** A device that goes from 2.x (or
  earlier) straight to 5.0 works: it reads the classic wraps it has,
  publishes its keys, signs its old keys post-quantum, seals its lines and
  upgrades the vaults it owns.
- **On Ubuntu 22.04 and 24.04** nothing extra is needed: where the system's
  `cryptography` lacks ML-KEM / ML-DSA (Ubuntu 24.04 ships 41, 22.04 3.4),
  the package's bundled kyber-py and dilithium-py do the work, as since
  2.13 (see below). CI runs the 5.0 tests on both releases with that
  fallback.

Not changed: the Secret Key and recovery phrase stay at 128 bits (about 64
bits against a quantum search, the class of AES-128).

**The connection to the server** (HTTPS) is post-quantum too where the
system allows it: the hybrid key exchange X25519MLKEM768 needs OpenSSL 3.5 or
newer on both ends. SecretSpace Server on Ubuntu 26.04 and the Windows
server and app (which bundle OpenSSL 3.5) use it, and so do iPhones with
iOS 26. On Ubuntu 22.04 / 24.04 (OpenSSL 3.0), and on Android depending on
the phone, the connection uses the classic exchange. Your vault data is
post-quantum protected either way, because it is encrypted on the device
before it travels.

## New in 2.15: post-quantum seals on the change log

Every line of a vault's **Activity** is signed by the account that made it
(Ed25519), so nobody can write a line under someone else's name. With
**Post-quantum protection** on (in 5.0 always), your lines now also get a
**seal**: at each sync, one **ML-DSA-65** signature over all of your lines that are not
sealed yet (their ids and a hash of exactly what each line says). It is the
same as in SecretSpace for Windows 4.17.

- In *Vaults → Activity*, a line checked by its author's seal shows
  **· post-quantum** next to it. For another member's lines that needs their
  checked post-quantum keys on this PC: **Check signatures** fetches them.
- A seal that does not check out is ignored, and Activity says so under the
  list; it never makes a line look forged. Whether a line is genuine is
  still decided by its own signature.
- One seal per sync, not one signature per line: about 4.4 KB per seal, at
  most 200 seals per vault, and a seal goes once none of its lines is left
  in the log. An older SecretSpace keeps the seals as they are.
- Nothing changes on the server: the seals travel inside the encrypted vault.
- On Ubuntu 22.04 and 24.04 the ML-DSA seals come from the bundled
  dilithium-py when the system's `cryptography` lacks ML-DSA (Ubuntu 24.04
  ships 41), as for post-quantum protection in 2.13 below.

## New in 2.14: post-quantum signatures on vault keys

Every copy of a vault key on the server carries its owner's signature, so a
server cannot hand out a key of its own making. With **Post-quantum
protection** on (in 5.0 always), that signature now comes twice: **Ed25519** as before and
**ML-DSA-65** over the same thing, so it holds against a quantum forger too.
It is the same as in SecretSpace for Windows 4.16.

- Written at new vaults, sharing and **Change key**, once your post-quantum
  keys are published and the server keeps the new signature (SecretSpace
  Server 2.7.0 Linux / 2.6.0 Windows or newer); with an older server
  nothing changes.
- Keys you signed earlier get the second signature at your next sync, with
  no new key.
- A key whose post-quantum signature does not check out against the
  signer's checked post-quantum keys is **refused**, and nothing is changed.
  A key with no post-quantum signature is taken on Ed25519 alone, as before
  (in 5.0 only from a signer whose post-quantum keys this PC does not know).
- On Ubuntu 22.04 and 24.04 the ML-DSA signatures come from the bundled
  dilithium-py when the system's `cryptography` lacks ML-DSA, as for
  post-quantum protection in 2.13 below.

## New in 2.13: post-quantum protection

A vault's key travels to its members wrapped to each member's public key.
Until now that wrap used X25519 only, which a future quantum computer could
break: someone who copies the server's store today could open those vault
keys later. **Post-quantum protection** adds a second, quantum-safe layer.
It is the same as in SecretSpace for Windows 4.15.

- **The switch** (2.13 - 2.15; gone in 5.0, where it is always on).
  *Settings → Post-quantum → **Post-quantum protection***, **off** by
  default. In those versions you turned it on once every device of the
  account ran 2.13 or newer: an older SecretSpace cannot open a key wrapped
  the new way. Turning it on publishes the account's post-quantum public keys to
  the server, once (they cannot be replaced, like the signing key). It needs
  SecretSpace Server 2.6.0 (Linux) / 2.5.0 (Windows) or newer; with an
  older server it says so and stays off. An account on no server just keeps
  the choice for later.
- **How.** The vault key is wrapped with **X25519 + ML-KEM-768** together
  (hybrid): it stays secret as long as either holds. The post-quantum keys
  come from the account's keyset, so every device has the same ones and
  nothing new has to be kept. They are vouched for by the account's signing
  key and by an **ML-DSA-65** signature, so your fingerprint did not change
  (until 5.0, whose fingerprint v2 covers them) and a server cannot swap
  them in: keys whose signatures do not check out
  are ignored.
- **When.** A new wrap is post-quantum when the server can keep it, the
  member has published checked post-quantum keys (for you: your switch is
  on) and the vault is in the current format; otherwise it is classic, as
  before. Your new vaults, sharing and **Change key** all follow this.
- **Members** shows each member's copy as *post-quantum* or *classic*, as
  the server reports it (an older server does not: then only the copies
  this PC wrapped are marked).
- **Upgrade to post-quantum.** A key that was already wrapped the classic
  way may already have been copied, so wrapping the same key again does not
  help. For a vault you own whose members all have post-quantum keys,
  *Members* offered **Upgrade to post-quantum**: it is **Change key** — a
  new key, the vault re-encrypted, every copy wrapped post-quantum. (In 5.0
  your sync does this by itself.)
- **On Ubuntu 22.04 and 24.04.** ML-KEM and ML-DSA arrived in Python's
  `cryptography` 48 and 49; Ubuntu 24.04 ships 41 (22.04: 3.4). Where the
  system's `cryptography` has them, the app uses them; otherwise it uses
  the pure-Python [kyber-py](https://github.com/GiacomoPope/kyber-py) and
  [dilithium-py](https://github.com/GiacomoPope/dilithium-py) that the
  package brings along (pinned by hash in `deb/vendor.txt`, like its other
  libraries). Both give the same keys and wraps, held to the same test
  vectors as the Windows app; the fallback is slower (from a few to about
  fifty milliseconds per step, unnoticeable for a sync) and not constant-time:
  see [Post-quantum on Ubuntu's cryptography](#post-quantum-on-ubuntus-cryptography).

Older wraps keep working. In 2.13 - 2.15 nothing changed until you turned
the switch on; 5.0 has no switch.

## New in 2.12: the server admin window

*(Removed in 5.1: the server's [web page](#new-in-51-server-admin-moved-to-the-servers-web-page)
does this now. What follows is how the window worked in 2.12 - 5.0.)*

*Settings → Sync → **Server admin…*** managed the SecretSpace Server the
account syncs with, without a terminal on the server. After your master
password it showed four parts:

- **Status** — the server's version, since when it runs, its platform, the
  disk (free / total), the numbers of accounts and vaults, HTTPS with the
  certificate's expiry date and SHA-256, whether sign-up is open, and the admins.
- **Accounts** — every account with when it was made, its last login, its
  vaults and their size. **Disable** logs it out at once and keeps it out
  until **Enable**; **Delete** (you type the account's name to confirm)
  deletes the account, its personal vault and every vault only it was in,
  and takes it out of the vaults it shares with others. An account that is
  the only owner of a shared vault is not deleted: make another member an
  owner first. Your own account is not changed here.
- **Sign-up code** — the code new accounts are made with (at first the
  server's token), with **Copy**, **New code** (the old code stops working
  for new sign-ups; existing accounts and the 2.x vault sync are not
  affected) and **Turn off sign-up**.
- **Log** — logins, failed logins, recoveries, accounts made and every admin
  action, newest first, and the server's recent requests.

The window was off until the server's own admin named an admin account, once,
on the server: `sudo secretspace-setup admin add NAME` (Linux; on a Windows
server `SecretSpace-Server-Setup.exe admin add NAME` from an administrator
terminal). Nobody could make themselves an admin over the network. It needed
SecretSpace Server 2.5.0 (Linux) / 2.4.0 (Windows) or newer; with an older
server the button said so. An admin saw accounts and settings, **never what
is in a vault**: the vaults are encrypted on the devices, and the server
cannot read them either.

## New in 2.12.1: removed from a shared vault? It goes at unlock

Right after you unlock, the app asks the server which shared vaults you
are still in, **every time** — it is not a setting. A vault you were
removed from (or whose owner deleted it) goes from this device at once and
the app says so: *No longer shared with you, so removed from this device*.
Nothing else is synced by this check; **Sync when I unlock** still decides
whether a full sync runs too. If the server cannot be reached, nothing
changes and nothing is said.

## Fixed in 2.11.1: a removed vault that was put back blocked every sync

Before 2.11, a removed member's copy was kept, marked, with **Put
back**. Putting it back made the next sync try to upload it as a new
vault, which the server refuses (it still holds that vault for its
members): *The server already has another vault with the id of …*, and
nothing synced. Now such a copy is deleted at the next sync, as a removed
member's copy is (*no longer shared with you, so removed …*), and the sync
goes on. **Put back** is offered only for a vault you own. *(Since 5.4 the
copy is kept and marked instead: only the server says that the vault is
someone else's. The sync goes on all the same.)*

## New in 2.11: a removed member keeps no copy

When an owner removes you from a shared vault — or deletes it — your
devices delete their copy of it at their next sync, and say so: *no longer
shared with you, so removed from this PC*. Before, the last copy stayed,
marked. A vault you **own** is still kept when it disappears from the server
(deleted on another of your devices, or lost by the server), so you can
*Put back* — a sync never deletes an owner's vault.

No app can take back what a removed member already saw, wrote down or
exported, and a device that never syncs again keeps its copy: change the
passwords that matter. Update every device to 2.11 (Windows 4.13, Android
0.13) for this to hold everywhere.

## Fixed in 2.10.1: a quote inside an imported password

A CSV export where a password holds both a comma and a quote (Chrome writes
`"p,w""1"`) was imported as `p,w"1"` — one quote too many — when no other
field in the file had a quote. SecretSpace now reads every CSV the way the
exporters write it and only works out the separator (comma, semicolon or
tab) itself. Entries imported before are not changed: if a password you
imported has a `"` in it, check it against the site.

## New in 2.10: shared mark, sync at unlock

- An entry in a vault other people are in says **shared** in the list and in
  its details.
- **Sync when I unlock** (*Settings → Sync and server*, off until you turn it on, on this
  device only). If the server cannot be reached it says so and you go on
  working; a question about a conflict waits until you press Sync.

## New in 2.9: AI agents (MCP)

An AI agent can use a credential **without seeing it** and without a `.env`
file.

Everything is set up in *Settings → AI agents (MCP)*: turn it on, choose the
vaults, and copy the configuration into the MCP settings of your AI tool.

- **Off until you turn it on**, with your master password, and only the vaults
  you choose are reachable, on this device only. Every other vault does not
  exist for an agent. A vault of its own for agents is the safest.
- **The unlocked app is the gatekeeper.** Locked or closed, agents get
  nothing. The MCP server holds no key and opens no vault.
- **Every use is asked.** A window shows the entry and the field it would
  get and the exact command (since 5.3.1 on one line, with the agent's
  reason, its folder, each part and every variable under *Show details*).
  *Allow once* is the only yes; no answer in a minute is a no.
- **Every list is asked about too** *(5.3.7)*. The window says which fields
  would be sent, and for how many entries: name, username, web address, the
  vault it is in, an id, and which fields are filled in. With *Names only*
  ticked, no usernames and no web addresses: a search then looks in the
  names only, and both are also taken out of a command's output. SecretSpace
  remembers the box; it is in *Settings → AI agents (MCP)* too, and off
  until you tick it. What is sent usually goes to the company that runs the
  AI.
- **The secret goes to the command, not to the model:** as environment
  variables. The output goes back with the values replaced by `[hidden]`.
- Agents can ask for a list of the entries in the chosen vaults
  (`list_entries`) and to run a command (`run_with_secrets`). They cannot
  add or change anything. Both are noted in an encrypted log on this device.
- **Which program:** since 5.4.0 the window names the very file that will
  run. A name like `git` is looked up on PATH only, never in the project's
  own folder, and nothing else is started than what was shown. A command too
  long for its box can be allowed only after its end was in sight or the
  details were opened.
- **What it is not:** an allowed command can do anything with what it gets,
  also send it away or write it down in a form that is not recognised. And,
  as with any password manager, a program that already runs as you is not
  kept out by this.

## New in 2.8: the command line

`secretspace-cli` works in the same accounts and vaults as the app:

```
secretspace-cli unlock                     # ten minutes; --minutes 1 to 60
secretspace-cli list git
secretspace-cli get GitHub | some-program  # a field, to a pipe
secretspace-cli copy GitHub otp            # or to the clipboard
secretspace-cli add Mail --username me --generate
secretspace-cli edit Mail --password       # typed at a hidden prompt
secretspace-cli archive Mail
secretspace-cli sync
secretspace-cli lock
```

- **All of it:** `accounts`, `unlock`, `lock`, `status`, `vaults`, `list`,
  `show`, `get`, `copy`, `add`, `edit`, `archive`, `restore`, `delete`,
  `move`, `generate`, `sync`. Each explains itself with `--help`; `list` and
  `show` have `--json` (without secrets). Several accounts: `--account NAME`.
  Accounts, vaults, sharing and a sync conflict are for the app.
- **The master password is typed, always.** It is not an argument, a variable
  or a pipe, so nothing can unlock unattended. Without `unlock` every command
  asks for it. `unlock` keeps the account's keys (not the password) in the
  memory of a small background program, which ends after the time given, at
  `lock`, or when the master password changes. It cannot be read
  by other programs through /proc, but it answers programs that already run as
  you; it is not a wall against malware.
- **A secret goes to a pipe or the clipboard** (cleared after 30 seconds),
  to the screen only with `--print`. New passwords are typed, generated or
  piped in (`--password-stdin`), never an argument; `add --no-password`
  saves an entry without one.
- **One program at a time.** While the app has an account open, the command
  line reads but does not change or sync it: lock the app first. For the
  same reason an account opens in one window only now; before, two windows
  could overwrite each other's changes.
- The package installs it as `/usr/bin/secretspace-cli`. It works without a
  desktop (a server, ssh); only `copy` needs one.

## New in 2.7: move an entry to another vault

- **Edit** an entry, pick another vault beside *Save changes*, save. It moves
  with its earlier versions, 2FA and everything else. Only vaults you may
  change are offered, and a move into or out of a shared vault says what that
  means for the people in it.
- **Nothing can get lost on the way.** The original goes to the Archive first
  (*moved to …*) and is deleted once the copy is on your server, at the next
  Sync; without a server, at once. Until then it can be restored.
- A shared vault's change log says who moved what out of it, not where to.
- **Update every device.** A device before Windows 4.8 / Linux 2.7 asks about
  a moved entry at its next sync (*missing from the server*). Keeping it there
  leaves a second copy; nothing is lost either way.
- Fixed: what you saved in an entry's form was lost if a sync had changed that
  vault while the form was open.

## New in 2.6: versions are checked

- **The app and the server tell each other their versions.** Settings → Sync and server
  shows the server's after a sync. A server can ask for a minimum app version
  and then says so plainly instead of failing half-way.
- **Long messages wrap** instead of being cut off at the edge of the window.
- **A vault can say which version it needs.** When a newer SecretSpace adds
  something this version could damage, it marks the vault; here it then opens
  **read-only**, with the version to update to. Nothing marks vaults yet.
- Changes you made on this PC before it heard of the mark are not merged by
  this version and not lost: they stay on this PC, the other vaults sync as
  usual, and they merge once SecretSpace is updated.
- **Older versions do not know the mark.** It protects from this version on.
- The app's version goes to your own sync server only.

## New in 2.5: nothing from a newer version is lost

- **Fields this version does not know are kept.** When a newer SecretSpace
  adds something to your entries or vaults, this version keeps it through
  saving, editing, syncing, the history and a shared vault's change log, even
  though it cannot show it. Until now it was dropped, and the loss synced to
  your other devices (as the web address of 4.5 / 2.4 could be).
- Reverting an entry brings such a field back with the rest; a version that
  did not have it leaves it alone. In a sync conflict the side that has any
  says *details from a newer SecretSpace*.
- **This protects from here on.** Devices still on an older version drop
  such fields as before, so update every device.
- Which versions work together is now in one place: [Compatibility](#compatibility).

## New in 2.4: a name and a web address

- **Two fields where there was one.** An entry has a **Name** (what you call
  it: "GitHub", "Work mail") and, optionally, a **Web address**
  (`github.com/login`). The old "Website / App" field is now the Name, so
  every entry you already have keeps what you typed there; the web address
  starts empty — fill it in when you edit the entry.
- **The address is a link.** On the entry's card it shows underlined; a left
  click opens it in your default browser (through `xdg-open`), and *Copy*
  copies it. Only `http://` and `https://` addresses are links: anything
  else (`file:`, `javascript:`, …) is refused when you save, and an address
  like that which is already in a vault — a shared vault can be written by
  others — is shown as plain text and never opened. Type `github.com` and it
  is saved as `https://github.com`.
- **Search finds an entry by its address too.**
- **Import keeps both.** A Chrome, Bitwarden, LastPass or KeePass export
  brings the entry's name *and* its address (before, the address was cut
  down to a name and the rest dropped). The CSV export fills the `url`
  column.
- Changing the address is an edit like any other: it is in the entry's
  history, can be reverted, and shows as "web address" in a shared vault's
  change log.
- ⚠️ **Update every device to 2.4 (Windows: 4.5) before you fill in
  addresses.** An older version does not know the field: when it saves an
  entry it leaves the address out, and that edit then syncs to your other
  devices. Nothing else is lost, and the account format does not change.

## New in 2.3: the finishing of the look

The same release as SecretSpace for Windows 4.4.0.

- **Readable everywhere.** Every text colour meets WCAG AA (4.5 : 1) on every
  surface it can appear on, in light and dark; a test checks all of them.
  Fixed on the way: red buttons whose text vanished under the pointer, the
  chosen option in the sync conflict window, red text on dark cards.
- **One scale for type, space and corners.** Sizes come from a named scale
  (title, heading, body, …; spacing in steps of 4) instead of numbers typed
  per screen, so dialogs line up. Some are a few pixels taller.
- **Dialogs stay on the screen.** A tall dialog could open with its buttons
  below the bottom of the screen when the main window sat low.
- **A sharper icon,** cropped to the shield, in every size the desktop looks
  for (16 to 512 px; the package had only 512) and in three for the window,
  so menus, the dock and the title bar each get one drawn for them.
- **Smaller fixes:** the "copied" message no longer sits across the edge of
  the entry's card; the Import window shows a long folder path in full.
- Nothing changes in what the app stores: it opens the same accounts.

**2.3.1** ties the running window to its menu entry: the dock showed it as a
separate, unnamed app ("tk") beside SecretSpace's own icon, because the
window did not carry the class name (`secretspace`) the entry names.

## New in 1.1: the look

- **Light and dark.** The app follows the desktop; *Settings → Look*
  chooses one.
- **A typeface of its own**, Manrope, and line icons the app draws itself.
- **The main window has three columns:** your vaults down the left (with
  how many entries each has, and "shared" where other people are in it),
  the entries, and the selected entry. *Sync* and *Lock* sit with your
  account at the bottom left.
- Entries, vaults and members are cards of their own, with pastel tiles.
- Nothing changes in what the app does or stores: it opens the same
  accounts, and going back to 1.0.0 is just installing that package again
  (`sudo apt install --allow-downgrades ./secretspace_1.0.0_all.deb`).

1.1.0 is the same release as SecretSpace for Windows 3.1.0.

## Upgrading from 1.x

2.0.0 writes accounts in a new format and **converts an account from 1.x
the first time you unlock it**. Your entries, vaults, master password and
12 recovery words stay the same. What you need to know first:

- **SecretSpace 1.x (and Windows 3.x) cannot open a converted account.**
  Update SecretSpace on **every device** that uses the account before you
  sync them again; a device still on the old version is refused by the
  server afterwards (its message speaks of a changed master password — it
  means "update me").
- **The sync server must be 2.1.0 or newer.** Update it first; it keeps
  serving older apps. Until then 2.0.0 works on your PC and says the server
  is too old when you press Sync.
- **Your Emergency Kit stays valid.** A Secret Key printed by 1.x starts
  with `A3-`; 2.0.0 accepts it and shows the same key as `A4-…`.
- **Fingerprint digits change.** The digits two people compare before
  sharing a vault are new in this version. Nothing you already compared
  has to be compared again, but compare with someone only once you have
  both updated: an older app shows other digits for the same account.

The steps:

1. **Back up first.** Close SecretSpace and copy `~/.local/share/secretspace`
   (or `~/.local/share/passman`, if that is the one you have).
2. **Update the server** to 2.1.0, if you sync.
3. **Install 2.0.0** (below). At its first start the app renames the data
   folder `~/.local/share/passman` to `~/.local/share/secretspace`, if
   yours still had the old name (renamed, not copied).
4. **Unlock.** After your master password, SecretSpace says the account
   will be converted. *Save a copy first…* puts a copy of the account as it
   is in a folder you choose; *Convert* does it. It needs no network.
5. **Type your 12 recovery words once**, when asked. The recovery copy opens
   only with those words, so only you can have it converted; the words stay
   the same. You can do it later (Settings → Security → *Recovery copy*).
6. **Sync.** The server is told about the conversion, and your vaults are
   stored in the new format. A vault you **share** moves to the new format
   by itself once every member has updated and unlocked once; until then it
   stays readable for a member on the older version.

**Going back.** Install 1.1.0 again
(`sudo apt install --allow-downgrades ./secretspace_1.1.0_all.deb`) and put
back the copy of the account you saved in step 4, or the backup from step 1.

The formats, and how a conversion keeps an account's keys and signatures
valid, are described in the Windows app's README under
[The account files](https://github.com/usermaneGermane/SecretSpace-Client-Windows#the-account-files);
they are the same here.

## Upgrading from 0.x

SecretSpace 3 does not open 0.x vaults directly: you make an account and
**import** them. **Your 0.x vaults are never converted, changed or
deleted**, so the way back stays open.

1. **Back up first.** Close SecretSpace and copy `~/.local/share/secretspace`
   (or `~/.local/share/passman`, if that is the one you have).
2. **Install the latest release** (below). It replaces the 0.x package; the data folder
   is left as it is.
3. **Create an account.** The login screen is empty at first — your 0.x
   vaults are not shown there. Save the Emergency Kit and write down the
   12-word phrase.
4. **Import.** Press *Import*, pick a vault from the list and enter its
   master password. Its entries arrive whole, with history and archive, in
   the vault that is shown.
5. **Sync.** The old sync settings are not carried over. Update your server
   to **2.1.0** (it keeps serving 0.x and 2.x apps exactly as before), then
   use *Settings → Sync and server → Set up…*.

**Going back.** Install the
[0.11.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.11.0)
package again (`sudo apt install --allow-downgrades ./secretspace_0.11.0_all.deb`).
It opens your 0.x vaults as you left them. What you added in SecretSpace 3
stays in the account: there is no sync between a 0.x vault and an account.

## Installing it

### With apt (recommended)

On Ubuntu 22.04 or newer, or Debian 12 or newer. Add the SecretSpace apt
repository once (its key signs the packages, and apt trusts it for this
repository only), then install:

```bash
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://usermanegermane.github.io/SecretSpace-apt/secretspace.gpg \
  | sudo tee /etc/apt/keyrings/secretspace.gpg > /dev/null
echo "deb [signed-by=/etc/apt/keyrings/secretspace.gpg] https://usermanegermane.github.io/SecretSpace-apt stable main" \
  | sudo tee /etc/apt/sources.list.d/secretspace.list
sudo apt update
sudo apt install secretspace
```

From then on `sudo apt upgrade` updates SecretSpace with everything else.
More about the repository and its key:
[SecretSpace-apt](https://github.com/usermaneGermane/SecretSpace-apt).

**On a fresh Ubuntu**, apt may answer *"has unmet dependencies … is not
installable"* for `python3-tk`, `python3-argon2`, `python3-secretstorage`
or `python3-pil.imagetk`.
That means its package lists are not downloaded yet, or the *universe*
section is off (Argon2 is in universe, on 24.04 SecretStorage too). Run
these, then the install again:

```bash
sudo apt update
sudo add-apt-repository universe     # Ubuntu only; Debian has no universe
sudo apt update
```

### From a .deb file

The package is `secretspace_<version>_all.deb`. Download it from
[Releases](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases)
(the release marked **Latest**; checksums in `SHA256SUMS.txt`; a
*Pre-release* is a test version), or build it yourself on Ubuntu or Debian.
CI also keeps a `secretspace-deb` artifact of each run on `main`; that one may
be ahead of the release and is for testing only.

```bash
sudo apt install git python3-pip
git clone https://github.com/usermaneGermane/SecretSpace-Client-Linux.git
cd SecretSpace-Client-Linux
python3 deb/build_deb.py          # writes build/secretspace_<version>_all.deb
```

Then install it — apt pulls in Tk, cryptography, Argon2 (`python3-argon2`, in
the *universe* section, on by default on Ubuntu desktops), SecretStorage
(`python3-secretstorage`, for the login keyring) and Pillow from Ubuntu
(if it says they are not installable, see *On a fresh Ubuntu* above):

```bash
sudo apt install ./build/secretspace_*_all.deb
```

SecretSpace is then in the application menu, and `secretspace` starts it from a
terminal. `sudo apt remove secretspace` removes the program and leaves your
vaults alone.

| Installed file | What it is |
| --- | --- |
| `/usr/bin/secretspace` | starts the app |
| `/usr/lib/secretspace/` | the program and the libraries it bundles (customtkinter, darkdetect, packaging, and kyber-py and dilithium-py for post-quantum protection — pinned by hash in `deb/vendor.txt`) |
| `/usr/share/applications/secretspace.desktop` | the menu entry |
| `/usr/share/icons/hicolor/*/apps/secretspace.png` | its icon, 16 to 512 px |

### Updates

SecretSpace does not update itself. *Settings → About → Check now* asks
github.com for the newest release of this app and tells you, in a small
window (with *Try again* if github.com could not be reached), whether there
is one; if there is, it offers to open its download page. Installed with
apt, `sudo apt upgrade` installs it (the repository picks up a new release
within a day); installed from a `.deb` file, you install the new one with
`sudo apt install ./secretspace_*_all.deb` as before. Either way your
accounts and vaults stay where they are. The switch *Check when
SecretSpace starts* — off until you turn it on — does the same check quietly
at each start and only speaks up when a new version is out.

A check is one HTTPS request to `api.github.com`; nothing about you or your
vaults is in it (GitHub sees your address, as any website would). Nothing
is downloaded or installed by the app.

## Running from source

On Ubuntu 22.04 or newer (other desktops with Python 3.10+ and Tk work the
same way):

```bash
sudo apt install python3-tk python3-venv git
git clone https://github.com/usermaneGermane/SecretSpace-Client-Linux.git ~/SecretSpace-Client-Linux
cd ~/SecretSpace-Client-Linux
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python sourceFiles/gui.py
```

After that, starting it is the last line, from that folder.

## Where your data lives

Run from a checkout, as above, the files are in the checkout itself, next
to `sourceFiles/` — the same rule as a portable copy on Windows. The
package keeps them in **`~/.local/share/secretspace`**
(or `$XDG_DATA_HOME/secretspace`) instead, so that upgrading or removing it never
touches them. (A folder `~/.local/share/passman` from before the rename is
renamed to that at the app's first start.) `SECRETSPACE_DATA_DIR` points the app at any other vault folder.

**Lab and production.** The package is the production copy. A checkout is a
handy lab copy beside it: it never touches `~/.local/share/secretspace`, and its
window title says `[LAB - <its vault folder>]` (the package's never does).
If both sync to the same server, give lab accounts names your real accounts
do not use — the server has one account per name.

Your account is in the `accounts` folder there (see the table under *What
SecretSpace 3 is*). The `vault` folder beside it holds 0.x vaults, if you
had any:

| File | What it is |
| --- | --- |
| `vault/<user>.vault.enc` | a 0.x vault; SecretSpace 3 only reads it, for *Import* |
| `vault/<user>.vault.enc.bak` | its previous version |
| `vault/<user>.vault.enc.base` | its sync state with a 1.x server |
| `config.json` | non-secret preferences (last username, auto-lock delay, sort order) |

The vault files are readable by your user only (`600`), and so is the
`vault` folder (`700`) when SecretSpace creates it. A plaintext CSV export is
created `600` too — it holds every password in the clear, so delete it once
it has done its job.

**Moving an account from Windows:** put it on a server there (*Settings →
Sync → Set up…*) and use *Sign in from a server* on the login screen here,
with the Secret Key from your Emergency Kit.

## What is different from Windows

- **Clipboard.** SecretSpace uses Tk's own clipboard, so nothing like `xclip`
  needs installing. It works on X11 and, through XWayland, on Wayland. On
  X11 what SecretSpace copied disappears when SecretSpace closes. As on Windows,
  locking leaves a copied password pasteable, closing clears it at once, and
  copied passwords are cleared after 30 seconds. Since 5.4.0 they also carry
  the hint for password managers (`x-kde-passwordManagerHint`) that KDE's
  clipboard history and others respect; a clipboard manager that ignores it
  may keep its own copy, which SecretSpace cannot reach.
- **Suspend.** After the computer was suspended the app locks, unless
  auto-lock is turned off.
- **Fonts.** From 1.1 the app brings its own typeface, Manrope (SIL Open
  Font License); it is copied to `~/.fonts` at the first start, which is
  how the toolkit makes a font known. Codes and fingerprints use DejaVu
  Sans Mono, which Ubuntu ships.
- **Light and dark** *(1.1)* follow the desktop where it reports one
  (GNOME's colour scheme, or a theme whose name ends in `-dark`), asked
  **once, at start**: change the desktop while SecretSpace runs and it
  follows at the next start. *Settings → Look* chooses one either
  way.
- **A package instead of an installer.** The `.deb` does what the Windows
  installer does: a menu entry, data in your home folder, removal that keeps
  the vaults. Unlike the Windows installer it does not offer to move a vault
  from a copy run from source — copy the `vault` folder into
  `~/.local/share/secretspace` yourself. It holds the program as Python
  source, run by the system's `python3`, with only pure-Python libraries
  bundled; the Windows app is a compiled exe. Updates come through `apt`
  (see [Updates](#updates)), not a download page.
- **No Windows Hello.** SecretSpace for Windows (4.12 on) can open a locked
  account again with a fingerprint, face or Windows PIN
  (*Settings → Security → Unlock with Windows Hello*). Linux has no
  counterpart: after a lock you type the master password again, and that
  row is not in Settings.
- **How this PC keeps your Secret Key.** Windows keeps it under DPAPI, tied
  to the Windows user. Linux keeps it in `account.json`, encrypted with a key
  made from the master password (Argon2id) and 32 random bytes in the login
  keyring (item *SecretSpace device key (name)*; do not delete it). If the
  keyring is locked, SecretSpace asks you to unlock it and try again. With no
  keyring to use, the master password alone protects it, and a stolen account
  folder is then as strong as that password. A folder copied from Windows
  asks for the Emergency Kit once. `secretspace-cli` needs the keyring as
  well: over SSH, with nobody logged in at the desktop, it is usually locked.
- **Post-quantum on an older `cryptography`.** The Windows app always has
  `cryptography` 49 with ML-KEM and ML-DSA. Ubuntu 22.04, 24.04 and 26.04
  ship an older one, so the package's bundled kyber-py and dilithium-py do
  that work: the same keys and signatures, a little slower and
  [not constant-time](#post-quantum-on-ubuntus-cryptography).
- **Private files.** The account and vault files are readable by your user
  only (`600`, folders `700`); on Windows the folder's permissions come from
  `%APPDATA%`.
- **The command line on the PATH.** The package installs `secretspace-cli`
  in `/usr/bin`, beside `secretspace`.

### Post-quantum on Ubuntu's cryptography

Ubuntu 22.04, 24.04 and 26.04 ship a `cryptography` (3.4, 41 and 46) without
ML-KEM and ML-DSA, so there the bundled Python code does them. It is **not
constant-time**: how long a step takes depends on the secret key in it.
**The risk:** someone who can time those steps very often and very exactly
might learn something about the key. That is mostly a program already running on your PC;
the sync server also sees how fast the app answers, over a network and with
much noise. We know of no such attack on SecretSpace, and have not measured
that there is none.

| What uses a secret post-quantum key | When |
| --- | --- |
| making both keys again from your account's keys | with each step below, and to show your fingerprint |
| opening a vault's key (ML-KEM) | when a vault other than your personal one is first opened after an unlock, and when a sync brings a new key |
| signing (ML-DSA) | when a sync signs new lines of a vault's change log, and when you make, share or re-key a vault or your post-quantum keys are first published |

Checking other people's signatures and wrapping a key for them use public
keys only. Everything else (X25519, Ed25519, AES-GCM, Argon2id) is always
done by the system's native libraries. Each vault key is under X25519
**and** ML-KEM, and each signature is Ed25519 **and** ML-DSA, so a leaked
post-quantum key alone opens and forges nothing today: it would take away the
extra protection against a future quantum computer.

We accept this risk on purpose: without the bundled code there would be no
post-quantum protection on Ubuntu at all, and no syncing with a server from
5.0 on.

**When it goes away:** by itself, once your system has `cryptography` 49 or
newer. SecretSpace takes ML-KEM (from 48) and ML-DSA (from 49) from there as
soon as they are in it, each on its own; you change nothing. No Ubuntu up to
26.04 has them, so in practice that means a later Ubuntu release.

*Settings → Security → Post-quantum protection* and `secretspace-cli status`
say which code is in use: *bundled Python code, not constant-time* is what
this section describes; *the system's cryptography library* means it is over.

Everything else — syncing, the archive, revision history, 2FA codes,
importing from other password managers, and the security notes and limits — works and
reads exactly as in [SecretSpace for Windows's
README](https://github.com/usermaneGermane/SecretSpace-Client-Windows#syncing-your-devices).
Where that README names a Windows version, read the Linux one beside it:

| Windows | Linux | What arrived |
|---|---|---|
| 2.3.0 | 0.1.0 | the Linux app |
| 2.4.0 | 0.3.0 | deleting archived entries after N days |
| 2.5.0 | 0.4.0 | switching servers no longer removes entries silently |
| 2.6.0 | 0.5.0 | a copy that is not installed says LAB in its title |
| 2.7.0 | 0.7.0 | the redesigned window |
| 2.8.0 | 0.6.0 | locking no longer clears a copied password |
| 2.9.0 | 0.7.0 | the dialogs redesigned to match |
| 2.10.0 | 0.8.0 | 2FA codes, behind the master password |
| 2.11.0 | 0.9.0 | sync on unlock, a setting that is off by default |
| 2.12.0 | 0.10.0 | renamed to SecretSpace (package `secretspace`, replaces `passman`) |
| 2.13.0 | 0.11.0 | a smoother look, for the stable line (same as alpha.4 below) |
| 3.0.0-alpha.1 | 1.0.0-alpha.1 | PassMan 3 test: accounts, Emergency Kit, recovery phrase, 2.x import |
| 3.0.0-alpha.2 | 1.0.0-alpha.2 | renamed to SecretSpace (package `secretspace`, replaces `passman`) |
| 3.0.0-alpha.3 | 1.0.0-alpha.3 | accounts sync through SecretSpace Server 2.0; sign in from a server |
| 3.0.0-alpha.4 | 1.0.0-alpha.4 | a smoother look: smoothed corners, redrawn sign-in backdrop |
| 3.0.0-alpha.5 | 1.0.0-alpha.5 | several vaults per account; Sync covers them all (Server 2.0.0-alpha.2) |
| 3.0.0-alpha.6 | 1.0.0-alpha.6 | sharing a vault (owner / editor / reader), who changed what (Server 2.0.0-alpha.3) |
| 3.0.0-alpha.7 | 1.0.0-alpha.7 | recovering an account with the 12-word phrase, a new phrase (Server 2.0.0-alpha.4) |
| 3.0.0-alpha.8 | 1.0.0-alpha.8 | security fix: signed vault keys (Server 2.0.0-alpha.5) |
| 3.0.0 | 1.0.0 | SecretSpace 3, the first release: everything from the alpha rows (Server 2.0.0) |
| 3.1.0-alpha.1, alpha.2 | 1.1.0-alpha.2 | the new look: light and dark, the Manrope typeface, vaults down the left of the main window |
| — | 1.1.0-alpha.3 | Linux only: the desktop is asked for light or dark once, not every 30 ms |
| 3.1.0-alpha.3 | 1.1.0-alpha.4 | icons drawn by the app, vault tiles in the Vaults window, no outlined cards |
| 3.1.0 | 1.1.0 | the new look, released: everything from the 3.1 / 1.1 alpha rows |
| 4.0.0 | 2.0.0 | nothing carries the project's old name any more: a new file format, accounts from 1.x are converted (Server 2.1.0) |
| 5.0.0 | 5.0.0 | post-quantum only; from here every app and server has the same version (Server 5.0.0) |
| 5.1.0 | 5.1.0 | the Server admin window replaced by a link to the server's admin web page (Server 5.1.0) |
| 5.1.1 | 5.1.1 | the Vaults window and `secretspace-cli vaults` show each server vault's short id, as the server's admin page lists it |
| 5.1.2 | 5.1.2 | the admin page link uses the port the server gives (Server 5.1.6), says when the page is off, and is offered only by a server that has the page |
| 5.1.3 | 5.1.3 | faster: the list repaints and rebuilds only what changed, keeps other vaults' rows, history folded; one login per sync |

(0.2.0 added the `.deb` package, which has no Windows counterpart.)

## If you forget your master password

Nobody can open your account for you, and there is no backdoor. What opens
it without the master password is the **12-word recovery phrase** you wrote
down when you made the account: *Forgot your master password?* on the login
screen. Lose the master password **and** the phrase, and the passwords are
gone. That is also so with a company's server: its admin cannot give you your
account or your vaults back (recovery with an admin's approval is not built).
**Make backups:** *Settings → Backup and export → Backup → Open folder* shows the
account's folder; copy it to another drive.

## Project layout

```
SecretSpace-Client-Linux/
├── sourceFiles/        the program — ported from SecretSpace-Client-Windows
│   ├── gui.py          app shell: login, account list, lifecycle
│   ├── clipboard.py    the clipboard, through Tk (Windows has its own)
│   ├── ...             the same modules as on Windows
│   └── tests/
│       └── sync_server/ a copy of the server, for the end-to-end sync tests
│                        (sync_server_old/: older ones, for what came before)
├── docs/screenshots/   the pictures in this README
├── deb/
│   ├── build_deb.py    builds the .deb
│   ├── icons/          the icon at each size (tools/make_icons.py draws them)
│   ├── secretspace.py      the launcher installed in /usr/lib/secretspace
│   └── vendor.txt      the libraries bundled into the package, pinned by hash
└── tools/
    ├── smoke_gui.py    starts the real app on a display and takes screenshots
    └── make_icons.py   draws deb/icons and sourceFiles/SecretSpace-icon.png from the logo
```

<!-- compatibility:start (the same text in all five repositories; tests/test_compatibility.py checks it) -->
## Compatibility

**From 5.0 every SecretSpace app and server has the same version number:**
6.x works with 6.x, and 5.x with 5.x. Before 5.0 the apps and the servers each had
their own numbers, and they did not line up: Windows 4.5 and Linux 2.4 are
the same app. Versions in one row belong together, and each needs a server
of the version shown **or newer**, for Windows or Linux alike.

| Windows app | Linux app | Server | Worth knowing |
|---|---|---|---|
| 6.0 and newer | 6.0 and newer | 6.0.0 | **a login is good for one server only**: every device and the server on 6.0 |
| 5.0 – 5.4 | 5.0 – 5.4 | up to 5.4.0 | post-quantum only; needs a 5.x server. Server 6.0 no longer serves it |
| 4.6 – 4.17 | 2.5 – 2.15 | 2.1.0 | keeps what a newer version added to your vaults, even if it does not know it |
| 4.5 | 2.4 | 2.1.0 | the web address: update every device before you use it |
| 4.4 | 2.3 | 2.1.0 | |
| 4.3 | – | 2.1.0 | no Linux release |
| 4.0 – 4.2 | 2.0 – 2.2 | 2.1.0 | the current account format |
| 3.x | 1.x | 2.0.0 | the format before it; newer servers keep serving it |
| 2.x | 0.x | up to 5.1.8 | one vault file per user; finished. Server 5.1.9 and newer no longer syncs it |

Before 5.0 the Android app had its own numbers too. It uses the same
accounts as the Windows and Linux apps, side by side with them:

| Android app | Server | Worth knowing |
|---|---|---|
| 6.0 and newer | 6.0.0 | a login is good for one server only, like every 6.0 app |
| 5.0 – 5.4 | 5.0.0 up to 5.4.0 | post-quantum only, like every 5.x app |
| 0.13 – 1.3 | 2.1.0 | a removed member's copy is deleted right after unlock (from 0.13.3; before, at the next Sync) |
| 0.1 – 0.12 | 2.1.0 | a removed member's copy stays, marked; from 0.3 an account can also live on the phone only |

- **Update the server first**, then the apps.
- **SecretSpace 6.0 needs 6.0 everywhere.** Server 6.0.0 refuses apps older
  than 6.0, and 6.0 apps need server 6.0.0. An app that is not updated yet
  says so and does not sync; its vaults open as always and nothing is lost.
  Accounts move to the new login by themselves at the first sync. Make a
  backup of the server before the update: a 5.x server must not run on a store
  that 6.0 has used. Behind a reverse proxy the server's admin enters the
  address the apps use, once.
- **Android opens accounts in the current format only** (Windows 4.x /
  Linux 2.x). An account still from 3.x / 1.x is refused until a PC
  converts it. Like 4.7 / 2.6, it tells the server what it is, and it opens
  a vault that needs a newer app **read-only**. 1.0 is its first stable
  version.
- **A removed member's copy is deleted** only by Windows 4.13, Linux 2.11 and
  Android 0.13 or newer. An older device keeps its last copy. From Windows
  4.14.1, Linux 2.12.1 and Android 0.13.3 it goes right after unlock, every
  time; before that, at the next Sync.
- **Every device of an account on 4.x / 2.x, or none.** Once one device has
  converted an account to the current format, 3.x / 1.x devices cannot sync
  it. A shared vault stays in the old format until every member's account
  is converted.
- **Before 4.6 / 2.5 an app drops entry fields it does not know** when it
  saves, and that then syncs to your other devices. Devices on different
  versions below that are fine as long as you do not use what only the newer
  one has (the web address of 4.5 / 2.4).
- **From 4.7 / 2.6 the versions are checked by themselves.** The app tells
  the server what it is, and the server (2.3.0 for Windows, 2.4.0 for Linux)
  can say that an app is too old. A vault can say which version it needs: an
  older app that knows the check opens it **read-only** instead of damaging
  it. Nothing asks for that yet. Older servers and apps work as before.
- **Server admin is a web page on the server from 5.1.0:**
  https://<server>/admin, on port 443 and from the local network only,
  with web admins set by `secretspace-setup admin password NAME`. The app
  window (Windows 4.14 - 5.0, Linux 2.12 - 5.0) is gone; on a 5.1 server it
  says where the page is. The 5.1 apps only link to the page. Server 5.1
  serves every 5.0 app; Android and iPhone are 5.1 from 5.1.1.
- **HTTPS with one command** needs server 2.2.1, and apps 4.0.1 / 2.0.1 to
  keep their sync state when the address changes.
- **SecretSpace 5.0 is post-quantum only.** Server 5.0.0 refuses apps older
  than 5.0 (they say so and change nothing), and 5.0 apps need server 5.0.0.
  Update the server and every device together. Each device can go straight
  to 5.0 from any 4.x / 2.x / Android / iPhone version: it publishes the
  account's post-quantum keys, adds the signatures and seals, and an owner's
  device gives every vault still protected the classic way a new key by
  itself. Accounts must have post-quantum keys to receive a shared vault.
  The iPhone app needs iOS 26 for every vault except the personal one.
- **Post-quantum protection** (before 5.0) needed server 2.6.0 (Linux) / 2.5.0 (Windows)
  and Windows 4.15, Linux 2.13, Android 1.1 or iPhone 0.2.1 (iOS 26). Turn
  it on only when every device of the account has an app that has it: an
  older app cannot open a vault key wrapped post-quantum. Older servers keep
  working; the switch then stays off. Post-quantum signatures on vault keys
  need server 2.7.0 (Linux) / 2.6.0 (Windows) and Windows 4.16; an app
  without them still accepts the key by its classic signature.
<!-- compatibility:end -->

## Versioning

The version lives in `sourceFiles/version.py` and each release is tagged
`v<version>`. Up to 2.15 it was separate from the Windows app's; each
release said which Windows release it matched (2.3.0 is Windows 4.4.0). It
was 0.x until the Linux app was packaged and used for real; 1.x is
SecretSpace 3, 2.x SecretSpace 4. From 5.0.0 every SecretSpace app and
server has the same version number, so Linux went from 2.15 straight to
5.0.

## Releasing

1. In the version's pull request, bump `sourceFiles/version.py` and add
   `release-notes/X.Y.Z.md` (the release's text; see
   [release-notes/README.md](release-notes/README.md)).
2. Merge it. GitHub tags the merged commit `vX.Y.Z` and starts the release
   (`.github/workflows/auto-tag.yml`). It never moves a tag, and never tags a
   version older than the newest one. By hand it still works too:
   `git tag -a vX.Y.Z -m "SecretSpace X.Y.Z" <sha> && git push origin vX.Y.Z`.
3. GitHub does the rest (`.github/workflows/release.yml`): it checks that the
   tag matches `version.py`, that the commit is on `main` and that every test
   job on it passed (waiting for them if they are still running), takes the
   `secretspace-deb` artifact of that tests run, so the released file is the
   tested one, writes `SHA256SUMS.txt`, uploads both to a draft release,
   downloads and checks them, and only then publishes it as **Latest**. Any
   failure leaves a draft; a published release is never changed. Then it
   starts the [apt repository](https://github.com/usermaneGermane/SecretSpace-apt)'s
   publish run and waits until it serves the new package (with the
   `APT_DISPATCH_TOKEN` secret, a fine-grained token with Actions read and
   write on SecretSpace-apt; without it the repository's daily 04:17 UTC run
   picks the release up).

A version with a pre-release tag (`vX.Y.Z-alpha.N`) is published as a
*Pre-release*, not Latest, and apt does not get it. To run it again for a
tag, `gh workflow run release.yml -f tag=vX.Y.Z`.

## Development

```
pip install -r requirements-dev.txt
python -m pytest -q
```

GitHub Actions runs the tests on Ubuntu with Python 3.10, 3.12 and 3.13, and
`tools/smoke_gui.py` under a virtual display, which starts the app, unlocks
a throwaway vault, copies and clears a password, and keeps screenshots of
the login and main windows as the run's artifact.

The `deb` job, on Ubuntu 22.04 and 24.04, builds the package, installs it
with apt, runs the tests on the system's own Python, Tk, cryptography and
Pillow, runs the smoke test against the installed copy
(`tools/smoke_gui.py --installed`), checks that post-quantum protection
works from the bundled kyber-py / dilithium-py, starts `secretspace` as the
menu would, and removes the package again. The pytest job runs the
post-quantum tests with both `cryptography`'s ML-KEM / ML-DSA and the
fallback, held to the same vectors (`SECRETSPACE_PQ_BACKEND=fallback`
forces the fallback). The 24.04 run keeps the `.deb` as the
`secretspace-deb` artifact.

`test_login_signature.py` moves accounts from a real 5.4 server to 6.0, and
tries the login against dishonest servers with HTTPS certificates of their
own; what is signed is checked against `fixtures/login-vectors.json`, which
every app and the server share.

**Staying in step with Windows.** The modules here began as copies of
SecretSpace-Client-Windows's `sourceFiles/`; only `vault.py` (where data lives,
file modes), `gui.py` (clipboard, window icon), `theme.py` (fonts),
`version.py`, `password_generator.py`, `account_crypto.py` (where ML-KEM /
ML-DSA come from), `clipboard.py` and the new `pq_fallback.py` differ. A
fix to the shared logic — the vault, sync, importers — belongs in both
repositories.

## Formerly PassMan

**Formerly PassMan.** The project was renamed to SecretSpace in November
2026, because another password manager already uses the name PassMan. The
names you see changed then; SecretSpace 3 (Linux 1.x) still carried the old
name where nobody looks — in the labels its keys are made with, in the
markers at the start of its files, in the name of its data folder. **Since
2.0.0 nothing the app makes carries the old name.** That is why 2.0.0 has a
new file format and converts an account from 1.x; the cryptography itself
is unchanged. (Releases up to 0.9.0 were the `passman` package; installing
`secretspace` replaces it in one step.)

## License

A copy of the [Public Suffix List](https://publicsuffix.org) (Mozilla and
contributors) is bundled under the Mozilla Public License 2.0, unchanged and
with its notice: `sourceFiles/public_suffix_list.dat`.

SecretSpace for Linux is free software under the **GNU General Public License
v3.0 only** (GPL-3.0-only) — see [LICENSE](LICENSE). You may use, study,
change and share it; if you distribute a changed version, it must stay under
the same licence, with its source.

The other SecretSpace repositories (the Windows and Linux clients and sync servers)
are free software under the same licence.

The 12-word recovery phrase uses the BIP39 English word list from
[bitcoin/bips](https://github.com/bitcoin/bips/blob/master/bip-0039/english.txt).

Security issues: please report them privately, see [SECURITY.md](SECURITY.md).
