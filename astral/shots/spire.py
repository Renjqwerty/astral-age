"""Shot 3 - Crystal Spire: a floating crystal answers the staff."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import crystal, hooded_figure, starfield_layer
from ..noise import PALETTES, nebula
from ..util import H, W, add, composite, glow, new_layer, radial
from .base import Shot

_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=41, palette=PALETTES["gold"], warp=1.2, octaves=5)
    return _BACKDROP


class CrystalSpire(Shot):
    start, end, title = 15.0, 22.5, "Crystal Spire"

    def draw(self, frame, t):
        lt = self.local(t)
        p = lt / (self.end - self.start)
        frame[:] = backdrop().copy() * 1.05
        frame = add(frame, starfield_layer(140, W, H, seed=13,
                     twinkle={i: 0.4 + 0.6 * abs(math.sin(lt + i)) for i in range(140)}), 0.7)
        cx, cy = W * 0.5, H * 0.38
        # the spire: a tall crystal that breathes and drifts across the frame
        rise = min(p * 1.4, 1.0)
        s = 190 + 26 * math.sin(lt * 1.3)
        clx = cx + 40 * math.sin(lt * 0.8)
        cly = cy - 60 * rise
        cl = new_layer()
        cd = ImageDraw.Draw(cl)
        crystal(cd, clx, cly, s, hue=(0.95, 0.72, 0.52), facets=8, rot=lt * 0.9)
        # orbiting shards
        for i in range(9):
            a = i * 2 * math.pi / 9 + lt * 1.1
            rr = s * (2.0 + 0.35 * math.sin(lt + i))
            ox, oy = clx + math.cos(a) * rr, cly + math.sin(a) * rr * 0.55
            sz = s * (0.10 + 0.05 * math.sin(i + lt))
            cd.polygon([(ox, oy - sz * 1.8), (ox + sz, oy), (ox, oy + sz * 1.8), (ox - sz, oy)],
                       fill=(255, 205, 160, 220))
        frame = add(frame, glow(cl, 30, 1.15), 0.75)
        frame = add(frame, cl, 0.85)
        # light beams down onto the traveller
        bl = new_layer()
        bd = ImageDraw.Draw(bl)
        beam = min(p * 2.0, 1.0)
        for k in (-1, 0, 1):
            bd.polygon([(cx + k * 30 - 12, cy + s * 1.5), (cx + k * 30 + 12, cy + s * 1.5),
                        (cx + k * 130 + 100, H * 0.97), (cx + k * 130 - 100, H * 0.97)],
                       fill=(255, 190, 130, int(30 * beam)))
        frame = add(frame, glow(bl, 24, 1.2), 0.9)
        # the traveller, staff raised
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        hooded_figure(fd, W * 0.5, H * 0.80, height=H * 0.50, facing=0.6,
                      rim=(255, 225, 175, 255), eye_glow=(255, 232, 165, 255), turn=0.0)
        frame = add(frame, glow(fl, 16, 1.2), 0.55)
        frame = composite(frame, fl)
        # spark motes rising
        ml = new_layer()
        md = ImageDraw.Draw(ml)
        for i in range(50):
            my = (H * 0.95 - ((lt * 110 + i * 41) % (H * 0.62)))
            mx = cx + math.sin(i * 2.3 + lt) * 280 * (0.4 + 0.6 * (i % 3) / 2)
            r = 1 + (i % 3)
            md.ellipse([mx - r, my - r, mx + r, my + r], fill=(255, 225, 165, 170))
        frame = add(frame, glow(ml, 8, 1.3), 0.9)
        frame = add(frame, ml, 0.7)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
