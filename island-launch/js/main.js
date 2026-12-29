import { cv, begin, pending } from './draw.js';
import { FRAMES, warp } from './timing.js';
import * as A from './open.js';
import * as B from './chat.js';
import * as C from './tabs.js';
import * as D from './team.js';
import * as E from './made.js';
export const FPS = 60;
// [first frame in the reference's numbering, scene]; scenes read that same numbering
const CUTS = [...A.cuts, ...(B.cuts || []), ...(C.cuts || []), ...(D.cuts || []), ...(E.cuts || [])].sort((a, b) => a[0] - b[0]);
const view = document.getElementById('view'); view.append(cv);
const FONTS = ['400 40px Tinos', '400 40px Wix', '500 40px Wix', '600 40px Wix', '700 40px Arch', '700 40px Inter', '500 40px Inter'];
const paint = f => { let s = CUTS[0]; for (const k of CUTS) if (f >= k[0]) s = k; s[1](f); };
export async function render(n) { const f = warp(n); paint(f); for (let w = pending(), i = 0; w.length && i < 6; w = pending(), i++) { await Promise.all(w); paint(f); } }
window.ready = Promise.all(FONTS.map(f => document.fonts.load(f))).then(async () => { window.render = render; await render(1); });
const q = new URLSearchParams(location.search);
if (!q.has('capture')) {
  const fitv = () => { const s = Math.min(innerWidth / 1920, innerHeight / 1080); view.style.transform = `translate(${(innerWidth - 1920 * s) / 2}px,${(innerHeight - 1080 * s) / 2}px) scale(${s})`; }; addEventListener('resize', fitv); fitv();
  const au = document.getElementById('au'), go = document.getElementById('go');
  window.ready.then(() => { go.textContent = '▶ Play'; go.onclick = () => { go.style.display = 'none'; au.currentTime = 0; au.play().catch(() => {}); const loop = () => { render(Math.min(FRAMES, 1 + Math.floor(au.currentTime * FPS))); if (!au.ended) requestAnimationFrame(loop); else go.style.display = ''; }; loop(); }; });
}
