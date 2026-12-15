---
id: 3
title: The KDE start menu's icon is missing
status: open
created: 2026-12-15
updated: 2026-12-15
---

# The KDE start menu's icon is missing

Reported 2026-12-15 (Fedora), from the image's boot on the Ally (2026-12-11): the start menu's
button on the panel showed no icon. Expected: the launcher icon, as on Fedora Kinoite.
The player said the image has other problems besides this one; not yet listed.

Not yet traced. Kickoff's default icon is the distributor logo (`start-here-kde-plasma`, or the
icon named by `LOGO` in `/etc/os-release`); a name the image's icon themes do not carry shows
nothing.
