"""Build the Painted Wall OS image and hand it to a machine to boot."""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "localhost/painted-wall-os:latest"
ARCHIVE_NAME = "painted-wall-os.ociarchive"


def run(command: list[str]) -> None:
    print("+", shlex.join(command), flush=True)
    subprocess.run(command, check=True)


def build(_: argparse.Namespace) -> None:
    xone = ROOT / "vendor" / "xone" / "Kbuild"
    if not xone.is_file():
        sys.exit("vendor/xone is empty: run `git submodule update --init`")
    run(["podman", "build", "--pull=missing", "-t", IMAGE, "-f", str(ROOT / "Containerfile"), str(ROOT)])


def send(args: argparse.Namespace) -> None:
    archive = ROOT / "build" / ARCHIVE_NAME
    archive.parent.mkdir(exist_ok=True)
    archive.unlink(missing_ok=True)
    run(["podman", "save", "--format", "oci-archive", "-o", str(archive), IMAGE])
    try:
        run(["rsync", "--partial", "--progress", str(archive), f"{args.host}:{ARCHIVE_NAME}"])
    finally:
        archive.unlink()
    print(
        f"On {args.host}, switch to it (Bazzite stays as the rollback entry):\n"
        f"  sudo bootc switch --transport oci-archive ~/{ARCHIVE_NAME}\n"
        "  systemctl reboot"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "build", help=f"build the image into podman's storage as {IMAGE}"
    ).set_defaults(func=build)
    sender = commands.add_parser(
        "send",
        help=f"copy the built image to HOST as ~/{ARCHIVE_NAME} and print the switch command",
    )
    sender.add_argument("host", help="ssh host to copy to, such as ally")
    sender.set_defaults(func=send)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
