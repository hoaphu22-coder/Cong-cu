"""Phân tích một clip mẫu để học cách làm (không để chép lại).

python hoc-mau.py <link TikTok/YouTube hoặc file> <thư-mục-tạm>
Cần: pip install yt-dlp faster-whisper; có ffmpeg.
Ra: phan-tich.json, luoi-1.jpg... (cả clip), cat-1.jpg... (khung trước, trong, sau mỗi lần cắt).
"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
info = {}
if re.match(r"https?://", src):
    video = os.path.join(out, "mau.mp4")
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-warnings", "-q", "--retries", "2", "--no-playlist", "--force-overwrites",
                        "--write-info-json", "-f", "worst[ext=mp4][height>=480]/worst[ext=mp4]/worst", "-o", os.path.join(out, "mau.%(ext)s"), src])
    if r.returncode or not os.path.exists(video): sys.exit("Không tải được clip: nhờ người dùng tải về rồi gửi file.")
    d = json.load(open(os.path.join(out, "mau.info.json"), encoding="utf-8"))
    info = {k: d.get(k) for k in ("title", "uploader", "view_count", "like_count", "track", "artist")}
else: video = src
def ff(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *a], capture_output=True, text=True).stderr
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]))
def cuts(): return [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", ff("-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"))]
def loud(): return re.findall(r"I:\s+(-?[\d.]+) LUFS", ff("-i", video, "-vn", "-af", "ebur128", "-f", "null", "-"))[-1:]
def words():
    try:
        import numpy as np
        from faster_whisper import WhisperModel
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
        pcm = np.frombuffer(raw, "<i2").astype("float32") / 32768
        seg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(pcm, language="vi", vad_filter=True)
        return [[round(s.start, 1), round(s.end, 1), s.text.strip()] for s in seg]
    except Exception as e: return [f"không chép được lời: {e}"[:200]]
def grid(): ff("-i", video, "-vf", f"fps={min(2, 96 / dur):.4f},scale=240:-1,tile=8x4", os.path.join(out, "luoi-%d.jpg"))
with ThreadPoolExecutor(4) as p:
    c, l, w, _ = p.submit(cuts), p.submit(loud), p.submit(words), p.submit(grid)
    c, l, w = c.result(), l.result(), w.result()
if c:  # 6 lần cắt rải đều, mỗi lần 8 khung
    pick = [c[int(i * len(c) / min(6, len(c)))] for i in range(min(6, len(c)))]
    for i, t in enumerate(pick, 1):
        ff("-ss", str(max(0, t - .3)), "-t", "0.66", "-i", video, "-vf", "fps=12,scale=240:-1,tile=8x1", "-frames:v", "1", os.path.join(out, f"cat-{i}.jpg"))
a = {**info, "giay": round(dur, 1), "so_lan_cat": len(c), "giay_moi_canh": round(dur / (len(c) + 1), 1), "cat_3s_dau": sum(t < 3 for t in c), "lufs": l, "moc_cat": c, "loi": w}
json.dump(a, open(os.path.join(out, "phan-tich.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(a, ensure_ascii=False))
