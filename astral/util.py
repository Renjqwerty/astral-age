"""Small drawing helpers shared by the sets of ASTRAL AGE.

Everything here works on one RGB float32 frame (H x W x 3, values 0..1),
premultiplied by nothing: plain straight colour.  Layers are drawn into an
RGBA canvas and composited over the frame, so a glow can be summed additively
while a solid sigil can be laid on top.
"""
from __future__ import annotations

import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30

FONT_DIRS = [
    r"C:\Windows\Fonts",
    "/usr/share/fonts",
    "/System/Library/Fonts",
]

# font candidates, first one found wins; each entry is a list of file names
FONT_FILES = {
    "serif": ["pala.ttf", "pala.ttc", "Georgia.ttf", "DejaVuSerif.ttf", "Times New Roman.ttf"],
    "serif_bold": ["palab.ttf", "Georgia Bold.ttf", "DejaVuSerif-Bold.ttf"],
    "display": ["bahnschrift.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"],
    "sans": ["segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"],
    "mono": ["consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"],
}


def _walk_fonts():
    seen = []
    for d in FONT_DIRS:
        if not os.path.isdir(d):
            continue
        for root, _dirs, files in os.walk(d):
            for f in files:
                if f.lower().endswith((".ttf", ".otf", ".ttc")):
                    seen.append(os.path.join(root, f))
    return seen


@lru_cache(maxsize=None)
def font_path(kind: str) -> str | None:
    all_fonts = _walk_fonts()
    for name in FONT_FILES.get(kind, []):
        for p in all_fonts:
            if os.path.basename(p).lower() == name.lower():
                return p
    # fall back to any font
    return all_fonts[0] if all_fonts else None


@lru_cache(maxsize=64)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    p = font_path(kind)
    if p is None:
        return ImageFont.load_default()
    return ImageFont.truetype(p, size)


def blank(w: int = W, h: int = H) -> np.ndarray:
    return np.zeros((h, w, 3), dtype=np.float32)


def new_layer(w: int = W, h: int = H) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def to_array(layer: Image.Image) -> np.ndarray:
    """RGBA layer as a float array (H, W, 4) in 0..1."""
    return np.asarray(layer, dtype=np.float32) / 255.0


def composite(frame: np.ndarray, layer: Image.Image, opacity: float = 1.0) -> np.ndarray:
    """Alpha-composite an RGBA layer over the frame."""
    a = to_array(layer)[..., 3:4] * opacity
    rgb = to_array(layer)[..., :3]
    return frame * (1.0 - a) + rgb * a


def add(frame: np.ndarray, layer: Image.Image, gain: float = 1.0) -> np.ndarray:
    """Additively add a layer's colour, weighted by its alpha."""
    arr = to_array(layer)
    return frame + arr[..., :3] * arr[..., 3:4] * gain


def glow(layer: Image.Image, radius: float, strength: float = 1.0) -> Image.Image:
    """A blurred copy of a layer, to be added under it for a bloom."""
    blurred = layer.filter(ImageFilter.GaussianBlur(radius))
    if strength == 1.0:
        return blurred
    arr = np.asarray(blurred, dtype=np.float32)
    arr[..., :3] = np.clip(arr[..., :3] * strength, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def radial(w: int, h: int, cx: float, cy: float, r: float, falloff: float = 2.0) -> np.ndarray:
    """A soft radial mask (h, w) peaking at 1 in the centre."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(r, 1e-6)
    return np.exp(-(d ** falloff)).astype(np.float32)


def star_points(cx: float, cy: float, r_out: float, r_in: float, n: int = 5, rot: float = -math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def poly_star(cx, cy, r_out, r_in, n=5, rot=-math.pi / 2):
    return star_points(cx, cy, r_out, r_in, n, rot)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t: float) -> float:
    """Smoothstep on 0..1."""
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ease_in(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t ** 3


def segment(t: float, start: float, end: float) -> float:
    """0 before start, 1 after end, linear in between."""
    if end <= start:
        return 1.0 if t >= end else 0.0
    return min(max((t - start) / (end - start), 0.0), 1.0)


def draw_text(draw: ImageDraw.ImageDraw, xy, text, fnt, fill, anchor="mm", spacing=None):
    draw.multiline_text(xy, text, font=fnt, fill=fill, anchor=anchor, align="center",
                        spacing=spacing or 6)


def grade(frame: np.ndarray, saturation: float = 1.22, contrast: float = 1.12,
          lift: float = 0.012, bloom: float = 0.16, grain: float = 0.006,
          seed: int = 0) -> np.ndarray:
    """The final look: bloom, saturation, an S-curve, a lift and a fine grain.

    Everything is done here in numpy, so the picture is the program's own.
    """
    h, w = frame.shape[:2]
    # bloom: blur the bright parts at a quarter size and add them back
    lum = frame @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    bright = frame * np.clip((lum - 0.55) / 0.45, 0, 1)[..., None]
    small = Image.fromarray((np.clip(bright, 0, 1) * 255).astype(np.uint8), "RGB")
    small = small.resize((w // 4, h // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    bloom_a = np.asarray(small.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    out = frame + bloom_a * bloom
    # saturation about the luminance
    lum = out @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    out = lum[..., None] + (out - lum[..., None]) * saturation
    # contrast: an S-curve on 0..1
    out = np.clip(out, 0, 1)
    out = out * out * (3 - 2 * out) * contrast + out * (1 - contrast)
    # a lift so the shadows keep some colour, then clamp
    out = out + lift
    if grain:
        rng = np.random.default_rng(seed)
        n = rng.normal(0, grain, (h, w, 1)).astype(np.float32)
        out = out + n
    return np.clip(out, 0, 1).astype(np.float32)
