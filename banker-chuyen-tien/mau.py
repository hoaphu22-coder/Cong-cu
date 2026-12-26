"""Đổi tông ảnh nền: bỏ vàng cam và xanh đêm, chuyển sang hồng sen, bạc hà, trắng sứ. python mau.py <thư mục ảnh 1-3.jpg> <thư mục ra>"""
import cv2, numpy as np, sys, os
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
ss = lambda p, q, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - p) / (q - p), 0, 1))
# mỗi ảnh: (góc màu gốc, góc màu mới, độ đậm mới) theo Lab, nội suy vòng; rồi kéo vùng nhạt về trắng ngả bạc hà
B = {1: dict(m=[(0, 15, 1.2), (30, 18, 1.35), (48, 20, 1.1), (54, 262, .8), (62, 262, 1.05), (85, 262, .8), (97, 262, .5), (103, 125, .8), (115, 135, .95), (135, 145, .95), (146, 255, 1.6), (165, 258, 2.0), (200, 262, 2.0), (250, 268, 1.2), (320, 270, .8)], nhat=(-.6, -2.2), n0=22, sang=1.0),
     2: dict(m=[(0, 358, 1.15), (30, 2, 1.1), (52, 4, .8), (65, 350, .34), (80, 330, .2), (100, 250, .3), (150, 252, 1.5), (190, 256, 1.8), (240, 250, 2.0), (290, 250, 2.0), (330, 335, 1.2)], nhat=(0, -8), n0=15, sang=1.12),
     3: dict(m=[(0, 0, 1.05), (30, 5, .95), (45, 15, .6), (60, 28, .38), (75, 40, .3), (95, 80, .3), (150, 168, 1), (200, 180, 1.05), (260, 215, .75), (290, 220, .7), (330, 340, .6)], nhat=(-4, -1), n0=12, sang=1.32)}
for k, o in B.items():
    L, a, b = cv2.split(cv2.cvtColor(cv2.imread(f"{src}/{k}.jpg").astype(np.float32) / 255, cv2.COLOR_BGR2LAB))
    C, h = np.hypot(a, b), np.degrees(np.arctan2(b, a)) % 360
    g = np.array([q[0] for q in o["m"]]); v = np.array([np.exp(1j * np.radians(q[1])) * q[2] for q in o["m"]]); g2 = np.r_[g - 360, g, g + 360]; v2 = np.r_[v, v, v]
    z = (np.interp(h, g2, v2.real) + 1j * np.interp(h, g2, v2.imag)) * C
    t = np.exp(-(C / o["n0"]) ** 2) * np.clip(L / 60, 0, 1); a2 = z.real * (1 - t) + o["nhat"][0] * t; b2 = z.imag * (1 - t) + o["nhat"][1] * t
    if k == 1:  # cây ngoài cửa kính giữ màu thật, khung cửa vẫn xanh
        w = np.zeros(L.shape, np.float32); w[445:1200, 260:1370] = 1; w[1030:, 670:] = 0; w = cv2.GaussianBlur(w, (0, 0), 3) * (1 - np.clip((C - 17) / 8, 0, 1) * ((h > 45) & (h < 88))); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1); a2 = a2 * (1 - w) + (a * .95 - 2) * w; b2 = b2 * (1 - w) + (b * .8 - 3) * w
    if k == 1:  # hai ghế bành cùng xanh, một màu
        r = np.zeros(L.shape, np.float32); cv2.ellipse(r, (190, 1215), (140, 125), 0, 0, 360, 1, -1); cv2.ellipse(r, (548, 1210), (130, 125), 0, 0, 360, 1, -1); r = r * ss(88, 100, h) * (1 - ss(205, 225, h)) * (L < 88) * (C > 5); r = cv2.GaussianBlur(cv2.medianBlur(r.astype(np.float32), 5), (0, 0), 2); r[:, 335:420] *= ss(330, 345, np.arange(335, 420)) * 0 + 1
        a2 = a2 * (1 - r) - 4 * r; b2 = b2 * (1 - r) - 27 * r; L = (L * (1 - .1 * r)).astype(np.float32)
    if k == 1: tr = 1 - ss(400, 440, np.arange(L.shape[0]))[:, None]; a2 = a2 * (1 - tr) - 1 * tr; b2 = b2 * (1 - tr) - (3 + 6 * ss(97, 80, L)) * tr  # trần trắng, đèn trắng
    if k == 1: xanh = ss(18, 34, np.hypot(a2, b2)) * (b2 < 0) * (np.arange(L.shape[0])[:, None] > 400); L = (L * (1 - .34 * xanh)).astype(np.float32)  # xanh đậm thương hiệu
    L = 100 * (L / 100) ** (1 / o['sang'])
    im = cv2.cvtColor(cv2.merge([L, a2.astype(np.float32), b2.astype(np.float32)]), cv2.COLOR_LAB2BGR)
    if k == 3: m = np.zeros(L.shape, np.float32); cv2.circle(m, (146, 500), 150, 1, -1); m = cv2.GaussianBlur(m, (0, 0), 6)[..., None] * .85; im = im * (1 - m) + m * np.clip(cv2.cvtColor(cv2.merge([L, a * .5, b * .62]), cv2.COLOR_LAB2BGR), 0, 1)  # nón lá giữ màu rơm
    cv2.imwrite(f"{out}/{k}.jpg", np.clip(im * 255, 0, 255), [1, 93])
