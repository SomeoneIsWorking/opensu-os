# Code map

| Path | Owns |
| --- | --- |
| `Containerfile` | The image: base pin, the xone build stage, the dongle firmware stage, RPM Fusion and the packages openSU links, distrobox (the Ally builds openSU in one), the xone modules' install and `bootc container lint` |
| `system_files/` | Files copied over `/`: `usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/opensu-os-home-from-another-system.js` (once per user: a home whose look-and-feel package the image lacks gets the image's launcher icon and loses pins of apps not installed), `usr/lib/modprobe.d/xone.conf` (the dongle away from mt76), `usr/lib/udev/rules.d/99-xone-pairing.rules` (the `input` group may start pairing) |
| `vendor/xone` | The player's xone fork (soft pairing) |
| `tools/image.py` | `build` (podman build into local storage) and `send` (OCI archive to a machine over rsync, then the `bootc switch` to run there) |
