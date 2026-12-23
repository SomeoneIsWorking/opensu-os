---
id: 15
title: The Ally's Guide button does nothing on the image
status: resolved
created: 2026-12-16
updated: 2026-12-23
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

## Fix, in the image (2026-12-16)

The image builds openSU's `opensu-pads` (`OPENSU_PRODUCT=os`) and runs it at boot as a system
service (`opensu-pads.service`). Its udev rule, `72-opensu-pads.rules`, asks `opensu-pads --udev`
of every joystick node and takes `uaccess` from the ones the service serves, so the seat's user
and its programs see only "openSU pad". The service grabs the Config device and the N-KEY keyboard:
the left button is a Guide tap, the right one Guide + A, and M1 and M2 (remapped by the service to
`KEY_F14` and `KEY_F15`) are L4 and R4. Design: openSU's `docs/plans/os-pad-service.md` (plan 317).
To show on the Ally: `evtest` on "openSU pad" sees `BTN_MODE` from the buttons, a program outside
openSU lists one pad, then the player presses the buttons.

## Resolved 2026-12-23

The kernel's one-device driver (plan 25) now gives the Ally's controls as one pad with Guide as `BTN_MODE`, and
`opensu-pads` serves it to every program as "openSU pad", whose keys on the running image include `BTN_MODE`. The player
confirmed Guide, the right button, M1, M2 and Guide held with Up on openSU 0.7.2-251.
