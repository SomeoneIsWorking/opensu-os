---
id: 27
title: The dock's HDMI is not seen until its cable is replugged
status: open
symptom: docked Ally keeps its own screen on; every DP connector reads disconnected until the HDMI cable is replugged at the hub
state_items: []
tags: [display, dock, ally]
created: 2026-12-16
updated: 2026-12-16
---

# The dock's HDMI is not seen until its cable is replugged

The player, 2026-12-16, on the Ally (image ec62f229, kernel 7.3.8-ogc4.1.opensu1): the Ally was
docked with the TV on, but its own screen stayed on. Every `card1-DP-*` connector read
disconnected. The dock's USB hub and network adapter enumerated twice (22:55:31 and 22:55:39), and
no DP hot-plug was logged. Replugging the HDMI cable at the hub made the TV appear.

Unknown: whether the hub drops the TV's hot-plug signal when the dock powers up with the TV already
on, or the kernel misses the first hot-plug. Next time it happens, before replugging: read
`/sys/class/drm/card1-DP-*/status` and `journalctl -k` for amdgpu HPD and DP link messages, then
compare with the Bazzite kernel's behaviour.
