"""Shot 5 - Return: the traveller turns back to camera, hood lit from within."""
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
        _BACKDROP = nebula(H, W, seed=77, palette=PALETTES["violet"], warp=1.0, octaves=5)
    return _BACKDROP


class ReturnHome(Shot):
    start, end, title = 30.0, 37.5, "Return"

    def draw(self, frame, t):
        lt = self.local(t)
        dur = self.end - self.start
        p = lt / dur
        frame[:] = backdrop().copy() * (1.0 + 0.1 * p)
        frame = add(frame, starfield_layer(180, W, H, seed=31,
                     twinkle={i: 0.4 + 0.6 * abs(math.sin(lt * 1.5 + i)) for i in range(180)}), 0.8)
        cx, cy = W * 0.5, H * 0.38
        # a halo that closes the loop: the opening's star-well, now a full sigil
        hl = new_layer()
        hd = ImageDraw.Draw(hl)
        r = 220 + 140 * min(p * 1.3, 1.0)
        for k, (rr, aa, ww) in enumerate(((1.0, 185, 4), (0.8, 130, 2), (1.2, 80, 3))):
            dirn = 1 if k % 2 else -1
            hd.arc([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr],
                   start=int(lt * 95 * dirn) % 360, end=(int(lt * 95 * dirn) % 360) + 320,
                   fill=(255, 225, 255, aa), width=ww)
        # a seven-pointed star, turning
        hd.polygon(poly_star(cx, cy, r * 0.55, r * 0.22, 7, rot=-math.pi / 2 + lt * 0.8),
                   outline=(255, 238, 255, 210), width=4)
        # the closing title, rising
        a = segment(lt, 6.0, 8.0)
        if a > 0:
            f = font("serif", 132)
            f2 = font("display", 34)
            hd.text((W / 2, H * 0.135 - 20 * (1 - a)), "ASTRAL", font=f, anchor="mm",
                    fill=(255, 242, 255, int(245 * a)))
            hd.text((W / 2, H * 0.195), "AGE", font=f, anchor="mm",
                    fill=(255, 242, 255, int(245 * a)))
            hd.text((W / 2, H * 0.238), "EVERY STAR REMEMBERS YOU", font=f2, anchor="mm",
                    fill=(225, 195, 255, int(210 * a)))
        frame = add(frame, glow(hl, 24, 1.6), 0.95)
        frame = add(frame, hl, 0.9)
        # the traveller comes back to the centre, turning to face you
        fy = H * 0.78
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        hooded_figure(fd, W * 0.5, fy, height=H * (0.44 + 0.16 * p), facing=0.0,
                      rim=(255, 225, 255, 255), turn=max(0.0, 1.0 - p * 2.4),
                      eye_glow=(255, 215, 252, 255))
        frame = add(frame, glow(fl, 18, 1.3), 0.65)
        frame = composite(frame, fl)
        # fade to black at the very end
        end_fade = segment(lt, dur - 1.2, dur)
        if end_fade > 0:
            frame = frame * (1 - end_fade)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
