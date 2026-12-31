---
id: 37
title: A way into a machine that does not start
status: in-progress
created: 2026-12-31
---

# A way into a machine that does not start

Asked 2026-12-31, after the ROG Ally did not start (issue 38): a machine whose start fails must still be debuggable, over the network
above all. Wi-Fi and ssh come up first and by themselves, as early as the disk allows, need none of the services that can fail, and
nothing kills them for being slow; from the initramfs, so that a damaged system or `/etc` is still reachable. The same day: this must
not happen again, which comes before the rest.

## Order

1. A slow start is a start (issue 38), and the battery is never emptied (issue 39). In the image, and on the Ally once proven in a VM.
2. The way in: network and ssh of their own.
3. The older system after failed starts, the repair start, and the screen that says why.

## The way in

- **Where it lives.** A small system of its own (busybox, `sshd`, `wpa_supplicant`, `journalctl`, the disk tools) in the initramfs,
  unpacked to `/run/opensu-os/way-in` and run there under a changed root. It reads nothing of the installed system's `/etc` and libraries.
- **When it starts.** In the initramfs once the disk is mounted, and again in the system within a second of the switch, where it has no
  dependency on any unit.
- **What it knows.** At each good start the system saves what the way in needs in `/sysroot/opensu-os/way-in` (root only, mode 0700):
  the saved Wi-Fi networks, the machine's ssh host keys, and the keys allowed to sign in. Nothing of it is in the image or in a log.
- **Who may come in.** Exactly those who can today: only where the machine's own `sshd` is switched on, only by key, only keys already
  allowed there. A person who becomes root today without a password is root here; a person who needs their password for it
  becomes root with it; anybody else is not let in.
- **When it leaves.** NetworkManager takes the network over when it starts, and the way in takes it back if NetworkManager dies or
  knows no network. The machine's own `sshd` takes port 22 when the start is good, never before.

## Failed starts

- A start is good once a session has drawn, or on a machine without a screen once the default target is reached.
- The third start in a row that is not good starts the older system, once, and the reason is kept. A person's own choice in the boot
  menu, and a start that was slow but got there, do not count.
- The older system must know the present users: its `/etc` can be from before a change of name.
- The repair start is chosen without a keyboard, by the volume keys or the pad, in a menu of the initramfs, since the firmware's menu
  may see neither. It starts the way in, a screen with the machine's address and what failed, and nothing else.
- The screen says in words and as a QR code which unit failed and how, the processor's clock, battery and charger, and disk errors.
- The journal of failed starts is kept and read from the next good one.

## Remote restarts

An agent restarts a machine remotely only when its way in answers and its clock is not stuck. The guard for that is re-harness's.

## Proof

A VM in which each of these is broken in turn, with an ssh sign-in and the failed start's journal read each time: `systemd-resolved`,
`systemd-oomd`, `systemd-nsresourced`, the login session, NetworkManager, D-Bus, a damaged `/etc`, a system that cannot be switched to,
a crippled clock. Without a network the screen says why.

- 2026-12-31, where it stands (stopped here, on branch `start-debug`, not on `main` and on no device): in the virtual machine the broken
  starts `resolved`, `password`, `journal-flush` and `wifi` were logged into over ssh. `etc` failed, was fixed and has not run again. Not
  run: oomd, nsresourced, dbus, networkmanager, login, sshd, etc-gone, switch-root, nothing, the stuck clock, `older`, `battery` and the
  start menu's pictures. Next: `tools/disk_vm.py proof` for those, then a freshly built image and all of them once more. Nothing goes on
  the Ally before that and the player's yes.
