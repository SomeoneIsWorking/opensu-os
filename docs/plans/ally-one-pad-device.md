---
id: 25
title: The Ally's controls as one kernel device
status: planned
created: 2026-12-16
updated: 2026-12-16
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

## To find

- Whether the MCU can report the side buttons' press and release as gamepad buttons (a mapping
  mode, as it does for M1 and M2), which the one-device driver needs.
- The upstream series' state on linux-input and who maintains it.
