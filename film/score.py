"""An original 100 BPM miniature for water, struck metal, felt keys and low strings."""

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
from pathlib import Path

root = Path(__file__).resolve().parents[1]
(root / "cache").mkdir(exist_ok=True)
rng = np.random.default_rng(179)
sr = 48000
N = 36 * sr
L = np.zeros((2, N))
feed = np.zeros_like(L)
P = np.pi * 2


def clock(length):
    return np.arange(round(sr * length)) / sr


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


def put(at, sound, pan=0.0, send=0.26):
    at = round(at * sr)
    if at >= N:
        return
    m = min(N - at, sound.size)
    for j in [0, 1]:
        v = sound[:m] * np.sqrt(0.5 + 0.46 * pan * (j * 2.0 - 1.0))
        L[j, at : at + m] += v
        feed[j, at : at + m] += v * send


def roll(x, a, b):
    return np.clip((x - a) / (b - a), 0.0, 1.0)


def env(t, a, d):
    return (1.0 - np.exp(-t / a)) * np.exp(-t / d) * roll(t[-1] - t, 0, 0.03)


def noise(t, low, high):
    a = sosfilt(
        butter(2, [low, high], btype="bandpass", fs=sr, output="sos"),
        rng.standard_normal(t.size),
    )
    return a / max(a.std(), 1e-8)


def key(at, midi, gain=0.148, pan=0.0, metal=0.0):
    t = clock(3.65)
    f = hz(midi)
    tone = np.zeros_like(t)
    for j, (ratio, vol, dec) in enumerate(
        [
            (1, 1, 1.16),
            (2.003, 0.404, 0.89),
            (2.991 + metal * 0.19, 0.161, 0.32),
            (4.027 + metal * 1.3, 0.127, 0.23),
            (6.097 + metal * 0.772, 0.053, 0.099),
        ]
    ):
        phase = P * (f * ratio * t + 0.067 * np.sin(2.9 * t)) + 0.137 * metal * np.exp(
            -t * 31.0
        )
        tone += (
            (np.sin(phase) + 0.295 * np.sin(1.0017 * phase))
            * 0.77
            * vol
            * env(t, 0.003 + 0.008 / (j + 1), dec)
        )
    tone += 0.14 * env(t, 0.001, 0.048) * noise(t, 870, 3350)
    put(at, gain * tone, pan, 0.68)


def cushion(at, notes, span, level):
    t = clock(span + 2.051)
    for j, n in enumerate(notes):
        f = hz(n)
        pan = (-1.0) ** j * rng.uniform(0.32, 0.87)
        vibrato = 0.085 * np.sin((2.19 + 0.24 * j) * t + rng.random() * P)
        phase = f * t + vibrato
        e = (np.sin(P * roll(t, 0, 1.35) / 2) ** 2) * np.exp(
            -np.maximum(0, t - span) * 1.78
        )
        body = (
            np.sin(P * phase)
            + np.sin(P * (phase * 1.002 - 0.097))
            + 0.37 * np.sin(P * phase * 2.002)
            + 0.09 * np.sin(P * phase * 3.002)
        ) * 0.5
        put(
            at + (0.025 * j),
            body * e * (0.88 + 0.12 * np.cos(P * t * 0.47)) * level,
            pan,
            0.62,
        )


def hit(at, n=38, vel=0.5):
    t = clock(2.34)
    f = hz(n)
    drop = f * t + 1.64 * (1.0 - np.exp(-44.0 * t))
    x = env(t, 0.003, 0.442) * (
        np.sin(P * drop) + 0.173 * np.sin(P * drop * 2) + 0.074 * np.sin(P * drop * 3)
    )
    x += 0.15 * noise(t, 46, 184) * env(t, 0.002, 0.179) + 0.133 * noise(
        t, 1450, 5450
    ) * env(t, 0.001, 0.011)
    put(at, x * vel, 0, 0.097)


def brush(at, dur, gain, rev=True, pan=0.0, hi=2480):
    t = clock(dur)
    e = (np.sin(np.pi * 0.5 * t / dur) ** 4) * roll(t[-1] - t, 0.0, 0.029)
    if not rev:
        e = e[::-1]
    x = (
        0.69 * noise(t, 80, 370)
        + 0.46 * noise(t, 330, hi)
        + 0.146 * noise(t, 4830, 9900)
    )
    put(at, x * e * gain, pan, 0.53)


def tick(at, gain, pan, high):
    t = clock(0.23)
    x = env(t, 0.00044, 0.0111) * noise(t, 2812, 10040)
    y = env(t, 0.00061, 0.021) * np.sin(P * high * t)
    put(at, gain * (x + 0.86 * y), pan, 0.44)


def spring(at, n, gain, pan):
    t = clock(0.44)
    ph = P * hz(n) * (t - 0.26 * 0.049 * (1 - np.exp(-t / 0.049)))
    put(
        at,
        env(t, 0.0018, 0.067) * gain * (np.sin(ph) + 0.42 * np.sin(ph * 2.05)),
        pan,
        0.96,
    )


# Binaural water bed and distant droplets
t = clock(36)
for p in [-0.93, 0.93]:
    wash = (
        noise(t, 128, 846) * 0.008
        + noise(t, 900, 3900) * 0.004
        + noise(t, 4700, 10300) * 0.0017
    )
    put(
        0.0,
        wash
        * (
            1.4
            + 0.3 * np.sin(t * 1.7)
            + 0.16 * np.sin(t * 5.16)
            + 0.58 * np.cos(t * 0.174)
        ),
        p,
        0.21,
    )
for i in range(101):
    at = rng.uniform(0.32, 34.2)
    spring(
        at,
        rng.choice([79, 81, 89, 93, 96, 100, 103]),
        rng.uniform(0.004, 0.026),
        rng.uniform(-1.0, 1.0),
    )
chords = [
    [50, 57, 65, 69, 76],
    [46, 53, 60, 65, 69],
    [43, 50, 58, 62, 69],
    [48, 55, 62, 64, 67],
    [46, 53, 57, 62, 65],
    [50, 57, 60, 65, 69],
    [43, 50, 58, 65, 69],
    [50, 57, 64, 65, 69],
]
roots = [38, 34, 31, 36, 34, 38, 31, 38]
melody = [
    [81, 76, 77, 69],
    [77, 72, 69, 65],
    [74, 69, 70, 62],
    [72, 76, 79, 67],
    [69, 77, 74, 65],
    [81, 76, 77, 69],
    [74, 81, 77, 70],
    [69, 76, 81, 86],
]
for i, (ch, root, m) in enumerate(zip(chords, roots, melody)):
    at = 4.8 * i if i < 7 else 33.0
    cushion(at, ch, 4.31 if i < 7 else 1.22, 0.057)
    hit(at + 0.012, root, 0.473 if i else 0.34)
    for j, (dn, vel) in enumerate(
        [(0, 0.171), (0.9, 0.078), (1.8, 0.101), (2.4, 0.117), (3.9, 0.063)]
    ):
        if i == 7 and j > 2:
            continue
        key(at + dn, m[j % 4], vel, (-1) ** j * 0.33, 0.44 if i == 1 else 0.12)
    if i == 7:
        break
    if i:
        for b, v in [(1.5, 0.157), (2.4, 0.294), (3.3, 0.192), (4.2, 0.123)]:
            hit(at + b, root + (12 if b == 1.5 else 0), v)
        for j in range(16):
            if j in [0, 3, 8, 11]:
                continue
            tick(
                at + j * 0.3 + 0.017 * (j % 2),
                0.058 if j % 2 else 0.029,
                (-1) ** j * 0.36,
                1174.0 + j * 15.0,
            )
        brush(at + 0.34, 0.71, 0.056, True, -0.29)
        brush(at + 1.07, 0.33, 0.029, False, 0.57)
        for k in range(6):
            tick(
                at + 1.28 + k * 0.073,
                0.066 - k * 0.006,
                -0.61 + 0.224 * k,
                640.0 + k * 191.0,
            )
        spring(at + 2.415, m[0] + 12, 0.115, 0.61)
    brush(at + 3.91, 0.842, 0.079, True, 0.16, 1644)
    brush(at + 4.702, 0.62, 0.035, False, -0.36, 3220)
for i in range(16):
    tick(2.8 + 0.048 * i, 0.016 + i * 0.0016, -0.64 + 0.079 * i, 1730.0 + i * 53)
for i in range(12):
    tick(28.8 + 0.059 * i, 0.067 - i * 0.002, -0.81 + 0.133 * i, 766.0 + 78 * i)
hit(33.207, 38, 0.322)
key(33.211, 62, 0.193, 0.15)
for j in [0, 1]:
    t = clock(3.31)
    ir = noise(t, 121, 6510) * np.exp(-t * 2.018) * roll(t, 0.014, 0.031)
    ir /= np.sqrt(np.dot(ir, ir))
    for delay, v in [
        (0.051, 0.23),
        (0.11, 0.171),
        (0.30, 0.21),
        (0.451, 0.13),
        (0.755, 0.064),
    ]:
        ir[round((delay + 0.017 * j) * sr)] += v
    L[j] += fftconvolve(0.79 * feed[j] + 0.33 * feed[1 - j], ir)[:N] * 0.731
t = clock(36)
L *= roll(t, 0.0, 0.083) * np.sin(np.pi * 0.5 * roll(t, 35.95, 34.24)) ** 2
L = np.tanh(L * 1.48)
write(
    str(Path(__file__).resolve().parents[1] / "cache/score.wav"),
    sr,
    (L.T * 0.91).astype("float32"),
)
