---
id: 15
title: The Ally's Guide button does nothing on the image
status: open
created: 2026-12-16
updated: 2026-12-16
---

# The Ally's Guide button does nothing on the image

Reported by the player 2026-12-16 (Ally, the image of 2026-12-15): the Ally's guide button does
not work. Expected: every program sees Guide, not only openSU.

Found on the Ally (traced by the coordinator): the pad's `xpad` device ("Microsoft X-Box 360 pad")
never sends `BTN_MODE`. `hid_asus_ally`'s "ASUS ROG Ally Config" device (event6) sends `KEY_PROG1`
for Armoury Crate, and `KEY_F16`, `KEY_F17` and `KEY_F18` for Command Center and the back
buttons. Nothing on the image turns those into pad buttons: neither HHD nor InputPlumber is
installed. On Bazzite, InputPlumber ran beside the pad.

Decided 2026-12-16 (the player, through the coordinator): no InputPlumber. The player also wants
calibrated virtual pads for the whole OS, and openSU's pad code already owns calibration and Hall
stick correction, so the OS's one owner of virtual pads is an openSU pad service. It grabs the
physical pads, applies calibration, merges the Ally's Config keys as Guide and the quick access
button, and offers uinput pads to every program. InputPlumber beside it would be a second owner
of virtual pads, and the two would fight. openSU builds the service. The image ships it as a
unit, the way it ships `opensu-input-method` (from the pinned `vendor/opensu`). Proof on the
Ally: `evtest` on the service's pad shows `BTN_MODE`, then the player presses the buttons. The
M1/M2 back buttons, rumble and the stick ring lights have to keep working.
