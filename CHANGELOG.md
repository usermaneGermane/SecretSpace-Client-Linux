# Changelog

Every released version of SecretSpace-Client-Linux, newest first. Built from the [GitHub releases](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases). From 5.3.5 on, a release's text is its file in [`release-notes/`](release-notes/). Download, install and checksum notes are left out: they are on each release page. Pre-releases (test versions) are marked.

## [6.0.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v6.0.1) - 2027-01-01

### New in 6.0.1: syncs by itself

- **A sync after every change.** Three seconds after you add, edit, archive, restore, delete, move or import something, SecretSpace syncs by itself. It does so quietly: only the *Synced* time moves on. *Settings → Sync and server → Sync after every change*, on until you turn it off, on this PC only.
- **It never asks in the middle of your work.** When the same entry was changed on two devices, the question waits until you press **Sync**. When the server cannot be reached, the status says *Not synced yet, will try again*, and SecretSpace tries again every five minutes and after the next unlock.
- **No edit is lost to a sync.** Something you saved while a sync was running could be overwritten by what the sync brought. That is fixed for every sync, also the one behind the button.
- **Log out of this device** takes the place of *Delete this account* for an account on a server (*Settings → Backup and export*). It syncs first. If something is only on this PC, it says what would be lost before anything is removed. The account stays on your server and on your other devices.
- **Changed your master password on another device?** After a wrong master password the login screen offers **Changed it on another device?**: enter the new one, and SecretSpace gets it from your server. It may ask for the old one too, or for the Secret Key. You no longer have to remove the account and sign in again.
- **Errors are a popup now.** What is wrong in a form, such as the format of an address, was written below the last field, where it was easily missed. It now shows in a box over the form.

*Works with:* Server 6.0.0 and newer, and every 6.x app (Windows, Linux, Android, iPhone). The server stays on 6.0.0 and the browser extension on 5.4.0. No change to the vault format or its encryption. Restart your AI tools after the update, as they still run the old connection.

## [6.0.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v6.0.0) - 2026-12-30

### New in 6.0.0: a login for one server only

**Update the server and every device.** SecretSpace 6.0 syncs only with SecretSpace Server 6.0 or newer, and that server takes only apps from 6.0 on. Until both are updated a sync says so and changes nothing. Your vaults open as always.

- **A login is now good for one server only.** The app signs which server it is really connected to, and the server checks that. What this app sends to one server is of no use at another.
- **A new master password and a recovery are signed too**, by your account's own key, which only your devices have.
- **Your account moves by itself** at the first sync with 6.0. There is nothing to type and nothing to choose. The other devices need no new sign-in.
- **SecretSpace does not go back to the old login.** If a server says that it does not know your login any more, the app stops and asks you. That is right only when the server's admin put back a backup from before 6.0; then choose **Register again**. If nobody did, choose **Cancel**.
- **Behind a reverse proxy** the server's admin enters the address you use, once. Until then the app shows what the server says about it.
- **Use https.** On a plain `http://` address there is no certificate to sign, so this protection works there only when the server's admin entered its address (`public-urls`).
- **Long messages are no longer cut off** in the sync, sign-in and other windows: the window grows with them.

*Works with:* Server 6.0.0 and newer, and every 6.x app (Windows, Linux, Android, iPhone). Update the server first, then every device. No change to the vault format or its encryption. Restart your AI tools after the update, as they still run the old connection.

## [5.4.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.4.0) - 2026-12-28

### New in 5.4.0: a security release

A review of the whole of SecretSpace found weak points, and this version fixes them. We know of nobody who used them. **Please update every device and the server.**

- **A sync server can no longer slip a stranger into a shared vault.** A vault's new key now goes only to people you confirmed for that vault on this computer. For a vault you shared before 5.4 SecretSpace asks once, under *Vaults*: **Check the members of this vault**. Compare the fingerprint with each person, or remove them.
- **A sync server can no longer make this app delete your own vaults**, hand back an old key or an old password, or replace your recovery copy with a false one. A vault of yours that disappears from the server stays on this computer, and you choose: put it back, or delete it.
- **AI agents:** the window shows the exact program that will run, and that file is the one that runs. A program in the current folder never takes the place of the one you meant. *Allow* waits until you have seen the end of a long command, and secrets are also taken out of encoded output.
- **Exporting without a password asks for your master password first.**
- **Your own fingerprint is at the top of the Vaults window**, with *Copy*. Until now it showed only under a shared vault's members, so someone with no shared vault could not read it out.
- **Red buttons name what they do.** Exporting, removing a browser or a vault member and clearing an entry's history all showed a button called *Delete*.
- **Smaller things:** no redirects are followed with your login, answers of a server have a size limit, only you can open the app's local connections, and the releases are built from fixed versions of everything they use.

*Works with:* Server 5.0, 5.1 and 5.4, and every 5.x app. No change to the vault format or the encryption. Update the server to 5.4.0 too: some of the fixes are there. Restart your AI tools after the update, as they still run the old connection. SecretSpace for Windows 5.4.0 has the same fixes.

## [5.3.10](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.10) - 2026-12-27

### New in 5.3.10: the entry list scrolls cleanly, however fast

- **The entry list is drawn as one picture** (SEC-61). Each row was made of about a dozen small windows, so in a very fast scroll the rows coming in at the edge could take a moment to appear. The whole list is now put on the screen in one go.
- **A thin line now separates the rows.** It has been part of the design since 5.3.0, but was not always shown.
- **A vault whose file on this computer is damaged no longer stops the sync of the others** (SEC-66). SecretSpace leaves it alone, sends nothing for it, syncs the other vaults and tells you its name at the end.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format or the encryption. SecretSpace for Windows 5.3.11 has the same changes.

## [5.3.9](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.9) - 2026-12-27

### New in 5.3.9: one vault that fails no longer stops the sync

- **The other vaults are still synced when one cannot be** (SEC-64). Until now a sync ended at the first vault with a problem, for example one whose key on the server is not to be trusted, and the vaults after it were not synced. Now SecretSpace leaves that vault alone, syncs the rest and tells you at the end which vault was not synced and why.
- **The same at unlock.** With *Sync when I unlock*, a vault that was changed here and on another device no longer holds up the others. It waits until you press **Sync** and choose what to keep.
- **`secretspace-cli sync` does the same.** It names each vault that was not synced, and its exit code still says that not everything was synced.

Nothing is sent for a vault whose key is not trusted, as before. A server that cannot be reached, or that refuses the login, still ends the sync.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format or the encryption. SecretSpace for Windows 5.3.10, Android 5.1.12 and iPhone 5.1.11 have the same change.

## [5.3.8](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.8) - 2026-12-27

### New in 5.3.8: the entry list scrolls cleanly

- **The entry list stays readable while you scroll it fast** (SEC-61). While you turned the mouse wheel quickly or dragged the scrollbar, rows were empty or half drawn until the list stood still. The list now moves as one piece. In a very fast scroll the rows that are just coming in at the edge can still take a moment to appear.
- **Changing between the light and the dark look no longer leaves the old colour behind the rows.** It could show as a dark box for a moment when you scrolled in the light look, or a light one in the dark look.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format, the encryption or the sync. SecretSpace for Windows 5.3.9 has the same change.

## [5.3.7](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.7) - 2026-12-24

### New in 5.3.7: autofill, AI agents and names in the account file

- **Browser autofill no longer offers a subdomain's login on the parent site** (SEC-55). A login saved for `login.example.com` was also offered on `example.com`. Now it is offered on `login.example.com` and the sites under it only. A login saved for `example.com` or `www.example.com` is still offered on every site under `example.com`. **If a login you expect is missing on a site,** open the entry and change its address to the shorter one, for example `example.com`.
- **Sites that share an ending are kept apart.** A login saved for `github.io`, `co.uk` or `herokuapp.com` itself is not offered on the sites under it, which belong to different people. SecretSpace carries the Public Suffix List for this and looks nothing up online.
- **AI agents: you are asked before the list of your entries is sent** (SEC-53). Until now an agent you had set up got the names, usernames and web addresses of the vaults you chose without a question. Now a window says exactly what is sent, for how many entries. Tick **Names only** to leave out the usernames and web addresses; SecretSpace remembers it. You also find it in *Settings → AI agents (MCP)*. Passwords were never in the list.
- **Vault names and contacts are now encrypted in the account folder** (SEC-48). The file `account.json` showed the names of your vaults, the people you share with and your settings to anyone who could read the folder. Your next unlock encrypts them; there is nothing to do. Your username, the server's address and the number of vaults can still be seen.
- **If that part of the file is damaged,** SecretSpace says so and asks, instead of opening as if you had checked no contacts.
- **Settings and `secretspace-cli status` now say which code does the post-quantum work** (SEC-54). On Ubuntu's own `cryptography` that is Python code that comes with SecretSpace, and it is not constant-time: how long it takes depends on the secret keys. It runs beside the usual encryption, which is not affected. The README says what this means and when it runs. SecretSpace now uses the system's library for each part that has it.

**You cannot simply go back to an older version.** 5.3.6 and older do not open an account that 5.3.7 has opened: they say it was made by a newer SecretSpace. If you want to be able to go back, copy the account folder before you update (*Settings → Backup and export*). The account on your server and your other devices are not affected.

Old backups of the account folder still show the names. Keep them private, or delete the ones you do not need.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format or the sync.

## [5.3.6](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.6) - 2026-12-23

### New in 5.3.6: your Secret Key is locked to this computer

- **A copied account folder is no longer enough to guess your master password** (SEC-47). SecretSpace kept your Secret Key in the account folder under your master password alone. Now it also needs a key that is in your login keyring (GNOME Keyring or KWallet), on this computer only.
- **Nothing to do.** It happens at your next unlock, when the login keyring is open. SecretSpace tells you once. You unlock as before.
- **Keep your Emergency Kit.** You need it if the login keyring is lost, for example after your Linux login password was reset. No kit at hand? *Settings → Security → Emergency Kit → Save kit…*
- **If the login keyring is locked,** your desktop may ask for its password when you unlock SecretSpace. If it stays locked, SecretSpace says so and lets you try again or use the Emergency Kit.
- **No login keyring?** SecretSpace works as before, with the Secret Key under your master password.
- **`secretspace-cli` over SSH** needs the login keyring too. If you are not logged in at the desktop, it is usually locked, and the command line says so.

**Going back to an older version:** 5.3.5 and older do not know the new way. They ask for the Secret Key from your Emergency Kit once. Your entries are not affected.

Old backups of the account folder still hold the Secret Key under your master password alone. Keep them private, or delete the ones you do not need.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format or the sync. One more Ubuntu package: `python3-secretstorage`.

## [5.3.5](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.5) - 2026-12-23

### New in 5.3.5: entries without a password

- **An entry can be saved without a password** (SEC-44): only its name is needed, for a login that uses a passkey, a code by e-mail or another sign-in. The phones (Android, iPhone) already allowed it.
- Such an entry shows **no Password row** in its details, and no Strength, as there is no Address row without an address. Editing an entry can also remove its password; the old one is kept in the entry's history and can be brought back with **Revert**.
- On the command line, `add --no-password` saves an entry without one. Pressing Enter at the password prompt still changes nothing, and now says how.
- Export, import, browser autofill and AI agents (MCP) work with such entries: autofill fills only the username.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format, the encryption or the sync.

## [5.3.4](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.4) - 2026-12-23

### New in 5.3.4: the browser extension from Edge Add-ons

- **Browser autofill accepts the SecretSpace extension from Microsoft Edge Add-ons** (ID `eccjkmopnhafabfccclmionmdfmaelec`), as well as the Chrome Web Store one and the one loaded with *Load unpacked*. Nothing else changed.
- If the extension says *SecretSpace is not connected to this browser* after installing it from the store, open Settings → Browser autofill → Configure… → **Connect browsers** once, then restart the browser.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format, the encryption or the sync.

## [5.3.3](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.3) - 2026-12-22

### New in 5.3.3: the browser extension from the Chrome Web Store

- **Browser autofill accepts the SecretSpace extension from the Chrome Web Store** (ID `nmgbfjeaalhmapaagdhcfhjodihjmohh`), as well as the one loaded with *Load unpacked*. Nothing else changed.
- If the extension says *SecretSpace is not connected to this browser* after installing it from the store, open Settings → Browser autofill → Configure… → **Connect browsers** once, then restart the browser.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format, the encryption or the sync.

## [5.3.2](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.2) - 2026-12-19

### New in 5.3.2: Copy in the Password row, a Check now window, a clearer new-version box

- **Copy password moved:** an entry's header keeps only **Edit** and **Archive**. The password is copied with **Copy** in the Password row, next to **Show**, like the Username and Address rows. Copying works as before: the clipboard is cleared after 30 seconds (a clipboard manager may keep its own copy).
- **Check now opens a small window** (Settings → About): "Checking for a new version…", then **You have the newest version** with the version number, or **Could not reach github.com** with the reason and **Try again**. When a newer version is out, the new-version box opens instead. The check at start (if you turned it on) still only shows a short note.
- **A clearer new-version box:** "SecretSpace X is available. You have Y. Installing it keeps your accounts and vaults.", with the buttons **Later** and **Open the download page**. Only *Open the download page* opens anything: the release page on GitHub. Nothing is downloaded or installed by itself.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format, the encryption or the sync.

## [5.3.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.1) - 2026-12-17

### New in 5.3.1: a clearer AI approval window

The window that asks you before an AI agent runs a command with one of your secrets is redrawn so it reads at a glance. What it asks and what *Allow once* does are unchanged.

- **What is used, first:** the entry's tile and name, the field (password, username, address, notes or 2FA code), the username and the vault. Several fields of one entry are named together (*password and 2FA code*); several entries are listed by name (up to three, then *and N more*).
- **The command on one line**, quoted the way a Linux shell reads it, in a monospace box. A long command wraps inside the box and is never cut off.
- **An amber warning:** refuse unless you asked for this; the command gets the secret and can do anything with it, and the agent sees only the output.
- **Show details** (folded at first): the agent's reason in its own words (not checked), the folder, the command one part per line, and every variable with its field, entry and vault.
- As before: **Refuse** and **Allow once** (pressable after a moment), a 60-second countdown, and closing the window, Esc or no answer counts as Refuse. Nothing is remembered: the next use asks again.

*Works with:* Server 5.0 and 5.1, and every 5.x app. No change to the vault format, the encryption or the sync.

## [5.3.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.3.0) - 2026-12-17

### New in 5.3.0: the new look

SecretSpace has a new layout, chosen from mockups. No change to the vault format, the encryption or the sync: 5.3.0 works with server 5.0 and 5.1 and with every 5.x app.

- **The entry list** is denser and calmer: no letter tiles, the entry's name in bold, the username under it, the time and a small dot in the vault's colour on the right. About twice as many entries fit on the screen.
- **The details** open with a compact header (name, vault, when it changed) and one green action, *Copy password*. Username, password, address and 2FA code sit in one panel, with Notes and History side by side. In a narrow window the header wraps instead of cutting the name.
- **The edit window** has the vault picker beside the name and a hint that the address may also be ssh://, sftp:// or rdp://. **The 2FA secret is now hidden like the password**, and showing a saved one asks for your master password (as showing a 2FA code always did).
- **Unlock**: a plain screen with your account cards, an *Add account* card (create one, or sign in from a server) and the master password.
- **Settings is a page** in the main window, with sections: Security, Sync and server, AI agents (MCP), Browser autofill, Look, Backup and export, About. *Back to entries* (or Esc) returns.
- The sidebar shows your vaults with their colour dots, and your account with the last sync time: press it to sync now.

## [5.2.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.2.1) - 2026-12-16

### New in 5.2.1

**The Address field takes ssh://, sftp:// and rdp://.** The entry field "Web address" is now **Address**, and besides web addresses it also takes the address of an SSH, SFTP or remote-desktop login, for example `ssh://192.168.222.133`, `ssh://user@host:2222` or `rdp://10.0.0.5`. It is stored as you typed it.

- **Copy only:** SecretSpace never opens an ssh://, sftp:// or rdp:// address; it is shown with Copy, without a link. Only http:// and https:// addresses are ever opened, and only in the browser.
- **Never autofilled:** browser autofill never offers such an entry, not even on a web page at the same IP address.
- Other kinds of address (javascript:, file:, mailto: and so on) are still refused. A bare host or IP address still becomes https://, as before.
- Imported ssh://, sftp:// and rdp:// addresses are kept now.
- AI agents (MCP) see the address as before, in the `url` field.

**Update every PC that uses browser autofill to 5.2.1:** 5.2.0 does not know this rule and would offer an ssh entry on a web page at the same address. An older app shows such an entry, but its edit window will not save it until the address is changed.

Nothing else changes: no change to the vault format, the encryption or the sync protocol. 5.2.1 works with server 5.0 and 5.1, and with every 5.0, 5.1 and 5.2 app. The phones get the same change in 5.1.5.

## [5.2.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.2.0) - 2026-12-15

### New in 5.2.0: browser autofill

SecretSpace now fills and saves logins in **Chrome, Edge, Brave and Firefox**, through a browser extension that talks only to the SecretSpace app on this PC. There is no browser login, no account in the browser and no server involved: your passwords never leave the PC.

- **Fill:** click the SecretSpace icon in a login field (or the toolbar button, or Alt+Shift+L) and pick the entry. Nothing is ever filled on its own, on page load or into hidden fields. Only entries for that site are offered (the same host, or one a subdomain of the other).
- **2FA codes:** filled the same way, and SecretSpace asks your master password every time.
- **Save and update:** after you sign in somewhere new, the toolbar button shows **+**; after a changed password it shows **↻**. SecretSpace then asks in its own window which vault to use. Nothing is stored without that confirmation, read-only shared vaults are never offered, and only that site's entries can be updated (the old password stays in the entry's history).
- **Pairing:** each browser is paired once, with a 4-digit code shown in the app and in the extension. Every message is encrypted with that browser's key, and old messages sent again are refused. Settings → Browser autofill lists the paired browsers (with Remove) and a log of fills and saves, which never holds a password.
- If SecretSpace is locked, a request brings it to the front to unlock first.

**Getting started:** Settings → Browser autofill → turn it on → Connect browsers, then restart the browser. Until the extension is in the browser stores, load it by hand from the attached file. Firefox from Snap (the Ubuntu default) may not reach the app yet; Chrome, Chromium, Edge, Brave and a non-Snap Firefox work (see the README, "New in 5.2.0").

The limit, as with every password manager: this is no wall against malware already running as your user.

Nothing else changes: no change to the vault format, the encryption or the sync protocol. 5.2.0 works with server 5.0 and 5.1, and with every 5.0 and 5.1 app.

## [5.1.4](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.1.4) - 2026-12-11

### New in 5.1.4: the list opens at once, and syncing is quicker

- **No more "chunk after chunk".** The entry list now builds only the rows you can see and reuses them as you scroll. With a few hundred entries the list after unlocking appears in about a third of a second instead of several seconds, and it stays that fast with thousands of entries.
- **Keyboard in the list:** Up/Down, Page Up/Down, Home/End move the selection; typing a letter in the list goes to the search box. The scroll position follows the selected entry after a save, a sync or a search.
- **Quicker sync:** a vault that did not change on either side is no longer downloaded, and with server 5.1.7 a whole sync runs over one secure connection. A sync with nothing new goes from about 2 MB and 11 connections to about 70 KB and one. With an older server the app opens a connection per request, as before.
- Same look, dark and light.

Nothing else changes: no change to the vault format, the encryption or the sync protocol. 5.1.4 works with server 5.0 and 5.1 (fastest with 5.1.7), and with every 5.0 and 5.1 app.

## [5.1.3](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.1.3) - 2026-12-11

### New in 5.1.3: faster

- **Faster list.** Search, sort and the end of every sync no longer repaint every entry in the list, and saving an entry no longer rebuilds the whole vault's list. With a few hundred entries, search and sort go from about 2 s to well under half a second, and saving from several seconds to about half a second.
- **Switching vaults** reuses the rows already built: going back to *All vaults* builds nothing.
- **Entry details open faster:** the history is folded behind *Show history (N)* and built when you click it.
- **Faster sync:** one login per sync instead of one per vault (and no sessions left open on the server), and each shared vault's member list is asked for once per sync. If the session expires half-way, the app logs in again by itself.

Nothing else changes: no change to the vault format, the encryption or the sync protocol. 5.1.3 works with server 5.0 and 5.1, and with every 5.0 and 5.1 app.

## [5.1.2](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.1.2) - 2026-12-10

### New in 5.1.2: the admin page link uses the server's own port

- *Settings → Sync → Open server admin page* now asks the server which port its admin page uses (server 5.1.6), instead of assuming 443. When the server's admin page is off, the button says so and opens nothing. The button shows only when the server has an admin page (server 5.1 or newer).
- Small clean-ups: unused code removed, comments and the README brought up to date.

Nothing else changes: 5.1.2 works with server 5.0 and 5.1, and with every 5.0 and 5.1 app. With a server older than 5.1.6 the link keeps using port 443.

## [5.1.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.1.1) - 2026-12-10

### New in 5.1.1: each vault's short id

*Vaults* now shows each vault that is on your server with its short id, e.g. **Vault ID 4c7f7ed9**: hover for the whole id, click to copy it. It is the id the server's admin page lists the vault by (a vault's name is encrypted, so the server never sees it), and server 5.1.5 lets the admin give each vault a label there. `secretspace-cli vaults` shows it too. Vaults only on this PC show no id.

Nothing else changes: 5.1.1 works with server 5.0 and 5.1, and with every 5.0 app.

## [5.1.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.1.0) - 2026-12-07

### New in 5.1: server admin moved to the server's web page

The *Server admin* window is gone from the app. Server admin is now a web page served by SecretSpace Server 5.1 itself: *Settings → Sync → **Open server admin page*** opens `https://<your server>/admin` in your browser. Set up a web admin on the server first (`secretspace-setup admin password NAME`).

Nothing else changes: 5.1 works with server 5.0 and 5.1, and with every 5.0 app.

## [5.0.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v5.0.0) - 2026-12-06

### SecretSpace 5.0 for Linux: post-quantum only

**SecretSpace 5.0 is post-quantum only**, and every SecretSpace app and server now has the same version number: the same 5.x works together.

- **Always on:** no switch any more. Each account's post-quantum keys (ML-KEM-768, ML-DSA-65) are published at the first sync.
- **Only post-quantum from now on:** vault keys are wrapped with X25519 + ML-KEM-768 and signed with Ed25519 + ML-DSA-65; every batch of change-log lines gets an ML-DSA-65 seal.
- **Old vaults upgrade by themselves:** an owner's device gives every vault still protected the classic way a new key at sync, once every member is on 5.0.
- **New fingerprint:** it now covers the post-quantum keys too, so the number you compare has changed. People you already checked stay checked; compare once more when you can.
- **Sharing** needs the other account to be on 5.0 (it must have post-quantum keys).
- **Activity** marks each line *post-quantum*, *not sealed yet* or *classic*.

**Update everything together:** server 5.0.0 refuses apps older than 5.0 (they say so and change nothing), and 5.0 apps need server 5.0.0. Update the server first, then every device. Each device can go straight to 5.0 from the version it has now.

On Ubuntu 22.04 and 24.04 the package's bundled pure-Python libraries supply ML-KEM and ML-DSA; Ubuntu 26.04 uses its own. The version jumps from 2.15 to 5.0 to match every other SecretSpace app.

## [2.15.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.15.0) - 2026-12-06

### New: post-quantum seals on the change log (step 2)

Every change in a shared vault is written to its change log, and each line is signed by its author (Ed25519), so nobody can fake or alter a line unnoticed. 2.15 adds a quantum-safe layer without making vaults heavy: instead of one large signature per line, each author adds one **ML-DSA-65 seal** per sync, covering all of that author's new lines.

- **Nothing to turn on:** it follows *Settings → Post-quantum protection*. Seals are made at Sync.
- **Activity** marks a line *post-quantum* when a valid seal from its own author covers it. A seal that does not check out is noted under the list and ignored; it never marks a line as bad.
- **Small:** about 4.4 KB per seal, at most 200 kept per vault. Older SecretSpace versions keep the seals untouched.
- Sync no longer stops when the server lists a key copy that cannot be read; that copy is skipped.

The same as Windows 4.17.0; Android 1.3 and iPhone 0.4 follow. No server update needed. On Ubuntu 24.04 the bundled pure-Python library supplies ML-DSA.

## [2.14.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.14.0) - 2026-12-05

### New: post-quantum signatures on vault keys (step 2)

Each vault key that reaches a member carries the signature of the account that handed it out, so a dishonest server cannot slip in a key of its own. That signature was Ed25519 alone; 2.14 adds an **ML-DSA-65** signature next to it.

- **Nothing to turn on:** it follows *Settings → Post-quantum protection*. With the switch on and SecretSpace Server 2.7.0 (Linux) / 2.6.0 (Windows), new vaults, sharing and *Change key* are signed both ways.
- **Existing vaults get it at the next Sync:** your device adds the post-quantum signature to every copy of a vault key you signed — yours and the ones you made for others — after checking each one's classic signature. No new key is needed.
- **Checking:** a key that carries a post-quantum signature is accepted only when it checks out against the signer's verified post-quantum key. Keys from before keep working with their classic signature.

The same as Windows 4.16.0; Android 1.2 and iPhone 0.3 follow. On Ubuntu 24.04 the bundled pure-Python library supplies ML-DSA, as it does ML-KEM.

## [2.13.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.13.0) - 2026-12-05

### New: post-quantum protection (step 1)

A vault's key travels to its members wrapped to each member's public key. Until now that was X25519 alone, which a future quantum computer could break: whoever copies the server's store today could open those vault keys later. 2.13 adds a quantum-safe layer.

- **Settings → Post-quantum → Post-quantum protection**, **off** by default. Turn it on once **every device of the account** has a version with it: an older app cannot open a key wrapped the new way. It needs SecretSpace Server 2.6.0 (Linux) / 2.5.0 (Windows); with an older server it says so and stays off.
- **Hybrid:** vault keys are wrapped with **X25519 + ML-KEM-768** together, secret as long as either holds. Your new vaults, sharing and *Change key* use it when the member is ready too; otherwise the classic wrap, as before.
- **Your fingerprint does not change.** The post-quantum keys come from your keyset (the same on every device) and are vouched for by your signing key and an **ML-DSA-65** signature; keys whose signatures don't check out are ignored, so a server cannot swap them in.
- **Members** shows each member's copy as *post-quantum* or *classic*.
- **Upgrade to post-quantum:** a key already wrapped the classic way may already have been copied, so for a vault you own whose members all have post-quantum keys, *Members* offers the upgrade: a new key, the vault re-encrypted, every copy post-quantum. Never done by itself.

The same as Windows 4.15.0; Android 1.1 and iPhone follow with the same feature. Nothing changes until you turn the switch on; older vaults and apps keep working.

**On Ubuntu 24.04** the system's python3-cryptography (41) has no ML-KEM / ML-DSA, so the package now carries two small pure-Python libraries for them (kyber-py 1.2.0, dilithium-py 1.5.1, hash-pinned). They are used only when the system library lacks the algorithms; opening a key takes about 9 ms.

## [2.12.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.12.1) - 2026-11-30

SecretSpace for Linux **2.12.1**: a shared vault you were removed from goes right after unlock.

### Changed
- Right after you unlock, the app asks the server which shared vaults you are still in, **every time**. It is not a setting.
- A vault you were removed from, or whose owner deleted it, goes from this device at once: *No longer shared with you, so removed from this device*. Before, it stayed until the next Sync.
- Nothing else is synced by this check; **Sync when I unlock** still decides whether a full sync runs too. If the server cannot be reached, nothing changes. Same change in Windows 4.14.1 and Android 0.13.3.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.12.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.12.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.12.0) - 2026-11-29

SecretSpace for Linux **2.12.0**: the server admin window.

### What's new
- Settings → Sync → **Server admin…** manages your SecretSpace server from the app: **Status** (version, uptime, disk, accounts, vaults, HTTPS certificate and its expiry), **Accounts** (last login, vaults, space; disable, enable, delete with the name typed to confirm), **Sign-up code** (show, copy, new code, turn sign-up off) and **Log** (logins, failed logins, admin actions, recent requests).
- It is off until the server's admin turns it on, on the server: `sudo secretspace-setup admin add NAME`. The window asks for your master password and never shows what is in a vault: the server cannot read that.

*Works with:* SecretSpace Server **2.1.0 or newer** for everything else; the admin window needs Server **2.5.0** (Linux) / **2.4.0** (Windows). Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.11.1; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.11.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.11.1) - 2026-11-29

SecretSpace for Linux **2.11.1**: a removed vault that was put back no longer blocks sync.

### Fixed
- Before, a removed member's copy was kept, marked, with **Put back**. Putting it back made every later sync fail: *The server already has another vault with the id of …* (the server still holds that vault for its members), and nothing synced.
- Now such a copy is deleted at the next sync, as a removed member's copy is (*no longer shared with you, so removed from this PC*), and the sync goes on.
- **Put back** is offered only for a vault you own. Same fix in Windows 4.13.1 and Android 0.13.2.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.11.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.11.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.11.0) - 2026-11-28

SecretSpace for Linux **2.11.0**: a removed member keeps no copy.

### What's new
- When an owner removes you from a shared vault, or deletes it, your devices delete their copy of it at their next sync and say so: *no longer shared with you, so removed from this PC*. Before, the last copy stayed, marked.
- A vault you **own** is still kept when it disappears from the server (deleted on another of your devices, or lost by the server), so you can *Put back*. A sync never deletes an owner's vault.
- No app can take back what a removed member already saw, wrote down or exported, and a device that never syncs again keeps its copy: change the passwords that matter. Update every device (Windows 4.13, Android 0.13) for this to hold everywhere.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.10.1; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.10.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.10.1) - 2026-11-28

SecretSpace for Linux **2.10.1**: a fix for importing.

### Fixed
- A CSV export where a password holds both a comma and a quote (Chrome writes `"p,w""1"`) was imported as `p,w"1"` (one quote too many) when no other field in the file had a quote. SecretSpace now reads every CSV the way the exporters write it and only works out the separator (comma, semicolon or tab) itself. Entries imported before are not changed: if a password you imported has a `"` in it, check it against the site.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.10.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.10.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.10.0) - 2026-11-25

SecretSpace for Linux **2.10.0**: shared mark, sync at unlock.

### What's new
- An entry in a vault other people are in says **shared** in the list and in its details.
- **Sync when I unlock** in *Settings → Sync*: off until you turn it on, on this device only. If the server cannot be reached it says so and you go on working; a question about a conflict waits until you press Sync.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.9.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.9.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.9.0) - 2026-11-25

SecretSpace for Linux **2.9.0**: AI agents (MCP).

### What's new
- **An AI agent can use a credential without seeing it**, and without a `.env` file: `secretspace-cli mcp` is an MCP server. [How to connect it](https://github.com/usermaneGermane/SecretSpace-Client-Linux#readme)
- **Set up in *Settings → AI agents (MCP)*:** turn it on, choose the vaults agents may use, copy the configuration for your AI tool. Off until then; every other vault stays out of reach, and nothing is reachable while the app is locked.
- **You are asked every time**: a window shows the exact command and the credentials it would get. They go to that command as environment variables, and its output comes back with the values replaced by `[hidden]`.
- Agents can list names, usernames and web addresses of chosen vaults. They cannot add or change anything. What was asked is kept in an encrypted log on this device.
- Allow only commands you understand: an allowed command can do anything with what it gets.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.8.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.8.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.8.0) - 2026-11-25

SecretSpace for Linux **2.8.0**: the command line.

### What's new
- **`secretspace-cli`** works in the same accounts and vaults as the app: list, show, get, copy, add, edit, archive, restore, delete, move, generate, sync. `secretspace-cli --help` lists them.
- **The master password is always typed** at a hidden prompt; nothing unlocks unattended. `unlock` keeps the account's keys (not the password) in memory for 10 minutes (1 to 60).
- A secret goes to a pipe or the clipboard, and to the screen only with `--print`. New passwords are typed, generated or piped in, never an argument.
- **One program at a time.** While the app has an account open, the command line reads but does not change or sync. For the same reason an account now opens in one window only; before, two windows could overwrite each other's changes.
- A sync conflict is left for the app to ask about.
- It is `/usr/bin/secretspace-cli`, and needs no desktop except for `copy`.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.7.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.7.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.7.0) - 2026-11-25

SecretSpace for Linux **2.7.0**: move an entry to another vault.

### What's new
- **Move an entry to another vault.** Open *Edit*, pick the vault beside *Save changes* and save. It moves with its earlier versions and 2FA. For a shared vault the app first says who gains or loses access.
- The original waits in the Archive as *moved to “Work”* and is deleted once the copy is on your server (without a server, at once). Until then you can restore it.
- **Fixed:** with an entry's form open while a sync updated its vault, saving said "Account updated" but the change was lost.

**Update every device.** Versions before Windows 4.8 / Linux 2.7 ask once about a moved entry as missing; keeping it there makes a second copy.

*Works with:* SecretSpace Server **2.1.0 or newer**; no server update is needed for this version. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.6.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.6.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.6.0) - 2026-11-25

SecretSpace for Linux **2.6.0**: the app, the server and your vaults check each other's versions.

### What's new
- **The app and the server tell each other their versions.** Settings → Sync shows the server's version after a sync. A server can ask for a minimum app version, and the app then says so plainly. The app's version goes to your own sync server only.
- **A vault can say which version it needs.** When a newer SecretSpace adds something this version could damage, the vault opens here **read-only** and names the version to update to. Nothing marks vaults yet.
- Changes made on this device before it heard of the mark stay on it, the other vaults sync as usual, and they merge once SecretSpace is updated.
- Long messages at the bottom of the window wrap instead of being cut off.

**Update every device.** Versions before Windows 4.7 / Linux 2.6 do not know the mark.

*Works with:* SecretSpace Server **2.1.0 or newer**; the server's version is shown from Server-Windows 2.3.0 / Server-Linux 2.4.0. Update the server first. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.5.0; no format change. [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility)

## [2.5.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.5.0) - 2026-11-24

SecretSpace for Linux **2.5.0**: nothing a newer version wrote is lost.

### What's new
- **Fields this version does not know are kept.** When a newer SecretSpace adds something to your entries or vaults, this version keeps it through saving, editing, syncing, the history and a shared vault's change log, even though it cannot show it. Until now unknown entry fields were dropped, and the loss synced to your other devices.
- Reverting an entry brings such a field back with the rest. In a sync conflict, a side that has any says *details from a newer SecretSpace*.
- **Which versions work together** is now in one table: [Compatibility](https://github.com/usermaneGermane/SecretSpace-Client-Linux#compatibility).

**Update every device.** Devices before Windows 4.6 / Linux 2.5 drop such fields as before.

*Works with:* SecretSpace Server **2.1.0 or newer**. Other devices on Windows 4.0 / Linux 2.0 or newer. Same accounts and vaults as 2.4.1; no format change.

## [2.4.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.4.1) - 2026-11-19

SecretSpace for Linux **2.4.1**: fixes a freeze on Sync.

### What's fixed
- **The window could freeze for good after Sync.** At random, starting Sync (or the update check) could leave SecretSpace hung, so that it had to be killed. Python's memory cleanup sometimes ran on the new background thread and freed an old font there, and that thread and the window then waited for each other forever. The cleanup now runs only on the window's own thread. Nothing was ever lost when it happened, and nothing changes in what the app stores.
- Found by our end-to-end tests: one of them froze in 3 of 4 runs before the fix and passed 4 of 4 after it.

## [2.4.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.4.0) - 2026-11-19

SecretSpace for Linux **2.4.0**: every entry gets a name and a web address you can click.

### What's new
- **Two fields where there was one.** An entry now has a **Name** ("GitHub", "Work mail") and, optionally, a **Web address** (`github.com/login`). The old "Website / App" field became the Name, so your entries keep what you typed there; the web address starts empty, so fill it in when you edit an entry. If you type `github.com`, it is saved as `https://github.com`.
- **The address is a link.** On the entry's card it shows underlined. A left click opens it in your default browser (through `xdg-open`), and *Copy* copies it.
- **Only web links open.** Only `http://` and `https://` addresses are links. Anything else (`file:`, `javascript:`, …) is refused when you save. An address like that which is already in a vault (a shared vault can be written by other people) is shown as plain text and never opened.
- **Search finds an entry by its address too.**
- **Import keeps both.** Chrome, Bitwarden, LastPass and KeePass exports bring the name *and* the address. Before, the address was cut down to a name and the rest was dropped. The CSV export fills its `url` column.
- Changing the address is an edit like any other: it goes into the entry's history and can be reverted.
- **The entry window fits small screens.** Its fields scroll while *Cancel* and *Save* stay put. No dialog is ever taller than the screen any more.

### ⚠️ Update every device first
Put **every** device on 2.4.0 (Windows: 4.5.0) **before you type in any web addresses**. An older version does not know the field: when it saves an entry it leaves the address out, and that edit then syncs to your other devices. Nothing else is affected, and the account format does not change.

## [2.3.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.3.1) - 2026-11-18

SecretSpace for Linux **2.3.1**: the dock knows the window is SecretSpace.

### What's fixed
- **The running app now sits on SecretSpace's own icon in the dock.** Its window called itself `tk`, while the menu entry looks for `secretspace`. GNOME (and other docks) use that name to tie a window to its app, so the running SecretSpace showed as a separate, unnamed app, and pinning didn't group them. Found by testing 2.3.0 on a real Ubuntu 26.04 desktop.
- Nothing else changes: same accounts, same vaults.

## [2.3.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.3.0) - 2026-11-17

SecretSpace for Linux **2.3.0**, the same as SecretSpace for Windows 4.4.0: the look, finished.

![The main window, dark](https://raw.githubusercontent.com/usermaneGermane/SecretSpace-Client-Linux/v2.3.0/docs/screenshots/main-dark.png)

### What's new
- **Readable everywhere.** Every text colour now meets WCAG AA (4.5 : 1) on every surface it can appear on, in light and dark, and a test checks all of them. Fixed along the way:
  - red outline buttons whose text all but vanished under the pointer;
  - the chosen option in the sync conflict window, in light mode;
  - white text on red buttons in dark mode;
  - red text on dark cards.
- **One scale for type, spacing and corners.** Sizes come from a named scale instead of numbers set screen by screen, so dialogs line up. Some are a few pixels taller.
- **Dialogs stay on the screen.** When the main window sat low, a tall dialog could open with its buttons below the bottom of the screen.
- **A sharper icon at every size.** The package installed only a 512 px picture, which menus and docks shrank to a smudge. It now installs 16 to 512 px, and the windows get their own sizes. The icon is cropped to the shield.
- **Smaller fixes:**
  - the "copied" message no longer sits across the edge of the entry's card;
  - the Import window shows a long folder path in full.
- Nothing changes in what the app stores: it opens the same accounts and vaults.

## [2.2.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.2.0) - 2026-11-15

SecretSpace for Linux **2.2.0**, the same as SecretSpace for Windows 4.2.0: a check for new versions.

### What's new
- **Settings → Updates → Check now** asks GitHub for the newest release. If there is one, it offers to open its download page; otherwise it says you have the newest version.
- **Check when SecretSpace starts**: a switch, **off** until you turn it on. When on, the check runs quietly at each start and speaks up only when a new version is out.
- A check is one HTTPS request to `api.github.com`. Nothing about you or your vaults is in it, and nothing is downloaded or installed by the app.

## [2.1.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.1.0) - 2026-11-15

SecretSpace for Linux **2.1.0**, the same as SecretSpace for Windows 4.1.0: change the sync settings without starting over.

### What's new
- **Settings → Sync → Edit…** (the row *Server address or certificate*, above *Disconnect*) opens the server's address and certificate file **filled in**. Change one or both and press *Save & sync*. There is no need to disconnect and set up again.
- **No token needed** to do that. The account is on the server already, and each device logs in with the account's own login; the server's token only creates an account. It is asked for only if the new address is a server that does not have the account yet.
- When the address and port stay the same (also `http://` → `https://`), it is the same server and every vault stays in step with it.
- *Choose a file…* picks the certificate; a missing file is named; saving with nothing changed says so.
- *Synced with* shows the certificate file's name under the address.

## [2.0.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.0.1) - 2026-11-15

SecretSpace for Linux **2.0.1**: ready for HTTPS.

### Fixed
- **Switching a synced account to `https://` kept nothing.** Changing the server address from `http://` to `https://` — the same address and port, after the server's new `tls` command — counted as moving to another server: every vault forgot what it had last agreed with the server, and the next sync could bring back entries that had been deleted. The same address and port is now the same server, whatever the scheme.

### Switching to HTTPS
Once the server has it (Sync Server 2.2.0, `tls` command):
1. Copy the server's `server.crt` to this computer.
2. *Settings → Sync → Set up…*: change `http://` to `https://` (same address and port), choose the copied file as the certificate file, *Connect & sync*. No token is needed.

## [2.0.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v2.0.0) - 2026-11-14

SecretSpace for Linux **2.0.0**, the same release as SecretSpace for Windows 4.0.0: nothing carries the project's old name any more.

SecretSpace 3 (Linux 1.x) still carried the old name (PassMan) where nobody looks: in the labels its keys are made with, in the markers at the start of its files, in the name of its data folder. 2.0.0 uses its own name everywhere. **The cryptography is unchanged; the file format is new, and an account from SecretSpace 3 is converted the first time you unlock it.**

### What happens
- **At the first start:** the data folder `~/.local/share/passman` is renamed to `~/.local/share/secretspace`, if yours still had the old name (renamed, not copied).
- **At unlock:** "This account will be converted". *Save a copy first…* keeps a copy of the account as it is; *Convert* does it. Your entries, vaults, master password and recovery words stay the same.
- **Then:** type your 12 recovery words once, so the recovery copy is converted too (the words stay the same). *Later* is fine; Settings → Security has it.
- **At the next sync:** the server is told, and your vaults are stored in the new format. A **shared** vault moves by itself once every member has updated.
- **Your Emergency Kit stays valid:** a Secret Key printed as `A3-…` is accepted; it is shown as `A4-…` now.
- **Fingerprint digits change.** Compare fingerprints with someone only once you have both updated.

**Going back:** install [1.1.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.1.0) (`sudo apt install --allow-downgrades ./secretspace_1.1.0_all.deb`) and restore the copy you saved at the conversion question.

## [1.1.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.1.0) - 2026-11-13

SecretSpace for Linux **1.1.0**: the new look, the same as SecretSpace for Windows 3.1.0.

### What's new
- **Light and dark.** The app follows the desktop; *Settings → Appearance* chooses one.
- **A typeface of its own**, Manrope, and line icons the app draws itself.
- **The main window has three columns:** your vaults down the left (with how many entries each has, and "shared" where other people are in it), the entries, and the selected entry. *Sync* and *Lock* sit with your account at the bottom left.
- Entries, vaults and members are cards of their own, with pastel tiles.
- Nothing changes in what the app does or stores: it opens the same accounts.

### On Linux
- Tested in CI only (Ubuntu 22.04 and 24.04, on a virtual display), not yet on a real desktop.

### Upgrading
- **From 1.0.0:** install the package; it replaces 1.0.0. Accounts and vaults are untouched. Going back is installing 1.0.0 again (`sudo apt install --allow-downgrades ./secretspace_1.0.0_all.deb`).
- **From 0.x:** your 0.x vaults are not converted, changed or deleted. You create an account and **Import** them; the README has the steps. **Back up first:** copy `~/.local/share/secretspace` (or `~/.local/share/passman`). Sync needs the server updated to 2.0.0.

## [1.1.0-alpha.3](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.1.0-alpha.3) - 2026-11-13 (pre-release)

SecretSpace for Linux **1.1.0-alpha.3**: a **test version** of the new look, the same as SecretSpace for Windows 3.1.0-alpha.2. For real use, take the release marked **Latest** (1.0.0).

### What's new
- **Light and dark.** The app follows the desktop, asked once at start; *Settings → Appearance* switches to light or dark.
- **A typeface of its own:** Manrope, in the package. It is copied to `~/.fonts` at the first start.
- **The main window has three columns:** your vaults down the left, the entries, and the selected entry. *Sync* and *Lock* sit with your account at the bottom left.
- Entries are cards of their own; the Members window is rebuilt; the strength meter is readable in both modes.
- The package's `copyright` file now names the licence, GPL-3.0-only.
- Tested in CI only (Ubuntu 22.04 and 24.04, on a virtual display), not yet on a real desktop.

## [1.0.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0) - 2026-11-12

SecretSpace for Linux **1.0.0**: the first release of **SecretSpace 3** for Linux, the same as SecretSpace for Windows 3.0.0.

### What's new
- **Accounts** instead of one vault file per user: a master password, a **Secret Key** (in your Emergency Kit) and a **12-word recovery phrase**.
- **A stronger lock:** the key comes from the master password and the Secret Key through Argon2id.
- **Several vaults** in one account, each with its own key.
- **Sync through your own server** (SecretSpace Sync Server **2.0.0**). Your vaults are files on your device, so they open with no network.
- **Sharing a vault** with other accounts on your server, as owner, editor or reader, after a fingerprint check. Removing a member gives the vault a new key.
- **Who changed what:** a signed record in every vault that all its members can read. It never records who viewed or copied a password.
- **Recovery:** *Forgot your master password?* opens the account with the 12-word phrase.
- **Signed vault keys:** a dishonest sync server cannot hand the app a key of its own.
- Entries, archive, history, 2FA codes, generator and export work as before.

Not in this release: a company setup (admin console, invites), adding someone before they have an account, moving an entry between vaults, and *Sync when I unlock*.

### On Linux
- The Secret Key is kept under your master password, so a recovery makes a new Secret Key and a new Emergency Kit.
- Tested in CI only (Ubuntu 22.04 and 24.04, on a virtual display), not yet on a real desktop.

### Upgrading from 0.x
- **Your 0.x vaults are not converted, changed or deleted.** You create an account and **Import** them; the README has the steps.
- **Back up first:** copy `~/.local/share/secretspace` (or `~/.local/share/passman`).
- Sync needs the server updated to 2.0.0. It keeps serving 0.x and 2.x apps.
- **Going back:** install [0.11.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.11.0) again; it opens the 0.x vaults as you left them.

## [1.0.0-alpha.8](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.8) - 2026-11-12 (pre-release)

SecretSpace for Linux **1.0.0-alpha.8**: a **test version**, not for real passwords yet, and a **security fix** for the earlier test versions. For real use, take the release marked **Latest**; it is not affected.

### Security fix
- **Who is affected:** the test versions alpha.6 and alpha.7, when an account syncs with a server. Update if you tried them.
- **The problem:** the app took whatever vault key the server listed for it. A dishonest server, or someone who broke into it, could hand out a key of its own and read the vault the app uploaded under it at the next sync.
- **The fix:** every vault key is now signed by the account that made it, and the app checks the signature before it takes a key.
  - A key for a vault this device already has must be signed by your own account, by whoever signed the key it holds, or by a member whose fingerprint you compared.
  - A key with no signature, an older key put back, or a second key in place of the current one is refused. Nothing is changed and nothing of that vault is uploaded.
- **Needs SecretSpace Sync Server 2.0.0-alpha.5.** With an older server only the Personal vault syncs.
- Vaults made with alpha.6 / alpha.7 are signed at the next sync by a device that already holds them.

### Also new
- A vault shared by someone whose fingerprint you have not compared shows them as **not checked**. Compare fingerprints in *Members* to change that.
- *Remove* and *Change key* name the members whose fingerprint was never checked on this device.
- An unencrypted `http://` address of another machine asks before it is used.
- Not yet: the company setup (admin, invites) and recovery with an admin's approval.
- The same as SecretSpace for Windows 3.0.0-alpha.8.

## [1.0.0-alpha.7](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.7) - 2026-11-12 (pre-release)

SecretSpace for Linux **1.0.0-alpha.7**: a **test version**, not for real passwords yet. For real use, take the release marked **Latest**.

### What's new
- **Recovering an account.** A forgotten master password is no longer the end.
  - **Forgot your master password?** on the login screen asks for the account name and your 12-word recovery phrase, then a new master password.
  - Nothing is lost: every vault and every share is still there.
  - You get a **new phrase** to write down. The old one stops working.
  - On a PC that does not have the account, it comes from your server, with all its vaults.
  - If the account is on a server, the server is changed first. If it can't be reached, nothing changes. Your other devices then sign in again with the new password.
  - An account on a server needs SecretSpace Sync Server **2.0.0-alpha.4**.
- **A new recovery phrase when you want one.** *Settings → Recovery phrase → New phrase…* replaces a phrase that was lost or seen.
- **On Linux a recovery makes a new Secret Key.** The stored one is sealed under the forgotten password, so it can't be read. Save the new Emergency Kit the recovery shows you; the old kit stops working.
- Not yet: the company setup (web admin, invites) and recovery with an admin's approval.
- The same as SecretSpace for Windows 3.0.0-alpha.7.

## [1.0.0-alpha.6](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.6) - 2026-11-11 (pre-release)

SecretSpace for Linux **1.0.0-alpha.6**: a **test version**, not for real passwords yet. For real use, take the release marked **Latest**.

### What's new
- **Sharing a vault** with other accounts on the same server. It needs SecretSpace Sync Server **2.0.0-alpha.3**.
  - In **Vaults → Members** an owner adds a person as *owner*, *editor* or *reader*.
  - Before the first share you compare **fingerprints** with the other person (they read theirs from their own Members window). This keeps a dishonest server from slipping in its own key.
  - **Remove** takes a member out and gives the vault a **new key** in the same step, so they can open nothing written afterwards. What they already saw they may have kept.
  - A member can **leave** a vault. An owner can also change the key without removing anyone.
  - A reader sees and copies entries, but cannot change them.
- **Who changed what.**
  - Every save adds lines to the vault's own change log, for example *user1 changed the password of “Mail”*. Each line is signed by its author and synced with the vault.
  - **Vaults → Activity** shows the log to every member and marks a line whose signature does not match its author.
  - In a shared vault, an entry and each of its earlier versions say who changed them.
  - Owners can also read the **server log**: uploads, members added and removed, key changes.
  - Values are never recorded, and neither is who looked at an entry or copied a password.
- Not yet: adding someone before they have an account, and the web admin for a company's server.
- The same as SecretSpace for Windows 3.0.0-alpha.6.

## [1.0.0-alpha.5](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.5) - 2026-11-11 (pre-release)

SecretSpace for Linux **1.0.0-alpha.5**: a **test version**, not for real passwords yet. For real use, take the release marked **Latest**.

### What's new
- **Several vaults in one account.**
  - Besides the *Personal* vault you can make more (*Home*, *Work*, a project) in the new **Vaults** window, and rename or delete them there.
  - The menu above the list picks which vault is shown. *All vaults* shows them together, each row naming its vault, and search covers them all.
  - A new entry goes to the vault picked in the menu, or to the one you choose in the *Add an entry* window.
  - Every vault has its own key.
- **Sync covers every vault**, each with its own merge and conflict questions. It needs SecretSpace Sync Server **2.0.0-alpha.2**. With an older 2.0 server only the Personal vault syncs, and the app says so.
- **A vault deleted on one device is kept on the others.** It is marked, no longer synced, and stays until you delete it there too or put it back.
- **Deleting a vault** asks for your master password and deletes on the server first. If the server can't be reached, nothing is deleted.
- Import, export, the archive and the archive-purge setting follow the vault menu.
- Not yet: moving an entry from one vault to another, and sharing a vault with other people.
- The same as SecretSpace for Windows 3.0.0-alpha.5.

## [0.11.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.11.0) - 2026-11-10

SecretSpace for Linux **0.11.0**: the stable version for your real passwords.

### What's new
- **A smoother look.**
  - Rounded corners are drawn smoothed instead of in pixel steps, on every screen and dialog.
  - The sign-in screen's padlock and key are redrawn with smooth edges; the padlock has a rounded body and a keyhole.
  - An entry's coloured header has room around its letter tile.
- Nothing else changed: same features, same vault files, same sync. The same as SecretSpace for Windows 2.13.0.

As always, back up your vault folder before an upgrade.

## [1.0.0-alpha.4](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.4) - 2026-11-10 (pre-release)

SecretSpace for Linux **1.0.0-alpha.4**: a **test version**, not for real passwords yet. For real use, take the release marked **Latest**.

### What's new
- **A smoother look.**
  - Rounded corners are drawn smoothed instead of in pixel steps, on every screen and dialog.
  - The sign-in screen's padlock and key are redrawn with smooth edges; the padlock has a rounded body and a keyhole.
  - An entry's coloured header has room around its letter tile.
- Otherwise the same as 1.0.0-alpha.3. The same as SecretSpace for Windows 3.0.0-alpha.4.

## [1.0.0-alpha.3](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.3) - 2026-11-10 (pre-release)

SecretSpace for Linux **1.0.0-alpha.3**: a **test version**, not for real passwords yet. For real use, take the release marked **Latest**.

### What's new
- **Sync for accounts.** An account can now be put on a SecretSpace Sync Server **2.0.0-alpha.1** or later (Settings > Sync > *Set up…*):
  - the first device creates the account on the server, using the server's token as the sign-up code;
  - other devices use **Sign in from a server** on the start screen, with the account name, master password and, the first time on a device, the Secret Key;
  - **Sync** merges changes from both sides (the same three-way merge as 0.x), and *Disconnect* takes the account off the server on this device.
- **Changing the master password** of a synced account updates the server too, so the other devices keep signing in with the new password.
- **What the server never sees:** the master password, the Secret Key or the vault key.
- Otherwise the same as 1.0.0-alpha.2. The same as SecretSpace for Windows 3.0.0-alpha.3.

## [0.10.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.10.0) - 2026-11-09

SecretSpace for Linux **0.10.0**: the stable version for your real passwords. It matches SecretSpace for Windows 2.12.0.

### What's new
- **PassMan is now SecretSpace.** Another password manager already uses the name PassMan. This release is 0.9.0 with the new name. Nothing else changed: same features, same vault files, same sync.
  - The package is now `secretspace`: the command `secretspace`, files in `/usr/lib/secretspace`, a menu entry "SecretSpace".
- **Upgrading from the `passman` package:**
  - `sudo apt install ./secretspace_0.10.0_all.deb` replaces it in one step (`Conflicts`/`Replaces`/`Provides: passman`).
  - Your vaults stay in `~/.local/share/passman`, which SecretSpace keeps using. Nothing is moved.
  - CI checked this by upgrading the real passman 0.9.0 package on Ubuntu 22.04 and 24.04.
- Licence: GPL-3.0-only (was MIT), and a `SECURITY.md`.

## [1.0.0-alpha.2](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.2) - 2026-11-09 (pre-release)

SecretSpace for Linux **1.0.0-alpha.2**: a **test version**, not for real passwords yet. For real use, take the release marked **Latest**.

### What's new
- **Renamed from PassMan to SecretSpace.** Another password manager already uses the name PassMan.
  - The package is now `secretspace`: the command `secretspace`, files in `/usr/lib/secretspace`, a menu entry "SecretSpace".
  - It **replaces the `passman` package in one step** (`Conflicts`/`Replaces`/`Provides: passman`).
  - Your vaults stay in `~/.local/share/passman`, which SecretSpace keeps using. Nothing is moved.
  - CI checked this by upgrading the real passman 0.9.0 package.
- Otherwise the same as 1.0.0-alpha.1: accounts with a Secret Key and a 12-word recovery phrase, Argon2id, and importing 2.x vaults. **No sync yet.** The same as SecretSpace for Windows 3.0.0-alpha.2.

## [1.0.0-alpha.1](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v1.0.0-alpha.1) - 2026-11-08 (pre-release)

**A test version, for the lab only. For real use keep [0.9.0](https://github.com/usermaneGermane/PassMan-Client-Linux/releases/tag/v0.9.0).**

This is the same as PassMan for Windows 3.0.0-alpha.1: accounts with a Secret Key and a 12-word recovery phrase, Argon2id, and importing 2.x vaults with their history. It has no sync yet. It opens PassMan 3 accounts only, so do not install it over 0.9.0: your vaults would not show up (they are not changed).

On Linux the Secret Key is kept under your master password, because there is no DPAPI. A copy of the account folder therefore opens with the password alone, the same as a 2.x vault file. Account folders are `700` and their files `600`.

The file is named `passman_1.0.0-alpha.1_all.deb` because GitHub does not allow `~` in asset names. Inside, the package version is `1.0.0~alpha.1`, which apt sorts after 0.9.0 and before 1.0.0.

## [0.9.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.9.0) - 2026-11-08

**Sync when I unlock** — the same as PassMan for Windows 2.11.0. A new setting in Settings → Sync, off by default. When it is on, unlocking a vault syncs it. If the server can't be reached, PassMan says so once and keeps working offline. The setting is kept per vault and per PC.

The package now depends on `python3-argon2` (Ubuntu *universe*). It is for the 3.0 account cryptography, which ships here but the app does not use yet. Nothing changes on disk.

Install: `sudo apt install ./passman_0.9.0_all.deb` (Ubuntu 22.04 or newer).

## [0.8.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.8.0) - 2026-11-07

PassMan for Linux 0.8.0 (matches PassMan for Windows 2.10.0).

### What's new

- **2FA codes**, as in PassMan for Windows 2.10.0. Paste the secret (or `otpauth://` link) a site shows into *2FA secret* when adding or editing an entry. The entry's page then has a hidden **2FA code** box: **Show** asks for your master password every time, then shows the live code with a countdown and **Copy** (cleared after 30 s, like a password). Leaving the entry or locking hides it again. A secret that can't produce codes is refused on save, with the reason.
- **Constant-time master-password checks** in the re-ask dialogs.

A 2FA code kept next to its password is a single factor if someone opens your vault — keep email and banking 2FA on your phone.

Vault format unchanged. Vaults move between Windows and Linux as before.

## [0.7.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.7.0) - 2026-11-07

PassMan for Linux 0.7.0 (matches PassMan for Windows 2.9.0).

### What's new

- **The black-and-green redesign**, as in PassMan for Windows 2.7.0 and 2.9.0: a login screen with one tile per vault, a two-pane window (the entry list, and the selected entry's details with copy buttons, strength, notes and history), and dialogs to match, with a header band, settings in cards and the buttons in a bar at the bottom.
- **Fixed:** account avatars are round again; they were stretched into ovals on Linux.

Vault format unchanged. Vaults move between Windows and Linux as before.

## [0.6.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.6.0) - 2026-11-07

PassMan for Linux 0.6.0 (matches PassMan for Windows 2.8.0, except the 2.7.0 redesign, which is not ported yet).

### What's new

- **Locking keeps a copied password.** Locking the vault, by hand or after idle time, no longer clears the clipboard. The 30-second auto-clear still runs, and closing PassMan still clears it at once.

## [0.5.0](https://github.com/usermaneGermane/SecretSpace-Client-Linux/releases/tag/v0.5.0) - 2026-10-27

PassMan for Linux 0.5.0 (matches PassMan for Windows 2.6.0).

### What's new

- **LAB in the title.** A copy run from source shows `[LAB - <its vault folder>]` in its window title; the installed package never does.

### Since 0.3.0

- 0.4.0: switching a vault between servers no longer removes entries silently. A live entry missing from the server is asked about.
