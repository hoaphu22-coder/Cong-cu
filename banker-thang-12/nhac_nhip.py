"""Nhạc và tiếng động cho nhip.js, 120 nhịp/phút. python nhac_nhip.py <info.json> <ra.wav>"""
import json, sys, wave
import numpy as np
goc = open("audio.py").read(); exec(goc[goc.index("SR = 44100"):goc.index("# --- nhạc")].replace("sys.argv[1]", "sys.argv[1]"))
def wood(f): t = tt(.09); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-55 * t)
def gay(m, d=.5):  # dây gảy
    f = hz(m); p = int(SR / f); n = int(d * SR); x = np.zeros(n + p); x[:p] = rng.uniform(-1, 1, p); x[:p] = np.convolve(x[:p], np.ones(4) / 4, "same")
    for i in range(p, n + p, p): j = min(p, n + p - i); x[i:i + j] = .5 * (x[i - p:i - p + j] + np.roll(x[i - p:i], 1)[:j]) * .985
    return x[:n] * np.minimum(1, (n - np.arange(n)) / (.05 * SR)) * 1.6
def dan(m, d=1.8): t = tt(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * a * np.exp(-t * (2.0 + k * 1.1)) for k, a in ((1, .7), (2, .35), (3, .16), (4, .08))) * np.minimum(1, t / .004)
def ken(ms, d): t = tt(d); return sum(np.tanh(1.5 * sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in (1, 2, 3, 4, 5))) for m in ms) / len(ms) * np.minimum(1, t / .015) * np.exp(-3.2 * t) * np.minimum(1, (d - t) / .04)
JING = sum(np.sin(2 * np.pi * f * tt(.09)) for f in (5200, 6400, 7900, 9300)) * np.exp(-tt(.09) * 42) * .25; OPEN = noise(.16, 6000, 15000) * np.exp(-tt(.16) * 22)
CLAP = sum(np.pad(noise(.13, 900, 5000) * np.exp(-tt(.13) * 32), (k, 1200 - k)) for k in (0, 530, 1060)) / 1.6
exec(goc[goc.index("def whoosh"):goc.index("def reo")])
B = .5; ch4 = [(57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62)]; bs = (33, 29, 36, 31)
HAT = noise(.05, 7000, 15000) * np.exp(-tt(.05) * 70)
def ne(at, v=1.): add(fx, at, sweep(150, 38, .55) * np.exp(-tt(.55) * 6), .75 * v); add(fx, at, noise(.45, 120, 5000) * np.exp(-tt(.45) * 11), .35 * v)
for n in range(16, 100):
    t = n * B / 4; nb = n / 4; bar = int(t // 2) % 4; ch, r = ch4[bar], bs[bar]
    if t >= 12.5: break
    day = t >= 2
    if n % 4 == 0: add(music, t, KICK, .75)
    if n % 8 == 4: add(music, t, CLAP, .42, .1)
    if n % 4 == 2: add(music, t, OPEN, .16, .2)
    add(music, t, HAT, .09, .3)
    if n % 4 in (2, 3) or n % 8 == 0: add(music, t, bass(r + (12 if n % 8 == 7 else 0), .16), .5)
    if n % 16 in (0, 3, 6, 10, 13): add(music, t, ken([m for m in ch] + [ch[0] + 12], .3), .26, -.15)
    if t >= 4: add(music, t, gay((ch + (ch[0] + 12,))[n % 4] + 12, .3), .13, .35 * (-1) ** n)
    if t >= 10: add(music, t, bell(ch[n % 3] + 24, .4), .07, -.4)
for i in range(4): add(music, i * .5, bell((81, 84, 88, 84)[i], 1.2), .16)
add(music, 0, pad((45, 52, 57, 60), 2.1), .3); add(music, 12.5, pad((45, 52, 57), .6), .2)
riser(1.0, 2.0, .3); riser(3.45, 4.0, .28); riser(9.0, 10.0, .22); whoosh(12.75, .6, .3)
for t, v in ((2, .9), (2.5, 1), (3, 1), (4, .7), (6, .7), (10, 1), (10.5, .9), (11, 1.1)): ne(t, v)
for i in range(16): add(fx, 4 + i * .11, wood(1900 if i % 2 else 1500), .2, .2)
for i in range(4): whoosh(6.06 + i * .08, .22, .22, 500, 7000, (i - 1.5) * .4)
whoosh(5.95, .7, .4)
x = 8.0
while x < 9.75: add(fx, x, wood(1250), .16, rng.uniform(-.5, .5)); x += .035 + .03 * (x - 8)
for i in range(4): add(fx, 9 + i * .25, bell(76 + i * 4, .7), .2, (i - 1.5) * .4); thud(9 + i * .25, .5)
for i in range(14): add(fx, 11 + i * .05, bell(88 + (i * 5) % 14, .4), .06, rng.uniform(-.6, .6))
m = (music + fx)[:N]; e = np.ones(N); q = int(.02 * SR); e[-q:] = np.linspace(1, 0, q); m = np.tanh(1.1 * m * e[:, None]); m *= .9 / np.abs(m).max()
w = wave.open(sys.argv[2], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes()); w.close()
