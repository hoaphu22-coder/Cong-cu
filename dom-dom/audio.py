"""Nhạc tự tạo (kalimba, trầm, trống nhẹ), tiếng dế, tiếng động theo mốc cảnh, trộn dưới giọng.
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
# --- nhạc: 116 nhịp/phút, vào khi đốm sáng bay tới; nghỉ lúc bật đèn; bùng lên khi cánh đồng sáng ---
B = 60 / 116; start = ev["off1"] + .35; chords = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 67)]
tune = [76, None, 79, None, 81, 79, None, 76, 77, None, 76, 72, None, 74, 76, None, 79, None, 76, 79, None, 84, 81, None, 79, 76, None, 74, 71, None, 74, None]
endm = D - 2.3; n = 0
while True:
    t = start + n * B / 2
    if t > endm: break
    bar = n // 8; ch = chords[bar % 4]; quiet = ev["on"] - .02 < t < ev["off2"]; sleep = ev["into"] - .1 < t < ev["wake"][0]; intro = t < ev["cuts"][1] - .4; big = ev["off2"] <= t or ev["wake"][0] <= t < ev["cuts"][8]
    if not quiet:
        if n % 8 == 0: add(music, t, pad([m + 0 for m in ch], 8 * B / 2 + .5), .13)
        if not intro:
            if n % 8 in (0, 3, 6): add(music, t, bass(ch[0] - 24 if ch[0] > 52 else ch[0] - 12, B * .9), .2 if not sleep else .1)
            if not sleep:
                if n % 4 == 0: add(music, t, KICK, .42 if big else .3)
                if n % 8 == 4: add(music, t, SNAP, .17 if big else .11, .15)
                add(music, t + (.018 if n % 2 else 0), SHK, .06 if n % 2 else .03, -.3)
            if n % 2 or big: add(music, t, kal(ch[(n * 3) % 4] + 12, .8), .07, -.35)
        m = tune[n % 32]
        if m and (not sleep or n % 4 == 0): add(music, t, kal(m + (12 if sleep else 0)), .14 if big else .115, .3)
    elif n % 8 == 0: add(music, t, pad([57, 60, 63], 3 * B), .07)
    n += 1
for j, m in enumerate((48, 60, 64, 67, 72, 76, 79, 84)): add(music, endm + .15 + j * .07, kal(m, 2.2), .14, (j % 3 - 1) * .3)
# --- đêm: dế kêu, gió ---
t = tt(D); cr = np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * np.clip(np.sin(2 * np.pi * 1.35 * t) * 3, 0, 1); cr2 = np.sin(2 * np.pi * 3720 * t) * (np.sin(2 * np.pi * 21 * t) > .1) * np.clip(np.sin(2 * np.pi * .83 * t + 2) * 3, 0, 1)
g = np.where((t > ev["into"]) & (t < ev["flash"]), .08, 1.) * np.where((t > ev["on"]) & (t < ev["off2"]), .25, 1.); g = np.convolve(g, np.ones(4410) / 4410, "same"); add(amb, 0, cr * g, .016, -.5); add(amb, 0, cr2 * g, .012, .55); add(amb, 0, noise(D, 120, 700), .03)
# --- tiếng động ---
def click(at): add(fx, at, noise(.02, 1500, 9000) * np.exp(-tt(.02) * 200), .5); add(fx, at + .045, sweep(900, 300, .03) * np.exp(-tt(.03) * 90), .4)
def whoosh(at, d=.5, v=.3, lo=300, hi=3800, pan=0): q = tt(d); add(fx, at - d * .62, noise(d, lo, hi) * np.sin(np.pi * (q / d) ** 1.5) ** 2, v, pan)
def pop(at, f=500, v=.25, pan=0): add(fx, at, sweep(f, f * 2.3, .09) * np.exp(-tt(.09) * 28), v, pan)
click(ev["off1"]); c = ev["cuts"]; whoosh(ev["off1"] + 2.0, 1.4, .16, 500, 2500, .5); whoosh(c[1], .5, .34); add(fx, ev["plug"] + .32, noise(.12, 150, 1500) * np.exp(-tt(.12) * 40), .35, -.3); add(fx, ev["blow"] - .12, noise(.35, 900, 5200) * np.exp(-tt(.35) * 9), .26, .2)
for k in (0, .36): add(fx, ev["cuts"][2] - 1.0 + k * .9, bell(88, .7), .07)
whoosh(ev["into"], .95, .46, 120, 3000); add(fx, ev["into"] - .05, sweep(120, 42, .8) * np.exp(-tt(.8) * 5), .5)
for k in range(2): q = tt(.7); add(fx, ev["into"] + 1.35 + k * 1.75, sweep(150, 95, .7) * np.sin(np.pi * q / .7) ** 2 * (1 + .5 * np.sin(2 * np.pi * 24 * q)), .09)
add(fx, ev["hatch"], sweep(180, 420, .22) * np.sin(np.pi * tt(.22) / .22), .22); [pop(ev["hatch"] + .25 + i * .11, 620 + i * 90, .12, (i % 3 - 1) * .5) for i in range(5)]
whoosh(ev["wake"][0], .7, .3, 700, 6000)
for i, h in enumerate(sorted(ev["wake"])): add(fx, h, bell([72, 76, 79, 81, 84, 88, 91, 93, 96, 91, 88, 96, 93, 100][i], 1.), .085, (i % 5 - 2) * .3); pop(h, 420 + 45 * i, .1)
add(fx, ev["flash"], sum(bell(m, 2) for m in (72, 79, 84, 88)), .1); add(fx, ev["flash"], sweep(110, 40, .6) * np.exp(-tt(.6) * 6), .5); whoosh(c[7], .5, .32)
add(fx, ev["dew"], sweep(1500, 700, .07) * np.exp(-tt(.07) * 30), .2); q = tt(.7); add(fx, ev["ouch"], noise(.7, 3500, 12000) * np.exp(-q * 6), .2, .2); pop(ev["ouch"], 300, .3, -.2); whoosh(c[8] + .1, .9, .2, 300, 2500)
[pop(ev["hearts"] + i * .24, 700 + i * 120, .11) for i in range(4)]
for x, m, p in ((ev["boy"], 84, -.3), (ev["girl"], 88, .3)): [add(fx, a, bell(m, 1.1), .13, p) for a in x]
whoosh(c[10], .5, .34, 250, 4200)
for k in range(3): add(fx, ev["trail"] + k * .5, sweep(500, 1300, .4) * np.sin(np.pi * tt(.4) / .4) ** 2, .06, -.4)
for k in range(9): add(fx, ev["trail"] + .25 + k * .15, bell(91, .35), .035, .1)
q = tt(1.55); add(fx, ev["trail"] + .35, np.sin(2 * np.pi * np.cumsum(1500 + 260 * np.sin(2 * np.pi * 3.2 * q)) / SR) * np.sin(np.pi * q / 1.55), .035, .5)
click(ev["on"]); a, b = ev["on"], ev["off2"]; q = tt(b - a); add(fx, a, (np.sin(2 * np.pi * 100 * q) + .5 * np.sin(2 * np.pi * 300 * q)) * np.minimum(1, q / .04), .045); click(ev["off2"])
for i in range(26): add(fx, ev["off2"] + .25 + i * .055, bell([72, 76, 79, 84, 88, 91][i % 6] + (12 if i > 12 else 0), .9), .035, np.sin(i * 2.1) * .7)
whoosh(ev["off2"] + 1.3, 1.9, .16, 200, 2200); whoosh(c[13] + .15, .6, .18); add(fx, ev["meet"], sum(bell(m, 2.2) for m in (76, 81, 84, 88)), .09)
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
