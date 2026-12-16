---
id: 23
title: Pieces in the image with no upstream path (audit against the few-pieces constraint)
status: open
created: 2026-12-16
updated: 2026-12-16
---

# Pieces in the image with no upstream path

Asked 2026-12-16 (Fedora, through the coordinator): check the image against the few-pieces constraint
in `project-goals.md` and list what looks like glue, without changing anything yet.

Forks shipped, and whether a path upstream is recorded:

- `kernel/`: OGC's kernel with the player's commits (`SomeoneIsWorking/linux`). One of them is
  OpenGamingCollective/linux#149 (the `RC71L` MCU power-on, issue 8), which may become unneeded after
  the MCU update (issue 22); no upstream path recorded for the others.
- `vendor/xone`: the player's fork of dlundqvist/xone (soft pairing, controller power-off); no pull
  request recorded.
- `vendor/libfprint`: the player's private fork adding the Ally's FT9769 (`2808:a753`) to
  `focaltech_moc`; no upstream merge request recorded (plan `fingerprint.md`).
- openSU's SDL fork (`SomeoneIsWorking/SDL`, branch `opensu/release-3.4.18`), built in the input-method
  stage so the keyboard panel's Wayland window is transparent; its recorded change is DMA-BUF texture
  import in SDL's GPU API (openSU's `docs/prior-art.md`); no upstream pull request recorded.

Workaround layers in `system_files/`:

- `ally-speakers` (service, script, Lua, PipeWire and WirePlumber drop-ins, Bazzite's `game.wav`):
  the RC71L speaker tuning that upstream ALSA UCM and the kernel do not carry; Bazzite's approach
  copied, no upstream path.
- `plasma-login-kwin_wayland.service.d/opensu-input-method.conf`: the greeter's KWin names
  plasma-keyboard on its command line instead of reading `kwinrc`; upstream path: plasma-login-manager
  reading the configured method.
- `etc/plasmalogin.conf.d/zz-opensu-session.conf`: an empty file because plasmalogin lists its drop-ins
  only at start (issue 19); upstream path: plasmalogin rereading its drop-ins.
- Carry-over from the kept Bazzite install: `fstab-drop-root`, `login-carryover`, the Plasma update
  script `opensu-os-input-method.js` and the startplasma env script `opensu-os-home-from-another-system.sh`
  (drops a look name the image lacks, replaces Bazzite's dead Return to Gaming Mode shortcut). They serve one
  migration and have no upstream path by nature; they need an end (dropped once no machine carries a
  Bazzite `/etc` or home).

Package sources besides Fedora: Terra for `scx-scheds`/`scx-tools` and RPM Fusion for FFmpeg, x264 and
Mesa's freeworld VA-API driver; repositories, not forks.

Not shipped: the fwupd fork for the two-MCU flash (issue 22) stays out of the image until upstream
fwupd has the change.
