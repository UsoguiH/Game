// Renders real frames from the game camera. node tools/shot.cjs out.png [w h] [q] [jsConfigPatch]
// Set NM to a node_modules folder with three + three-mesh-bvh to avoid the network.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [out = 'shot.png', w = '1280', h = '720', q = 'high', ...patches] = process.argv.slice(2), nm = process.env.NM;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on('console', m => { const t = m.text(); if (!/GPU stall|GL Driver/.test(t)) console.log('[page]', t.slice(0, 1800)); }); p.on('pageerror', e => console.log('[err]', e.stack.slice(0, 900)));
  if (nm) await p.route('https://cdn.jsdelivr.net/**', r => { const f = path.join(nm, r.request().url().replace(/^.*\/npm\//, '').replace(/@[\d.]+/, '')); r.fulfill({ body: fs.readFileSync(f), contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }); });
  await p.route('http://game.local/**', r => r.fulfill({ body: fs.readFileSync(process.env.HTML || path.join(__dirname, '../index.html')), contentType: 'text/html' }));
  await p.goto(`http://game.local/?still&q=${q}`); await p.waitForFunction('window.__ready', null, { timeout: 400000 });
  console.log(JSON.stringify(await p.evaluate('window.__info')));
  const list = patches.length ? patches : [''];
  for (let i = 0; i < list.length; i++) { const f = list.length > 1 ? out.replace('.png', `-${i}.png`) : out; const r = await p.evaluate(s => { if (s) window.__cfg(new Function('C', s)); return window.__shot(8); }, list[i]); await p.screenshot({ path: f, timeout: 200000 }); console.log(f, JSON.stringify(r)); }
  await b.close();
})();
