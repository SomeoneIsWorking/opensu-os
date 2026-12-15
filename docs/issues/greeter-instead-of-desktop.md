---
id: 7
title: The Ally stopped at the login screen after the switch
status: investigating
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
