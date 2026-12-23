---
id: 29
title: The image has no 32-bit libraries, so 32-bit games and Steam's launcher cannot run
status: resolved
created: 2026-12-19
updated: 2026-12-23
---

# The image has no 32-bit libraries, so 32-bit games and Steam's launcher cannot run

The user (2026-12-19, Ally): openSU OS must not cause problems for 32-bit games.

On the Ally (image 18ee7e8d) every Steam game closed within a second of starting: Steam's
`steamrt64/reaper`, which every Steam launch goes through, is a 32-bit program needing
`/lib/ld-linux.so.2`, and the image has no 32-bit glibc (Bazzite carried it). 32-bit native games
(Undertale's Linux build, for one) need 32-bit glibc, Mesa and Vulkan from the host as well.

Fix: the image carries the 32-bit libraries Steam's Fedora package needs, without Steam itself.

The Containerfile installs that x86-32 set (glibc, libstdc++, Mesa GL/EGL/Vulkan, Vulkan loader,
SDL3, audio and the X libraries Steam names); checked to resolve on the base image.

## Resolved 2026-12-23

The Ally's running image (`83369871`, built 2026-12-19) has the set: `/lib/ld-linux.so.2`, Mesa's GL, the Vulkan
loader and SDL3 in `/usr/lib`, each of Mesa's own needs found. Games started through Steam on that image have run
since: Hello Neighbor on 2026-12-22 (openSU issue 416), whose launch goes through the same 32-bit `reaper`.
