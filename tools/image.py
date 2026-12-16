"""Build the openSU OS image and hand it to a machine to boot."""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "localhost/opensu-os:latest"
# One archive path on every machine, whichever image was sent last: the bootc origin `send` switches to.
ARCHIVE_NAME = "opensu-os.ociarchive"
KERNEL_DIR = ROOT / "kernel"


def run(command: list[str]) -> None:
    print("+", shlex.join(command), flush=True)
    subprocess.run(command, check=True)


def kernel_image() -> str:
    """The kernel image the Containerfile's `ARG KERNEL=` names."""
    match = re.search(r"^ARG KERNEL=(\S+)$", (ROOT / "Containerfile").read_text(), re.MULTILINE)
    if match is None:
        sys.exit("Containerfile has no `ARG KERNEL=` pin")
    return match.group(1)


def jobs_arg(args: argparse.Namespace) -> list[str]:
    return ["--build-arg", f"JOBS={args.jobs}"] if args.jobs else []


def kernel(args: argparse.Namespace) -> None:
    # The spec's %install hashes vmlinuz through the kernel's AF_ALG sockets, which SELinux denies a container.
    run(["podman", "build", "--pull=missing", "--security-opt", "label=disable", *jobs_arg(args), "-t", kernel_image(),
         "-f", str(KERNEL_DIR / "Containerfile"), str(KERNEL_DIR)])


def build(args: argparse.Namespace) -> None:
    markers = (ROOT / "vendor" / "xone" / "Kbuild", ROOT / "vendor" / "libfprint" / "meson.build",
               ROOT / "vendor" / "opensu" / "CMakeLists.txt")
    for marker in markers:
        if not marker.is_file():
            sys.exit(f"{marker.parent.relative_to(ROOT)} is empty: run `git submodule update --init`")
    image = kernel_image()
    if subprocess.run(["podman", "image", "exists", image]).returncode != 0:
        sys.exit(f"the kernel image {image} is not built: run `python -m tools.image kernel` (it takes hours)")
    run(["podman", "build", "--pull=missing", *jobs_arg(args), "-t", args.image, "-f", str(ROOT / "Containerfile"),
         str(ROOT)])


def send(args: argparse.Namespace) -> None:
    archive = ROOT / "build" / ARCHIVE_NAME
    archive.parent.mkdir(exist_ok=True)
    archive.unlink(missing_ok=True)
    run(["podman", "save", "--format", "oci-archive", "-o", str(archive), args.image])
    try:
        run(["rsync", "--partial", "--progress", str(archive), f"{args.host}:{ARCHIVE_NAME}"])
    finally:
        archive.unlink()
    # bootc switch to the origin it already has stages nothing, so that case upgrades.
    stage = (f'a="$HOME/{ARCHIVE_NAME}"; '
             'if sudo -n bootc status --format=json | grep -Eq "\"image\": ?\"$a\""; '
             'then sudo -n bootc upgrade; else sudo -n bootc switch --transport oci-archive "$a"; fi')
    if subprocess.run(["ssh", args.host, stage]).returncode != 0:
        sys.exit(f"cannot stage it without a password; on {args.host} run:\n"
                 f"  sudo bootc switch --transport oci-archive ~/{ARCHIVE_NAME}  (or sudo bootc upgrade when that "
                 "is already its origin)")
    print(f"Staged on {args.host}; it boots at the next reboot (the running deployment stays as the rollback).")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    kerneler = commands.add_parser(
        "kernel",
        help="build the kernel RPMs (kernel/Containerfile) into podman's storage as the image the Containerfile's "
        "ARG KERNEL names; hours on a first build, nothing when its inputs are unchanged",
    )
    kerneler.add_argument("--jobs", type=int, help="parallel compile jobs (default: every core)")
    kerneler.set_defaults(func=kernel)
    builder = commands.add_parser(
        "build",
        help="build the image into podman's storage (the kernel image must be built first)",
    )
    builder.add_argument("--jobs", type=int, help="parallel compile jobs (default: every core)")
    builder.add_argument("--image", default=IMAGE, help=f"the name to build it as (default {IMAGE})")
    builder.set_defaults(func=build)
    sender = commands.add_parser(
        "send",
        help=f"copy the built image to HOST as ~/{ARCHIVE_NAME} and stage it there with bootc switch from that path, "
        "the origin every later send stages from; needs passwordless sudo on HOST, else prints the command",
    )
    sender.add_argument("host", help="ssh host to copy to, such as ally")
    sender.add_argument("--image", default=IMAGE, help=f"the image to send (default {IMAGE})")
    sender.set_defaults(func=send)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
