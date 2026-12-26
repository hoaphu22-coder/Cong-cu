"""Nhạc nền piano ấm, nhịp nhẹ 88, và tiếng động. python audio.py <thư mục có info.json> <ra.wav>"""
import json, sys, wave, subprocess, numpy as np
d, ra = sys.argv[1:3]; I = json.load(open(f"{d}/info.json")); sr = 48000; N = int(I["duration"] * sr); rng = np.random.default_rng(3); C = I["cuts"]
mus, fx = np.zeros((N, 2)), np.zeros((N, 2))
def put(b, x, t, g=1, pan=0):
    i = int(t * sr)
    if i < 0 or i >= N: return
    x = x[:N - i] * g; b[i:i + len(x), 0] += x * (1 - max(0, pan)); b[i:i + len(x), 1] += x * (1 + min(0, pan))
T = lambda s: np.arange(int(s * sr)) / sr
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def lp(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(X / (1 + (q / f) ** 4), len(x))
def piano(m, s=2.6, v=1): t = T(s); f = hz(m); return v * sum(np.sin(2 * np.pi * f * k * t * (1 + .0003 * k * k)) * np.exp(-t * (1.1 + .75 * k)) / k ** 1.7 for k in range(1, 8)) * np.minimum(1, t / .006) * np.minimum(1, (s - t) / .1)
def pad(ms, s): t = T(s); return sum(np.sin(2 * np.pi * hz(m) * r * t + p) for m in ms for r, p in ((1, 0), (1.004, 1), (.997, 2))) * np.minimum(1, t / .9) * np.minimum(1, (s - t) / .9) / 9
nl = lambda s: rng.standard_normal(int(s * sr)); beat = 60 / 88; bar = beat * 4
ch = [(50, 57, 60, 65, 69), (46, 58, 62, 65, 69), (53, 57, 60, 64, 67), (48, 55, 62, 64, 67)]
kick = lambda: (lambda t: np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 10))(T(.4)); hat = lambda: (lambda n: n - lp(n, 7000))(nl(.07)) * np.exp(-T(.07) * 70); rimc = lambda: lp(nl(.12), 2600) * np.exp(-T(.12) * 42)
b, k = 0, 0
while b < I["duration"]:
    c = ch[k % 4]; put(mus, pad(c[1:], bar + 1), b, .16); put(mus, piano(c[0] - 12, 3, 1), b, .34); put(mus, piano(c[0] - 12, 1.6, 1), b + beat * 2.5, .2)
    for j, q in enumerate([1, 3, 2, 4, 3, 2, 4, 3]): put(mus, piano(c[q] + 12, 2, .8 + .2 * rng.random()), b + j * beat / 2 + rng.random() * .008, .13 if j % 2 else .19, (-.3, .3)[j % 2])
    if k:  # nhịp vào sau một ô
        for j in (0, 2.5): put(mus, kick(), b + j * beat, .42)
        for j in (1, 3): put(mus, rimc(), b + j * beat, .16, .1)
        for j in range(8): put(mus, hat(), b + j * beat / 2, .07 if j % 2 else .035, -.25)
    b += bar; k += 1
def whoosh(s, a, z): n = nl(s); t = T(s) / s; return (lp(n, a) * (1 - t) + lp(n, z) * t) * np.sin(np.pi * t) ** 2
def bell(m, s=2): t = T(s); return sum(np.sin(2 * np.pi * hz(m) * r * t) * np.exp(-t * e) * g for r, e, g in ((1, 2.2, 1), (2.76, 4, .4), (5.4, 7, .2))) * np.minimum(1, t / .003)
def boom(f=52, s=1.1, dr=9): t = T(s); return np.sin(2 * np.pi * (f * t + 7 * (1 - np.exp(-t * 26)))) * np.exp(-t * dr * .5) + .5 * lp(nl(s), 900) * np.exp(-t * dr * 2.2)
def riser(s): t = T(s) / s; n = nl(s); return (lp(n, 900) * (1 - t) + lp(n, 6500) * t) * t ** 2.2
def chuong(ms, t0, g, st=.06, pan=.2): [put(fx, bell(m, 1.9), t0 + i * st, g, pan) for i, m in enumerate(ms)]
put(fx, whoosh(1.4, 700, 3800), -.0, .5); [put(fx, lp(nl(.03), 3200) * np.exp(-T(.03) * 130), .1 + i * .13, .28, (-.4, .4)[i % 2]) for i in range(int(I["ham"] / .13) + 14)]
put(fx, whoosh(.7, 900, 4200), I["ham"] - .5, .5)
for c in C[1:]: put(fx, whoosh(.7, 600, 3400), c - .42, .5)
for q in I["slam"]: put(fx, boom(), q, .6); put(fx, (lambda n: n - lp(n, 3000))(nl(.5)) * np.exp(-T(.5) * 9), q, .12)
for a0, b0 in I["tu"]: put(fx, riser(b0 - a0), a0, .26); chuong((74, 78, 81, 86), b0 - .1, .09)
put(fx, whoosh(1.2, 1800, 5000), I["open"] - .1, .4, .3)
put(fx, riser(1.3), I["boom"] - 1.3, .3, .2); put(fx, boom(44, 1.4, 6), I["boom"], .85, .1)
for i in range(26): put(fx, bell(92 + int(rng.integers(0, 22)), .5), I["boom"] + rng.random() ** 2 * .9, .05 + .06 * rng.random(), rng.random() - .3)
for i, q in enumerate(I["card"]): put(fx, whoosh(.45, 900, 3500), q - .15, .3, -.4 + i * .27); put(fx, boom(70, .4, 18), q + .3, .3); put(fx, bell((69, 72, 76, 81)[i], 1.2), q + .3, .12, -.4 + i * .27)
for q in I["thud"]: put(fx, boom(78, .45, 16), q, .42, .4)
chuong((74, 77, 81, 86, 89), I["land"] - .1, .12); chuong((77, 81, 84, 89, 93, 96), I["buom"], .08, .08, -.1)
put(fx, whoosh(1.5, 900, 4500), I["pass"] - .9, .6, .1); chuong((89, 86, 81, 77), I["pass"] + .2, .07, .09, .3)
wv = subprocess.run(["ffmpeg", "-v", "error", "-i", "giong.wav", "-af", "highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
v = np.zeros(N); y = np.frombuffer(wv, "<f4"); v[:min(N, len(y))] = y[:N]
rms = lambda x: np.sqrt(np.mean(x ** 2)) + 1e-9; on = np.convolve(np.abs(v) > .015, np.ones(4800) / 4800, "same") > .05
v /= rms(v[on]); mus *= 10 ** (-13 / 20) / rms(mus.mean(1)); env = np.convolve(on.astype(float), np.ones(14400) / 14400, "same")[:, None]; mus *= 1.45 - .45 * env; fx *= 10 ** (-15 / 20) / rms(fx.mean(1)[np.abs(fx.mean(1)) > 1e-3])
fade = np.minimum(1, (N - np.arange(N)) / sr / 1.3)[:, None]; mix = (v[:, None] + (mus + fx) * fade); mix *= .2
print("giọng hơn nhạc %.1f dB, hơn tiếng động %.1f dB" % (20 * np.log10(rms(v[on]) / rms(mus.mean(1)[on])), 20 * np.log10(rms(v[on]) / rms(fx.mean(1)[on]))))
raw = ra + ".raw.wav"; w = wave.open(raw, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix * .8, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; L = json.loads(m[m.rindex("{"):])
g = -14 - float(L["input_i"]); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={g}dB,alimiter=limit=0.84:level=false", "-ar", "48000", ra], check=True)
