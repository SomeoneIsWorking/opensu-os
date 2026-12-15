---
id: 18
title: geoclue times out at boot on the Ally
status: resolved
created: 2026-12-16
updated: 2026-12-16
---

# geoclue times out at boot on the Ally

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

Cause (the 01:00 boot, stacks taken while it hung): GLib 2.90.1 deadlocks, GLib issue 4078.
- The main thread, in `gclue_locator_constructed`, holds `g_vfs_get_default`'s one-time init
  and waits for `_g_io_module_get_default`'s lock.
- The netlink network monitor's `can_reach` thread holds that lock while it builds libproxy's
  resolver for `gio-proxy-resolver`. libproxy's sysconfig plugin calls `g_file_new_for_path`, which
  waits on the VFS init the main thread owns.
- Whether it happens depends on timing at boot, not on the kernel. GLib fixed it in 2.90.2
  (MR 5418, backported in MR 5460); Fedora 45 has had 2.90.2 as stable since 2026-12-12, and the
  image's base pin carried 2.90.1 until it moved to Kinoite 45.20261215.0 (glib2 2.90.2).

Decision (the player, 2026-12-16): nothing on the machine needs a location service. Neither openSU
nor the image uses geoclue; only Plasma's night light asked it for sunset times. The image masks
`geoclue.service` (`/etc/systemd/system/geoclue.service` links to `/dev/null`), and
`/etc/xdg/knighttimerc` sets night light's source to fixed times (sunset 18:00, sunrise 06:00, a
user's own `knighttimerc` still wins). With night light off, nothing changes. The capture was
removed from the Ally.
