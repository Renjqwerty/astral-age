"""The ASTRAL AGE pilot: a program that writes one vertical MP4.

The video is assembled frame by frame from five animated shots, each drawn on
its own, then encoded with ffmpeg beside an original synthesised score.

Shot plan (60 s):
  0   0- 8  Starwell  - the hooded traveller turns up at the opening
  1   8-20  Nebula Gate - the traveller passes a ring of glyphs
  2  20-33  Crystal Spire - a floating crystal answers the staff
  3  33-45  Sigil Flight - the traveller rides the light through space
  4  45-60  Return - the traveller turns back to camera, hood lit from within
"""
from __future__ import annotations

import os
import subprocess
import sys

import numpy as np
from PIL import Image

from . import audio
from .shots import Shot, make_shots
from .util import FPS, H, W, grade

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DURATION = 60.0
N_FRAMES = int(DURATION * FPS)


def render_frames(limit: int | None = None):
    shots = make_shots(DURATION)
    total = limit or N_FRAMES
    for i in range(total):
        t = i / FPS
        frame = np.zeros((H, W, 3), dtype=np.float32)
        for shot in shots:
            if shot.covers(t):
                frame = shot.draw(frame, t)
        yield i, grade(np.clip(frame, 0.0, 1.0), seed=i)


def build_video(out_path: str, limit: int | None = None, with_audio: bool = True):
    wav_path = os.path.join(ROOT, "score.wav")
    audio.write_score(wav_path, DURATION)
    ffmpeg = find_ffmpeg()
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = 0
    for i, frame in render_frames(limit):
        proc.stdin.write((frame * 255.0 + 0.5).astype(np.uint8).tobytes())
        n += 1
        if i % 30 == 0:
            sys.stderr.write(f"\rframe {i}/{limit or N_FRAMES}")
            sys.stderr.flush()
    proc.stdin.close()
    code = proc.wait()
    sys.stderr.write("\n")
    if code != 0:
        raise RuntimeError(f"ffmpeg exited {code}")
    return out_path, n


def find_ffmpeg() -> str:
    from shutil import which
    p = which("ffmpeg")
    if p:
        return p
    candidates = [
        os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"),
        r"C:\Users\Laure\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError("ffmpeg not found on PATH")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out = "video.mp4"
    limit = None
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    if "--frames" in argv:
        limit = int(argv[argv.index("--frames") + 1])
    path, n = build_video(out, limit)
    print(os.path.abspath(path))
    return 0
