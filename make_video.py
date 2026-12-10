"""Entry point: python make_video.py [--out video.mp4] [--frames N]."""
from __future__ import annotations

import sys

from astral.video import main

if __name__ == "__main__":
    sys.exit(main())
