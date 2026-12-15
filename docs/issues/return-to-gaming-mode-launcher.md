---
id: 9
title: Bazzite's Return to Gaming Mode launcher is dead on the image
status: open
created: 2026-12-15
updated: 2026-12-15
---

# Bazzite's Return to Gaming Mode launcher is dead on the image

Seen 2026-12-15 on the Ally's desktop after the switch: `~/Desktop/Return.desktop`, kept from
Bazzite, shows a blank icon (`steamdeck-gaming-return`) and runs `/usr/bin/return-to-gamemode`,
which the image does not have. Expected: no dead launcher, or one that returns to openSU's session.

Proper fix, not yet built: the image's way back from the desktop to openSU's session (the state
row "openSU's session at sign-in"), with this launcher pointed at it or replaced; the image does
not delete files in a user's home on its own.
