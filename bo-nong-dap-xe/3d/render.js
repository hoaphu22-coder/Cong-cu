// npm install && node render.js   -> ../bo-nong-dap-xe-3d.mp4
// node render.js 1.5 6.4          -> still previews at those seconds
// OUT=<dir> sets the working directory for frames (default ./out)
const { chromium } = require('playwright'), esbuild = require('esbuild'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const FPS = 60, WORKERS = 4, out = process.env.OUT || path.join(__dirname, 'out');
(async () => {
  fs.mkdirSync(out, { recursive: true });
  esbuild.buildSync({ entryPoints: [path.join(__dirname, 'scene.js')], bundle: true, minify: true, outfile: path.join(__dirname, 'bundle.js') });
  const launch = async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => { console.error(e); process.exit(1); }); p.on('console', m => { if (m.type() === 'error') console.error(m.text().slice(0, 1500)); }); await p.goto('file://' + path.join(__dirname, 'index.html') + '#render'); return { b, p }; };
  const shot = async (p, t, f) => fs.writeFileSync(path.join(out, f), Buffer.from((await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, t)).split(',')[1], 'base64'));
  const stills = process.argv.slice(2).map(Number), first = await launch(), info = await first.p.evaluate(() => INFO);
  if (stills.length) { for (const t of stills) await shot(first.p, t, `still-${t.toFixed(2).padStart(5, '0')}.jpg`); console.log(info); return first.b.close(); }
  await first.b.close();
  const n = Math.round(info.duration * FPS); let i = 0;
  await Promise.all(Array.from({ length: WORKERS }, async () => { const { b, p } = await launch(); while (i < n) { const k = i++; await shot(p, k / FPS, `f${String(k).padStart(5, '0')}.jpg`); if (k % 60 === 0) console.log(k, '/', n); } await b.close(); }));
  const wav = path.join(out, 'audio.wav');
  execFileSync('python3', [path.join(__dirname, '../audio.py'), wav, JSON.stringify(info)], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', FPS, '-i', path.join(out, 'f%05d.jpg'), '-i', wav, '-vf', `fade=in:st=0:d=0.4,fade=out:st=${info.duration - .7}:d=0.65,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.join(__dirname, '../bo-nong-dap-xe-3d.mp4')], { stdio: 'inherit' });
})();
