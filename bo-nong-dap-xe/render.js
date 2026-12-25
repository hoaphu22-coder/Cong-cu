// node render.js            -> renders frames + audio + bo-nong-dap-xe.mp4
// node render.js 1.5 6.4    -> still previews at those seconds
// OUT=<dir> sets the working directory for frames (default ./out)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const FPS = 60, WORKERS = 4, out = process.env.OUT || path.join(__dirname, 'out');
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), open = async () => { const p = await b.newPage(); p.on('pageerror', e => { console.error(e); process.exit(1); }); await p.goto('file://' + path.join(__dirname, 'scene.html') + '#render'); return p; };
  const shot = async (p, t, f) => fs.writeFileSync(path.join(out, f), Buffer.from((await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, t)).split(',')[1], 'base64'));
  const p0 = await open(), stills = process.argv.slice(2).map(Number);
  const info = await p0.evaluate(() => ({ duration: DURATION, ...T, land: landT }));
  if (stills.length) { for (const t of stills) await shot(p0, t, `still-${t}.jpg`); console.log(info); return b.close(); }
  const n = Math.round(info.duration * FPS); let i = 0;
  await Promise.all(Array.from({ length: WORKERS }, async () => { const p = await open(); while (i < n) { const k = i++; await shot(p, k / FPS, `f${String(k).padStart(5, '0')}.jpg`); } }));
  await b.close();
  const wav = path.join(out, 'audio.wav');
  execFileSync('python3', [path.join(__dirname, 'audio.py'), wav, JSON.stringify(info)], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', FPS, '-i', path.join(out, 'f%05d.jpg'), '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.join(__dirname, 'bo-nong-dap-xe.mp4')], { stdio: 'inherit' });
})();
