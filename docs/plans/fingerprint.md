---
id: 6
title: The Ally's fingerprint sensor
status: done
created: 2026-12-15
---

# The Ally's fingerprint sensor

Asked 2026-12-15 (Fedora): get the ROG Ally's fingerprint sensor working on the image. The finger also answers polkit (pkexec and KDE's authentication dialogs), not only sign-in and the lock screen.

## Design

- Sensor: `2808:a753`, "Focaltech FT9769 ESS" on USB 1-5, one vendor interface (class `0xdc`) with
  bulk OUT `0x01` and bulk IN `0x82`. Fedora's libfprint 1.94.100 (Bazzite ships the same) does
  not list it; no upstream merge request or fork found for this ID (Universal Blue's forum says no
  driver). Its siblings, FocalTech's FT9365 ESS parts (`2808:6553` merged, `2808:a573` in MR !657),
  are supported by adding the ID to `focaltech_moc`.
- Shown 2026-12-15 on the Ally: libfprint 1.94.100 with `0x2808:0xa753` added to `focaltech_moc`
  opens the sensor, runs the driver's whole init and reports a match-on-chip sensor with storage
  and identify, 20 enrolment stages (a probe through `LD_LIBRARY_PATH`, nothing installed).
- Driver: the player's fork `SomeoneIsWorking/libfprint` (private, branch `opensu`), upstream
  v1.94.100 plus one commit adding the ID to `focaltech_moc` and its autosuspend hwdb, pinned as
  `vendor/libfprint`. The image builds it with Fedora's own spec from the Koji source RPM (pinned
  by hash) as `libfprint-1.94.100-1.fc45.opensu`, which replaces Fedora's.
- PAM: fprintd and fprintd-pam are in Kinoite already. The image enables authselect's
  `with-fingerprint` (checked in the image: `pam_fprintd` in `system-auth` and
  `fingerprint-auth`); polkit (`pkexec`, KDE's authentication dialogs, through `polkit-1`) and sudo
  include `system-auth`, and KDE's lock screen uses `kde-fingerprint` (`fingerprint-auth`).
  plasmalogin's greeter uses `password-auth` only and has no fingerprint stack, so the greeter
  itself takes no finger; the Ally signs in by autologin. The Ally's kept `/etc` already has
  `with-fingerprint` from Bazzite.

## Progress

- On the Ally's boot of image 6810715f (2026-12-15): libfprint `1.94.100-1.fc45.opensu`, fprintd
  lists the sensor as "Focaltech MOC Sensors", `with-fingerprint` and `pam_fprintd` in place; no
  finger enrolled. fprintd's polkit refuses a non-active (ssh) session, so enrolment runs in the
  KDE session or as root.
- Shown on the Ally 2026-12-15: the player enrolled `right-index-finger` through System Settings ›
  Users (`fprintd-list`: `#0: right-index-finger`), and `pkexec true` in a Konsole in their session
  was accepted by a touch on the power button (journal 18:59:30: pkexec ran `/usr/bin/true` as
  root).
- Not shown: unlocking the lock screen by touch (`kde-fingerprint`). The Ally's screen no longer
  locks and it signs in by autologin, so neither asks for a password; if locking is turned on
  again, check it by locking (`loginctl lock-session`) and touching the sensor.
