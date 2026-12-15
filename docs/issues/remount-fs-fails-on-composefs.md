---
id: 1
title: systemd-remount-fs fails on the first boot of the Ally
status: resolved
created: 2026-12-11
updated: 2026-12-15
---

# systemd-remount-fs fails on the first boot of the Ally

Observed on the Ally's first boot of the image (45.20261208.0, 2026-12-11): `systemd-remount-fs`
failed with `overlay: No changes allowed in reconfigure`. Expected: no failed units.

The Ally's `/etc/fstab`, kept from Bazzite, mounts `/` as btrfs `subvol=root` with its own options
(bootc's `bootc-fstab-edit.service` appended `ro` to it under Bazzite). The image's `/` is a
composefs overlay, and an overlay refuses a remount that changes any option.

Cause, traced 2026-12-15:

- `systemd-remount-fs` remounts `/` only when `/etc/fstab` has a line for it (or when
  `systemd-gpt-auto-generator` sets `SYSTEMD_REMOUNT_ROOT_RW`, which it does not with `root=` on
  the command line). The root is mounted by the initramfs from `root=`/`rootflags=`; the line's
  options are applied nowhere: under Bazzite, `/sysroot` carries neither its `noatime` nor its
  `compress-force`.
- Bazzite never ran the unit: its image masks it in its default `/etc`
  (`systemctl mask systemd-remount-fs.service` in `07-install-packages.sh`). After the switch,
  `/etc`'s three-way merge takes the image's default, which has no mask, so the unit ran.
- `bootc install` writes no `/` line; bootc's maintainers name dropping it as the fix
  (bootc-dev/bootc#971, fedora-silverblue/issue-tracker#605). bootc's own fixup only appends `ro`,
  which still fails the remount; only Anaconda installs carry the line.

Fix: the image comments the `/` line out, as Fedora's bootc installs have none.
`opensu-os-fstab-drop-root.service` (`/usr/libexec/opensu-os/fstab-drop-root`), wanted by
`local-fs-pre.target` from `/usr`, runs before `systemd-remount-fs` in the slot bootc's own fstab
editor uses and leaves a file without such a line untouched. The commented line stays in the file
with a note. Bazzite's deployment keeps its own `/etc`, so a rollback is unaffected. Shown on the
Ally's boot of the image (2026-12-15): `/etc/fstab`'s `/` line commented with its note,
`systemd-remount-fs` active (exited), `systemctl --failed` empty.
