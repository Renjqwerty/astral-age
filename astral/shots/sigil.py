"""Shot 8 - Star Sigil: the closing sigil and the title, then to black."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import poly_star, starfield_layer
from ..noise import PALETTES, nebula
from ..util import H, W, add, font, glow, new_layer, radial, segment
from .base import Shot

_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=131, palette=PALETTES["violet"], warp=1.1, octaves=5)
    return _BACKDROP


class StarSigil(Shot):
    start, end, title = 52.5, 60.0, "Star Sigil"

    def draw(self, frame, t):
        lt = self.local(t)
        dur = self.end - self.start
        p = lt / dur
        frame[:] = backdrop().copy() * (0.9 + 0.2 * p)
        frame = add(frame, starfield_layer(200, W, H, seed=37,
                     twinkle={i: 0.4 + 0.6 * abs(math.sin(lt * 1.3 + i)) for i in range(200)}), 0.85)
        cx, cy = W * 0.5, H * 0.40
        sl = new_layer()
        sd = ImageDraw.Draw(sl)
        r = 250 + 160 * min(p * 1.2, 1.0)
        # rotating arcs
        for k, (rr, aa, ww) in enumerate(((1.0, 200, 5), (0.78, 140, 3), (1.18, 90, 3))):
            dirn = 1 if k % 2 else -1
            sd.arc([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr],
                   start=int(lt * 110 * dirn) % 360, end=(int(lt * 110 * dirn) % 360) + 310,
                   fill=(255, 228, 255, aa), width=ww)
        # the seven-pointed star, growing
        sd.polygon(poly_star(cx, cy, r * (0.30 + 0.25 * min(p * 1.4, 1.0)),
                             r * (0.12 + 0.10 * min(p * 1.4, 1.0)), 7,
                             rot=-math.pi / 2 + lt * 0.6),
                   outline=(255, 240, 255, 230), width=4)
        # the title
        a = segment(lt, 1.5, 3.5)
        if a > 0:
            f = font("serif", 128)
            f2 = font("display", 32)
            sd.text((W / 2, H * 0.12 - 18 * (1 - a)), "ASTRAL AGE", font=f, anchor="mm",
                    fill=(255, 244, 255, int(245 * a)))
            sd.text((W / 2, H * 0.175), "EVERY STAR REMEMBERS YOU", font=f2, anchor="mm",
                    fill=(225, 195, 255, int(210 * a)))
        frame = add(frame, glow(sl, 24, 1.6), 1.0)
        frame = add(frame, sl, 0.9)
        # fade to black at the very end
        end_fade = segment(lt, dur - 1.4, dur)
        if end_fade > 0:
            frame = frame * (1 - end_fade)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
