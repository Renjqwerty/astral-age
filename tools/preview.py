"""Render a handful of preview stills at chosen frame numbers.

usage: python tools/preview.py 30 90 150 ...   (writes previews/fNNNN.png)
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

from astral.shots import make_shots
from astral.video import DURATION, FPS, H, W


def main(frames: list[int]):
    os.makedirs("previews", exist_ok=True)
    shots = make_shots(DURATION)
    for i in sorted(set(frames)):
        t = i / FPS
        frame = np.zeros((H, W, 3), dtype=np.float32)
        for shot in shots:
            if shot.covers(t):
                frame = shot.draw(frame, t)
        frame = np.clip(frame, 0, 1)
        img = Image.fromarray((frame * 255 + 0.5).astype(np.uint8))
        img.resize((270, 480), Image.LANCZOS).save(f"previews/f{i:04d}.png")
        print("saved", i, f"t={t:.2f}s")


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
