---
id: 26
title: A short press of the power button powered the Ally off in openSU's session
status: resolved
created: 2026-12-16
updated: 2026-12-16
---

# A short power press powered the Ally off

2026-12-16 22:03 on the Ally (image `df662836`), in openSU's session: the player pressed the power
button briefly and the Ally shut down. Expected: it suspends; a short press never powers off.

Cause: the image left logind's `HandlePowerKey` at systemd's default, `poweroff` (no
`logind.conf.d` in the image or `/etc`). In Plasma, PowerDevil holds the `handle-power-key`
inhibitor and handles the key itself, so the same press at 21:45 only logged "Power key pressed
short". openSU's session takes no such inhibitor, so logind ran its default: "Power key pressed
short. Powering off..." (journal of boot -1).

Fix: `usr/lib/systemd/logind.conf.d/50-opensu-os-power-key.conf` sets `HandlePowerKey=suspend`
for every session and the greeter. Plasma keeps handling the key itself through its inhibitor.

While `agents-keep-awake.service` holds its sleep block, logind refuses the suspend a power press
asks for; that block is the agents' own and goes when testing ends.

Shown 2026-12-16 22:12 on the Ally booted into image `ec62f229`: logind's `HandlePowerKey` reads
`suspend`; `KEY_POWER` written to the `Power Button` device (event0) logged "Power key pressed
short" and a suspend request, refused only by the agents' sleep block. No power-off.
