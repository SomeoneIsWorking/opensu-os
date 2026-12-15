---
id: 11
title: The lock screen's on-screen keyboard overflows on the Ally
status: investigating
created: 2026-12-15
updated: 2026-12-15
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
size. The keyboard logged "There are no outputs - creating placeholder screen" at 18:54:11, before
the test. Not yet known: whether a freshly started plasma-keyboard sizes itself right, and the
overflow begins only after the output goes away and comes back (screen off), or whether it is wrong
from the start. The same layout plus the password field is what the player saw.

Not a fix: turning off `panelFillScreenWidth` or shrinking the keyboard would hide the wrong
`Screen` size rather than correct it. The image's own keyboard (plan 12, `docs/plans/own-keyboard.md`)
sizes itself from the output's logical size.
