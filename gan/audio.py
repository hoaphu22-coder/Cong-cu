"""Nhạc tự tạo (marimba, trầm, trống, vỗ tay), tiếng động theo mốc cảnh, trộn dưới giọng.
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
# --- nhạc: 128 nhịp/phút, vui kiểu nhà máy; tối thì thưa, gan xơ thì lặng ---
def mar(m, d=.5): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-7 * t) + .3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-18 * t) + .08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-40 * t)) * np.minimum(1, t / .0015)
def org(ms, d): t = tt(d); return sum(np.sin(2 * np.pi * hz(m) * k * t) * a for m in ms for k, a in ((1, .6), (2, .25), (3, .12))) / len(ms) * np.minimum(1, t / .01) * np.exp(-5 * t)
c = ev["cuts"]; CLAP = sum(np.pad(noise(.13, 900, 5000) * np.exp(-tt(.13) * 32), (k, 1200 - k)) for k in (0, 530, 1060)) / 1.6; OPEN = noise(.16, 6000, 15000) * np.exp(-tt(.16) * 22)
B = 60 / 128; chords = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (55, 59, 62)]; roots = (36, 33, 41, 31)
tune = [72, None, 76, 79, None, 76, 72, None, 69, None, 72, 76, None, 72, 69, None, 77, None, 81, 84, None, 81, 77, 76, 74, None, 79, None, 83, 79, 74, None]
endm = D - 1.35; n = 0; start = .1
while True:
    t = start + n * B / 2
    if t > endm: break
    bar = n // 8; ch = chords[bar % 4]; sick = c[11] - .05 < t < c[12]; dark = ev["night"] < t < c[2] or t > c[14] or sick; full = not dark and t > c[1]
    if n % 2 and not sick: add(music, t, org([m + 12 for m in ch], .24), .11, -.2)
    if n % 8 in ((0, 3, 6) if not sick else (0,)): add(music, t, bass(roots[bar % 4] + 12, B * .8), .24)
    if n % 4 == 0 and not sick: add(music, t, KICK, .54 if full else .28)
    if full and n % 16 in (11, 15): add(music, t, KICK, .3)
    if n % 4 == 2 and not sick: add(music, t, CLAP, .24 if full else .1, .1)
    if not sick: add(music, t + (.016 if n % 2 else 0), SHK, .075 if n % 2 else .035, -.3)
    if full and n % 2: add(music, t, OPEN, .05, .25)
    m = tune[n % 32]
    if m and (not sick or n % 4 == 0): add(music, t, mar(m if not sick else m - 12), .17 if full else .11, .25)
    if full and n % 4 == 3: add(music, t, mar(ch[(n // 4) % 3] + 24, .3), .06, -.4)
    n += 1
for j, m in enumerate((48, 60, 64, 67, 72, 76, 79, 84)): add(music, endm + .1 + j * .06, mar(m, 1.6), .2, (j % 3 - 1) * .3)
add(amb, 0, noise(D, 90, 420), .012)
# --- tiếng động ---
def whoosh(at, d=.5, v=.3, lo=300, hi=3800, pan=0): q = tt(d); add(fx, at - d * .62, noise(d, lo, hi) * np.sin(np.pi * (q / d) ** 1.5) ** 2, v, pan)
def pop(at, f=500, v=.25, pan=0): add(fx, at, sweep(f, f * 2.3, .09) * np.exp(-tt(.09) * 28), v, pan)
def thud(at, v=.6): add(fx, at, sweep(190, 48, .3) * np.exp(-tt(.3) * 13), v); add(fx, at, noise(.1, 300, 3000) * np.exp(-tt(.1) * 38), v * .6)
def slide(at, a, b, d, v=.15): add(fx, at, sweep(a, b, d) * np.sin(np.pi * tt(d) / d), v)
pop(ev["kg"], 420, .28); pop(ev["title"], 520, .28); pop(ev["title"] + .1, 640, .25); whoosh(c[1], .7, .38, 150, 3000)
for x in (2, 3, 5, 6, 7, 10, 12, 14): whoosh(c[x], .46, .3)
for x in (8, 13): whoosh(c[x], .5, .32, 200, 2600)
add(fx, c[9] - .4, noise(.8, 80, 900) * np.sin(np.pi * tt(.8) / .8), .4); add(fx, c[9] + .36, bell(84, .9), .14)
for i in range(7): pop(c[3] + .15 + i * .4, 300 + (i % 3) * 70, .09, (i % 3 - 1) * .4)
for i, x in enumerate(ev["throws"]): add(fx, x + .42, mar([72, 74, 76, 79, 81, 84][i % 6] + 12, .25), .1, .35); add(fx, x + .42, noise(.03, 800, 4000) * np.exp(-tt(.03) * 120), .14, .35)
q = tt(.55); add(fx, c[5] + .25, sweep(95, 62, .55) * np.sin(np.pi * q / .55) * (1 + .7 * np.sin(2 * np.pi * 21 * q)), .3)
add(fx, ev["shutter"], noise(.4, 300, 2600) * (np.sin(2 * np.pi * 26 * tt(.4)) > 0) * .8, .16, .2)
for i, x in enumerate(ev["back"]): pop(x + .4, 520 + i * 30, .07, .3)
for i in range(6): pop(c[7] + .4 + i * .13, 700 + i * 90, .1)
for i, x in enumerate(ev["hits"]): thud(x, .75); add(fx, x, bell(79 + i * 2, .8), .07); whoosh(x - .02, .28, .22, 400, 2500)
for i in range(9): pop(ev["drain"] + .35 + i * .035, 900 - i * 45, .07, -.1); pop(ev["hits"][0] + 1.1 + i * .035, 900 - i * 45, .05)
q = tt(ev["split"] - ev["squirt"] + .5); add(fx, ev["squirt"], noise(len(q) / SR, 1500, 6000)[:len(q)] * (.6 + .4 * np.sin(2 * np.pi * 9 * q)) * np.minimum(1, q / .1) * np.minimum(1, (q[-1] - q) / .15), .07, .2)
thud(ev["split"], .3); [pop(ev["split"] + i * .035, 500 + (i * 137) % 600, .1, (i % 5 - 2) * .25) for i in range(14)]
add(fx, ev["cut"] - .1, noise(.18, 2500, 9000) * np.exp(-tt(.18) * 16), .25); slide(ev["cut"] + .05, 700, 320, .3, .14)
for i, x in enumerate(ev["grow"]): slide(x, 260 + 90 * i, 620 + 150 * i, .2, .22)
add(fx, ev["grow"][2] + .2, sum(bell(m, 1.6) for m in (72, 76, 79, 84)), .07)
slide(ev["scar"], 420, 150, .6, .16); [slide(x, 180, 260, .24, .16) or slide(x + .26, 260, 120, .22, .14) for x in ev["push"]]
slide(ev["beer"] - .25, 260, 210, .25, .1); add(fx, ev["beer"] + .72, noise(.3, 2000, 9000) * np.exp(-tt(.3) * 14), .16, -.4); pop(ev["vial"], 620, .22, .1); pop(ev["syringe"], 760, .22, .3)
for k in range(3): slide(ev["water"] + .05 + k * .2, 210 + 30 * k, 330 + 30 * k, .12, .12)
add(fx, ev["sip"], noise(.3, 1800, 6000) * np.sin(np.pi * tt(.3) / .3), .06); pop(ev["voiceEnd"] - .5, 520, .25)
# --- trộn: giọng chuẩn, nhạc tự hạ khi có lời ---
with wave.open(sys.argv[2]) as w: sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
v = np.interp(np.arange(int(len(v) / sr * SR)) / SR * sr, np.arange(len(v)), v); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
rms = lambda x: np.sqrt(np.mean(x ** 2)); act = np.abs(voice) > .02; voice *= .16 / rms(voice[act]); voice = np.tanh(voice * 1.25) / 1.25
hop = 441; e = np.array([np.abs(voice[i:i + hop]).max() for i in range(0, N, hop)]); e = np.array([e[max(0, i - 8):i + 28].max() for i in range(len(e))]) > .03; k = np.hanning(25); e = np.convolve(e, k / k.sum(), "same"); duck = np.interp(np.arange(N), np.arange(len(e)) * hop, e)
music, fx, amb = (b[:N] for b in (music, fx, amb)); music = music * (.055 / rms(music[act])) * 2.0; mg = 1 - .56 * duck; on = act
bed = music * mg[:, None] + fx * (.62 - .2 * duck)[:, None] + amb; mix = bed + voice[:, None]; fade = np.clip((D - tt(D)) / .7, 0, 1)[:N]; mix[:len(fade)] *= fade[:, None]
print("giọng / nhạc khi có lời: %.1f dB" % (20 * np.log10(rms(voice[on]) / rms((music * mg[:, None]).mean(1)[on]))))
mix = np.tanh(mix * 1.1); mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[3], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
