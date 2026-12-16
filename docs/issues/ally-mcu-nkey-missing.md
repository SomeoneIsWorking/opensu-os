---
id: 8
title: The Ally's N-KEY device is missing on the image, so hid_asus_ally never binds
status: resolved
created: 2026-12-15
updated: 2026-12-16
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

Cause, shown 2026-12-15: `drivers/platform/x86/asus-wmi.c:asus_wmi_add` powers the MCU's USB on at
boot (`\_SB.PCI0.SBRG.EC0.CSEE` with `0xB8`, "especially important for the Ally 1 after a
reboot") only under `dmi_match(DMI_BOARD_NAME, "RC71")`, an exact string compare that this Ally's
board name `RC71L` never meets; OGC's kernel and mainline carry the same line. Shown on the Ally:
one s2idle cycle with an RTC wake (`rtcwake -m freeze -s 20`), whose restore sends the same `0xB8`,
brought the N-KEY device up on 1-3, `hid_asus_ally` bound to it ("Created Ally RGB LED controls",
"Created Ally gamepad attributes") and `ally:rgb:joystick_rings` appeared. It also logged "The MCU
firmware version must be 319 or greater to avoid issues with suspend".

Why Bazzite had the pad, read on the Ally 2026-12-15 from its kept deployment (`c0979124`): it
does nothing the image lacks. Its kargs (`quiet rhgb`, `amdgpu.ppfeaturemask`,
`bluetooth.disable_ertm=1`, the last two kept in the image's boot entry too) and modprobe files have
no Ally option; InputPlumber's Ally udev rules (`99-inputplumber-device-setup.rules`) are commented
out; no unit or script touches `CSEE` or `mcu_powersave`; `bazzite-hardware-setup` only drops
`amd_iommu=off` on the Ally. Its kernel (7.3.6-ogc4.1) has the same gate. What carries the MCU's
USB power is the MCU itself: on the image's boot of 2026-12-15 18:46, a warm reboot from a session
where the resume had powered it, `0b05:1abe` enumerated at 1.17 s, before `asus_wmi` loaded at
10.5 s, and `hid_asus_ally` bound with no help. Only the suspend path switches it:
`asus_hotk_prepare` sends `0xB7` (off) and the s2idle restore `0xB8` (on), both gated on the
`asus_rog_ally_device` table, which does match `RC71L`. So on Bazzite as on the image the pad is
up after any sleep and wake, which the Ally goes through daily, and stays up through warm reboots;
a boot that finds it off (as the switch's boot did, from Bazzite) keeps it off until the next
sleep, because the boot-time `0xB8` never runs on `RC71L`. Not shown: what left it off before the
switch; Bazzite's journal from before 2026-12-15 16:54 has been rotated away.

Proper fix: the kernel's gate matching `RC71L` (the Ally 1's only board name), in asus-wmi. The
image boots OGC's prebuilt kernel, so this needs either the patch sent to OGC and upstream (the
player's call: no upstream contact without asking) or the image's own kernel build
(`docs/plans/kernel.md` step 3). No stopgap in the image: calling the ACPI method from userspace
needs a module the kernel does not ship, and an s2idle cycle at boot
would be a workaround for the gate, not a fix.

Decided 2026-12-15 (Fedora), the player: both. The RC71L patch goes to OGC's kernel and to mainline,
and the image carries it in a kernel of its own until it lands there. The fix is in the image's own kernel build (`docs/plans/kernel.md`): the
player's fork `SomeoneIsWorking/linux` carries it on `v7.3.8-ogc4` (`a4d1014`, branch `opensu-7.3.8-ogc4`) and on
OGC's `features/asus` for a pull request to OGC (`d20d650`, branch `asus-ally-rc71l-mcu-power`), opened 2026-12-16 after the
Ally showed it: OpenGamingCollective/linux#149. The mainline send stays with the player. The mainline patch for platform-driver-x86 is prepared, not sent (`env-assets/kernel-upstream/`,
`checkpatch` clean but for the `Fixes:` id it cannot look up without history; maintainers from `get_maintainer.pl`).
The built kernel (`7.3.8-ogc4.1.opensu1.fc45`) has `RC71L` in `asus_wmi_add`'s gate and no bare `RC71` left in
`asus-wmi.ko`. To show on the Ally: the controller's power cut as it was found (an s2idle's prepare sends `0xB7`), a cold boot of
the patched image, and the N-KEY device with `hid_asus_ally` bound at boot.

Shown on the Ally 2026-12-16:
- A `pm_test=devices` freeze ran the prepare step: `usb 1-3` (`0b05:1abe`) disconnected and
  `asus_rog_ally` removed its RGB interface, so the MCU was off.
- The Ally was powered off, then booted the image of digest `7bed09ae` (kernel
  `7.3.8-ogc4.1.opensu1.fc45`).
- At boot the N-KEY device `0b05:1abe` is present, `asus_rog_ally` is bound, and
  `ally:rgb:joystick_rings` exists.

Firmware: the MCU reports below 319 (`ally-mcu-firmware-old.md`, issue 22); the cold boot is retested after its update.
