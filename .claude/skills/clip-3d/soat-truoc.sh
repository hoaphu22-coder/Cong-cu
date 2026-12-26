#!/bin/bash
# soat-truoc.sh <thư mục clip có render.js> <thư mục tạm>
# Chụp khung để soát TRƯỚC khi xuất cả clip: cứ 0,5 giây một khung, thêm 7 khung quanh mỗi chỗ chuyển cảnh (INFO.cuts).
# Ra: deu-*.jpg (khung đều) và cat-*.jpg (quanh chỗ chuyển cảnh, mỗi hàng một chỗ), có ghi giây.
set -e; D=$(cd "$1" && pwd); T=$2; mkdir -p "$T"; T=$(cd "$T" && pwd); rm -f "$T"/still-*.jpg "$T"/deu-*.jpg "$T"/cat-*.jpg; cd "$D"
OUT=$T WIDTH=${WIDTH:-540} SUB=${SUB:-3} node render.js 1 >/dev/null
TS=$(python3 - "$T" <<'P'
import json, sys
T = sys.argv[1]; d = json.load(open(T + '/info.json')); D = d['duration']
deu = [round(.25 + .5 * i, 2) for i in range(int((D - .25) / .5) + 1)]
cat = [[round(min(D - .02, max(0, c[1] + k)), 2) for k in (-.13, -.06, 0, .06, .13, .27, .45)] for c in d.get('cuts', []) if c[1] > .2]
json.dump([deu, cat], open(T + '/soat.json', 'w')); print(*sorted(set(deu + sum(cat, []))))
P
)
OUT=$T WIDTH=${WIDTH:-540} SUB=${SUB:-3} node render.js $TS | tail -1
python3 - "$T" <<'P'
import json, sys, subprocess
T = sys.argv[1]; deu, cat = json.load(open(T + '/soat.json'))
def luoi(ds, cot, ten):
    vao = sum([['-i', f'{T}/still-{t:05.2f}.jpg'] for t in ds], []); n = len(ds)
    f = ''.join(f"[{i}]scale=380:-2,drawtext=text='{t:.2f}':x=8:y=8:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.6[a{i}];" for i, t in enumerate(ds))
    f += ''.join(f'[a{i}]' for i in range(n)) + f'xstack=inputs={n}:fill=black:layout=' + '|'.join(('+'.join(['w0'] * (i % cot)) or '0') + '_' + ('+'.join(['h0'] * (i // cot)) or '0') for i in range(n))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *vao, '-filter_complex', f, '-frames:v', '1', f'{T}/{ten}.jpg'], check=True)
for k in range(0, len(deu), 10): luoi(deu[k:k + 10], 5, f'deu-{k // 10 + 1:02d}')
for k in range(0, len(cat), 2): luoi(sum(cat[k:k + 2], []), 7, f'cat-{k // 2 + 1:02d}')
P
ls "$T" | grep -E '^(deu|cat)-' | wc -l
