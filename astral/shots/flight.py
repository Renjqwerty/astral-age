"""Shot 4 - Sigil Flight: the traveller rides the light through space."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import hooded_figure, starfield_layer
from ..noise import PALETTES, nebula
from ..util import H, W, add, composite, font, glow, new_layer, radial
from .base import Shot

_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=58, palette=PALETTES["ember"], warp=2.2, octaves=5)
    return _BACKDROP


class SigilFlight(Shot):
    start, end, title = 22.5, 30.0, "Sigil Flight"

    def draw(self, frame, t):
        lt = self.local(t)
        dur = self.end - self.start
        p = lt / dur
        frame[:] = backdrop().copy() * 1.1
        # the camera banks: the whole sky rolls a little
        roll = 10 * math.sin(lt * 0.9)
        frame = np.clip(frame * (0.95 + 0.1 * math.sin(lt * 1.7)), 0, 1)
        cx, cy = W * 0.5, H * 0.45
        # speed streaks radiating from the centre: they lengthen as we go
        sl = new_layer()
        sd = ImageDraw.Draw(sl)
        rng = np.random.default_rng(5)
        for i in range(110):
            a = rng.uniform(0, 2 * math.pi) + roll * 0.01
            r0 = rng.uniform(50, 380)
            speed = rng.uniform(600, 1300)
            r1 = r0 + speed * (0.30 + 0.85 * p)
            alpha = int(90 + 130 * (0.5 + 0.5 * math.sin(i + lt * 7)))
            sd.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 1.7),
                     (cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 1.7)],
                    fill=(255, 215, 185, alpha), width=int(rng.choice([1, 1, 2, 3])))
        frame = add(frame, glow(sl, 10, 1.4), 0.85)
        frame = add(frame, sl, 0.75)
        frame = add(frame, starfield_layer(120, W, H, seed=21,
                     twinkle={i: 0.3 + 0.7 * abs(math.sin(lt * 2 + i)) for i in range(120)}), 0.7)
        # a great sigil wheel turning behind
        wl = new_layer()
        wd = ImageDraw.Draw(wl)
        r = 380
        for k, (rr, aa, ww) in enumerate(((1.0, 205, 5), (0.72, 150, 3), (0.45, 120, 2))):
            dirn = 1 if k % 2 else -1
            wd.arc([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr],
                   start=int(lt * 150 * dirn) % 360, end=(int(lt * 150 * dirn) % 360) + 300,
                   fill=(255, 205, 175, aa), width=ww)
        gf = font("serif", 44)
        for i in range(12):
            a = i * math.pi / 6 - lt * 1.5
            wd.text((cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86),
                    "✦◈✧⋆"[i % 4], font=gf, anchor="mm", fill=(255, 215, 195, 190))
        # a triangle inscribed, turning the other way
        tri = [(cx + math.cos(-math.pi / 2 + i * 2 * math.pi / 3 - lt * 1.1) * r * 0.62,
                cy + math.sin(-math.pi / 2 + i * 2 * math.pi / 3 - lt * 1.1) * r * 0.62)
               for i in range(3)]
        wd.polygon(tri, outline=(255, 195, 165, 170), width=4)
        frame = add(frame, glow(wl, 22, 1.5), 0.95)
        frame = add(frame, wl, 0.85)
        # the traveller flying, seen from behind and below, rising through
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        fy = H * 0.76 - 80 * p
        hooded_figure(fd, W * 0.5, fy, height=H * 0.46, facing=0.0,
                      rim=(255, 215, 185, 255), turn=1.0,
                      eye_glow=(255, 205, 165, 255), staff=True)
        frame = add(frame, glow(fl, 18, 1.3), 0.65)
        frame = composite(frame, fl)
        # a comet trail below the traveller
        tl = new_layer()
        td = ImageDraw.Draw(tl)
        for i in range(30):
            ty = fy + H * 0.09 + i * 10
            tw = (30 - i) * 2.4
            td.ellipse([W / 2 - tw, ty - 4, W / 2 + tw, ty + 4],
                       fill=(255, 185 - i * 3, 125 + i * 2, int(130 * (1 - i / 30))))
        frame = add(frame, glow(tl, 16, 1.2), 0.75)
        frame = add(frame, tl, 0.65)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
