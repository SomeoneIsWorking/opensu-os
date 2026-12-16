---
id: 14
title: opensu-os's own look (start menu icon, theme)
status: in progress
created: 2026-12-15
---

# opensu-os's own look

Asked 2026-12-15 (Fedora PC, about the Ally's image): customise the OS a little, such as its own
start menu icon and perhaps a theme.

## Design

- One look package of our own (Plasma look-and-feel, colour scheme, wallpaper, the launcher icon),
  shipped in the image and set as the default for new and carried-over homes through the update
  script that already fixes the start icon (issue 3).
- Dark (asked 2026-12-15, together with openSU's dark themes, plan 301 there): colours and mark
  from openSU's own theme
  so the desktop and openSU read as one product.
- Kept small: no forked Breeze, only a colour scheme, the icon, the wallpaper, and the login and
  lock screens to match.
- Shown to the user as screenshots before it becomes the default.
- The wallpaper (2026-12-16, Fedora, after the screenshots): the user does not like the
  generated gradient with the mark; the wallpaper is an existing one under MIT or another
  permissive licence (CC0, BSD, zlib), chosen by the user from candidates shown on the desktop.
- The panel (2026-12-16, Fedora, after the screenshots): openSU's mark stays the start menu's
  icon. openSU itself gets a shortcut on the desktop and a pin in the panel's task manager beside
  the start button. Two identical marks side by side would look wrong, so openSU's own app icon
  changes and the bare mark stays the start menu's.
- Decided with it: the openSU app icon is the mark on a filled rounded-square tile in the scheme's
  surface or accent colours, an app shape beside the bare start button; it comes from openSU's own
  icon, which openSU builds and installs. The session switch to openSU's gaming session shows a
  gamepad glyph, taken from the shared `port-assets` set when it has one. The look package's
  default panel pins openSU.
- The wallpaper chosen (2026-12-16, Fedora, through the coordinator): the user likes all three
  candidates and Saturnian Profile most. Saturnian Profile is the default for the desktop, lock and
  login; Neptune Purple Dark and Leafy (Moon) ship too, for Plasma's wallpaper chooser. All three are
  credited in the image's licence notes (Saturn as "Courtesy NASA/JPL-Caltech/Space Science
  Institute", edited by Julius Enriquez). The weaker licence cases: Saturn is a NASA image released
  as public domain with an edit by a Budgie contributor, and Leafy's CC0 was added to its repository
  after the image. Picking approves the look: it becomes the default for new homes and, once,
  for carried-over homes such as the Ally's.

## Progress

- The package is in the image (2026-12-16) without being the default: `look/` holds the
  look-and-feel package `org.opensu.os.desktop` and the generator of its `OpenSUDark` colour scheme
  and `openSU` wallpaper; System Settings lists it as "openSU".
- Shown in the image's nested KWin at 1280x720 scale 1.5 (the Ally's 1920x1080), a new home given
  the look as startplasma gives it (2026-12-16): the desktop with the wallpaper and the mark on the
  launcher, Dolphin, System Settings with "openSU Dark" current, Kickoff, the lock screen with the
  wallpaper (`kscreenlockerrc`) and the login screen's wallpaper layer (`plasma-login-wallpaper`,
  from a `plasmalogin.conf.d` drop-in). The greeter's `--test` mode paints a fixed dark grey behind
  its UI, so the login screen was shown as its two layers. The screenshots went to the user for
  their OK. The user turned down the wallpaper; three permissively licensed candidates are being
  shown on the desktop for them to pick from.
- The look's panel layout pins openSU (`opensu.desktop`) first in the task manager. Shown with
  three wallpaper candidates on the desktop (2026-12-16, same nested KWin), with a draft app icon
  standing in for openSU's own (the mark's grid on a dark tile), openSU's shortcut on the desktop
  and pinned beside the start button's bare mark. Candidates, each at least 2560x1440:
  Neptune Purple Dark (fizzyizzy05, CC0 since its first commit), Saturnian Profile (NASA/JPL-Caltech/
  Space Science Institute, edited by Julius Enriquez, public domain, from Budgie's CC0 set) and
  Leafy (Moon) (fvrests of Rosé Pine; the repository is CC0, its licence added in 2025 after the
  image).
- Left for after the OK: `/etc/xdg/kdeglobals` naming the package for new homes, the lock and
  login wallpaper defaults, and an update script that gives carried-over homes the look once.
