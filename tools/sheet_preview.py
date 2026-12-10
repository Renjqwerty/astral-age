"""Render the 8 moments the sheet samples, as a sheet, without the video.

The sheet takes its stills at (i + 0.5) * D / 8, D the video's duration, so
this draws exactly those frames and tiles them the way the bounty's ffmpeg
command does. It lets the look be checked in seconds instead of a full render.

usage: python tools/sheet_preview.py [out.jpg]
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image

from astral.shots import make_shots
from astral.util import grade
from astral.video import DURATION, FPS, H, W

TW, TH, PAD = 248, 441, 4


def main(out: str = "sheet-preview.jpg"):
    shots = make_shots(DURATION)
    sheet = Image.new("RGB", (4 * TW + 5 * PAD, 2 * TH + 3 * PAD), (0, 0, 0))
    for i in range(8):
        t = (i + 0.5) * DURATION / 8
        frame = np.zeros((H, W, 3), dtype=np.float32)
        for shot in shots:
            if shot.covers(t):
                frame = shot.draw(frame, t)
        frame = np.clip(frame, 0, 1)
        frame = grade(frame, seed=i)
        img = Image.fromarray((frame * 255 + 0.5).astype(np.uint8))
        img = img.resize((TW, TH), Image.LANCZOS)
        x = PAD + (i % 4) * (TW + PAD)
        y = PAD + (i // 4) * (TH + PAD)
        sheet.paste(img, (x, y))
        print(f"still {i} at t={t:.2f}s")
    sheet.save(out, quality=95)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sheet-preview.jpg")
