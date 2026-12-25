---
id: 34
title: Nothing loads ntsync, so Wine games use fsync
status: resolved
symptom: /dev/ntsync is missing although the kernel has the driver as a module
state_items: []
tags: [kernel, wine]
created: 2026-12-23
updated: 2026-12-23
---

Found on the Ally on 2026-12-23. The kernel builds ntsync as a module (`CONFIG_NTSYNC=m`). Fedora's own desktop loads it
through a `modules-load.d` file that this image does not have.

Fixed with `system_files/usr/lib/modules-load.d/ntsync.conf`. Still to see on the Ally after its next image:
`/dev/ntsync` there, readable by the player.

Shown 2026-12-25 with the built image in a hidden VM: `/dev/ntsync` is there after the boot and the player can open it.
