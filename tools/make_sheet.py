"""Make keyframes.jpg exactly as the bounty's commands do.

The commands, from the rules:

    D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
    for i in 0 1 2 3 4 5 6 7; do
      T=$(awk -v i=$i -v d="$D" 'BEGIN { printf "%.3f", (i + 0.5) * d / 8 }')
      ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
        -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
    done
    ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg

This runs them through ffmpeg/ffprobe (and does the arithmetic in Python,
the same expression awk evaluates).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys


def find_tool(name: str) -> str:
    p = shutil.which(name)
    if p:
        return p
    for c in [
        os.path.expanduser(rf"~\AppData\Local\Microsoft\WinGet\Links\{name}.exe"),
    ]:
        if os.path.exists(c):
            return c
    raise RuntimeError(f"{name} not found on PATH")


def duration(video: str) -> float:
    out = subprocess.run(
        [find_tool("ffprobe"), "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def make_sheet(video: str, out: str = "keyframes.jpg", quality: int = 3, workdir: str | None = None):
    d = duration(video)
    ffmpeg = find_tool("ffmpeg")
    stills = []
    for i in range(8):
        t = f"{(i + 0.5) * d / 8:.3f}"
        name = f"still-{i}.png"
        subprocess.run(
            [ffmpeg, "-v", "error", "-y", "-ss", t, "-i", video, "-frames:v", "1",
             "-vf", "scale=248:441:force_original_aspect_ratio=decrease,"
                    "pad=248:441:(ow-iw)/2:(oh-ih)/2:black", name],
            check=True, cwd=workdir)
        stills.append(name)
    subprocess.run(
        [ffmpeg, "-v", "error", "-y", "-i", "still-%d.png",
         "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1",
         "-q:v", str(quality), out],
        check=True, cwd=workdir)
    for s in stills:
        os.remove(os.path.join(workdir or ".", s))
    return os.path.join(workdir or ".", out)


if __name__ == "__main__":
    video = sys.argv[1] if len(sys.argv) > 1 else "video.mp4"
    print(make_sheet(video))
