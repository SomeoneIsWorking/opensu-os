---
id: 4
title: The image's own kernel (G006)
status: in-progress
created: 2026-12-11
---

# The image's own kernel (G006)

The player, 2026-12-11 (Fedora): wants the best of both, the Ally support Bazzite has and the
performance CachyOS has, and left the choice to the agent: OGC's kernel with a gaming scheduler
first, our own CachyOS build only if that measures short.

## What exists (checked 2026-12-11)

| Kernel | Ally driver and handheld fixes | CachyOS speed patches (BORE) | Prebuilt for Fedora |
| --- | --- | --- | --- |
| OGC, what Bazzite runs (`OpenGamingCollective/linux`, v7.3.8-ogc2) | yes, `drivers/hid/hid-asus-ally.c` | no; `CONFIG_SCHED_CLASS_EXT=y` | yes, signed RPMs as OCI images (`ghcr.io/opengamingcollective/kernel-packages-fedora`) |
| CachyOS's Fedora build (`CachyOS/copr-linux-cachyos`, COPR `bieszczaders/kernel-cachyos`) | no, its spec applies only `sched/0001-bore-cachy.patch` | yes | yes |
| CachyOS's patches (`CachyOS/kernel-patches` 7.3) | yes, `misc/0001-handheld.patch` carries `hid-asus-ally` | yes | no |

## Steps

1. Replace Fedora's stock kernel in `Containerfile` with OGC's Fedora kernel, pinned by
   version and digest, its signature checked; rebuild the xone fork against it. Ship `scx_lavd`
   (sched_ext, Valve and Igalia's Steam Deck scheduler) and start it at boot.
2. Prove on Fedora: `bootc container lint`, the kernel in `/usr/lib/modules`, `hid_asus_ally` and
   xone modules present. Then on the Ally, after the player's go: `pkexec bootc switch`, paddles,
   gyro and lights in openSU, `scx_lavd` running, no failed units
   (`docs/issues/remount-fs-fails-on-composefs.md`).
3. Measure against Bazzite on the same games in load-independent units (instructions retired and
   frame pacing per the `perf-units` skill). Only if step 1 is behind CachyOS: build our own kernel
   RPM from CachyOS's tree with `0001-bore-cachy.patch` and `0001-handheld.patch` for x86-64-v3,
   built here per release.

The image is not booted on the Ally again until step 2's checks pass.

## Progress

Step 1 (2026-12-15):

- Source: Universal Blue's akmods image, as Bazzite takes it, `ghcr.io/ublue-os/akmods:ogc-45-<kernel>`
  pinned by tag and digest in `Containerfile` (`ARG KERNEL`), now `7.3.8-ogc4.1.fc45`. Its
  `/kernel-rpms` replace Fedora's `kernel`, `kernel-core`, `kernel-modules`, `-modules-core` and
  `-modules-extra` (OGC's `kernel-modules` provides the last two); Fedora's `kernel-tools` stay,
  as on Bazzite. Its kmods (Universal Blue's xone among them) are not used.
- Signature: the RPMs carry no GPG signature; the image carries a sigstore signature by Universal
  Blue's cosign key, the one Bazzite's `/etc/containers/policy.json` trusts. The key is tracked as
  `keys/ublue-os.pub` (identical to the Ally's `/etc/pki/containers/ublue-os.pub`), and
  `tools.image build` copies the pinned digest into podman's storage through `skopeo copy` under a
  policy that rejects anything else, before `podman build`. A wrong key is refused. OGC's own
  `kernel-packages-fedora` artifact was not used, since the akmods image is the one Bazzite boots
  and its signing key is published.
- xone: the fork's stage installs OGC's `kernel-devel` from the same image and builds against it.
- `scx_lavd`: `scx-scheds` and `scx-tools` from Terra, Bazzite's source (Fedora 45 does not ship
  them), installed with Terra's GPG key tracked as `keys/RPM-GPG-KEY-terra45` (identical to the
  Ally's) and no Terra repo left in the image. `scx_loader.service` is wanted from `/usr` and
  `/etc/scx_loader.toml` sets `scx_lavd` in `Auto` mode. Bazzite ships the same packages with
  `scx_loader` disabled.
- Initramfs: rpm-ostree's `kernel-install` hook writes it when the kernel RPMs install.

Step 2, Fedora half (2026-12-15, `localhost/opensu-os:latest` fc4324fcabe8): `bootc container lint`
passes (10 checks); `/usr/lib/modules` holds only `7.3.8-ogc4.1.fc45.x86_64`, with `vmlinuz` and
`initramfs.img` (ostree-prepare-root and composefs in it; btrfs and NVMe are built in);
`modinfo -k` finds `hid_asus_ally` (the Ally's pad IDs `0B05:1ABE` and `0B05:1B4C`) and
`xone_dongle`, `xone_gip`, `xone_wired`, `xone_gip_gamepad`, all with that kernel's vermagic;
`scx_lavd`, `scx_loader`, its `/usr` wants link and `/etc/scx_loader.toml` are in place. The Ally
half waits for the player's go.

Step 2, Ally half (2026-12-15, booted `7c947755` after the switch): kernel `7.3.8-ogc4.1.fc45`;
`scx_loader` running `scx_lavd --autopilot --pinned-slice-us 500`, `/sys/kernel/sched_ext/state`
`enabled`; `systemctl --failed` empty; the gyro's `bmi323-imu` present. Not shown: paddles and
lights, since `hid_asus_ally` has no device to bind (`docs/issues/ally-mcu-nkey-missing.md`); xone
with the dongle's firmware, since no dongle was plugged in.
