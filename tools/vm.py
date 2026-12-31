"""Boot the built image in a hidden VM: read-only from one disk, a throwaway player signed in, its screen photographed.

    python -m tools.vm make --probe FILE [--add FOLDER=/PATH ...]
    python -m tools.vm boot --seconds N [--power SECONDS] [--cpu PERCENT] [-- KERNEL ARGUMENT ...]

make  puts the image, a player without a password and the probe on the disk scratch/vm/root.erofs.
boot  starts it with no window, sound or network. The probe runs as root from early boot and what it prints is
      scratch/vm/probe.txt; the screen is scratch/vm/shots/<tenths of a second>.png, twice a second. --power presses
      the power button. --cpu gives the VM that share of one processor, as a clock held down by the firmware does.
"""

from __future__ import annotations

import argparse
import json
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

from tools.image import IMAGE, ROOT, run

WORK = ROOT / "scratch" / "vm"
VM_IMAGE = "localhost/opensu-os-vm"
EROFS_IMAGE = "localhost/opensu-os-erofs"
FIRMWARE = Path("/usr/share/edk2/ovmf/OVMF.stateless.fd")
UNIT = """[Unit]
DefaultDependencies=no
[Service]
ExecStart=/usr/bin/vm-probe
StandardOutput=file:/dev/ttyS0
StandardError=file:/dev/ttyS0
"""
AUTOLOGIN = "[Autologin]\nUser=player\nSession=plasma\n"
SHOT_SECONDS = 0.5


def make(args: argparse.Namespace) -> None:
    shutil.rmtree(WORK, ignore_errors=True)
    context = WORK / "context"
    context.mkdir(parents=True)
    shutil.copy2(args.probe, context / "vm-probe")
    (context / "vm-probe.service").write_text(UNIT)
    (context / "autologin.conf").write_text(AUTOLOGIN)
    lines = [
        f"FROM {args.image}",
        "RUN useradd -m player && passwd -d player && touch /etc/plasma-setup-done",
        "COPY --chmod=0755 vm-probe /usr/bin/vm-probe",
        "COPY vm-probe.service /usr/lib/systemd/system/vm-probe.service",
        "RUN ln -s ../vm-probe.service /usr/lib/systemd/system/sysinit.target.wants/vm-probe.service",
        "COPY autologin.conf /etc/plasmalogin.conf.d/opensu-os-autologin.conf",
    ]
    for number, added in enumerate(args.add):
        source, _, target = added.partition("=")
        shutil.copytree(source, context / f"added{number}", symlinks=True)
        lines.append(f"COPY added{number} {target}")
    (context / "Containerfile").write_text("\n".join(lines) + "\n")
    run(["podman", "build", "-t", VM_IMAGE, str(context)])
    run(["podman", "build", "-t", EROFS_IMAGE, "-f", str(Path(__file__).with_name("vm-erofs.Containerfile")),
         str(context)])
    mount = ["-v", f"{WORK}:/work:z"]
    copy = ("cp /usr/lib/modules/*/vmlinuz /usr/lib/modules/*/initramfs.img "
            "/etc/selinux/targeted/contexts/files/file_contexts /work/ && chmod a+rw /work/*")
    run(["podman", "run", "--rm", *mount, VM_IMAGE, "sh", "-c", copy])
    run(["podman", "run", "--rm", "--mount", f"type=image,src={VM_IMAGE},dst=/image", *mount, EROFS_IMAGE,
         "mkfs.erofs", "-zlz4", "--quiet", "--exclude-regex=^(sysroot/.+|usr/share/(doc|man|locale)/.+)",
         "--file-contexts=/work/file_contexts", "/work/root.erofs", "/image"])
    run(["podman", "rmi", VM_IMAGE])
    shutil.rmtree(context)


class Machine:
    """A running VM, spoken to over QMP."""

    def __init__(self, arguments: list[str], cpu: int | None = None) -> None:
        control = WORK / "qmp"
        control.unlink(missing_ok=True)
        command = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "3300", "-display", "none",
                   "-audio", "none", "-nic", "none", "-bios", str(FIRMWARE), "-vga", "none",
                   "-device", "virtio-vga,xres=1280,yres=720", "-no-reboot", "-serial", f"file:{WORK}/probe.txt",
                   "-kernel", str(WORK / "vmlinuz"), "-initrd", str(WORK / "initramfs.img"),
                   "-drive", f"file={WORK}/root.erofs,format=raw,if=virtio,readonly=on",
                   "-append", " ".join(["root=/dev/vda", "rootfstype=erofs", "ro", "systemd.volatile=overlay",
                                        *arguments]),
                   "-qmp", f"unix:{control},server=on,wait=off"]
        if cpu is not None:
            command = ["systemd-run", "--user", "--scope", "--quiet", "-p", f"CPUQuota={cpu}%",
                       "-p", "CPUQuotaPeriodSec=10ms", *command]
        self.process = subprocess.Popen(command)
        self.events: list[str] = []
        channel = socket.socket(socket.AF_UNIX)
        deadline = time.monotonic() + 10
        while True:
            try:
                channel.connect(str(control))
                break
            except OSError:
                if time.monotonic() > deadline or self.process.poll() is not None:
                    self.process.kill()
                    raise
                time.sleep(0.1)
        self._stream = channel.makefile("rw")
        self._stream.readline()
        self.ask("qmp_capabilities")

    def ask(self, command: str, **arguments: str) -> None:
        self._stream.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
        self._stream.flush()
        while line := self._stream.readline():
            answer = json.loads(line)
            if "event" in answer:
                self.events.append(answer["event"])
            elif "error" in answer:
                raise RuntimeError(f"{command}: {answer['error']['desc']}")
            else:
                return

    def stop(self) -> None:
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait()


def boot(args: argparse.Namespace) -> None:
    if not (WORK / "root.erofs").is_file():
        sys.exit("no disk: run `python -m tools.vm make` first")
    shots = WORK / "shots"
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir()
    machine = Machine(args.argument, args.cpu)
    try:
        started = time.monotonic()
        pressed = args.power is None
        seen = 0
        while (now := time.monotonic() - started) < args.seconds and machine.process.poll() is None:
            if not pressed and now >= args.power:
                machine.ask("system_powerdown")
                print(f"{now:.1f} s: the power button")
                pressed = True
            machine.ask("screendump", filename=str(shots / f"{int(now * 10):05}.png"), format="png")
            for event in machine.events[seen:]:
                print(f"{now:.1f} s: {event}")
            seen = len(machine.events)
            time.sleep(SHOT_SECONDS)
    finally:
        machine.stop()
    print((WORK / "probe.txt").read_text(errors="replace"))
    print(f"screens in {shots}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m tools.vm", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parts = parser.add_subparsers(dest="part", required=True)
    maker = parts.add_parser("make", help="write the VM's disk from the built image")
    maker.add_argument("--image", default=IMAGE)
    maker.add_argument("--probe", type=Path, required=True, help="a script run as root in the VM from early boot")
    maker.add_argument("--add", action="append", default=[], metavar="FOLDER=/PATH", help="a folder put on the disk")
    maker.set_defaults(action=make)
    booter = parts.add_parser("boot", help="boot the disk hidden and photograph it")
    booter.add_argument("--seconds", type=float, required=True)
    booter.add_argument("--power", type=float, metavar="SECONDS", help="press the power button then")
    booter.add_argument("--cpu", type=int, metavar="PERCENT", help="the VM's share of one processor")
    booter.add_argument("argument", nargs="*", help="kernel arguments")
    booter.set_defaults(action=boot)
    args = parser.parse_args()
    args.action(args)


if __name__ == "__main__":
    main()
