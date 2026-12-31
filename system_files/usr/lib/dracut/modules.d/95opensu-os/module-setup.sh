#!/usr/bin/bash
# What the start needs of openSU OS before the disk is mounted.

check() {
    return 0
}

depends() {
    echo systemd bash
}

install() {
    inst /usr/lib/systemd/system-generators/opensu-os-slow-clock
    # The way in (plan 37).
    inst /usr/bin/busybox
    inst /usr/libexec/opensu-os/way-in
    inst_simple /usr/lib/opensu-os/way-in.tar
    inst_simple "$systemdsystemunitdir/opensu-os-way-in.service"
    inst_simple "$systemdsystemunitdir/opensu-os-start-menu.service"
    $SYSTEMCTL -q --root "$initdir" add-wants initrd.target opensu-os-way-in.service opensu-os-start-menu.service
}
