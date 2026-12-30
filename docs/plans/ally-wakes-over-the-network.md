---
id: 35
title: The Ally asleep wakes over the network
status: dropped
created: 2026-12-30
updated: 2026-12-30
---

# The Ally asleep wakes over the network

Asked 2026-12-30 (through the coordinator): waking the sleeping Ally from another machine should
work, and does not. Five magic packets sent to its Wi-Fi address that day woke nothing. No urgency.

It is for the player's use. Agents and tools never wake the Ally by themselves after its power
button was pressed, unless the player says so.

## What is known

- Nothing in the image or its records turns it on, so the packets had nothing to wake.
- Its Wi-Fi is a MediaTek MT7922 (`mt7921e`), its only network, and it sleeps with s2idle.
- Mainline's `mt7921e` registers WoWLAN support for every card (`mt792x_core.c`,
  `mt76_connac_wowlan_support`) and hands the wake-up to the PCI device (`mt792x_set_wakeup`). Read in
  the source only. Whether the card may wake this machine from s2idle (its PCI wake-up and its root
  port's) is for the Ally itself to show.
- Read on the Ally on 2026-12-30 (step 1, kernel 7.3.8-ogc4.1.opensu5): `iw phy` lists waking on a
  magic packet, and it is off (`WoWLAN is disabled`). The card (0000:06:00.0) and its root port
  (0000:00:02.2) both have a wake-up switch, so both can signal one, and both are `disabled`. The
  connection's `wake-on-wlan` is NetworkManager's default, and nothing sets that default. Only s2idle is
  offered. Wi-Fi power saving is off. Nothing there rules it out; only a sleep shows whether it works.
- The Ally joins with a made-up address, the same for each network name (Fedora's
  `22-wifi-mac-addr.conf`, `stable-ssid`), not the card's own. A magic packet has to name the address in
  use on that network.
- Others report the MT7921 family waking only some of the time, and Wi-Fi lost after a sleep. One wake
  is no proof that it is reliable.

## Steps

1. Done 2026-12-30. With the Ally awake, read only: `iw phy` (its WoWLAN section), `iw phy phy0 wowlan show`,
   `power/wakeup` of the card and its root port, the connection's `802-11-wireless.wake-on-wlan`, and
   `/sys/power/mem_sleep`.
2. Was in the image's files on 2026-12-30 (`50-opensu-os-wake.conf`), never built or booted, and taken out after step 4. Magic packet only, set as NetworkManager's default for Wi-Fi in the image
   (`usr/lib/NetworkManager/conf.d`), so it holds for each connection and after a reboot.
3. Wi-Fi power saving, which openSU drops during remote play, is checked with it.
4. Done 2026-12-30, see Result.
5. The battery used in a night asleep, with it on and without.

## Result (2026-12-30)

It does not work. The Ally slept twice for about 145 s, magic packet waking on (`iw`: "wake up on magic packet") and the
card's wake-up switch enabled, and got a packet every second or two from the PC on the same network, 47 and 46 in all.
Both times only the alarm woke it.

- First as the image would have set it, the root port 0000:00:02.2 `disabled`. Then with that `enabled` as well, and the
  packet sent to the Ally's own address besides broadcast.
- Each wake came from the alarm, Wi-Fi was back at once, and nothing in the kernel log names the card.
- Not looked into: whether the card stays joined to the network while asleep, or signals and the machine ignores it. The
  ACPI tables list no wake-up line for the card's port, which speaks for the second.

Everything set for the test was undone on the Ally.

What would work instead, none of it asked for yet:

- On the charger or in the dock, screen off without sleeping, so other devices reach it at any time.
- Its power button, or a controller that can wake it over USB.
- Short wakes by its own alarm to look for a request: an answer comes only at the next one, and it costs battery.
