"""Write the image's colour scheme from openSU's dark interface theme, and its wallpaper packages.

Run in the image build (Containerfile stage `look`); standard library only.
"""

from __future__ import annotations

import argparse
import configparser
import hashlib
import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

SCHEME_ID = "OpenSUDark"
SCHEME_NAME = "openSU Dark"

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


def wallpaper_package(entry: dict, root: Path) -> None:
    """One wallpaper from `wallpapers.json` as a Plasma image package, fetched and checked by hash."""
    with urllib.request.urlopen(entry["url"]) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["sha256"]:
        raise SystemExit(f"{entry['url']}: sha256 {digest}, expected {entry['sha256']}")
    package = root / entry["id"]
    images = package / "contents/images"
    images.mkdir(parents=True, exist_ok=True)
    width, height = entry["size"]
    suffix = Path(urllib.parse.urlparse(entry["url"]).path).suffix
    (images / f"{width}x{height}{suffix}").write_bytes(data)
    (package / "metadata.json").write_text(json.dumps({
        "KPackageStructure": "Wallpaper/Images",
        "KPlugin": {
            "Authors": [{"Name": name} for name in entry["authors"]],
            "Id": entry["id"],
            "License": entry["license"],
            "Name": entry["name"],
            "Website": entry["source"],
        },
    }, indent=4, ensure_ascii=False) + "\n")
    (package / "COPYRIGHT").write_text(f"{entry['name']}\n{entry['credit']}\nSource: {entry['source']}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", type=Path, required=True, help="openSU's interface theme.json, whose dark side is used")
    parser.add_argument("--breeze-dark", type=Path, required=True, help="Plasma's BreezeDark.colors")
    parser.add_argument("--wallpapers", type=Path, required=True,
                        help="look/wallpapers.json: each wallpaper's credit, pinned URL and sha256")
    parser.add_argument("--out", type=Path, required=True,
                        help="root to write usr/share/color-schemes and usr/share/wallpapers under")
    args = parser.parse_args()

    palette = json.loads(args.theme.read_text())["dark"]["palette"]
    schemes = args.out / "usr/share/color-schemes"
    schemes.mkdir(parents=True, exist_ok=True)
    (schemes / f"{SCHEME_ID}.colors").write_text(colour_scheme(palette, args.breeze_dark.read_text()))
    for entry in json.loads(args.wallpapers.read_text()):
        wallpaper_package(entry, args.out / "usr/share/wallpapers")


if __name__ == "__main__":
    main()
