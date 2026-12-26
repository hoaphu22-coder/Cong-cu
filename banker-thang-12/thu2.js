import * as THREE from 'three';
import * as D from './do.js'; import { nguoi2, QUEENIE } from './bup.js'; const { V, scene, shoot, add, key, hemi, lazy, W, H, renderer } = D;
scene.background = new THREE.Color('#f0b98a'); scene.environmentIntensity = .35; add(scene, new THREE.PlaneGeometry(60, 60), '#d99a70', [0, 0, 0], 1, [-Math.PI / 2, 0, 0]); key.position.set(-4, 7, 8); key.intensity = 1.9;
const q = nguoi2(scene, QUEENIE), E = [{ mouth: 'toe', R: V(.62, 1.22, .2), L: V(-.62, 1.22, .2) }, { eye: 'cuoi', mouth: 'toe', R: V(.6, 1.9, .1), yaw: -.45 }, { yaw: .55, mouth: 'toe' }, { mouth: 'toe' }, { eye: 'cuoi', yaw: .4, tilt: .06 }, { yaw: 2.6 }, { yaw: 1.3 }];
const cv = document.getElementById('c'); cv.width = W; cv.height = H; const X = cv.getContext('2d');
window.draw = (t, N) => { const n = Math.floor(t); shoot(t, () => { q.set(.5, E[n]); return n === 3 || n === 4 ? { p: V(0, 1.95, 4), l: V(.05, 1.86, 0), fov: 21, ap: 0 } : { p: V(0, 1.5, 7.2), l: V(0, 1.25, 0), fov: 23, ap: 0 }; }, N, 0); renderer.getContext().finish(); X.drawImage(renderer.domElement, 0, 0); };
window.INFO = { duration: 7, cuts: [] }; window.ready = document.fonts.load('800 40px B', 'QUEENIE').then(() => { lazy.forEach(f => f()); return true; });
