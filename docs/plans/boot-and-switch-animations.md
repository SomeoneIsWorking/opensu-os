---
id: 31
title: Animations for boot and for switching between sessions
status: planned
created: 2026-12-23
---

# Animations for boot and for switching between sessions

Asked by the user 2026-12-23: the OS lacks an animation while it boots, and one while it goes from openSU's
session to the desktop or back.

## What there is to cover

- From the firmware's logo to openSU's first frame: today the kernel, plasmalogin and Gamescope each start on
  whatever the screen holds.
- From one session to the other, both ways: the old compositor ends, plasmalogin logs in again and the new one
  starts.

## To design

One look for both, so they read as one system. Upstream pieces are preferred over ones of openSU's own.
