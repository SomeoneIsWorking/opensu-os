---
id: 22
title: The Ally's MCU firmware reports below 319, which the kernel warns breaks suspend
status: open
created: 2026-12-16
updated: 2026-12-16
---

# The Ally's MCU firmware reports below 319, which the kernel warns breaks suspend

Asked 2026-12-16 (Fedora, through the coordinator): update the Ally's firmware if it can be done
safely, then retest the cold boot of issue 8 (`ally-mcu-nkey-missing.md`). The maintainer review of
OpenGamingCollective/linux#149 (the `RC71L` MCU power-on) said the MCU needs updating first.

Seen on the Ally 2026-12-16 (BIOS `RC71L.342`, dated 2025-02-11, kernel `7.3.8-ogc4.1.opensu1`):
every boot `asus_rog_ally` logs "The MCU firmware version must be 319 or greater to avoid issues
with suspend", and the N-KEY device's `mcu_version` attribute reads `0`.

Found 2026-12-16:

- The MCU runs `318`: fwupd 2.1.10 on the Ally reads both microcontrollers (`PART_RC71LS`, `PART_RC71LM`)
  as 318, below the driver's `ROG_ALLY_MIN_MCU` 319. `mcu_version` reading `0` is the driver, not the
  firmware: `hid-asus.c:validate_mcu_fw_version` reads and compares the version but stores it nowhere, and
  `hid-asus-ally.c` never assigns `drvdata.mcu_version` (OGC `v7.3.8-ogc4`).
- ASUS's RC71L page (support API, 2026-12-16): BIOS `343` (2026-10-14, "New function of Audio") as
  `RC71LAS343.zip` for EZ Flash (sha256 `9C39E768…28F30EE`, an AMI Aptio signed capsule, GUID `4a3ca68b`)
  and as a Windows installer (`ASUS_RC71L_343_BIOS_Update.exe`, `A9C5FCFD…90328CED`, an Inno Setup 6.1
  firmware-driver package). The MCU firmware is not in the BIOS: it ships as "ROG MCU Firmware Update
  tool" `V321` (2026-10-19, `ROGMCUFWupdate_V321_18139_1.zip`, `371A99EC…CA546404`), a Windows 11
  program (`ROGMCUFWUpdateTool_RC71_OneKey_v321.exe`). All three were downloaded from `dlcdnets.asus.com`
  and match ASUS's published sha256.
- No safe Linux path for the MCU: LVFS offers no firmware for the Ally (`fwupdmgr get-updates`: none),
  the MCUs are not Updatable in fwupd 2.1.10, and firmware writing in fwupd's `asus-hid` plugin exists
  only on fwupd's main branch for its unreleased `2027.0`. ASUS's tool is Windows only.
- The BIOS has a Linux path in principle (the ESRT entry `b89ff2c6`, version 834 = 342, took a capsule
  before, last attempt successful), but LVFS has no 343 and the matching capsule sits inside the
  Windows installer, which released tools cannot unpack. EZ Flash needs hands at the device. The BIOS
  update does not carry the MCU fix.
- What the update changes for the kernel: below 319 `validate_mcu_fw_version` leaves asus-wmi's MCU
  hack on, whose suspend prepare sends `0xB7` and cuts the MCU's USB power (issue 8). From 319 it turns
  the hack off and sets `mcu_powersave`; since `hid_asus_ally` binds about 9 s before `asus_wmi` loads,
  `asus_wmi_add` then finds the hack already decided and skips the boot block that holds the `RC71L`
  power-on of OpenGamingCollective/linux#149. So after the update the patch is expected to be unneeded;
  not shown on the device yet.

Next, the user's decision: ASUS's MCU tool needs Windows 11 running on the Ally, and the Ally has no
Windows install. Ways to get there, each with its risk:

1. Windows 11 on an external USB-C SSD, booted once from the boot menu (Volume Down + Power, then the
   boot device), the Ally on its charger: run `ROGMCUFWUpdateTool_RC71_OneKey_v321.exe` from ASUS's zip
   and let it restart the MCU. The image's disk is not touched. Risk: losing power or killing the tool
   mid-flash can leave the MCU without working firmware: the pad, buttons and power button stop answering.
   The MCU has an ITE recovery bootloader that fwupd's updater leaves in place; whether ASUS's tool can
   recover from it is not documented.
2. Wait for fwupd `2027.0` and an ASUS upload to LVFS; then `fwupdmgr update` on the image. No date.
3. Not taken: ASUS's tool under Wine (it drives the MCU's bootloader through HID), an unreleased fwupd,
   or a payload pulled out of ASUS's executable.

BIOS `343` is optional for this (the MCU notes ask for the latest BIOS only for the Xbox button
layout); if wanted, EZ Flash: `RC71LAS.343` from `RC71LAS343.zip` on a FAT32 USB stick, the BIOS's
Advanced Mode, ASUS EZ Flash, the file, on the charger.

After the MCU update: the warning gone, fwupd reading 321, a cold boot of the image with the pad,
N-KEY device and stick lights, which on 321 no longer depends on the `RC71L` line.

Asked 2026-12-16 (Fedora, through the coordinator): set up the fwupd that can write the MCU (fwupd main's
`asus-hid`, built at a pinned commit, run as `fwupdtool` on the Ally without replacing the system fwupd), take
the V321 image from ASUS's package as data, and flash only past a gate: fwupdtool sees both MCUs at 318,
the image parses and its region and version 321 check out, the Ally on AC and idle.

Gate failed 2026-12-16, nothing written:

- Payload: ASUS's V321 zip (sha256 matches) holds a 7-Zip self-extractor whose `ROGMCUFWUpdateTool/fw/`
  has one image per microcontroller, `FGA80100.RC71LM.321.bin` and `FGA80100.RC71LS.321.bin` (0x1E000
  bytes each; `info.ini` names the M image `MAINBIN`), unpacked with 7-Zip as data. Each carries the
  description fwupd reads at 0x2010 (`FGA80100`, `RC71LM`/`RC71LS`, `321`).
- fwupd main at `585094d5` (asus-hid writing from `7a76b7d9`, 2026-07-29) takes one image for the whole
  part, up to `FirmwareSizeMax` 0x40000, whose last 0x400 bytes are a trailer naming the region to write.
  ASUS's images have no trailer (all 0xFF), so `fu_asus_hid_firmware_parse` refuses them ("trailer region
  0xffffffff..0xffffffff is not within the image"), and nothing says where in the flash each image goes.
  Making them fit would mean inventing the flash layout, which is the failure the gate is for.
- fwupd was not built: without a payload it accepts there is nothing for it to write.

Open: the fwupd-format image comes from ASUS through LVFS (none published for the Ally), or the flash
layout from a source that documents it; otherwise ASUS's tool on Windows (above).

Decided 2026-12-16 (Fedora, through the coordinator), the user: learn the flash layout, reverse
engineering ASUS's V321 tool if nothing documents it, and flash through fwupd only once the layout is
proven without writing: the device's current flash, read through the plugin, holds ASUS's 318 images byte
for byte at the deduced offsets, and the combined 321 image parses and differs from that dump only in
the expected regions, the recovery bootloader untouched.

The layout, 2026-12-16, nothing written and the Ally untouched:

- Documented: fwupd issue 10746 and pull request 10750 (merged 2026-12-09) wrote and validated the
  write path on an Ally X (`RC73XA`, one MCU, a full-chip vendor image with trailer); the author states
  the two-MCU Ally (`0B05:1ABE`, bootloader `048D:89DB`) is untouched and unverified.
- ASUS's V321 tool, read as data (the .NET `ROGMCUFWUpdateTool.exe` with ilspycmd, `OEM_Library.dll` in
  Ghidra, project and output in gitignored `env-assets/`): two passes, each `OEM_MainUpdateTask(file)`.
  Pass 1 takes the `S` image (`FindFileforForceUpdate("Second")`, product name + `S`), enters the
  bootloader with the `0x9332E0` loop (`FUN_180001c30`) and opens `048D:89DB`. Pass 2 takes the `M`
  image (`MAINBIN`), switches with `0x5A 0xD2` (`OEM_MainSwitchToRom`, `FUN_180001a50`) and opens
  `048D:89DC` (`OEM_GetITEDevice(361)` sets that PID, `FUN_180004d90`). Each chip has its own flash.
- Per chip (`FUN_180005040` reads the file's first 0x1B000 bytes; `FUN_180002180`, thread
  `FUN_180002ac0`): flash offset = file offset. It compares the chip's blocks 0..7 (0x0..0x1FFF) with
  the image; if equal it erases 100 blocks from 0x2000 and writes blocks 8..107 (0x2000..0x1AFFF),
  else it erases and writes from 0, boot area included; then reads 0..0x1AFFF back. The rest of the
  file, from 0x1B000 (a descriptor `FGA80100.RC71LM.321` / `ITE8237` to 0x1C0FF, then 0xFF), is never
  written. The images share one boot area.
- So fwupd's merged plugin reaches only the second chip: its detach is pass 1's `0x9332E0` loop to
  `89DB`, and it has no `0xD2` switch or `89DC` path for `0B05:1ABE`, so the main chip (the M image)
  cannot be written by it. Its write matches ASUS's for the second chip with a trailer declaring
  0x2000..0x1AFFF, and only if that chip's boot area already equals the image's (ASUS rewrites it when
  not; fwupd never would).

Stopped before step 3 (no detach, no dump): flashing the second chip alone leaves the main chip on 318,
which ASUS's tool never does. Writing both through fwupd needs the main-chip path added to the
`asus-hid` plugin (the `0xD2` switch, the `89DC` bootloader, the M image at its own offsets) and proven
on this Ally, which is new code on the path that can brick the pad; the user's decision.

Decided 2026-12-16 (Fedora, through the coordinator), the user: add the main-chip path to `asus-hid` and
flash the Ally (option 2 above). The gates: the plugin built at a pinned fwupd main outside the system
install, doing what ASUS's tool does (`0x5A 0xD2`, `048D:89DC`, file offset = flash offset over
0x2000..0x1AFFF, the boot area rewritten only when it differs, 0..0x1AFFF read back after each write, S
before M); both chips dumped read-only through their bootloaders first and the layout proven against
ASUS's 318 images if any official package has them, else against the dumps' 0x2010 descriptors and the
321 images' shared boot area, with that proof's strength reported before any write; the Ally on AC and
idle, the dumps kept in `env-assets/` as the rollback; recovery from the bootloader on a failure, never a
power-off; afterwards the 319 warning gone, both chips at 321, and a reboot bringing back the pad, N-KEY,
lights and power button, then whether OpenGamingCollective/linux#149 is still needed.

Decided 2026-12-16 (Fedora, through the coordinator), the user: once the two-chip flash is proven on the
Ally, the change goes to fwupd as a pull request, drafted here and shown to the user before it is opened.
Until upstream fwupd has it, the fork's fwupd is not shipped in the image.

Flashed 2026-12-16 on the Ally, through the fork `SomeoneIsWorking/fwupd` branch `ally-two-mcu` at
`2d618cb63` (fwupd main `585094d5` plus the main-chip path; a standalone `fwupdtool` built with Clang,
run from `~/agents/opensu-os/fwupd-ally` with the system fwupd masked for the run):
- Gate 1: the fork parses all four ASUS images (318 and 321, M and S) as one payload 0..0x1AFFF; its
  write checks the chip's 0x2010 descriptor names the image's part, refuses a boot area that differs,
  erases from 0x2000, checks each block's `d0` sum before the commit and reads 0..0x1AFFF back.
- Gate 2: S went to `048D:89DB` through the runtime detach, M to `048D:89DC` through `0x5A 0xD2` (on its
  own USB port; the N-KEY stays up). Both dumps match ASUS's sha-verified V318 `RC71LS`/`RC71LM` images
  byte for byte over 0..0x1AFFF, boot area included; the chips' 0x1B000 descriptors still read `…308`,
  never written by ASUS's tool. The S flash is 128 KB (reads above 0x20000 mirror it).
- Gate 3: on AC, no game running; the dumps are the rollback in `env-assets/mcu-dumps/`.
- Gate 4: S 321 then M 321 written and read back equal, about 58 s each. Both chips and the N-KEY report
  321; the kernel's 319 warning is gone on the N-KEY's next enumeration, and the pad came back.
- Fork gap for the pull request: after M's reset the main chip returns as the XInput pad, not as an
  N-KEY, so `fwupdtool` waits for a replug that never matches and exits 3 after a finished write.
- Gate 5, after a normal reboot (warm): no "319 or greater" warning and no "check failed get report" from
  `asus_rog_ally`; the N-KEY device, `ASUS ROG Ally Config`, the Xbox pad and the openSU pad are up;
  `fwupdtool` reads 321 on all three; `ally:rgb:joystick_rings` takes a colour write without error.
  The N-KEY's `mcu_version` attribute still reads `0`. Not shown: the rings glowing and the N-KEY
  buttons and power button pressed (each needs a person at the Ally), and whether
  OpenGamingCollective/linux#149 is still needed: that is the boot-time `0xB8` power-on gate in
  asus-wmi, which the firmware does not touch, and testing it needs an unpatched kernel booted cold
  with the MCU's USB off, which needs the user's go.

Decided 2026-12-16 (Fedora, through the coordinator), the user: the fwupd pull request is opened without
their review, after the fork gap is fixed with proper counterpart matching, not a skipped wait.
- fwupd's policy, read 2026-12-16: `CONTRIBUTING.md` says nothing on AI or LLM contributions, and the
  repository carries an `AGENTS.md` written for coding agents, so an assisted pull request is allowed
  and no disclosure is asked for.
- The gap's shape: M's bootloader `048D:89DC` sits on USB port 1-2, where M runs as the XInput pad
  (`045E:028E`, `xpad`, no hidraw), while the N-KEY on 1-3 never leaves. fwupd's replug model is a device
  removed and re-added that matches by GUID, so the device that returns after M's reset is the pad.
  The fix: `asus-hid` claims that pad as a USB device only where a HwId quirk flag marks an RC71L (an
  Xbox 360 pad ID is shared by every such pad), gives it `REPLUG_MATCH_GUID` and the `89DC` counterpart,
  makes it M's update target with the N-KEY as its proxy (version through `MAIN_FW_VERSION`, detach through
  `0xD2`), and drops M as an N-KEY child on that part so M is represented once. Proof on the Ally: a
  detach to `89DC` and an attach back with no write, the wait ending on the pad, and the plugin's
  emulation test updated.
