"""Draw the account's profile picture: a star sigil in code.

A square 512x512 PNG: a violet nebula, a seven-pointed star of light and a
ring of glyphs, the same language as the pilot's sheet.

usage: python tools/avatar.py [out.png]
"""
from __future__ import annotations

import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 512


def main(out: str = "avatar.png"):
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cx = cy = S / 2
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (S / 2)
    # a violet-to-teal wash, brighter in the middle
    img = np.zeros((S, S, 3), dtype=np.float32)
    img[..., 0] = 0.10 + 0.45 * (1 - d) * 1.0
    img[..., 1] = 0.05 + 0.30 * (1 - d) * 0.8
    img[..., 2] = 0.22 + 0.60 * (1 - d) * 1.0
    # speckled stars
    stars = rng.random((S, S)) > 0.9985
    img[stars] += 0.9
    base = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")

    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    # the ring
    r = S * 0.36
    for k, (rr, a, wd) in enumerate(((1.0, 210, 3), (0.78, 130, 1), (1.16, 80, 1))):
        dr.arc([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr],
               start=20 + k * 40, end=320 - k * 30, fill=(220, 200, 255, a), width=wd)
    # glyphs around it
    for i in range(14):
        a = i * 2 * math.pi / 14
        gx, gy = cx + math.cos(a) * r * 1.02, cy + math.sin(a) * r * 1.02
        dr.text((gx, gy), "✦✧⋆◈"[i % 4], fill=(235, 220, 255, 200), anchor="mm")
    # the seven-pointed star
    pts_out, pts_in = [], []
    for i in range(14):
        a = -math.pi / 2 + i * math.pi / 7
        rad = S * 0.30 if i % 2 == 0 else S * 0.12
        (pts_out if i % 2 == 0 else pts_in).append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    star = []
    for i in range(14):
        a = -math.pi / 2 + i * math.pi / 7
        rad = S * 0.30 if i % 2 == 0 else S * 0.12
        star.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    dr.polygon(star, outline=(255, 240, 255, 235), width=4)
    # a bright heart
    for rr, a in ((26, 120), (14, 200), (6, 255)):
        dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 245, 255, a))

    glow = layer.filter(ImageFilter.GaussianBlur(14))
    base = Image.alpha_composite(base.convert("RGBA"), glow).convert("RGB")
    base = Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")
    base.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "avatar.png")
