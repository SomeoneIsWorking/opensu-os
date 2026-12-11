---
id: 1
title: systemd-remount-fs fails on the first boot of the Ally
status: open
created: 2026-12-11
updated: 2026-12-11
---

# systemd-remount-fs fails on the first boot of the Ally

Observed on the Ally's first boot of the image (45.20261208.0, 2026-12-11): `systemd-remount-fs`
failed with `overlay: No changes allowed in reconfigure`. Expected: no failed units.

The Ally's `/etc/fstab`, kept from Bazzite, mounts `/` as btrfs `subvol=root` with its own options;
the image's `/` is a composefs overlay, which refuses a remount with those options. Nothing else
failed and `/home` and `/var` mounted as listed. Not yet traced: whether the image should drop the
`/` line from `/etc/fstab` on switch, as Fedora's own composefs installs ship it, or keep it and
leave the unit to skip `/`.
