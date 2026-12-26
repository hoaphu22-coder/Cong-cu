"""Nhạc gõ nhẹ 96 nhịp/phút (đúng 4 ô nhịp = 10 giây nên lặp không vấp), tiếng động và tiếng ngáp tự tạo, trộn dưới giọng.
python audio.py <ra.wav>"""
import json, sys, wave
import numpy as np
SR = 44100; D = 10.; N = int(D * SR); T = D / 3; rng = np.random.default_rng(5); M = json.load(open("moc.json"))
nhac, dong = np.zeros((N, 2)), np.zeros((N, 2))
tt = lambda d: np.arange(int(d * SR)) / SR
def add(bus, t, s, v=1., pan=0.):  # vòng tròn: đuôi âm cuối tràn về đầu
    i = (int(t * SR) + np.arange(len(s))) % N; np.add.at(bus[:, 0], i, s * v * min(1, 1 - pan)); np.add.at(bus[:, 1], i, s * v * min(1, 1 + pan))
def noise(d, lo, hi):
    n = int(d * SR); F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-(lo / np.maximum(f, 1)) ** 2) * np.exp(-(f / hi) ** 2); s = np.fft.irfft(F, n); return s / np.abs(s).max()
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def vibra(m, d=1.6): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-2.8 * t) + .22 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-9 * t)) * (1 + .14 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .06)
def tram(m, d=.55): t = tt(d); f = hz(m); return np.tanh(1.5 * (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) * np.exp(-6 * t))) * np.minimum(1, t / .006) * np.exp(-3.4 * t) * np.minimum(1, (d - t) / .05)
def bung(): t = tt(.12); return (noise(.12, 1400, 5200) * np.exp(-60 * t) + .5 * np.sin(2 * np.pi * 1900 * t) * np.exp(-90 * t))
def trong(): t = tt(.25); return np.sin(2 * np.pi * np.cumsum(50 + 80 * np.exp(-t * 40)) / SR) * np.exp(-t * 14)
BRU = noise(.09, 4500, 12000) * np.exp(-tt(.09) * 38); B = 60 / 96
hop = [(62, 65, 69, 72), (67, 71, 74, 77), (60, 64, 67, 71), (69, 73, 76, 79)]; di = [[38, 41, 45, 44], [43, 47, 50, 49], [36, 40, 43, 47], [45, 43, 40, 37]]
giai = {0: 81, 1.5: 77, 2.5: 74, 4: 79, 5.5: 83, 6.5: 79, 8: 76, 9.5: 79, 10.5: 83, 11: 84, 12: 81, 13.5: 85, 14.5: 76, 15.25: 79}
SW = lambda b: (int(b) + (.6 if b % 1 == .5 else b % 1)) * B
for b in range(16):
    o, n = b // 4, b % 4; add(nhac, b * B, tram(di[o][n]), .3); add(nhac, SW(b + .5), BRU, .07, .3); add(nhac, b * B, BRU, .05, -.3)
    if n % 2: add(nhac, b * B, bung(), .2, .15)
    if n in (0, 2): add(nhac, b * B, trong(), .34 if n == 0 else .22)
    if n in (1, 3):
        for m in hop[o]: add(nhac, SW(b + .5), vibra(m, .5), .04, -.25)
for b, m in giai.items(): add(nhac, SW(b), vibra(m), .13, .2)
# tiếng động
def vut(at, d, v, lo=250, hi=3200): q = tt(d); add(dong, at - d * .6 + D, noise(d, lo, hi) * np.sin(np.pi * (q / d) ** 1.5) ** 2, v)
def tach(at, f, v): t = tt(.07); add(dong, at, np.sin(2 * np.pi * f * t) * np.exp(-90 * t) + .6 * noise(.07, 2000, 9000) * np.exp(-120 * t), v)
def ngap(at, d, f0, v, k=1.):  # nguồn thanh quản qua ba dải cộng hưởng a → o, có hơi
    t = tt(d); q = t / d; f = f0 * (1 + .42 * np.sin(np.pi * np.clip(q * 1.25, 0, 1)) ** 1.3 - .3 * q) * (1 + .012 * np.sin(2 * np.pi * 5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; s = np.zeros_like(t); mo = np.sin(np.pi * np.clip(q * 1.1, 0, 1)) ** .7
    for h in range(1, 26):
        fh = f * h; F = [((450 + 420 * mo) * k, 120, 1.), ((900 + 420 * mo) * k, 150, .6), (2600 * k, 260, .18)]; s += np.sin(ph * h) / h ** .7 * sum(a / (1 + ((fh - c) / w) ** 2) for c, w, a in F)
    s += .5 * noise(d, 500, 3000) * (.35 + .65 * q); s /= np.abs(s).max(); add(dong, at, s * np.minimum(1, t / .18) * np.minimum(1, (d - t) / .45), v)
for i in range(3):
    a = i * T; vut(a, .9, .3, 150, 2600); t = tt(.75); add(dong, a + .15, noise(.75, 700, 4500) * np.sin(np.pi * t / .75) ** 2 * (1 + .5 * np.sin(2 * np.pi * 7 * t)), .07)
    for j, m in enumerate((88, 91, 95, 98)): add(dong, a + .2 + j * .11, vibra(m, .6), .035, (j % 2 - .5) * .6)
    vut(a + T * .92, .8, .16, 400, 5000)
tach(1.25, 1500, .3); ngap(1.3, 1.75, 250, .17, 1.12); t = tt(.5); add(dong, 1.27, sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1240, 1), (2170, .5), (3310, .3))) * np.exp(-11 * t), .06)
for j in range(15): tach(4.6 + .72 * (j / 15) ** .8, 520 + 60 * (j % 3), .13)
t = tt(.8); add(dong, 4.58, noise(.8, 90, 900) * np.sin(np.pi * t / .8), .2); ngap(4.65, 1.8, 118, .2, .86)
tach(7.86, 2300, .32); tach(7.95, 2600, .32); ngap(7.98, 1.7, 185, .16, 1.)
# giọng
with wave.open("giong.wav") as w: sr = w.getframerate(); g = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
gi = np.zeros(N)
for m in M:
    a, b = m["nguon"]; s = g[int(a * sr):int(b * sr)].copy(); k = int(.012 * sr); s[:k] *= np.linspace(0, 1, k); s[-k * 2:] *= np.linspace(1, 0, k * 2); s = np.interp(np.arange(int(len(s) * SR / sr)) * sr / SR, np.arange(len(s)), s); i = int(m["tu"] * SR); s = s[:N - i]; gi[i:i + len(s)] += s
gi *= .55 / np.sqrt(np.mean(gi[np.abs(gi) > .02] ** 2)) * .4
e = np.convolve((np.abs(gi) > .02).astype(float), np.hanning(int(.25 * SR)), "same"); nen = 1 - .45 * np.clip(e / (.03 * SR), 0, 1)
dh = 1 - .5 * np.clip(e / (.03 * SR), 0, 1); out = (nhac * .85) * nen[:, None] + dong * 2.2 * dh[:, None] + gi[:, None]; out = np.tanh(out * 1.05)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); co = np.abs(gi) > .02
print("giọng %.1f dB, nhạc khi có giọng %.1f dB, tiếng động %.1f dB, đỉnh %.2f" % (db(gi[co]), db((nhac * .85 * nen[:, None])[co]), db((dong * 2.2 * dh[:, None])[co]), np.abs(out).max()))
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())
