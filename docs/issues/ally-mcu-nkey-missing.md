---
id: 8
title: The Ally's N-KEY device is missing on the image, so hid_asus_ally never binds
status: investigating
created: 2026-12-15
updated: 2026-12-15
---

# The Ally's N-KEY device is missing on the image, so hid_asus_ally never binds

Seen 2026-12-15 on the Ally's boot of the image with OGC's kernel (7.3.8-ogc4.1): `hid_asus_ally`
is in the kernel but not loaded, and the Ally's lights (`ally:rgb:joystick_rings`) are absent.
Expected: the pad's N-KEY device, `hid_asus_ally` bound to it, paddles and lights as on Bazzite.

The Ally's MCU shows two USB devices on Bazzite (InputPlumber's `50-rog_ally.yaml` reads both): the
pad as `045e:028e` "Microsoft X-Box 360 pad" and the N-KEY device `0b05:1abe`, which carries the
extra buttons and the configuration interface `hid_asus_ally` binds to. On the image only
`045e:028e` enumerates (port 1-2, `xpad`); `0b05:1abe` is on no bus and the kernel logs no USB
error. The gyro is a separate device and is present (`iio:device0`, `bmi323-imu`). Bazzite does not
force-load `hid_asus_ally`, so it loaded there by the device's modalias. The image's 2026-12-11 boot
(Fedora's kernel) also had the pad as an Xbox pad only.

Lead, not yet proven: OGC's `asus-wmi` powers the MCU's USB back on at boot
(`\_SB.PCI0.SBRG.EC0.CSEE` with `0xB8`, "especially important for the Ally 1 after a reboot") only
under `dmi_match(DMI_BOARD_NAME, "RC71")`, an exact match this Ally (`RC71L`) never meets; it also
powers it off in PM prepare and on only on s2idle restore. Both boots of the image followed a warm
reboot from Bazzite. Next: one s2idle cycle with an RTC wake on the idle Ally (prepare sends `0xB7`,
restore `0xB8`) to see whether the N-KEY device comes back.
