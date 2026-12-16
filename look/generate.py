"""Write the image's colour scheme and wallpaper from openSU's dark interface theme and its mark.

Run in the image build (Containerfile stage `look`); standard library only.
"""

from __future__ import annotations

import argparse
import configparser
import io
import json
import re
from pathlib import Path

SCHEME_ID = "OpenSUDark"
SCHEME_NAME = "openSU Dark"
WALLPAPER_ID = "openSU"
WALLPAPER_SIZE = (3840, 2160)
# The mark's height on the wallpaper, as a share of the wallpaper's height.
MARK_SHARE = 0.16

# Colour scheme keys set from the theme's palette tokens; every other key keeps Breeze Dark's.
SECTIONS = ("Colors:Window", "Colors:View", "Colors:Button", "Colors:Header", "Colors:Complementary")
BACKGROUNDS = {
    "Colors:Window": ("ground", "surface"),
    "Colors:View": ("surface", "control"),
    "Colors:Button": ("control", "controlFocused"),
    "Colors:Header": ("groundTop", "surface"),
    "Colors:Complementary": ("groundBottom", "ground"),
}
FOREGROUNDS = {
    "ForegroundNormal": "ink",
    "ForegroundInactive": "inkMuted",
    "ForegroundActive": "accent",
    "ForegroundLink": "accent",
    "ForegroundVisited": "inkMuted",
    "DecorationFocus": "focusRing",
    "DecorationHover": "accent",
}
SELECTION = {
    "BackgroundNormal": "accent",
    "BackgroundAlternate": "selected",
    "ForegroundNormal": "onAccent",
    "ForegroundInactive": "onAccent",
    "ForegroundActive": "onAccent",
    "DecorationFocus": "focusRing",
    "DecorationHover": "accent",
}
TOOLTIP = {
    "BackgroundNormal": "toast",
    "BackgroundAlternate": "toast",
    "ForegroundNormal": "onToast",
    "ForegroundInactive": "onToast",
    "DecorationFocus": "focusRing",
    "DecorationHover": "accent",
}
WINDOW_MANAGER = {
    "activeBackground": "groundTop",
    "activeBlend": "groundTop",
    "activeForeground": "ink",
    "inactiveBackground": "ground",
    "inactiveBlend": "ground",
    "inactiveForeground": "inkMuted",
}


def rgb(token: str, palette: dict[str, str]) -> str:
    """A palette token's `#RRGGBB[AA]` as a colour scheme's `r,g,b` (alpha dropped)."""
    value = palette.get(token)
    if value is None or not re.fullmatch(r"#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?", value):
        raise SystemExit(f"theme has no usable colour for {token!r}: {value!r}")
    return ",".join(str(int(value[i:i + 2], 16)) for i in (1, 3, 5))


def colour_scheme(palette: dict[str, str], breeze_dark: str) -> str:
    scheme = configparser.ConfigParser(interpolation=None, strict=False)
    scheme.optionxform = str  # type: ignore[assignment]
    scheme.read_string(breeze_dark)
    for section in SECTIONS:
        normal, alternate = BACKGROUNDS[section]
        scheme[section]["BackgroundNormal"] = rgb(normal, palette)
        scheme[section]["BackgroundAlternate"] = rgb(alternate, palette)
        for key, token in FOREGROUNDS.items():
            scheme[section][key] = rgb(token, palette)
    for key, token in FOREGROUNDS.items():
        scheme["Colors:Header][Inactive"][key] = rgb(token, palette)
    scheme["Colors:Header][Inactive"]["BackgroundNormal"] = rgb("ground", palette)
    scheme["Colors:Header][Inactive"]["BackgroundAlternate"] = rgb("surface", palette)
    for key, token in SELECTION.items():
        scheme["Colors:Selection"][key] = rgb(token, palette)
    for key, token in TOOLTIP.items():
        scheme["Colors:Tooltip"][key] = rgb(token, palette)
    for key, token in WINDOW_MANAGER.items():
        scheme["WM"][key] = rgb(token, palette)
    for key in [key for key in scheme["General"] if key.startswith("Name[")]:
        del scheme["General"][key]
    scheme["General"]["ColorScheme"] = SCHEME_ID
    scheme["General"]["Name"] = SCHEME_NAME
    text = io.StringIO()
    scheme.write(text, space_around_delimiters=False)
    # The keys kept from Breeze Dark keep its notice.
    notice = "".join(line + "\n" for line in breeze_dark.splitlines() if line.startswith("#"))
    return notice + text.getvalue()


def wallpaper_svg(palette: dict[str, str], mark: str) -> str:
    width, height = WALLPAPER_SIZE
    match = re.search(r'<svg[^>]*viewBox="0 0 (\d+) (\d+)"[^>]*>(.*)</svg>', mark, re.DOTALL)
    if match is None:
        raise SystemExit("the mark is not an <svg> with a `0 0 w h` viewBox")
    mark_width, mark_height, body = int(match[1]), int(match[2]), match[3]
    size = height * MARK_SHARE
    scale = size / mark_height
    x = (width - mark_width * scale) / 2
    y = (height - size) / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        '  <defs>\n'
        '    <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">\n'
        f'      <stop offset="0" stop-color="{palette["groundTop"][:7]}"/>\n'
        f'      <stop offset="1" stop-color="{palette["groundBottom"][:7]}"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
        f'  <rect width="{width}" height="{height}" fill="url(#ground)"/>\n'
        f'  <g transform="translate({x:.2f} {y:.2f}) scale({scale:.5f})">{body}</g>\n'
        '</svg>\n'
    )


def wallpaper_metadata() -> str:
    return json.dumps({
        "KPackageStructure": "Wallpaper/Images",
        "KPlugin": {
            "Authors": [{"Name": "openSU"}],
            "Id": WALLPAPER_ID,
            "License": "MIT",
            "Name": "openSU",
        },
    }, indent=4) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", type=Path, required=True, help="openSU's dark interface theme.json")
    parser.add_argument("--mark", type=Path, required=True, help="openSU's mark (assets/icons/opensu.svg)")
    parser.add_argument("--breeze-dark", type=Path, required=True, help="Plasma's BreezeDark.colors")
    parser.add_argument("--out", type=Path, required=True,
                        help="root to write usr/share/color-schemes and usr/share/wallpapers under")
    args = parser.parse_args()

    palette = json.loads(args.theme.read_text())["palette"]
    schemes = args.out / "usr/share/color-schemes"
    wallpaper = args.out / "usr/share/wallpapers" / WALLPAPER_ID
    images = wallpaper / "contents/images"
    for directory in (schemes, images):
        directory.mkdir(parents=True, exist_ok=True)
    (schemes / f"{SCHEME_ID}.colors").write_text(colour_scheme(palette, args.breeze_dark.read_text()))
    (images / f"{WALLPAPER_SIZE[0]}x{WALLPAPER_SIZE[1]}.svg").write_text(
        wallpaper_svg(palette, args.mark.read_text()))
    (wallpaper / "metadata.json").write_text(wallpaper_metadata())


if __name__ == "__main__":
    main()
