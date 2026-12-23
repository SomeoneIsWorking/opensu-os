---
id: 31
title: Animations for boot and for switching between sessions
status: planned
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

## Design

One look for both, so they read as one system: openSU's mark breathing on the dark ground of its theme. Upstream
pieces before ones of openSU's own.

1. Boot: `rhgb quiet` from the image (`/usr/lib/bootc/kargs.d`), and a Plymouth theme of the `two-step` plugin with
   openSU's frames: only pictures and a settings file, no code. The last frame stays (`--retain-splash`) until the
   session draws.
2. openSU's own first frame starts from the same picture, so the splash becomes the home screen without a cut.
3. Switching: the session that ends fades to the same picture; the one that starts opens with it (Plasma through its
   own splash screen, KSplash, openSU through 2). Between the two compositors nobody draws; to find out first:
   whether the last picture survives there, or Plymouth can hold the screen for those seconds.

To check on a machine: how long the gap in 3 is, and that a boot with an error still shows its text (Esc).
