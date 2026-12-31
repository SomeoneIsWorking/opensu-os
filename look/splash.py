"""Write the Plymouth theme shown while the machine boots and goes down: openSU OS's mark, its ring moving from
tile to tile the way openSU's selection does.

Run in the image build (Containerfile stage `splash`); standard library only.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import struct
import zlib
from pathlib import Path

THEME = "opensu-os"
SIZE = 192
FRAMES_PER_STEP = 15  # four steps: two-step plays its throbber through in 2 s, 30 frames a second
MOVING = 6  # of a step's frames, those in which the ring is between two tiles
# The mark's geometry, in look/start-button.svg's 256 units: the tiles clockwise from the top left.
UNITS = 256.0
CORNERS = ((16.0, 16.0), (136.0, 16.0), (136.0, 136.0), (16.0, 136.0))
TILE = 104.0
TILE_RADIUS = 28.0
RING_WIDTH = 16.0
TILE_COLOUR = (0xC9, 0xC2, 0xD6)
RING_FROM = (0x22, 0xD3, 0xEE)
RING_TO = (0xA8, 0x55, 0xF7)


def clamp(value: float) -> float:
    return min(max(value, 0.0), 1.0)


def distance(x: float, y: float) -> float:
    """From the edge of a tile whose corner is the origin; negative inside."""
    half = TILE / 2
    qx = abs(x - half) - half + TILE_RADIUS
    qy = abs(y - half) - half + TILE_RADIUS
    outside = math.hypot(max(qx, 0.0), max(qy, 0.0))
    return outside + min(max(qx, qy), 0.0) - TILE_RADIUS


class Mark:
    """Each pixel's tile, how much a filled tile and a ring cover it, and the ring's colour there."""

    def __init__(self, size: int) -> None:
        self.size = size
        self.pixels: list[tuple[int, int, float, float, tuple[float, ...]]] = []
        unit = UNITS / size
        for row in range(size):
            for column in range(size):
                x, y = (column + 0.5) * unit, (row + 0.5) * unit
                for tile, (left, top) in enumerate(CORNERS):
                    edge = distance(x - left, y - top)
                    fill = clamp(0.5 - edge / unit)
                    if fill > 0:
                        ring = fill * clamp(0.5 + (edge + RING_WIDTH) / unit)
                        along = clamp((x - left + y - top) / (2 * TILE))
                        colour = tuple(a + (b - a) * along for a, b in zip(RING_FROM, RING_TO))
                        self.pixels.append((row * size + column, tile, fill, ring, colour))
                        break

    def frame(self, ringed: list[float], ground: bytes) -> bytes:
        """The mark on the ground as RGBA; `ringed` says for each tile how far it is a ring (1) and not filled (0)."""
        image = bytearray((ground + b"\xff") * (self.size * self.size))
        for index, tile, fill, ring, colour in self.pixels:
            filled = fill * (1 - ringed[tile])
            drawn = ring * ringed[tile]
            bare = 1 - filled - drawn
            image[index * 4:index * 4 + 3] = bytes(
                round(t * filled + c * drawn + g * bare) for t, c, g in zip(TILE_COLOUR, colour, ground))
        return bytes(image)


def png(size: int, rgba: bytes) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    rows = b"".join(b"\0" + rgba[row * size * 4:(row + 1) * size * 4] for row in range(size))
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


def ring_shares(frame: int) -> list[float]:
    step, within = divmod(frame, FRAMES_PER_STEP)
    moved = clamp((within - (FRAMES_PER_STEP - MOVING)) / MOVING)
    moved = moved * moved * (3 - 2 * moved)
    shares = [0.0] * len(CORNERS)
    shares[step] = 1 - moved
    shares[(step + 1) % len(CORNERS)] = moved
    return shares


def settings(ground: str) -> str:
    # An end animation would hold the display until the loop is through, 2.4 s at worst, before a session may start.
    modes = "\n".join(f"[{mode}]\nUseEndAnimation=false\n" for mode in ("boot-up", "shutdown", "reboot"))
    progress = "\n".join(
        f"[{mode}]\nSuppressMessages=true\nProgressBarShowPercentComplete=true\nUseProgressBar=true\n"
        f"Title={title}\nSubTitle=Do not turn off your computer\n"
        for mode, title in (("updates", "Installing updates"), ("system-upgrade", "Upgrading the system"),
                            ("firmware-upgrade", "Upgrading firmware"), ("system-reset", "Resetting the system")))
    return f"""[Plymouth Theme]
Name=openSU OS
Description=openSU OS's mark, its ring moving from tile to tile
ModuleName=two-step

[two-step]
Font=Noto Sans 14
TitleFont=Noto Sans 30
ImageDir=/usr/share/plymouth/themes/{THEME}
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.75
TitleHorizontalAlignment=.5
TitleVerticalAlignment=.25
HorizontalAlignment=.5
VerticalAlignment=.5
Transition=none
TransitionDuration=0.0
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.5
BackgroundStartColor=0x{ground}
BackgroundEndColor=0x{ground}
ProgressBarBackgroundColor=0x3A3450
ProgressBarForegroundColor=0x{"".join(f"{part:02X}" for part in RING_FROM)}
MessageBelowAnimation=true

{modes}
{progress}"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", type=Path, required=True,
                        help="openSU's interface theme.json, whose dark side is used, for the ground's colour")
    parser.add_argument("--dialogs", type=Path, required=True,
                        help="Plymouth's spinner theme, whose password dialog pictures are kept")
    parser.add_argument("--out", type=Path, required=True,
                        help=f"root to write usr/share/plymouth/themes/{THEME} under")
    args = parser.parse_args()

    ground = json.loads(args.theme.read_text())["dark"]["palette"]["ground"]
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", ground):
        raise SystemExit(f"theme has no usable ground colour: {ground!r}")
    folder = args.out / "usr/share/plymouth/themes" / THEME
    folder.mkdir(parents=True, exist_ok=True)
    for picture in sorted(args.dialogs.glob("*.png")):
        if not picture.name.startswith(("throbber-", "animation-", "watermark")):
            shutil.copyfile(picture, folder / picture.name)
    mark = Mark(SIZE)
    colour = bytes.fromhex(ground[1:])
    # Told to stop, two-step erases its throbber: the still mark under it is what the display then holds.
    (folder / "watermark.png").write_bytes(png(SIZE, mark.frame(ring_shares(0), colour)))
    for frame in range(FRAMES_PER_STEP * len(CORNERS)):
        (folder / f"throbber-{frame + 1:04}.png").write_bytes(png(SIZE, mark.frame(ring_shares(frame), colour)))
    # The ground for Plasma's splash screen (look/org.opensu.os.desktop), which plays the same frames.
    (folder / "ground.png").write_bytes(png(1, colour + b"\xff"))
    (folder / f"{THEME}.plymouth").write_text(settings(ground[1:]))


if __name__ == "__main__":
    main()
