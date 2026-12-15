---
id: 7
title: The Ally stopped at the login screen after the switch
status: resolved
created: 2026-12-15
updated: 2026-12-15
---

# The Ally stopped at the login screen after the switch

Seen 2026-12-15 after the Ally's switch to the image: it stayed at plasmalogin's greeter instead of
signing in, so openSU never started. Expected: signed in as the player, as on Bazzite.

Cause: Bazzite's autologin lives in `/etc/sddm.conf.d/` (`User=bazzite`, Game Mode's session),
which plasmalogin does not read; the image's `plasma-setup.service` ran its first-run wizard on
first boot and wrote `/etc/plasmalogin.conf.d/99-plasma-setup.conf` (autologin as `plasma-setup`),
although the machine already had its user.

On the Ally by hand (2026-12-15): `/etc/plasmalogin.conf.d/zz-autologin.conf` with `User=bazzite`,
`Session=plasma`, the wizard's file removed, plasmalogin restarted; the Plasma session came up. The
image still needs the fix at its owner: carry a kept SDDM autologin user over to plasmalogin (a
Game Mode session the image lacks becomes `plasma`), and keep plasma-setup from running on a
machine that already has a user.

Fix in the image (2026-12-15): `opensu-os-login-carryover.service`
(`/usr/libexec/opensu-os/login-carryover`), ordered before `plasma-setup.service` and the display
manager:

- a regular user (UID_MIN to UID_MAX with a login shell) means the machine is set up: it writes
  `/etc/plasma-setup-done`, the flag `plasma-setup.service` is conditioned on, so the wizard never
  starts (it otherwise runs again on every boot);
- when plasmalogin's own config names no autologin user and the kept `/etc/sddm.conf(.d)` does,
  it writes `/etc/plasmalogin.conf.d/opensu-os-autologin.conf` with that user and SDDM's session,
  or `plasma` when the image has no such session (Bazzite's Game Mode session).

Shown in the image's container with the Ally's two `sddm.conf.d` files: no user leaves the wizard
alone; user `bazzite` gives the flag and `User=bazzite`, `Session=plasma`; a second run and an
existing plasmalogin autologin change nothing.

Shown on the Ally 2026-12-15 (image 6810715f, the hand-made autologin file moved out first): the
unit wrote `/etc/plasma-setup-done` and `User=bazzite`, `Session=plasma`; plasma-setup was skipped
on its condition and plasmalogin signed `bazzite` in to a KDE Wayland session (`plasmashell`
running) with nobody at the device; no failed units.
