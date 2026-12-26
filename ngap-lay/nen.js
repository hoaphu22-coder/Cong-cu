// Đồ nghề: vật liệu, mắt có mí, miệng là cửa không gian. Mỗi khung chỉ phụ thuộc thời gian t.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
export const W = +(new URLSearchParams(location.search).get('w') || 720), H = Math.round(W * 16 / 9), TAU = Math.PI * 2;
export const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
export const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); }, hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export const pulse = (a, b, c, d, t) => ss(a, b, t) * (1 - ss(c, d, t));
export const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('g'), antialias: false, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const ENV = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture;
export const RIM = { value: new THREE.Color() };
const cache = {};
export const pm = (color, o) => { const mk = () => { const m = new THREE.MeshStandardMaterial({ color, roughness: .55, ...o }); m.onBeforeCompile = q => { q.uniforms.rimC = RIM; q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 rimC;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += rimC * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.) * .5;'); }; m.customProgramCacheKey = () => 'rim'; return m; }; return o ? mk() : cache[color] ??= mk(); };
export const glow = (c, k = 1.6, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), ...o });
export const addi = (c, k = 1, o = {}) => glow(c, k, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, ...o });
export const add = (p, g, m, pos = [0, 0, 0], s = 1, r = [0, 0, 0]) => { const o = new THREE.Mesh(g, typeof m === 'string' ? pm(m) : m); o.position.set(...pos); o.scale.set(...(Array.isArray(s) ? s : [s, s, s])); o.rotation.set(...r); o.castShadow = o.receiveShadow = !(o.material.isMeshBasicMaterial || o.material.isShaderMaterial); p.add(o); return o; };
export const group = (p, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g; };
export const BALL = new THREE.SphereGeometry(1, 32, 22), DOT = new THREE.SphereGeometry(1, 10, 8), CYL = new THREE.CylinderGeometry(1, 1, 1, 28), CONE = new THREE.ConeGeometry(1, 1, 24), MU = new THREE.SphereGeometry(1, 36, 18, 0, TAU, 0, Math.PI / 2);
const rb = {}; export const box = (p, w, h, d, m, pos, r = .06, rot) => add(p, rb[[w, h, d, r]] ??= new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)), m, pos, 1, rot);
export const cyl = (p, r, h, m, pos, rot, r2 = r) => add(p, new THREE.CylinderGeometry(r2, r, h, 32), m, pos, 1, rot);
export const lathe = (p, pts, m, pos, s = 1, n = 48) => add(p, new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(...q)), n), m, pos, s);
export const tube = (p, pts, r, m, closed = false, n = 40) => add(p, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(q => q.isVector3 ? q : V(...q)), closed), n, r, 8, closed), m);
export const swarm = (p, n, geo, m) => { const o = new THREE.InstancedMesh(geo, m, n), D = new THREE.Object3D(); o.frustumCulled = false; p.add(o); o.put = f => { for (let i = 0; i < n; i++) { D.position.set(0, 0, 0); D.rotation.set(0, 0, 0); D.scale.setScalar(0); f(i, D); D.updateMatrix(); o.setMatrixAt(i, D.matrix); } o.instanceMatrix.needsUpdate = true; }; return o; };
export const tex = (w, h, f) => { const q = document.createElement('canvas'); q.width = w; q.height = h; f(q.getContext('2d'), w, h); const T = new THREE.CanvasTexture(q); T.colorSpace = THREE.SRGBColorSpace; T.anisotropy = 8; return T; };
// quầng sáng mềm quanh đèn, trăng
const QU = tex(128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#fff'); g.addColorStop(.25, 'rgba(255,255,255,.38)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
export const quang = (p, c, r, pos, k = .6) => { const o = new THREE.Sprite(new THREE.SpriteMaterial({ map: QU, color: new THREE.Color(c).multiplyScalar(k), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); o.position.set(...pos); o.scale.setScalar(r * 2); p.add(o); return o; };

// một thế giới riêng: cảnh, ánh sáng, màu viền
export function theGioi({ nen, hemi, key, vien, kp = [-4, 8, 9], san }) {
  const s = new THREE.Scene(); s.background = new THREE.Color(nen); s.environment = ENV; s.environmentIntensity = .1; s.fog = new THREE.Fog(nen, 14, 34);
  s.add(new THREE.HemisphereLight(...hemi)); const k = new THREE.DirectionalLight(...key); k.position.set(...kp); k.castShadow = true; k.shadow.mapSize.set(1536, 1536); Object.assign(k.shadow.camera, { left: -7, right: 7, top: 9, bottom: -7, near: 1, far: 34 }); k.shadow.normalBias = .03; k.shadow.radius = 5; s.add(k, k.target);
  s.vien = new THREE.Color(vien); s.san = san; return s;
}
export const den = (s, c, k, d, pos) => { const l = new THREE.PointLight(c, k, d, 1.6); l.position.set(...pos); s.add(l); return l; };

// mắt: bóng đèn tròn có con ngươi và hai mí. mí(k): 0 mở, 1 nhắm
export function mat(p, pos, r, sang, mi) {
  const g = group(p, ...pos); add(g, new THREE.TorusGeometry(1.06 * r, .12 * r, 12, 40), mi); add(g, BALL, pm(sang, { emissive: sang, emissiveIntensity: .55, roughness: .25 }), [0, 0, 0], [r, r, r * .7]);
  const ng = group(g); add(ng, BALL, pm('#2a1722', { roughness: .15 }), [0, 0, r * .6], [r * .5, r * .56, r * .16]); add(ng, DOT, glow('#ffffff', 1.4), [-r * .18, r * .2, r * .76], r * .13);
  const tr = group(g), du = group(g); add(tr, MU, mi, [0, 0, 0], [r * 1.05, r * 1.05, r * .86]); add(du, MU, mi, [0, 0, 0], [r * 1.05, r * 1.05, r * .86]); tr.children[0].material.side = THREE.DoubleSide;
  const lm = group(g, 0, r * .12, 0); add(lm, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 13 }, (_, i) => { const a = lerp(-1.15, 1.15, i / 12); return V(Math.sin(a) * r * 1.0, -r * .42 * Math.cos(a) + r * .1, Math.cos(a) * r * .84 + r * .1); })), 30, r * .1, 8), pm('#3a1626')); [-.85, 0, .85].forEach(a => box(lm, r * .13, r * .36, r * .12, '#3a1626', [Math.sin(a) * r * 1.04, -r * .42 * Math.cos(a) - r * .08, Math.cos(a) * r * .84 + r * .12], .01, [0, 0, a * .6]));
  g.mi = (k, x = 0, y = 0) => { tr.rotation.x = lerp(-.35, 1.42, k); du.rotation.x = Math.PI - lerp(-.5, .16, k); lm.visible = k > .6; lm.scale.y = lerp(.3, 1, ss(.6, .9, k)); ng.position.set(x * r * .3, y * r * .25, 0); g.scale.y = 1 - .28 * ss(.75, 1, k); }; return g;
}
// miệng: mặt nối viền dưới với viền trên, vẽ cảnh kế tiếp lên đó
export const CUA = { map: { value: null }, r: { value: new THREE.Vector2(W, H) } };
const matCua = new THREE.ShaderMaterial({ uniforms: CUA, side: THREE.DoubleSide, vertexShader: 'void main(){ gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform sampler2D map; uniform vec2 r; void main(){ gl_FragColor = vec4(texture2D(map, gl_FragCoord.xy/r).rgb, 1.); }' });
export function cua(p, n) { const g = new THREE.BufferGeometry(), a = new Float32Array(n * 6), ix = []; for (let i = 0; i < n - 1; i++) ix.push(i, i + 1, i + n, i + 1, i + n + 1, i + n); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setIndex(ix); const o = new THREE.Mesh(g, matCua); o.frustumCulled = false; p.add(o); o.dat = (d, t) => { d.forEach((q, i) => { a.set([q.x, q.y, q.z], i * 3); a.set([t[i].x, t[i].y, t[i].z], (i + n) * 3); }); g.attributes.position.needsUpdate = true; }; return o; }
// cổ họng: ống có gân ở lối vào mỗi thế giới
export function hong(s, z0, mau1, mau2, rx = 1.5, ry = 1.25) {
  const g = group(s, 0, 0, z0), n = 7, L = 3.6, A = new THREE.Color(mau1), B = new THREE.Color(mau2), rs = Array.from({ length: n }, (_, i) => { const c = A.clone().lerp(B, i / (n - 1)); return add(g, new THREE.TorusGeometry(1, .13, 14, 56), pm('#' + c.getHexString(), { emissive: c, emissiveIntensity: .42, roughness: .4 }), [0, 0, -L * i / (n - 1)]); });
  const o = add(g, new THREE.CylinderGeometry(1, 1, L, 48, 1, true), pm(mau1, { side: THREE.BackSide, emissive: mau1, emissiveIntensity: .2 }), [0, 0, -L / 2], [rx * 1.08, 1, ry * 1.08], [Math.PI / 2, 0, 0]); o.castShadow = false; rs.forEach(r => r.castShadow = false);
  g.th = t => { rs.forEach((r, i) => { const w = 1 + .06 * Math.sin(t * TAU * .6 - i * .9); r.scale.set(rx * w, ry * w, 1.3); }); }; return g;
}

// dải khói mềm luôn quay mặt về máy: dat(k => [vị trí, bề rộng, độ đậm]), k từ đầu 0 tới đuôi 1
const matDai = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'attribute vec3 tt; attribute vec3 sw; varying vec2 q; void main(){ vec4 p = modelViewMatrix*vec4(position,1.); vec3 d = mat3(modelViewMatrix)*tt; vec3 n = length(d) > 1e-6 ? cross(normalize(p.xyz), normalize(d)) : vec3(0.); float L = length(n); n = L > 1e-4 ? n/L : vec3(0.); p.xyz += n*sw.x*sw.y; q = vec2(sw.x, sw.z*smoothstep(.06, .3, L)); gl_Position = projectionMatrix*p; }', fragmentShader: 'varying vec2 q; void main(){ float e = 1. - q.x*q.x; gl_FragColor = vec4(mix(vec3(1.5,.62,.5), vec3(1.6,1.3,1.05), e*e), pow(e, 1.4)*q.y); }' });
export function dai(p, n = 60) { const g = new THREE.BufferGeometry(), a = ['position', 'tt', 'sw'].map(k => { const b = new THREE.BufferAttribute(new Float32Array(n * 6), 3); g.setAttribute(k, b); return b; }), ix = []; for (let i = 0; i < n - 1; i++) { const j = i * 2; ix.push(j, j + 1, j + 2, j + 1, j + 3, j + 2); } g.setIndex(ix); const o = new THREE.Mesh(g, matDai); o.frustumCulled = false; o.renderOrder = 5; p.add(o);
  o.dat = f => { const L = Array.from({ length: n }, (_, i) => f(i / (n - 1))); L.forEach(([q, w, m], i) => { const d = L[Math.max(0, i - 1)][0].clone().sub(L[Math.min(n - 1, i + 1)][0]); for (const e of [0, 1]) { const j = i * 2 + e; a[0].setXYZ(j, q.x, q.y, q.z); a[1].setXYZ(j, d.x, d.y, d.z); a[2].setXYZ(j, e * 2 - 1, w, m); } }); a.forEach(b => b.needsUpdate = true); }; return o; }
