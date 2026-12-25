// 3D scene. Every frame is a pure function of time: draw(t) works in any order.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const DURATION = 16.5, R = .62, TAU = Math.PI * 2;
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const pulse = (a, b, c, d, t) => ss(a, b, t) * (1 - ss(c, d, t));
const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };

// ---------- timing and path ----------
const T = { bell: 6.35, ramp: 8.6, leap: 9.35, catch: 10.35, gulp: 12.35, exit: 13.3 };
const STEP = 1 / 240, dist = [0];
const speed = t => 4.3 + 1.7 * pulse(7.6, 8.5, 11.3, 12.4, t) - 2.1 * pulse(9.2, 9.9, 10.4, 11, t) + 1.6 * ss(13.3, 14.5, t);
for (let i = 1; i <= DURATION / STEP + 2; i++) dist.push(dist[i - 1] + speed(i * STEP) * STEP);
const travel = t => { const f = clamp(t, 0, DURATION) / STEP, i = Math.floor(f); return lerp(dist[i], dist[i + 1], f - i); };
const RL = 2.6, RH = .8, SL = 2 * RH / RL, AIR = 8.6, G = (RH + SL * AIR) / AIR ** 2, rampX = travel(T.ramp) + 1.18;
function height(x) { const u = x - rampX; if (u < 0) return 0; if (u < RL) return RH * (u / RL) ** 2; const w = u - RL; return w < AIR ? RH + SL * w - G * w * w : 0; }
let landT = T.ramp; while (travel(landT) - 1.08 < rampX + RL + AIR) landT += STEP;
function pose(t) {
  const x = travel(t), hr = height(x - 1.08), hf = height(x + 1.18), k = t - landT;
  return { x, y: (hr * 1.18 + hf * 1.08) / 2.26, a: Math.atan2(hf - hr, 2.26), squash: k > 0 ? -Math.exp(-5 * k) * Math.sin(k * 17) * .17 : 0, air: pulse(9.05, 9.5, landT - .35, landT + .05, t) };
}

// ---------- renderer, sky, light ----------
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, preserveDrawingBuffer: true });
renderer.setSize(1920, 1080, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.02;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(34, 16 / 9, .05, 900);
scene.fog = new THREE.Fog('#f8a878', 45, 330);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .38;
const SUN = V(1, .13, -.34).normalize();
const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: SUN } },
  vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: `varying vec3 d; uniform vec3 sun;
  void main(){ vec3 n=normalize(d); float h=max(n.y,0.);
    vec3 c=mix(vec3(1.,.66,.42),vec3(.95,.43,.42),smoothstep(0.,.16,h)); c=mix(c,vec3(.52,.33,.62),smoothstep(.12,.36,h)); c=mix(c,vec3(.2,.22,.5),smoothstep(.3,.8,h));
    float s=max(dot(n,sun),0.); c+=vec3(1.,.62,.28)*(pow(s,8.)*.28+pow(s,90.)*.5); c=mix(c,vec3(1.,.96,.8),smoothstep(.9972,.9978,s));
    gl_FragColor=vec4(pow(min(c,1.),vec3(2.2)),1.); #include <colorspace_fragment>
  }`.replace('#include', '\n#include').replace('>\n', '>\n') }));
scene.add(sky);
scene.add(new THREE.HemisphereLight('#ffd9d0', '#8a6f8f', 1.15));
const key = new THREE.DirectionalLight('#ffe0b5', 2.7); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 4; key.shadow.bias = -.0004; key.shadow.normalBias = .02;
Object.assign(key.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 60 }); scene.add(key, key.target);
const rim = new THREE.DirectionalLight('#ff9a5c', 2.2); scene.add(rim, rim.target);

// ---------- helpers ----------
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .62, ...o });
const add = (p, geo, m, pos, scale, rot) => { const o = new THREE.Mesh(geo, m); if (pos) o.position.set(...pos); if (scale) o.scale.set(...scale); if (rot) o.rotation.set(...rot); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
const SPH = new THREE.SphereGeometry(1, 32, 24), LOW = new THREE.SphereGeometry(1, 14, 10), CYL = new THREE.CylinderGeometry(1, 1, 1, 18), CAP = new THREE.CapsuleGeometry(1, 1, 6, 14);
const UP = V(0, 1, 0);
function between(o, a, b, r) { const d = b.clone().sub(a), l = d.length(); o.position.copy(a).lerp(b, .5); o.quaternion.setFromUnitVectors(UP, d.normalize()); o.scale.set(r, l, r); return o; }
const rod = (p, a, b, r, m) => between(add(p, CYL, m), a, b, r);
const ball = (p, m, pos, s) => add(p, SPH, m, pos, Array.isArray(s) ? s : [s, s, s]);

// Loft: elliptical sections along a planar spine of [x, y, ry, rz] points.
class Loft extends THREE.Mesh {
  constructor(m, n = 48, r = 32) {
    const q = new THREE.BufferGeometry(), idx = [], uv = [];
    for (let i = 0; i <= n; i++) for (let j = 0; j <= r; j++) { uv.push(i / n, j / r); if (i < n && j < r) { const a = i * (r + 1) + j, b = a + r + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); } }
    q.setAttribute('position', new THREE.BufferAttribute(new Float32Array((n + 1) * (r + 1) * 3), 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); q.setIndex(idx);
    super(q, m); this.n = n; this.r = r; this.castShadow = this.receiveShadow = true; this.frustumCulled = false;
  }
  set(P) {
    const a = this.geometry.attributes.position, C = [], f = (i, d) => P[clamp(i, 0, P.length - 1)][d];
    for (let i = 0; i <= this.n; i++) { const u = i / this.n * (P.length - 1), k = Math.min(Math.floor(u), P.length - 2), s = u - k;
      C.push([0, 1, 2, 3].map(d => { const p0 = f(k - 1, d), p1 = f(k, d), p2 = f(k + 1, d), p3 = f(k + 2, d); return .5 * (2 * p1 + (p2 - p0) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (3 * p1 - p0 - 3 * p2 + p3) * s ** 3); })); }
    let v = 0; for (let i = 0; i <= this.n; i++) { const A = C[Math.max(0, i - 1)], B = C[Math.min(this.n, i + 1)], l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, nx = -(B[1] - A[1]) / l, ny = (B[0] - A[0]) / l, c = C[i];
      for (let j = 0; j <= this.r; j++) { const q = j / this.r * TAU, co = -Math.cos(q) * Math.max(c[2], .001), si = Math.sin(q) * Math.max(c[3], .001); a.setXYZ(v++, c[0] + nx * co, c[1] + ny * co, si); } }
    a.needsUpdate = true; this.geometry.computeVertexNormals(); return this;
  }
}
const loft = (p, m, P, n, r) => { const l = new Loft(m, n, r).set(P); p.add(l); return l; };

function featherTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#888'; g.fillRect(0, 0, 512, 512);
  for (let y = 16; y >= -1; y--) for (let x = -1; x < 17; x++) { const px = y * 32, py = x * 32 + (y % 2 ? 16 : 0), q = g.createRadialGradient(px + 24, py + 16, 3, px + 24, py + 16, 25); q.addColorStop(0, '#fff'); q.addColorStop(1, '#666'); g.fillStyle = q; g.beginPath(); g.ellipse(px + 24, py + 16, 25, 17, 0, 0, TAU); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 1); t.anisotropy = 4; return t;
}
const M = {
  white: mat('#fffaf2', { roughness: .8, bumpMap: featherTexture(), bumpScale: 1.1 }), wing: mat('#fffaf4', { roughness: .75 }), wing2: mat('#eadfe9', { roughness: .8 }), dark: mat('#3c3557', { roughness: .6 }),
  bill: mat('#ffb84d', { roughness: .38 }), pouch: new THREE.MeshPhysicalMaterial({ color: '#ff9238', roughness: .4, clearcoat: .35, clearcoatRoughness: .4 }), tip: mat('#e4572e', { roughness: .4 }), leg: mat('#f77f32', { roughness: .5 }),
  black: mat('#1d1930', { roughness: .15 }), eye: mat('#ffffff', { roughness: .15 }), patch: mat('#ffcf8f'), cheek: mat('#ff9c8f', { transparent: true, opacity: .75 }), shine: new THREE.MeshBasicMaterial({ color: '#fff' }),
  frame: new THREE.MeshPhysicalMaterial({ color: '#12a79d', roughness: .28, clearcoat: 1, clearcoatRoughness: .12 }), cream: mat('#fff0da', { roughness: .35 }), chrome: mat('#dfe3ea', { roughness: .2, metalness: .85 }), tyre: mat('#2b2638', { roughness: .85 }), leather: mat('#8a4b2d', { roughness: .5 }), gold: mat('#f2b632', { roughness: .22, metalness: .7 }),
  wicker: mat('#d79a55', { roughness: .85 }), scarf: mat('#e63950', { roughness: .85, side: THREE.DoubleSide }), leaf: mat('#3f9b63', { side: THREE.DoubleSide }), leaf2: mat('#2c7f64', { side: THREE.DoubleSide }), red: mat('#ff6b6b'), yellow: mat('#ffd34e'), pink: mat('#ffb3c6'),
  wood: mat('#c98549', { roughness: .8 }), wood2: mat('#e5aa66', { roughness: .8 }), trunk: mat('#8c6350', { roughness: .95 }),
};

// ---------- world ----------
const world = new THREE.Group(); scene.add(world);
{
  const flat = (w, d, x, y, z, m) => { const o = add(world, new THREE.PlaneGeometry(w, d), m, [x, y, z], null, [-Math.PI / 2, 0, 0]); o.castShadow = false; return o; };
  flat(600, 5.2, 150, 0, 0, mat('#6f678c', { roughness: .95 }));
  flat(600, 7.6, 150, -.06, -6.6, mat('#f5cf9c', { roughness: 1 }));
  flat(600, 300, 150, -.05, 152.8, mat('#6fa35c', { roughness: 1 }));
  for (const z of [-2.75, 2.75]) add(world, new THREE.BoxGeometry(600, .16, .34), M.cream, [150, .03, z]);
  // sloping wet sand running under the water
  const wet = flat(600, 5, 150, -.23, -12.5, mat('#d9a878', { roughness: .5 })); wet.rotation.x = -Math.PI / 2 + .066;
}
function instances(geo, m, list) { const o = new THREE.InstancedMesh(geo, m, list.length), d = new THREE.Object3D(); list.forEach((q, i) => { d.position.set(...q.p); d.rotation.set(...(q.r || [0, 0, 0])); const s = q.s ?? 1; Array.isArray(s) ? d.scale.set(...s) : d.scale.setScalar(s); d.updateMatrix(); o.setMatrixAt(i, d.matrix); }); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; world.add(o); return o; }
const range = (n, f) => Array.from({ length: n }, (_, i) => f(i));
instances(new THREE.BoxGeometry(1.1, .012, .11), mat('#ffe9b8'), range(110, i => ({ p: [-30 + i * 2.2, .004, 1.55] })));
// rope fence on the beach side
instances(new THREE.CylinderGeometry(.075, .09, 1, 12), M.cream, range(90, i => ({ p: [-40 + i * 2.6, .5, -3.15] })));
instances(new THREE.SphereGeometry(.12, 14, 10), M.red, range(90, i => ({ p: [-40 + i * 2.6, 1.03, -3.15] })));
{ const c = new THREE.CatmullRomCurve3(range(5, i => V(i * .65, .82 - .2 * Math.sin(i / 4 * Math.PI), 0))); instances(new THREE.TubeGeometry(c, 12, .028, 6), M.wood2, range(89, i => ({ p: [-40 + i * 2.6, 0, -3.15] }))); }
// grass and flowers
{
  const blade = new THREE.ConeGeometry(.035, 1, 5); blade.translate(0, .5, 0); const list = [], fl = [[], [], []], cores = [];
  for (let i = 0; i < 330; i++) { const x = -30 + i * .52 + hash(i) * .4, z = 3.15 + hash(i + 500) * 3.6; for (let k = 0; k < 6; k++) list.push({ p: [x + (hash(i * 7 + k) - .5) * .35, -.05, z + (hash(i * 9 + k) - .5) * .35], r: [(hash(i + k * 3) - .5) * .7, 0, (hash(i * 3 + k) - .5) * .7], s: [1, .22 + hash(i + k) * .28, 1] });
    if (i % 2 === 0) { const h = .28 + hash(i + 70) * .2; for (let p = 0; p < 6; p++) fl[(i / 2) % 3].push({ p: [x + Math.cos(p * TAU / 6) * .065, h, z + Math.sin(p * TAU / 6) * .065], s: [.052, .025, .052] }); cores.push({ p: [x, h + .015, z], s: .038 }); list.push({ p: [x, -.05, z], s: [.6, h + .05, .6] }); } }
  instances(blade, M.leaf, list); [M.red, M.pink, M.cream].forEach((m, i) => instances(LOW, m, fl[i])); instances(LOW, M.yellow, cores);
}
// palms
const palms = [];
{
  const c = new THREE.CatmullRomCurve3([V(0, -.1), V(.12, 1.7), V(.42, 3.5), V(.95, 5.2)]), trunk = new THREE.TubeGeometry(c, 40, .17, 12), rings = [];
  for (let i = 0; i < 16; i++) { const p = c.getPoint(i / 16), q = new THREE.TorusGeometry(.17, .025, 6, 14); q.rotateX(Math.PI / 2); q.translate(p.x, p.y, p.z); rings.push(q); }
  const frond = (() => { // drooping leaf cut into leaflets
    const pos = [], N = 18; const mid = k => [k * 2.3, .75 * Math.sin(k * 2.1) - 1.35 * k * k, 0];
    for (let i = 0; i < N; i++) { const k = i / N, a = mid(k), b = mid(k + .055), w = .62 * Math.pow(Math.sin(Math.PI * Math.min(1, k * .88 + .1)), .7); for (const s of [1, -1]) { const e = mid(Math.min(1, k + .15)); const tri = [a, b, [e[0], e[1] - w * .5, s * w]]; (s > 0 ? tri : tri.reverse()).forEach(v => pos.push(...v)); } }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.computeVertexNormals(); return q; })();
  const ringG = mergeGeometries(rings);
  const palm = (x, z, s, ry) => { const p = new THREE.Group(); p.position.set(x, 0, z); p.scale.setScalar(s); p.rotation.y = ry; add(p, trunk, M.trunk); add(p, ringG, M.wood); const top = new THREE.Group(); top.position.set(.95, 5.2, 0); p.add(top);
    for (let i = 0; i < 11; i++) { const f = add(top, frond, i % 2 ? M.leaf : M.leaf2); f.rotation.set(0, i * TAU / 11, (i % 3 - 1) * .2, 'YXZ'); } for (let i = 0; i < 4; i++) ball(top, M.leather, [Math.cos(i * 1.6) * .19, -.16, Math.sin(i * 1.6) * .19], .15); world.add(p); palms.push(top); };
  for (let i = 0; i < 17; i++) palm(-14 + i * 7.6 + hash(i) * 2.4, -5.1 - hash(i + 30) * 2.6, .85 + hash(i + 8) * .35, hash(i + 4) * 6);
  for (let i = 0; i < 12; i++) palm(-10 + i * 10.5 + hash(i + 60) * 3, 14.5 + hash(i) * 2, 1 + hash(i + 8) * .3, hash(i + 4) * 6);
}
// beach huts, parasols, towels, beach balls
{
  const cols = ['#ff7f6b', '#43b8b0', '#ffc857', '#7d8be0', '#f49ac2'].map(c => mat(c));
  const roof = new THREE.CylinderGeometry(1.75, 1.75, 2.9, 3, 1); roof.rotateZ(Math.PI / 2); roof.rotateX(Math.PI / 2 * 3); roof.scale(1, .62, 1);
  for (let i = 0; i < 24; i++) { const h = new THREE.Group(); h.position.set(-20 + i * 4.3, 0, 11.4); h.rotation.y = 0; world.add(h); const m = cols[i % 5]; add(h, new THREE.BoxGeometry(2.5, 2.3, 2.4), m, [0, 1.15, 0]); for (let k = 0; k < 4; k++) add(h, new THREE.BoxGeometry(.28, 2.2, .04), M.cream, [-1.05 + k * .7, 1.15, -1.21]); add(h, roof, M.cream, [0, 2.75, 0]); add(h, new THREE.BoxGeometry(.8, 1.6, .1), M.wood, [0, .8, -1.24]); }
  const G0 = new THREE.ConeGeometry(1.25, .6, 12, 1, true).toNonIndexed(); G0.computeVertexNormals();
  for (let i = 0; i < 14; i++) { const x = -8 + i * 8.7 + hash(i + 20) * 3, z = -8.2 - hash(i) * 1.3, p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.z = (hash(i) - .5) * .3; world.add(p); rod(p, V(0, -.1), V(0, 2.1), .04, M.cream);
    const q = G0.clone(), c = [], A = new THREE.Color(cols[i % 5].color), B = new THREE.Color('#fff4e2'), n = q.attributes.position.count; for (let v = 0; v < n; v++) { const w = Math.floor(v / 3 / (n / 3 / 12)) % 2 ? A : B; c.push(w.r, w.g, w.b); } q.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); add(p, q, mat('#fff', { vertexColors: true, side: THREE.DoubleSide }), [0, 2.05, 0]);
    add(world, new THREE.BoxGeometry(.9, .04, 1.9), cols[(i + 2) % 5], [x + 1.5, .0, z + .4], null, [0, .3, 0]); if (i % 2) ball(world, cols[(i + 3) % 5], [x - 1.4, .22, z + 1], .28); }
}
// islands, clouds, boats
for (let i = 0; i < 13; i++) add(world, SPH, mat(i % 2 ? '#9a6f9e' : '#b77f95', { roughness: 1 }), [-70 + i * 36, -3, -190 - hash(i) * 50], [26 + hash(i) * 20, 13 + hash(i + 3) * 17, 16]).castShadow = false;
const clouds = [];
for (let i = 0; i < 20; i++) { const c = new THREE.Group(), a = -2.6 + i * .27, r = 300; c.position.set(40 + Math.cos(a) * r, 62 + hash(i) * 75, Math.sin(a) * r); const m = new THREE.MeshStandardMaterial({ color: '#ffd9d2', roughness: 1, fog: false, emissive: '#c9788a', emissiveIntensity: .45 }); for (let k = 0; k < 7; k++) add(c, SPH, m, [(k - 3) * 8, Math.sin(k * 1.05) * 5 * hash(i + k), hash(k + i) * 6], [9 + hash(i * 3 + k) * 5, 6 + 5 * Math.sin((k + .5) / 7 * Math.PI), 8]).castShadow = false; c.lookAt(40, 60, 0); world.add(c); clouds.push(c); }
const boats = [];
for (let i = 0; i < 9; i++) { const b = new THREE.Group(); b.position.set(-10 + i * 19, 0, -38 - hash(i) * 30); b.scale.setScalar(1.5); const sail = (w, h) => { const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(w, 0); s.quadraticCurveTo(w * .55, h * .5, 0, h); return new THREE.ShapeGeometry(s); }; const sm = mat('#fff6e8', { side: THREE.DoubleSide }), sr = mat('#ff8a70', { side: THREE.DoubleSide }); loft(b, M.leather, [[-1.5, .4, .06, .1], [-1, .25, .28, .4], [0, .2, .34, .5], [1, .27, .27, .36], [1.7, .5, .05, .05]], 20, 12); rod(b, V(0, .3), V(0, 4), .04, M.wood); add(b, sail(1.5, 3.2), sm, [.06, .7, 0]); add(b, sail(-1.1, 2.7), sr, [-.06, .7, 0]); world.add(b); boats.push(b); }
// sea
const sea = new THREE.Mesh(new THREE.PlaneGeometry(1200, 600), new THREE.ShaderMaterial({
  uniforms: { t: { value: 0 }, sun: { value: SUN }, eye: { value: V(0, 0) } }, transparent: true,
  vertexShader: 'varying vec3 w; void main(){ vec4 p = modelMatrix * vec4(position,1.); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
  fragmentShader: `varying vec3 w; uniform float t; uniform vec3 sun, eye;
  float h2(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5); }
  float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
  float H(vec2 p){ return n2(p*vec2(.35,.7)+t*.35)*.6+n2(p*vec2(1.1,1.9)-t*.5)*.25+n2(p*3.1+vec2(t*.8,-t*.4))*.1; }
  void main(){ vec3 v=eye-w; float d=length(v); v/=d; vec2 p=w.xz; float e=.08+d*.004, a=1./(1.+d*.018);
    float h0=H(p); vec3 n=normalize(vec3((h0-H(p+vec2(e,0)))/e*.55*a,1.,(h0-H(p+vec2(0,e)))/e*.55*a));
    float f=pow(1.-max(dot(n,v),0.),4.); float shore=-10.6-w.z; 
    vec3 deep=mix(vec3(.16,.62,.62),vec3(.1,.27,.5),smoothstep(0.,14.,shore)); vec3 r=reflect(-v,n);
    vec3 s=mix(vec3(1.,.62,.42),vec3(.58,.38,.62),smoothstep(0.,.5,r.y)); vec3 c=mix(deep,s,clamp(f*.85+.1,0.,1.));
    c+=vec3(1.,.8,.5)*(pow(max(dot(r,sun),0.),220.)*2.2+pow(max(dot(r,sun),0.),18.)*.3);
    float edge=shore+sin(w.x*.5+t*.4)*.35+sin(t*.9)*.45+n2(vec2(w.x*1.4,t*.3))*.5;
    float foam=smoothstep(.0,.12,edge)*(1.-smoothstep(.25,.75,edge+n2(p*4.)*.5)); foam+=smoothstep(.62,.7,n2(vec2(w.x*.35+3.,(edge*.9+t*.35))))*smoothstep(6.,1.,edge)*step(.3,edge)*.35;
    c=mix(c,vec3(1.,.96,.92),clamp(foam,0.,1.)); c=mix(c,vec3(.98,.62,.46),smoothstep(45.,420.,d)*.8);
    gl_FragColor=vec4(pow(min(c,1.),vec3(2.2)),smoothstep(0.,.1,edge)*mix(.7,1.,smoothstep(0.,3.,edge)));
    #include <colorspace_fragment>
  }` }));
sea.rotation.x = -Math.PI / 2; sea.position.set(100, -.14, -308); world.add(sea);
// ramp
{ const s = new THREE.Shape(); s.moveTo(0, 0); for (let i = 1; i <= 20; i++) s.lineTo(i / 20 * RL, RH * (i / 20) ** 2 - .05); s.lineTo(RL, 0); const g0 = new THREE.ExtrudeGeometry(s, { depth: 1.7, bevelEnabled: false }); add(world, g0, M.wood, [rampX, 0, -.85]);
  for (let i = 0; i < 13; i++) { const u = (i + .5) / 13; add(world, new THREE.BoxGeometry(.19, .05, 1.85), i % 2 ? M.wood2 : M.cream, [rampX + u * RL, RH * u * u - .022, 0], null, [0, 0, Math.atan(SL * u)]); } }

// ---------- bike ----------
const rig = new THREE.Group(); scene.add(rig);
const BB = V(-.08, .66), REAR = V(-1.08, .62), FRONT = V(1.18, .62), SEAT = V(-.5, 1.58), GRIP = V(.5, 2.02, .47);
const wheels = [REAR, FRONT].map(c => { const w = new THREE.Group(); w.position.copy(c); rig.add(w); add(w, new THREE.TorusGeometry(R - .05, .05, 14, 64), M.tyre); add(w, new THREE.TorusGeometry(R - .11, .025, 10, 64), M.cream);
  for (let i = 0; i < 14; i++) { const a = i * TAU / 14, b = a + (i % 2 ? .5 : -.5); rod(w, V(Math.cos(b) * .06, Math.sin(b) * .06, i % 2 ? .05 : -.05), V(Math.cos(a) * (R - .12), Math.sin(a) * (R - .12)), .006, M.chrome); } const hub = add(w, CYL, M.chrome, [0, 0, 0], [.05, .16, .05], [Math.PI / 2, 0, 0]); add(w, new THREE.BoxGeometry(.15, .07, .03), M.yellow, [.33, 0, 0]); return w; });
for (const s of [1, -1]) { const z = .075 * s; rod(rig, REAR.clone().setZ(z), BB.clone().setZ(z), .028, M.frame); rod(rig, REAR.clone().setZ(z), SEAT.clone().setZ(z * .4), .025, M.frame); rod(rig, V(.88, 1.33, z), FRONT.clone().setZ(z), .03, M.cream); }
const HB = V(.86, 1.36); rod(rig, SEAT, BB, .045, M.frame); rod(rig, BB, HB, .05, M.frame); rod(rig, V(-.46, 1.48), V(.74, 1.62), .045, M.frame); rod(rig, V(.65, 1.84), HB, .062, M.frame); ball(rig, M.frame, [-.08, .66, 0], .085); add(rig, CYL, M.cream, [.875, 1.325, 0], [.05, .2, .05], [Math.PI / 2, 0, 0]);
rod(rig, SEAT, V(-.545, 1.74), .03, M.chrome); loft(rig, M.leather, [[-.92, 1.79, .03, .05], [-.82, 1.78, .075, .2], [-.62, 1.77, .07, .17], [-.36, 1.78, .05, .07], [-.18, 1.78, .02, .03]], 24, 18);
rod(rig, V(.65, 1.84), V(.61, 1.99), .03, M.chrome); add(rig, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[.36, 2, -.5], [.52, 2.02, -.46], [.74, 2.06, -.3], [.61, 2, 0], [.74, 2.06, .3], [.52, 2.02, .46], [.36, 2, .5]].map(p => V(...p))), 60, .026, 10), M.chrome);
for (const s of [1, -1]) rod(rig, V(.34, 1.995, .505 * s), V(.56, 2.03, .45 * s), .045, M.leather);
for (const [c, a, l] of [[REAR, .75, 2.5], [FRONT, .45, 2.1]]) { const o = add(rig, new THREE.TorusGeometry(R + .055, .035, 8, 40, l), M.frame, [c.x, c.y, 0], [1, 1, 2]); o.rotation.z = a; }
const crank = new THREE.Group(); crank.position.copy(BB); rig.add(crank); add(crank, new THREE.TorusGeometry(.17, .022, 8, 36), M.gold, [0, 0, .12]); for (let i = 0; i < 5; i++) rod(crank, V(0, 0, .12), V(Math.cos(i * TAU / 5) * .16, Math.sin(i * TAU / 5) * .16, .12), .016, M.gold);
rod(crank, V(0, 0, -.2), V(0, 0, .2), .03, M.chrome); rod(crank, V(0, 0, .19), V(.27, 0, .19), .025, M.chrome); rod(crank, V(0, 0, -.19), V(-.27, 0, -.19), .025, M.chrome);
rod(rig, V(-1.08, .7, .12), V(-.08, .83, .12), .012, M.tyre); rod(rig, V(-1.08, .54, .12), V(-.08, .49, .12), .012, M.tyre); add(rig, new THREE.TorusGeometry(.08, .015, 6, 20), M.gold, [-1.08, .62, .12]);
const pedals = [1, -1].map(() => add(rig, new THREE.BoxGeometry(.24, .045, .2), M.tyre));
{ const b = new THREE.Group(); b.position.set(1.17, 1.72, 0); rig.add(b); for (let i = 0; i < 6; i++) { const k = i / 5, r = lerp(.24, .33, k); add(b, new THREE.TorusGeometry(r, i === 5 ? .035 : .02, 8, 30), M.wicker, [0, -.2 + k * .42, 0], null, [Math.PI / 2, 0, 0]); } for (let i = 0; i < 18; i++) { const a = i * TAU / 18; rod(b, V(Math.cos(a) * .24, -.2, Math.sin(a) * .24), V(Math.cos(a) * .33, .22, Math.sin(a) * .33), .016, M.wicker); } add(b, CYL, M.wicker, [0, -.2, 0], [.24, .03, .24]); add(b, new THREE.CylinderGeometry(.29, .22, .34, 20), M.leather, [0, -.02, 0]);
  for (let i = 0; i < 11; i++) { const a = i * 2.4, r = .07 * Math.sqrt(i), f = new THREE.Group(); f.position.set(Math.cos(a) * r * 1.15, .36 + .1 * (1 - r / .24) + hash(i) * .05, Math.sin(a) * r * 1.15); f.rotation.set(Math.sin(a) * r * 3, 0, -Math.cos(a) * r * 3); b.add(f); const m = [M.red, M.cream, M.pink, M.yellow][i % 4]; for (let p = 0; p < 6; p++) add(f, LOW, m, [Math.cos(p * TAU / 6) * .062, 0, Math.sin(p * TAU / 6) * .062], [.05, .025, .05]); add(f, LOW, i % 4 === 3 ? M.leather : M.yellow, [0, .02, 0], [.035, .03, .035]); }
  for (let i = 0; i < 12; i++) { const a = i * .524; add(b, LOW, M.leaf, [Math.cos(a) * .27, .27, Math.sin(a) * .27], [.1, .02, .05], [0, -a, .5]); } }
const bell = add(rig, new THREE.SphereGeometry(.08, 20, 12, 0, TAU, 0, Math.PI / 2), M.gold, [.7, 2.09, .24]);

// ---------- pelican ----------
const bird = new THREE.Group(); rig.add(bird);
const body = new Loft(M.white, 90, 40); bird.add(body);
const tail = new THREE.Group(); tail.position.set(-1.0, 2.05, 0); bird.add(tail); for (let i = 0; i < 7; i++) add(tail, SPH, i % 2 ? M.wing2 : M.wing, [-.22, 0, (i - 3) * .07], [.32, .03, .085], [0, (i - 3) * -.16, .1]);
const head = new THREE.Group(); bird.add(head); ball(head, M.wing, [0, 0, 0], [.27, .245, .225]);
const crest = range(6, i => { const c = new THREE.Group(); c.position.set(-.13, .13 - i * .03, 0); head.add(c); add(c, SPH, M.wing, [-.16, 0, 0], [.2, .025, .045]); return c; });
loft(head, M.bill, [[.1, 0, .11, .13], [.3, .025, .075, .125], [.7, .02, .042, .1], [1.15, .0, .032, .085], [1.5, -.01, .032, .07], [1.62, -.02, .02, .035]], 40, 20);
loft(head, M.tip, [[1.42, 0, .02, .05], [1.55, 0, .043, .06], [1.65, -.04, .045, .045], [1.68, -.13, .012, .015]], 20, 14);
const jaw = new THREE.Group(); jaw.position.set(.1, -.07, 0); head.add(jaw); const pouch = new Loft(M.pouch, 40, 28); jaw.add(pouch); const jl = loft(jaw, M.tip, [[0, 0, .025, .11], [.7, .0, .02, .095], [1.48, 0, .015, .05]], 24, 14);
const eyes = [1, -1].map(s => { const e = new THREE.Group(); e.position.set(.12, .06, .16 * s); e.rotation.y = .38 * s; head.add(e); ball(e, M.patch, [0, 0, -.015 * s], [.135, .125, .07]);
  const open = new THREE.Group(); e.add(open); ball(open, M.eye, [0, 0, .035 * s], [.09, .095, .055]); const pup = new THREE.Group(); open.add(pup); ball(pup, M.black, [.015, 0, .068 * s], [.054, .06, .032]); ball(pup, M.shine, [.035, .026, .097 * s], .016);
  const arc = add(e, new THREE.TorusGeometry(.068, .015, 8, 20, Math.PI), M.black, [.01, -.02, .068 * s]); ball(head, M.cheek, [.02, -.09, .195 * s], [.065, .042, .03]); return { open, pup, arc, s }; });
const scarfRing = add(bird, new THREE.TorusGeometry(.215, .085, 14, 32), M.scarf);
const tails = [0, 1].map(() => { const q = new THREE.PlaneGeometry(1, 1, 24, 4), o = new THREE.Mesh(q, M.scarf); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; bird.add(o); return o; });
const legs = [1, -1].map(s => { const L = { s, thigh: add(bird, CYL, M.leg), shin: add(bird, CYL, M.leg), knee: ball(bird, M.leg, [0, 0, 0], .06), fluff: new Loft(M.wing, 16, 18), foot: new THREE.Group() }; bird.add(L.fluff); const f = new THREE.Shape(); f.moveTo(-.1, -.05); f.lineTo(.3, -.19); f.quadraticCurveTo(.3, -.1, .36, 0); f.quadraticCurveTo(.3, .1, .3, .19); f.lineTo(-.1, .05); f.closePath(); const q = new THREE.ExtrudeGeometry(f, { depth: .025, bevelSize: .02, bevelThickness: .02, bevelSegments: 3 }); q.rotateX(-Math.PI / 2); add(L.foot, q, M.leg); for (const a of [-.45, 0, .45]) rod(L.foot, V(-.02, .05, a * .05), V(.33, .04, a * .4), .02, M.leg); bird.add(L.foot); return L; });
const wings = [1, -1].map(s => { // local +X is the span, -Y the trailing edge
  const w = new THREE.Group(); bird.add(w); ball(w, M.wing, [.42, -.02, 0], [.56, .2, .075]); ball(w, M.wing, [.1, -.04, 0], [.28, .25, .1]);
  for (let i = 0; i < 9; i++) { const k = i / 8, g0 = new THREE.Group(); g0.position.set(.94 - k * .85, -.03, -.012 + .008 * (i % 3)); g0.rotation.z = -lerp(.25, 1.62, k); w.add(g0); const l = lerp(.27, .24, k); add(g0, SPH, i < 5 ? M.dark : M.wing2, [l * .85, 0, 0], [l, .075, .02]); }
  for (let i = 0; i < 7; i++) { const k = i / 6, g0 = new THREE.Group(); g0.position.set(.82 - k * .72, -.03, .035 * s); g0.rotation.z = -lerp(.55, 1.6, k); w.add(g0); add(g0, SPH, M.wing, [.13, 0, 0], [.19, .075, .035]); }
  return { w, s }; });
const basis = (x, down) => { const X = x.clone().normalize(), Y = down.clone().negate(); Y.addScaledVector(X, -Y.dot(X)).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, X.clone().cross(Y))); };

// ---------- fish and effects ----------
const fish = new THREE.Group(); scene.add(fish); const fm = mat('#52c3dc', { roughness: .2, metalness: .25 }), fin = mat('#2f7fb0', { side: THREE.DoubleSide, roughness: .4 });
const fishBody = parent => { loft(parent, fm, [[-.36, 0, .03, .02], [-.2, 0, .09, .05], [.05, 0, .15, .09], [.25, 0, .11, .075], [.38, 0, .02, .02]], 24, 18); const s = new THREE.Shape(); s.moveTo(.06, 0); s.lineTo(-.2, .17); s.quadraticCurveTo(-.13, 0, -.2, -.17); const q = new THREE.ExtrudeGeometry(s, { depth: .02, bevelEnabled: false }); q.translate(-.34, 0, -.01); add(parent, q, fin); add(parent, LOW, fin, [-.02, .15, 0], [.13, .06, .015], [0, 0, -.3]); for (const z of [1, -1]) { ball(parent, M.eye, [.24, .03, .058 * z], .032); ball(parent, M.black, [.25, .03, .078 * z], .018); } }; fishBody(fish);
const pool = (n, m) => range(n, () => { const o = add(scene, LOW, m); o.visible = false; return o; });
const drops = pool(34, mat('#e6f7ff', { roughness: .1 })), dust = range(26, () => { const o = add(scene, LOW, new THREE.MeshStandardMaterial({ color: '#f3d6bd', transparent: true, roughness: 1, depthWrite: false })); o.castShadow = false; return o; });
const hs = new THREE.Shape(); hs.moveTo(0, -.13); hs.bezierCurveTo(-.24, .04, -.11, .2, 0, .085); hs.bezierCurveTo(.11, .2, .24, .04, 0, -.13); const hg = new THREE.ExtrudeGeometry(hs, { depth: .04, bevelSize: .03, bevelThickness: .03, bevelSegments: 4 }), hearts = range(5, () => add(scene, hg, mat('#ff3355', { roughness: .25 })));
const rings = range(7, () => add(rig, CAP, new THREE.MeshBasicMaterial({ color: '#fff0a8' }))); rings.forEach(r => r.castShadow = false);
const feather = new THREE.Group(); scene.add(feather); add(feather, SPH, M.wing, [0, 0, 0], [.2, .008, .05]); rod(feather, V(-.28, 0), V(.17, .006), .006, M.wing2);
const gulls = range(6, () => { const b = new THREE.Group(); scene.add(b); ball(b, M.wing, [0, 0, 0], [.3, .1, .1]); const ws = [1, -1].map(s => { const w = new THREE.Group(); b.add(w); add(w, LOW, M.wing2, [0, 0, .38 * s], [.13, .025, .42]); return w; }); return { b, ws }; });

function headState(t) {
  const open = pulse(9.75, 10.15, T.catch - .01, T.catch + .1, t), gulp = pulse(12, 12.35, 12.6, 13, t);
  return { open: open * .62 + .06 * pulse(6, 6.2, 6.9, 7.1, t), tilt: -.08 + open * .36 + gulp * .5 + Math.sin(t * 5) * .018, full: pulse(T.catch, T.catch + .12, 12.3, 12.6, t), gulp, turn: pulse(5.75, 6.05, 7.05, 7.35, t) * .62 + pulse(1.2, 1.5, 2.1, 2.4, t) * .3,
    joy: Math.max(pulse(6.4, 6.55, 6.95, 7.1, t), pulse(12.75, 12.95, 17, 18, t)), wow: pulse(9.4, 9.7, 10.4, 10.7, t), blink: [1.0, 2.5, 5.7, 7.7, 11.6].some(b => Math.abs(t - b) < .07) };
}

// ---------- camera: position and target relative to the bike ----------
const SHOTS = [
  [0, 2.95, t => { const k = t / 2.95; return [V(lerp(7.2, 4.6, k), lerp(1.1, 1.7, k), lerp(2.4, 3.6, k)), V(.2, 2.25), 44]; }],
  [2.95, 5.1, t => { const k = (t - 2.95) / 2.15; return [V(lerp(-1.7, .9, k), lerp(.45, .75, k), 3.1), V(lerp(-.1, .1, k), 1.0), 38]; }],
  [5.1, 7.55, t => { const k = ss(5.1, 7.55, t); return [V(lerp(2.9, 1.9, k), lerp(2.8, 3.1, k), lerp(3.5, 4.2, k)), V(.6, 2.95), 32]; }],
  [7.55, 11.95, t => { const k = ss(7.6, 11.6, t); return [V(lerp(-3.6, 5.2, k), lerp(1.5, 2.1, k), lerp(9.3, 8.4, Math.sin(k * 3.14))), V(lerp(1.4, .3, k), 2.5), 38]; }],
  [11.95, 13.55, t => { const k = (t - 11.95) / 1.6; return [V(lerp(3.3, 2.7, k), 3.0, lerp(4.1, 3.7, k)), V(.45, 3.05), 34]; }],
  [13.55, 99, null],
];
function setCamera(t, p) {
  const s = SHOTS.find(s => t < s[1]);
  if (s[2]) { const [a, b, f] = s[2](t), air = p.y * (t > 7.5 && t < 12 ? .62 : 1); camera.position.set(p.x + a.x, a.y + air * .5, a.z); camera.fov = f; camera.updateProjectionMatrix(); camera.lookAt(p.x + b.x, b.y + air, b.z); }
  else { const x0 = travel(13.55), k = ss(13.55, 16.5, t); camera.position.set(x0 - 4.3 + k * 1.2, lerp(1.5, 2.5, k), lerp(1.9, 1.5, k)); camera.fov = 36; camera.updateProjectionMatrix(); camera.lookAt(x0 + 12, lerp(2.0, 2.7, k), lerp(-1.1, -2.6, k)); }
}

function draw(t) {
  const p = pose(t), h = headState(t), D = travel(t), wa = -D / R, ca = wa * .62, up = p.air, flap = Math.sin((t - 9.2) * 14);
  rig.position.set(p.x, p.y, 0); rig.rotation.set(Math.sin(ca) * .025 * (1 - up), 0, p.a);
  wheels.forEach(w => w.rotation.z = wa); crank.rotation.z = ca;
  const bob = Math.sin(ca * 2) * .022 + p.squash;
  const hx = .53 + Math.sin(ca * 2 + .6) * .02, hy = 3.62 + bob * 1.3 + up * .06;
  const lump = k => h.gulp ? .1 * Math.exp(-(((k - lerp(9.6, 4, clamp((t - 12.3) / .7))) / .8) ** 2)) : 0;
  body.set([[-1.12, 2.02, .05, .06], [-.98, 2.06, .2, .24], [-.66, 2.14, .42, .44], [-.24, 2.28, .55, .53], [.12, 2.45, .5, .48], [.38, 2.68, .34, .35], [.47, 2.94, .235, .24], [.42, 3.2, .185, .185], [.43, 3.42, .175, .175], [hx, hy - bob, .19, .185]].map((q, i) => [q[0], q[1] + bob, q[2] + lump(i), q[3] + lump(i)]));
  tail.position.y = 2.05 + bob; tail.rotation.z = Math.sin(t * 6) * .06 - up * .25;
  head.position.set(hx, hy, 0); head.rotation.set(0, -h.turn, h.tilt, 'YZX'); jaw.rotation.z = -h.open;
  crest.forEach((c, i) => c.rotation.z = -.75 + i * .27 + Math.sin(t * 9 + i) * .07);
  const sg = .12 + h.full * .2 + h.open * .16 + Math.sin(t * 8) * .008, wob = h.full * Math.sin(t * 19) * .035, wd = 1 + h.full * .6;
  pouch.set([[-.12, -.03, .05, .1], [.05, -.05 - sg * .45, .05 + sg * .5, .125 * wd], [.35, -.05 - sg * .62 + wob, .05 + sg * .66, .15 * wd], [.75, -.03 - sg * .45 - wob, .04 + sg * .47, .125 * wd], [1.15, -.015 - sg * .15, .025 + sg * .17, .09], [1.5, 0, .012, .04]]);
  eyes.forEach(e => { const shut = h.joy > .5 || h.blink; e.open.visible = !shut; e.arc.visible = shut; e.arc.rotation.z = h.joy > .5 ? 0 : Math.PI; e.open.scale.setScalar(1 + h.wow * .22); e.pup.position.y = h.wow * .015; });
  scarfRing.position.set(.45, 3.0 + bob, 0); scarfRing.rotation.set(Math.PI / 2, .1, 0); scarfRing.scale.set(1.13, 1.13, .95);
  tails.forEach((o, n) => { const a = o.geometry.attributes.position, L = n ? 1.15 : 1.4; for (let i = 0; i <= 24; i++) for (let j = 0; j <= 4; j++) { const k = i / 24, w = (j / 4 - .5) * lerp(.17, .27, k); a.setXYZ(j * 25 + i, .28 - k * L, 2.98 + bob + w + k * .12 + Math.sin(k * 6 - t * 11 + n * 1.4) * .1 * k, (n ? -.02 : .12) + Math.sin(k * 5 - t * 9 + n * 2 + w * 3) * .22 * k); } a.needsUpdate = true; o.geometry.computeVertexNormals(); });
  // legs: two-bone IK onto the pedals
  legs.forEach((L, n) => { const a = ca + (n ? Math.PI : 0), z = .29 * L.s, pd = V(BB.x + Math.cos(a) * .27, BB.y + Math.sin(a) * .27, z); pedals[n].position.copy(pd);
    const hip = V(-.26, 1.98 + bob, z * .95), ank = pd.clone().add(V(-.07, .1, 0)), A = .8, B = .84, dx = ank.x - hip.x, dy = ank.y - hip.y, d = Math.min(Math.hypot(dx, dy), A + B - .005), q = Math.atan2(dy, dx) + Math.acos(clamp((A * A + d * d - B * B) / (2 * A * d), -1, 1)), kn = V(hip.x + Math.cos(q) * A, hip.y + Math.sin(q) * A, z);
    between(L.thigh, hip, kn, .05); between(L.shin, kn, ank, .045); L.knee.position.copy(kn); L.fluff.set([[-.08, .02, .02], [.0, .24, .17], [.25, .21, .15], [.45, .12, .1], [.6, .055, .055]].map(([u, r, w]) => [hip.x + Math.cos(q) * u, hip.y + Math.sin(q) * u, r, w])); L.fluff.position.z = z * .95; L.foot.position.copy(ank).y -= .055; L.foot.rotation.z = -.05 + Math.sin(a) * .15; });
  wings.forEach(({ w, s }) => { const S0 = V(-.18, 2.52 + bob, .47 * s), g0 = GRIP.clone(); g0.z *= s; const d = g0.clone().sub(S0); w.position.copy(S0); const q1 = basis(d, V(-.35, -1, .1 * s)), q2 = basis(V(.12, .25 + flap * .62, s), V(-1, -.1, 0)); w.quaternion.copy(q1).slerp(q2, up); w.scale.setScalar(lerp(d.length() / .95, 1.42, up)); });
  bell.position.x = .7 + (t > T.bell && t < T.bell + .7 ? Math.sin((t - T.bell) * 90) * .012 : 0);
  const b = (t - T.bell) / .7; rings.forEach((r, i) => { r.visible = b > 0 && b < 1; const a = .2 + i * .46; r.position.set(.7 + Math.cos(a) * (.2 + .25 * b), 2.12 + Math.sin(a) * (.2 + .25 * b), .26); r.rotation.z = a - Math.PI / 2; r.scale.set(.016 * (1 - b), .07 * (1 - b), .016 * (1 - b)); });
  rig.updateMatrixWorld(true);

  // fish leaps from the sea into the open bill
  const k = (t - T.leap) / (T.catch - T.leap); fish.visible = k > 0 && k < 1; const sx = travel(T.catch) + 3.2;
  if (fish.visible) { const m = jaw.localToWorld(V(.42, .1)), far = jaw.localToWorld(V(3, .85)); const at = q => { const A = V(sx, -.3, -11.5), B = V(sx + 2, 9.5, -8), o = V(0, 0, 0); return o.addScaledVector(A, (1 - q) ** 3).addScaledVector(B, 3 * (1 - q) ** 2 * q).addScaledVector(far, 3 * (1 - q) * q * q).addScaledVector(m, q ** 3); };
    const P = at(k), Q = at(k + .01).sub(P); fish.position.copy(P); fish.quaternion.setFromUnitVectors(V(1, 0, 0), Q.normalize()); fish.rotateY(Math.sin(t * 30) * .3); fish.scale.setScalar(lerp(1.9, 1.15, k) * (1 - .3 * ss(.9, 1, k))); }
  drops.forEach((o, i) => { const q = t - T.leap; o.visible = q > 0 && q < 1; o.position.set(sx + (hash(i) - .5) * 3.4 * q, -.1 + (3 + hash(i + 40) * 4.5) * q - 7 * q * q, -11.5 + (hash(i + 80) - .5) * 3 * q); o.scale.setScalar((.07 + hash(i + 9) * .1) * (1 - q * .6)); });
  const lk = (t - landT) / .8, lx = travel(landT); dust.forEach((o, i) => { o.visible = lk > 0 && lk < 1; if (!o.visible) return; const q = 1 - (1 - lk) ** 2, a = hash(i) * TAU; o.position.set(lx + (i % 2 ? 1.1 : -1.1) + Math.cos(a) * q * 1.1, .08 + hash(i + 5) * .5 * q, Math.sin(a) * q * 1.2); o.scale.setScalar(.05 + .2 * q * hash(i + 3)); o.material.opacity = .55 * (1 - lk); });
  hearts.forEach((o, i) => { const q = (t - 12.72 - i * .14) / 1.1; o.visible = q > 0 && q < 1; if (!o.visible) return; o.position.set(p.x + .3 + (i - 2) * .2 - q * .5, 4.0 + q * .75, (i % 2 ? .25 : -.2)); o.rotation.y = .6 + Math.sin(q * 6 + i) * .5; o.scale.setScalar(.8 * Math.min(1, q * 6) * (1 - ss(.75, 1, q))); });
  const f = t - 13.9, x0 = travel(13.55); feather.visible = f > 0; feather.position.set(x0 + .6 + Math.sin(f * 3) * .3, 2.95 - f * .55, .35 + Math.cos(f * 2.3) * .25); feather.rotation.set(Math.sin(f * 3) * .5, f * .8, .4 + Math.cos(f * 3) * .45);
  gulls.forEach(({ b, ws }, i) => { b.position.set(20 + i * 13 + t * 3.2, 9 + hash(i) * 5, -24 - hash(i + 2) * 14); ws.forEach((w, n) => w.rotation.x = (n ? 1 : -1) * Math.sin(t * 7 + i * 2) * .55); });
  boats.forEach((o, i) => { o.position.y = Math.sin(t * 1.4 + i) * .12 - .1; o.rotation.set(Math.sin(t + i) * .05, .3, Math.sin(t * 1.2 + i) * .05); }); palms.forEach((o, i) => o.rotation.set(Math.sin(t * 1.3 + i) * .04, 0, Math.sin(t * 1.7 + i * 2) * .04));

  setCamera(t, p); sky.position.copy(camera.position); sea.material.uniforms.t.value = t; sea.material.uniforms.eye.value.copy(camera.position);
  key.target.position.set(p.x + 1, 0, 0); key.position.set(p.x + 9, 17, 11); rim.target.position.set(p.x, 1, 0); rim.position.set(p.x + 6, 5, -12);
  renderer.render(scene, camera);
}
window.draw = draw; window.INFO = { duration: DURATION, ...T, land: landT };
if (!location.hash) { const s = performance.now(); (function loop() { draw(((performance.now() - s) / 1000) % DURATION); requestAnimationFrame(loop); })(); }
