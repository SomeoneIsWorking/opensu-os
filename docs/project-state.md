# State

Current focus: G006 for G001, the image's own kernel with the Ally's pad driver (`hid_asus_ally`, paddles, gyro, lights) and the performance patches before it is booted there again; the Fedora half of the checks passes (2026-12-15), the Ally's boot waits for the player's go. The first boot (2026-12-11) was rolled back to Bazzite at the player's word, the driver being missing.

| Capability | State | Evidence |
| --- | --- | --- |
| Image builds from Fedora Kinoite 45, pinned by digest | partial | built locally on Fedora (2026-12-08, `bootc container lint` passes); switched to on the Ally through `pkexec bootc switch` (2026-12-11), Bazzite kept as rollback; booted 2026-12-11 (kernel 7.3.8-300.fc45, KDE Wayland session, openSU's libraries all resolve, the pad an Xbox pad); one failed unit, `docs/issues/remount-fs-fails-on-composefs.md` (fixed in the image, not yet booted); rolled back to Bazzite the same day, since it lacks the Ally's pad driver, and deleted from the Ally's boot at the player's word (`docs/issues/greenboot-undoes-rollback.md`) |
| xone fork modules for the image's kernel, dongle firmware | partial | in the image, built against OGC's kernel 7.3.8-ogc4.1 (modinfo, `docs/plans/kernel.md`); `xpad` stays; modules unsigned, so Secure Boot must be off, as it is on the Ally |
| Libraries openSU's Ally build links (RPM Fusion FFmpeg and x264, Mesa freeworld VA-API, Gamescope's wlroots, liftoff, seat, xcb-errors, LuaJIT) | partial | in the image, not run |
| Tuned kernel with the Ally's and CachyOS's patches (G006) | partial | OGC's kernel 7.3.8-ogc4.1 (Bazzite's) replaces Fedora's, signature-checked, with its initramfs, and `scx_lavd` starts through `scx_loader`; checked in the image on Fedora, not booted (`docs/plans/kernel.md` step 2); CachyOS comparison not measured (step 3) |
| The Ally's own pad, paddles, gyro and lights | partial | `hid_asus_ally` is in the image's kernel (modinfo); not yet booted on the Ally, where the last boot of the image (Fedora's kernel) had the pad as an Xbox pad only |
| The Ally's power limits (TDP) | missing | `docs/issues/power-limits-missing.md` |
| openSU's session at sign-in | missing | openSU installs its session entry itself (Power › Install session mode) |
| Pairing and disconnect from openSU (G002) | missing | |
| Desktop-mode system app (G003) | missing | |
| openSU updater apart from the image (G004) | missing | |
| Installer ISO (G005) | missing | |
| Module signing with our own key for Secure Boot | missing | |

Baseline: the Ally on Bazzite (`bazzite-deck:stable` 45.20261205), kept as the rollback entry.
