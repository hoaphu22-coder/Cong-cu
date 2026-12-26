// OUT=<tạm> node render.js            xuất cả clip (cần OUT/giong.wav)
// OUT=<tạm> node render.js 1.5 6.4    chụp thử vài khung
// WIDTH=1080 bản đẹp, SUB=8 số khung con để nhòe chuyển động
const { chromium } = require('playwright'), esbuild = require('esbuild'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const FPS = 30, WORKERS = 4, WIDTH = +(process.env.WIDTH || 720), SUB = +(process.env.SUB || 8), out = process.env.OUT || path.join(__dirname, 'out');
(async () => {
  fs.mkdirSync(out, { recursive: true }); esbuild.buildSync({ entryPoints: [path.join(__dirname, process.env.VAO || 'scene.js')], bundle: true, loader: { '.jpg': 'dataurl' }, minify: true, outfile: path.join(__dirname, 'bundle.js') });
  const launch = async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] }), p = await b.newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => { console.error(e); process.exit(1); }); p.on('console', m => { if (m.type() === 'error') console.error(m.text().slice(0, 1500)); }); await p.goto('file://' + path.join(__dirname, 'index.html') + '?w=' + WIDTH + '#render'); await p.evaluate(() => ready); return { b, p }; };
  const shot = async (p, t, f) => { const s = await p.evaluate(([t, n]) => { draw(t, n); return document.getElementById('c').toDataURL('image/jpeg', .95); }, [t, SUB]); fs.writeFileSync(path.join(out, f + '.tmp'), Buffer.from(s.split(',')[1], 'base64')); fs.renameSync(path.join(out, f + '.tmp'), path.join(out, f)); };
  const args = process.argv.slice(2).map(Number), first = await launch(), info = await first.p.evaluate(() => INFO); fs.writeFileSync(path.join(out, 'info.json'), JSON.stringify(info)); await first.b.close();
  const n = Math.round(info.duration * FPS), jobs = args.length ? args.map(t => [t, `still-${t.toFixed(2).padStart(5, '0')}.jpg`]) : Array.from({ length: n }, (_, k) => [k / FPS, `f${String(k).padStart(5, '0')}.jpg`]).filter(j => !fs.existsSync(path.join(out, j[1])));
  let i = 0; const t0 = Date.now(); await Promise.all(Array.from({ length: Math.min(WORKERS, jobs.length) }, async () => { const { b, p } = await launch(); while (i < jobs.length) { const k = i++; await shot(p, ...jobs[k]); if (k % 60 === 59) console.log(k + 1, '/', jobs.length, Math.round((Date.now() - t0) / 1000) + 's'); } await b.close(); }));
  console.log('xong', jobs.length, 'khung', ((Date.now() - t0) / 1000).toFixed(0) + 's');
})();
