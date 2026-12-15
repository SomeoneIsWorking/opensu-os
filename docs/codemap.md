# Code map

| Path | Owns |
| --- | --- |
| `Containerfile` | The image: base pin, the kernel pin (OGC's kernel from Universal Blue's akmods image, replacing Fedora's; its initramfs), the xone build stage against it, the dongle firmware stage, `scx-scheds`/`scx-tools` from Terra with `scx_loader` enabled, RPM Fusion and the packages openSU links, distrobox (the Ally builds openSU in one), the xone modules' install and `bootc container lint` |
| `system_files/` | Files copied over `/`: `usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/opensu-os-home-from-another-system.js` (once per user: a home whose look-and-feel package the image lacks gets the image's launcher icon and loses pins of apps not installed), `etc/scx_loader.toml` (`scx_lavd` at boot), `usr/lib/systemd/system/opensu-os-fstab-drop-root.service` with `usr/libexec/opensu-os/fstab-drop-root` (comments out the `/` line of an `/etc/fstab` kept from another install, before `systemd-remount-fs`), `usr/lib/systemd/system/opensu-os-login-carryover.service` with `usr/libexec/opensu-os/login-carryover` (a machine with a user skips plasma-setup's wizard; a kept SDDM autologin carries over to plasmalogin), `usr/lib/modprobe.d/xone.conf` (the dongle away from mt76), `usr/lib/udev/rules.d/99-xone-pairing.rules` (the `input` group may start pairing) |
| `keys/` | Public keys the build checks against: `ublue-os.pub` (the akmods image's cosign key), `RPM-GPG-KEY-terra45` (Terra's packages) |
| `vendor/xone` | The player's xone fork (soft pairing) |
| `tools/image.py` | `build` (the kernel image's signature checked and copied into podman's storage through skopeo, then podman build into local storage) and `send` (OCI archive to a machine over rsync, then the `bootc switch` to run there) |
