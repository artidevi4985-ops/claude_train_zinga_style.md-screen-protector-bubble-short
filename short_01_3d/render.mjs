// Usage: node render.mjs [outDir=frames] [workers=4] [comma-separated frames]
// Needs Playwright (npm i playwright three@0.170.0). Uses a local copy of three when installed, else the CDN.
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { pathToFileURL, fileURLToPath } from 'url';
const require = createRequire(import.meta.url), { chromium } = require('playwright');
const dir = path.dirname(fileURLToPath(import.meta.url)), out = path.resolve(process.argv[2] || 'frames'), N = +(process.argv[3] || 4);
const three = [process.env.THREE_DIR, path.join(dir, 'node_modules/three')].filter(Boolean).find(d => fs.existsSync(d));
const list = process.argv[4] ? process.argv[4].split(',').map(Number) : Array.from({ length: 1050 }, (_, i) => i);
fs.mkdirSync(out, { recursive: true });
let done = 0; const t0 = Date.now();
await Promise.all(Array.from({ length: N }, async (_, w) => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] }), p = await b.newPage();
  p.on('pageerror', e => { console.error(e); process.exit(1) }); p.on('console', m => m.type() === 'error' && console.error(m.text()));
  if (three) await p.route('**/cdn.jsdelivr.net/npm/three@*/**', r => r.fulfill({ path: path.join(three, new URL(r.request().url()).pathname.replace(/^\/npm\/three@[^/]+\//, '')), contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }));
  await p.goto(pathToFileURL(path.join(dir, 'index.html')).href); await p.waitForFunction('window.ready', null, { timeout: 120000 });
  for (let i = w; i < list.length; i += N) {
    const d = await p.evaluate(n => { renderFrame(n); return document.getElementById('out').toDataURL('image/png') }, list[i]);
    fs.writeFileSync(path.join(out, `frame_${String(list[i]).padStart(4, '0')}.png`), Buffer.from(d.split(',')[1], 'base64'));
    if (++done % 100 === 0) console.log(`${done}/${list.length} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  await b.close();
}));
console.log(`done ${done} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
