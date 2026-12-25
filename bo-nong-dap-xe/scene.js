// Every frame is a pure function of time: draw(t) can be called in any order.
const DURATION = 16.5, GROUND = 880, S = 1.35, R = 62;
const g = document.getElementById('c').getContext('2d');
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const pulse = (a, b, c, d, t) => ss(a, b, t) * (1 - ss(c, d, t));

// ---------- timing ----------
const T = { bell: 6.35, ramp: 8.6, leap: 9.35, catch: 10.35, gulp: 12.35, exit: 13.3 };
const STEP = 1 / 240, dist = [0];
// Speed over the ground; it dips in mid-air for a slow-motion beat.
const speed = t => 430 + 170 * pulse(7.6, 8.5, 11.3, 12.4, t) - 210 * pulse(9.2, 9.9, 10.4, 11, t) + 130 * ss(13.3, 14.5, t);
for (let i = 1; i <= DURATION / STEP + 2; i++) dist.push(dist[i - 1] + speed(i * STEP) * STEP);
const travel = t => { const f = clamp(t, 0, DURATION) / STEP, i = Math.floor(f); return lerp(dist[i], dist[i + 1], f - i); };
const cam0 = 760; // resting x of the bike on screen
const birdX = t => lerp(-420, cam0, 1 - Math.pow(1 - clamp(t / 2.6), 2.2)) + 1750 * Math.pow(clamp((t - T.exit) / 2.1), 2);
const scroll = t => travel(t) - (birdX(t) - cam0);

// Both wheels follow the same path: ramp, then a ballistic arc.
const RAMP_L = 330, RAMP_H = 100, SLOPE = 2 * RAMP_H / RAMP_L, AIR = 930;
const rampX = travel(T.ramp) + cam0 + 118 * S;
const grav = (RAMP_H + SLOPE * AIR) / (AIR * AIR);
function height(x) {
  const u = x - rampX;
  if (u < 0) return 0;
  if (u < RAMP_L) return RAMP_H * (u / RAMP_L) ** 2;
  const w = u - RAMP_L;
  return w < AIR ? RAMP_H + SLOPE * w - grav * w * w : 0;
}
let landT = T.ramp;
while (travel(landT) + cam0 - 108 * S < rampX + RAMP_L + AIR) landT += STEP;

function pose(t) {
  const x = birdX(t), wx = travel(t) + cam0;
  const hr = height(wx - 108 * S), hf = height(wx + 118 * S);
  const a = Math.atan2(hr - hf, 226 * S);
  const k = t - landT;
  const squash = k > 0 ? Math.exp(-5 * k) * Math.sin(k * 17) * 20 : 0;
  return { x, y: GROUND - (hr * 118 + hf * 108) / 226, a, squash, air: pulse(9.05, 9.5, landT - .35, landT + .05, t) };
}

function camera(t) {
  const feet = pulse(2.5, 3.5, 4.7, 5.6, t), face = pulse(4.7, 5.6, 7.1, 8.1, t);
  const jump = pulse(8.6, 9.4, 11, 12, t);
  return { z: 1 + 1.25 * feet + 1.15 * face + .06 * jump, x: 960 - 190 * feet - 80 * face, y: 540 + 215 * feet - 80 * face - 25 * jump };
}

// ---------- helpers ----------
function layer(c, k, fn) {
  const z = 1 + (c.z - 1) * k;
  g.save(); g.translate(960, 540); g.scale(z, z);
  g.translate(-lerp(960, c.x, k), -lerp(540, c.y, k)); fn(); g.restore();
}
const ell = (x, y, a, b, r = 0) => { g.beginPath(); g.ellipse(x, y, a, b, r, 0, TAU); g.fill(); };
const line = (pts, w, col) => { g.lineWidth = w; g.strokeStyle = col; g.lineCap = g.lineJoin = 'round'; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
const grad = (y0, y1, ...cs) => { const q = g.createLinearGradient(0, y0, 0, y1); cs.forEach((c, i) => q.addColorStop(Array.isArray(c) ? c[0] : i / (cs.length - 1), Array.isArray(c) ? c[1] : c)); return q; };
function tile(sc, f, gap, fn) { // repeated scenery with parallax factor f
  const o = sc * f; for (let i = Math.floor((o - 700) / gap); i < (o + 2700) / gap; i++) fn(i * gap - o + hash(i) * gap * .4, i);
}

// ---------- scenery ----------
const HORIZON = 600;
function background(t, c, sc) {
  g.fillStyle = grad(0, HORIZON, '#3d3f86', '#9b5f9c', '#f08b7c', '#ffd08a'); g.fillRect(0, 0, 1920, 1080);
  layer(c, .12, () => {
    const q = g.createRadialGradient(1330, 500, 60, 1330, 500, 620);
    q.addColorStop(0, 'rgba(255,240,190,.9)'); q.addColorStop(.25, 'rgba(255,205,130,.45)'); q.addColorStop(1, 'rgba(255,180,120,0)');
    g.fillStyle = q; g.fillRect(-200, -200, 2400, 1300);
    g.fillStyle = '#fff3cf'; ell(1330, 500, 92, 92);
    tile(sc + t * 60, .03, 520, (x, i) => {
      const y = 110 + hash(i + 5) * 270, s = .7 + hash(i + 9) * .8;
      g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = 'rgba(255,214,200,.55)';
      g.beginPath(); g.moveTo(-130, 20); g.bezierCurveTo(-140, -14, -80, -20, -66, -14); g.bezierCurveTo(-50, -60, 20, -62, 38, -24); g.bezierCurveTo(70, -44, 104, -20, 100, -4); g.bezierCurveTo(140, -8, 146, 20, 130, 20); g.fill(); g.restore();
    });
    for (let i = 0; i < 5; i++) { // gulls
      const x = 1750 - ((t * 26 + i * 47) % 2100), y = 210 + i * 21 + Math.sin(t + i) * 9, f = Math.sin(t * 7 + i * 2) * 7;
      g.lineWidth = 3.5; g.strokeStyle = '#5b4175'; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 18, y - f); g.quadraticCurveTo(x - 7, y - 7, x, y); g.quadraticCurveTo(x + 7, y - 7, x + 18, y - f); g.stroke();
    }
  });
  layer(c, .2, () => {
    tile(sc, .05, 900, (x, i) => { g.fillStyle = i % 2 ? '#8a5c94' : '#a4678f'; const h = 60 + hash(i) * 90;
      g.beginPath(); g.moveTo(x - 330, HORIZON + 2); g.bezierCurveTo(x - 180, HORIZON - h * .4, x - 110, HORIZON - h, x, HORIZON - h); g.bezierCurveTo(x + 100, HORIZON - h, x + 170, HORIZON - h * .3, x + 320, HORIZON + 2); g.fill(); });
    g.fillStyle = grad(HORIZON, 800, '#f2a07f', '#7c6ba6', '#3c5f98'); g.fillRect(-400, HORIZON, 2800, 500);
    for (let i = 0; i < 26; i++) { // sun on the water
      const y = HORIZON + 5 + i * 7, w = (40 + i * 6) * (.6 + .4 * Math.sin(t * 2.4 + i * 1.9));
      g.fillStyle = `rgba(255,236,180,${.85 - i * .028})`; g.beginPath(); g.roundRect(1330 - w + Math.sin(t * 1.3 + i) * 13, y, w * 2, 3.6, 2); g.fill();
    }
    tile(sc, .09, 150, (x, i) => { g.fillStyle = 'rgba(255,225,215,.4)'; const y = HORIZON + 18 + hash(i + 3) * 165; g.beginPath(); g.roundRect(x + Math.sin(t + i) * 12, y, 34 + hash(i) * 60, 3, 2); g.fill(); });
    tile(sc, .07, 1500, (x, i) => { // sailboats
      const y = HORIZON + 34 + Math.sin(t * 1.5 + i) * 3; g.fillStyle = '#fff0de'; g.beginPath(); g.moveTo(x, y - 92); g.lineTo(x + 46, y - 14); g.lineTo(x, y - 14); g.fill();
      g.fillStyle = '#f3b6a0'; g.beginPath(); g.moveTo(x - 6, y - 78); g.lineTo(x - 34, y - 14); g.lineTo(x - 6, y - 14); g.fill();
      g.fillStyle = '#5b3a63'; g.beginPath(); g.moveTo(x - 44, y - 8); g.lineTo(x + 56, y - 8); g.quadraticCurveTo(x + 40, y + 12, x + 20, y + 12); g.lineTo(x - 26, y + 12); g.fill(); });
  });
}
function palm(x, y, s, t, i) {
  g.save(); g.translate(x, y); g.scale(s, s);
  const sw = Math.sin(t * 1.3 + i) * 8, tx = 46 + sw, ty = -390;
  g.fillStyle = '#6d4560'; g.beginPath(); g.moveTo(-15, 0); g.quadraticCurveTo(-14, -210, tx - 7, ty); g.lineTo(tx + 8, ty); g.quadraticCurveTo(16, -200, 17, 0); g.fill();
  for (let k = 0; k < 9; k++) {
    const a = -Math.PI * (k / 8) * 1.24 + .38 + Math.sin(t * 1.7 + k + i) * .04, L = 165, ex = tx + Math.cos(a) * L, ey = ty + Math.sin(a) * L * .62 + 52, mx = tx + Math.cos(a) * L * .55, my = ty + Math.sin(a) * L * .8 - 24;
    g.fillStyle = k % 2 ? '#2f6b6a' : '#3f7f70'; g.beginPath(); g.moveTo(tx, ty); g.quadraticCurveTo(mx, my - 14, ex, ey); g.quadraticCurveTo(mx, my + 24, tx, ty); g.fill();
  }
  g.fillStyle = '#8a4f4a'; ell(tx - 9, ty + 9, 11, 11); ell(tx + 10, ty + 11, 11, 11); g.restore();
}
function midground(t, sc) {
  g.fillStyle = grad(740, 830, '#f3c79a', '#dba383'); g.beginPath(); g.moveTo(-400, 1000);
  for (let x = -400; x <= 2400; x += 40) g.lineTo(x, 752 + Math.sin((x + sc * .55) * .004) * 11); g.lineTo(2400, 1000); g.fill();
  tile(sc, .55, 760, (x, i) => palm(x, 790, .92 + hash(i) * .35, t, i));
  tile(sc, .55, 1130, (x, i) => { // parasols
    x += 380; const col = ['#e8505b', '#2a9d8f', '#f4a63a'][((i % 3) + 3) % 3]; line([[x, 800], [x, 690]], 6, '#fff0de');
    for (let k = 0; k < 4; k++) { g.fillStyle = k % 2 ? '#fff0de' : col; g.beginPath(); g.moveTo(x, 668); g.quadraticCurveTo(x - 80 + k * 38, 676, x - 84 + k * 42, 716); g.lineTo(x - 42 + k * 42, 716); g.quadraticCurveTo(x - 40 + k * 38, 676, x, 668); g.fill(); } });
}
function road(t, sc) {
  g.fillStyle = '#efd9c4'; g.fillRect(-400, 812, 2800, 24);
  g.fillStyle = '#b98f8e'; g.fillRect(-400, 834, 2800, 10);
  g.fillStyle = grad(844, 1080, '#6d6288', '#4b4470'); g.fillRect(-400, 844, 2800, 600);
  for (let i = Math.floor((sc - 500) / 230); i < (sc + 2500) / 230; i++) { const x = i * 230 - sc; g.fillStyle = '#f7dfae'; g.beginPath(); g.moveTo(x, 962); g.lineTo(x + 116, 962); g.lineTo(x + 108, 975); g.lineTo(x - 10, 975); g.fill(); }
  for (let i = Math.floor((sc - 500) / 90); i < (sc + 2500) / 90; i++) { g.fillStyle = 'rgba(255,255,255,.09)'; ell(i * 90 - sc + hash(i) * 60, 860 + hash(i + 2) * 190, 7, 2); }
  // wooden ramp
  const x = rampX - sc;
  if (x > -900 && x < 2600) {
    g.fillStyle = 'rgba(40,25,70,.3)'; ell(x + 175, GROUND + 10, 200, 13);
    const top = u => GROUND - RAMP_H * (u / RAMP_L) ** 2;
    g.fillStyle = '#a4623f'; g.beginPath(); g.moveTo(x, GROUND + 8); for (let u = 0; u <= RAMP_L; u += 15) g.lineTo(x + u, top(u) + 4); g.lineTo(x + RAMP_L, GROUND + 8); g.fill();
    for (const u of [130, 225, 316]) line([[x + u, top(u) + 8], [x + u, GROUND + 6]], 8, '#7d4636');
    const pts = []; for (let u = 0; u <= RAMP_L; u += 15) pts.push([x + u, top(u) + 5]); line(pts, 11, '#f0b06a');
  }
}
function foreground(t, sc) {
  tile(sc, 1.5, 620, (x, i) => { for (let k = 0; k < 9; k++) {
    const bx = x + k * 13, h = 70 + hash(i * 9 + k) * 75, lean = Math.sin(t * 2.2 + k + i) * 9 + (k - 4) * 6 - 10;
    g.fillStyle = k % 2 ? '#25485f' : '#2f5b69'; g.beginPath(); g.moveTo(bx - 8, 1130); g.quadraticCurveTo(bx, 1090 - h * .4, bx + lean, 1095 - h); g.quadraticCurveTo(bx + 9, 1090 - h * .3, bx + 9, 1130); g.fill();
    if (k % 4 === 1) { const fx = bx + lean, fy = 1092 - h; g.fillStyle = i % 2 ? '#ff8f8f' : '#ffd166'; for (let p = 0; p < 5; p++) ell(fx + Math.cos(p * TAU / 5) * 9, fy + Math.sin(p * TAU / 5) * 9, 7, 7); g.fillStyle = '#fff3d6'; ell(fx, fy, 6, 6); }
  } });
}

// ---------- bike ----------
const BB = [-8, -66], REAR = [-108, -62], FRONT = [118, -62], SEAT = [-50, -158], HT = [72, -168], HB = [85, -138], GRIP = [54, -200];
function wheel([x, y], a) {
  g.save(); g.translate(x, y);
  g.lineWidth = 9; g.strokeStyle = '#2f2947'; g.beginPath(); g.arc(0, 0, R - 4.5, 0, TAU); g.stroke();
  g.lineWidth = 3; g.strokeStyle = '#f6e6d2'; g.beginPath(); g.arc(0, 0, R - 11, 0, TAU); g.stroke();
  g.rotate(a); for (let i = 0; i < 12; i++) { const q = i * TAU / 12; line([[Math.cos(q + .5) * 6, Math.sin(q + .5) * 6], [Math.cos(q) * (R - 11), Math.sin(q) * (R - 11)]], 1.4, 'rgba(255,245,230,.85)'); }
  g.fillStyle = '#ff9f5a'; g.beginPath(); g.roundRect(24, -4, 15, 8, 3); g.fill();
  g.fillStyle = '#d9cfe0'; ell(0, 0, 8, 8); g.restore();
}
const pedal = (a) => [BB[0] + Math.cos(a) * 27, BB[1] + Math.sin(a) * 27];
function crank(a, col) { const p = pedal(a); line([BB, p], 7, col); line([[p[0] - 13, p[1]], [p[0] + 13, p[1]]], 7, '#2f2947'); }
function bike(wa, ca, t) {
  wheel(REAR, wa); wheel(FRONT, wa);
  const F = '#1fa39a', D = '#147a78';
  line([REAR, BB], 7, D); line([REAR, SEAT], 6, D); line([SEAT, BB], 10, F); line([BB, HB], 10, F); line([[-47, -150], [74, -160]], 9, F);
  line([HB, FRONT], 8, '#f6e6d2'); line([[66, -182], HB], 12, D);
  line([[66, -182], [62, -196], [74, -205], [70, -209], GRIP], 6, '#d9cfe0'); line([[62, -204], GRIP], 10, '#7d4636');
  line([SEAT, [-54, -172]], 6, '#d9cfe0'); g.fillStyle = '#7d4636'; g.beginPath(); g.moveTo(-90, -181); g.quadraticCurveTo(-60, -186, -22, -178); g.quadraticCurveTo(-28, -168, -56, -169); g.quadraticCurveTo(-88, -160, -90, -181); g.fill();
  // mudguards
  g.lineWidth = 5; g.strokeStyle = F; g.beginPath(); g.arc(...REAR, R + 5, Math.PI * 1.02, Math.PI * 1.72); g.stroke(); g.beginPath(); g.arc(...FRONT, R + 5, Math.PI * 1.2, Math.PI * 1.85); g.stroke();
  // chain and chainring
  line([[REAR[0], REAR[1] - 8], [BB[0], BB[1] - 17]], 2.5, '#2f2947'); line([[REAR[0], REAR[1] + 8], [BB[0], BB[1] + 17]], 2.5, '#2f2947');
  g.lineWidth = 5; g.strokeStyle = '#e8b04b'; g.beginPath(); g.arc(...BB, 16, 0, TAU); g.stroke();
  for (let i = 0; i < 5; i++) line([BB, [BB[0] + Math.cos(ca + i * TAU / 5) * 15, BB[1] + Math.sin(ca + i * TAU / 5) * 15]], 3, '#e8b04b');
  // basket with flowers
  g.save(); g.translate(119, -160);
  for (let i = 0; i < 5; i++) { const x = -22 + i * 11, y = -33 - (i % 2) * 11 + Math.sin(t * 9 + i) * 1.5; line([[x, 0], [x, y]], 3, '#3f7f70'); g.fillStyle = ['#ffd166', '#ff8f8f', '#fff3d6'][i % 3]; for (let p = 0; p < 5; p++) ell(x + Math.cos(p * TAU / 5) * 6, y + Math.sin(p * TAU / 5) * 6, 5, 5); g.fillStyle = '#c8553d'; ell(x, y, 4, 4); }
  g.fillStyle = '#d99a5b'; g.beginPath(); g.moveTo(-34, -22); g.lineTo(34, -22); g.lineTo(26, 24); g.lineTo(-26, 24); g.fill();
  for (let i = 0; i < 4; i++) line([[-32 + i * 2, -12 + i * 10], [32 - i * 2, -12 + i * 10]], 2, '#a4623f'); for (let i = -2; i < 3; i++) line([[i * 12.5, -20], [i * 10, 23]], 2, '#a4623f');
  line([[-35, -22], [35, -22]], 6, '#a4623f'); g.restore();
  // bell
  const ring = t > T.bell && t < T.bell + .7 ? Math.sin((t - T.bell) * 90) * 1.6 : 0;
  g.fillStyle = '#ffd166'; g.beginPath(); g.arc(79 + ring, -211, 9, Math.PI, 0); g.fill(); g.fillRect(69 + ring, -211, 20, 3);
}

// ---------- pelican ----------
const WHITE = '#fff8ee', SHADE = '#dccbe0', ORANGE = '#f58a3c', ORANGE_D = '#d76a35';
function leg(ca, bob, near) {
  const p = pedal(ca), hip = [near ? -28 : -20, -194 + bob], ank = [p[0] - 7, p[1] - 11];
  const A = 78, B = 84, dx = ank[0] - hip[0], dy = ank[1] - hip[1], d = Math.min(Math.hypot(dx, dy), A + B - .5);
  const a = Math.atan2(dy, dx) - Math.acos(clamp((A * A + d * d - B * B) / (2 * A * d), -1, 1));
  const knee = [hip[0] + Math.cos(a) * A, hip[1] + Math.sin(a) * A];
  const c = near ? ORANGE : ORANGE_D;
  line([knee, ank], 10, c); line([hip, knee], 11, c);
  // feathered thigh
  const m = [lerp(hip[0], knee[0], .62), lerp(hip[1], knee[1], .62)], n = [-Math.sin(a), Math.cos(a)];
  g.fillStyle = near ? '#f7ebee' : '#c9b6d2'; g.beginPath(); g.moveTo(hip[0] - n[0] * 27, hip[1] - n[1] * 27); g.quadraticCurveTo(m[0] - n[0] * 20, m[1] - n[1] * 20, m[0] - n[0] * 7, m[1] - n[1] * 7); g.lineTo(m[0] + n[0] * 8, m[1] + n[1] * 8); g.quadraticCurveTo(m[0] + n[0] * 20 - 8, m[1] + n[1] * 20, hip[0] + n[0] * 26, hip[1] + n[1] * 26); g.fill();
  g.fillStyle = c; ell(...knee, 7.5, 7.5);
  // webbed foot
  g.save(); g.translate(...ank); g.rotate(.12 + Math.sin(ca) * .16); g.beginPath(); g.moveTo(-9, -5); g.quadraticCurveTo(14, -6, 41, 5); g.quadraticCurveTo(36, 9, 30, 7); g.quadraticCurveTo(24, 12, 17, 8); g.quadraticCurveTo(8, 12, -11, 7); g.closePath(); g.fill();
  line([[0, 0], [31, 5]], 2, near ? ORANGE_D : '#b95430'); g.restore();
}
function wing(sx, sy, ang, L, W, col, tipCol) {
  g.save(); g.translate(sx, sy); g.rotate(ang);
  const n = 7;
  for (let i = 0; i < n; i++) { // flight feathers, from the tip inwards
    const k = i / (n - 1), x = L * (1 - k * .82), q = lerp(.12, 1.25, k), l = W * lerp(.75, 1, Math.sin(k * 3.1));
    g.save(); g.translate(x - 10, 2); g.rotate(q); g.fillStyle = k < .62 ? tipCol : col; g.beginPath(); g.ellipse(l * .5, 0, l * .58, W * .17, 0, 0, TAU); g.fill(); g.restore();
  }
  g.fillStyle = col; g.beginPath(); g.moveTo(-20, 4); g.bezierCurveTo(-12, -W * .52, L * .55, -W * .42, L + 5, -5); g.quadraticCurveTo(L + 10, 6, L - 6, 10); g.bezierCurveTo(L * .7, W * .42, L * .1, W * .72, -20, 4); g.fill();
  g.lineWidth = 2.5; g.strokeStyle = 'rgba(150,120,170,.45)'; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(L * (.22 + i * .23), W * .04, W * .2, .35, 2.3); g.stroke(); }
  g.restore();
}
function headState(t) {
  const open = pulse(9.75, 10.15, T.catch - .02, T.catch + .1, t);
  const gulp = pulse(12.0, 12.35, 12.6, 13.0, t);
  return {
    open: open * .62 + .05 * pulse(5.9, 6.1, 6.9, 7.1, t),
    tilt: .1 - open * .42 - gulp * .5 + Math.sin(t * 5) * .018,
    full: pulse(T.catch, T.catch + .12, 12.3, 12.6, t), gulp,
    look: pulse(5.8, 6.0, 7.0, 7.2, t),
    joy: Math.max(pulse(6.4, 6.55, 6.95, 7.1, t), pulse(12.7, 12.9, 15.5, 16, t)),
    wow: pulse(9.4, 9.7, 10.4, 10.7, t),
    blink: [1.7, 5.95, 7.7, 11.6].some(b => Math.abs(t - b) < .07) ? 1 : 0,
  };
}
const HEAD = [50, -362];
function pelican(t, ca, p, h) {
  const bob = Math.sin(ca * 2) * 2.4 + p.squash, up = p.air;
  const flap = Math.sin((t - 9.2) * 15) * .5;
  const hx = HEAD[0] + Math.sin(ca * 2 + .6) * 2.5, hy = HEAD[1] + bob * 1.35 + up * -8;
  return {
    head: [hx, hy],
    back() {
      const a = lerp(Math.atan2(-200 + 236, 54 + 4), -1.8 + flap * .8, up);
      wing(0, -238 + bob, a, lerp(70, 135, up), lerp(34, 74, up), '#cdbbd6', '#4a3f63');
      leg(ca + Math.PI, bob, false); crank(ca + Math.PI, '#8f86a3');
    },
    front() {
      // tail
      g.save(); g.translate(-98, -206 + bob); g.rotate(-.1 + Math.sin(t * 6) * .05);
      for (let i = 0; i < 4; i++) { g.save(); g.rotate(-.28 + i * .17); g.fillStyle = i % 2 ? '#eadbe6' : WHITE; ell(-25, 0, 36, 9); g.restore(); } g.restore();
      // body
      g.save(); g.translate(0, bob); const body = new Path2D('M-112 -205C-104 -246 -52 -282 6 -280C44 -278 62 -250 50 -218C36 -180 -8 -166 -52 -170C-86 -174 -108 -186 -112 -205Z');
      g.fillStyle = WHITE; g.fill(body); g.clip(body); g.fillStyle = SHADE; ell(-42, -150, 112, 44, -.18); g.fillStyle = 'rgba(255,200,140,.35)'; ell(52, -246, 24, 50, -.2); g.restore();
      // neck: tapered S-curve
      const P = [[18, -242 + bob], [92, -268 + bob], [4, -318 + bob], [hx - 1, hy + 2]], L = [], Rr = [];
      for (let i = 0; i <= 24; i++) {
        const k = i / 24, m = 1 - k, q = d => m * m * m * P[0][d] + 3 * m * m * k * P[1][d] + 3 * m * k * k * P[2][d] + k * k * k * P[3][d];
        const e = d => 3 * m * m * (P[1][d] - P[0][d]) + 6 * m * k * (P[2][d] - P[1][d]) + 3 * k * k * (P[3][d] - P[2][d]);
        const lump = h.gulp ? 9 * Math.exp(-(((k - lerp(1.1, -.1, clamp((t - 12.3) / .7))) / .13) ** 2)) : 0;
        const w = lerp(36, 17, Math.pow(k, .7)) + lump, dl = Math.hypot(e(0), e(1)), nx = -e(1) / dl, ny = e(0) / dl;
        L.push([q(0) + nx * w, q(1) + ny * w]); Rr.push([q(0) - nx * w, q(1) - ny * w]);
      }
      g.fillStyle = WHITE; g.beginPath(); [...L, ...Rr.reverse()].forEach((v, i) => i ? g.lineTo(...v) : g.moveTo(...v)); g.fill();
      scarf(t, bob); this.drawHead();
      crank(ca, '#d9cfe0'); leg(ca, bob, true);
      const S0 = [-28, -240 + bob], a = lerp(Math.atan2(GRIP[1] - S0[1], GRIP[0] - S0[0]), -2.15 + flap, up);
      wing(...S0, a, lerp(Math.hypot(GRIP[0] - S0[0], GRIP[1] - S0[1]), 160, up), lerp(50, 92, up), '#fffdf8', '#4a3f63');
    },
    drawHead() {
      g.save(); g.translate(hx, hy); g.rotate(h.tilt);
      // crest
      for (let i = 0; i < 4; i++) { g.save(); g.translate(-16, -9 + i * 5); g.rotate(.5 - i * .28 + Math.sin(t * 9 + i) * .08); g.fillStyle = i % 2 ? '#f4e4d8' : WHITE; ell(-15, 0, 21, 4.5); g.restore(); }
      // lower jaw and pouch
      const sag = 24 + h.full * 34 + h.open * 28 + Math.sin(t * 8) * 2, wob = h.full * Math.sin(t * 19) * 7;
      g.save(); g.translate(14, 6); g.rotate(h.open);
      g.fillStyle = grad(0, 60, '#ffb347', '#f0803c'); g.beginPath(); g.moveTo(-14, 2); g.bezierCurveTo(-6, sag * 1.25 + wob, 62, sag * 1.5 - wob, 148, 3); g.lineTo(148, -1); g.lineTo(-8, -5); g.fill();
      if (h.full > .3) { g.globalAlpha = .3 * h.full; g.save(); g.translate(48, 24 + wob * .5); g.rotate(Math.sin(t * 19) * .25); fishShape('#8a3b2a', '#8a3b2a', .52); g.restore(); g.globalAlpha = 1; }
      g.lineWidth = 2; g.strokeStyle = 'rgba(200,90,45,.45)'; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(14 + i * 6, 6 + sag * .25 * (i + 1)); g.quadraticCurveTo(55, 9 + sag * .32 * (i + 1), 108 - i * 14, 7 + i * 4); g.stroke(); }
      line([[2, 1], [148, 1]], 5, '#e2703a'); g.restore();
      // skull
      g.fillStyle = WHITE; ell(0, 0, 27, 24);
      // upper mandible with hooked tip
      g.fillStyle = grad(-10, 8, '#ffd27a', '#f7a045'); g.beginPath(); g.moveTo(12, -11); g.quadraticCurveTo(60, -7, 158, -1); g.quadraticCurveTo(172, 1, 167, 13); g.quadraticCurveTo(160, 8, 152, 6); g.lineTo(12, 7); g.quadraticCurveTo(5, -2, 12, -11); g.fill();
      g.fillStyle = '#e2603a'; g.beginPath(); g.moveTo(154, -2); g.quadraticCurveTo(173, 0, 167, 14); g.quadraticCurveTo(161, 7, 153, 6); g.fill();
      // face patch, eye, cheek
      g.fillStyle = '#ffc98f'; ell(8, -4, 15, 13);
      if (h.joy > .5 || h.blink) { g.lineWidth = 3.6; g.strokeStyle = '#2f2947'; g.lineCap = 'round'; g.beginPath(); if (h.joy > .5) g.arc(7, -2, 7, Math.PI * 1.1, Math.PI * 1.9); else g.arc(7, -8, 7, .2, Math.PI - .2); g.stroke(); }
      else { const e = 1 + h.wow * .3; g.fillStyle = '#fff'; ell(7, -5, 9.5 * e, 10 * e); g.fillStyle = '#2f2947'; ell(lerp(10, 6.5, h.look), -5 - h.wow * 2, 5.8, 6.4); g.fillStyle = '#fff'; ell(lerp(12, 8.5, h.look), -8 - h.wow * 2, 2.1, 2.1); }
      g.fillStyle = 'rgba(255,110,100,.4)'; ell(-2, 11, 7, 4.5); g.restore();
    }
  };
}
function scarf(t, bob) {
  const x = 40, y = -296 + bob;
  for (const [o, c, L] of [[1.3, '#b93347', 118], [0, '#e8505b', 140]]) {
    const up = [], dn = []; for (let i = 0; i <= 16; i++) { const k = i / 16, px = x - 18 - k * L, py = y + 6 + o * 5 + Math.sin(k * 6 - t * 11 + o) * 13 * k - k * 10, w = lerp(7, 13, k); up.push([px, py - w]); dn.push([px, py + w]); }
    g.fillStyle = c; g.beginPath(); [...up, ...dn.reverse()].forEach((v, i) => i ? g.lineTo(...v) : g.moveTo(...v)); g.fill();
  }
  g.save(); g.translate(x + 1, y); g.rotate(.1); g.fillStyle = '#e8505b'; g.beginPath(); g.roundRect(-29, -12, 57, 25, 12); g.fill(); g.fillStyle = '#ff7b7b'; g.beginPath(); g.roundRect(-24, -8, 46, 6, 3); g.fill(); g.restore();
}
function fishShape(a, b, s) {
  g.save(); g.scale(s, s); g.fillStyle = b; g.beginPath(); g.moveTo(-34, 0); g.lineTo(-66, -23); g.quadraticCurveTo(-55, 0, -66, 23); g.fill(); g.beginPath(); g.moveTo(-10, -18); g.quadraticCurveTo(4, -38, 20, -15); g.fill();
  g.fillStyle = a; g.beginPath(); g.moveTo(-42, 0); g.quadraticCurveTo(0, -40, 48, 0); g.quadraticCurveTo(0, 38, -42, 0); g.fill(); g.restore();
}

// Bike-local point to screen coordinates.
function toScreen(p, x, y) { const c = Math.cos(p.a), s = Math.sin(p.a); return [p.x + (x * c - y * s) * S, p.y + (x * s + y * c) * S]; }

function fish(t, p, head, h) {
  const k = (t - T.leap) / (T.catch - T.leap), sx = 1500, sy = 742;
  if (k > 0 && k < 1.5) for (let i = 0; i < 16; i++) { // splash
    const q = (t - T.leap) * 1.5, vx = (hash(i) - .5) * 230, vy = -150 - hash(i + 40) * 270; if (q > 1) break;
    g.fillStyle = `rgba(235,245,255,${.95 * (1 - q)})`; ell(sx + vx * q, sy + vy * q + 420 * q * q, 8 * (1 - q * .5), 9 * (1 - q * .5));
  }
  if (k <= 0 || k >= 1) return;
  const a = h.tilt + h.open * .5, m = toScreen(p, head[0] + Math.cos(a) * 58, head[1] + Math.sin(a) * 58 + 6);
  // Bezier whose last stretch runs straight down the open bill.
  const c1 = [sx - 60, -120], c2 = [m[0] + Math.cos(a) * 420, m[1] + Math.sin(a) * 420];
  const at = q => [0, 1].map(d => (1 - q) ** 3 * [sx, sy][d] + 3 * (1 - q) ** 2 * q * c1[d] + 3 * (1 - q) * q * q * c2[d] + q ** 3 * m[d]);
  const A = at(k), B = at(k + .01), s = lerp(.7, 1.05, k) * (1 - .35 * ss(.88, 1, k));
  g.save(); g.translate(...A); g.rotate(Math.atan2(B[1] - A[1], B[0] - A[0]) + Math.sin(t * 28) * .16);
  g.scale(1, -1); fishShape('#7fd1e0', '#3b8fb5', s); g.fillStyle = 'rgba(255,255,255,.6)'; ell(2, 7 * s, 26 * s, 5 * s); g.fillStyle = '#fff'; ell(29 * s, -5 * s, 6 * s, 6 * s); g.fillStyle = '#2f2947'; ell(30 * s, -5 * s, 3.4 * s, 3.4 * s); g.restore();
}

function effects(t, p) {
  // dust on landing
  const k = (t - landT) / .7; if (k > 0 && k < 1) for (let i = 0; i < 14; i++) { const d = i % 2 ? 1 : -1; g.fillStyle = `rgba(255,226,196,${.6 * (1 - k)})`; const q = 1 - (1 - k) ** 2; ell(p.x - 60 + d * (50 + hash(i) * 190) * q - 160 * k, GROUND - hash(i + 7) * 55 * q, 12 + 24 * q * hash(i + 3), 10 + 18 * q * hash(i + 3)); }
  // bell rings
  const b = (t - T.bell) / .7; if (b > 0 && b < 1) { const [x, y] = toScreen(p, 79, -214); g.lineCap = 'round'; for (let i = 0; i < 6; i++) { const a = -Math.PI * (.08 + i * .168), r = 22 + 26 * b; line([[x + Math.cos(a) * r, y + Math.sin(a) * r], [x + Math.cos(a) * (r + 13 * (1 - b)), y + Math.sin(a) * (r + 13 * (1 - b))]], 5 * (1 - b) + .5, '#ffe9a8'); } }
  // little hearts after the snack
  for (let i = 0; i < 4; i++) { const q = (t - 12.75 - i * .17) / 1.1; if (q <= 0 || q >= 1) continue; const [x, y] = toScreen(p, 45, -400); g.save(); g.translate(x - 25 + i * 22 - q * 70 + Math.sin(q * 7 + i) * 10, y - q * 100); const s = (.7 + hash(i) * .5) * Math.min(1, q * 6); g.scale(s, s); g.globalAlpha = 1 - q * q; g.fillStyle = '#e8304f'; g.strokeStyle = '#fff3e6'; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); g.moveTo(0, 20); g.bezierCurveTo(-37, -7, -17, -31, 0, -13); g.bezierCurveTo(17, -31, 37, -7, 0, 20); g.stroke(); g.fill(); g.restore(); }
  // a feather is left behind
  const f = t - 14.35; if (f > 0) { const y = Math.min(420 + f * 165, 835), sw = y < 835 ? Math.sin(f * 3.6) : .3; g.save(); g.translate(1130 + sw * 75, y); g.rotate(.4 + sw * .55); g.globalAlpha = ss(0, .25, f); g.fillStyle = WHITE; g.beginPath(); g.moveTo(-44, 0); g.quadraticCurveTo(-5, -23, 42, 0); g.quadraticCurveTo(-5, 17, -44, 0); g.fill(); line([[-58, 1], [34, 0]], 2.5, '#c9b6d2'); g.restore(); }
}

function draw(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  const c = camera(t), sc = scroll(t), p = pose(t), h = headState(t), D = travel(t);
  const wa = D / (R * S), ca = wa * .62, bird = pelican(t, ca, p, h);
  background(t, c, sc);
  layer(c, .55, () => midground(t, sc));
  layer(c, 1, () => {
    road(t, sc);
    const lift = clamp((GROUND - p.y) / 260); g.fillStyle = `rgba(35,22,65,${.36 - lift * .2})`; ell(p.x, GROUND + 7, (178 - lift * 50) * S, 13 - lift * 4);
    g.save(); g.translate(p.x, p.y); g.rotate(p.a); g.scale(S, S); bird.back(); bike(wa, ca, t); bird.front(); g.restore();
    fish(t, p, bird.head, h); effects(t, p);
  });
  layer(c, 1.25, () => foreground(t, sc));
  const v = g.createRadialGradient(960, 540, 600, 960, 540, 1200); v.addColorStop(0, 'rgba(40,20,70,0)'); v.addColorStop(1, 'rgba(40,20,70,.34)'); g.fillStyle = v; g.fillRect(0, 0, 1920, 1080);
  const fade = Math.max(1 - ss(0, .5, t), ss(DURATION - .7, DURATION - .05, t)); if (fade) { g.fillStyle = `rgba(28,18,48,${fade})`; g.fillRect(0, 0, 1920, 1080); }
}
