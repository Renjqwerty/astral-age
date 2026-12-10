"""The cast drawn in code: the hooded traveller, the staff, the crystal."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .util import glow, new_layer, poly_star


def ink(col):
    """A PIL colour: floats 0..1 (a 3- or 4-tuple) or an int tuple, as ints."""
    out = []
    for c in col:
        if isinstance(c, float):
            out.append(int(max(0, min(255, round(c * 255 if c <= 1.0 else c)))))
        else:
            out.append(int(max(0, min(255, c))))
    if len(out) == 3:
        out.append(255)
    return tuple(out)



def hooded_figure(draw: ImageDraw.ImageDraw, cx: float, cy: float, height: float,
                  facing: float = 0.0, rim=(0.75, 0.85, 1.0, 255), robe=(0.05, 0.03, 0.09, 255),
                  eye_glow=(1.0, 0.7, 0.95, 255), turn: float = 0.0, staff: bool = True):
    """A cloaked traveller, shoulders and hood, drawn as a silhouette.

    facing: -1 left, 0 front, 1 right (shifts the hood and the robe's hem)
    turn: 0 front .. 1 fully turned away (hides the eyes)
    height: total figure height in pixels
    """
    h = height
    w = h * (0.64 if turn < 0.55 else 0.52)
    head_r = h * 0.15
    head_y = cy - h * 0.34
    # robe: a bell from the shoulders to the hem
    hem_w = w * 0.95
    shoulder_w = w * 0.62
    hem_y = cy + h * 0.5
    shoulder_y = head_y + head_r * 1.45
    sway = facing * w * 0.06
    pts = [
        (cx - hem_w / 2 + sway, hem_y),
        (cx - shoulder_w / 2, shoulder_y),
        (cx - head_r * 0.95, head_y + head_r * 0.55),
        (cx + head_r * 0.95, head_y + head_r * 0.55),
        (cx + shoulder_w / 2, shoulder_y),
        (cx + hem_w / 2 + sway, hem_y),
    ]
    pts = [(float(x), float(y)) for x, y in pts]
    # a slightly wavy hem
    hem = []
    n = 9
    for i in range(n + 1):
        x = cx - hem_w / 2 + sway + (hem_w / n) * i
        y = hem_y + math.sin(i * 1.7) * h * 0.012
        hem.append((float(x), float(y)))
    robe_pts = pts[:5] + list(reversed(hem)) + [pts[0]]
    draw.polygon(robe_pts, fill=ink(robe))
    # hood: an oval with a pointed crown
    hx = cx + facing * head_r * 0.35
    draw.polygon([
        (hx - head_r, head_y + head_r * 0.7),
        (hx - head_r * 0.85, head_y - head_r * 0.35),
        (hx, head_y - head_r * 1.25),
        (hx + head_r * 0.85, head_y - head_r * 0.35),
        (hx + head_r, head_y + head_r * 0.7),
    ], fill=ink(robe))
    # the hood's opening: a dark hollow, the face inside it
    ow, oh = head_r * 0.72, head_r * 0.85
    oy = head_y + head_r * 0.1
    draw.ellipse([hx - ow, oy - oh, hx + ow, oy + oh], fill=ink((0.01, 0.005, 0.02, 1.0)))
    if turn < 0.55:
        k = 1.0 - turn / 0.55
        # eyes: two soft stars of light
        ey = oy + oh * 0.05
        for dx in (-1, 1):
            ex = hx + dx * ow * 0.38
            r = head_r * 0.11 * (0.7 + 0.3 * k)
            draw.ellipse([ex - r, ey - r, ex + r, ey + r],
                         fill=ink((eye_glow[0] / 255, eye_glow[1] / 255, eye_glow[2] / 255, k)))
    # rim light on the hood and the shoulder
    draw.arc([hx - head_r * 1.02, head_y - head_r * 1.28, hx + head_r * 1.02, head_y + head_r * 0.8],
             start=200, end=340, fill=ink(rim), width=max(2, int(h * 0.012)))
    draw.arc([cx - shoulder_w / 2, shoulder_y - h * 0.02, cx + shoulder_w / 2, shoulder_y + h * 0.2],
             start=200, end=340, fill=ink(rim), width=max(1, int(h * 0.006)))
    if staff:
        sx = cx + w * 0.55
        sy0 = cy - h * 0.55
        sy1 = cy + h * 0.62
        draw.line([(sx, sy0), (sx + facing * w * 0.06, sy1)], fill=ink((0.35, 0.25, 0.4, 1.0)),
                  width=max(2, int(h * 0.016)))
        # the staff's head: a small star and a ring
        r = h * 0.05
        draw.ellipse([sx - r, sy0 - r, sx + r, sy0 + r], outline=ink((0.95, 0.8, 1.0, 1.0)),
                     width=max(1, int(h * 0.008)))
        draw.polygon(poly_star(sx, sy0, r * 1.25, r * 0.4, 4, rot=0), fill=ink((1.0, 0.95, 1.0, 1.0)))


def crystal(draw: ImageDraw.ImageDraw, cx, cy, size, hue=(0.6, 0.9, 1.0), facets: int = 6, rot: float = 0.0):
    """A cut crystal: a hexagonal shard with lit and shaded facets."""
    pts = []
    for i in range(facets):
        a = rot + i * 2 * math.pi / facets
        pts.append((cx + math.cos(a) * size, cy + math.sin(a) * size * 1.35))
    tip_top = (cx, cy - size * 1.9)
    tip_bot = (cx, cy + size * 1.9)
    for i in range(facets):
        a, b = pts[i], pts[(i + 1) % facets]
        shade = 0.45 + 0.55 * (0.5 + 0.5 * math.cos(i * 2 * math.pi / facets))
        col = tuple(int(min(255, c * 255 * shade)) for c in hue) + (255,)
        draw.polygon([a, b, tip_bot], fill=col)
        col2 = tuple(int(min(255, c * 255 * (shade * 0.8 + 0.2))) for c in hue) + (255,)
        draw.polygon([b, a, tip_top], fill=col2)


def starfield_layer(n: int, w: int, h: int, seed: int, twinkle: dict | None = None) -> Image.Image:
    """A layer of stars; twinkle maps a star index to its brightness 0..1."""
    rng = np.random.default_rng(seed)
    layer = new_layer(w, h)
    d = ImageDraw.Draw(layer)
    for i in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.choice([0.6, 0.9, 1.2, 1.8, 2.6], p=[0.35, 0.28, 0.18, 0.13, 0.06])
        b = (twinkle or {}).get(i, rng.uniform(0.35, 1.0))
        col = (int(255 * b), int(255 * b * rng.uniform(0.9, 1.0)), int(255 * b))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
    return layer


def soft_glow_layer(layer: Image.Image, radius: float, gain: float = 1.0) -> Image.Image:
    return glow(layer, radius, gain)


def ring(draw: ImageDraw.ImageDraw, cx, cy, r, width, fill, start=0, end=360):
    draw.arc([cx - r, cy - r, cx + r, cy + r], start=start, end=end, fill=fill, width=width)
