---
id: 16
title: Bazzite's Decky Loader still runs on the Ally's kept install
status: resolved
created: 2026-12-16
updated: 2026-12-16
---

# Bazzite's Decky Loader still runs on the Ally's kept install

Seen 2026-12-16 (Ally, read from Fedora): every 3 s the journal shows Decky's PluginLoader failing a
CSS_Loader health check. `plugin_loader.service` is enabled and runs as root.

Cause: Bazzite installed Decky Loader into the home (`~/homebrew`: PluginLoader, eight plugins
including SDH-CssLoader, their settings and themes) and its unit into
`/etc/systemd/system/plugin_loader.service`, a file no package owns. The switch kept `/etc` and the
home, so the unit still starts. Decky injects into Steam's gaming-mode UI through its CEF debugger,
and the image has no Steam gaming mode, so the plugins have nothing to attach to and CSS_Loader
fails its check.

Decision: the image does not ship or support Decky. Done on the Ally 2026-12-16: the unit
was disabled and its file removed (`systemctl disable --now plugin_loader.service`, then remove
`/etc/systemd/system/plugin_loader.service` and `daemon-reload`). `~/homebrew` is the player's data
and stays where it is. The image does not remove third-party units from a kept `/etc` by itself.

The Ally's hostname `bazzite` is not a leftover. It was set on purpose
(`docs/issues/hostname-fedora-after-switch.md`) and stays until the player names the machine.

After the removal, `plugin_loader.service` is inactive, no PluginLoader process runs, and the journal
no longer shows the CSS_Loader check.
