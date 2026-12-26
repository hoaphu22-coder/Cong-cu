"""Nhạc tự tạo (đàn gảy, chuông nhỏ, trầm, trống, vỗ tay), tiếng động theo mốc cảnh, trộn dưới giọng.
python audio.py <info.json> <giong.wav> <ra.wav>"""
import json, sys, wave
import numpy as np
SR = 44100; ev = json.load(open(sys.argv[1])); D = ev["duration"]; N = int(D * SR); rng = np.random.default_rng(7)
music, fx, amb = (np.zeros((N + SR * 3, 2)) for _ in range(3))
tt = lambda d: np.arange(int(d * SR)) / SR
def add(bus, t, s, v=1., pan=0.):
    i = int(max(0, t) * SR); s = s[:max(0, len(bus) - i)]; bus[i:i + len(s), 0] += s * v * min(1, 1 - pan); bus[i:i + len(s), 1] += s * v * min(1, 1 + pan)
def noise(d, lo, hi):
    n = int(d * SR); F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-(lo / np.maximum(f, 1)) ** 2) * np.exp(-(f / hi) ** 2); s = np.fft.irfft(F, n); return s / np.abs(s).max()
def sweep(a, b, d): t = tt(d); return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (t / d)) / SR)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kal(m, d=1.3): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-3.6 * t) + .35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-6 * t) + .16 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-22 * t)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .05)
def bass(m, d): t = tt(d); f = hz(m); return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t))) * np.minimum(1, t / .008) * np.exp(-2.6 * t) * np.minimum(1, (d - t) / .04)
def pad(ms, d): t = tt(d); return sum(np.sin(2 * np.pi * hz(m) * k * t + p) * a for m in ms for k, a, p in ((1, .6, 0), (1.004, .5, 1), (2, .15, 2))) / len(ms) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5)
def kick(): t = tt(.28); return np.sin(2 * np.pi * np.cumsum(48 + 95 * np.exp(-t * 38)) / SR) * np.exp(-t * 13)
def bell(m, d=1.6): t = tt(d); f = hz(m); return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * q) for r, a, q in ((1, .6, 3), (2.76, .3, 6), (5.4, .15, 11)))
KICK, SNAP, SHK = kick(), noise(.11, 1200, 6500) * np.exp(-tt(.11) * 45), noise(.05, 5000, 14000) * np.exp(-tt(.05) * 80)
# --- nhạc: 126 nhịp/phút, giọng Đô trưởng, đàn gảy và chuông cuối năm; má nhắn thì chỉ còn đàn êm, khớp sổ thì bùng lên ---
def wood(f): t = tt(.09); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-55 * t)
def gay(m, d=.5):  # dây gảy
    f = hz(m); p = int(SR / f); n = int(d * SR); x = np.zeros(n + p); x[:p] = rng.uniform(-1, 1, p); x[:p] = np.convolve(x[:p], np.ones(4) / 4, "same")
    for i in range(p, n + p, p): j = min(p, n + p - i); x[i:i + j] = .5 * (x[i - p:i - p + j] + np.roll(x[i - p:i], 1)[:j]) * .985
    return x[:n] * np.minimum(1, (n - np.arange(n)) / (.05 * SR)) * 1.6
def dan(m, d=1.8): t = tt(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * a * np.exp(-t * (2.0 + k * 1.1)) for k, a in ((1, .7), (2, .35), (3, .16), (4, .08))) * np.minimum(1, t / .004)
def ken(ms, d): t = tt(d); return sum(np.tanh(1.5 * sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in (1, 2, 3, 4, 5))) for m in ms) / len(ms) * np.minimum(1, t / .015) * np.exp(-3.2 * t) * np.minimum(1, (d - t) / .04)
JING = sum(np.sin(2 * np.pi * f * tt(.09)) for f in (5200, 6400, 7900, 9300)) * np.exp(-tt(.09) * 42) * .25; OPEN = noise(.16, 6000, 15000) * np.exp(-tt(.16) * 22)
CLAP = sum(np.pad(noise(.13, 900, 5000) * np.exp(-tt(.13) * 32), (k, 1200 - k)) for k in (0, 530, 1060)) / 1.6
B = 60 / 126; ch4 = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (55, 59, 62)]; goc = (36, 33, 41, 43); toi, (l0, l1), khop, mung, ket, cd = ev["toi"], ev["lang"], ev["khop"], ev["mung"], ev["ket"], ev["chuadau"]
tune = [76, None, 79, 76, 84, None, 79, None, 76, 77, 76, 72, 74, None, 72, None, 77, None, 81, 77, 84, None, 81, None, 79, 77, 74, 77, 79, None, 83, None]; n = 0
while True:
    t = .06 + n * B / 2
    if t > ket - .04: break
    bar = n // 8; ch, r = ch4[bar % 4], goc[bar % 4]; em = l0 - .1 < t < l1 + .2; dem = toi - .1 < t < l0 - .1; ngung = cd - .5 < t < toi - .1; vui = t > mung - .05; phong = l1 + .2 <= t < mung - .05; day = not (em or dem or ngung or phong)
    if em or ngung:
        if em and n % 2 == 0: add(music, t, dan((ch + (ch[0] + 12,))[(n // 2) % 4], 1.8), .2, .15 * (-1) ** (n // 2))
        n += 1; continue
    if n % 8 in (0, 3, 6): add(music, t, bass(r, B * .9), .3 if not dem else .2)
    if n % 2: add(music, t, sum(gay(m, .3) for m in ch), .085, -.3)
    if n % 2 == 0 and (day or phong): add(music, t, KICK, (.5 if n % 4 == 0 else .3) * (1 if day else .6))
    if n % 4 == 2 and day: add(music, t, CLAP, .24, .1)
    if day or phong: add(music, t, JING, .16 if n % 2 else .09, .35); add(music, t + B / 4, SHK, .05, .35)
    if day and n % 2: add(music, t, OPEN, .05, .25)
    if dem: add(music, t, wood(1500 if n % 2 else 1150), .09, .3)
    m = tune[n % 32]
    if m and not dem: add(music, t, gay(m, .6) + .5 * bell(m, .6), .16 if day else .11, .2)
    elif m and n % 4 == 0: add(music, t, bell(m - 12, 1.0), .1, .2)
    if vui and n % 8 in (0, 3): add(music, t, ken([q for q in ch] + [ch[0] + 12], .42), .1, -.1)
    if vui and n % 2 == 0: add(music, t, bell(ch[(n // 2) % 3] + 24, .8), .05, -.4)
    n += 1
for j, m in enumerate((48, 60, 64, 67, 72, 76, 79, 84)): add(music, ket + .02 + j * .05, gay(m, 1.6) + .4 * bell(m, 1.6), .22, (j % 3 - 1) * .3)
add(music, ket + .02, ken((60, 64, 67, 72), 1.2), .14); add(amb, 0, noise(D, 90, 420), .008)
# --- tiếng động ---
def whoosh(at, d=.5, v=.3, lo=300, hi=3800, pan=0): q = tt(d); add(fx, at - d * .62, noise(d, lo, hi) * np.sin(np.pi * (q / d) ** 1.5) ** 2, v, pan)
def pop(at, f=500, v=.25, pan=0): add(fx, at, sweep(f, f * 2.3, .09) * np.exp(-tt(.09) * 28), v, pan)
def thud(at, v=.6): add(fx, at, sweep(190, 48, .3) * np.exp(-tt(.3) * 13), v); add(fx, at, noise(.1, 300, 3000) * np.exp(-tt(.1) * 38), v * .6)
def slide(at, a, b, d, v=.15): add(fx, at, sweep(a, b, d) * np.sin(np.pi * tt(d) / d), v)
def boing(at, v=.2, a=180, b=420): q = tt(.28); add(fx, at, np.sin(2 * np.pi * np.cumsum(a + (b - a) * q / .28 + 40 * np.sin(2 * np.pi * 18 * q)) / SR) * np.exp(-q * 9), v)
def riser(a, b, v=.2): d = b - a; q = tt(d); add(fx, a, noise(d, 400, 6000)[:len(q)] * (q / d) ** 2.2, v); add(fx, a, sweep(180, 720, d) * (q / d) ** 2, v * .5)
def reo(at, v, d=1.7):  # đám đông reo: nhiều giọng "ê" trượt lên
    q = tt(d); s = np.zeros(len(q))
    for i in range(16): f = rng.uniform(190, 520) * (1 + .22 * np.minimum(1, q / .35) - .1 * q / d) * (1 + .012 * np.sin(2 * np.pi * rng.uniform(4, 7) * q + i)); p = 2 * np.pi * np.cumsum(f) / SR; s += sum(np.sin(k * p) * np.exp(-((k * f - 800) / 700) ** 2) for k in range(1, 7)) * rng.uniform(.5, 1)
    add(fx, at, (s / 16 + .12 * noise(d, 700, 4500)) * np.minimum(1, q / .12) * np.exp(-q * 1.5) * np.minimum(1, (d - q) / .3), v)
def giay(at, v, d=.12): add(fx, at, noise(d, 1800, 9000) * np.sin(np.pi * tt(d) / d) ** .6, v)
for k, t, v, p in ev["fx"]:
    if k == "nhip": thud(t, .6 * v); add(fx, t, OPEN, .2 * v)
    elif k.startswith("ding") and k != "ding2": add(fx, t, bell(72 + 5 * int(k[4]), 1.2), .22 * v)
    elif k == "ding2": add(fx, t, bell(84, .9) + bell(88, .9), .1 * v)
    elif k == "phao": slide(t - .7, 500, 1500, .65, .05 * v); add(fx, t, noise(.9, 60, 900) * np.exp(-tt(.9) * 6), .55 * v, p); add(fx, t + .12, noise(1.1, 2500, 11000) * np.exp(-tt(1.1) * 3.5) * (rng.random(len(tt(1.1))) > .93), .4 * v, p)
    elif k == "reo": reo(t, .5 * v)
    elif k == "vut": whoosh(t, .46, .34 * v)
    elif k == "soat": [giay(t + i * .075, .16 * v) for i in range(6)]
    elif k == "cua": add(fx, t, sweep(140, 90, .2) * np.exp(-tt(.2) * 14), .4 * v); whoosh(t + .1, .5, .22 * v, 200, 2200)
    elif k == "go": [add(fx, t + i * .075 + .02 * rng.random(), wood(1500 + 900 * rng.random()), (.10 + .06 * rng.random()) * v) for i in range(int(p * 13) or 13)]
    elif k == "phich": thud(t, .45 * v)
    elif k == "chan": add(fx, t, wood(260 + 90 * rng.random()), .28 * v, p)
    elif k == "demtien": [giay(t + i * .034, .15 * v, .04) for i in range(26)]; add(fx, t, sweep(180, 260, .9) * np.minimum(1, (.9 - tt(.9)) / .1), .05 * v); add(fx, t + .95, bell(88, .5), .12 * v)
    elif k == "xu": add(fx, t, bell(93 + int(rng.integers(0, 5)), .5), .13 * v, p)
    elif k == "chuong": q = tt(.5); add(fx, t, (np.sin(2 * np.pi * 1350 * q) + np.sin(2 * np.pi * 1700 * q)) * (np.sin(2 * np.pi * 22 * q) > 0) * np.minimum(1, (.5 - q) / .08), .1 * v, p)
    elif k == "mayin": [add(fx, t + i * .11, noise(.08, 500, 3500) * np.sin(np.pi * tt(.08) / .08), .22 * v, p) for i in range(12)]; add(fx, t, sweep(240, 300, 1.2) * np.minimum(1, (1.2 - tt(1.2)) / .1), .05 * v, p)
    elif k == "trua": whoosh(t + .6, 1.6, .18 * v, 200, 2600)
    elif k == "tich": add(fx, t, wood(1900), .3 * v); add(fx, t + .2, wood(1500), .25 * v)
    elif k == "da": [add(fx, t + i * .06, bell(98 + 3 * i, .25), .1 * v) for i in range(3)]
    elif k == "rit": riser(t, t + (.5 if v < .6 and abs(t - (cd - .5)) < .1 else .9), .16)
    elif k == "ram": thud(t, 1.0); add(fx, t, noise(.6, 80, 2500) * np.exp(-tt(.6) * 8), .6); [giay(t + .15 + i * .08, .12) for i in range(8)]
    elif k == "oi": boing(t, .25 * v, 420, 150)
    elif k == "dem": add(fx, t, pad((36, 43), 2.2), .3 * v)
    elif k == "chuong12": [add(fx, t + i * .62, bell(55, 1.8), .16 * v) for i in range(3)]
    elif k == "so": thud(t, .4 * v); slide(t, 300, 1200, .8, .06); [add(fx, t + .1 + i * .06, bell(79 + (i * 5) % 17, .5), .05) for i in range(12)]
    elif k == "buzz": q = tt(.36); add(fx, t, np.sign(np.sin(2 * np.pi * 155 * q)) * (np.sin(2 * np.pi * 5.6 * q) > -.2), .13 * v)
    elif k == "rung": [add(fx, t + i * .34, np.sin(2 * np.pi * 155 * tt(.22)) * np.sin(np.pi * tt(.22) / .22) ** .4, .22 * v) for i in range(3)]
    elif k == "nhantin": add(fx, t, bell(84, .7), .16 * v); add(fx, t + .11, bell(91, .8), .16 * v)
    elif k == "nhantin2": pass
    elif k == "khop": thud(t, .5); [add(fx, t + i * .05, bell(72 + q, 1.3), .15) for i, q in enumerate((0, 4, 7, 12, 16))]
    elif k == "phaogiay": thud(t, .5 * v); add(fx, t, noise(.5, 1500, 9000) * np.exp(-tt(.5) * 9), .3 * v)
    elif k == "logo": [add(fx, t + i * .06, bell(79 + q, 1.2), .09 * v) for i, q in enumerate((0, 5, 9))]
    else: raise SystemExit("thiếu tiếng " + k)
# --- trộn: giọng chuẩn, nhạc tự hạ khi có lời ---
with wave.open(sys.argv[2]) as w: sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
v = np.interp(np.arange(int(len(v) / sr * SR)) / SR * sr, np.arange(len(v)), v); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
rms = lambda x: np.sqrt(np.mean(x ** 2)); act = np.abs(voice) > .02; voice *= .16 / rms(voice[act]); voice = np.tanh(voice * 1.25) / 1.25
hop = 441; e = np.array([np.abs(voice[i:i + hop]).max() for i in range(0, N, hop)]); e = np.array([e[max(0, i - 8):i + 28].max() for i in range(len(e))]) > .03; k = np.hanning(25); e = np.convolve(e, k / k.sum(), "same"); duck = np.interp(np.arange(N), np.arange(len(e)) * hop, e)
music, fx, amb = (b[:N] for b in (music, fx, amb)); music = music * (.055 / rms(music[act])) * 2.0; mg = 1 - .56 * duck; on = act
bed = music * mg[:, None] + fx * (.6 - .24 * duck)[:, None] + amb; mix = bed + voice[:, None]; fade = np.clip((D - tt(D)) / .7, 0, 1)[:N]; mix[:len(fade)] *= fade[:, None]
print("giọng / nhạc khi có lời: %.1f dB" % (20 * np.log10(rms(voice[on]) / rms((music * mg[:, None]).mean(1)[on]))))
mix = np.tanh(mix * 1.1); mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[3], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
