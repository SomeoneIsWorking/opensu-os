---
id: 28
title: Nintendo-protocol pads fail or read wrong under hid-nintendo
status: resolved
created: 2026-12-18
---

# Nintendo-protocol pads fail or read wrong under hid-nintendo

Seen 2026-12-18 on the Ally (openSU issues 348 and 351):

- The player's Pro Controller (Monster Pusat Clutch) never got past hid-nintendo's probe: it
  answers no subcommand until an output report is full length and carries neutral rumble, as a
  Switch sends them.
- The player's Joy-Cons' sticks reached only one quarter of their travel: they answer an SPI read
  that starts inside a calibration block with 0xFF, which hid-nintendo took as the calibration
  (centre 4095, range 0 to 8190); a Switch reads each block from its start.

Fixed in the kernel fork (`SomeoneIsWorking/linux`, opensu-7.3.8-ogc4): a7ecdc91 sends full-length
reports with neutral rumble, 707425c6 reads stick calibration from the start of its block; pinned
in `kernel/Containerfile` as 7.3.8-ogc4.1.opensu5. Both were proven on the Ally with the module
loaded by hand (the Clutch ready in openSU, both Joy-Con sticks round after calibrating); the
image with them is next to send.
