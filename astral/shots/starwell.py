"""Shot 1 - Starwell: the traveller turns up in the opening seconds."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import hooded_figure, starfield_layer
from ..noise import PALETTES, nebula
from ..util import (H, W, add, composite, ease_out, font, glow, new_layer,
                    radial, segment, smooth)
from .base import Shot

# the nebula backdrop is expensive: build it once and keep it
_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=11, palette=PALETTES["violet"], warp=1.4, octaves=5)
    return _BACKDROP


class Starwell(Shot):
    start, end, title = 0.0, 7.5, "Starwell"

    def draw(self, frame, t):
        lt = self.local(t)
        p = lt / (self.end - self.start)
        bg = backdrop().copy()
        # the camera pushes in slowly, with a gentle sway
        zoom = 1.0 + 0.08 * p
        sway = int(14 * math.sin(lt * 0.7))
        bg = np.roll(bg, sway, axis=1)
        bg = np.clip(bg * (1.05 + 0.25 * zoom), 0, 1)
        frame[:] = bg
        # a bright star-well behind the figure, opening up
        layer = new_layer()
        d = ImageDraw.Draw(layer)
        cx, cy = W * 0.5, H * 0.42
        r = 150 + 140 * ease_out(min(lt / 2.5, 1.0))
        lit = min(lt / 1.0, 1.0)
        for k, a in ((1.0, 110), (0.58, 170), (0.26, 255)):
            d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k],
                      fill=(255, 232, 255, int(a * lit)))
        # rays that turn
        for i in range(16):
            ang = i * math.pi / 8 + lt * 0.2
            l = r * (1.5 + 0.6 * math.sin(i * 2.3 + lt * 1.5))
            d.line([(cx + math.cos(ang) * r * 0.35, cy + math.sin(ang) * r * 0.35),
                    (cx + math.cos(ang) * l, cy + math.sin(ang) * l)],
                   fill=(255, 214, 255, 80), width=2)
        frame = add(frame, glow(layer, 26, 1.6), 1.0)
        frame = add(frame, layer, 0.8)
        # stars over the sky, twinkling
        tw = {i: 0.5 + 0.5 * math.sin(lt * 3 + i) for i in range(220)}
        stars = starfield_layer(220, W, H, seed=3, twinkle=tw)
        frame = add(frame, stars, 0.9)
        # the traveller arrives from below, hood first, and fills the frame
        rise = ease_out(min(lt / 1.6, 1.0))
        fig_y = H * 0.70 + (1 - rise) * H * 0.35
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        hooded_figure(fd, W * 0.5, fig_y, height=H * 0.66,
                      facing=0.0, rim=(225, 195, 255, 255), turn=0.0,
                      eye_glow=(255, 195, 252, 255))
        frame = add(frame, glow(fl, 18, 1.2), 0.6)
        frame = composite(frame, fl)
        # a title that rises out of the star-well
        title_a = segment(lt, 1.6, 3.0)
        if title_a > 0:
            tl = new_layer()
            td = ImageDraw.Draw(tl)
            f = font("serif", 108)
            f2 = font("display", 28)
            td.text((W / 2, H * 0.115 - 16 * (1 - title_a)), "ASTRAL AGE", font=f,
                    anchor="mm", fill=(255, 242, 255, int(240 * title_a)))
            td.text((W / 2, H * 0.165), "ONE MINUTE OF STAR MAGIC", font=f2,
                    anchor="mm", fill=(220, 190, 255, int(210 * title_a)))
            frame = add(frame, glow(tl, 12, 1.3), 0.55)
            frame = composite(frame, tl)
        # vignette, kept gentle so the sky stays visible
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
