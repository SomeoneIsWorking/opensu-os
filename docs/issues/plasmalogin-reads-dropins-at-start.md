---
id: 19
title: plasmalogin lists its drop-ins only when it starts, so openSU's session switch needs the file to exist already
status: resolved
created: 2026-12-16
updated: 2026-12-16
---

# plasmalogin lists its drop-ins only when it starts

Found 2026-12-16 during openSU issue 316's session switches on the Ally. plasmalogin lists
`/etc/plasmalogin.conf.d` once, at daemon start. A `zz-opensu-session.conf` that openSU's session
selector created after that went unseen, so a fresh install needed a reboot before its first switch.

The image ships `/etc/plasmalogin.conf.d/zz-opensu-session.conf` empty, so the file exists whenever
plasmalogin starts. openSU's selector writes the session into it and empties it to restore Plasma,
never deleting it.

Shown on the Ally (2026-12-16 10:09, image `3e9cdc64`): with the drop-in present at boot, openSU's
switch to its session and back took effect without a reboot.
