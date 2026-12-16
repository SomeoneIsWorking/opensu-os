---
id: 22
title: The Ally's MCU firmware reports below 319, which the kernel warns breaks suspend
status: open
created: 2026-12-16
updated: 2026-12-16
---

# The Ally's MCU firmware reports below 319, which the kernel warns breaks suspend

Asked 2026-12-16 (Fedora, through the coordinator): update the Ally's firmware if it can be done
safely, then retest the cold boot of issue 8 (`ally-mcu-nkey-missing.md`). The maintainer review of
OpenGamingCollective/linux#149 (the `RC71L` MCU power-on) said the MCU needs updating first.

Seen on the Ally 2026-12-16 (BIOS `RC71L.342`, dated 2025-02-11, kernel `7.3.8-ogc4.1.opensu1`):
every boot `asus_rog_ally` logs "The MCU firmware version must be 319 or greater to avoid issues
with suspend", and the N-KEY device's `mcu_version` attribute reads `0`.

To find: the official update path (ASUS's RC71L BIOS and whether it carries the MCU firmware, fwupd
and LVFS, ASUS's MCU updater outside Windows) and whether `0` is a failed read or the real version.
Then, after an update: the warning, `mcu_version`, a cold boot with the issue 8 patch, and whether
the pad and the stick lights come up at a cold boot without it.
