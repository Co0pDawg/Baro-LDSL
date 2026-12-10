"""Draw the Steam Workshop preview image (a 512x512 PNG) from the installed game's art.

The locker is composed the way the item draws it: the body sprite, then the frame sprite once for each
DecorativeSprite offset, all read from largedivingsuitlocker.xml (texture path, source rectangles, offsets).
It sits on a dark gradient above the title and a short subtitle.

The output contains Barotrauma's own art (FakeFish / Undertow Games), so it is git-ignored and never committed.

Usage: python -I -B tools/make_preview.py [<Barotrauma install dir>] [--out <file>]
Needs Pillow. The install folder defaults to BAROTRAUMA_DIR, then the standard Steam folders. The default
output is docs/workshop/preview.png.
"""

from __future__ import annotations

import argparse
import os
import sys
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow is required: python -m pip install Pillow")

REPO_DIR = Path(__file__).resolve().parent.parent
ITEM_FILE = REPO_DIR / "LargeDivingSuitLocker" / "Items" / "largedivingsuitlocker.xml"
DEFAULT_OUT = REPO_DIR / "docs" / "workshop" / "preview.png"
FONT_FILE = Path("C:/Windows/Fonts/bahnschrift.ttf")

SIZE = 512
MAX_BYTES = 1_000_000
LOCKER_HEIGHT = 262
LOCKER_TOP = 22
TITLE_LINES = (("LARGE DIVING SUIT", (238, 226, 200)), ("LOCKER", (150, 255, 200)))
SUBTITLE = "five suits \u00b7 refills oxygen"
SUBTITLE_COLOR = (120, 137, 135)
GRADIENT_TOP = (13, 37, 45)
GRADIENT_BOTTOM = (4, 11, 16)

Rect = tuple[int, int, int, int]


def find_game_dir(argv: Sequence[str]) -> Path:
    """Return the Barotrauma install folder from the command line, BAROTRAUMA_DIR or a Steam default."""
    candidates = list(argv)
    if os.environ.get("BAROTRAUMA_DIR"):
        candidates.append(os.environ["BAROTRAUMA_DIR"])
    candidates += [
        "C:/Program Files (x86)/Steam/steamapps/common/Barotrauma",
        "D:/Steam Library/steamapps/common/Barotrauma",
        "D:/SteamLibrary/steamapps/common/Barotrauma",
    ]
    for candidate in candidates:
        if (Path(candidate) / "Content" / "Items" / "Containers" / "containers.xml").is_file():
            return Path(candidate)
    sys.exit("Barotrauma install not found; pass its folder or set BAROTRAUMA_DIR.")


def parse_rect(text: str) -> Rect:
    """Parse a "x,y,w,h" sourcerect attribute."""
    x, y, w, h = (int(part) for part in text.split(","))
    return x, y, w, h


def parse_offset(text: str | None) -> tuple[int, int]:
    """Parse an "x,y" offset attribute; a missing one is 0,0."""
    if text is None:
        return 0, 0
    x, y = (int(part) for part in text.split(","))
    return x, y


def draw_locker(game_dir: Path) -> Image.Image:
    """Compose the locker body and its five frames as one RGBA image, at the item's native size."""
    item = ET.parse(ITEM_FILE).getroot().find("Item")
    if item is None:
        sys.exit(f"No Item element in {ITEM_FILE}")
    body = item.find("Sprite")
    frames = item.findall("DecorativeSprite")
    if body is None or not frames:
        sys.exit(f"{ITEM_FILE} has no Sprite or DecorativeSprite elements")
    texture_path = game_dir / body.attrib["texture"]
    if not texture_path.is_file():
        sys.exit(f"Texture not found: {texture_path}")
    with Image.open(texture_path) as texture:
        sheet = texture.convert("RGBA")

    body_rect = parse_rect(body.attrib["sourcerect"])
    body_image = sheet.crop((body_rect[0], body_rect[1], body_rect[0] + body_rect[2], body_rect[1] + body_rect[3]))
    centre_x, centre_y = body_rect[2] / 2, body_rect[3] / 2
    for frame in frames:
        x, y, w, h = parse_rect(frame.attrib["sourcerect"])
        frame_image = sheet.crop((x, y, x + w, y + h))
        offset_x, offset_y = parse_offset(frame.attrib.get("offset"))
        # The five offsets are symmetric about the body centre, so the sign convention of y does not matter.
        position = (round(centre_x - w / 2 + offset_x), round(centre_y - h / 2 - offset_y))
        body_image.alpha_composite(frame_image, position)
    return body_image


def make_background() -> Image.Image:
    """Return the vertical dark gradient."""
    image = Image.new("RGB", (SIZE, SIZE))
    pixels = ImageDraw.Draw(image)
    for row in range(SIZE):
        t = row / (SIZE - 1)
        colour = tuple(round(a + (b - a) * t) for a, b in zip(GRADIENT_TOP, GRADIENT_BOTTOM, strict=True))
        pixels.line([(0, row), (SIZE, row)], fill=colour)
    return image


def load_font(size: int, variation: bytes) -> ImageFont.FreeTypeFont:
    """Open bahnschrift at a size and named weight."""
    if not FONT_FILE.is_file():
        sys.exit(f"Font not found: {FONT_FILE}")
    font = ImageFont.truetype(str(FONT_FILE), size)
    font.set_variation_by_name(variation)
    return font


def draw_centred(
    draw: ImageDraw.ImageDraw,
    text: str,
    centre_y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    """Draw one line of text centred on the image, with its vertical middle at centre_y."""
    draw.text((SIZE / 2, centre_y), text, font=font, fill=fill, anchor="mm")


def make_preview(game_dir: Path) -> Image.Image:
    """Return the finished 512x512 preview."""
    image = make_background().convert("RGBA")
    locker = draw_locker(game_dir)
    width = round(locker.width * LOCKER_HEIGHT / locker.height)
    locker = locker.resize((width, LOCKER_HEIGHT), Image.Resampling.LANCZOS)
    shadow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    half = width / 2 + 6
    floor = LOCKER_TOP + LOCKER_HEIGHT
    ImageDraw.Draw(shadow).ellipse((SIZE / 2 - half, floor - 6, SIZE / 2 + half, floor + 12), fill=(0, 0, 0, 110))
    image.alpha_composite(shadow)
    image.alpha_composite(locker, (round((SIZE - width) / 2), LOCKER_TOP))

    draw = ImageDraw.Draw(image)
    title_font = load_font(44, b"Regular")
    for index, (text, colour) in enumerate(TITLE_LINES):
        draw_centred(draw, text, 346 + index * 50, title_font, colour)
    draw_centred(draw, SUBTITLE, 464, load_font(22, b"Regular"), SUBTITLE_COLOR)
    return image.convert("RGB")


def main(argv: Sequence[str]) -> int:
    """Write the preview and check the game's limits on it (512x512, under 1 MB)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("game_dir", nargs="?", help="Barotrauma install folder")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output PNG (default: docs/workshop/preview.png)")
    args = parser.parse_args(argv)

    game_dir = find_game_dir([args.game_dir] if args.game_dir else [])
    image = make_preview(game_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.out, optimize=True)
    size = args.out.stat().st_size
    if image.size != (SIZE, SIZE) or size >= MAX_BYTES:
        print(f"FAIL preview is {image.size[0]}x{image.size[1]}, {size} bytes")
        return 1
    print(f"OK wrote {args.out} ({SIZE}x{SIZE}, {size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
