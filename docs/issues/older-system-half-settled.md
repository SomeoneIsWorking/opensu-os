---
id: 43
title: After falling back to the older system the kept reason is another start's
status: investigating
symptom: in the virtual machine, after three failed starts, failed-starts.txt holds errors of the last good start
state_items: []
tags: [start, boot]
created: 2027-01-01
updated: 2027-01-01
---

# After falling back to the older system the kept reason is another start's

Found 2027-01-01 by `tools/disk_vm.py older`. `start-good` read the journal of the start before, while `way-in-save` had not yet put the failed starts'
journals with the others. It now runs after it, and says so when the failed starts were too short to leave a journal. A `bootc rollback` that fails no
longer leaves out the rest: people are carried over and the start is no longer marked as failed; the boot menu's count goes on choosing the older system.

The test disk now has the partitions of a real machine: `/boot` on an ext4 of its own. With `/boot` on Btrfs the boot menu did not fall back, so an
install laid out like that stays on the newer system; no install known has it.

The Repair screen on a narrow console lost a character where it broke a long word, an address among them, drew a note over the QR code, and drew the
code in greys no reader took. `start-screen/page.cpp` keeps every character, puts a text under its name where there is no room beside it, and draws
the code in one grey.
