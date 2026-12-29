// node tools/render.cjs <outDir> [frames: "a-b" | "1,50,300"] [workers]   → numbered 1920×1080 stills of each frame
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), out = path.resolve(process.argv[2] || 'frames'), spec = process.argv[3] || '1-2089', W = +(process.argv[4] || 4);
const list = spec.includes('-') ? (([a, b]) => Array.from({ length: b - a + 1 }, (_, i) => a + i))(spec.split('-').map(Number)) : spec.split(',').map(Number);
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
(async () => {
  fs.mkdirSync(out, { recursive: true }); await new Promise(r => srv.listen(0, r)); const url = `http://localhost:${srv.address().port}/index.html?capture`;
  await Promise.all(Array.from({ length: Math.min(W, list.length) }, async (_, w) => {
    const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    p.on('pageerror', e => console.error('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.error(m.text()));
    await p.goto(url); await p.waitForFunction(() => window.ready); await p.evaluate(() => window.ready);
    for (let i = w; i < list.length; i += W) { await p.evaluate(f => render(f), list[i]); await p.screenshot({ path: path.join(out, String(list[i]).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 96 }); }
    await b.close();
  })); srv.close();
})();
