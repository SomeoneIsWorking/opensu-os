"""Build the openSU OS image and hand it to a machine to boot."""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "localhost/opensu-os:latest"
ARCHIVE_NAME = "opensu-os.ociarchive"
# Universal Blue's cosign key; it signs the akmods image the kernel comes from.
KERNEL_KEY = ROOT / "keys" / "ublue-os.pub"


def run(command: list[str]) -> None:
    print("+", shlex.join(command), flush=True)
    subprocess.run(command, check=True)


def kernel_ref() -> str:
    match = re.search(r"^ARG KERNEL=(\S+)$", (ROOT / "Containerfile").read_text(), re.MULTILINE)
    if match is None:
        sys.exit("Containerfile has no `ARG KERNEL=` pin")
    return match.group(1)


def fetch_kernel() -> None:
    """Copy the pinned kernel image into podman's storage, refusing it unless its signature checks."""
    ref = kernel_ref()
    tagged, digest = ref.split("@", 1)
    repository = tagged.split(":", 1)[0]
    policy_dir = ROOT / "build" / "kernel-policy"
    (policy_dir / "registries.d").mkdir(parents=True, exist_ok=True)
    policy = {
        "default": [{"type": "reject"}],
        "transports": {
            "docker": {
                repository: [
                    {
                        "type": "sigstoreSigned",
                        "keyPath": str(KERNEL_KEY),
                        "signedIdentity": {"type": "matchRepository"},
                    }
                ]
            }
        },
    }
    (policy_dir / "policy.json").write_text(json.dumps(policy))
    (policy_dir / "registries.d" / "kernel.yaml").write_text(
        f"docker:\n  {repository}:\n    use-sigstore-attachments: true\n"
    )
    run([
        "skopeo", "copy",
        "--policy", str(policy_dir / "policy.json"),
        "--registries.d", str(policy_dir / "registries.d"),
        f"docker://{repository}@{digest}", f"containers-storage:{tagged}",
    ])


def build(_: argparse.Namespace) -> None:
    for marker in (ROOT / "vendor" / "xone" / "Kbuild", ROOT / "vendor" / "libfprint" / "meson.build"):
        if not marker.is_file():
            sys.exit(f"{marker.parent.relative_to(ROOT)} is empty: run `git submodule update --init`")
    fetch_kernel()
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
        "build",
        help=f"check the kernel image's signature, then build the image into podman's storage as {IMAGE}",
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
