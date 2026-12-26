"""Đọc mỗi câu nhiều lượt, cho whisper nghe, giữ lượt rõ và tươi nhất. Ra giong.wav và moc.json có mốc từng chữ.

python giong_chon.py doc loi.txt <ra> [giọng] [số lượt] [phần/tổng]   phần/tổng để chạy song song, ví dụ 0/2 và 1/2
python giong_chon.py ghep loi.txt <ra> [giây nghỉ] [tốc độ, ví dụ 1.15]
loi.txt: mỗi dòng "chữ hiện trên hình" hoặc "chữ hiện | cách đọc"; dòng kết bằng " +0.5" thì nghỉ thêm 0,5 giây.
"""
import difflib, json, os, re, subprocess, sys, unicodedata, wave
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import numpy as np
mode, src, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
lines = []
for l in open(src, encoding="utf-8"):
    l = l.strip()
    if not l: continue
    m = re.search(r"\s\+([\d.]+)$", l); extra = float(m[1]) if m else 0; l = l[:m.start()] if m else l
    show, _, say = (x.strip() for x in l.partition("|")); lines.append((show, say or show, extra))
norm = lambda s: re.sub(r"[^\w ]", "", unicodedata.normalize("NFC", s.lower())).strip()
def rd(p):
    with wave.open(p) as w: return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), "<i2")
if mode == "doc":
    from faster_whisper import WhisperModel
    from vieneu import Vieneu
    voice = sys.argv[4] if len(sys.argv) > 4 else "Mỹ Duyên"; takes = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    part, tot = map(int, (sys.argv[6] if len(sys.argv) > 6 else "0/1").split("/"))
    tts = Vieneu(); pre = tts.get_preset_voice(voice); wh = WhisperModel("small", compute_type="int8", cpu_threads=2)
    for i, (show, say, _) in enumerate(lines):
        if i % tot != part or os.path.exists(f"{out}/c{i:02d}.json"): continue
        best = None
        for k in range(takes):
            p = f"{out}/c{i:02d}_{k}.wav"; tts.save(tts.infer(say, voice=pre), p); sr, a = rd(p)
            ws = [w for s in wh.transcribe(np.interp(np.arange(int(len(a) / sr * 16000)) * sr / 16000, np.arange(len(a)), a / 32768).astype("float32"), language="vi", word_timestamps=True)[0] for w in s.words]
            heard = " ".join(w.word.strip() for w in ws); sim = difflib.SequenceMatcher(None, norm(say).split(), norm(heard).split()).ratio()
            f = a.astype(float); hop = sr // 50; e = np.array([np.sqrt(np.mean(f[j:j + hop] ** 2)) for j in range(0, len(f) - hop, hop)]); e = 20 * np.log10(e[e > 200] + 1)
            score = sim + .004 * float(np.std(e))
            r = dict(k=k, sim=round(sim, 3), score=score, nghe=heard, chu=[[w.word.strip(), w.start, w.end] for w in ws]); print(i, k, r["sim"], heard, flush=True)
            if best is None or score > best["score"]: best = r
        json.dump(best, open(f"{out}/c{i:02d}.json", "w"), ensure_ascii=False)
else:
    gap = float(sys.argv[4]) if len(sys.argv) > 4 else .35
    speed = float(sys.argv[5]) if len(sys.argv) > 5 else 1
    t, parts, marks = .3, [], []
    for i, (show, say, extra) in enumerate(lines):
        b = json.load(open(f"{out}/c{i:02d}.json")); p = f"{out}/c{i:02d}_{b['k']}.wav"
        if speed != 1: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af", f"atempo={speed}", "-c:a", "pcm_s16le", f"{out}/_n.wav"], check=True); p = f"{out}/_n.wav"; b["chu"] = [[x, y / speed, z / speed] for x, y, z in b["chu"]]
        sr, a = rd(p)
        if not parts: parts.append(np.zeros(int(t * sr), "<i2"))
        on = np.where(np.abs(a.astype(int)) > 500)[0]; lo, hi = max(0, on[0] - int(.04 * sr)), min(len(a), on[-1] + int(.12 * sr)); a = a[lo:hi]; off = lo / sr
        sw, hw = norm(say).split(), [norm(c[0]) for c in b["chu"]]; at = [None] * len(sw)
        for x, y, n in difflib.SequenceMatcher(None, sw, hw).get_matching_blocks():
            for q in range(n): at[x + q] = b["chu"][y + q][1] - off
        at[0] = .04 if at[0] is None else max(0, at[0]); kn = [j for j, v in enumerate(at) if v is not None]
        at = np.maximum.accumulate(np.interp(range(len(sw) + 1), kn + [len(sw)], [at[j] for j in kn] + [len(a) / sr - .1]))
        dw = show.split(); step = [len(norm(w).split()) for w in dw]
        idx = [min(j, len(sw) - 1) for j in range(len(dw))] if show == say else [round(j * len(sw) / len(dw)) for j in range(len(dw))]
        if show != say:  # khớp các chữ giống nhau, chữ phiên âm thì nội suy
            sn = [norm(w) for w in dw]; ix = [None] * len(dw)
            for x, y, n in difflib.SequenceMatcher(None, sn, sw).get_matching_blocks():
                for q in range(n): ix[x + q] = y + q
            kk = [j for j, v in enumerate(ix) if v is not None]; idx = [int(round(v)) for v in np.interp(range(len(dw)), kk, [ix[j] for j in kk])]
            for j in range(1, len(dw)):
                if ix[j] is None: idx[j] = idx[j - 1] + 1
        marks.append(dict(cau=show, tu=round(t, 3), den=round(t + len(a) / sr, 3), chu=[[w, round(t + float(at[min(idx[j], len(sw))]), 2)] for j, w in enumerate(dw)]))
        g = gap + extra; parts += [a, np.zeros(int(g * sr), "<i2")]; t += (len(a) + int(g * sr)) / sr
    with wave.open(f"{out}/giong.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(parts).astype("<i2").tobytes())
    json.dump(marks, open(f"{out}/moc.json", "w"), ensure_ascii=False)
    for i, m in enumerate(marks): print(i, m["tu"], m["den"], json.load(open(f"{out}/c{i:02d}.json"))["sim"], m["cau"])
    print("dài", round(t, 1))
