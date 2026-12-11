# State

Current focus: G006 for G001, the image's own kernel with the Ally's pad driver (`hid_asus_ally`, paddles, gyro, lights) and the performance patches before it is booted there again. The first boot (2026-12-11) was rolled back to Bazzite at the player's word, the driver being missing.

| Capability | State | Evidence |
| --- | --- | --- |
| Image builds from Fedora Kinoite 45, pinned by digest | partial | built locally on Fedora (2026-12-08, `bootc container lint` passes); switched to on the Ally through `pkexec bootc switch` (2026-12-11), Bazzite kept as rollback; booted 2026-12-11 (kernel 7.3.8-300.fc45, KDE Wayland session, openSU's libraries all resolve, the pad an Xbox pad); one failed unit, `docs/issues/remount-fs-fails-on-composefs.md`; rolled back to Bazzite the same day, since it lacks the Ally's pad driver, and deleted from the Ally's boot at the player's word (`docs/issues/greenboot-undoes-rollback.md`) |
| xone fork modules for the image's kernel, dongle firmware | partial | in the image; `xpad` stays (the Ally's pad needs it under the stock kernel); modules unsigned, so Secure Boot must be off, as it is on the Ally |
| Libraries openSU's Ally build links (RPM Fusion FFmpeg and x264, Mesa freeworld VA-API, Gamescope's wlroots, liftoff, seat, xcb-errors, LuaJIT) | partial | in the image, not run |
| Tuned kernel with the Ally's and CachyOS's patches (G006) | missing | the image runs Fedora's stock kernel; plan in `docs/plans/kernel.md` (OGC kernel with `scx_lavd` first) |
| The Ally's own pad, paddles, gyro and lights | partial | Fedora's kernel has `asus-armoury` and `xpad` but not Bazzite's `hid_asus_ally`: the pad works as an Xbox pad; paddles, gyro and lights are missing |
| openSU's session at sign-in | missing | openSU installs its session entry itself (Power › Install session mode) |
| Pairing and disconnect from openSU (G002) | missing | |
| Desktop-mode system app (G003) | missing | |
| openSU updater apart from the image (G004) | missing | |
| Installer ISO (G005) | missing | |
| Module signing with our own key for Secure Boot | missing | |

Baseline: the Ally on Bazzite (`bazzite-deck:stable` 45.20261205), kept as the rollback entry.
