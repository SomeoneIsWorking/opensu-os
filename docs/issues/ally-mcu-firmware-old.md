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
