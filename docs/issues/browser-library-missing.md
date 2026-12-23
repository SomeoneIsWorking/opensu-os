---
id: 33
title: openSU's own browser cannot start, the image has no WebKitGTK
status: open
created: 2026-12-23
updated: 2026-12-23
---

# openSU's own browser cannot start, the image has no WebKitGTK

Found on the Ally 2026-12-23: `opensu-browser` stops at `libwebkit2gtk-4.1.so.0` and
`libjavascriptcoregtk-4.1.so.0`, "not found". So signing in to GOG or Epic, picking a cover from the web and the
browser over a game do not work there. No other file of the openSU install lacks a library.

Cause: openSU takes WebKitGTK 4.1 from the system (its install guide lists it), and Fedora Kinoite carries none.

Fix: the Containerfile installs `webkit2gtk4.1`; checked to resolve on the base image. Not yet built into an image; open until the browser is seen on the Ally.
