---
id: 38
title: A start at a stuck processor clock never ends
status: investigating
symptom: The console repeats that systemd-resolved, systemd-oomd and systemd-nsresourced failed, with core dumps; no session, no ssh.
state_items: []
tags: [boot, systemd, ally]
created: 2026-12-31
updated: 2026-12-31
---

# A start at a stuck processor clock never ends

ROG Ally, 2026-12-31: after its battery had run empty (issue 39) the firmware held the processor at 544 MHz, charger connected. The next
start did not end within 20 minutes. A full power reset cleared the clock.

**Cause.** Fedora gives a service 45 s to start and to stop. `systemd-resolved` needs longer at that clock, so systemd ends it; its unit
says `Restart=always`, and at one try per 45 s the limit on restarts is never reached. It stands before `sysinit.target`, which therefore
never comes, and with it everything else, `sshd` included. `systemd-oomd` fails the same way (22 times), `systemd-nsresourced` as well (11
times), whose stop also ran out of time and left the core dumps (`TimeoutStopFailureMode=abort`). None of them crashed. In the initramfs
`systemd-udevd` was killed by its limit too.
