"""Shot 7 - The Traveller: a close portrait, the eyes lighting up."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import hooded_figure, starfield_layer
from ..noise import PALETTES, nebula
from ..util import H, W, add, composite, font, glow, new_layer, radial, segment
from .base import Shot

_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=104, palette=PALETTES["gold"], warp=1.6, octaves=5)
    return _BACKDROP


class Traveller(Shot):
    start, end, title = 45.0, 52.5, "The Traveller"

    def draw(self, frame, t):
        lt = self.local(t)
        p = lt / (self.end - self.start)
        frame[:] = backdrop().copy() * 0.95
        frame = add(frame, starfield_layer(120, W, H, seed=23,
                     twinkle={i: 0.4 + 0.6 * abs(math.sin(lt * 1.7 + i)) for i in range(120)}), 0.6)
        # a halo behind the head
        hl = new_layer()
        hd = ImageDraw.Draw(hl)
        cx, cy = W * 0.5, H * 0.42
        r = 260 + 30 * math.sin(lt * 1.4)
        for k, a in ((1.0, 60), (0.7, 100), (0.45, 160)):
            hd.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k],
                       fill=(255, 225, 180, int(a * min(p * 2 + 0.3, 1))))
        frame = add(frame, glow(hl, 30, 1.4), 0.8)
        frame = add(frame, hl, 0.6)
        # the traveller, filling the frame; the eyes come up as p rises
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        eyes = min(p * 1.8, 1.0)
        hooded_figure(fd, W * 0.5, H * 0.70, height=H * 0.62, facing=0.25 * math.sin(lt),
                      rim=(255, 230, 185, 255),
                      eye_glow=(255, int(190 + 60 * eyes), int(150 + 100 * eyes), 255),
                      turn=max(0.0, 0.35 - p * 0.35))
        frame = add(frame, glow(fl, 16, 1.2), 0.5)
        frame = composite(frame, fl)
        # small caption
        a = segment(lt, 3.0, 4.5)
        if a > 0:
            tl = new_layer()
            td = ImageDraw.Draw(tl)
            f = font("serif", 40)
            td.text((W / 2, H * 0.16), "THE TRAVELLER", font=f, anchor="mm",
                    fill=(255, 235, 200, int(200 * a)))
            frame = add(frame, glow(tl, 10, 1.1), 0.45)
            frame = composite(frame, tl)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
