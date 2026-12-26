"""Nhạc tự tạo kiểu Cuba (đàn dây gảy, trầm, trống conga, thanh gõ), tiếng sóng và tiếng động, trộn dưới giọng.
python audio.py <info.json> <giong.wav> <ra.wav>"""
import json, sys, wave
import numpy as np
SR = 44100; ev = json.load(open(sys.argv[1])); K = ev["K"]; c = ev["cuts"]; D = ev["duration"]; N = int(D * SR); rng = np.random.default_rng(11)
music, fx, amb = (np.zeros((N + SR * 4, 2)) for _ in range(3)); tt = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(bus, t, s, v=1., pan=0.):
    i = int(max(0, t) * SR); s = s[:max(0, len(bus) - i)]; bus[i:i + len(s), 0] += s * v * min(1, 1 - pan); bus[i:i + len(s), 1] += s * v * min(1, 1 + pan)
def noise(d, lo, hi):
    n = int(d * SR); F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-(lo / np.maximum(f, 1)) ** 2) * np.exp(-(f / hi) ** 2); s = np.fft.irfft(F, n); return s / np.abs(s).max()
def sweep(a, b, d): t = tt(d); return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (t / d)) / SR)
mem = {}
def gui(m, d=1.1): # dây gảy: tổng họa âm, họa âm cao tắt nhanh
    if (m, d) not in mem: t = tt(d); f = hz(m); mem[m, d] = sum(np.sin(2 * np.pi * f * k * (1 + .0002 * k * k) * t) * abs(np.sin(np.pi * k * .19)) / k ** 1.15 * np.exp(-(2.2 + 1.1 * k) * t) for k in range(1, 13)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .05)
    return mem[m, d]
def bass(m, d): t = tt(d); f = hz(m); return np.tanh(1.5 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t))) * np.minimum(1, t / .008) * np.exp(-2.4 * t) * np.minimum(1, (d - t) / .04)
def conga(f, d=.24): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-t * 60))) / SR) * np.exp(-t * 17) + noise(d, 900, 4000) * np.exp(-t * 90) * .35
def pad(ms, d): t = tt(d); return sum(np.sin(2 * np.pi * hz(m) * k * t + p) * a for m in ms for k, a, p in ((1, .6, 0), (1.005, .5, 1), (2, .2, 2), (3, .07, 0))) / len(ms) * np.minimum(1, t / .7) * np.minimum(1, (d - t) / .7)
def kick(): t = tt(.26); return np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 40)) / SR) * np.exp(-t * 13)
clave = lambda: np.sin(2 * np.pi * 2350 * tt(.07)) * np.exp(-tt(.07) * 65); bell = lambda m, d=1.6: sum(np.sin(2 * np.pi * hz(m) * r * tt(d)) * a * np.exp(-tt(d) * q) for r, a, q in ((1, .6, 3), (2.76, .3, 6), (5.4, .15, 11)))
KICK, SHK = kick(), noise(.06, 5000, 13000) * np.exp(-tt(.06) * 60); CH, CL, SLAP = conga(310), conga(205), conga(390, .14)
B = 60 / 116; prog = [(57, 60, 64), (55, 59, 62), (53, 57, 60), (52, 56, 59)]; warm = [(53, 57, 60), (55, 59, 62), (57, 60, 64), (55, 59, 62)]; mel = [76, None, None, 74, 72, None, 71, 69, None, None, 72, None, 71, None, 67, None, 69, None, 72, None, 76, None, 77, 76, None, None, 74, None, 71, None, 68, None]
quiet = lambda t: K["xuong"] - .3 < t < K["bien"]; hush = lambda t: K["bien"] <= t < ev["K"]["ngu"]; fight = lambda t: K["goi"] - .4 < t < K["jaw"] + .1; dream = lambda t: K["ngu"] <= t
n = 0
while (t := .05 + n * B / 2) < D - 2.2:
    bar = n // 8; ch = (warm if dream(t) else prog)[bar % 4]; s = n % 8; full = not (quiet(t) or hush(t)); dive = K["dive"] < t < K["dai"]
    if full or n % 4 == 0:
        a = ch[[0, 2, 1, 2, 0, 1, 2, 1][s]] + (12 if s in (3, 6) else 0); add(music, t, gui(a), .34 if full else .22, -.3)
        if full and s in (3, 6) and not dive:
            for j, m in enumerate(ch): add(music, t + j * .008, gui(m + 12, .5), .16, .25)
    if s in ((0, 3, 6) if full else (0,)) and not hush(t): add(music, t, bass(ch[0] - 12, B * 1.3), .3)
    if full and not dive:
        for q, h, v in ((2, SLAP, .16), (3, CL, .13), (6, CH, .2), (7, CH, .15), (4, CL, .12)):
            if s == q: add(music, t, h, v * (1.5 if fight(t) else 1), .3)
        if s % 4 == 0: add(music, t, KICK, .42)
        add(music, t, SHK, .09 if n % 2 else .05, -.45)
        if n % 16 in (0, 3, 6, 10, 12): add(music, t, clave(), .06, .5)
    if fight(t): add(music, t, conga(120, .3), .34 if s % 2 == 0 else .2); add(music, t + B / 4, conga(150, .2), .16)
    if mel[n % 32] and full and not fight(t) and not dive: add(music, t, gui(mel[n % 32], .9), .3, .15); add(music, t + .012, gui(mel[n % 32] - 12, .9), .12, .15)
    n += 1
add(music, K["bien"], pad((45, 52, 57), K["kt"] - K["bien"] + .6), .22); add(music, K["kt"], pad((41, 53, 57, 60), K["bai"] - K["kt"] + .8), .3); add(music, K["bai"], pad((43, 55, 59, 62, 67), K["ngu"] - K["bai"] + 1), .32)
add(music, K["mo"], pad((53, 57, 60, 64), 4.5), .1)
for j, m in enumerate((45, 57, 60, 64, 69, 72, 76, 81)): add(music, D - 2.15 + j * .06, gui(m, 1.9), .36, (j % 3 - 1) * .3)
# sóng biển thở
w = noise(D + 1, 200, 2600)[:N]; q = np.arange(N) / SR; sw = .35 + .65 * np.sin(np.pi * ((q / 4.3) % 1)) ** 2; add(amb, 0, w * sw, .028, -.2); add(amb, 0, noise(D + 1, 80, 500)[:N], .012, .2)
def whoosh(at, d=.5, v=.3, lo=300, hi=3800): q = tt(d); add(fx, at - d * .6, noise(d, lo, hi) * np.sin(np.pi * (q / d) ** 1.5) ** 2, v)
def thud(at, v=.6): add(fx, at, sweep(180, 46, .32) * np.exp(-tt(.32) * 12), v); add(fx, at, noise(.1, 300, 3000) * np.exp(-tt(.1) * 38), v * .5)
def spl(at, v=.5): d = .95; q = tt(d); add(fx, at, noise(d, 500, 6500) * np.minimum(1, q / .012) * np.exp(-q * 5), v); add(fx, at, sweep(240, 70, .35) * np.exp(-tt(.35) * 9), v * .6)
def drip(at, v=.18): add(fx, at, sweep(700, 1500, .06) * np.exp(-tt(.06) * 30), v)
def riser(a, b, v=.18): d = b - a; q = tt(d); add(fx, a, noise(d, 400, 6000)[:len(q)] * (q / d) ** 2.4, v)
def page(at, v=.3): d = .5; q = tt(d); add(fx, at, noise(d, 1800, 9000) * (np.sin(np.pi * q / d) ** 2 * (.6 + .4 * np.sin(q * 90))), v)
wood = lambda f, d=.12: (np.sin(2 * np.pi * f * tt(d)) + .5 * np.sin(2 * np.pi * f * 1.5 * tt(d))) * np.exp(-tt(d) * 40)
for i in range(16): add(fx, .1 + 2.4 * (1 - (1 - i / 16) ** .45), clave(), .05, .3)
thud(ev["T"][0] + 2.45, .3)
for i in range(4): drip(2.3 + i * .33, .1)
whoosh(c[1] + .5, 1.0, .2); spl(c[1] + 1.75, .22); page(K["row"] - .7, .32); whoosh(K["row"] + .3, .7, .22); add(fx, c[1] + 1.0, bell(81), .05)
t = K["row"] + .6
while t < K["rung"] - .4: add(fx, t, noise(.5, 300, 2600) * np.sin(np.pi * tt(.5) / .5) ** 2, .13); add(fx, t + .1, wood(260), .1); t += 2 * np.pi / 4.2
for i in range(8): add(fx, K["rung"] + .1 + i * .13, gui(88, .12), .1)
add(fx, K["cang"], gui(40, .8), .8); thud(K["cang"], .55); spl(K["cang"] + .02, .3)
add(fx, K["dive"], sweep(500, 90, .8) * np.exp(-tt(.8) * 3), .25); spl(K["dive"] + .05, .35)
for i in range(16): drip(K["dive"] + .3 + i * .22, .05)
add(fx, K["big"] - .35, sweep(75, 48, 1.3) * np.sin(np.pi * tt(1.3) / 1.3), .4); add(fx, K["dai"] + .3, bell(76, .9), .08)
whoosh(K["tow"], .5, .3)
for i in range(6): spl(K["tow"] + .2 + i * .42, .1)
riser(K["tay"] - .1, K["ruom"], .1); thud(K["ruom"], .35); drip(K["ruom"] + .5); drip(K["ruom"] + .8); add(fx, K["buong"] - .3, noise(.5, 200, 900) * np.sin(np.pi * tt(.5) / .5), .22)
spl(K["leap"] + .05, .5); whoosh(K["leap"] + .42, .4, .3); thud(K["leap"] + .47 * (K["buoc"] - K["leap"]), .6); spl(K["buoc"] - .25, .6)
add(fx, K["buoc"] + .3, wood(300), .25); add(fx, K["buoc"] + .6, wood(340), .25); q = tt(.6); add(fx, K["sail"], noise(.6, 150, 1800) * (np.sin(q * 60) * .4 + .6) * np.exp(-q * 5), .4)
add(fx, K["goi"] - .2, sweep(60, 44, 1.6) * np.sin(np.pi * tt(1.6) / 1.6), .45)
for h in ("hit1", "hit2"): spl(K[h] - .4, .35); whoosh(K[h] - .04, .3, .35, 400, 2600); thud(K[h], .85); add(fx, K[h], wood(210), .6); spl(K[h] + .35, .3)
riser(K["jaw"] - .5, K["jaw"] + .38, .3); thud(K["jaw"] + .4, .9); add(fx, K["jaw"] + .4, wood(700), .35)
add(fx, K["ben"] + .5, wood(170, .3), .2); [add(fx, K["xuong"] + i * .07, wood(900 + (i * 173) % 600), .09, i / 12 - .5) for i in range(12)]
for i in range(3): thud(K["hill"] + .25 + i * .6, .16)
thud(K["thua"] + .1, .5); add(fx, K["thua"] + .14, wood(190, .25), .4); whoosh(K["bien"], .6, .22)
for i, x in enumerate(ev["quote"]): add(fx, x, KICK, .3 if i < 7 else .45)
add(fx, K["huy"] + .35, noise(.25, 1500, 8000) * np.exp(-tt(.25) * 25), .16); [add(fx, K["bai"], bell(m, 1.8), .06) for m in (79, 83, 86)]
whoosh(K["mo"] + .35, 1.0, .16); d = .9; q = tt(d); add(fx, K["su"] + .1, np.tanh(3 * np.sin(2 * np.pi * np.cumsum(95 - 30 * q) / SR) * (1 + .6 * np.sin(2 * np.pi * 27 * q))) * np.sin(np.pi * q / d) ** 2 + noise(d, 150, 900) * np.sin(np.pi * q / d) ** 2 * .4, .14)
whoosh(K["out"] + .5, .9, .16); page(K["close"] + .3, .32); thud(K["close"] + .95, .4)
with wave.open(sys.argv[2]) as f: sr = f.getframerate(); v = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
v = np.interp(np.arange(int(len(v) / sr * SR)) / SR * sr, np.arange(len(v)), v); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
rms = lambda x: np.sqrt(np.mean(x ** 2)); act = np.abs(voice) > .02; voice *= .16 / rms(voice[act]); voice = np.tanh(voice * 1.25) / 1.25
hop = 441; e = np.array([np.abs(voice[i:i + hop]).max() for i in range(0, N, hop)]); e = np.array([e[max(0, i - 8):i + 28].max() for i in range(len(e))]) > .03; k = np.hanning(25); e = np.convolve(e, k / k.sum(), "same"); duck = np.interp(np.arange(N), np.arange(len(e)) * hop, e)
music, fx, amb = (b[:N] for b in (music, fx, amb)); music = music * (.055 / rms(music[act])) * 1.9; mg = 1 - .55 * duck
mix = music * mg[:, None] + fx * (.6 - .24 * duck)[:, None] + amb + voice[:, None]; fade = np.clip((D - q0) / .7, 0, 1) if (q0 := np.arange(N) / SR) is not None else 1; mix *= fade[:, None]
print("giọng / nhạc khi có lời: %.1f dB; giọng / tiếng động: %.1f dB" % (20 * np.log10(rms(voice[act]) / rms((music * mg[:, None]).mean(1)[act])), 20 * np.log10(rms(voice[act]) / rms((fx * (.6 - .24 * duck)[:, None]).mean(1)[act]))))
mix = np.tanh(mix * 1.1); mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[3], "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
