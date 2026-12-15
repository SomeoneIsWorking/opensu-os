---
id: 17
title: No secret service on the Ally, so openSU cannot keep its SteamGridDB key
status: open
created: 2026-12-16
updated: 2026-12-16
---

# No secret service on the Ally, so openSU cannot keep its SteamGridDB key

Seen 2026-12-16 on the Ally's boot of the image: openSU logs `[steamgriddb:warn] saved key: the
keyring: The name is not activatable`. Nothing owns `org.freedesktop.secrets` on the session bus.

Cause: the kept home's `~/.config/kwalletrc` (written 2026-03-20, on Bazzite) has
`[org.freedesktop.secrets] apiEnabled=false`, which turns off KWallet's Secret Service. Nothing else
provides it: no gnome-keyring, KeePassXC or similar is installed, and Bazzite's deployment shipped no
default for it. Any app that stores secrets through libsecret fails the same way. The same happened
on Bazzite, so the image did not cause it.

Expected: KWallet serves `org.freedesktop.secrets` and openSU keeps the key.

Not yet changed: `apiEnabled=false` may be the player's own choice, so turning it back on is the
player's call.
