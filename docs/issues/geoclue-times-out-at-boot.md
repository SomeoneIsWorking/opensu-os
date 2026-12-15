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

Ruled out 2026-12-16: a race with the Wi-Fi coming up. geoclue was stopped, the Wi-Fi
disconnected, and geoclue started 0.5 s into the reconnect. It was active 70 ms later.

Cause not yet traced. For the Ally's next boot, two temporary files capture where it stalls, and
both are removed once that boot is read:
- `/etc/systemd/system/geoclue.service.d/agents-debug.conf` (`G_MESSAGES_DEBUG=all`, so the
  journal shows how far startup gets);
- `agents-geoclue-stack.service` with `/etc/agents-geoclue-stack.sh` (if geoclue is still
  activating 20 s after it starts, `eu-stack` writes its threads to the journal).
