---
id: 11
title: The lock screen's on-screen keyboard overflows on the Ally
status: open
created: 2026-12-15
updated: 2026-12-15
---

# The lock screen's on-screen keyboard overflows on the Ally

Reported 2026-12-15 (Fedora), at the Ally on the image: the screen had locked, and the on-screen
keyboard shown to type the password overflowed the screen, so the player could not sign back in.
Expected: a keyboard that fits the Ally's 1920x1080 screen, or the fingerprint (plan 6) unlocking
without typing.

Unlocked from this PC with `loginctl unlock-session` the same day. Not yet traced: which keyboard
the lock screen shows (Plasma's virtual keyboard or one kept from Bazzite's home), its size against
the screen's scale.
