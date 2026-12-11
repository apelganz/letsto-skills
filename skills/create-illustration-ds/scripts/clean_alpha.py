#!/usr/bin/env python3
"""Clean the transparency of a generated illustration.

Image generators leave a faint semi-transparent haze on the background and
make the object slightly see-through. This script fixes only the alpha
channel: nearly transparent pixels become fully transparent, nearly opaque
pixels become fully opaque, and a narrow smooth ramp is kept on the edge.
Colours are not changed. The source file is not overwritten.

Usage:
    python3 clean_alpha.py picture.png            -> picture-clean.png
    python3 clean_alpha.py picture.png result.png
"""
import sys
from pathlib import Path

LOW = 96    # alpha at or below this becomes fully transparent
HIGH = 200  # alpha at or above this becomes fully opaque


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    try:
        from PIL import Image
    except ImportError:
        print("Pillow is not installed. Run: python3 -m pip install pillow", file=sys.stderr)
        return 1

    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) == 3 else src.with_name(src.stem + "-clean.png")
    if dst.resolve() == src.resolve():
        print("Refusing to overwrite the source file; give a different output name.", file=sys.stderr)
        return 2

    image = Image.open(src)
    if "A" not in image.getbands() and "transparency" not in image.info:
        print(
            "This image has no transparency at all (solid background). "
            "Cleaning cannot remove a solid background; nothing was written.",
            file=sys.stderr,
        )
        return 3

    image = image.convert("RGBA")
    alpha = image.getchannel("A")
    before = alpha.histogram()
    total = image.width * image.height

    lut = [
        0 if a <= LOW else 255 if a >= HIGH else round((a - LOW) * 255 / (HIGH - LOW))
        for a in range(256)
    ]
    image.putalpha(alpha.point(lut))
    image.save(dst)

    hazy = sum(before[1:LOW + 1]) * 100 / total
    print(f"Saved: {dst}")
    print(f"Haze removed from {hazy:.1f}% of the picture.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
