---
id: 6
title: The Ally's fingerprint sensor
status: planned
created: 2026-12-15
---

# The Ally's fingerprint sensor

Asked 2026-12-15 (Fedora): get the ROG Ally's fingerprint sensor working on the image. The finger also answers polkit (pkexec and KDE's authentication dialogs), not only sign-in and the lock screen.

## Design

To be written once the sensor is identified on the Ally (USB id, whether libfprint has a driver for
it, what Bazzite does) and the image's fprintd, PAM and KDE sign-in setup is read.
