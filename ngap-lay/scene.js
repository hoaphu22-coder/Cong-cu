// Ngáp lây: một cú máy đi tới không cắt, chui qua từng cái miệng sang thế giới kế, giây 10 nối lại giây 0.
import * as THREE from 'three';
import { W, H, V, TAU, clamp, lerp, ss, hash, pulse, renderer, RIM, CUA, hong, dai, swarm, addi, glow, DOT, BALL } from './nen.js';
import { cineCamera } from './may.js'; import { noiCom, vali, cuaCuon } from './vat.js'; import { bep, hem, phong, VG } from './canh.js';
import MOC from './moc.json';
const N = 3, T = VG / N, D = 15, camera = new THREE.PerspectiveCamera(46, W / H, .04, 90);
const TG = [[bep, noiCom, { rx: 1.7, ry: 1.5, y: .1, a: '#ff7f8c', b: '#2f9c98', nhin: -.25, cao: 1.0 }], [hem, cuaCuon, { rx: 1.55, ry: 1.5, y: .1, a: '#ff6f86', b: '#7a62d8', nhin: 1.0, cao: .9 }], [phong, vali, { rx: 1.75, ry: 2.0, y: -.15, a: '#ff7f7a', b: '#ffa86a', nhin: -.1, cao: 1.15 }]].map(([c, v, o]) => { const s = c(), n = v(s), h = hong(s, D - .5, o.a, o.b, o.rx, o.ry); h.position.y = o.y; return { s, n, h, o, hoi: null }; });
// làn hơi ngáp: bay từ cổ họng tới miệng vật kế tiếp
TG.forEach((w, i) => { w.hoi = Array.from({ length: 5 }, () => dai(w.s)); w.dich = w.n.mieng; });
const thoi = (w, p) => { const a = V(0, -1.0, 11.6), b = w.dich.clone(), duong = (k, i, r) => { const g = i + k * 7, R = r * Math.sin(Math.min(1, k * 1.05) * Math.PI) ** .8 + .02; return V(Math.cos(g) * R, .2 * Math.sin(k * Math.PI) + Math.sin(g) * R * .7, 0).add(a.clone().lerp(b, k)); };
  w.hoi.forEach((o, d) => o.dat(j => { const k = clamp((p + .05 - j * .085) / .25), e = k * k * (3 - 2 * k), q = duong(e, d * Math.PI * 2 / 5, .3); return [q, .24 * (.35 + .65 * Math.sin(Math.min(1, j * 1.6 + .1) * Math.PI / 2)) * (1 - .4 * j) * Math.sin(k * Math.PI) ** .5 * clamp(1.3 - q.z / 11, .25), .46 * ss(0, .5, j) * (1 - j) ** 1.2 * Math.min(1, Math.sin(k * Math.PI) * 4) * (1 - ss(.5, .78, k))]; }));
};
// diễn theo p: gà gật → hơi chạm, giật mình mở mắt → nhướn lấy đà → ngáp hết cỡ, run nhẹ
const dien = p => { const go = p < .16 ? .94 + .06 * Math.sin(p * 13) : 0, da = pulse(.29, .36, .37, .43, p), ha = ss(.38, .6, p) * (1 + .1 * Math.sin(clamp((p - .52) / .16) * Math.PI)) - .0; return { ha: Math.max(0, ha - .0), mi: p < .16 ? go : p < .3 ? lerp(.94, .04, ss(.17, .22, p)) : lerp(.04, 1, ss(.3, .4, p)), co: -1.1 * da + 1.15 * ss(.4, .58, p), run: Math.sin(p * 150) * pulse(.56, .6, .74, .84, p), nx: 0, ny: p < .3 ? .3 : 0 }; };
const nhip = p => { const w = Math.sin(p * Math.PI) ** 2, a = .84; return p + a * Math.sin(TAU * p) / TAU + .05 * 0 * w; };
const RT = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }));
let hien = 0; const cam2 = new THREE.PerspectiveCamera();
const capNhat = t => { TG.forEach((w, i) => { let p = t / T - i; if (p > 2) p -= 3; if (p < -1) p += 3; w.p = p; w.s.chay(((t % VG) + VG) % VG); w.h.th(t); thoi(w, p); w.n.dien({ ...dien(p), t }); }); };
const chieu = (i, cam, target) => { const w = TG[i]; RIM.value.copy(w.s.vien); renderer.setRenderTarget(target); renderer.clear(); renderer.render(w.s, cam); };
const ve = (cam, target) => { const k = hien, n = (k + 1) % N; TG[n].n.visible = true;
  if (TG[k].p > .36) { cam2.copy(cam, false); cam2.position.z += D; cam2.updateMatrixWorld(); cam2.projectionMatrix.copy(cam.projectionMatrix); cam2.projectionMatrixInverse.copy(cam.projectionMatrixInverse); CUA.map.value = RT[1].texture; chieu(n, cam2, RT[0]); CUA.map.value = RT[0].texture; }
  chieu(k, cam, target); };
const shoot = cineCamera(renderer, ve, camera, W, H);
const LUI = .3;  // đổi thế giới trước khi ống kính chạm mặt cửa, không thì có khung con đen
const update = t0 => { const t = ((t0 % VG) + VG) % VG; hien = Math.min(N - 1, t / T | 0); capNhat(t); const p = t / T - hien, w = TG[hien], tr = TG[(hien + 2) % N], z = LUI + lerp(tr.n.zc + D, w.n.zc, nhip(p)), k = Math.sin(p * Math.PI) ** 2, dau = hien % 2 ? -1 : 1;
  const P = V(.55 * k * dau * Math.sin(p * Math.PI), w.o.cao * k, z), l = V(0, lerp(0, w.o.nhin, k), z - 8).lerp(V(0, w.o.nhin, 0), k * ss(0, .3, p) * (1 - ss(.74, .97, p))); const xa = Math.max(2.2, z - 1.1), nx = z + D - 1.5;
  return { p: P, l, fov: 46, focus: lerp(xa, nx, ss(.82, .96, p)), ap: .05 * ss(.04, .3, p) * (1 - ss(.68, .8, p)) + .004, ex: 1.05, up: 0 }; };

// phụ đề: chữ kem viền mận, riêng chữ "ngáp" há ra theo cú ngáp
const c = document.getElementById('c'), x = c.getContext('2d'); c.width = W; c.height = H;
const chu = (t, m, to) => { if (t < m.tu - .06 || t > m.het) return; const s = W / 720, ws = m.cau.split(' '), cỡ = (to ? 104 : 62) * s; x.font = `800 ${cỡ}px B`; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.lineJoin = 'round'; const sp = cỡ * .36, rs = ws.map(q => x.measureText(q).width), tot = rs.reduce((a, b) => a + b, 0) + sp * (ws.length - 1); let X = (W - tot) / 2; const Y = H * .865;
  ws.forEach((q, i) => { const a = m.tu + (m.den - m.tu) * (m.k?.[i] ?? i / ws.length), e = clamp((t - a) / .16), out = clamp((m.het - t) / .14); if (e > 0) { const ng = q.toLowerCase().startsWith('ngáp') ? pulse(a, a + .32, m.het - .55, m.het - .15, t) : 0, g = 1 - (1 - e) ** 3; x.save(); x.globalAlpha = Math.min(1, e * 2) * out; x.translate(X + rs[i] / 2, Y + (1 - g) * 26 * s); x.scale(1 + .07 * ng + .1 * Math.sin(e * Math.PI), 1 + 1.05 * ng); x.lineWidth = cỡ * .2; x.strokeStyle = '#3a1230'; x.strokeText(q, -rs[i] / 2, 0); x.fillStyle = '#fff1d8'; x.fillText(q, -rs[i] / 2, 0); x.restore(); } X += rs[i] + sp; }); };
window.INFO = { duration: VG, T, moc: MOC };
window.draw = (t, n = 8) => { shoot(t + VG, update, n, .55 / 30); x.drawImage(document.getElementById('g'), 0, 0, W, H); MOC.forEach((m, i) => chu(t, m, i === MOC.length - 1)); };
window.ready = document.fonts.load('800 60px B', 'Nồi cơm ngáp ổ').then(() => { for (const t of [0, 2, 5, 8]) shoot(t, update, 2, .01); return true; });
if (location.hash !== '#render') window.ready.then(() => { const t0 = performance.now(), f = () => { draw((performance.now() - t0) / 1000 % VG, 1); requestAnimationFrame(f); }; f(); });
