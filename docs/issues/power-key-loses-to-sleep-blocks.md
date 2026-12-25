---
id: 32
title: The power button does nothing while a program holds sleep off
status: resolved
created: 2026-12-23
updated: 2026-12-25
---

# The power button loses to a sleep block

2026-12-23 02:57 on the Ally: the power button was pressed ten times and the Ally stayed on. logind refused each
suspend because a sleep block was held (the agents' own; openSU's "Keep awake" holds the same kind).

Cause: logind's `PowerKeyIgnoreInhibited` defaults to `no`, so a sleep block outranks the button.

Fix: `50-opensu-os-power-key.conf` sets `PowerKeyIgnoreInhibited=yes`. Plasma's own handling keeps working: logind
always respects the `handle-power-key` lock PowerDevil takes. The same line is on the Ally already, installed beside
the agents' block.

Shown 2026-12-25 with the built image in a hidden VM (`tools.vm`): with PowerDevil stopped, as in openSU's session, and a
program holding a sleep block, a press of the power button suspended the machine within half a second.
