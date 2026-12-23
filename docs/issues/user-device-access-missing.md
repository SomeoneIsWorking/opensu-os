---
id: 13
title: openSU cannot write the Ally's stick lights, uhid or a DolphinBar as the user
status: open
created: 2026-12-15
updated: 2026-12-23
---

# openSU cannot write the Ally's stick lights, uhid or a DolphinBar as the user

Reported by the player 2026-12-15 (Ally, the image): picking a stick light colour in openSU shows
"Stick lights: could not write …". Expected: the rings take the colour, as on Bazzite.

Cause: `/sys/class/leds/ally:rgb:joystick_rings/{brightness,multi_intensity}` are `root:root 0644`
on the image, and openSU writes them as the seat's user (`src/device/ring_lights.cpp`
`RingLights::set`). Bazzite's `70-steam-jupiter-leds.rules` opened every `*:rgb:*` LED to all
users; the image has no such rule.

The same comparison with Bazzite's rules, against what openSU opens itself:

- `/dev/uhid` (openSU's virtual DualShock 4, `src/gamepad/uhid_device.cpp`): `root 0600` on the
  image; Bazzite's `71-logi-ffb-uhid.rules` made it 0666.
- a DolphinBar's hidraw nodes, `057e:0306` (`src/gamepad/wii_slot.cpp`): root-only on the image;
  Bazzite's `71-nintendo-gdu.rules` gave them `uaccess`.
- `/dev/uinput` already has `uaccess` (`40-kdeconnect-uinput.rules`) and pads' event nodes have
  systemd's own `uaccess`.
- Power limits and profiles go through openSU's root helper or PowerStation and only read sysfs
  (`src/host/power_profiles.cpp`); the backlight goes through logind. Neither needs a grant.

Fix: `system_files/usr/lib/udev/rules.d/70-opensu-devices.rules` opens the ring LED's two files
(sysfs takes no ACLs, so mode 0666 as Bazzite does) and tags uhid and the DolphinBar's hidraw with
`uaccess`, so only the seat's user gets them.

Shown on the Ally 2026-12-15 with the rule placed under `/etc/udev/rules.d` by hand and
`udevadm trigger`, through a hidden openSU run's `POST /settings`: at 0644 Blue left
`multi_intensity` unchanged and the toast said "Stick lights: could not write
…/multi_intensity"; with the rule Cyan wrote `65535` and Purple `10486015` to all four zones with
no toast; `/dev/uhid` got the user's ACL. The test rule was then removed and the files put back.
It ships in the next image.

2026-12-23: mode 0666 let every account of the machine drive the lights, the agents' own included.
The rule now gives the two files to the group wheel, which the player is in, at 0664.
Shown on the Ally that day: the player's account can write both files, the agents' cannot. Until an image
holds the rule, a copy stands in `/etc/udev/rules.d` there and goes with that image's install.

Open: the rule has not been through a restart of the Ally yet; the player's next restart shows it.
