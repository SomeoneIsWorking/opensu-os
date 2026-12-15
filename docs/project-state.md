# State

Current focus: G006 for G001, the image's own kernel with the Ally's pad driver (`hid_asus_ally`, paddles, gyro, lights) and the performance patches before it is booted there again; the Fedora half of the checks passes (2026-12-15), the Ally's boot waits for the player's go. The first boot (2026-12-11) was rolled back to Bazzite at the player's word, the driver being missing.

| Capability | State | Evidence |
| --- | --- | --- |
| Image builds from Fedora Kinoite 45, pinned by digest | partial | built locally on Fedora (2026-12-08, `bootc container lint` passes); switched to on the Ally through `pkexec bootc switch` (2026-12-11), Bazzite kept as rollback; booted 2026-12-11 (kernel 7.3.8-300.fc45, KDE Wayland session, openSU's libraries all resolve, the pad an Xbox pad); one failed unit, `docs/issues/remount-fs-fails-on-composefs.md` (fixed; none failed on the 2026-12-15 boot); rolled back to Bazzite the same day, since it lacks the Ally's pad driver, and deleted from the Ally's boot at the player's word (`docs/issues/greenboot-undoes-rollback.md`) |
| xone fork modules for the image's kernel, dongle firmware | partial | the fork now on the maintained xone (`master`, fdba5e5), built against the image's kernel 7.3.8-ogc4.1.opensu1 with the four `xone_dongle_<product>.bin` firmwares, its udev rule and pairing shortcut (image of 2026-12-15, not yet booted); on the PC the same fork's controller connects and powers off without root; `xpad` stays; modules unsigned, so Secure Boot must be off, as it is on the Ally |
| Libraries openSU's Ally build links (RPM Fusion FFmpeg and x264, Mesa freeworld VA-API, Gamescope's wlroots, liftoff, seat, xcb-errors, LuaJIT) | partial | in the image, not run |
| Tuned kernel with the Ally's and CachyOS's patches (G006) | partial | OGC's kernel (Bazzite's), built by the image from OGC's spec and config with the fork's RC71L fix as 7.3.8-ogc4.1.opensu1 (2026-12-15, not yet booted); OGC's own 7.3.8-ogc4.1 booted on the Ally 2026-12-15 with `scx_lavd --autopilot` running through `scx_loader` and no failed units (`docs/plans/kernel.md`); CachyOS comparison not measured (step 3) |
| The Ally's own pad, paddles, gyro and lights | partial | with OGC's kernel the pad, the gyro's `bmi323-imu` and, once the MCU is powered, the N-KEY device with `hid_asus_ally` (lights, gamepad attributes; 2026-12-15 18:46 boot); openSU sets the ring lights as the user once the image's udev rule is in (`docs/issues/user-device-access-missing.md`, shown with the rule by hand, ships in the next image); a boot that finds the MCU off keeps it off until a sleep and wake, as on Bazzite, since the kernel's boot-time power-on misses `RC71L`: `docs/issues/ally-mcu-nkey-missing.md` |
| The Ally's kept Bazzite home on the image | partial | the session starts with the home as Bazzite left it; at the player's word (2026-12-15) Kinto was removed from it (its autostarts, `~/.config/kinto`, `xkeysnail.service` and its `graphical.target.wants` link) and the screen no longer locks (`kscreenlockerrc` `Autolock=false`, `LockOnResume=false`), polkit, pkexec and sudo keeping the password and the fingerprint; `~/.config/autostart/ublue-firstboot.desktop` links to a Bazzite file that neither the image nor Bazzite's own deployment has, so it starts nothing; the on-screen keyboard overflows (`docs/issues/lock-screen-keyboard-overflows.md`) |
| The Ally's speaker correction, one output | partial | the image's filter, WirePlumber rule and route-following script, enabled on `RC71L` only, shown in a container of the image with a stand-in card sink: one visible sink, corrected 0.33 vs dry 0.30 on a 440 Hz tone, no click across the switch (2026-12-16); not yet on the Ally: `docs/issues/ally-speakers-uncorrected.md` |
| The Ally's power limits (TDP) | missing | `docs/issues/power-limits-missing.md` |
| openSU's session at sign-in | missing | openSU installs its session entry itself (Power › Install session mode) |
| Pairing and disconnect from openSU (G002) | missing | |
| Desktop-mode system app (G003) | missing | |
| openSU updater apart from the image (G004) | missing | |
| Installer ISO (G005) | missing | |
| Module signing with our own key for Secure Boot | missing | |

Baseline: the Ally on Bazzite (`bazzite-deck:stable` 45.20261205), kept as the rollback entry.
