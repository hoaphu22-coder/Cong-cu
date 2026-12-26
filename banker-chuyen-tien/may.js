// Máy quay: gộp nhiều khung con (nhòe chuyển động, xóa phông thật), tỏa sáng, chỉnh màu.
import * as THREE from 'three';

const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
export function cineCamera(renderer, scene, camera, W, H) {
  const rt = (w, h, type, o = {}) => new THREE.WebGLRenderTarget(w, h, { type, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
  const one = rt(W, H, THREE.HalfFloatType, { depthBuffer: true }), sum = rt(W, H, THREE.HalfFloatType);
  const levels = [4, 16].map(d => [0, 1].map(() => rt(Math.ceil(W / d), Math.ceil(H / d), THREE.HalfFloatType)));
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
  const sh = (frag, uniforms, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;\n' + frag, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...o });
  const add = sh('uniform sampler2D a; uniform float w; void main(){ gl_FragColor = vec4(min(texture2D(a,u).rgb, vec3(12.))*w, 1.); }', { a: { value: one.texture }, w: { value: 1 } }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
  const pick = sh('uniform sampler2D a; uniform float th; void main(){ vec3 c = texture2D(a,u).rgb; float m = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(c * smoothstep(th, th + .9, m), 1.); }', { a: { value: null }, th: { value: 2.3 } });
  const blur = sh('uniform sampler2D a; uniform vec2 d; void main(){ vec3 c = vec3(0.); float s = 0.; for (int i = -8; i <= 8; i++) { float g = exp(-float(i*i)/22.); c += texture2D(a, u + d*float(i)).rgb*g; s += g; } gl_FragColor = vec4(c/s, 1.); }', { a: { value: null }, d: { value: new THREE.Vector2() } });
  const last = sh(`uniform sampler2D a, b1, b2; uniform float ex, flash, seed, vig; uniform vec3 fc;
    vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0., 1.); }
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed)*43758.5453); }
    void main(){ vec2 q = u - .5; vec3 c = texture2D(a, u).rgb + texture2D(b1, u).rgb*.42 + texture2D(b2, u).rgb*.5;
      c = mix(c*ex, fc, flash); c *= 1. - vig*smoothstep(.28, .85, length(q*vec2(.95, .8)));
      c = aces(c); float l = dot(c, vec3(.3, .6, .1)); c = mix(vec3(l), c, 1.04); c = mix(c, c*vec3(.98, 1., 1.03), 1. - smoothstep(0., .35, l));
      c = pow(max(c, 0.), vec3(1./2.2)); c += (h(gl_FragCoord.xy) - .5)*.022; gl_FragColor = vec4(c, 1.); }`,
    { a: { value: sum.texture }, b1: { value: levels[0][0].texture }, b2: { value: levels[1][0].texture }, ex: { value: 1 }, flash: { value: 0 }, fc: { value: new THREE.Color(1, 1, 1) }, seed: { value: 0 }, vig: { value: .12 } });
  const pass = (m, target) => { quad.material = m; renderer.setRenderTarget(target); renderer.render(qs, cam); };
  const R = new THREE.Vector3(), U = new THREE.Vector3(), F = new THREE.Vector3(), P = new THREE.Vector3(), Q = new THREE.Vector3();
  // update(t) phải đặt cảnh và trả { p, l, fov, focus, ap, yaw, tilt, ex, flash, fc }
  return function shoot(t, update, N, shutter) {
    renderer.autoClear = false; renderer.setRenderTarget(sum); renderer.setClearColor(0, 1); renderer.clear();
    let v;
    for (let i = 0; i < N; i++) {
      v = update(t + ((i + .5) / N - .5) * shutter); globalThis.__con = i; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = i % 4 === 0; // bóng đổ và gương chỉ vẽ lại 2 lần mỗi khung
      camera.fov = v.fov; camera.position.copy(v.p); camera.up.set(0, 1, 0); camera.lookAt(v.l);
      if (v.yaw) camera.rotateOnWorldAxis(camera.up, v.yaw); if (v.tilt) camera.rotateX(v.tilt);
      camera.updateMatrixWorld(); camera.matrixWorld.extractBasis(R, U, F); P.copy(camera.position);
      const fd = v.focus ?? v.p.distanceTo(v.l), a = i * 2.39996, r = Math.sqrt((i + .5) / N) * v.ap, j = i * .754877 % 1 - .5, k = i * .56984 % 1 - .5;
      // dời ống kính trên đĩa khẩu độ rồi xô khung nhìn để mặt phẳng nét đứng yên
      const dx = Math.cos(a) * r, dy = Math.sin(a) * r; camera.position.copy(P).addScaledVector(R, dx).addScaledVector(U, dy); camera.updateMatrixWorld();
      camera.updateProjectionMatrix(); const m = camera.projectionMatrix.elements; m[8] += dx * m[0] / -fd + j * 2 / W; m[9] += -(v.up || 0) + dy * m[5] / -fd + k * 2 / H; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
      renderer.setRenderTarget(one); renderer.clear(); renderer.render(scene, camera);
      add.uniforms.w.value = 1 / N; pass(add, sum);
    }
    pick.uniforms.a.value = sum.texture; pass(pick, levels[0][0]);
    levels.forEach(([x, y], i) => { if (i) { blur.uniforms.a.value = levels[0][0].texture; blur.uniforms.d.value.set(0, 0); pass(blur, x); }
      for (let n = 0; n < 2; n++) { blur.uniforms.a.value = x.texture; blur.uniforms.d.value.set((1 + n * .6) / x.width, 0); pass(blur, y); blur.uniforms.a.value = y.texture; blur.uniforms.d.value.set(0, (1 + n * .6) / x.height); pass(blur, x); } });
    const z = last.uniforms; z.ex.value = v.ex ?? 1; z.flash.value = v.flash ?? 0; z.fc.value.set(...(v.fc ?? [1, 1, 1])); z.seed.value = (t * 60 % 97) | 0; pass(last, null);
    return v;
  };
}
