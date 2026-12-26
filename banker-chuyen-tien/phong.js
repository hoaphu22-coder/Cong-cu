// Chiếu ảnh lên khối phòng để máy quay đi thật vào trong ảnh; sàn bắt bóng và phản chiếu nhân vật.
import * as THREE from 'three';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';
import { W, H, V, scene, camera, group, hemi, key, RIM, clamp, lerp } from './do.js';
import A1 from './anh/1.jpg'; import A2 from './anh/2b.jpg'; import A3 from './anh/3.jpg';
camera.layers.enable(1);
const TAN = .4663, ASP = 9 / 16, tai = u => new Promise(r => new THREE.TextureLoader().load(u, t => { t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.anisotropy = 8; r(t); }));
export const cho = [];
// yh: đường chân trời tính từ mép trên (0–1); hc: máy cao bao nhiêu; zs: tường sau; xt: tường bên; yc: trần
function phong(anh, { yh, hc, zs, xt, yc }) {
  const g = group(scene), m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { a: { value: null }, hc: { value: hc }, yh: { value: yh }, ex: { value: 1 }, mo: { value: 0 }, mau: { value: new THREE.Color(1, 1, 1) } },
    vertexShader: 'varying vec3 w; void main(){ vec4 q = modelMatrix*vec4(position,1.); w = position; gl_Position = projectionMatrix*viewMatrix*q; }',
    fragmentShader: `varying vec3 w; uniform sampler2D a; uniform float hc, yh, ex, mo; uniform vec3 mau;
      vec3 nguoc(vec3 y){ y = clamp(y, 0., .93); vec3 A = 2.43*y - 2.51, B = .59*y - .03, C = .14*y; return (-B - sqrt(max(B*B - 4.*A*C, 0.)))/(2.*A); }
      void main(){ float z = max(-w.z, .02); vec2 q = vec2(.5 + w.x/(2.*${TAN}*${ASP}*z), 1. - yh + (w.y - hc)/(2.*${TAN}*z)); vec3 c = vec3(0.);
        if (mo > 0.) { for (int i = 0; i < 24; i++) { float r = sqrt((float(i)+.5)/24.)*mo, n = float(i)*2.39996; c += texture2D(a, q + vec2(cos(n)*r*1.78, sin(n)*r)).rgb/24.; } } else c = texture2D(a, q).rgb;
        gl_FragColor = vec4(nguoc(c*mau)*ex, 1.); }` });
  const P = (a, b, c, d) => { const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute([...a, ...b, ...c, ...d], 3)); G.setIndex([0, 1, 2, 0, 2, 3]); const o = new THREE.Mesh(G, m); o.layers.set(1); o.frustumCulled = false; g.add(o); };
  const n = -.03; P([-xt, 0, n], [xt, 0, n], [xt, 0, -zs], [-xt, 0, -zs]); P([-xt, yc, n], [xt, yc, n], [xt, yc, -zs], [-xt, yc, -zs]); P([-xt, 0, n], [-xt, yc, n], [-xt, yc, -zs], [-xt, 0, -zs]); P([xt, 0, n], [xt, yc, n], [xt, yc, -zs], [xt, 0, -zs]); P([-xt, 0, -zs], [xt, 0, -zs], [xt, yc, -zs], [-xt, yc, -zs]);
  cho.push(tai(anh).then(t => { m.uniforms.a.value = t; })); g.visible = false; g.m = m.uniforms; g.hc = hc; g.yh = yh; return g;
}
export const BANK = phong(A1, { yh: .36, hc: 1.79, zs: 21.8, xt: 6.4, yc: 5.96 }), BAY = phong(A2, { yh: .42, hc: 1.6, zs: 19.5, xt: 1.75, yc: 4.87 }), TRO = phong(A3, { yh: .40, hc: 1.6, zs: 8.8, xt: 4.6, yc: 6 });
export const FOV = 2 * Math.atan(TAN) * 180 / Math.PI;
// máy quay gốc của ảnh, dời thêm (x, y, z)
export const may = (g, x = 0, y = 0, z = 0, o = {}) => ({ p: V(x, g.hc + y, z), l: V(x * .6, g.hc + y, z - 10), fov: FOV, ap: 0, up: 1 - 2 * g.yh, ...o });
// bóng và phản chiếu
const bong = new THREE.Mesh(new THREE.PlaneGeometry(40, 60), new THREE.ShadowMaterial({ color: '#0b2348', opacity: .3, depthWrite: false })); bong.rotation.x = -Math.PI / 2; bong.position.y = .004; bong.receiveShadow = true; scene.add(bong);
const guong = new Reflector(new THREE.PlaneGeometry(40, 60), { textureWidth: W >> 1, textureHeight: H >> 1, clipBias: .002, shader: { name: 'g', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, k: { value: .3 } }, vertexShader: 'uniform mat4 textureMatrix; varying vec4 q; void main(){ q = textureMatrix*vec4(position,1.); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform sampler2D tDiffuse; uniform float k; varying vec4 q; void main(){ vec4 c = vec4(0.); vec2 u = q.xy/q.w; for(int i=-2;i<=2;i++) c += texture2D(tDiffuse, u + vec2(float(i)*.0035, float(i)*float(i)*.0015))/5.; gl_FragColor = vec4(c.rgb, c.a*k); }' } });
guong.material.transparent = true; guong.material.depthWrite = false; guong.rotation.x = -Math.PI / 2; guong.position.y = .008; scene.add(guong); const cu = guong.onBeforeRender; guong.onBeforeRender = (r, ...a) => { const c = r.getClearAlpha(), s = scene.background; scene.background = null; r.setClearAlpha(0); bong.visible = false; const an = [BANK, BAY, TRO].filter(q => q.visible); an.forEach(q => q.visible = false); cu.call(guong, r, ...a); an.forEach(q => q.visible = true); bong.visible = true; r.setClearAlpha(c); scene.background = s; };
export const nenPhong = (g, k = .3, sh = .3) => { [BANK, BAY, TRO].forEach(q => q.visible = q === g); bong.visible = guong.visible = !!g; bong.material.opacity = sh; guong.material.uniforms.k.value = k; scene.background = null; };
export function sang(kieu) { const [kc, ki, kp, hs, hg, hi, e, r] = { bank: ['#fff8ee', 2.0, [-4, 9, 5], '#eaf4ff', '#a9b8cc', .75, .42, '#d8ecff'], bay: ['#fff2f4', 1.9, [2.5, 9, 4], '#ffeef4', '#c890a4', .75, .4, '#ffd6e6'], tro: ['#ffd9c4', 1.35, [-4, 6, 3], '#cfe4f0', '#8a5a60', .4, .24, '#8fe0f0'] }[kieu]; key.color.set(kc); key.intensity = ki; key.position.set(...kp); hemi.color.set(hs); hemi.groundColor.set(hg); hemi.intensity = hi; scene.environmentIntensity = e; RIM.value.set(r); }
export const datDen = (x, z) => { key.target.position.set(x, 0, z); key.position.x += x; key.position.z += z; };
// màn hình phẳng chiếu đúng màu ảnh (điện thoại trước khi máy lao vào)
export const manAnh = (g, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ transparent: true, uniforms: { a: g.m.a, o: { value: 1 } }, vertexShader: 'varying vec2 q; void main(){ q = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 q; uniform sampler2D a; uniform float o; vec3 nguoc(vec3 y){ y = clamp(y, 0., .93); vec3 A = 2.43*y - 2.51, B = .59*y - .03, C = .14*y; return (-B - sqrt(max(B*B - 4.*A*C, 0.)))/(2.*A); } void main(){ gl_FragColor = vec4(nguoc(texture2D(a, q).rgb), o); }' })); return m; };
// không gian 3D thật: chỉ dùng gương sàn, bóng đổ thẳng lên sàn của phòng
export const nen3 = (k = .22) => { [BANK, BAY, TRO].forEach(q => q.visible = false); bong.visible = false; guong.visible = k > 0; guong.material.uniforms.k.value = k; scene.background = null; };
export function sang3(kieu) { const [kc, ki, kp, hs, hg, hi, e, r] = { bank: ['#fff1dc', 2.6, [-6, 7.5, 5.5], '#dcebff', '#7f95b4', .55, .26, '#cfe6ff'], bay: ['#ffe6d6', 2.5, [4.5, 7, 7.5], '#ffeef4', '#b87890', .6, .24, '#ffd0e2'], tro: ['#ffcfa4', 1.9, [-5, 5.5, 3.5], '#a8dbe8', '#7a4a55', .32, .14, '#7fe0f2'] }[kieu]; key.color.set(kc); key.intensity = ki; key.position.set(...kp); hemi.color.set(hs); hemi.groundColor.set(hg); hemi.intensity = hi; scene.environmentIntensity = e; RIM.value.set(r); }
{ const cu = guong.onBeforeRender; guong.onBeforeRender = function (...a) { if ((globalThis.__con || 0) % 4 === 0) cu.apply(this, a); }; }
