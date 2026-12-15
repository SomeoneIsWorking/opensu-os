---
id: 18
title: geoclue times out at boot on the Ally since the image's own kernel
status: open
created: 2026-12-16
updated: 2026-12-16
---

# geoclue times out at boot on the Ally since the image's own kernel

Seen 2026-12-16 on the Ally: `geoclue.service` fails at boot with `start operation timed out` 45 s
after it starts (`Type=dbus`, so it never took `org.freedesktop.GeoClue2`). Plasma's night-light
service (`plasma-knighttimed`) starts it at sign-in. It failed on both boots of images with the
image's own kernel (`7bed09ae`, `7a06e8e1`) and started on the two before them (OGC's prebuilt
kernel at 18:46 and Fedora's at 17:07, 2026-12-15).

- `systemctl start geoclue` after the boot succeeds.
- Run by hand as its user with `G_MESSAGES_DEBUG=all`, it loads its config and sources normally.
- There are no SELinux denials, and `rpm -V geoclue2` shows only timestamps.
- At boot it starts at the same moment NetworkManager begins bringing up the Wi-Fi.

Cause not yet traced; it looks like a race at boot, not a broken install.
