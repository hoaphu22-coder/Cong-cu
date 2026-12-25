"""Synthesise the soundtrack: plucked tune, sea, and effects synced to the scene."""
import json, sys, wave
import numpy as np
SR = 44100
out, ev = sys.argv[1], json.loads(sys.argv[2])
N = int(ev["duration"] * SR)
rng = np.random.default_rng(4)
mix = np.zeros((N, 2))

def add(t, s, vol=1.0, pan=0.0):
    i = int(t * SR); s = s[:max(0, N - i)]
    mix[i:i + len(s), 0] += s * vol * min(1, 1 - pan)
    mix[i:i + len(s), 1] += s * vol * min(1, 1 + pan)

def tt(d): return np.arange(int(d * SR)) / SR

def pluck(midi, d=1.1):
    f = 440 * 2 ** ((midi - 69) / 12); t = tt(d)
    s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.2 + 1.9 * k)) / k ** 1.25 for k in range(1, 9))
    return s * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .05)

def noise(d, lo, hi):
    n = int(d * SR); F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    F *= np.exp(-(lo / np.maximum(f, 1)) ** 2) * np.exp(-(f / hi) ** 2)
    s = np.fft.irfft(F, n); return s / np.abs(s).max()

def sweep(f0, f1, d):
    t = tt(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR)

beat = 60 / 132
chords = [(60, 64, 67, 72), (57, 60, 64, 69), (53, 60, 65, 69), (55, 59, 62, 67)]
tune = [76, None, 79, 76, 72, None, 74, 76, 72, None, 76, 72, 69, None, 71, 72,
        69, None, 72, 77, 76, None, 74, 72, 74, None, 71, 74, 79, None, 77, 74]
end = ev["duration"] - 2.0
for i in range(200):
    t = .15 + i * beat / 2
    if t > end: break
    c = chords[(i // 8) % 4]
    if i % 4 == 0: add(t, pluck(c[0] - 12, 1.3), .17)
    if i % 2 or i % 8 == 4:
        for j, m in enumerate(c): add(t + j * .011, pluck(m, .55), .05, -.35)
    m = tune[i % 32]
    if m and i >= 8: add(t, pluck(m), .13, .25)
    add(t, noise(.045, 5000, 13000) * np.exp(-tt(.045) * 90), .035 if i % 2 else .015, .4)
for j, m in enumerate((48, 60, 64, 67, 72, 76)): add(end + .2 + j * .05, pluck(m, 1.7), .13)

t = tt(ev["duration"])
sea = noise(ev["duration"], 150, 1100)
add(0, sea * (.55 + .45 * np.sin(2 * np.pi * t / 5.3)), .10)
for d in (0, .17):
    q = tt(.9); add(ev["bell"] + d, sum(np.sin(2 * np.pi * f * q) * np.exp(-q * r) for f, r in ((2093, 5), (4270, 8), (6350, 12))), .10, .2)
q = tt(1.1); add(ev["ramp"] + .35, noise(1.1, 400, 3000) * np.sin(np.pi * q / 1.1) ** 2, .28)
for k in range(5): q = tt(.16); add(9.45 + k * .3, noise(.16, 150, 1200) * np.sin(np.pi * q / .16), .16, -.2)
q = tt(.6); add(ev["leap"], noise(.6, 700, 5000) * np.exp(-q * 8) * np.minimum(1, q / .01), .30, .4)
q = tt(.14); add(ev["catch"], sweep(260, 800, .14) * np.exp(-q * 16), .42)
q = tt(.4); add(ev["land"], sweep(150, 45, .4) * np.exp(-q * 11), .6); add(ev["land"], noise(.4, 200, 2000) * np.exp(-q * 14), .2)
q = tt(.24); add(ev["gulp"] + .05, sweep(420, 110, .24) * np.sin(np.pi * q / .24), .42)

fade = np.minimum(1, t / .25) * np.clip((ev["duration"] - t) / .8, 0, 1)
mix[:len(t)] *= fade[:N, None]
mix = np.tanh(mix * 1.25); mix *= .85 / np.abs(mix).max()
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
