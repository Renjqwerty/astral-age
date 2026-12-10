"""Read a still or sheet numerically: is it black, flat, sharp, colourful?

usage: python tools/inspect.py previews/*.png
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image


def stats(path: str) -> dict:
    img = Image.open(path).convert("RGB")
    a = np.asarray(img, dtype=np.float32) / 255.0
    lum = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    # edge detail: mean absolute gradient
    gy = np.abs(np.diff(lum, axis=0)).mean()
    gx = np.abs(np.diff(lum, axis=1)).mean()
    # colourfulness (Hasler & Süsstrunk)
    rg = a[..., 0] - a[..., 1]
    yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    colourful = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))
    # channel spread: how much of the frame is near-black
    dark = float((lum < 0.02).mean())
    clip = float((lum > 0.98).mean())
    return {
        "path": path,
        "size": img.size,
        "mean": float(lum.mean()),
        "std": float(lum.std()),
        "p5": float(np.percentile(lum, 5)),
        "p95": float(np.percentile(lum, 95)),
        "edge": float((gx + gy) / 2),
        "colour": colourful,
        "dark_share": dark,
        "clip_share": clip,
    }


def verdict(s: dict) -> list[str]:
    out = []
    if s["mean"] < 0.04:
        out.append("BLACK-ish frame")
    if s["std"] < 0.02:
        out.append("FLAT frame")
    if s["edge"] < 0.004:
        out.append("NO detail")
    if s["clip_share"] > 0.25:
        out.append("over-bright")
    if s["dark_share"] > 0.8:
        out.append("mostly black")
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        s = stats(p)
        v = verdict(s)
        print(f"{s['path']:<22} mean={s['mean']:.3f} std={s['std']:.3f} "
              f"p5={s['p5']:.3f} p95={s['p95']:.3f} edge={s['edge']:.4f} "
              f"colour={s['colour']:.3f} dark={s['dark_share']:.2f} clip={s['clip_share']:.2f}"
              + ("  << " + ", ".join(v) if v else ""))
