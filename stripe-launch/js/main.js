import { el } from './util.js';
import { sceneHook } from './act0.js';
import { sceneOpen, scenePeople, sceneList, sceneClock, sceneRing } from './act1.js';
import { scenePanel, sceneClaims, sceneCTA, sceneEnd } from './act2.js';
import { FRAMES, warp } from './timing.js';
import { sceneCheckout, sceneEarn } from './act3.js';
export const FPS = 60;
// [first frame, scene, frames to subtract to get the scene's own clock]
const A = 318, C = A + 424, CUTS = [[1, sceneHook, 0], [A + 1, sceneOpen, A], [A + 163, scenePeople, A], [A + 223, sceneList, A], [A + 307, sceneClock, A], [A + 403, sceneRing, A], [A + 523, scenePanel, A],
  [A + 767, sceneCheckout, A + 766], [A + 983, sceneEarn, A + 766], [C + 855, sceneClaims, C], [C + 1005, sceneCTA, C], [C + 1075, sceneEnd, C]];
const view = document.getElementById('view'), stage = document.getElementById('stage');
let scenes;
async function boot() {
  await Promise.all(['400 40px Host', '300 40px Host', '400 40px Inter', '500 40px Inter', '500 40px Host', '400 40px Mono'].map(f => document.fonts.load(f)));
  scenes = CUTS.map(([at, make, off]) => { const e = el('<div class="scene"></div>'); e.style.display = 'block'; stage.append(e); const fn = make(e); return { at, e, fn: f => fn(f - off) }; });
  const urls = new Set([...document.querySelectorAll('#stage *')].flatMap(e => { const s = getComputedStyle(e); return [s.backgroundImage, s.webkitMaskImage].flatMap(v => [...(v || '').matchAll(/url\("?([^")]+)"?\)/g)].map(m => m[1])); }));
  await Promise.all([...urls].map(u => new Promise(r => { const i = new Image(); i.onload = i.onerror = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(r); i.src = u; })));
  scenes.forEach(s => { s.fn(s.at + 40); s.e.style.display = 'none'; });
}
export function render(n) { const f = warp(n); let k = 0; scenes.forEach((s, i) => { if (f >= s.at) k = i; }); scenes.forEach((s, i) => { s.e.style.display = i === k ? 'block' : 'none'; }); scenes[k].fn(f); }
window.ready = boot().then(() => { window.render = render; render(1); });
const q = new URLSearchParams(location.search);
if (!q.has('capture')) {
  const fitv = () => { const s = Math.min(innerWidth / 1920, innerHeight / 1080); view.style.transform = `translate(${(innerWidth - 1920 * s) / 2}px,${(innerHeight - 1080 * s) / 2}px) scale(${s})`; }; addEventListener('resize', fitv); fitv();
  const au = document.getElementById('au'), go = document.getElementById('go');
  window.ready.then(() => { go.textContent = '▶ Play'; let t0 = 0; const loop = () => { const t = au.duration ? au.currentTime : (performance.now() - t0) / 1000; render(Math.min(FRAMES, 1 + t * FPS)); if (t * FPS < FRAMES && !au.ended) requestAnimationFrame(loop); else go.style.display = ''; }; go.onclick = () => { go.style.display = 'none'; t0 = performance.now(); au.currentTime = 0; au.play().catch(() => {}); loop(); }; });
}
