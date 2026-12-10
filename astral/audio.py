"""The pilot's original score: analog pads, a bell arpeggio and a sub pulse.

Everything is synthesised here from oscillators; nothing is sampled.
"""
from __future__ import annotations

import math
import wave

import numpy as np

SR = 44100

# A minor-ish modal chord cycle, in Hz (A3 root)
A = 220.0
CHORDS = [
    [1.0, 1.5, 2.0, 2.5],        # Am add9
    [1.0, 1.5, 2.0, 3.0],        # Am add
    [0.75, 1.5, 1.875, 2.25],    # Fmaj7
    [1.0, 1.25, 1.5, 2.0],       # Gsus -> C feel
]

ARP = [1.0, 1.5, 2.0, 2.5, 3.0, 2.5, 2.0, 1.5]


def env(n: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(n - a_n - d_n - r_n, 0)
    parts = [
        np.linspace(0, 1, a_n, endpoint=False) if a_n else np.array([]),
        np.linspace(1, s, d_n, endpoint=False) if d_n else np.array([]),
        np.full(s_n, s),
        np.linspace(s, 0, r_n) if r_n else np.array([]),
    ]
    e = np.concatenate(parts)
    if len(e) < n:
        e = np.pad(e, (0, n - len(e)))
    return e[:n]


def pad(freqs, n, detune=0.6):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        for k in (-1, 0, 1):
            ff = f * (1 + k * detune / 100)
            ph = np.random.default_rng(int(ff * 10) + k + 3).uniform(0, 2 * math.pi)
            out += np.sin(2 * math.pi * ff * t + ph)
            out += 0.35 * np.sin(2 * math.pi * ff * 2 * t + ph * 1.3)
            out += 0.12 * np.sin(2 * math.pi * ff * 3 * t + ph * 0.7)
    return out / (len(freqs) * 3)


def bell(freq, n, decay=2.2):
    t = np.arange(n) / SR
    e = np.exp(-t * decay)
    s = (np.sin(2 * math.pi * freq * t) + 0.5 * np.sin(2 * math.pi * freq * 2.76 * t)
         + 0.25 * np.sin(2 * math.pi * freq * 5.4 * t))
    return s * e


def noise_whoosh(n, seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    # a simple one-pole low-pass whose cutoff sweeps
    out = np.zeros(n)
    acc = 0.0
    for i in range(n):
        k = 0.02 + 0.5 * abs(math.sin(math.pi * i / n))
        acc += k * (x[i] - acc)
        out[i] = acc
    return out


def write_score(path: str, duration: float = 60.0):
    n = int(duration * SR)
    out = np.zeros(n)

    # 1. the pad bed, one chord per 15 s, cross-faded
    chord_len = duration / len(CHORDS)
    for ci, chord in enumerate(CHORDS):
        start = int(ci * chord_len * SR)
        ln = int((chord_len + 2.0) * SR)
        seg = pad([A * m for m in chord], ln)
        e = env(ln, 2.5, 1.5, 0.75, 3.0)
        end = min(start + ln, n)
        out[start:end] += (seg * e)[: end - start] * 0.30

    # 2. bell arpeggio, every 0.4 s, notes from the chord's arp
    step = 0.4
    k = 0
    while k * step < duration - 1.0:
        tt = k * step
        ci = min(int(tt / chord_len), len(CHORDS) - 1)
        ratio = ARP[k % len(ARP)]
        f = A * 2 * ratio
        bl = bell(f, int(2.2 * SR), decay=2.0)
        s = int(tt * SR)
        e = min(s + len(bl), n)
        amp = 0.10 * (0.6 + 0.4 * math.sin(k * 0.7))
        out[s:e] += bl[: e - s] * amp
        k += 1

    # 3. sub pulse on the beat
    beat = 60 / 84
    k = 0
    while k * beat < duration - 0.5:
        s = int(k * beat * SR)
        ln = int(0.32 * SR)
        t = np.arange(ln) / SR
        thump = np.sin(2 * math.pi * 48 * t) * np.exp(-t * 14)
        e = min(s + ln, n)
        out[s:e] += thump[: e - s] * 0.22
        k += 1

    # 4. sparkle chimes in the last third
    rng = np.random.default_rng(4)
    for _ in range(26):
        tt = rng.uniform(duration * 0.55, duration - 1.5)
        f = A * rng.choice([4, 5, 6, 8, 9.5])
        bl = bell(f, int(1.4 * SR), decay=3.0)
        s = int(tt * SR)
        e = min(s + len(bl), n)
        out[s:e] += bl[: e - s] * 0.05

    # 5. a whoosh at each shot change (eight 7.5 s sets)
    for cut in (7.5, 15, 22.5, 30, 37.5, 45, 52.5):
        ln = int(1.4 * SR)
        s = int((cut - 0.7) * SR)
        w = noise_whoosh(ln, int(cut * 10))
        e = min(s + ln, n)
        if s >= 0:
            out[s:e] += w[: e - s] * 0.09

    # 6. final bell, long
    bl = bell(A * 2, int(6.0 * SR), decay=0.9)
    s = int((duration - 6.0) * SR)
    e = min(s + len(bl), n)
    out[s:e] += bl[: e - s] * 0.18

    # gentle limiter and fade
    out = np.tanh(out * 1.3) * 0.85
    fade = int(2.0 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out[: int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))

    stereo = np.stack([out, np.roll(out, int(0.008 * SR))], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(pcm.tobytes())
    return path
