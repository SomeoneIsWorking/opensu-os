---
id: 14
title: The Ally's speakers have no correction on the image, and Bazzite's had two volumes
status: open
created: 2026-12-15
updated: 2026-12-16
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

## The image's correction (2026-12-16, Fedora, not yet on the Ally)

`system_files/usr/share/opensu-os/ally-speakers/` carries Bazzite's `game.wav` (Apache-2.0, with
`LICENSE.Apache-2.0` and `COPYRIGHT`) and the image's own graph. `opensu-os-ally-speakers.service`
links its two fragments into `/etc/pipewire/pipewire.conf.d` and `/etc/wireplumber/wireplumber.conf.d`
when `board_name` is `RC71L`, and removes them on any other board.

- One visible sink, "ROG Ally" (`ally-speakers`), plays into the card sink. A WirePlumber rule gives
  the card sink the class `Audio/Sink/Internal`. pipewire-pulse lists and WirePlumber picks as
  default only the exact `Audio/Sink`, so Plasma shows one device with one volume.
- The speakers get the convolved signal and the headphones the dry one. `ally-speakers.lua` reads the
  card's active output route and sets the filter's `share:Offset` (1 on `analog-output-speaker`,
  0 otherwise). A Q 0.5 lowpass at 30 Hz fades the share, so plugging in or out has no gap and no
  click. The same script keeps the card sink unmuted at 100%.
- PipeWire 1.6.12's builtin `ramp` is no use for the fade: its control ports declare no range, and
  `filter-graph.c` `port_set_control_value` clamps every control to [min, max], so Start, Stop and
  Duration are always 0. The fade is a `sine` node at 0 Hz (a constant equal to `Offset`) through
  `bq_lowpass` instead.
- The filter's output stream must not set `node.dont-fallback`. With it, WirePlumber's
  `find-defined-target.lua` destroys the filter when its target is not there yet, which is always
  the case at start, since PipeWire loads the filter before the card appears.

Shown in a container of the image (PipeWire, pipewire-pulse and WirePlumber, a null sink named as
the card's): the filter links to the hidden sink, and `pactl list short sinks` lists only
`ally-speakers`, which is also the default. A 440 Hz tone across speaker → headphones → speaker
reads 0.33 corrected (+1.0 dB, the response's gain at 440 Hz) and 0.30 dry. The largest
sample-to-sample step through both switches is 0.0192, the ceiling for a clean sine at that peak,
so there is no click. The level dips by at most 2.2 dB for 20 to 30 ms, from the phase difference
between the corrected and dry signals, and is never silent. With the card sink set to 0.4 and
muted, the script put it back to 1.00 unmuted.

On the Ally, image `7a06e8e1` (2026-12-16 00:51 boot):
- The enable unit linked both fragments.
- `pactl list sinks` lists one sink, "ROG Ally" (`ally-speakers`), the default when no other
  output was configured. A configured default (the TV's HDMI, chosen earlier) still outranks it,
  since a configured default comes before priority.
- The card sink is pinned at 100% and unmuted.
- With the speaker route active, the share reads 1.0.
- The player's speaker volume at the time (0.25, unmuted) was moved onto "ROG Ally".

Still to show on the Ally: the route following on real headphones in and out, with
no gap or click by ear, and the player's current state (muted, 0) moved onto "ROG Ally".

Since 2026-12-16 the enabled user unit `agents-route-watch.service` on the Ally appends each change
of the card's output route and the filter's share to `~/agents/opensu-os/route-watch.log`, so the
player's headphone test is captured whenever it happens. Stopped and removed 2026-12-23: agents left
the player's account on the Ally, so it could no longer write its log. The headphone check is still
open, read by hand when the player has headphones at hand.

Since 2026-12-26 agents may use the player's account on the Ally again, as the user allowed that day for openSU's work
there (openSU issues 576 and 577).
