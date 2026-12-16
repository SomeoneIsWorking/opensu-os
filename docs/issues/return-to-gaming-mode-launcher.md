---
id: 9
title: Bazzite's Return to Gaming Mode launcher is dead on the image
status: resolved
created: 2026-12-15
updated: 2026-12-16
---

# Bazzite's Return to Gaming Mode launcher is dead on the image

Seen 2026-12-15 on the Ally's desktop after the switch: `~/Desktop/Return.desktop`, kept from
Bazzite, shows a blank icon (`steamdeck-gaming-return`) and runs `/usr/bin/return-to-gamemode`,
which the image does not have. Expected: no dead launcher, or one that returns to openSU's session.

Proper fix, not yet built: the image's way back from the desktop to openSU's session (the state
row "openSU's session at sign-in"), with this launcher pointed at it or replaced; the image does
not delete files in a user's home on its own.

## Fixed (2026-12-16)

The way back now exists in openSU: its session mode installs Switch to Gaming Mode
(`/usr/local/share/applications/opensu-switch-to-session.desktop`, openSU issue 328) with its own
icon. The startplasma env script `opensu-os-home-from-another-system.sh` replaces the dead shortcut:
when `Return.desktop` on the desktop runs `/usr/bin/return-to-gamemode`, which the image lacks, and
openSU's entry is installed, a link to that entry takes its place and the dead file goes. The file
goes only once its replacement is there.

Shown on the Ally (image `df662836`, kept Bazzite home): after the reboot `~/Desktop` holds
`opensu-switch-to-session.desktop -> /usr/local/share/applications/opensu-switch-to-session.desktop`
and no `Return.desktop`; the desktop shows Switch to Gaming Mode with the gamepad icon in the first
slot (`~/agents/opensu-os/look14/15-desktop-switch-entry.png` on the Ally).
