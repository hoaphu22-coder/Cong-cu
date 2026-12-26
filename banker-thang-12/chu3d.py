"""Rút nét chữ từ phông thành chu3d.json để dựng chữ khối. python chu3d.py"""
import json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
D = 'node_modules/@fontsource/be-vietnam-pro/files/be-vietnam-pro-%s-800-normal.woff2'; out = {}; CHU = set('THÁNG 12 CHUYỆN BANKER GỬI TIỀN LỚN RÚT TIẾT KIỆM KẾ TOÁN GIAO DỊCH LỆCH 1 SỐ KHỚP RỒI! 0123456789:') - {' '}
for f in (TTFont(D % s) for s in ('latin', 'latin-ext', 'vietnamese')):
    m, g, k = f.getBestCmap(), f.getGlyphSet(), f['head'].unitsPerEm
    for c in CHU:
        if c not in out and ord(c) in m: p = SVGPathPen(g); g[m[ord(c)]].draw(p); out[c] = [p.getCommands(), g[m[ord(c)]].width, k]
json.dump(out, open('chu3d.json', 'w'), ensure_ascii=False); print(len(out), CHU - set(out))
