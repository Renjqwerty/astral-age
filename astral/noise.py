"""A seeded nebula: domain-warped fractal noise, coloured by a palette."""
from __future__ import annotations

import numpy as np


def _value_noise(h: int, w: int, cells: int, rng: np.random.Generator) -> np.ndarray:
    """Smooth value noise by upsampling a small random grid bilinearly."""
    g = rng.random((cells + 1, cells + 1)).astype(np.float32)
    ys = np.linspace(0, cells, h, dtype=np.float32)
    xs = np.linspace(0, cells, w, dtype=np.float32)
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    y1 = np.minimum(y0 + 1, cells)
    x1 = np.minimum(x0 + 1, cells)
    top = g[y0][:, x0] * (1 - fx) + g[y0][:, x1] * fx
    bot = g[y1][:, x0] * (1 - fx) + g[y1][:, x1] * fx
    return top * (1 - fy) + bot * fy


def fbm(h: int, w: int, octaves: int, rng: np.random.Generator, base: int = 4) -> np.ndarray:
    out = np.zeros((h, w), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        out += amp * _value_noise(h, w, base * (2 ** o), rng)
        total += amp
        amp *= 0.5
    return out / total


def nebula(h: int, w: int, seed: int, palette, warp: float = 1.0, octaves: int = 5) -> np.ndarray:
    """An RGB nebula cloud (h, w, 3) in 0..1.

    palette is a list of RGB tuples (0..1), low density first.
    """
    rng = np.random.default_rng(seed)
    h2, w2 = max(h // 3, 8), max(w // 3, 8)  # noise at a third of the size, then upsample
    n1 = fbm(h2, w2, octaves, rng)
    n2 = fbm(h2, w2, octaves, rng)
    n3 = fbm(h2, w2, octaves, rng)
    # domain warp n1 by n2/n3
    warp_y = ((n2 - 0.5) * warp * h2).astype(np.int32)
    warp_x = ((n3 - 0.5) * warp * w2).astype(np.int32)
    yy, xx = np.mgrid[0:h2, 0:w2]
    yy = np.clip(yy + warp_y, 0, h2 - 1)
    xx = np.clip(xx + warp_x, 0, w2 - 1)
    dens = n1[yy, xx]
    dens = (dens - dens.min()) / (np.ptp(dens) + 1e-6)
    # a few bright knots
    dens = dens ** 1.6
    pal = np.array(palette, dtype=np.float32)
    pos = dens * (len(pal) - 1)
    i0 = np.floor(pos).astype(int)
    i1 = np.minimum(i0 + 1, len(pal) - 1)
    f = (pos - i0)[..., None]
    rgb = pal[i0] * (1 - f) + pal[i1] * f
    rgb = rgb * (0.15 + 0.85 * dens[..., None])
    # upsample to full size
    out = np.array(
        [np.array(c, dtype=np.float32) for c in [rgb]],
        dtype=np.float32,
    )[0]
    from PIL import Image

    img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB")
    img = img.resize((w, h), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


PALETTES = {
    "violet": [(0.02, 0.0, 0.08), (0.18, 0.05, 0.42), (0.55, 0.15, 0.75), (0.95, 0.45, 0.85), (1.0, 0.85, 0.95)],
    "teal": [(0.0, 0.02, 0.06), (0.0, 0.22, 0.35), (0.05, 0.55, 0.62), (0.35, 0.9, 0.85), (0.9, 1.0, 0.95)],
    "ember": [(0.04, 0.0, 0.02), (0.35, 0.06, 0.12), (0.75, 0.2, 0.25), (1.0, 0.55, 0.3), (1.0, 0.9, 0.6)],
    "gold": [(0.03, 0.0, 0.05), (0.25, 0.08, 0.3), (0.6, 0.25, 0.45), (1.0, 0.6, 0.35), (1.0, 0.95, 0.7)],
}
