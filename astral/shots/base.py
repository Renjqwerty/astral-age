"""The Shot base class: one shot draws one range of the timeline."""
from __future__ import annotations

import numpy as np

from ..util import H, W, segment, smooth


class Shot:
    start: float = 0.0
    end: float = 60.0
    title: str = ""

    def covers(self, t: float) -> bool:
        return self.start <= t < self.end

    def local(self, t: float) -> float:
        """Time inside the shot, 0..duration."""
        return t - self.start

    def progress(self, t: float) -> float:
        return segment(t, self.start, self.end)

    def fade(self, t: float, in_s: float = 0.7, out_s: float = 0.7) -> float:
        """A fade in at the shot's start and out at its end, 0..1."""
        pin = smooth(self.local(t) / max(in_s, 1e-6)) if in_s > 0 else 1.0
        pout = smooth((self.end - t) / max(out_s, 1e-6)) if out_s > 0 else 1.0
        return float(min(pin, pout))

    def draw(self, frame: np.ndarray, t: float) -> np.ndarray:
        raise NotImplementedError


class Cut(Shot):
    """A shot that cross-fades into the next one by drawing both."""

    def __init__(self, a: Shot, b: Shot, at: float, blend: float = 0.6):
        self.a, self.b, self.at, self.blend = a, b, at, blend
        self.start, self.end = a.start, b.end
        self.title = f"{a.title} / {b.title}"

    def covers(self, t: float) -> bool:
        return self.a.covers(t) or self.b.covers(t)

    def draw(self, frame, t):
        if t < self.at - self.blend / 2:
            return self.a.draw(frame, t)
        if t > self.at + self.blend / 2:
            return self.b.draw(frame, t)
        p = smooth((t - (self.at - self.blend / 2)) / self.blend)
        fa = self.a.draw(frame.copy(), t)
        fb = self.b.draw(frame.copy(), t)
        return fa * (1 - p) + fb * p


def make_shots(duration: float):
    """Eight 7.5 s sets: the sheet samples once per set, so every still is a new scene."""
    from .starwell import Starwell
    from .gate import NebulaGate
    from .spire import CrystalSpire
    from .flight import SigilFlight
    from .returning import ReturnHome
    from .mask import OracleMask
    from .traveller import Traveller
    from .sigil import StarSigil

    shots = [Starwell(), NebulaGate(), CrystalSpire(), SigilFlight(),
             ReturnHome(), OracleMask(), Traveller(), StarSigil()]
    # the plan is 8 x 7.5 s; scale it onto the requested duration
    plan_end = shots[-1].end
    if abs(duration - plan_end) > 1e-6:
        k = duration / plan_end
        for s in shots:
            s.start *= k
            s.end *= k
    return shots
