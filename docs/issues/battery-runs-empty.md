---
id: 39
title: The battery runs empty with nobody told
status: investigating
symptom: In use, the battery goes from full to 1 % and the firmware then holds the processor at its lowest clock.
state_items: []
tags: [power, ally]
created: 2026-12-31
updated: 2026-12-31
---

# The battery runs empty with nobody told

ROG Ally, 2026-12-31: at work it went from 100 % at 12:19 to 1 % at 13:52, one percent per minute, without a warning. Issue 38 followed.

**Cause.** UPower acts at 2 %, and its action is sleep, which goes on draining, since the machine cannot hibernate. Its warnings at 20 %
and 5 % reach only a desktop session; openSU's session shows none.

Wanted: a warning on the screen and on paired devices, also when the battery drains though a charger is connected; then the game's state
is saved and the machine powers off at a level the firmware does not mind, asleep or awake, whoever uses it.
