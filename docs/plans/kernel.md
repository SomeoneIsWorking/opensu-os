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
