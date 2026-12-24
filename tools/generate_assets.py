"""Create the app icon and Asset Catalog metadata.

The icon is deliberately simple: an off-white canvas, a near-black rounded
square, and a single large Song-style 「历」 character.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "MonoCalendar" / "Resources" / "Assets.xcassets"
FONT_CANDIDATES = [
    "C:/Windows/Fonts/STSONG.TTF",
    "C:/Windows/Fonts/simsun.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
]


def find_font() -> str:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    raise FileNotFoundError("No Song-style CJK font found for the icon")


def draw_centered(draw: ImageDraw.ImageDraw, center: tuple[int, int], text: str, font: ImageFont.FreeTypeFont, fill: str) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    width = box[2] - box[0]
    height = box[3] - box[1]
    draw.text(
        (center[0] - width / 2 - box[0], center[1] - height / 2 - box[1]),
        text,
        font=font,
        fill=fill,
    )


def make_icon() -> Image.Image:
    image = Image.new("RGB", (1024, 1024), "#F7F7F2")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((132, 132, 892, 892), radius=172, fill="#090909")
    font = ImageFont.truetype(find_font(), 530)
    draw_centered(draw, (512, 520), "历", font, "#F7F7F2")
    return image


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    write_json(ASSETS / "Contents.json", {"info": {"author": "xcode", "version": 1}})
    icon_set = ASSETS / "AppIcon.appiconset"
    icon_set.mkdir(parents=True, exist_ok=True)
    make_icon().save(icon_set / "AppIcon-1024.png", format="PNG")
    write_json(
        icon_set / "Contents.json",
        {
            "images": [
                {
                    "filename": "AppIcon-1024.png",
                    "idiom": "universal",
                    "platform": "ios",
                    "size": "1024x1024",
                }
            ],
            "info": {"author": "xcode", "version": 1},
        },
    )
    accent = ASSETS / "AccentColor.colorset"
    accent.mkdir(parents=True, exist_ok=True)
    write_json(
        accent / "Contents.json",
        {
            "colors": [
                {
                    "idiom": "universal",
                    "color": {
                        "color-space": "srgb",
                        "components": {
                            "alpha": "1.000",
                            "red": "0.043",
                            "green": "0.043",
                            "blue": "0.043",
                        },
                    },
                },
                {
                    "idiom": "universal",
                    "appearances": [{"appearance": "luminosity", "value": "dark"}],
                    "color": {
                        "color-space": "srgb",
                        "components": {
                            "alpha": "1.000",
                            "red": "0.961",
                            "green": "0.961",
                            "blue": "0.949",
                        },
                    },
                },
            ],
            "info": {"author": "xcode", "version": 1},
        },
    )
    print("Generated", ASSETS)


if __name__ == "__main__":
    main()
