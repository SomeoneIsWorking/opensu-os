---
id: 31
title: Animations for boot and for switching between sessions
status: in-progress
created: 2026-12-23
---

# Animations for boot and for switching between sessions

Asked by the user 2026-12-23: the OS lacks an animation while it boots, and one while it goes from openSU's
session to the desktop or back.

## What there is to cover

- From the firmware's logo to openSU's first frame: today the kernel, plasmalogin and Gamescope each start on
  whatever the screen holds.
- From one session to the other, both ways: the old compositor ends, plasmalogin logs in again and the new one
  starts.

## What the Ally shows today

Read 2026-12-23 from its last boot (45 s before openSU's session, 35 of them the firmware's):

- Plymouth is in the image and runs from 2.0 s to 13.9 s, but the kernel's command line has neither `rhgb` nor
  `quiet`, so it draws no splash: the player sees the boot's text.
- Its theme is Fedora's `bgrt` (the firmware's logo and a spinner). The firmware hands a logo over (`/sys/firmware/acpi/bgrt`).
- Plymouth quits as plasmalogin starts, without `--retain-splash`, so the screen is black until Gamescope or KWin draws.

## How it works

One picture everywhere: the start button's mark on the dark theme's ground, its ring moving from tile to tile.

1. `look/splash.py` draws it as a Plymouth theme (`opensu-os`, the two-step plugin), in the initramfs. `rhgb quiet` come
   from `/usr/lib/bootc/kargs.d`; Esc shows the boot's text.
2. Plymouth's picture goes with its process, so nothing may quit it before the session draws. `plymouth-quit.service`
   does nothing; the last thing plasmalogin's PAM stacks do before a compositor may start is
   `/usr/libexec/opensu-os/splash yield`, which gives the display up with the picture on it. Between two sessions no
   splash runs, so `yield` first puts one up. `opensu-os-splash-end.service` quits Plymouth once the kernel names
   another program as the maker of the picture on the display, or after 45 s.
3. The session goes on from the same picture: Plasma's splash screen plays the same frames
   (`look/org.opensu.os.desktop/contents/splash`), openSU fades them into its home screen (openSU plan 437).

Learnt on the way: two-step erases its animation when told to stop, so the resting mark is also the theme's watermark,
under opaque frames. An end animation instead made every session wait for the loop to run out, up to 2 s. plasmalogin's
SELinux domain may give the display up but start no unit, so its line stands after `pam_selinux.so open`; the greeter's
stack has none, so a change to the greeter shows no splash.

## Shown

2026-12-23, the whole image booted read-only in a hidden VM with SELinux enforcing: the animation from the initramfs
on, held until KWin's first picture, then Plasma's splash and the desktop; at a logout the same picture 0.2 s
after the login manager opens the next session, until KWin draws.

Left: KWin itself draws black for a moment before Plasma's splash (0.7 s in the VM); how long the Ally's black is. To be
seen on the Ally: a boot, both ways of the session switch with openSU's Gamescope, a shutdown.
