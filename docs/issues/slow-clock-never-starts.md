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

**Cause.** `systemd-nsresourced` loads a BPF program as it starts, which the kernel checks first: 3 to 4 s of processor time at full
speed, more than the 45 s Fedora gives a service at that clock. systemd kills it, with a core dump (`TimeoutStopFailureMode=abort`).
`systemd-resolved` and `systemd-oomd` ask it for users as they start, wait for it, and run into their own 45 s. All three say
`Restart=always`, and at one try per 45 s the limit on restarts is never reached. `systemd-resolved` stands before `sysinit.target`, which
therefore never comes, and with it everything else, `sshd` included. In the initramfs `systemd-udevd` was killed by its limit too.
Every normal start waits about 3 s for the same check.

**Reproduced** in a VM held to 15 % of one processor (`tools/vm.py --cpu 15`): no `sysinit.target` after 556 s, waiting on the same three.

**Fix** ([start.md](../start.md)): `systemd-nsresourced` starts once the start is over; a service that keeps failing is given up after
three tries; at a crawling clock no time limit applies; and a network and ssh of their own are there from the initramfs on (plan 37).
