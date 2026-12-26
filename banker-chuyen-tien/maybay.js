// Tờ lệnh chuyển tiền gấp từng nếp thành máy bay giấy. gap: 0 phẳng, 1–4 là bốn nếp gấp.
import * as THREE from 'three';
import { TAU, V, clamp, lerp, ss, add, group, BALL, lazy, tex, pic, pm, box } from './do.js';
const HW = .5, HH = .7, RV = Math.PI / 180;
const cat = (P, f) => { const A = [], B = []; P.forEach((p, i) => { const q = P[(i + 1) % P.length], a = f(p), b = f(q); if (a > -1e-9) A.push(p); if (a < 1e-9) B.push(p); if (a * b < -1e-12) { const k = a / (a - b), m = { u: [lerp(p.u[0], q.u[0], k), lerp(p.u[1], q.u[1], k)], c: [lerp(p.c[0], q.c[0], k), lerp(p.c[1], q.c[1], k)] }; A.push(m); B.push(m); } }); return [A, B].map(q => q.length > 2 ? q : null); };
// nếp chéo qua mũi (0, HH), lệch góc a khỏi trục; phần nằm ngoài lật vào trong
const truc = (a, s) => [Math.sin(a) * s, -Math.cos(a)], ngoai = (a, s) => p => { const [x, y] = truc(a, s), px = p.c[0], py = p.c[1] - HH; return (px * y - py * x) * -s; };
const lat = (a, s) => p => { const [x, y] = truc(a, s), px = p.c[0], py = p.c[1] - HH, d = px * x + py * y; return { u: p.u, c: [2 * d * x - px, HH + 2 * d * y - py] }; };
export function giay(parent, veTruoc, veSau) {
  const g = group(parent), b = group(g), T = []; // miếng: {đỉnh, cờ gấp 1, cờ gấp 2, bên}
  for (const s of [-1, 1]) { const nua = [[0, HH], [s * HW, HH], [s * HW, -HH], [0, -HH]].map(q => ({ u: q, c: q })); const G1 = 45 * RV, G2 = 22.5 * RV; const [o1, i1] = cat(nua, ngoai(G1, s)); for (const [q, f1] of [[i1, 0], [o1 && o1.map(lat(G1, s)), 1]]) { if (!q) continue; const [o2, i2] = cat(q, ngoai(G2, s)); for (const [r, f2] of [[i2, 0], [o2 && o2.map(lat(G2, s)), 1]]) { if (!r) continue; const [w, k] = cat(r, p => Math.abs(p.c[0]) - .085); [[w, 1], [k, 0]].forEach(([z, f3]) => z && T.push({ P: z, f1, f2, f3, s, lop: f1 + f2 })); } } }
  const nd = T.reduce((a, t) => a + (t.P.length - 2) * 3, 0), pos = new Float32Array(nd * 3), uv = [], day = []; T.forEach(t => { for (let i = 1; i < t.P.length - 1; i++) [0, i, i + 1].forEach(j => { const p = t.P[j]; uv.push(p.u[0] / (2 * HW) + .5, p.u[1] / (2 * HH) + .5); day.push([p, t]); }); });
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nd * 3), 3));
  const M = [THREE.FrontSide, THREE.BackSide].map((side, i) => { const m = new THREE.MeshStandardMaterial({ side, roughness: .6, shadowSide: THREE.DoubleSide, emissive: '#fff', emissiveIntensity: .1 }); lazy.push(() => { m.map = m.emissiveMap = tex(700, 980, i ? (x, w, h) => { x.translate(w, 0); x.scale(-1, 1); veSau(x, w, h); } : veTruoc); if (i) { m.map.wrapS = THREE.RepeatWrapping; m.map.repeat.x = -1; } m.needsUpdate = true; }); return m; });
  const G2g = geo; M.forEach(m => { const q = new THREE.Mesh(G2g, m); q.castShadow = q.receiveShadow = true; q.frustumCulled = false; b.add(q); });
  const v = new THREE.Vector3(), o = new THREE.Vector3(), ax = new THREE.Vector3(), Z = new THREE.Vector3(0, 0, 1);
  // mặt tam giác quay chiều nào cũng phải cùng hướng +z ở tờ phẳng
  for (let i = 0; i < nd; i += 3) { const [a, c, e] = [0, 1, 2].map(j => day[i + j][0].u); if ((c[0] - a[0]) * (e[1] - a[1]) - (c[1] - a[1]) * (e[0] - a[0]) < 0) { [day[i + 1], day[i + 2]] = [day[i + 2], day[i + 1]]; for (let j = 0; j < 2; j++) { const q = uv[(i + 1) * 2 + j]; uv[(i + 1) * 2 + j] = uv[(i + 2) * 2 + j]; uv[(i + 2) * 2 + j] = q; } } } geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  const phu = group(b); // đồ dán lên máy bay
  g.gap = (k, vay = 0) => { const a1 = ss(0, 1, k) * 178 * RV, a2 = ss(1, 2, k) * 177 * RV, a3 = ss(2, 3, k) * 74 * RV, a4 = ss(2.7, 4, k) * 74 * RV;
    day.forEach(([p, t], i) => { v.set(p.u[0], p.u[1], 0); const xoay = (goc, a, truocs) => { const [x, y] = truc(a, t.s); ax.set(x, y, 0); o.set(0, HH, 0); v.sub(o).applyAxisAngle(ax, -t.s * goc).add(o); };
      if (t.f1) xoay(a1, 45 * RV); if (t.f2) xoay(a2, 22.5 * RV);
      if (t.f3) { v.x -= t.s * .085; v.applyAxisAngle(UPY, t.s * (a4 + vay * t.s * 0 + vay)); v.x += t.s * .085; } v.applyAxisAngle(UPY, -t.s * a3); v.z -= Math.sin(a3) * .085; v.toArray(pos, i * 3); });
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); phu.visible = k > 3.6; };
  g.phu = phu; g.than = b; g.veLai = f => { const T = M[0].map; if (!T) return; const c = T.image, x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); f(x, c.width, c.height); T.needsUpdate = true; }; return g;
}
const UPY = new THREE.Vector3(0, 1, 0);
