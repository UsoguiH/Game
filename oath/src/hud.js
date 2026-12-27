// the display from the handoff pack, at its own places: both health bars, the plate with the swords, numbers, the two ability signs, nine marks of power, shield and dodge arrows.
// The design is 1600 by 900. The upper row follows the width of the screen, the buttons keep to their corners. It is painted again only when something changes
import { IM, NUM, brushes, cl, paint, rnd, spr, text, tint, tip } from './brush.js';
export const PMAX = 1080, EMAX = 1388;
const cv = (box, id) => { const c = document.createElement('canvas'); c.id = id; box.appendChild(c); return c; };
export class Hud {
  constructor(box) { this.box = box; this.top = cv(box, 'top'); this.low = cv(box, 'low'); this.fx = cv(box, 'fx'); this.x = this.top.getContext('2d'); this.y = this.low.getContext('2d'); this.z = this.fx.getContext('2d'); this.P = []; this.t = 0; this.held = {}; this.ok = false; this.reset(); addEventListener('resize', () => this.fit()); }
  async load() { await brushes(); this.ok = true; this.fit(); }
  reset() { this.v = { h: 100, n: 100, gh: 100, gn: 100, th: 0, tn: 0, k: 100 }; this.P.length = 0; this.sig = ''; }
  fit() {
    const w = innerWidth, h = innerHeight, d = Math.min(2, devicePixelRatio || 1), cs = getComputedStyle(this.box), px = k => parseFloat(cs.getPropertyValue(k)) || 0; this.tall = h > w * 1.05; const L = px('padding-left'), R = px('padding-right'), T = px('padding-top'), B = px('padding-bottom');
    const W = w - L - R; this.s = this.tall ? W / 820 : W / 1600; this.W = W / this.s; this.kx = (this.W / 2 - 37.4) / 762.6; this.sb = (this.tall ? 1.5 : 1.06) * Math.min(w, h) / 900; this.L = L; this.T = T; this.w = w; this.h = h;
    const H = Math.ceil(250 * this.s) + T, Q = Math.ceil(160 * this.sb) + B; Object.assign(this.top, { width: w * d, height: H * d }); Object.assign(this.low, { width: w * d, height: Q * d }); this.top.style.height = H + 'px'; this.low.style.height = Q + 'px'; this.d = d; this.H = H; this.Q = Q;
    this.f = this.tall ? w / 900 : Math.min(w / 1600, h / 900); const k = Math.min(1.15 / this.f, d); Object.assign(this.fx, { width: Math.round(w * k), height: Math.round(h * k) }); this.k = k; this.X = w / this.f / 2; this.Y = h / this.f / 2;
    // where a finger finds the signs, in the picture: middle and reach
    const s = this.s, b = this.sb, y = v => h - B - (900 - v) * b; this.spots = { fire: [L + 78 * s, T + 131 * s, 84 * s], star: [w - R - 78 * s, T + 131 * s, 84 * s], left: [L + 70 * b, y(833), 76 * b], right: [w - R - 70 * b, y(833), 76 * b], shield: [w / 2, y(823), 84 * b] }; for (const k in this.spots) this.spots[k][2] = Math.max(this.spots[k][2], 27); this.sig = ''; this.lowSig = ''; }
  /** which sign lies under this point */
  under(x, y) { for (const k in this.spots) { const [a, b, r] = this.spots[k]; if (Math.hypot(x - a, y - b) < r) return k; } return ''; }
  /** a place in the picture, in the measure of the pack; the middle is 800, 450 */
  at(x, y) { return [(x - this.w / 2) / this.f + 800, (y - this.h / 2) / this.f + 450]; }
  update(D, real) {
    if (!this.ok) return; const v = this.v; this.t += real; for (const [k, g, t] of [['h', 'gh', 'th'], ['n', 'gn', 'tn']]) { const now = D.hp[k]; if (now !== v[k]) { if (now < v[k]) { v[t] = .5; v[g] = Math.max(v[g], v[k]); this.spill(k, now, v[k]); } else v[g] = now; v[k] = now; } if ((v[t] -= real) < 0 && v[g] > v[k]) { v[g] += (v[k] - v[g]) * (1 - .004 ** real); if (v[g] - v[k] < .15) v[g] = v[k]; } }
    for (const p of this.P) { p.t += real; p.vx *= .98 ** (real * 60); p.vy = p.vy * .98 ** (real * 60) + 640 * real; p.x += p.vx * real; p.y += p.vy * real; } this.P = this.P.filter(p => p.t < p.life);
    const pulse = D.sym || D.sup >= 1, sig = [v.h, v.n, v.gh, v.gn, D.power.toFixed(2), D.sup.toFixed(3), D.ail.shock, !!D.casting, this.P.length ? this.t : 0, pulse ? this.t * 30 | 0 : 0].join(); if (sig !== this.sig) { this.sig = sig; this.row(D); } const low = [D.buckler, this.held.left, this.held.right, this.held.shield].join(); if (low !== this.lowSig) { this.lowSig = low; this.buttons(D); } }
  spill(k, a, b) { const m = this.W / 2, q = this.kx, X = z => k === 'n' ? m + 37.4 + (1582 - 728 * z / 100 - 837.4) * q : (18 + 728 * z / 100) * q; for (let i = 0; i < 46; i++) this.P.push({ x: X(a + (b - a) * Math.random()), y: rnd(42, 64), vx: rnd(-30, 30), vy: rnd(0, 60), s: rnd(1.5, 3.6), life: rnd(.5, 1.1), t: 0, col: k === 'n' ? '#b98755' : '#e9c98d' }); }
  row(D) {
    const { x, s, d, W, kx, v } = this, m = W / 2; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, this.top.width, this.top.height); x.setTransform(d * s, 0, 0, d * s, d * this.L, d * this.T);
    // the two halves can be pushed together on a tall screen; the plate keeps its shape
    const half = (im, y, h, sy = 0) => { x.drawImage(im, 0, sy, 762.6, h, 0, y, 762.6 * kx, h); x.drawImage(im, 837.4, sy, 762.6, h, m + 37.4, y, 762.6 * kx, h); }; half(IM.hud, 0, 96); x.drawImage(IM.hud, 762.6, 0, 74.8, 100, m - 37.4, 0, 74.8, 100);
    const cut = (e, k, al) => { if (k <= 0) return; const w = 728 * k / 100; x.globalAlpha = al; if (e) x.drawImage(IM.fill, 1582 - w, 0, w, 52, m + 37.4 + (1582 - w - 837.4) * kx, 28, w * kx, 52); else x.drawImage(IM.fill, 18, 0, w, 52, 18 * kx, 28, w * kx, 52); x.globalAlpha = 1; }; for (const [e, h, g] of [[0, v.h, v.gh], [1, v.n, v.gn]]) { if (g > h) cut(e, g, .34); cut(e, h, 1); }
    // six lines, none of them squeezed
    for (const c of [14.4, 364.6, 714.8, 876.7, 1226.8, 1577]) x.drawImage(IM.lines, c - 3, 0, 14.6, 70, (c < 800 ? (c + 4.3) * kx : m + 37.4 + (c + 4.3 - 837.4) * kx) - 7.3, 20, 14.6, 70);
    text(x, '' + Math.ceil(v.h / 100 * PMAX), m - 144, 124, 46, { f: NUM }); text(x, '' + Math.ceil(v.n / 100 * EMAX), m + 182, 124, 46, { f: NUM });
    for (const p of this.P) { x.globalAlpha = Math.min(1, (1 - p.t / p.life) * 2.2); x.fillStyle = p.col; x.fillRect(p.x, p.y, p.s, p.s); } x.globalAlpha = D.casting ? .34 : 1;
    const pu = .5 + .5 * Math.sin(this.t * 3), S = D.sup; spr(x, IM['orbL' + (D.power >= 2 ? 1 : 0)], 78, 131, 156 + (D.sym ? pu * 16 : 0)); spr(x, IM['orbR' + (S >= 1 ? 1 : 0)], W - 78, 131, 156 + (S >= 1 ? pu * 10 : 0)); if (S < 1) { const q = []; for (let a = 0; a <= S * 360; a += 9) { const t = (a - 90) * Math.PI / 180; q.push([W - 78 + 45 * Math.cos(t), 131 + 45 * Math.sin(t)]); } if (q.length > 2) paint(x, q, 13, '#57b6f5', { flat: 1, al: .55, step: 4 }); }
    for (let i = 0; i < 9; i++) { const f = cl(D.power - i); x.save(); x.translate(24 + i * 17, 212 + (i % 2) * 2); x.rotate(-1.15); const al = x.globalAlpha; x.globalAlpha = al * .55; x.fillStyle = '#1a1008'; x.fillRect(-11, -5, 22, 10); x.globalAlpha = al; if (f > .02) x.drawImage(tip('#f3a63f'), -13 * f, -8, 26 * f, 16); x.restore(); }
    if (D.ail.shock) { const a = W - 192; spr(x, tint('shock', '#8fb2ff'), a, 132, 62); text(x, '' + D.ail.shock, a + 22, 158, 24, { f: NUM }); } x.globalAlpha = 1; }
  buttons(D) {
    const { y: x, sb: b, d, w, Q } = this, base = this.spots, B = this.h - Q; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, this.low.width, this.low.height); x.setTransform(d, 0, 0, d, 0, -B * d); const put = (sx, sy, sw, sh, [cx, cy], al, on) => { const k = b * (on ? .93 : 1); x.globalAlpha = al; x.drawImage(IM.hud, sx, sy, sw, sh, cx - sw * k / 2, cy - sh * k / 2, sw * k, sh * k); x.globalAlpha = 1; };
    put(12, 773, 116, 121, base.left, 1, this.held.left); put(1472, 773, 116, 121, base.right, 1, this.held.right);
    // what is left of the buckler stands in full strength, what is gone at a third, like the health
    const [cx, cy] = base.shield, k = b * (this.held.shield ? .93 : 1), g = 151 * (1 - D.buckler / 100); put(726, 747, 148, 151, base.shield, .34, this.held.shield); if (g < 150) x.drawImage(IM.hud, 726, 747 + g, 148, 151 - g, cx - 74 * k, cy - 75.5 * k + g * k, 148 * k, (151 - g) * k); }
}
