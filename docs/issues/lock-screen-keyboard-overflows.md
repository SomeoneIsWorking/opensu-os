---
id: 11
title: The lock screen's on-screen keyboard overflows on the Ally
status: resolved
created: 2026-12-15
updated: 2026-12-23
---

# The lock screen's on-screen keyboard overflows on the Ally

Reported 2026-12-15 (Fedora), at the Ally on the image: the screen had locked, and the on-screen
keyboard shown to type the password overflowed the screen, so the player could not sign back in.
Expected: a keyboard that fits the Ally's 1920x1080 screen, or the fingerprint (plan 6) unlocking
without typing.

Unlocked from this PC with `loginctl unlock-session` the same day.

Reproduced 2026-12-15 18:55 on the Ally (image 6810715f), with the session locked and the keyboard
raised through KWin's `/VirtualKeyboard` `forceActivate`; a screenshot of the output shows it. The
keyboard is Plasma's own, plasma-keyboard 6.8.4, chosen by the kept `kwinrc`
(`[Wayland] InputMethod=org.kde.plasma.keyboard.desktop`, `VirtualKeyboardEnabled=true`). Bazzite
shipped the same plasma-keyboard, KWin, kscreenlocker and Qt (6.8.4, Qt 6.11.2). The desktop
shows the same overflow, so it is not the lock screen's. The panel runs at scale 1.5 (1280x720
logical). Each key is about 287 px wide, the row needing about 2880 px, and the keyboard is about
490 px tall. plasma-keyboard's Breeze style sizes the panel from QML `Screen`: 30% of
`Screen.height` tall and, with `panelFillScreenWidth`, `Screen.width` wide
(`src/styles/breeze/style.qml`, `src/qml/main.qml`). The measured size is that of a 1920x1080
`Screen` drawn at scale 1.5, so the panel's window takes the output's pixel size for its logical
size. Cause, shown 2026-12-15: plasma-keyboard keeps the size of the output it was first shown on when
that output is replaced. At 18:54:11 a USB-C dock was unplugged from the Ally: DP-2 (an external
1080p screen at scale 1, the only output on while docked) went away, the keyboard logged "There are
no outputs - creating placeholder screen", and the panel came back at scale 1.5. The keyboard kept
DP-2's 1920x1080 logical size on the 1280x720 panel. Reproduced on Fedora in the image
(`kwin_wayland --virtual --output-count 2`, keyboard raised on a 1920x1080 output at scale 1, that
output then swapped for one at 1280x720 and scale 1.5 with `kscreen-doctor`): the screenshot after
the swap shows the same overflow, and a keyboard started on the 1.5 output fits (full width, 30% of
the height). The size comes from `src/qml/main.qml` (`width: Screen.width`, `height: Screen.height`)
and the Breeze style's `Screen`, and the panel surface is given its output once
(`QWaylandInputPanelSurface`, `set_toplevel(screen->output(), ...)`); after the swap neither
follows the new output.

The proper fix is in plasma-keyboard: the panel window follows its screen's changes, setting
`set_toplevel` again on the new output and sizing from it. Plan 12 replaces plasma-keyboard with
the image's own keyboard, which reads the output's logical size again when outputs come and go.
On the Ally the immediate harm is gone: the screen no longer locks and the session signs in by
itself, so no password has to be typed on it. Until plan 12 or an upstream fix lands, the keyboard
is the wrong size after docking or undocking until plasma-keyboard restarts (the next sign-in).

Not a fix: turning off `panelFillScreenWidth` or shrinking the keyboard would hide the wrong
`Screen` size rather than correct it. The image's own keyboard (plan 12, `docs/plans/own-keyboard.md`)
sizes itself from the output's logical size.

Decided 2026-12-15: plan 12's keyboard replaces plasma-keyboard and is the fix; no plasma-keyboard
fork, no stopgap, and no report to KDE unless the player asks.

## Resolved 2026-12-23

The image's own keyboard replaced plasma-keyboard (plan 12) and sizes itself from the output it is on. On the Ally's
lock screen it fitted the panel at scale 1.5, also after the TV's output was swapped for the panel's, and a pad typed
into the password field (2026-12-16, images `df662836` and `4af21b5b`). On 2026-12-23 KWin on the Ally still names
`opensu-input-method`. Typing by touch is left in plan 12.
