"""Read a keyframes.jpg sheet tile by tile, as the judge sees it.

Each tile is 248x441 inside a 4x2 grid with 4 px padding.  For every tile it
reports brightness, contrast, colourfulness, where the brightest region sits
(its focal point) and how different it is from the tile before it (variety).

usage: python tools/sheetstats.py keyframes.jpg
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image

TW, TH, PAD = 248, 441, 4


def tiles(sheet: Image.Image):
    """Cut the sheet into its 8 tiles.

    The tile filter drops the padding at the right and bottom edges, so the
    sheet can be a few pixels short of 4*248+5*4: take each tile from the
    stride's origin and clip it to what the sheet holds.
    """
    a = np.asarray(sheet.convert("RGB"), dtype=np.float32) / 255.0
    h, w = a.shape[:2]
    for r in range(2):
        for c in range(4):
            y = PAD + r * (TH + PAD)
            x = PAD + c * (TW + PAD)
            t = a[y:min(y + TH, h), x:min(x + TW, w)]
            yield r * 4 + c, t


def tile_stats(t: np.ndarray) -> dict:
    th, tw = t.shape[:2]
    lum = t[..., 0] * 0.299 + t[..., 1] * 0.587 + t[..., 2] * 0.114
    rg = t[..., 0] - t[..., 1]
    yb = 0.5 * (t[..., 0] + t[..., 1]) - t[..., 2]
    colour = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2))
    # focal point: centroid of the brightest 2% of pixels
    thr = np.percentile(lum, 98)
    ys, xs = np.nonzero(lum >= thr)
    fy = float(ys.mean() / th) if len(ys) else 0.5
    fx = float(xs.mean() / tw) if len(xs) else 0.5
    # top third vs rest: does the opening carry a subject high up?
    top = lum[: th // 3].mean()
    mid = lum[th // 3: 2 * th // 3].mean()
    bot = lum[2 * th // 3:].mean()
    gy = np.abs(np.diff(lum, axis=0)).mean()
    gx = np.abs(np.diff(lum, axis=1)).mean()
    return dict(mean=float(lum.mean()), std=float(lum.std()),
                p95=float(np.percentile(lum, 95)), colour=colour,
                edge=float((gx + gy) / 2), fx=fx, fy=fy,
                top=float(top), mid=float(mid), bot=float(bot))


def pad_to(t: np.ndarray, shape) -> np.ndarray:
    """Pad a tile to shape with black, the colour of the sheet's gaps."""
    out = np.zeros(shape, dtype=t.dtype)
    h = min(t.shape[0], shape[0])
    w = min(t.shape[1], shape[1])
    out[:h, :w] = t[:h, :w]
    return out


def main(path: str):
    sheet = Image.open(path)
    print(f"sheet {sheet.size[0]}x{sheet.size[1]}")
    prev = None
    for i, t in tiles(sheet):
        s = tile_stats(t)
        diff = float(np.abs(t - pad_to(prev, t.shape)).mean()) if prev is not None else 0.0
        prev = t
        print(f"still {i}: mean={s['mean']:.3f} std={s['std']:.3f} p95={s['p95']:.3f} "
              f"colour={s['colour']:.3f} edge={s['edge']:.4f} focus=({s['fx']:.2f},{s['fy']:.2f}) "
              f"bands={s['top']:.2f}/{s['mid']:.2f}/{s['bot']:.2f} vs-prev={diff:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "keyframes.jpg")
