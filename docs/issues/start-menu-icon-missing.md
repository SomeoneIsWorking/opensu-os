---
id: 3
title: The KDE start menu's icon is missing
status: resolved
created: 2026-12-15
updated: 2026-12-15
---

# The KDE start menu's icon is missing

Reported 2026-12-15 (Fedora), from the image's boot on the Ally (2026-12-11): the start menu's
button on the panel showed no icon. Expected: the launcher icon, as on Fedora Kinoite.
The player said the image has other problems besides this one. Checked 2026-12-15 with the Ally's
whole Plasma config (themes, KWin, shortcuts, power, GTK, autostart) in a session on the image with
OGC's kernel: the desktop, panel, splash and wallpaper come up as on a fresh home (Vapor's missing
look, splash, style and colours fall back to the image's); the one gap is
`docs/issues/power-limits-missing.md`. The failed unit is `docs/issues/remount-fs-fails-on-composefs.md`.

Reproduced with the Ally's own `plasma-org.kde.plasma.desktop-appletsrc`, `kdeglobals` and
`plasmashellrc` in a Plasma session inside the image (KWin's virtual output): the start button
showed a generic file icon, and the pins of Steam, Lutris and Bazaar showed blank icons.

Cause: the Ally's home is kept from Bazzite, which applied Valve's Vapor look
(`LookAndFeelPackage=com.valve.vapor.desktop`). That look's setup script set Kickoff's icon to
`distributor-logo-steamdeck`, and Bazzite pinned apps it ships. The image has neither the look nor
the icon nor those apps.

Fix: `system_files/usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/opensu-os-home-from-another-system.js`,
a Plasma update script run once per user. When the home names a look-and-feel package the image
does not have, launchers get the image's icon (`start-here`, Fedora's) and task-manager pins of
apps not installed are dropped. Shown in the same session: the Fedora logo on the start button,
pins System Settings and Dolphin (Zen, a Flatpak in `/var`, stays on the Ally). The wallpaper
needed nothing: Plasma already falls back to the default when Bazzite's file is gone. Bazzite's
Vapor colours in `kdeglobals` are left as they are. Not yet seen on the Ally: it boots the image
again only after the kernel plan's checks (`docs/plans/kernel.md`).

Since 2026-12-16 (plan 14) `opensu-os-look.js` carries this fix: once per user the launchers get the
look's `opensu-os` mark and pins of apps not installed go; `opensu-os-home-from-another-system.js` is gone.
