// Ba nhân vật: nồi cơm, cửa cuốn, vali. Gốc tọa độ là giữa miệng khi há. ha: 0..1 độ há, mi: mí mắt, th: co giãn.
import * as THREE from 'three';
import { V, TAU, clamp, lerp, ss, pm, glow, add, group, box, cyl, lathe, tube, swarm, tex, quang, BALL, DOT, CYL, MU, mat, cua } from './nen.js';
const xoay = (q, y, z, a) => V(q.x, y + (z - q.z) * -Math.sin(a) * -1, z + (q.z - z) * Math.cos(a));

export function noiCom(s) {
  const g = group(s), R = 1.32, yr = -.95, kem = '#f3e3cd', do_ = '#d9523f', xam = pm('#c9ced6', { metalness: .75, roughness: .28 });
  const than = group(g); lathe(than, [[0, -1.62], [.95, -1.62], [1.12, -1.55], [1.3, -1.2], [1.4, -.7], [1.41, -.25], [1.36, -.06], [1.27, 0], [1.1, 0]], kem, [0, yr, 0]);
  lathe(than, [[1.405, -.98], [1.45, -.86], [1.462, -.6], [1.45, -.36], [1.41, -.24]], do_, [0, yr, 0]); add(than, new THREE.TorusGeometry(1.24, .075, 14, 64), xam, [0, yr + .01, 0], 1, [Math.PI / 2, 0, 0]);
  [-.7, 0, .7].forEach(x => cyl(than, .13, .14, '#54302c', [x, yr - 1.66, .75])); // chân
  // bảng nấu: nút gạt, hai đèn báo, chữ
  const b = group(than, 0, yr - .66, 1.44); box(b, .98, .62, .1, '#fff3df', [0, 0, 0], .05); const can = group(b, 0, -.06, .07); box(can, .3, .13, .16, '#54302c', [0, 0, .05], .05); cyl(b, .055, .05, glow('#ff6a3a', 1.7), [-.33, .02, .06], [Math.PI / 2, 0, 0]); cyl(b, .055, .05, glow('#ffc04a', 1.3), [.33, .02, .06], [Math.PI / 2, 0, 0]);
  [-1, 1].forEach(d => { const q = tube(than, [[d * 1.4, yr - .3, 0], [d * 1.72, yr - .34, 0], [d * 1.74, yr - .72, 0], [d * 1.42, yr - .8, 0]], .1, '#54302c'); }); // quai
  // hoa văn chấm bi quanh dải đỏ
  for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; if (Math.cos(a) > .87) continue; add(than, DOT, '#ffe6b8', [Math.sin(a) * 1.462, yr - .6, Math.cos(a) * 1.462], .07); }
  // nắp
  const nap = group(g, 0, yr, -R), n0 = group(nap, 0, 0, R); lathe(n0, [[1.27, 0], [1.38, .04], [1.4, .16], [1.34, .36], [1.12, .62], [.7, .82], [.3, .88], [0, .885]], kem); add(n0, new THREE.TorusGeometry(1.24, .07, 14, 64), xam, [0, .02, 0], 1, [Math.PI / 2, 0, 0]); lathe(n0, [[1.405, .1], [1.44, .16], [1.41, .26], [1.375, .3]], do_);
  tube(n0, [[-.55, .78, 0], [-.42, 1.1, 0], [.42, 1.1, 0], [.55, .78, 0]], .085, '#54302c'); cyl(n0, .16, .09, xam, [0, .9, -.45]); // quai nắp, lỗ hơi
  box(n0, .34, .16, .2, '#54302c', [0, .12, 1.42], .06); // khóa nắp = mũi
  const E = [-.55, .55].map(x => { const e = mat(n0, [x, .52, 1.1], .27, '#fff0c8', pm('#eccfae', { roughness: .5 })); e.rotation.set(-.38, x * .55, 0); return e; });
  // dây điện
  tube(g, [[1.2, yr - 1.5, -.6], [1.9, yr - 1.6, -.9], [2.6, yr - 1.62, -.3], [3.4, yr - 1.62, -1.1], [4.2, yr - 1.4, -1.6]], .05, '#3a2530');
  const n = 72, D = Array.from({ length: n }, (_, i) => { const a = Math.PI + i / (n - 1) * TAU; return V(Math.sin(a) * 1.2, yr + .03, Math.cos(a) * 1.2 - .02); }), M = cua(g, n);
  g.dien = ({ ha, mi, co, run, nx = 0, ny = 0 }) => { const a = .8 * ha + run * .035; nap.rotation.x = -a; g.scale.set(1 - .05 * co, 1 + .07 * co, 1 - .05 * co); g.position.y = (yr - 1.7) * -.07 * co * 0; can.position.y = -.06 - .1 * ha; E.forEach(e => { e.rx ??= e.rotation.x; e.vt ??= e.position.clone(); e.rotation.x = e.rx + .95 * ha; e.position.set(e.vt.x, e.vt.y - .02 * ha, e.vt.z + .14 * ha); e.mi(mi, nx, ny); }); M.visible = a > .02; M.dat(D, D.map(q => { const z = q.z + R; return V(q.x, yr + .03 + z * Math.sin(a), -R + z * Math.cos(a)); })); };
  g.zc = .7; g.mieng = V(0, -.85, 1.45); return g;
}

export function vali(s) {
  const g = group(s), Wd = 2.75, Dp = 2.1, yr = -.75, mau = '#2f9c8c', dam = '#1f6f68', hang = '#ffb14a', z0 = -Dp / 2;
  const vien = (w, d, r) => { const q = new THREE.Shape(), a = w / 2, b = d / 2; q.moveTo(-a + r, -b); q.lineTo(a - r, -b); q.quadraticCurveTo(a, -b, a, -b + r); q.lineTo(a, b - r); q.quadraticCurveTo(a, b, a - r, b); q.lineTo(-a + r, b); q.quadraticCurveTo(-a, b, -a, b - r); q.lineTo(-a, -b + r); q.quadraticCurveTo(-a, -b, -a + r, -b); return q; };
  const vo = (p, h, y, m) => { const ge = new THREE.ExtrudeGeometry(vien(Wd - .16, Dp - .16, .38), { depth: h - .16, bevelEnabled: true, bevelSize: .1, bevelThickness: .08, bevelSegments: 5, curveSegments: 16 }); ge.rotateX(-Math.PI / 2); ge.translate(0, y + .08, 0); return add(p, ge, m); };
  const gan = (p, y, h) => { for (let i = -4; i <= 4; i++) if (Math.abs(i) > 0) box(p, .1, h, .1, dam, [i * .27, y, Dp / 2 + .03], .045); }; // gân vỏ
  const duoi = group(g, 0, yr, 0); vo(duoi, 1.0, -1.02, mau); gan(duoi, -.52, .66); [-1, 1].forEach(d => { [-.86, -.16].forEach(y => box(duoi, .34, .3, .3, hang, [d * 1.24, y, .9], .1)); });
  const qx = group(duoi, 0, -.5, Dp / 2 + .06); box(qx, .84, .3, .08, dam, [0, 0, 0], .05); tube(qx, [[-.3, 0, .05], [-.27, .02, .24], [.27, .02, .24], [.3, 0, .05]], .065, hang); // quai xách
  const mep = pm('#ffcf8a', { roughness: .4 }), vm = vien(Wd - .1, Dp - .1, .4).getPoints(14).map(q => V(q.x, 0, -q.y)); tube(duoi, vm.slice(0, -1), .055, mep, true, 120);
  const nap = group(g, 0, yr, z0), n0 = group(nap, 0, 0, -z0); vo(n0, .92, 0.02, mau); gan(n0, .25, .28); tube(n0, vm.slice(0, -1), .055, mep, true, 120); [-1, 1].forEach(d => box(n0, .34, .3, .3, hang, [d * 1.24, .78, .9], .1));
  const E = [-.62, .62].map(x => { const e = mat(n0, [x, .58, Dp / 2 + .02], .3, '#fff3d6', pm('#4fc0ab', { roughness: .5 })); return e; }); box(n0, .3, .2, .16, hang, [0, .16, Dp / 2 + .08], .06); // khóa = mũi
  // nhãn dán du lịch
  const dan = (p, c1, c2, x, y, z, r, rx) => { const t = tex(128, 128, q => { q.fillStyle = c1; q.beginPath(); q.arc(64, 64, 62, 0, 7); q.fill(); q.fillStyle = c2; q.beginPath(); q.moveTo(20, 88); q.lineTo(52, 40); q.lineTo(70, 66); q.lineTo(84, 50); q.lineTo(110, 88); q.fill(); q.beginPath(); q.arc(88, 34, 10, 0, 7); q.fill(); }); add(p, new THREE.CircleGeometry(r, 32), pm('#ffffff', { map: t }), [x, y, z], 1, [rx, 0, .2]); }; dan(n0, '#ff7a6a', '#fff0d0', -.7, .965, .3, .3, -Math.PI / 2); dan(n0, '#ffd15a', '#3a4a8a', .5, .965, -.2, .36, -Math.PI / 2);
  dan(duoi, '#ff7a6a', '#fff0d0', -.92, -.5, Dp / 2 + .1, .2, 0);
  // khăn sọc thò ra như lưỡi
  const NX = 10, NY = 30, kg = new THREE.PlaneGeometry(1, 1, NX, NY), sc = tex(256, 512, q => { for (let i = 0; i < 16; i++) { q.fillStyle = i % 2 ? '#ff8f86' : '#fff1de'; q.fillRect(0, i * 32, 256, 32); } }), khan = add(g, kg, pm('#ffffff', { map: sc, side: THREE.DoubleSide, roughness: .9 })); khan.frustumCulled = false;
  const N = vm.length, D = Array.from({ length: 64 }, (_, i) => { const a = Math.PI + i / 63 * TAU, c = Math.sin(a), d = Math.cos(a), e = .3, w = Wd / 2 - .1, h = Dp / 2 - .1; return V(Math.sign(c) * Math.abs(c) ** e * w, yr, Math.sign(d) * Math.abs(d) ** e * h); }), M = cua(g, 64);
  g.dien = ({ ha, mi, co, run, nx = 0, ny = 0, t = 0 }) => { const a = .92 * ha + run * .035; nap.rotation.x = -a; g.scale.set(1 - .05 * co, 1 + .07 * co, 1 - .04 * co); E.forEach(e => { e.rx ??= e.rotation.x; e.rotation.x = e.rx + .8 * ha; e.mi(mi, nx, ny); }); M.visible = a > .02; M.dat(D, D.map(q => { const z = q.z - z0; return V(q.x, yr + z * Math.sin(a), z0 + z * Math.cos(a)); }));
    const le = ss(.25, 1, ha), P = kg.attributes.position; khan.visible = le > .01; for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { const u = i / NX - .5, l = j / NY * (.35 + 1.0 * le), q = l - .3, z = q < 0 ? Dp / 2 + .1 + q : Dp / 2 + .1 + .1 * Math.sin(Math.min(q, .16) / .16 * 1.57), y = q < 0 ? yr + .1 : yr + .1 - Math.max(0, q - .05); P.setXYZ(j * (NX + 1) + i, u * (.86 - .1 * Math.sin(l * 2)) + .03 * Math.sin(l * 5 + t * 5) * Math.max(q, 0), y + .02 * Math.cos(u * 9), z + (q > 0 ? .06 * Math.sin(u * 8 + l * 3) + .05 : 0)); } P.needsUpdate = true; kg.computeVertexNormals(); };
  g.zc = .55; g.mieng = V(0, -.6, 1.2); return g;
}

export function cuaCuon(s) {
  // nhà ống: tầng trệt là cửa cuốn, lầu có hai cửa sổ mành tre
  const g = group(s), tuong = '#e07a5f', go = '#7a3f3a', kem = '#ffe2b8', w = 1.28, y0 = -1.72, y1 = 1.35;
  const f = new THREE.Shape(); f.moveTo(-2.15, y0); f.lineTo(2.15, y0); f.lineTo(2.15, 4.7); f.lineTo(-2.15, 4.7); f.closePath(); const lo = (x, y, a, b, r) => { const q = new THREE.Path(); q.moveTo(x - a + r, y - b); q.lineTo(x + a - r, y - b); q.quadraticCurveTo(x + a, y - b, x + a, y - b + r); q.lineTo(x + a, y + b - r); q.quadraticCurveTo(x + a, y + b, x + a - r, y + b); q.lineTo(x - a + r, y + b); q.quadraticCurveTo(x - a, y + b, x - a, y + b - r); q.lineTo(x - a, y - b + r); q.quadraticCurveTo(x - a, y - b, x - a + r, y - b); f.holes.push(q); };
  lo(0, (y0 + y1) / 2 + .01, w, (y1 - y0) / 2 - .01, .1); [-.93, .93].forEach(x => lo(x, 2.95, .58, .62, .16)); add(g, new THREE.ExtrudeGeometry(f, { depth: .3, bevelEnabled: false, curveSegments: 10 }), tuong, [0, 0, -.32]);
  [-1, 1].forEach(d => { box(g, .2, 3.2, .14, kem, [d * (w + .13), -.18, .03], .05); box(g, .22, 6.5, .3, '#c4604a', [d * 2.1, 1.5, .02], .06); }); box(g, 4.5, .24, .5, kem, [0, 4.75, .02], .08); box(g, 3.0, .3, .34, go, [0, y1 + .16, .08], .06); box(g, 4.4, .12, .3, kem, [0, 2.02, .06], .05);
  // mái hiên sọc = môi trên
  const hien = group(g, 0, y1 + .36, .1); for (let i = 0; i < 10; i++) { const c = i % 2 ? '#fff0d6' : '#3f8f86'; box(hien, .33, .07, .95, c, [-1.485 + i * .33, -.16, .42], .02, [.38, 0, 0]); add(hien, new THREE.CylinderGeometry(.165, .165, .05, 20, 1, false, 0, Math.PI), c, [-1.485 + i * .33, -.34, .88], 1, [Math.PI / 2, Math.PI / 2, 0]); }
  // thanh cửa
  const nt = 26, sl = 3.1 / 18, tn = Array.from({ length: nt }, () => box(g, w * 2 - .02, sl * .94, .1, pm('#b9c3cf', { metalness: .55, roughness: .38 }), [0, 0, -.16], .045)), day = box(g, w * 2 - .02, .18, .17, '#ffb14a', [0, 0, -.13], .06), tay = box(g, .5, .08, .12, go, [0, 0, 0], .035);
  // mắt cửa sổ: nền sáng, đèn lồng làm con ngươi, mành tre làm mí
  const M2 = [-.93, .93].map(x => { const q = group(g, x, 2.95, -.2); add(q, new THREE.PlaneGeometry(1.3, 1.36), pm('#8a3a52', { emissive: '#8a3a52', emissiveIntensity: .35 })); add(q, new THREE.CircleGeometry(.53, 48), glow('#fff0cc', 1.0), [0, .02, .01], [1, 1.08, 1]); const ng = group(q, 0, 0, 0); add(ng, new THREE.CircleGeometry(.27, 40), glow('#2a1230', 1), [0, 0, .02], [1, 1.1, 1]); add(ng, new THREE.CircleGeometry(.09, 24), glow('#ffffff', 1.4), [-.09, .13, .03]); const m = group(q, 0, .64, .16); for (let i = 0; i < 9; i++) cyl(m, .068, 1.18, i % 2 ? '#c98a4a' : '#dba05e', [0, -.068 - i * .136, 0], [0, 0, Math.PI / 2]); box(m, 1.2, .07, .1, go, [0, -1.25, .02], .03); box(g, 1.36, .13, .3, kem, [x, 2.26, .08], .05); return { ng, m }; });
  // bồn hoa dưới cửa sổ
  [-.93, .93].forEach((x, k) => { box(g, 1.1, .16, .24, go, [x, 2.4, .16], .05); for (let i = 0; i < 9; i++) { const a = x - .48 + i * .12; add(g, DOT, i % 3 ? '#4f9a6a' : ['#ff86a0', '#ffd15a'][k], [a, 2.52 + .05 * Math.sin(i * 2.3), .2 + .04 * Math.cos(i * 4)], .085); } });
  const M = cua(g, 2);
  g.dien = ({ ha, mi, co, run, nx = 0, ny = 0 }) => { const yb = lerp(y0 + .1, y1 - .06, clamp(ha + run * .012)); g.scale.set(1 - .035 * co, 1 + .045 * co, 1); tn.forEach((o, i) => { o.position.y = yb + .1 + sl * (i + .5); o.visible = o.position.y < y1 + .1; }); day.position.y = yb; tay.position.set(0, yb + .16, -.06); hien.rotation.x = -.42 * ha - run * .02; M2.forEach(q => { q.ng.position.set(nx * .14, ny * .2, 0); q.ng.visible = mi < .9; q.m.scale.y = lerp(.16, 1, mi); }); M.visible = ha > .01; M.dat([V(-w, y0, -.3), V(w, y0, -.3)], [V(-w, yb, -.3), V(w, yb, -.3)]); };
  g.zc = -.25; g.mieng = V(0, .1, .1); return g;
}
