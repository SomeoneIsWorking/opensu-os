---
id: 36
title: A swap file on disk, so that a suspended game frees its memory
status: planned
created: 2026-12-30
---

# A swap file on disk, so that a suspended game frees its memory

openSU suspends a running game by holding it still and moving its memory to swap (openSU's plan 650). The image has only zram for swap,
8 GB on a ROG Ally: what goes there stays in memory, compressed, so a large game held there frees less than it had, and one larger than
zram has room for stays partly where it was.

- A swap file on the data partition behind zram, at a lower priority: zram is used first, as now, and only what does not fit goes to disk.
- On btrfs it is made with `btrfs filesystem mkswapfile` in a subvolume of its own, so snapshots are not refused. Made once by a unit
  of the image, sized by the machine's memory, and not at all where little space is free.
- Checked on a device: the size and time of a game held and brought back, and that an ordinary game's frame pacing does not change, as
  the file is written to only once zram is full.
