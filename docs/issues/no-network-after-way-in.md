---
id: 41
title: The network is never set up after the early way in hands it over
status: resolved
symptom: in the virtual machine with systemd-oomd broken, nobody gets in over ssh once the early way in has ended
state_items: []
tags: [start, network, ssh]
created: 2026-12-31
updated: 2026-12-31
---

# The network is never set up after the early way in hands it over

Found 2026-12-31 by `tools/disk_vm.py proof` on the way in of plan 37, which no machine had yet.

Cause: `way-in:network_off` ended its DHCP client but left the link up with the address it had got. NetworkManager takes such a link for one that
somebody else manages and never asks for a lease, so the address went when its lease ran out, or did not work from the start.

Fix: `network_off` drops the addresses and puts the link down before it hands over. `disk_vm.py proof` now also asks whether NetworkManager has
a lease of its own. On a disk with this script put in, `nothing`, `oomd`, `resolved` and `etc` are let in within 26 s and again 45 s later.
