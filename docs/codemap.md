# Code map

| Path | Owns |
| --- | --- |
| `Containerfile` | The image: base pin, the xone build stage, the dongle firmware stage, RPM Fusion and the packages Painted Wall links, distrobox (the Ally builds Painted Wall in one), the xone modules' install and `bootc container lint` |
| `system_files/` | Files copied over `/`: `usr/lib/modprobe.d/xone.conf` (the dongle away from mt76), `usr/lib/udev/rules.d/99-xone-pairing.rules` (the `input` group may start pairing) |
| `vendor/xone` | The player's xone fork (soft pairing) |
| `tools/image.py` | `build` (podman build into local storage) and `send` (OCI archive to a machine over rsync, then the `bootc switch` to run there) |
