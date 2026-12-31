"""An installed openSU OS in a hidden VM, with a network card reached over ssh, to break and start again.

    python -m tools.disk_vm install          installs the built image on scratch/disk-vm/base.qcow2
    python -m tools.disk_vm patch            puts the working tree's own files on that disk, without a new image
    python -m tools.disk_vm older            the newest system cannot start: three failed starts, then the older one
    python -m tools.disk_vm battery MODULE   a battery (the kernel's test_power.ko) runs down: does the machine turn off
    python -m tools.disk_vm journal DISK [ARGUMENT ...]   the journal on a disk nobody gets into
    python -m tools.disk_vm proof [CASE ...] breaks the system in each way, starts it and signs in to the way in

install  boots the image once from a read-only disk and lets bootc install it, with a person `player` (sudo without a
         password, a key made for this) and sshd on. Needs about 25 GB for a while, 12 GB after.
patch    to try a change within a minute; what is reported as proven ran from an installed image.
proof    prints one line for each case. Each works on a throwaway copy of the disk. The serial console of a case is
         scratch/disk-vm/<case>.log, its screen <case>.png.
"""

from __future__ import annotations

import argparse
import atexit
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from tools import vm
from tools.image import IMAGE, ROOT, run

WORK = ROOT / "scratch" / "disk-vm"
KEY = WORK / "key"
TEST_IMAGE = "localhost/opensu-os-disk-vm"
PORT = 7922
# The disk's own script, handed to it by QEMU so that a change of what it does needs no new disk.
PROBE = "#!/usr/bin/bash\nmodprobe qemu_fw_cfg\nexec bash /sys/firmware/qemu_fw_cfg/by_name/opt/install/raw\n"
INSTALL = """
mkdir -p /run/layout && mount /dev/vdb /run/layout
systemctl start var-tmp.mount 2>/dev/null
# The service this runs in may not take bootc's own SELinux domain; this system lasts only for the installation.
export BOOTC_SETENFORCE0_FALLBACK=1
# The partitions a machine has: /boot on an ext4 of its own, which the boot menu can write to.
target=/run/target
printf 'label: gpt\\nsize=1M,type=21686148-6449-6E6F-744E-656564454649\\nsize=600M,type=U\\nsize=1G,type=bc13c2ff-59e6-4262-a352-b275fd6f7172\\ntype=L\\n' |
    sfdisk -q /dev/vdc && udevadm settle &&
    mkfs.vfat /dev/vdc2 && mkfs.ext4 -q /dev/vdc3 && mkfs.btrfs -q /dev/vdc4 &&
    mkdir -p "$target" && mount /dev/vdc4 "$target" && mkdir "$target/boot" && mount /dev/vdc3 "$target/boot" &&
    mkdir "$target/boot/efi" && mount /dev/vdc2 "$target/boot/efi" &&
    bootc install to-filesystem --generic-image --skip-fetch-check --target-imgref oci:/none \\
        --source-imgref oci:/run/layout --karg console=ttyS0 --karg console=tty0 "$target" && echo INSTALLED
sync
systemctl poweroff --force
"""
# Another system reads the disk of a machine nobody gets into. What it prints comes out through a virtio port, a serial one being far slower.
LOOK = """
mkdir -p /run/look && mount /dev/vdb4 /run/look || { dmesg | tail -20; ls -ld /mnt; }
for var in /run/look/ostree/deploy/*/var /run/look/var; do
    for folder in "$var"/log/journal/*; do
        [ -d "$folder" ] && journalctl --no-pager -D "$folder" ARGUMENTS >/dev/virtio-ports/look
    done
done
systemctl poweroff --force
"""
# Each case: what breaks the installed system, run as root in a good start of it.
CASES = {
    "nothing": "true",
    "resolved": "mkdir -p /etc/systemd/system/systemd-resolved.service.d; printf "
                "'[Service]\\nExecStart=\\nExecStart=/usr/bin/sleep infinity\\n' "
                ">/etc/systemd/system/systemd-resolved.service.d/broken.conf",
    "oomd": "mkdir -p /etc/systemd/system/systemd-oomd.service.d; printf "
            "'[Service]\\nExecStart=\\nExecStart=/usr/bin/sleep infinity\\n' "
            ">/etc/systemd/system/systemd-oomd.service.d/broken.conf",
    "nsresourced": "mkdir -p /etc/systemd/system/systemd-nsresourced.service.d; printf "
                   "'[Service]\\nExecStart=\\nExecStart=/usr/bin/sleep infinity\\n' "
                   ">/etc/systemd/system/systemd-nsresourced.service.d/broken.conf",
    "journal-flush": "mkdir -p /etc/systemd/system/systemd-journal-flush.service.d; printf "
                     "'[Service]\\nExecStart=\\nExecStart=/usr/bin/sleep infinity\\nTimeoutSec=infinity\\n' "
                     ">/etc/systemd/system/systemd-journal-flush.service.d/broken.conf",
    "dbus": "ln -sf /dev/null /etc/systemd/system/dbus-broker.service; ln -sf /dev/null /etc/systemd/system/dbus.socket",
    "networkmanager": "ln -sf /dev/null /etc/systemd/system/NetworkManager.service",
    "password": "rm /etc/sudoers.d/player; usermod -aG wheel player; systemctl start opensu-os-way-in-save.service; "
                "mkdir -p /etc/systemd/system/systemd-oomd.service.d; printf "
                "'[Service]\\nExecStart=\\nExecStart=/usr/bin/sleep infinity\\n' "
                ">/etc/systemd/system/systemd-oomd.service.d/broken.conf",
    "wifi": "nmcli connection add type wifi ifname wlan0 con-name way-in-test ssid 'way in test' wifi-sec.key-mgmt wpa-psk "
            "wifi-sec.psk 'not a real password'; systemctl start opensu-os-way-in-save.service; grep -c network= /sysroot/opensu-os/way-in/wifi.conf; "
            "ln -sf /dev/null /etc/systemd/system/NetworkManager.service",
    "login": "mkdir -p /etc/systemd/system/plasmalogin.service.d; printf "
             "'[Service]\\nExecStart=\\nExecStart=/usr/bin/false\\n' "
             ">/etc/systemd/system/plasmalogin.service.d/broken.conf",
    "sshd": "echo 'NoSuchOption yes' >/etc/ssh/sshd_config.d/00-broken.conf",
    "etc": "echo garbage >/etc/passwd; echo garbage >/etc/group; echo garbage >/etc/shadow; "
           "echo garbage >/etc/nsswitch.conf; echo garbage >/etc/ssh/sshd_config; "
           "rm -r /etc/NetworkManager /etc/pam.d /etc/systemd/system",
    "etc-gone": "mount -o remount,rw /sysroot; rm -r /etc/* 2>/dev/null; true",
    "switch-root": "mount -o remount,rw /sysroot; d=$(echo /sysroot/ostree/deploy/default/deploy/*.0); chattr -i $d; "
                   "mv $d/usr $d/usr.gone 2>/dev/null; rm -rf /sysroot/composefs/images /sysroot/ostree/repo/objects/??/*.composefs; "
                   "find $d -name .ostree.cfs -exec rm {} +",
}


def test_image(image: str) -> None:
    context = WORK / "context"
    shutil.rmtree(context, ignore_errors=True)
    context.mkdir(parents=True)
    if not KEY.is_file():
        run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "disk-vm", "-f", str(KEY)])
    shutil.copy2(f"{KEY}.pub", context / "key.pub")
    (context / "Containerfile").write_text(
        f"FROM {image}\n"
        "COPY key.pub /usr/share/disk-vm-key\n"
        "RUN echo 'player ALL=(ALL) NOPASSWD: ALL' >/etc/sudoers.d/player && systemctl enable sshd"
        " && touch /etc/plasma-setup-done && systemctl disable plasma-setup || true\n"
        "RUN printf 'u player 1000 \"player\" /var/home/player /usr/bin/bash\\n' >/usr/lib/sysusers.d/player.conf"
        " && printf 'd /var/home/player 0700 player player\\nd /var/home/player/.ssh 0700 player player\\n"
        "C /var/home/player/.ssh/authorized_keys 0600 player player - /usr/share/disk-vm-key\\n'"
        " >/usr/lib/tmpfiles.d/player.conf\n")
    run(["podman", "build", "-t", TEST_IMAGE, str(context)])
    shutil.rmtree(context)


def source(image: str) -> None:
    """The disk that installs and the one with the image, as bootc reads it."""
    test_image(image)
    probe = WORK / "installer"
    probe.write_text(PROBE)
    vm.make(argparse.Namespace(image=image, probe=probe, add=[]))
    layout = WORK / "layout"
    shutil.rmtree(layout, ignore_errors=True)
    run(["podman", "save", "--format", "oci-dir", "-o", str(layout), TEST_IMAGE])
    run(["podman", "run", "--rm", "-v", f"{WORK}:/work:z", vm.EROFS_IMAGE, "mkfs.erofs", "--quiet",
         "/work/layout.erofs", "/work/layout"])
    shutil.rmtree(layout)
    run(["podman", "rmi", TEST_IMAGE])


def install(args: argparse.Namespace) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    if not args.again:
        source(args.image)
    script = WORK / "install.sh"
    script.write_text(INSTALL)
    base = WORK / "base.qcow2"
    for disk in ("base", "patched", "good"):
        (WORK / f"{disk}.qcow2").unlink(missing_ok=True)
    run(["qemu-img", "create", "-q", "-f", "qcow2", str(base), "30G"])
    log = WORK / "install.log"
    command = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "2600", "-display", "none",
               "-nic", "none", "-bios", str(vm.FIRMWARE), "-no-reboot", "-serial", f"file:{log}",
               "-fw_cfg", f"name=opt/install,file={script}",
               "-kernel", str(vm.WORK / "vmlinuz"), "-initrd", str(vm.WORK / "initramfs.img"),
               "-drive", f"file={vm.WORK}/root.erofs,format=raw,if=virtio,readonly=on",
               "-drive", f"file={WORK}/layout.erofs,format=raw,if=virtio,readonly=on",
               "-drive", f"file={base},format=qcow2,if=virtio,discard=unmap,detect-zeroes=unmap",
               "-append", "root=/dev/vda rootfstype=erofs ro systemd.volatile=overlay systemd.unit=basic.target"]
    subprocess.run(command, check=True, timeout=1500)
    if "INSTALLED" not in log.read_text(errors="replace"):
        sys.exit(f"bootc did not install it, see {log}")
    (WORK / "layout.erofs").unlink()
    print(f"installed on {base}")


# What the start reads before the system's folder is there goes into the initramfs as well, behind what it holds.
PATCH = """
set -e
[ -w /usr ] || ostree admin unlock --hotfix
rm -rf /var/tmp/tree && mkdir /var/tmp/tree && tar -xf - --no-same-owner -C /var/tmp/tree
cp -r --no-preserve=ownership /var/tmp/tree/system_files/usr/. /usr/
restorecon -RF /usr/lib/systemd /usr/lib/dracut /usr/libexec/opensu-os
/var/tmp/tree/way-in/make-tree /usr/lib/opensu-os/way-in.tar
mount -o remount,rw /boot
image=$(echo /boot/ostree/*/initramfs-*.img)
truncate -s %4 "$image"
printf '%s\\n' usr usr/lib usr/lib/opensu-os usr/lib/opensu-os/way-in.tar usr/libexec usr/libexec/opensu-os \\
    usr/libexec/opensu-os/way-in usr/lib/systemd usr/lib/systemd/system \\
    usr/lib/systemd/system/opensu-os-way-in.service usr/lib/systemd/system/opensu-os-start-menu.service \\
    usr/lib/systemd/system-generators usr/lib/systemd/system-generators/opensu-os-slow-clock |
    cpio --quiet -o -H newc -D / >>"$image"
rm -r /var/tmp/tree
sync
"""


def patch(_args: argparse.Namespace) -> None:
    (WORK / "good.qcow2").unlink(missing_ok=True)
    machine = Installed(copy_of(WORK / "base.qcow2", "patched"), "patch")
    if machine.answers(300, IN_SYSTEM) is None:
        machine.stop()
        sys.exit(f"the system did not start, see {machine.log}")
    tree = subprocess.run(["tar", "-C", str(ROOT), "-c", "system_files/usr", "way-in"], capture_output=True, check=True)
    done = subprocess.run([*machine.command, f"sudo bash -c {shlex.quote(PATCH)}"], input=tree.stdout, check=False)
    machine.ssh("sudo systemctl poweroff")
    machine.wait_off(90)
    if done.returncode:
        sys.exit("the files are not on the disk")
    print("the working tree's files are on the disk")


# The start is over and the system's own sshd answers: a command given to the way in as it leaves is lost.
IN_SYSTEM = "test -e /run/opensu-os/started && ! test -x /way-in && echo over"


class Installed:
    """One run of the installed disk, or of a copy with a case's damage on it."""

    def __init__(self, disk: Path, name: str, cpu: int | None = None) -> None:
        self.log = WORK / f"{name}.log"
        self.screen = WORK / f"{name}.png"
        monitor = WORK / "monitor"
        monitor.unlink(missing_ok=True)
        command = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "2000", "-display", "none",
                   "-audio", "none", "-bios", str(vm.FIRMWARE), "-vga", "none", "-device", "virtio-vga",
                   "-serial", f"file:{self.log}", "-no-reboot", "-monitor", f"unix:{monitor},server=on,wait=off",
                   "-nic", f"user,model=e1000e,restrict=on,hostfwd=tcp:127.0.0.1:{PORT}-:22",
                   "-drive", f"file={disk},format=qcow2,if=virtio"]
        if cpu is not None:
            command = ["systemd-run", "--user", "--scope", "--quiet", "-p", f"CPUQuota={cpu}%",
                       "-p", "CPUQuotaPeriodSec=10ms", *command]
        self.started = time.monotonic()
        self.process = subprocess.Popen(command)
        atexit.register(self.process.kill)
        self.monitor = monitor

    command = ["ssh", "-i", str(KEY), "-p", str(PORT), "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
               "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "LogLevel=ERROR", "-F", "none", "player@127.0.0.1"]

    def ssh(self, command: str, timeout: float = 60) -> subprocess.CompletedProcess[str]:
        at = time.monotonic()
        try:
            return subprocess.run([*self.command, command], capture_output=True, text=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired as late:
            said = f"no answer within {time.monotonic() - at:.0f} s"
            return subprocess.CompletedProcess(late.cmd, 255, (late.stdout or b"").decode(errors="replace"), said)

    def answers(self, seconds: float, command: str = "true") -> str | None:
        """What `command` prints once the machine lets one in, or None if it never does."""
        while time.monotonic() - self.started < seconds and self.process.poll() is None:
            got = self.ssh(command)
            if got.returncode == 0:
                return got.stdout
            time.sleep(1)
        return None

    def photograph(self) -> None:
        subprocess.run(["socat", "-", f"UNIX-CONNECT:{self.monitor}"], input=f"screendump {self.screen} -f png\n",
                       text=True, capture_output=True, check=False)

    def wait_off(self, seconds: float) -> None:
        try:
            self.process.wait(seconds)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()

    def stop(self) -> None:
        if self.process.poll() is None:
            self.photograph()
            self.process.kill()
        self.process.wait()


def running(disk: Path, name: str) -> Installed:
    machine = Installed(disk, name)
    if machine.answers(300, IN_SYSTEM) is None:
        machine.stop()
        sys.exit(f"{name}: the system did not start, see {machine.log}")
    return machine


# A second deployment of the same system becomes the newest, and loses what it is mounted from.
NEWER = """
set -e
mount -o remount,rw /sysroot; mount -o remount,rw /boot
now=$(ostree admin status --json 2>/dev/null | jq -r '.deployments[] | select(.booted) | .checksum')
origin=$(ls /sysroot/ostree/deploy/default/deploy/"$now".*.origin | head -1)
ostree admin deploy --os=default --origin-file="$origin" "$now"
newest=$(ls -td /sysroot/ostree/deploy/default/deploy/*.[0-9]/ | head -1)
chattr -i "$newest"
rm "${newest:?}/.ostree.cfs"
sync
"""
AFTER = """
bootc status --format=json | jq -c '.status | {booted: .booted.ostree.deploySerial, next: .spec.bootOrder}'
tail -n 3 /var/lib/opensu-os/failed-image /var/lib/opensu-os/failed-starts.txt
grub2-editenv - list | grep '^boot_'
"""


def counted(machine: Installed) -> str:
    """What the boot menu wrote down, read from inside the way in."""
    said = machine.ssh(as_root("mkdir -p /tmp/boot; mount -r UUID=$(cat /disk/opensu-os/boot) /tmp/boot; "
                               "grub2-editenv /tmp/boot/grub2/grubenv list; umount /tmp/boot"))
    return said.stdout + said.stderr


def older(args: argparse.Namespace) -> None:
    disk = copy_of(WORK / "good.qcow2", "case")
    breaking = running(disk, "older-breaking")
    if args.menu:
        # It names the partitions of the disk it was made for.
        menu = args.menu.read_text()
        for name, place in (("root", "/boot"), ("boot", "/boot/efi")):
            uuid = breaking.ssh(f"sudo blkid -s UUID -o value $(findmnt -no SOURCE {place} || echo /dev/vda2)").stdout.strip()
            menu = re.sub(rf"(--fs-uuid --set={name}) \S+", rf"\1 {uuid}", menu)
        subprocess.run([*breaking.command, "sudo mount -o remount,rw /boot; sudo tee /boot/grub2/grub.cfg >/dev/null && sync"],
                       input=menu.encode(), check=True)
    print(breaking.ssh(f"sudo bash -c {shlex.quote(NEWER)} 2>&1", timeout=180).stdout)
    breaking.ssh("sudo systemctl poweroff")
    breaking.wait_off(90)
    for number in range(1, 4):
        machine = Installed(disk, f"older-{number}")
        got = machine.answers(120, "test -x /way-in && echo way-in || echo system")
        time.sleep(5)
        machine.photograph()
        # The way in keeps the first copy of the journal after 40 s.
        time.sleep(45)
        print(f"start {number}: signs in through the {(got or 'NOTHING').strip()}, see {machine.screen}")
        print(f"    the boot menu wrote {' '.join(counted(machine).split())}")
        machine.process.kill()
        machine.process.wait()
    machine = running(disk, "older-4")
    time.sleep(20)
    print(f"start 4: in the system\n{machine.ssh(f'sudo bash -c {shlex.quote(AFTER)} 2>&1').stdout}")
    machine.ssh("sudo systemctl poweroff")
    machine.wait_off(90)
    machine = running(disk, "older-5")
    print("start 5: in the system")
    machine.stop()


def battery(args: argparse.Namespace) -> None:
    machine = running(copy_of(WORK / "good.qcow2", "case"), "battery")
    subprocess.run([*machine.command, "cat >/tmp/test_power.ko"], input=args.module.read_bytes(), check=True)
    level = "/sys/module/test_power/parameters/battery_capacity"
    print(machine.ssh("sudo insmod /tmp/test_power.ko ac_online=off battery_status=discharging battery_capacity=30 2>&1; sleep 5; "
                      "upower -d | grep -E 'power supply|state|percentage|warning-level|critical-action'").stdout)
    for percent in (15, 11, 7):
        machine.ssh(f"echo {percent} | sudo tee {level}")
        at = time.monotonic()
        while time.monotonic() - at < 150 and machine.process.poll() is None:
            time.sleep(1)
            if percent > 8 and time.monotonic() - at > 45:
                break
        if machine.process.poll() is not None:
            print(f"at {percent} %: turned off after {time.monotonic() - at:.0f} s")
            return
        print(f"at {percent} %: {machine.ssh('upower -d | grep warning-level | sort -u').stdout.split()}, still on")
    machine.stop()
    sys.exit("it did not turn off")


def journal(args: argparse.Namespace) -> None:
    script, said, log = WORK / "look.sh", WORK / "look.txt", WORK / "look.log"
    script.write_text(LOOK.replace("ARGUMENTS", shlex.join(args.argument)))
    subprocess.run([
        "qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "2", "-m", "1500", "-display", "none", "-nic", "none",
        "-bios", str(vm.FIRMWARE), "-no-reboot", "-serial", f"file:{log}",
        "-device", "virtio-serial", "-chardev", f"file,id=look,path={said}", "-device", "virtserialport,chardev=look,name=look",
        "-fw_cfg", f"name=opt/install,file={script}",
        "-kernel", str(vm.WORK / "vmlinuz"), "-initrd", str(vm.WORK / "initramfs.img"),
        "-drive", f"file={vm.WORK}/root.erofs,format=raw,if=virtio,readonly=on",
        "-drive", f"file={args.disk},format=qcow2,if=virtio,snapshot=on",
        "-append", "root=/dev/vda rootfstype=erofs ro systemd.volatile=overlay systemd.unit=basic.target console=ttyS0"],
        check=True, timeout=300)
    print(said.read_text(errors="replace"), end="")


def copy_of(disk: Path, name: str) -> Path:
    copy = WORK / f"{name}.qcow2"
    copy.unlink(missing_ok=True)
    run(["qemu-img", "create", "-q", "-f", "qcow2", "-b", str(disk), "-F", "qcow2", str(copy)])
    return copy




def as_root(command: str) -> str:
    """`command` as root, wherever one is signed in: at once, by the password in the way in, or through sudo."""
    quoted = shlex.quote(command)
    return (f"if test $(id -u) = 0; then sh -c {quoted}; elif test -x /way-in; then echo player | su - player-root -c {quoted}; "
            f"else sudo -n sh -c {quoted} || echo player | sudo -S sh -c {quoted}; fi")


def journal_read(machine: Installed, inside: str) -> bool:
    """The journal of the start one is in, from its first line."""
    reader = "log" if inside == "way-in" else "journalctl"
    said = machine.ssh(as_root(f"{reader} -b 0 --no-pager -o short-monotonic"))
    lines = said.stdout.splitlines()
    whole = any("Linux version" in line for line in lines)
    print(f"    the journal of this start: {len(lines)} lines{'' if whole else ', NOT FROM ITS BEGINNING ' + said.stderr[-300:]}")
    return whole


def mounts_kept(machine: Installed) -> bool:
    """The way in takes nothing of the system's with it when it goes."""
    said = machine.ssh("own=; systemctl is-active -q systemd-logind && own=/run/user/$(id -u); "
                       "for m in /dev/pts /dev/shm /dev/mqueue $own; do findmnt -n $m >/dev/null || echo $m; done").stdout.split()
    if said:
        print(f"    NOT MOUNTED ANY MORE: {' '.join(said)}")
    return not said


def restarts(machine: Installed) -> bool:
    """`restart` in the way in; the VM goes off where a machine would start again."""
    at = time.monotonic()
    done = machine.ssh(as_root("restart"), timeout=20)
    said = done.stdout + done.stderr
    while machine.process.poll() is None and time.monotonic() - at < 150:
        time.sleep(1)
    off = machine.process.poll() is not None
    print(f"    restart: {f'after {time.monotonic() - at:.0f} s' if off else 'NOT WITHIN 150 s ' + said[-300:]}")
    return off


def has_lease(machine: Installed) -> bool:
    """Whether NetworkManager asked for an address itself, not only found the one the way in had left. Where it cannot run, the way in keeps the network."""
    said = machine.ssh("systemctl is-active -q NetworkManager || echo off; nmcli -t -f DHCP4.OPTION device show").stdout
    if said.startswith("off") or "ip_address" in said:
        return True
    print("    NetworkManager HAS NO ADDRESS OF ITS OWN")
    return False


def proof(args: argparse.Namespace) -> None:
    base = WORK / "base.qcow2"
    good = WORK / "good.qcow2"
    if not base.is_file():
        sys.exit("no disk: run `python -m tools.disk_vm install` first")
    if not good.is_file():
        # The first start: the way in saves what it needs at its end.
        patched = WORK / "patched.qcow2"
        copy_of(patched if patched.is_file() else base, "good")
        first = Installed(good, "first")
        if first.answers(300, f"{IN_SYSTEM} && sudo test -s /sysroot/opensu-os/way-in/users && echo saved") is None:
            first.stop()
            good.unlink()
            sys.exit(f"the first start never got to its end, see {first.log}")
        print(f"the first start is over and the way in saved after {time.monotonic() - first.started:.0f} s")
        first.ssh("echo player:player | sudo chpasswd && sudo systemctl start opensu-os-way-in-save.service; sync")
        first.ssh("sudo systemctl poweroff")
        first.wait_off(90)
    failed = 0
    for case in args.case or CASES:
        disk = copy_of(good, "case")
        breaking = Installed(disk, f"{case}-breaking")
        if breaking.answers(300, IN_SYSTEM) is None:
            breaking.stop()
            sys.exit(f"{case}: the system to break did not start")
        broke = breaking.ssh(f"sudo bash -c {shlex.quote(CASES[case] + '; sync; echo BROKEN')}")
        if "BROKEN" not in broke.stdout:
            breaking.stop()
            sys.exit(f"{case}: not broken: {broke.stdout}{broke.stderr}")
        breaking.stop()
        machine = Installed(disk, case, args.cpu)
        first = machine.answers(args.seconds, "test -x /way-in && echo way-in || echo system")
        at = time.monotonic() - machine.started
        if first is None:
            failed += 1
            machine.stop()
            kept = disk.rename(WORK / f"nobody-{case}.qcow2")
            print(f"{case}: NOBODY GETS IN within {args.seconds} s, see {machine.log}, and its journal: "
                  f"python -m tools.disk_vm journal {kept.relative_to(ROOT)}")
            continue
        time.sleep(args.settle)
        inside = machine.ssh("test -x /way-in && echo way-in || echo system").stdout.strip()
        journal = machine.ssh("if test -x /way-in; then why; else systemctl --failed --no-legend; fi")
        print(f"{case}: in after {at:.0f} s through the {first.strip()}, {args.settle:.0f} s later through the {inside or 'NOTHING'}")
        print("".join(f"    {line}\n" for line in journal.stdout.splitlines()[-args.lines:]))
        failed += not inside
        if not inside:
            machine.stop()
            kept = disk.rename(WORK / f"nobody-{case}.qcow2")
            print(f"    its journal: python -m tools.disk_vm journal {kept.relative_to(ROOT)}")
            continue
        if case == "wifi":
            probe = (ROOT / "tools" / "probes" / "wifi_way_in.sh").read_text()
            command = f"{'system ' if inside == 'way-in' else ''}bash -c {shlex.quote(probe)}"
            heard = machine.ssh(as_root(command), timeout=120)
            print(f"    {heard.stdout.strip()}{heard.stderr.strip()}")
            failed += heard.returncode != 0
        failed += not journal_read(machine, inside)
        if inside == "way-in":
            failed += not restarts(machine)
        elif inside:
            failed += not mounts_kept(machine)
            failed += not has_lease(machine)
        machine.stop()
    sys.exit(1 if failed else 0)


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(prog="python -m tools.disk_vm", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parts = parser.add_subparsers(dest="part", required=True)
    installer = parts.add_parser("install", help="install the built image on the VM's disk")
    installer.add_argument("--image", default=IMAGE)
    installer.add_argument("--again", action="store_true", help="from the disks a former try left, not a new image")
    installer.set_defaults(action=install)
    parts.add_parser("patch", help="put the working tree's files on the installed disk").set_defaults(action=patch)
    fallen = parts.add_parser("older", help="three failed starts, then the older system")
    fallen.add_argument("--menu", type=Path, help="with this grub.cfg, one that an older install has")
    fallen.set_defaults(action=older)
    power = parts.add_parser("battery", help="run a battery down")
    power.add_argument("module", type=Path, help="test_power.ko, built for the image's kernel")
    power.set_defaults(action=battery)
    reader = parts.add_parser("journal", help="read the journal on a disk nobody gets into")
    reader.add_argument("disk", type=Path)
    reader.add_argument("argument", nargs=argparse.REMAINDER, help="journalctl's, such as -b -1 -u sshd")
    reader.set_defaults(action=journal)
    prover = parts.add_parser("proof", help="break it, start it, sign in")
    prover.add_argument("case", nargs="*", choices=[*CASES, []], help="the cases, all of them by default")
    prover.add_argument("--seconds", type=float, default=180, help="how long to try to get in")
    prover.add_argument("--settle", type=float, default=60, help="and to look again after")
    prover.add_argument("--cpu", type=int, metavar="PERCENT", help="the VM's share of one processor")
    prover.add_argument("--lines", type=int, default=14, help="how much of what failed is printed")
    prover.set_defaults(action=proof)
    args = parser.parse_args()
    args.action(args)


if __name__ == "__main__":
    main()
