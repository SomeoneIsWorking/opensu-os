---
id: 21
title: The Ally's SD card reader detects no card and trips its overcurrent protection when powered
status: wontfix
created: 2026-12-16
updated: 2026-12-16
---

# The Ally's SD card reader detects no card

Raised 2026-12-16 on the ROG Ally (RC71L), when the player asked whether its SD card reader works.

- The reader, a GL9755 (`17a0:9755`, `sdhci-pci`), probes without error on 7.3.8-ogc4.1.opensu1.
- The journal shows no card detected since 2026-12-05. With a card inserted, card detect never
  asserts and the slot stays at `ios: power off`.
- With polling forced (`sdhci debug_quirks=0x8000`, module reloaded), the slot powered up and the
  controller logged "mmc0: Card is consuming too much power!" again and again: its overcurrent
  protection tripped. The module was then reloaded with `debug_quirks=0`.

The reader hardware has failed, a known RC71L fault: card detect is dead and the slot trips its
overcurrent protection when powered. The player confirmed (2026-12-16) that it has been broken for
a while and only wanted to know whether a driver could help. No software can fix it. A card is used
on the Ally through a USB-C card reader.
