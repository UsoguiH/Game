import { el } from './util.js';
import { sceneOpen, scenePeople, sceneList, sceneClock, sceneRing } from './act1.js';
import { scenePanel, sceneEditor, sceneClaims, sceneCTA, sceneEnd } from './act2.js';
export const FRAMES = 1222, FPS = 60;
const CUTS = [[1, sceneOpen], [165, scenePeople], [223.5, sceneList], [307.5, sceneClock], [403.5, sceneRing], [523.5, scenePanel], [768.5, sceneEditor], [855.5, sceneClaims], [1005.5, sceneCTA], [1075.5, sceneEnd]];
const view = document.getElementById('view'), stage = document.getElementById('stage');
let scenes;
async function boot() {
  await Promise.all(['400 40px Host', '300 40px Host', '400 40px Inter', '500 40px Inter', '400 40px Mono'].map(f => document.fonts.load(f)));
  scenes = CUTS.map(([at, make]) => { const e = el('<div class="scene"></div>'); e.style.display = 'block'; stage.append(e); const fn = make(e); return { at, e, fn }; });
  const urls = new Set([...document.querySelectorAll('#stage *')].flatMap(e => { const s = getComputedStyle(e); return [s.backgroundImage, s.webkitMaskImage].flatMap(v => [...(v || '').matchAll(/url\("?([^")]+)"?\)/g)].map(m => m[1])); }));
  await Promise.all([...urls].map(u => new Promise(r => { const i = new Image(); i.onload = i.onerror = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(r); i.src = u; })));
  scenes.forEach(s => { s.fn(s.at + 40); s.e.style.display = 'none'; });
}
export function render(f) { let k = 0; scenes.forEach((s, i) => { if (f >= s.at) k = i; }); scenes.forEach((s, i) => { s.e.style.display = i === k ? 'block' : 'none'; }); scenes[k].fn(f); }
window.ready = boot().then(() => { window.render = render; render(1); });
const q = new URLSearchParams(location.search);
if (!q.has('capture')) {
  const fitv = () => { const s = Math.min(innerWidth / 1920, innerHeight / 1080); view.style.transform = `translate(${(innerWidth - 1920 * s) / 2}px,${(innerHeight - 1080 * s) / 2}px) scale(${s})`; }; addEventListener('resize', fitv); fitv();
  const au = document.getElementById('au'), go = document.getElementById('go');
  window.ready.then(() => { go.textContent = '▶ Play'; let t0 = 0; const loop = () => { const t = au.duration ? au.currentTime : (performance.now() - t0) / 1000; render(Math.min(FRAMES, 1 + t * FPS)); if (t * FPS < FRAMES && !au.ended) requestAnimationFrame(loop); else go.style.display = ''; }; go.onclick = () => { go.style.display = 'none'; t0 = performance.now(); au.currentTime = 0; au.play().catch(() => {}); loop(); }; });
}
