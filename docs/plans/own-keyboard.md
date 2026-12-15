---
id: 12
title: Our own on-screen keyboard for the OS
status: planned
created: 2026-12-15
---

# Our own on-screen keyboard for the OS

Asked 2026-12-15 (Fedora), after the lock screen's keyboard overflowed the Ally's screen
([lock-screen-keyboard-overflows](../issues/lock-screen-keyboard-overflows.md)): the image ships an
on-screen keyboard of our own instead of relying on Plasma's.

## Design

To be written: how it plugs into KWin (the Wayland input-method protocol, as plasma-keyboard does),
where it shows (desktop, lock screen, greeter), driven by touch and pad, and whether it shares its
layout and look with openSU's own keyboard (openSU `docs/issues/on-screen-keyboard.md`) through one
implementation rather than two.
