---
id: 32
title: The power button does nothing while a program holds sleep off
status: investigating
created: 2026-12-23
updated: 2026-12-23
---

# The power button loses to a sleep block

2026-12-23 02:57 on the Ally: the power button was pressed ten times and the Ally stayed on. logind refused each
suspend because a sleep block was held (the agents' own; openSU's "Keep awake" holds the same kind).

Cause: logind's `PowerKeyIgnoreInhibited` defaults to `no`, so a sleep block outranks the button.

Fix: `50-opensu-os-power-key.conf` sets `PowerKeyIgnoreInhibited=yes`. Plasma's own handling keeps working: logind
always respects the `handle-power-key` lock PowerDevil takes. The same line is on the Ally already, installed beside
the agents' block. Open until the image holds it and a press suspends the Ally while something holds sleep off.
