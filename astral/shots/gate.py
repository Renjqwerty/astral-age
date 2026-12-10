"""Shot 2 - Nebula Gate: the traveller passes a ring of glyphs."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from ..figure import hooded_figure, ring, starfield_layer
from ..noise import PALETTES, nebula
from ..util import H, W, add, composite, ease_out, font, glow, new_layer, radial, segment
from .base import Shot

_BACKDROP: np.ndarray | None = None


def backdrop() -> np.ndarray:
    global _BACKDROP
    if _BACKDROP is None:
        _BACKDROP = nebula(H, W, seed=27, palette=PALETTES["teal"], warp=1.8, octaves=5)
    return _BACKDROP


GLYPHS = "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛟᛞ✶✷⋆☽☾✧"


class NebulaGate(Shot):
    start, end, title = 7.5, 15.0, "Nebula Gate"

    def draw(self, frame, t):
        lt = self.local(t)
        dur = self.end - self.start
        p = lt / dur
        frame[:] = backdrop().copy() * 1.15
        frame = frame * (0.9 + 0.1 * math.sin(lt * 0.8))
        frame = add(frame, starfield_layer(160, W, H, seed=9,
                     twinkle={i: 0.5 + 0.5 * math.sin(lt * 2 + i) for i in range(160)}), 0.8)
        cx, cy = W * 0.5, H * 0.40
        # the gate: a big ring of light, opening as the traveller nears
        r = 300 + 190 * ease_out(min(p * 1.2, 1.0))
        gl = new_layer()
        gd = ImageDraw.Draw(gl)
        for rr, aa, ww in ((1.0, 210, 7), (0.86, 130, 2), (1.13, 90, 3)):
            ring(gd, cx, cy, r * rr, ww, (175, 255, 245, aa))
        # glyphs around the ring, turning fast enough to see
        gf = font("serif", 52)
        for i in range(20):
            a = i * 2 * math.pi / 20 + lt * 1.6
            gx = cx + math.cos(a) * r
            gy = cy + math.sin(a) * r * 0.94
            ch = GLYPHS[i % len(GLYPHS)]
            gd.text((gx, gy), ch, font=gf, anchor="mm",
                    fill=(205, 255, 250, int(140 + 110 * math.sin(lt * 2.4 + i))))
        # inner spokes, counter-turning
        for i in range(6):
            a = i * math.pi / 3 - lt * 0.9
            gd.line([(cx + math.cos(a) * r * 0.22, cy + math.sin(a) * r * 0.22),
                     (cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8)],
                    fill=(120, 235, 225, 85), width=3)
        # a moire of thin rings that ripple outward
        for j in range(4):
            phase = (lt * 0.55 + j / 4) % 1.0
            rr2 = r * (0.35 + 0.7 * phase)
            ring(gd, cx, cy, rr2, 2, (170, 250, 240, int(150 * (1 - phase))))
        frame = add(frame, glow(gl, 26, 1.6), 0.95)
        frame = add(frame, gl, 0.85)
        # the traveller, large, walking toward the gate (hooded from behind)
        fy = H * 0.80 + 16 * math.sin(lt * 4)
        walk = p
        fl = new_layer()
        fd = ImageDraw.Draw(fl)
        hooded_figure(fd, W * 0.5 + math.sin(lt * 1.2) * 12, fy, height=H * (0.42 + 0.16 * walk),
                      facing=0.0, rim=(165, 255, 242, 255), turn=0.9, staff=True)
        frame = add(frame, glow(fl, 14, 1.1), 0.5)
        frame = composite(frame, fl)
        # whisper line of rune text
        a = segment(lt, 3.0, 5.0) * (1 - segment(lt, 10.0, 11.5))
        if a > 0:
            tl = new_layer()
            td = ImageDraw.Draw(tl)
            f = font("serif", 38)
            td.text((W / 2, H * 0.63), "the gate remembers every name", font=f,
                    anchor="mm", fill=(205, 252, 248, int(170 * a)))
            frame = add(frame, glow(tl, 10, 1.0), 0.45)
            frame = composite(frame, tl)
        v = radial(W, H, W / 2, H / 2, W * 0.95, 1.2)
        return frame * (0.62 + 0.38 * v[..., None])
