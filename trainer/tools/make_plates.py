#!/usr/bin/env python3
"""Turn the raw generated plates (art-src/*.png) into the trainer's duotone
phosphor risograph banners (static/art/dayNN.png).

Usage: python3 tools/make_plates.py
"""
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art-src"
OUT = ROOT / "static" / "art"

# final plate: native 16:9, displayed at 100% column width (no cropping)
W, H = 1280, 720

# 4-ink phosphor ramp (matches style.css: --bg, deep olive, mid, --acc)
PALETTE = [(11, 13, 13), (46, 64, 38), (122, 158, 70), (184, 240, 94)]

PLATES = {
    "day01": "day01.png",
    "day02": "day02.png",
    "day03": "day03.png",
    "day04": "day04.png",
    "day05": "day05.png",
    "day06": "day06.png",
    "day07": "day07.png",
}


def palette_image() -> Image.Image:
    pal = Image.new("P", (1, 1))
    flat = []
    for rgb in PALETTE:
        flat.extend(rgb)
    flat += [0, 0, 0] * (256 - len(PALETTE))
    pal.putpalette(flat)
    return pal


def make(src: Path, dst: Path) -> None:
    im = Image.open(src).convert("L")
    # keep the full 16:9 composition: the subjects run edge to edge vertically
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.5))
    im = ImageOps.autocontrast(im, cutoff=(1, 1))
    # crush the noise floor so the background lands on true #0b0d0d
    im = im.point(lambda v: 0 if v < 30 else min(255, round((v - 30) * 255 / 225)))
    im = ImageOps.colorize(im, black=(11, 13, 13), white=(184, 240, 94))
    q = im.quantize(palette=palette_image(), dither=Image.Dither.FLOYDSTEINBERG)
    dst.parent.mkdir(parents=True, exist_ok=True)
    q.save(dst, optimize=True)
    print(f"{dst.name}: {dst.stat().st_size / 1024:.0f} KB")


def main() -> int:
    missing = [k for k, v in PLATES.items() if not (SRC / v).exists()]
    if missing:
        return print(f"missing sources in art-src/: {missing}") or 1
    for key, fname in PLATES.items():
        make(SRC / fname, OUT / fname)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
