"""Shot 6 - Oracle Mask: a great face of light wakes behind the traveller."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import hooded_figure, poly_star, starfield_layer
from ..noise import PALETTES, nebula
from ..util import H, W, add, composite, font, glow, new_layer, radial, segment
from .base import Shot

_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=93, palette=PALETTES["teal"], warp=1.5, octaves=5)
    return _BACKDROP


class OracleMask(Shot):
    start, end, title = 37.5, 45.0, "Oracle Mask"

    def draw(self, frame, t):
        lt = self.local(t)
        p = lt / (self.end - self.start)
        frame[:] = backdrop().copy() * 1.1
        frame = add(frame, starfield_layer(150, W, H, seed=17,
                     twinkle={i: 0.4 + 0.6 * abs(math.sin(lt * 2 + i)) for i in range(150)}), 0.8)
        cx, cy = W * 0.5, H * 0.34
        # the mask: two great eyes and a crown, drawn as light
        ml = new_layer()
        md = ImageDraw.Draw(ml)
        wake = min(p * 1.6, 1.0)
        # crown of rays, symmetric about the centre
        for i in range(24):
            a = -math.pi + i * math.pi / 23 + math.sin(lt * 0.6) * 0.05
            l = (220 + 90 * math.sin(i * 1.7 + lt * 2)) * wake
            md.line([(cx + math.cos(a) * 170, cy + math.sin(a) * 170),
                     (cx + math.cos(a) * (170 + l), cy + math.sin(a) * (170 + l))],
                    fill=(180, 255, 245, 120), width=3)
        # eyes: almond shapes with a star pupil
        for side in (-1, 1):
            ex = cx + side * 105
            ey = cy + 30
            w2, h2 = 78, 34
            top = [(ex + u * w2, ey - math.sin((u + 1) / 2 * math.pi) * h2)
                   for u in [k / 12 * 2 - 1 for k in range(13)]]
            bottom = [(ex + u * w2, ey + math.sin((u + 1) / 2 * math.pi) * h2)
                      for u in [1 - k / 12 * 2 for k in range(13)]]
            md.polygon([(ex - w2, ey)] + top + [(ex + w2, ey)] + bottom,
                       fill=(190, 255, 248, 90))
            md.polygon(poly_star(ex, ey, 20 * (0.7 + 0.3 * wake), 7, 6, rot=lt * 0.7),
                       fill=(240, 255, 255, 235))
        # a mouth of light: a thin arc
        md.arc([cx - 90, cy + 90, cx + 90, cy + 190], start=20, end=160,
               fill=(180, 255, 245, 150), width=4)
        frame = add(frame, glow(ml, 24, 1.5), 1.0)
        frame = add(frame, ml, 0.85)
        # sigil text under the mask
        a = segment(lt, 2.5, 4.5)
        if a > 0:
            tl = new_layer()
            td = ImageDraw.Draw(tl)
            f = font("serif", 42)
            td.text((W / 2, H * 0.60), "I AM THE LIGHT BETWEEN STARS", font=f, anchor="mm",
                    fill=(215, 255, 250, int(190 * a)))
            frame = add(frame, glow(tl, 10, 1.1), 0.5)
            frame = composite(frame, tl)
        # the traveller, small, below the mask
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        hooded_figure(fd, W * 0.5, H * 0.82, height=H * (0.34 + 0.10 * p), facing=0.0,
                      rim=(170, 255, 240, 255), turn=0.55, staff=True)
        frame = add(frame, glow(fl, 14, 1.1), 0.5)
        frame = composite(frame, fl)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
