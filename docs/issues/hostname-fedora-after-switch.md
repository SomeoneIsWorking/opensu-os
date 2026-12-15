---
id: 10
title: The Ally calls itself fedora after the switch
status: resolved
created: 2026-12-15
updated: 2026-12-15
---

# The Ally calls itself fedora after the switch

Seen 2026-12-15 on the Ally's boot of the image: its hostname is `fedora`, Fedora's default, so it
announces itself on the LAN under the same name as the Fedora PC. On Bazzite it was `bazzite`.

Cause: the Ally never had a hostname of its own. Its `/etc/hostname` is empty in both deployments
(kept from 2025), so systemd falls back to the OS's `DEFAULT_HOSTNAME` in `/usr/lib/os-release`:
Bazzite's says `bazzite`, Fedora's (the image's) `fedora`. The switch kept everything the machine
had; the name was the old OS's default.

Fix: the image's `os-release` carries `DEFAULT_HOSTNAME="opensu"`, so a machine without a name of
its own no longer takes Fedora's; a static name set with `hostnamectl` lives in `/etc/hostname`
and is kept across switches as it is. On the Ally the static hostname is set back to `bazzite`.

Shown on the Ally's boot of image 6810715f (2026-12-15): `hostnamectl` and `/etc/hostname` say
`bazzite`.
