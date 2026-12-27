"""Render the collector's badge messages as PNGs for the public Gist."""

import argparse
import json
import math
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin


def render_badge(label: str, message: str, output: Path) -> None:
    scale = 2
    height = 20 * scale
    padding = 6 * scale
    font_path = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans.ttf"
    font = ImageFont.truetype(str(font_path), 11 * scale)
    label_width = math.ceil(font.getlength(label)) + 2 * padding
    width = label_width + math.ceil(font.getlength(message)) + 2 * padding

    badge = Image.new("RGBA", (width, height), "#555555")
    draw = ImageDraw.Draw(badge)
    draw.rectangle((label_width, 0, width - 1, height - 1), fill="#007ec6")
    draw.text((padding, height / 2), label, font=font, fill="white", anchor="lm")
    draw.text((label_width + padding, height / 2), message, font=font, fill="white", anchor="lm")

    mask = Image.new("L", badge.size)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width - 1, height - 1), radius=3 * scale, fill=255
    )
    badge.putalpha(mask)
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Description", f"{label}: {message}")
    badge.save(output, pnginfo=metadata)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    badges = json.loads(args.snapshot.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name in ("clones", "views", "installs"):
        badge = badges[name]
        render_badge(badge["label"], badge["message"], args.output_dir / f"{name}.png")
