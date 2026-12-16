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

Userspace glue in openSU's pad service:

- opensu-pads joins the Ally's three kernel devices (the MCU's `Microsoft X-Box 360 pad`, the
  `ASUS ROG Ally Config` keys and the N-KEY keyboard) into one pad in userspace: the buttons beside
  the screen and the back buttons arrive as keys (`KEY_F16`, `KEY_PROG1`, `KEY_F14`/`KEY_F15`) and
  openSU's `gamepad::HandheldButtons` replays them as pad buttons. The player said on 2026-12-16
  (through the coordinator) that this is the kind of patched-together layer the image should not
  have. Upstream path: the hid-asus Ally driver work (in OGC's kernel, on its way upstream) that
  presents the Ally's controls as one gamepad device, with the side and back buttons as pad
  buttons (Guide, the quick-access button, L4/R4) that report their own press and release. With
  that driver, opensu-pads would read one evdev pad like any other: no key-to-button replay, no
  tap timing for buttons that send no release, no long-press key pairs, no MCU remap of the back
  buttons to F14/F15, and no merging of devices. The work is plan 25
  (`docs/plans/ally-one-pad-device.md`), blocked 2026-12-16: the one-device driver covers only the
  Ally X, and the RC71L's MCU sends the side buttons with no press and release of their own.

Package sources besides Fedora: Terra for `scx-scheds`/`scx-tools` and RPM Fusion for FFmpeg, x264 and
Mesa's freeworld VA-API driver; repositories, not forks.

Not shipped: the fwupd fork for the two-MCU flash (issue 22) stays out of the image until upstream
fwupd has the change.
