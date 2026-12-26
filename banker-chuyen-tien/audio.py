"""Nhạc tự tạo (đàn gỗ, ghi-ta, sáo, trầm, trống), tiếng động theo mốc cảnh, trộn dưới giọng.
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
def wood(f): t = tt(.09); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-55 * t)
# --- nhạc: 118 nhịp/phút, giọng Fa trưởng, đàn gỗ và ghi-ta nhún nhảy kiểu lên đường đi chơi; "Khoan" thì nín, cất cánh thì mở rộng ---
def mari(m, d=.7): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-7 * t) + .3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-22 * t) + .08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-60 * t)) * np.minimum(1, t / .0015) * np.minimum(1, (d - t) / .05)
def ghita(ms, v=1, len_=.32):
    n_ = int(len_ * SR); o = np.zeros(n_ + 2400)
    for j, m in enumerate(ms):
        p = int(SR / hz(m)); x = np.zeros(n_ + p); x[:p] = rng.uniform(-1, 1, p); x[:p] = np.convolve(x[:p], np.ones(6) / 6, "same")
        for i in range(p, n_ + p, p): e = min(p, n_ + p - i); x[i:i + e] = .5 * (x[i - p:i - p + e] + np.roll(x[i - p:i], 1)[:e]) * .975
        o[j * 420:j * 420 + n_] += x[:n_] * np.minimum(1, (n_ - np.arange(n_)) / (.06 * SR))
    return o * v / len(ms) * 2.2
def sao(m, d): t = tt(d); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .3)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .12 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .08)
B = 60 / 118; ch4 = [(65, 69, 72), (64, 67, 72), (62, 65, 69), (62, 65, 70)]; goc = (41, 36, 38, 34); (n0, n1), (l0, l1), (b0, b1), (t0, t1), ket = ev["ngung"], ev["lo"], ev["bay"], ev["tro"], ev["ket"]
tune = [77, 81, None, 84, None, 81, 79, None, 76, 79, None, 84, None, 79, 76, None, 74, 77, None, 81, None, 77, 74, None, 82, None, 81, 79, None, 77, None, 72]; n = 0
while True:
    t = .3 + n * B / 2
    if t > ket - .04: break
    bar = n // 8; ch, r = ch4[bar % 4], goc[bar % 4]; nin = n0 - .05 < t < n1 + .1; soi = n1 + .1 <= t < l0; loa = l0 <= t < l1; bay = b0 < t < t0; tro = t0 <= t < t1
    if nin: n += 1; continue
    if soi:
        if n % 2 == 0: add(music, t, mari(ch[(n // 2) % 3] - 12, .3), .26)
        n += 1; continue
    if loa:
        if n % 4 == 0: add(music, t, pad([q - 12 - (1 if j == 1 else 0) for j, q in enumerate(ch)], B * 2.2), .16)
        if n % 2 == 0: add(music, t, wood(900), .12)
        n += 1; continue
    if tro:
        if n % 2 == 0: add(music, t, mari((ch + (ch[0] + 12,))[(n // 2) % 4], 1.2), .24, .2 * (-1) ** (n // 2))
        if n % 8 == 0: add(music, t, pad(ch, B * 4.2), .15)
        n += 1; continue
    if n % 8 in (0, 3, 4, 7): add(music, t, bass(r + (12 if n % 8 == 7 else 0), B * .7), .32)
    if n % 8 in (1, 2, 4, 5, 7): add(music, t, ghita(ch, .16 if n % 2 else .12), 1, -.3)
    if n % 4 == 0: add(music, t, KICK, .5)
    if n % 4 == 2: add(music, t, SNAP, .24, .1)
    add(music, t, SHK, .09 if n % 2 else .05, .35)
    q = tune[n % 32]
    if q: add(music, t, mari(q), .2, .2)
    if bay and n % 4 == 0: add(music, t, sao(ch[(n // 4) % 3] + 12, B * 1.9), .1); add(music, t, pad([x + 12 for x in ch], B * 2), .12)
    if t >= t1 and n % 8 == 0: add(music, t, sao(ch[0] + 12, B * 1.8), .06, -.2)
    n += 1
for j, m in enumerate((53, 65, 69, 72, 77, 81, 84)): add(music, ket + .02 + j * .06, mari(m, 1.6) , .3, (j % 3 - 1) * .3)
add(music, ket + .02, ghita((65, 69, 72, 77), .3, 1.4)); add(music, ket + .02, pad((53, 65, 69, 72, 77), 2.6), .22); add(amb, 0, noise(D, 120, 700), .008)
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
    if k == "lat": [add(fx, t + i * .031 + .01 * rng.random(), wood(700 + 500 * rng.random()) * .6 + np.pad(noise(.03, 1500, 7000), (0, int(.09 * SR) - int(.03 * SR))) * .5, .17 * v * (1 - i / 26), p) for i in range(20)]
    elif k == "vut": whoosh(t, .5, .36 * v)
    elif k == "lao": whoosh(t, .75, .5 * v, 200, 5200); slide(t - .35, 260, 900, .5, .06)
    elif k == "buoc": [add(fx, t + i * .24, wood(330), .22) for i in range(4)]
    elif k == "cham": pop(t, 620, .26 * v)
    elif k == "go": [add(fx, t + i * .056, wood(1500 + 700 * rng.random()), .13) for i in range(17)]
    elif k == "ting": add(fx, t, bell(84, .9), .16 * v)
    elif k == "ok": add(fx, t, bell(77, .8), .15 * v); add(fx, t + .09, bell(84, 1.0), .17 * v)
    elif k == "nep": giay(t, .3 * v, .13); add(fx, t + .09, noise(.03, 1500, 8000), .2 * v)
    elif k == "treo": giay(t, .14); add(fx, t + .1, bell(89, .5), .1); add(fx, t + .16, bell(86, .5), .07)
    elif k == "ha": slide(t, 900, 300, max(.25, v), .07)
    elif k == "dap": thud(t, .5); giay(t, .14, .2)
    elif k == "dau": thud(t, .8); add(fx, t, noise(.05, 300, 2500), .3)
    elif k == "no": q = tt(max(.3, v)); add(fx, t, noise(max(.3, v), 200, 1600)[:len(q)] * (q / q[-1]) ** 1.4 * (.75 + .25 * np.sin(2 * np.pi * 22 * q)), .3)
    elif k == "rao": thud(t, .7); boing(t + .02, .14, 420, 210)
    elif k == "phanh": q = tt(.42); add(fx, t, np.sin(2 * np.pi * np.cumsum(1500 - 900 * q / .42 + 60 * np.sin(2 * np.pi * 34 * q)) / SR) * np.exp(-q * 5) * np.minimum(1, q / .01), .1); add(fx, t, noise(.42, 900, 5000) * np.exp(-tt(.42) * 7), .22)
    elif k == "oi": boing(t, .2 * v, 420, 150)
    elif k == "sap": thud(t, .5); add(fx, t, bell(60, .5), .14)
    elif k == "roi": slide(t, 1400, 500, max(.2, v), .07)
    elif k == "tich": add(fx, t, wood(1900), .2); add(fx, t + .03, bell(84 + int(p * 14), .4), .1 * v)
    elif k == "cat": q = tt(max(.3, v)); u = q / q[-1]; add(fx, t, noise(q[-1] + 1 / SR, 150, 3800)[:len(q)] * u ** 2.6, .17); add(fx, t, sweep(140, 620, q[-1] + 1 / SR)[:len(q)] * u ** 2, .05)
    elif k == "gio": q = tt(v); add(fx, t, noise(v, 200, 1500)[:len(q)] * np.sin(np.pi * q / v) ** .7, .3)
    elif k == "dapnhe": giay(t, .2, .2); pop(t, 480, .1)
    elif k == "nhan": add(fx, t, bell(84, .7), .17 * v); add(fx, t + .11, bell(91, .8), .17 * v)
    else: raise SystemExit("thiếu tiếng " + k)
# --- trộn: giọng chuẩn, nhạc tự hạ khi có lời ---
with wave.open(sys.argv[2]) as w: sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
v = np.interp(np.arange(int(len(v) / sr * SR)) / SR * sr, np.arange(len(v)), v); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
rms = lambda x: np.sqrt(np.mean(x ** 2)); act = np.abs(voice) > .02; voice *= .16 / rms(voice[act]); voice = np.tanh(voice * 1.25) / 1.25
hop = 441; e = np.array([np.abs(voice[i:i + hop]).max() for i in range(0, N, hop)]); e = np.array([e[max(0, i - 8):i + 28].max() for i in range(len(e))]) > .03; k = np.hanning(25); e = np.convolve(e, k / k.sum(), "same"); duck = np.interp(np.arange(N), np.arange(len(e)) * hop, e)
music, fx, amb = (b[:N] for b in (music, fx, amb)); music = music * (.055 / rms(music[act])) * 2.0; mg = 1 - .56 * duck; on = act
bed = music * mg[:, None] + fx * (.6 - .24 * duck)[:, None] + amb; mix = bed + voice[:, None]; fade = np.clip((D - tt(D)) / .45, 0, 1)[:N]; mix[:len(fade)] *= fade[:, None]
print("giọng / nhạc khi có lời: %.1f dB" % (20 * np.log10(rms(voice[on]) / rms((music * mg[:, None]).mean(1)[on]))))
mix = np.tanh(mix * 1.1); mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[3], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
