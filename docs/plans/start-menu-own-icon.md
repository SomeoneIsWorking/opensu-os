---
id: 30
title: The start menu's icon drawn separately from openSU's app icon
status: done
created: 2026-12-22
---

# The start menu's icon drawn separately from openSU's app icon

The user wants openSU's app icon white again and said the OS start menu may have an icon of its own
(2026-12-22, through the opensu agent).

openSU's `main` now installs `assets/icons/opensu.svg` (white plate) as the app icon and has dropped
`opensu-app.svg` (dark tile). The `Containerfile` copies `opensu.svg` to `opensu-os.svg` for the start
button, so after the next bump of `vendor/opensu` both icons look the same.

- Before that bump, give the start button its own file under `look/` and copy that one instead.
- One option is the old dark tile: `git show 6f5a9e21b:assets/icons/opensu-app.svg` in openSU.
- Done when a booted image shows the start button and openSU's app icon with their own drawings.

2026-12-22: `look/start-button.svg` is openSU's mark without a plate, its tiles straight on the panel, and the
`Containerfile` installs it as `opensu-os`. Drawn beside openSU's icon at 110, 44 and 24 pixels on a dark and a
light ground, the two read apart.

2026-12-25: on the built image, booted in a hidden VM, the panel's start button shows the tiles without a plate.
