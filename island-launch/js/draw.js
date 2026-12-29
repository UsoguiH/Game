// Everything is painted on one 1920x1080 canvas in stage units (1156 x 650.25).
import { ICONS } from './icons.js';
import { clamp, lerp, ramp, key, outCubic, smooth, mixHex } from './util.js';
export const SC = 1920 / 1156, W = 1156, H = 650.25;
export const G = '#a6fd70', LIME = '#dafe5a', INK = '#0b0822', DARK = '#151515', LIGHT = '#f0f0f0';
export const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080;
export const c = cv.getContext('2d', { alpha: false });
const P = {}; for (const k in ICONS) { P[k] = new Path2D(); ICONS[k].forEach(d => P[k].addPath(new Path2D(d))); };
export const begin = bg => { c.setTransform(SC, .00002, .00002, SC, 0, 0); c.globalAlpha = 1; c.filter = 'none'; c.shadowColor = '#0000'; c.fillStyle = bg; c.fillRect(-2, -2, W + 4, H + 4); c.textRendering = 'geometricPrecision'; c.lineCap = c.lineJoin = 'round'; };
export const at = (fn, x = 0, y = 0, s = 1, rot = 0, a = 1, ox = 0, oy = 0) => { if (a <= 0 || s <= 0) return; c.save(); c.globalAlpha *= a; c.translate(x, y); if (rot) c.rotate(rot); c.scale(s, s); c.translate(-ox, -oy); fn(); c.restore(); };
const F = { tin: ['Tinos', 400, 'normal', -.02], wix: ['Wix', 400, 'normal', -.045], arch: ['Arch', 700, 'normal', -.042], inter: ['Inter', 700, 'normal', -.03] };
const setFont = (size, f, w, ls) => { const d = F[f]; c.font = `${w ?? d[1]} ${size}px ${d[0]}`; c.fontStretch = d[2]; c.letterSpacing = (ls ?? d[3]) * size + 'px'; c.wordSpacing = f === 'wix' ? .055 * size + 'px' : f === 'arch' ? .06 * size + 'px' : '0px'; return (ls ?? d[3]) * size; };
// Text by left/centre/right x and baseline.
export function T(str, x, y, size, { f = 'wix', w, ls, col = '#fff', al = 'l', a = 1 } = {}) {
  const l = setFont(size, f, w, ls), tw = c.measureText(str).width - l; if (a <= 0) return (al === 'c' ? x + tw / 2 : al === 'r' ? x : x + tw); c.fillStyle = col; const ga = c.globalAlpha; c.globalAlpha = ga * a;
  const x0 = al === 'c' ? x - tw / 2 : al === 'r' ? x - tw : x; c.fillText(str, x0, y); c.globalAlpha = ga; return x0 + tw;
}
export const width = (str, size, { f = 'wix', w, ls } = {}) => { const l = setFont(size, f, w, ls); return c.measureText(str).width - l; };
export const rr = (x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, Math.max(0, w), Math.max(0, h), Math.max(0, Math.min(r, w / 2, h / 2))); };
export const box = (x, y, w, h, r, fill, st, lw = 1) => { rr(x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (st) { c.strokeStyle = st; c.lineWidth = lw; c.stroke(); } };
export const sq = (x, y, s, fill, r = .26) => box(x - s / 2, y - s / 2, s, s, s * r, fill);
export const disc = (x, y, r, fill) => { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, 7); c.fillStyle = fill; c.fill(); };
export const dot = (x, y, d, fill, k = 0) => k ? sq(x, y, d, fill) : disc(x, y, d / 2, fill);
export const line = (x0, y0, x1, y1, st, lw = 1) => { c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.strokeStyle = st; c.lineWidth = lw; c.stroke(); };
export const icon = (n, x, y, s, col, lw = 2) => { c.save(); c.translate(x - s / 2, y - s / 2); c.scale(s / 24, s / 24); c.strokeStyle = col; c.lineWidth = lw; c.stroke(P[n]); c.restore(); };
export const clip = (path, fn) => { c.save(); path(); c.clip(); fn(); c.restore(); };
export const shadow = (col, b, y = 0) => { c.shadowColor = col; c.shadowBlur = b * SC; c.shadowOffsetY = y * SC; };
export const flat = () => { c.shadowColor = '#0000'; };
// Bloub's eyes: two tilted pills. look = [-1..1, -1..1], open 0..1
export function eyes(x, y, r, { look = [0, 0], open = 1, col = '#0b0b10', tilt = .21, k = 1 } = {}) {
  const ew = r * .2 * k, eh = r * .46 * k, g = r * .27 * k; c.save(); c.translate(x + look[0] * r * .26, y + look[1] * r * .22); c.rotate(tilt * .55); c.fillStyle = col;
  for (const s of [-1, 1]) { const h = Math.max(ew * .5, eh * open); c.save(); c.translate(s * g, s * -r * .015); c.rotate(tilt * .3); c.beginPath(); c.roundRect(-ew / 2, -h / 2, ew, h, ew / 2); c.fill(); c.restore(); } c.restore();
}
const blink = (f, seed = 0) => { const t = (f + seed * 37) % 96; return t < 4 ? 1 - t / 4 : t < 9 ? (t - 4) / 5 : 1; };
// round Bloub (the app's ball) or, with q, its squircle body
export function bloub(x, y, d, col, { q = 0, f = 0, seed = 0, look = [0, 0], open, a = 1, ring = 0, face = 1 } = {}) {
  const r = d / 2, ga = c.globalAlpha; c.globalAlpha = ga * a; if (ring) disc(x, y, r * (1 + ring), col + '44');
  const path = () => q ? rr(x - r, y - r, d, d, d * .3) : (c.beginPath(), c.arc(x, y, r, 0, 7)); path(); c.fillStyle = col; c.fill();
  const h = c.createRadialGradient(x - r * .32, y - r * .42, 0, x - r * .1, y - r * .1, r * 1.45); if (q) { h.addColorStop(0, '#ffffff30'); h.addColorStop(.5, '#ffffff00'); h.addColorStop(1, '#0a2a0014'); } else { h.addColorStop(0, '#ffffff70'); h.addColorStop(.42, '#ffffff10'); h.addColorStop(1, '#00000066'); }
  c.fillStyle = h; path(); c.fill(); if (face) eyes(x, y, r * (q ? .86 : 1), { look, open: open ?? blink(f, seed) }); c.globalAlpha = ga;
}
// tab tile: coloured squircle + icon
export const tile = (x, y, d, col, ic, icol = '#14141a', lw = 2.4) => { box(x - d / 2, y - d / 2, d, d, d * .28, col); icon(ic, x, y, d * .54, icol, lw); };
// Ring of eight dots growing one after another; n = how many are full (0..8), from the bottom-left going round
export function ring8(x, y, R, d, col, { n = 8, n0 = -9, rot = 0, tint, small = 0, all = 0 } = {}) {
  for (let i = 0; i < 8; i++) { const a = -Math.PI / 2 + i * Math.PI / 4 + rot, k = clamp(n - i), s = lerp(all || i < n + 3 ? small : 0, d, k * (1 - clamp(n0 - i))); if (s <= 0) continue; dot(x + Math.cos(a) * R, y + Math.sin(a) * R, s, tint ? tint(i) : col, i % 2 === 0); }
}
// ---- footage: numbered stills, 30 a second; loaded when first asked for, then drawn
const lru = new Map(), LIM = 14;
export const N = { team: 43, blue: 66, mouse: 60, desk: 25, sam: 4, peaks: 42, green: 66, wall: 45, work: 133, congrats: 49, chart: 30, court: 30, sea: 30, couch: 30, weather: 30 };
let want = []; export const pending = () => { const w = want; want = []; return w; };
export function frame(name, i) { i = clamp(Math.floor(i), 0, N[name] - 1); const u = `assets/clip/${name}/${String(i + 1).padStart(3, '0')}.jpg`; let e = lru.get(u); if (!e) { const im = new Image(); e = { im, ok: false }; e.p = new Promise(r => { im.onload = im.onerror = () => { e.ok = true; r(); }; }); im.src = u; } lru.delete(u); lru.set(u, e); if (lru.size > LIM) lru.delete(lru.keys().next().value); if (!e.ok) { want.push(e.p); return null; } return e.im; }
// cover a box with a frame; z = zoom, (fx, fy) = which part stays in view
export function cover(name, i, x, y, w, h, { z = 1, fx = .5, fy = .5, r = 0, a = 1 } = {}) {
  const im = frame(name, i); if (!im) return; const s = Math.max(w / im.width, h / im.height) * z, iw = im.width * s, ih = im.height * s;
  c.save(); c.globalAlpha *= a; if (r || iw > w + .5 || ih > h + .5) { rr(x, y, w, h, r); c.clip(); } c.imageSmoothingQuality = 'high'; c.drawImage(im, x - (iw - w) * fx, y - (ih - h) * fy, iw, ih); c.restore();
}
// paper-like texture over flat colours
const tx = document.createElement('canvas'); tx.width = 960; tx.height = 540; { let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, t = tx.getContext('2d'); for (let i = 0; i < 260; i++) { const x = rnd() * 960, y = rnd() * 540, r = 20 + rnd() * 90, g = t.createRadialGradient(x, y, 0, x, y, r), o = rnd() * .012; g.addColorStop(0, `rgba(255,255,255,${o})`); g.addColorStop(1, 'rgba(255,255,255,0)'); t.fillStyle = g; t.fillRect(x - r, y - r, 2 * r, 2 * r); } for (let i = 0; i < 520; i++) { const x = rnd() * 960, y = rnd() * 540; t.strokeStyle = `rgba(255,255,255,${rnd() * .05})`; t.lineWidth = .4 + rnd(); t.beginPath(); t.moveTo(x, y); t.lineTo(x + rnd() * 26 - 13, y + rnd() * 8 - 4); t.stroke(); } }
export const paper = (a = .5) => { c.save(); c.globalAlpha = a; c.drawImage(tx, 0, 0, W, H); c.restore(); };
export const rings = (x, y, R0, R1, a, step = 6.2, lw = 1.6) => { if (a <= 0) return; for (let r = step; r < R1; r += step) { const k = a * clamp((R1 - r) / 120) * (r < R0 ? 0 : 1); if (k <= .002) continue; c.beginPath(); c.arc(x, y, r, 0, 7); c.strokeStyle = `rgba(255,255,255,${k})`; c.lineWidth = lw; c.stroke(); } };
export const pop = (f, a, d = 6) => outCubic(ramp(f, a, a + d)); // 0→1 arriving fast, settling
export const mix = mixHex;
