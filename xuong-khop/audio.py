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
# --- nhạc: 132 nhịp/phút, mộc cầm và gõ gỗ kiểu "xương gõ xương"; nằm lì thì chậm và thưa, sốt thì căng ---
def xyl(m, d=.45): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-9 * t) + .4 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-22 * t) + .12 * np.sin(2 * np.pi * f * 6.3 * t) * np.exp(-50 * t)) * np.minimum(1, t / .001)
def org(ms, d): t = tt(d); return sum(np.sign(np.sin(2 * np.pi * hz(m) * t)) * .16 + np.sin(2 * np.pi * hz(m) * t) * .5 for m in ms) / len(ms) * np.minimum(1, t / .006) * np.exp(-9 * t)
def wood(f): t = tt(.09); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-55 * t)
c = ev["cuts"]; CLAP = sum(np.pad(noise(.13, 900, 5000) * np.exp(-tt(.13) * 32), (k, 1200 - k)) for k in (0, 530, 1060)) / 1.6; OPEN = noise(.16, 6000, 15000) * np.exp(-tt(.16) * 22)
B = 60 / 132; chords = [(62, 65, 69), (58, 62, 65), (60, 64, 67), (57, 61, 64)]; roots = (38, 34, 36, 33)
tune = [74, None, 74, 77, None, 81, None, 77, 74, None, 77, 74, 70, None, 74, None, 72, None, 76, 79, None, 76, 84, None, 81, 79, None, 76, 73, None, 76, None]
endm = c[-1]; n = 0; start = .1; FILL = [x for x in c[1:]]
while True:
    t = start + n * B / 2
    if t > endm - .05: break
    bar = n // 8; ch = chords[bar % 4]; lazy = c[7] - .05 < t < c[8]; hot = ev["pain"] < t < c[10]; intro = t < ev["rac"][0] + .4; drop = ev["pull"][1] < t < ev["rac"][1]; full = not (lazy or intro or drop)
    if n % 2 and not (lazy or drop): add(music, t, org([m + 12 for m in ch], .2), .13, -.25)
    if n % 8 in ((0, 3, 6) if not lazy else (0,)) and not drop: add(music, t, bass(roots[bar % 4] + 12, B * .8), .27)
    if n % 2 == 0 and full: add(music, t, KICK, .5 if n % 4 == 0 else .3)
    elif n % 4 == 0 and intro: add(music, t, KICK, .3)
    if n % 4 == 2 and full: add(music, t, CLAP, .26, .1)
    if not lazy: add(music, t, wood([1150, 860, 1450, 860][n % 4]), .1 if n % 4 in (0, 3) else .06, .35)
    if n % 2 and full: add(music, t, OPEN, .055, .25)
    if drop: add(music, t, SNAP, .12 + .3 * (t - ev["pull"][1]) / (ev["rac"][1] - ev["pull"][1])); add(music, t + B / 4, SNAP, .1)
    m = tune[n % 32]
    if m and not drop and (not lazy or n % 4 == 0): add(music, t, xyl(m - (12 if lazy else 0)), .2 if full else .13, .2)
    if full and not hot and n % 4 == 1: add(music, t, xyl(ch[(n // 4) % 3] + 24, .3), .07, -.4)
    n += 1
for j, m in enumerate((50, 62, 66, 69, 74, 78, 81, 86)): add(music, endm + .02 + j * .055, xyl(m, 1.5) + .3 * bell(m, 1.5), .22, (j % 3 - 1) * .3)
add(amb, 0, noise(D, 90, 420), .01)
# --- tiếng động ---
def whoosh(at, d=.5, v=.3, lo=300, hi=3800, pan=0): q = tt(d); add(fx, at - d * .62, noise(d, lo, hi) * np.sin(np.pi * (q / d) ** 1.5) ** 2, v, pan)
def pop(at, f=500, v=.25, pan=0): add(fx, at, sweep(f, f * 2.3, .09) * np.exp(-tt(.09) * 28), v, pan)
def thud(at, v=.6): add(fx, at, sweep(190, 48, .3) * np.exp(-tt(.3) * 13), v); add(fx, at, noise(.1, 300, 3000) * np.exp(-tt(.1) * 38), v * .6)
def slide(at, a, b, d, v=.15): add(fx, at, sweep(a, b, d) * np.sin(np.pi * tt(d) / d), v)
def snap(at, v=.7):
    for q, w, f in ((0, 1, 2100), (.011, .7, 1500), (.024, .45, 2700)): add(fx, at + q, wood(f), v * .6 * w); add(fx, at + q, noise(.03, 1500, 9000) * np.exp(-tt(.03) * 160), v * w)
    add(fx, at, sweep(150, 45, .35) * np.exp(-tt(.35) * 11), v * .7)
def boing(at, v=.2, a=180, b=420): q = tt(.28); add(fx, at, np.sin(2 * np.pi * np.cumsum(a + (b - a) * q / .28 + 40 * np.sin(2 * np.pi * 18 * q)) / SR) * np.exp(-q * 9), v)
def riser(a, b, v=.2): d = b - a; q = tt(d); add(fx, a, noise(d, 400, 6000)[:len(q)] * (q / d) ** 2.2, v); add(fx, a, sweep(180, 720, d) * (q / d) ** 2, v * .5)
def beat(at, v=.5): thud(at, v * .8); thud(at + .16, v * .5)
for x in ev["rac"]: snap(x, .55 if x == ev["rac"][2] else .8)
riser(max(0, ev["rac"][0] - .9), ev["rac"][0], .12); riser(ev["pull"][0], ev["rac"][1], .16); riser(ev["vuon"], ev["rac"][3], .12)
pop(ev["title"] + .02, 520, .28); pop(ev["title"] + .12, 680, .25)
for i in (1, 4, 5): riser(c[i] - .45, c[i], .16); thud(c[i], .55); whoosh(c[i] + .1, .7, .3, 150, 2600)
for i in (2, 6, 7, 8, 9, 10, 11): whoosh(c[i], .46, .32)
for i in range(4): add(fx, ev["cuts"][0] + 2.33 + i * .42, noise(.16, 700, 3000) * np.sin(np.pi * tt(.16) / .16), .12)
add(fx, ev["no"], org([53, 54], .35), .35); add(fx, ev["no"] + .17, org([50, 51], .4), .35)
for i in range(13): pop(ev["bub"] + i * .045, 600 + (i * 173) % 700, .1, (i % 5 - 2) * .2)
for i in range(16): add(fx, c[2] + .15 + i * .085, wood(700 + (i * 211) % 1100), .16, (i % 5 - 2) * .25)
add(fx, ev["n206"], sum(bell(m, 1.4) for m in (74, 78, 81)), .08); slide(ev["scan"], 500, 1500, .9, .07)
for i, x in enumerate(ev["hits"]): whoosh(x - .02, .4, .25, 400, 2500); thud(x, .6); add(fx, x, bell(76 + i * 3, .7), .07)
for i in range(6): pop(ev["khop"] + i * .06, 620 + i * 110, .11, (i % 2 - .5) * .6)
boing(ev["squat"], .2, 420, 170); boing(ev["squat"] + .32, .14, 200, 380)
for i in range(2): whoosh(ev["spin"] + .2 + i * .5, .35, .2, 500, 3500, .3)
add(fx, ev["sun"], bell(86, 1.1), .1); [boing(ev["dem"] + .25 + i * .605, .17) for i in range(3)]
beat(ev["song"], .6); beat(ev["song"] + .7, .4); boing(ev["rock"], .22, 300, 110)
for i, x in enumerate(ev["eat"]): add(fx, x, noise(.09, 300, 2600) * np.exp(-tt(.09) * 30), .3, -.2); pop(x + .04, 300 + i * 25, .1, -.2)
for i, x in enumerate(ev["put"]): add(fx, x + .08, wood(620 + i * 70), .3, .2); add(fx, x + .08, bell(74 + [0, 4, 7, 12, 16, 19][i], .6), .07, .2)
for i, x in enumerate(ev["steps"]): thud(x, .22); add(fx, x, xyl(62 + [0, 4, 7, 12, 14, 16, 19, 21, 24][i % 9], .3), .1)
for i in range(3): add(fx, ev["giu"] + i * .18, bell(78 + i * 4, .8), .08)
for i in range(int((c[8] - c[7]) / .5)): add(fx, c[7] + .2 + i * .5, wood(1900 if i % 2 else 1500), .13, .4)
slide(ev["yeu"] - .1, 420, 90, .7, .2)
add(fx, ev["tick"] - .1, sum(bell(m, 1.0) for m in (79, 83)), .1); add(fx, ev["tick"], bell(91, 1.0), .1)
thud(ev["pain"], .45); [add(fx, ev["pain"] + i * .59, sweep(330, 300, .16) * np.sin(np.pi * tt(.16) / .16), .1) for i in range(3)]; boing(ev["swell"], .2, 140, 330); add(fx, ev["ket"], wood(480), .5); add(fx, ev["ket"] + .09, wood(420), .4)
whoosh(ev["kham"] + .2, .4, .25); [add(fx, ev["ngay"] - .1 + i * .13, bell(84 - 5 * (i % 2), .5), .11) for i in range(4)]
for i in range(9): pop(c[-1] + .05 + i * .04, 500 + (i * 137) % 700, .1, (i % 5 - 2) * .25)
add(fx, c[-1] + .02, noise(.5, 1500, 9000) * np.exp(-tt(.5) * 9), .22)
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
