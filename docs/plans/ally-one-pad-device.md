---
id: 25
title: The Ally's controls as one kernel device
status: done
created: 2026-12-16
updated: 2026-12-17
---

# The Ally's controls as one kernel device

Asked 2026-12-16 (through the coordinator): the player wants the kernel to present the Ally's
controls as one device, and says this should have been done long ago. Today opensu-pads joins three
kernel devices in userspace (issue 23).

## Design

- The kernel presents the Ally's controls as one gamepad device: sticks, triggers, face buttons,
  the two buttons beside the screen (Guide and the quick-access button) and the back buttons, each
  with its own press and release. The work builds on the hid-asus Ally driver.
- opensu-os's kernel carries that driver only while it is on its way upstream; each change it needs
  goes to the upstream series, not to a local patch kept beside it.
- Once the image boots that driver, opensu-pads stops merging devices: it reads the one pad like any
  other evdev pad, and openSU's `gamepad::HandheldButtons` replay, the back-button remap to
  `KEY_F14`/`KEY_F15` and the joining of the Config and N-KEY devices go.

## Where the driver stands (2026-12-16)

- Mainline: `drivers/hid/hid-asus.c` maps some Ally keys; there is no `hid-asus-ally.c`.
- OpenGamingCollective/linux, branch `features/asus`: `drivers/hid/hid-asus-ally.c` and `.h`, its
  commits tagged `[FOR-UPSTREAM]` or `[EXTERNALLY-MAINTAINED]` (latest 2026-12-10). The image's
  kernel is OGC's, so the driver is already loaded (`hid_asus_ally`).
- In that driver the original Ally's buttons beside the screen still arrive on the separate
  `ASUS ROG Ally Config` device as keys, each report a press with no release of its own
  (`KEY_F16`, `KEY_PROG1`, and `KEY_F17`/`KEY_F18` for a long press), so the MCU's short and long
  presses are all it reports: a held Guide cannot be seen (openSU issue 335).

## Findings (2026-12-16, Ally RC71L on image ec62f229, kernel `7.3.8-ogc4.1.opensu1.fc45`)

Read with `gh api` and kernel.org patchwork; nothing cloned or built.

- No driver presents the original Ally (RC71L, `0B05:1ABE`) as one device, neither OGC's
  `features/asus` (head `a72170b2c2`, 2026-12-10) nor upstream. The one gamepad device,
  `ASUS ROG Ally X Gamepad` with `BTN_MODE`, exists only for the Ally X, whose MCU has a HID gamepad
  interface (report `0x0B`); the driver's own comment says the side-button grab works only on the
  Ally X. On the RC71L the pad is the MCU's XInput interface, bound by `xpad`
  (`Microsoft X-Box 360 pad`), and the side buttons stay keys on the HID `ASUS ROG Ally Config`
  device. Joining them in the kernel would need `xpad` and `hid-asus` to share one input device
  across two drivers, which no series attempts.
- Upstream: Denis Benato's `HID: asus: add support for ROG Ally handhelds`, v19 of 2026-12-15 on
  linux-input (patchwork series 1243699, 20 patches, Luke Jones's `hid-asus-ally` reworked into
  `hid-asus.c`). State `new`; no Reviewed-by, Acked-by or Tested-by (left out on purpose, per the
  cover letter); LEDs deferred to a later series. It keeps the same split on the RC71L:
  `KEY_PROG1` (Armoury Crate short, `0x38`), `KEY_F16` (Command Center, `0xA6`), `KEY_F17`/`KEY_F18`
  (Armoury Crate long press and long release, `0xA7`/`0xA8`).
- The MCU does not report the buttons beside the screen as press and release. Command Center, the
  Ally's Guide, arrives as one `0xA6` report per short press (the series calls it "short press &
  release"); its long press is the MCU's own Ctrl+Alt+Del on the N-KEY keyboard. The MCU's remap
  protocol (`btn_pair_index`) has pairs for every pad button and M1/M2 but none for the side
  buttons, so no mapping mode turns them into pad buttons. A driver cannot report a Guide hold the
  firmware never sends.
- M1/M2 remap only to existing XInput buttons or to keys (`BTN_PAD_*`, keyboard codes); the X-Box
  360 report has no L4/R4, so the `KEY_F14`/`KEY_F15` remap stays the only way to keep them
  distinct.

Blocked: the design's one pad with Guide press and release cannot be reached on the RC71L by
carrying any existing series. No kernel was built and the Ally was not rebooted. Options for the
player:

- Carry Benato's v19 in place of OGC's `hid-asus-ally` (the upstream path). Nothing changes for the
  player on the RC71L: still three devices, still a Guide tap.
- Read the MCU's long press (Ctrl+Alt+Del from the N-KEY device, timed by the firmware) in
  opensu-pads as a held Guide: a hold the firmware times, not the button's own press and release.
- Check whether newer MCU firmware (issue 22) sends `0xA6` on press and `0x00` on release; needs a
  person pressing the button during a `hidraw` capture on the Ally.

opensu-pads keeps its merge: on the RC71L there is no single device to read.

## To find

- Maintainer review (Jiri Kosina, Benjamin Tissoires) of the v19 series.

## Wanted (2026-12-16)

The player confirmed they want this, despite the blocker: a held Guide on the Ally, and its controls
as one device rather than glued in userspace. The work goes ahead in this order:
1. Record the left button's raw reports on newer controller-chip firmware (issue 22), with a person
   pressing it.
2. If the firmware still sends no release, read the chip's long-press report as the held Guide at
   the owner, the kernel driver (upstream series first) rather than opensu-pads.
3. Carry the upstream HID series (Benato v19, or its successor) in the kernel fork. Offer a
   Tested-by from the RC71L once the user agrees to post it.

The player decided (2026-12-16) to write a driver for the original Ally (RC71L) themselves, since no
existing driver presents it as one device. It is a kernel driver, built to go upstream (on top of
the hid-asus Ally series as it lands), kept in the kernel fork until it is accepted. It merges the
pad and the extra buttons into one input device, and reports the left button's hold (from newer
firmware's press/release, or the chip's long-press report). Once it is in, opensu-pads stops merging
devices.

Motion is in scope too (openSU plan 337, the player's choice of 2026-12-17). The driver presents
the bmi323's gyro and accelerometer as the pad's motion sensor node, so SDL pairs them, mapped with
SDL's x, y, z from the chip's x, -z, y.

## No glue, no fallbacks (2026-12-17)

The player: the driver is the one path, with no glue and no fallbacks. That means:
- No userspace merging, motion bridge or DualShock disguise alongside it. Once it is in, opensu-pads
  drops its Ally merging entirely, with no code path kept for the old layout.
- No second source inside the driver. The Guide hold comes from one signal, whichever the
  firmware check shows is the button's own, never "press/release, else the long-press report".
- No stopgaps in the meantime.

## Firmware 321's reports (2026-12-17, the player pressing the buttons)

Captured from the N-KEY's hidraw nodes on the Ally (MCU firmware 321, issue 22):
- Guide (left button), short press: `5a a6`, then `5a 00` 1 ms later. A tap, whatever the press's
  length: no press or release of its own.
- Guide held past the chip's threshold: the N-KEY keyboard taps Ctrl+Alt+Del once, at the
  threshold, and sends nothing on release. That is the long press's only signal.
- Right button: `5a 38` per tap. Held, it repeats `5a 38` and sends `5a a8` when let go.
- M1 and M2: keys on the N-KEY keyboard once hid-asus-ally maps them (`F14`, `F15`).

So the chip never says Guide is still held. The driver's one signal for the hold is the long press,
reported as its own key.

## Built (2026-12-17)

`drivers/input/joystick/asus-ally-pad.c` in SomeoneIsWorking/linux, branch `opensu-7.3.8-ogc4`
(aa335d3d and its Kconfig fix 8af689c), with small hooks in xpad and hid-asus-ally. The image pins both fork commits as one
compare diff and builds it as `CONFIG_JOYSTICK_ASUS_ALLY_PAD=m` (kernel `7.3.8-ogc4.1.opensu2`).
- One USB driver for the RC71L's pad on its fixed port (045e:028e, DMI board RC71L), which xpad
  leaves to it: "ASUS ROG Ally Gamepad", the pad's own layout, rumble, and the Ally's id 0b05:1abe.
- Guide is `BTN_MODE` and the right button `KEY_PROG1`, each a press and release per tap, from the
  configuration interface's reports, which hid-asus-ally hands over. It no longer makes its
  "ASUS ROG Ally Config" device.
- The Guide long press is `KEY_PROG2`, one tap at the chip's threshold, from the N-KEY keyboard's
  Ctrl+Alt+Del, which the driver's input filter takes off the keyboard.
- M1 and M2 are `BTN_GRIPR` and `BTN_GRIPL`, from the same filter on `F14` and `F15`.
- Motion: "ASUS ROG Ally Gamepad Motion Sensors" (`INPUT_PROP_ACCELEROMETER`, the pad's unique id),
  the bmi323 read through IIO at 200 Hz while the node is open, SDL's x, y, z as the chip's x, -z, y.
- The image gives the motion node `uaccess`. openSU (821f9ea2f) leaves the pad whole to every
  program: opensu-pads serves no virtual pad for it, and its Ally merging is gone.
- Caveat: a program that grabs the N-KEY keyboard (`EVIOCGRAB`) bypasses the filter, so M1, M2 and
  the long press go to it instead.

Shown with the modules loaded by hand on the Ally: one pad and its motion node with the same unique
id, motion at 200 reports a second, SDL 3.4.22 and TotK's bundled SDL 3.4.18 list the pad with gyro
and accelerometer, rumble plays, Guide and the right button reach the pad. M1, M2 and the long press
reach it once nothing grabs the N-KEY keyboard (shown with opensu-pads stopped).

Shown on the image (2026-12-17, image `4701ff3c`, kernel `7.3.8-ogc4.1.opensu2`, booted on the Ally
by a normal reboot): `asus_ally_pad` loads and binds the pad, xpad leaves it, and the pad and its
motion node carry `uaccess` for the seat's user. opensu-pads runs and serves no pad for it. TotK's
bundled SDL, run as the seat's user, lists "ASUS ROG Ally Gamepad" with gyro and accelerometer. A
Guide long press shows openSU's Guide chords, and the player confirmed Guide, the right button, M1,
M2 and Guide hold + Up repeated for the volume on openSU 0.7.2-251. Still to show: TotK's camera.

## Superseded: the pad is served again (2026-12-17)

The player: with the pad left whole, games read the Ally's raw pad, so they kept getting input
while the Guide menu was open and never saw the calibration. opensu-pads serves the Ally's pad
again, as an Xbox pad with a motion node beside it carrying the service pad's unique id
(openSU plan 337; uinput `UI_SET_UNIQ`, kernel `7.3.8-ogc4.1.opensu3`). The image gives `uaccess`
to the service pad's motion node ("openSU pad Motion Sensors", phys `opensu/pads/*`); the Ally's
own pad and motion node stay opensu-pads' alone.

Shown on the image (2026-12-17, image `18ee7e8d`, kernel `7.3.8-ogc4.1.opensu3`, openSU
`0.7.2-263-g0fb25506c`): `opensu-pads` serves the Ally's pad as `openSU pad` and `openSU pad
Motion Sensors`, both with phys and uniq `opensu/pads/event6`; the seat's user is refused the
real pad node. SDL as the seat's user lists one joystick, the openSU pad, with gyro and
accelerometer (live accelerometer about 10.3 m/s² at rest and small gyro noise, both zero while the
Guide menu is open). The raw pad's resting offsets (-2816, -513, 2816, -1) come out as zero on the
service pad, the calibration copied to its new key applied.
