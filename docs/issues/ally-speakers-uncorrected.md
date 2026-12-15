---
id: 14
title: The Ally's speakers have no correction on the image, and Bazzite's had two volumes
status: open
created: 2026-12-15
updated: 2026-12-15
---

# The Ally's speakers have no correction on the image, and Bazzite's had two volumes

Reported by the player 2026-12-15 (Ally): on Bazzite the Ally showed two audio outputs with nothing
plugged in, both the internal speakers, whose volumes multiplied. Bazzite's "ROG Ally"
filter-chain sink fed "ROG Ally corrected" into the hardware sink (openSU plan 92's "Found on the
Ally" note). On the image the filter is gone: `wpctl status` lists one sink, Ryzen HD Audio
Controller Analog Stereo, so the speakers play uncorrected.

Expected: the image applies the Ally's speaker correction and shows exactly one output. The
hardware sink stays hidden at 100%, so there is one device and one volume.

Found 2026-12-15 (Fedora, read from the Ally's kept Bazzite deployment and the projects'
histories):

- Bazzite's profile is `usr/share/pipewire/hardware-profiles/asustek computer inc.-rog ally
  rc71l_rc71l/` (`pipewire.conf.d/filter-chain.conf` and the impulse response `game.wav`, two
  convolvers, one per channel). `usr/libexec/hwsupport/pipewire-hwconfig` copies the profile into
  PipeWire's config when the DMI vendor and product match. It came in with ublue-os/bazzite
  245305de (2024-07-09), "audio improvements from Aru's repo"; that repository is not named
  further. Bazzite's repository is Apache-2.0.
- ChimeraOS/device-quirks (MIT) carries the same config without the impulse response.
- CachyOS/CachyOS-Handheld carries a later impulse response by another author, but it has no
  licence, so it is evidence only.

The speaker sink was muted at volume 0 on 2026-12-15; that may be the player's choice, so the
work leaves it alone.
