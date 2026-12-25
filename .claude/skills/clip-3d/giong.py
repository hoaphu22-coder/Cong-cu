"""Đọc lời tiếng Việt thành giọng nói và ghi mốc giây từng câu.

python giong.py loi.txt <thư-mục-ra> ["Mỹ Duyên"] [giây nghỉ giữa câu]
loi.txt: mỗi dòng một câu. Ra: giong.wav và moc.json [{cau, tu, den}].
"""
import json, os, sys, wave
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # tải qua us.aws.cdn.hf.co
import numpy as np
from vieneu import Vieneu

src, out = sys.argv[1], sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "Mỹ Duyên"
gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
os.makedirs(out, exist_ok=True)
tts = Vieneu(); preset = tts.get_preset_voice(voice)
parts, marks, t, sr = [], [], 0.0, None
for line in filter(None, (l.strip() for l in open(src, encoding="utf-8"))):
    tmp = os.path.join(out, "_cau.wav")
    tts.save(tts.infer(line, voice=preset), tmp)
    with wave.open(tmp) as w:
        assert w.getsampwidth() == 2 and w.getnchannels() == 1, "cần wav 16-bit mono"
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), "<i2")
    os.remove(tmp)
    d = len(a) / sr
    marks.append({"cau": line, "tu": round(t, 3), "den": round(t + d, 3)})
    parts += [a, np.zeros(int(gap * sr), "<i2")]; t += d + int(gap * sr) / sr
with wave.open(os.path.join(out, "giong.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(parts).tobytes())
json.dump(marks, open(os.path.join(out, "moc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(marks, ensure_ascii=False, indent=1))
