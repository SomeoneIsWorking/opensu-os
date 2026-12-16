---
id: 12
title: Our own on-screen keyboard for the OS
status: in progress
created: 2026-12-15
---

# Our own on-screen keyboard for the OS

Asked 2026-12-15 (Fedora), after the lock screen's keyboard overflowed the Ally's screen
([lock-screen-keyboard-overflows](../issues/lock-screen-keyboard-overflows.md)): the image ships an
on-screen keyboard of our own instead of relying on Plasma's.

The player, the same day: openSU already has its daisy keyboard; the OS keyboard reuses it rather
than a new one.

## Design

One keyboard for the OS and openSU: the image's input method is openSU's on-screen keyboard
(openSU `docs/design/on-screen-keyboard.md`: the daisy wheel by default, the regular grid as the
other style) run as KWin's input method, not a second keyboard written beside it.

### Into KWin

- KWin starts the program named by `kwinrc` `[Wayland] InputMethod` (a desktop file) and hands it a
  private connection (`WAYLAND_SOCKET`); only that client is offered `zwp_input_method_v1` and
  `zwp_input_panel_v1` (input-method-unstable-v1, which plasma-keyboard speaks; KWin's input
  method is not `zwp_input_method_v2`). Text fields reach KWin through text-input v1, v2 or v3 and
  KWin forwards them to the method.
- The method: `activate` and `deactivate` give and take a `zwp_input_method_context_v1` for the
  focused field; characters go out with `commit_string`, Backspace, Return, Tab and the arrows with
  `keysym` (the wheel's caret moves too); `content_type` picks the start set (digits for a PIN or
  number field) and a password purpose hides the preview line; `surrounding_text` is not kept: the
  keyboard holds no text, as in openSU.
- The panel: one SDL window whose `wl_surface` takes the `zwp_input_panel_surface_v1` role
  (`set_toplevel` on the field's output, `position_center_bottom`; SDL3 leaves the role to the
  program with `SDL_PROP_WINDOW_CREATE_WAYLAND_SURFACE_ROLE_CUSTOM_BOOLEAN`), drawn with gpu2d as
  openSU draws. It lays out in the output's logical size (xdg-output) at the surface's fractional
  scale, docked in at most a fifth of the screen's height as in openSU, never wider than the
  output: the size comes from the output the panel is on, read again when outputs come and go
  (issue 11's keyboard came out 1.5 times the screen's width at scale 1.5).
- KWin shows the panel while a field is active and the virtual keyboard is wanted (touch led, or
  `forceActivate` from the panel's tray toggle); the method hides it on `deactivate`.

### Where it shows

- Desktop: every application with a text field, through the session's KWin.
- Lock screen: `kscreenlocker_greet` is a client of the same KWin, so its password field gets the
  same keyboard with no extra work. With screen locking off on the Ally (2026-12-15) this matters
  for other machines and for a later choice to lock again.
- Greeter: plasmalogin's greeter runs its own `kwin_wayland` as the `plasmalogin` user, which reads
  the system `kwinrc`. The image sets `[Wayland] InputMethod` in `/etc/xdg/kwinrc`, so greeter and
  session start ours; the kept-home migration rewrites a user's `InputMethod` only when it names
  plasma-keyboard (a user's own choice of another method stays). plasma-keyboard and its KCM leave
  the image once ours is shown on all three.

### Touch and pad

- Touch and the mouse arrive on the panel's surface as for any window (SDL), the keys being parts
  as in openSU (`KeyboardChrome`: a tap presses A on the key).
- Pad: while the panel is shown the method reads the pads through SDL's gamepad API and drives the
  keyboard with openSU's buttons (`KeyboardPad`'s mapping: stick petals, A/B/X/Y characters,
  LB/RB delete and space, LT/RT sets, Start done = Return). The focused application keeps seeing
  the pad; desktop text fields do not act on pads, and a game asking for text is openSU's case
  (its Gamescope path), not this one.
- The style (daisy wheel or grid) is the player's one choice, openSU's `keyboard` setting; with no
  openSU settings the daisy wheel.

### One implementation with openSU

openSU's keyboard already separates what an input method needs: `ui/on_screen_keyboard` holds no
text and gives `KeyPress` (text, erase, paste, done), `ui/on_screen_keyboard_painter` draws it on
gpu2d, `input/keyboard_style` names the style, `app/keyboard_pad` maps the pad. Shared code needs a
split in openSU (for the openSU session to do; nothing here copies it):

- a library `opensu::keyboard` with `ui/on_screen_keyboard`, `ui/on_screen_keyboard_painter`,
  `input/keyboard_style` and the pad mapping of `app/keyboard_pad` taken out of the shell's
  navigator (the part that maps pad buttons to `KeyPress`), linking only gpu2d, `opensu::grid`
  (`grid_focus`, `home_layout`), the theme and the glyphs;
- the painter today includes `hud.hpp`, which pulls the top bar, battery, library types and more;
  what it uses from there (the hint row, button glyphs, panel fade, round shapes, paint) moves
  into or under the keyboard library so it no longer depends on `opensu_ui`;
- the input-method program (`opensu-input-method`: the Wayland protocol above, the panel window,
  the pads) as its own target in openSU next to the shell, since it is openSU's keyboard and builds
  with openSU's toolchain and gpu2d; the image builds that target from openSU pinned by revision
  (a submodule, as the xone and libfprint forks are) and installs it with its desktop file.

### Steps

1. openSU: the `opensu::keyboard` split and the `opensu-input-method` target (openSU's session).
2. Image: build it from the pinned openSU, `/etc/xdg/kwinrc` `InputMethod`, the kept-home rewrite.
3. Shown on the Ally at scale 1.5: the panel inside the screen on the desktop, the lock screen and
   the greeter, typed by touch and by the pad, through an output's loss (screen off and on).
4. plasma-keyboard and `kcm-plasma-keyboard` removed from the image.

## Progress

- Step 1 is in openSU (`opensu-input-method`; `OPENSU_PRODUCT=os` builds it with the pad service).
- Step 2 is in the image: the input-method stage builds it from `vendor/opensu`. `/etc/xdg/kwinrc`
  names its desktop file. A drop-in gives the greeter's KWin `--inputmethod /usr/bin/opensu-input-method`,
  since `plasma-login-kwin_wayland.service` names plasma-keyboard on its command line and never
  reads `InputMethod`. The Plasma update script rewrites a kept `kwinrc` that names
  plasma-keyboard; it runs once at the first sign-in, so that sign-in still has Plasma's keyboard.
- Issue 11's case in the image test (2026-12-15, `kwin_wayland --virtual` with two outputs and a
  `kdialog` field, the method started from `/etc/xdg/kwinrc` alone): the keyboard is 1920x216 on a
  1920x1080 output at scale 1. After `kscreen-doctor` swaps to the other output at scale 1.5, it
  refits to 1280x144 on 1280x720 and is drawn inside the screen. openSU d95f6010 left the panel
  blank after the swap. openSU fixed that in af5e6ded.
- On the Ally's first boot of the image (2026-12-16), the update script rewrote the kept `kwinrc` at
  00:26:52, two seconds after KWin started, so that session runs `plasma-keyboard`. KWin's
  `reconfigure` does not swap the method. openSU's keyboard comes at the next sign-in, which is
  still to be shown, along with the greeter (an autologin machine shows the greeter only after a
  sign-out).
- At the next sign-in (2026-12-16 00:51, image `7a06e8e1`) KWin started openSU's keyboard. A forced
  show draws it at the screen's foot over the desktop. The process is openSU's own install in
  `~/.local/bin`, which comes before `/usr/bin` on the path.
- The image owns the keyboard's binary (decided 2026-12-16): the desktop file and the greeter's
  drop-in name `/usr/bin/opensu-input-method`, so the copy that openSU's shell install puts in
  `~/.local/bin` is never what KWin runs. openSU's shell product stops installing
  `opensu-input-method` and `opensu-pads`, and the stale copies in the Ally's `~/.local/bin` go.
- openSU issue 315 shown fixed on the Ally (2026-12-16 03:03, image `3caabb13`): the panel is a
  rounded card at the screen's foot with the wallpaper around it, no black band.
- openSU 1eea4128 (issue 319, 2026-12-16) draws the panel only when what it shows changed and its
  last frame was shown. In the image's nested KWin the method committed 196 frames in 10 s hidden
  and 514 shown and idle before, and 0 in each after; showing the panel draws one frame. openSU
  9f3cff48 (issue 318) lets SIGTERM end it, so KWin's unit stops at once.
- On the Ally (2026-12-16 10:08, image `3e9cdc64`), KWin runs `/usr/bin/opensu-input-method`, and at the
  first activation after sign-in the panel is in a screenshot finished 0.6 s after the call.
- Step 4 decided 2026-12-16 (through the coordinator): plasma-keyboard and `kcm-plasma-keyboard` stay in
  the image, not selected: plasma-workspace requires plasma-keyboard by name, and removing it past that
  would leave the package database broken for every later layer and update. Nothing starts it: KWin
  takes `/etc/xdg/kwinrc`'s method, the greeter's KWin the drop-in's, and on the Ally (2026-12-16, image
  `edb7fbae`) no `plasma-keyboard` process runs beside `/usr/bin/opensu-input-method`.
- Lock screen on the Ally (2026-12-16, session 742 locked with `loginctl lock-session`): the method
  logged a focused field when the lock screen came up, and after KWin's `forceActivate` its frame
  shows openSU's daisy keyboard docked at the screen's foot under the password field, inside the
  screen, 1920x1080 at scale 1. With the TV's output (`DP-2`) swapped for the Ally's own panel (`eDP-1`,
  scale 1.5) while locked, the panel refits inside the new output on the lock screen; switched back, the
  method logs "an output went away; 1 left" and "the panel is 1920x216 on a 1920x1080 output". KWin's
  frames are black while the output is in DPMS off.
- Typed by pad on the lock screen and the greeter (2026-12-16 20:17 to 20:20, image `4af21b5b`, the
  Ally's panel `eDP-1` at scale 1.5). Events written into the built-in pad's node reach only the pad
  service, which grabs it, so the pad was a uinput Xbox 360 pad (`045e:028e`); `opensu-pads` served it
  ("controller connected: Microsoft X-Box 360 pad") and the keyboard read the service's pad. Stick up
  with A, B, Y typed three characters into the password field and LB three times erased them, on the
  lock screen (`5-lock-typed-pad.png`, `6-lock-deleted-pad.png` in `~/agents/opensu-os/look14/`) and on
  plasmalogin's greeter (`13-login-typed-pad.png`, `14-login-deleted-pad.png`). The greeter came from
  the seat's `SwitchToGreeter`, which keeps the signed-in session; its KWin started
  `/usr/bin/opensu-input-method` from the drop-in, the panel fitted 1280x144 on the 1280x720 output, and
  the greeter's own idle clock hides the field until a key press. The session was activated and
  unlocked afterwards and the greeter's session ended. Nothing was submitted.
- Output off and on with the lock screen's keyboard up: `kscreen-doctor --dpms off`, then on; the
  panel was still drawn and the pad typed two characters into the field (`8-lock-typed-after-dpms.png`).
  The output's loss and return were shown before with the `DP-2`/`eDP-1` swap.
- Left: typing by touch, which needs a person at the Ally.
- The panel draws in the desktop's dark colours (2026-12-16, openSU issue 329, image `df662836`):
  the desktop file and the greeter's drop-in start `opensu-input-method --theme glass-dark`, the
  interface theme the image's colour scheme comes from; KWin's log reads "drawn in the interface
  theme iiSU Dark", and the lock screen's frame shows the dark card
  (`16-lock-keyboard-dark.png` in `~/agents/opensu-os/look14/`), and so does the login greeter
  (`17-login-keyboard-dark.png`).
