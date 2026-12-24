#!/usr/bin/env python3
"""Turn the raw AI-rendered motion plates (art-src/dayNN_motion.mp4) into the
seamless ping-pong loops the app serves (static/art/dayNN.mp4).

Usage: python3 tools/make_motion_plates.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art-src"
OUT = ROOT / "static" / "art"

DAYS = ["day01", "day02", "day03", "day04", "day05", "day06", "day07"]


def build(src: Path, dst: Path) -> None:
    # forward + reversed = seamless loop, no jump cut at the wrap
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", str(src),
        "-filter_complex", "[0:v]reverse[r];[0:v][r]concat=n=2:v=1:a=0[v]",
        "-map", "[v]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "25",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
        str(dst),
    ]
    subprocess.run(cmd, check=True)
    print(f"{dst.name}: {dst.stat().st_size / 1024:.0f} KB")


def main() -> int:
    built = 0
    for day in DAYS:
        src = SRC / f"{day}_motion.mp4"
        if not src.exists():
            print(f"skip {day}: no {src.name}")
            continue
        build(src, OUT / f"{day}.mp4")
        built += 1
    return 0 if built else 1


if __name__ == "__main__":
    raise SystemExit(main())
