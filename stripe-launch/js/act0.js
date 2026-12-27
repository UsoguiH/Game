// The hook: one tap → a number that grows to $1.9 trillion → through one of its zeros → a live globe (318 frames)
import { el, css, key, ramp, clamp, lerp, smooth, outCubic, rect } from './util.js';
import { paint, PAL } from './gradient.js';
import { Txt, canvas, fit, SC } from './kit.js';
import { tile, TILES, place } from './tiles.js';
import { POINT } from './hands.js';
import { LAND } from './land.js';

const outExpo = t => t >= 1 ? 1 : 1 - 2 ** (-10 * t), D = Math.PI / 180, hash = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const W = 1156, H = 650.25;

/* ---------- globe ---------- */
const bits = Uint8Array.from(atob(LAND), c => c.charCodeAt(0)), land = (la, lo) => { const y = clamp(Math.floor(90 - la), 0, 179), x = ((Math.floor(lo + 180) % 360) + 360) % 360; return bits[y * 45 + (x >> 3)] >> (7 - (x & 7)) & 1; };
const vec = (la, lo) => [Math.cos(la * D) * Math.sin(lo * D), Math.sin(la * D), Math.cos(la * D) * Math.cos(lo * D)];
const DOTS = []; for (let la = -58; la <= 80; la += 1.45) { const n = Math.round(360 / 1.45 * Math.cos(la * D)); for (let i = 0; i < n; i++) { const lo = i / n * 360 - 180; if (land(la, lo)) DOTS.push(vec(la, lo)); } }
const CITY = { sf: [37.8, -122.4], ny: [40.7, -74], mex: [19.4, -99.1], sao: [-23.5, -46.6], bog: [4.7, -74], lon: [51.5, -.1], dub: [53.3, -6.3], ber: [52.5, 13.4], mad: [40.4, -3.7], lag: [6.5, 3.4], nai: [-1.3, 36.8], cpt: [-33.9, 18.4], dxb: [25.2, 55.3], ruh: [24.7, 46.7], bom: [19.1, 72.9], sin: [1.35, 103.8], tyo: [35.7, 139.7], syd: [-33.9, 151.2], sel: [37.6, 127], tor: [43.7, -79.4] };
// [from, to, launch frame, chip shown where it lands]
const ARCS = [['ny', 'lon', 146, '£64.00'], ['sao', 'ny', 150, '$1,280'], ['lon', 'lag', 153, '₦42,500'], ['sf', 'mex', 157], ['dub', 'ny', 160], ['mad', 'sao', 163, 'R$320'], ['lon', 'ruh', 168, 'SAR 499'], ['ber', 'dxb', 173], ['ny', 'bog', 176], ['lag', 'cpt', 179, 'R 899'], ['tor', 'dub', 183], ['ruh', 'bom', 188, '₹2,499'], ['lon', 'nai', 193], ['ber', 'lag', 198], ['dxb', 'sin', 203, 'S$75.00'], ['mad', 'ruh', 208, ''], ['nai', 'bom', 213], ['cpt', 'dxb', 218], ['bom', 'tyo', 222, '¥12,400'], ['lon', 'bom', 228], ['sin', 'syd', 232, 'A$180'], ['ruh', 'sel', 236], ['dxb', 'ber', 241, '€86.00'], ['nai', 'sin', 246], ['sin', 'tyo', 251], ['bom', 'syd', 256], ['lag', 'dxb', 260], ['sel', 'syd', 264]].map(([a, b, t, c], i) => { const p = vec(...CITY[a]), q = vec(...CITY[b]), w = Math.acos(clamp(p[0] * q[0] + p[1] * q[1] + p[2] * q[2], -1, 1)); return { p, q, w, t, c, i, d: 22 + w * 12 }; });
const RAMP = ['#7ef0ff', '#66cfff', '#7fa8ff', '#9c8dff', '#b99bff', '#e39bff', '#ff8fd6', '#ff92a0', '#ffb070', '#ffd08a'].map(h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)));
const tint = t => { const x = clamp(t) * (RAMP.length - 1), i = Math.min(RAMP.length - 2, Math.floor(x)); return RAMP[i].map((v, k) => Math.round(lerp(v, RAMP[i + 1][k], x - i))); };
const B = 28, FILL = Array.from({ length: B }, (_, i) => tint(i / (B - 1)).join(','));
function drawGlobe(c, cx, cy, R, rot, tilt, f, dim, chips) {
  const cr = Math.cos(rot * D), sr = Math.sin(rot * D), ct = Math.cos(tilt * D), st = Math.sin(tilt * D);
  const pr = v => { const x = v[0] * cr - v[2] * sr, z = v[0] * sr + v[2] * cr; return [x, v[1] * ct - z * st, v[1] * st + z * ct]; };
  let g = c.createRadialGradient(cx, cy, R * .93, cx, cy, R * 1.42); g.addColorStop(0, 'rgba(122,96,255,.60)'); g.addColorStop(.12, 'rgba(110,84,255,.30)'); g.addColorStop(.45, 'rgba(92,60,255,.09)'); g.addColorStop(1, 'rgba(83,58,253,0)');
  c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R * 1.42, 0, 7); c.fill();
  g = c.createRadialGradient(cx - R * .35, cy - R * .5, R * .1, cx, cy, R); g.addColorStop(0, '#2b1c86'); g.addColorStop(.55, '#150c50'); g.addColorStop(.93, '#0d0736'); g.addColorStop(1, '#4b36c9'); c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.fill();
  // land, coloured by where it sits on the disc
  const far = new Path2D(), near = Array.from({ length: B * 2 }, () => new Path2D()), lim = 1.03;
  for (const v of DOTS) { const [x, y, z] = pr(v), X = cx + x * R, Y = cy - y * R; if (X < -9 || X > W + 9 || Y < -9 || Y > H + 9) continue; if (z < 0) { if (z > -.75) far.rect(X - .5, Y - .5, 1, 1); continue; } const k = clamp(Math.floor((x * .34 - y * .30 + .5) * lim * B), 0, B - 1), r = R * .0064 * (.45 + .55 * z); const p = near[k + (z < .35 ? B : 0)]; p.moveTo(X + r, Y); p.arc(X, Y, r, 0, 6.3); }
  c.fillStyle = 'rgba(140,125,255,.13)'; c.fill(far); near.forEach((p, i) => { c.fillStyle = `rgba(${FILL[i % B]},${(i < B ? .95 : .55) * dim})`; c.fill(p); });
  // payments in flight
  c.lineCap = 'round'; const land_ = [];
  for (const a of ARCS) {
    const u = (f - a.t) / a.d; if (u <= 0) continue; const h1 = smooth(clamp(u)), h0 = smooth(clamp(u - .62)), n = 46, hgt = .06 + a.w * .19, S = Math.sin(a.w);
    const at = s => { const k0 = Math.sin((1 - s) * a.w) / S, k1 = Math.sin(s * a.w) / S, l = 1 + hgt * Math.sin(Math.PI * s); return pr([0, 1, 2].map(j => (a.p[j] * k0 + a.q[j] * k1) * l)); };
    if (h0 < 1) {
      let P = at(h0); for (let j = 1; j <= n; j++) { const s = lerp(h0, h1, j / n), Q = at(s), hid = Q[2] < 0 && Math.hypot(Q[0], Q[1]) < 1; if (!hid) { const q = j / n, col = tint((a.i * .37) % 1 * .55 + s * .45).join(','); for (const [w, o] of [[R * .016, .16], [R * .0052, 1]]) { c.strokeStyle = `rgba(${col},${o * q})`; c.lineWidth = w; c.beginPath(); c.moveTo(cx + P[0] * R, cy - P[1] * R); c.lineTo(cx + Q[0] * R, cy - Q[1] * R); c.stroke(); } } P = Q; }
      if (u < 1 && (P[2] > 0 || Math.hypot(P[0], P[1]) > 1)) { const X = cx + P[0] * R, Y = cy - P[1] * R; g = c.createRadialGradient(X, Y, 0, X, Y, R * .05); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(.2, 'rgba(255,220,240,.7)'); g.addColorStop(1, 'rgba(180,150,255,0)'); c.fillStyle = g; c.fillRect(X - R * .05, Y - R * .05, R * .1, R * .1); }
    }
    const w = f - a.t - a.d; if (w >= 0) { const [x, y, z] = pr(a.q); if (z > .05) { const X = cx + x * R, Y = cy - y * R, e = outCubic(ramp(w, 0, 26)); c.strokeStyle = `rgba(255,255,255,${.8 * (1 - e)})`; c.lineWidth = R * .006; c.beginPath(); c.ellipse(X, Y, R * .085 * e, R * .085 * e * (.45 + .55 * z), Math.atan2(-y, x) + Math.PI / 2, 0, 7); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(X, Y, R * .0105, 0, 7); c.fill(); if (a.c && chips) land_.push([X, Y, w, a.c, z]); } }
  }
  return land_;
}
function drawTags(c, R, f, chips, tags) {
  for (const [X, Y, w, s, z] of tags) { // price tags where money lands
    const e = outExpo(ramp(w, 0, 12)), o = clamp(z * 5) * chips * (f > 178 && Math.abs(X - 578) < 330 ? clamp((Math.abs(Y - 322) - 46) / 14) : 1); if (e * o <= .01) continue; const sz = R * .047; c.font = `500 ${sz}px Inter`; const tw = c.measureText(s).width + sz * 1.5, th = sz * 1.95; c.save(); c.globalAlpha = o; c.translate(X, Y - sz * .75); c.scale(e, e); c.fillStyle = '#fff'; c.shadowColor = 'rgba(8,3,40,.55)'; c.shadowBlur = 16; c.beginPath(); c.roundRect(-tw / 2, -th, tw, th, th * .32); c.fill(); c.shadowBlur = 0; c.fillStyle = '#17142a'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 0, -th * .48); c.restore(); }
}

/* ---------- the number ---------- */
const NUM = '1900000000000', K = NUM.length, TOP = Math.log10(1.9e12), expo = f => TOP * (1 - (1 - ramp(f, 30, 92)) ** 1.6);
const APP = Array.from({ length: K }, (_, k) => { if (!k) return 28; for (let f = 28; f < 110; f += .25) if (expo(f) >= k - .3) return f; });
const COL = APP.map((s, k) => ({ s, l: Math.max(s + 9, 95 + (K - 1 - k)), d: +NUM[K - 1 - k], r: k > 10 ? (k === 11 ? 1 : 0) : 2 + (k * 7) % 3 }));
const roll = t => 1 - (1 - t) ** 2;
const FAM = 'Host', CW = .6, CC = .27;
export function sceneHook(root) {
  const night = el('<div style="inset:0;background:#080319"></div>'); root.append(night); const dk = canvas(root), glow = el('<div style="inset:0;background:radial-gradient(42% 52% at 50% 50%,#6a55ffb0 0,#4327e866 36%,#0000 74%)"></div>'); root.append(glow);
  const gr = el('<div style="overflow:hidden"></div>'), gc = canvas(gr); root.append(gr);
  const lt = el('<div style="overflow:hidden"></div>'), tl = el('<div></div>'); lt.append(tl); root.append(lt);
  const names = Object.keys(TILES), T = Array.from({ length: 34 }, (_, i) => { const e = tile(names[(i * 7 + 3) % names.length]); tl.append(e); const side = i % 2 ? 1 : -1, x = ((i * .382 + .13) % 1 - .5) * 1240; return { e, x, y: side * (235 + 110 * hash(i) - Math.abs(x) * .12), z: 330 + i * 96 }; });
  const cv = canvas(root), c = cv.getContext('2d'); fit(cv, 0, 0, W, H);
  const CAP = ['on', 'Stripe.', 'In', 'one', 'year.'].map(s => new Txt(root, s, { size: 40, ls: -.05, color: '#6f6a86' })), CAPX = [114, 118, 124, 128, 132];
  const T1 = ['195', 'countries.'].map(s => new Txt(root, s, { size: 84, ls: -.055, color: '#fff' })), T2 = ['135+', 'currencies.'].map(s => new Txt(root, s, { size: 84, ls: -.055, color: '#fff' }));
  const hand = el(`<div style="left:0;top:0"><div style="left:-26px;top:-9px;transform-origin:26px 9px">${POINT(118)}</div></div>`); root.append(hand);
  // measure the hole of a zero, so the camera can fly through it
  const m = document.createElement('canvas'); m.width = m.height = 600; const mc = m.getContext('2d', { willReadFrequently: true }); let hole;
  const measure = () => { mc.clearRect(0, 0, 600, 600); mc.font = `500 400px ${FAM}`; mc.textAlign = 'center'; mc.fillText('0', 300, 450); const d = mc.getImageData(0, 0, 600, 600).data, on = (x, y) => d[(y * 600 + x) * 4 + 3] > 128; let t = 0; while (!on(300, t)) t++; while (on(300, t)) t++; let b = t; while (!on(300, b)) b++; const y = (t + b) >> 1; let r = 300; while (!on(r, y)) r++; hole = { rx: (r - 300) / 400, ry: (b - t) / 800, y: (y - 450) / 400 }; };
  return f => {
    if (!hole) measure();
    const tap = f < 60; for (const e of [night, dk, glow]) e.style.display = tap ? '' : 'none';
    /* the button, and the shock that follows the tap */
    const press = ramp(f, 21, 25) - ramp(f, 26, 29), bs = lerp(1.62, 1, outCubic(ramp(f, -3, 22))) * (1 - .085 * smooth(clamp(press))), bw = 322 * bs, bh = 112 * bs;
    if (tap) { fit(dk, 0, 0, W, H, .6); paint(dk, [0, 0, W, H], { cx: 578, S: 230, ph: .5, a: 1.1, b: .1, k: .25, L: 15, soft: .45, streak: .12, blob: .12, t: f / 60, g: .02 - f * .0022, off: [0, .03, -.04, .02, .05, .03, 0] }, PAL.iris); dk.style.opacity = lerp(.50, .30, ramp(f, 1, 24)); glow.style.opacity = lerp(.7, 1.25, ramp(f, 1, 26)); }
    const grow = (e, a, b, r0) => { const q = outExpo(ramp(f, a, b)), w = lerp(bw, W + 40, q), h = lerp(bh, H + 40, q); rect(e, 578 - w / 2, 325 - h / 2, 578 + w / 2, 325 + h / 2); e.style.borderRadius = lerp(r0, 30, q) + 'px'; return [578 - w / 2, 325 - h / 2, w, h]; };
    gr.style.display = f >= 28 && f < 62 ? '' : 'none'; if (f >= 28 && f < 62) { const [x, y, w, h] = grow(gr, 27, 48, 28 * bs); fit(gc, 0, 0, w, h, .7); paint(gc, [x, y, x + w, y + h], { cx: 578, S: 270, ph: .5, a: .5, b: .3, k: .5, L: 7, soft: .02, streak: .10, t: f / 40, g: .62 - (f - 28) * .02 }); }
    const [lx, ly] = grow(lt, 33, 58, 28 * bs); css(tl, { left: -lx + 'px', top: -ly + 'px' }); lt.style.background = f < 33 ? '#fff' : '#f5f3ff'; lt.style.boxShadow = f < 28 ? '0 0 12px #d8d2ff,0 0 38px #8b7dff' : 'none';
    lt.style.display = f < 172 ? '' : 'none';
    // hand: sweeps in on an arc, taps, gets out of the way
    hand.style.display = f < 47 ? '' : 'none'; if (f < 47) { const u = outCubic(ramp(f, -6, 21)), o = ramp(f, 29, 46) ** 2; hand.style.transform = `translate(${lerp(985, 664, u) + 420 * o}px,${lerp(720, 352, 1 - (1 - ramp(f, -6, 21)) ** 2.4) + 460 * o}px) scale(${(1 - .07 * clamp(press)) * (1 + .5 * o)})`; hand.firstElementChild.style.transform = `rotate(${lerp(34, -8, u) + 24 * o}deg)`; }
    /* tiles rush past the camera, settle, then rush again as we dive */
    const dive = ramp(f, 134, 168), zc = 2500 * (1 - Math.exp(-Math.max(0, f - 32) / 25)) + 3.2 * Math.max(0, f - 32) + 1500 * dive ** 2.6;
    T.forEach(t => { const dz = t.z - zc, on = f >= 32 && f < 170 && dz > 120 && dz < 2100; t.e.style.display = on ? '' : 'none'; if (!on) return; const s = 560 / dz; place(t.e, 578 + t.x * s, 325 + t.y * s, s * .74); t.e.style.opacity = clamp((2100 - dz) / 900) * lerp(1, .8, ramp(f, 80, 107)); t.e.style.zIndex = 9000 - Math.round(dz); });
    /* number */
    c.setTransform(SC, 0, 0, SC, 0, 0); c.clearRect(0, 0, W, H);
    const Z = Math.exp(Math.log(95) * dive ** 2.5) * (1 + .00035 * Math.max(0, f - 107));
    if (f < 172) {
      const G = COL.map(o => o.s <= 28 ? 1 : smooth(ramp(f, o.s, o.s + 3.5))); let u = CW; for (let k = 0; k < K; k++) { u += CW * G[k]; if (k % 3 === 0 && k) u += CC * G[k]; }
      const cap = key(f, [[28, 50], [38, 168], [52, 190], [80, 190]]), F0 = Math.min(cap, 1036 / u), F = (F0 - 9 * smooth(ramp(F0, cap * .8, cap)) * (f < 40 ? 0 : 1)) * (f < 28 ? bs : 1) * (1 + .075 * (1 - outExpo(ramp(f, 107, 125))) * (f >= 107 ? 1 : 0));
      const soft = ramp(f, 58, 78); if (soft > 0 && Z < 3) { c.save(); c.translate(578, 325); c.scale(1, .22); const g = c.createRadialGradient(0, 0, 200, 0, 0, 640); g.addColorStop(0, `rgba(245,243,255,${.93 * soft})`); g.addColorStop(.7, `rgba(245,243,255,${.8 * soft})`); g.addColorStop(1, 'rgba(245,243,255,0)'); c.fillStyle = g; c.fillRect(-650, -650, 1300, 1300); c.restore(); }
      const slide = f < 28 ? 1 : 1 - outExpo(ramp(f, 28, 40)), base = 325 + F * .345; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.font = `500 ${F}px ${FAM}`;
      let x = 578 + u * F / 2 + slide * 46 * bs, zx = 578; // laid out from the right
      const P = []; for (let k = 0; k < K; k++) { const w = CW * G[k] * F; if (k % 3 === 0 && k) { x -= CC * G[k] * F; P.push([',', x + CC * G[k] * F / 2, G[k], 0]); } x -= w; if (G[k] > 0) P.push([k, x + w / 2, G[k], 1]); if (k === 7) zx = x + w / 2; } x -= CW * F; P.push(['$', x + CW * F / 2, 1, 0]);
      const cx = lerp(578, zx, smooth(ramp(f, 134, 150))), hy = base + hole.y * F, cy = lerp(325, hy, smooth(ramp(f, 134, 150)));
      c.save(); c.translate(578, 325); c.scale(Z, Z); c.translate(-cx, -cy);
      if (f >= 134) { c.restore(); globe(f, 578 + (zx - cx) * Z, 325 + (hy - cy) * Z, (hole.rx * F + F * .012) * Z, (hole.ry * F + F * .012) * Z); c.save(); c.translate(578, 325); c.scale(Z, Z); c.translate(-cx, -cy); }
      // light travels through the digits while they spin
      const lg = f < 28 ? '#17142a' : (() => { const p = lerp(-.4, 1.7, ramp(f, 34, 122)), g = c.createLinearGradient(578 - 560, 0, 578 + 560, 90); [[-.42, '#1b1830'], [-.26, '#3f22d8'], [-.12, '#7f70ff'], [0, '#ff7fc4'], [.10, '#ff9c3f'], [.24, '#5b43fb'], [.40, '#1b1830']].forEach(([d, col]) => g.addColorStop(clamp(p + d), col)); return g; })();
      c.fillStyle = lg;
      for (const [k, X, g, dig] of P) { c.save(); c.translate(X, base); if (g < 1) { c.translate(0, -F * .34); c.scale(g, g); c.translate(0, F * .34); }
        if (!dig) c.fillText(k, 0, 0); else { const o = COL[k], pos = (o.d + (10 * o.r + (k ? 0 : 1)) * (1 - roll(ramp(f, Math.max(o.s, 34), o.l)))), v = pos - o.d, fast = v > 1.7, i = fast ? Math.round(pos) : Math.floor(pos), t = fast ? 0 : smooth(pos - i); if (t < .002 || t > .998) c.fillText(Math.round(pos) % 10, 0, 0); else { c.beginPath(); c.rect(-F * .4, -F * .83, F * .8, F * .97); c.clip(); c.fillText(i % 10, 0, t * F * .97); c.fillText((i + 1) % 10, 0, (t - 1) * F * .97); } }
        c.restore(); }
      if (f < 28) { c.textAlign = 'right'; c.fillText('Pay', x - 8 * bs, base); }
      c.restore();
      const hit = ramp(f, 107, 129); if (hit > 0 && hit < 1) { const q = outExpo(hit), w = lerp(1040, 1900, q), h = lerp(150, 1180, q), g = c.createLinearGradient(0, 0, W, H); ['#533afd', '#a99fff', '#ff7fc4', '#ff9c3f', '#ffdcc9'].forEach((k, i) => g.addColorStop(i / 4, k)); c.strokeStyle = g; c.lineWidth = 34 * (1 - hit); c.beginPath(); c.roundRect(578 - w / 2, 325 - h / 2, w, h, 40); c.stroke(); }
      const cw = CAP.reduce((s, t) => s + t.w + 11, -11) * 1; let q = 578 - cw / 2; CAP.forEach((t, i) => { t.op(f >= CAPX[i] && Z < 14 ? 1 : 0); t.at(578 + (q - cx) * Z, 325 + (430 - cy) * Z, Z); q += t.w + 11; });
    } else { CAP.forEach(t => t.op(0)); globe(f); }
    // words over the globe
    const line = (L, y, on, off, a) => { const w = L.reduce((s, t) => s + t.w + 22, -22), z = 1 + .0009 * (f - on); let q = 578 - w * z / 2; L.forEach((t, i) => { t.op(f >= on + i * a && f < off ? 1 : 0); t.at(q, y, z); q += (t.w + 22) * z; }); };
    line(T1, 352, 187, 240, 5); line(T2, 352, 240, 308, 5);
  };
  function globe(f, hx, hy, rx, ry) {
    const dive = ramp(f, 284, 318), full = rx === undefined; c.save(); if (!full) { c.globalAlpha = ramp(f, 134, 139); c.beginPath(); c.ellipse(hx, hy, rx, ry, 0, 0, 7); c.clip(); }
    const bg = c.createRadialGradient(578, 330, 60, 578, 330, 760); bg.addColorStop(0, '#1d1169'); bg.addColorStop(.55, '#0d0739'); bg.addColorStop(1, '#070320'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    const R0 = 306 + .22 * (f - 170), R = (full ? R0 : R0 * (1 - Math.exp(-rx * .74 / R0))) * Math.exp(1.35 * dive ** 2.1);
    const rot = -62 + 118 * outCubic(ramp(f, 134, 236)) + .32 * Math.max(0, f - 170) - 6 * dive ** 2, t = lerp(8, 19, smooth(ramp(f, 140, 230))) + 12 * smooth(dive);
    const show = full ? 1 - ramp(f, 296, 301) : 0, tags = drawGlobe(c, full ? 578 : lerp(hx, 578, ramp(f, 150, 170)), full ? 330 : lerp(hy, 330, ramp(f, 150, 170)), R, rot, t, f, lerp(1, .9, ramp(f, 180, 190)) + 0.1 * dive, show);
    if (f >= 184 && f < 312) { const g = c.createRadialGradient(0, 0, 40, 0, 0, 380), o = ramp(f, 184, 192) * (1 - ramp(f, 300, 311)); g.addColorStop(0, `rgba(12,6,52,${.6 * o})`); g.addColorStop(.6, `rgba(12,6,52,${.42 * o})`); g.addColorStop(1, 'rgba(12,6,52,0)'); c.save(); c.translate(578, 326); c.scale(1, .28); c.fillStyle = g; c.fillRect(-400, -400, 800, 800); c.restore(); }
    drawTags(c, R, f, show, tags);
    // the light of the next scene rises out of the planet
    const up = ramp(f, 302, 319) ** 2.6; if (up > 0) { const r = 60 + 1500 * up, g = c.createRadialGradient(578, 330, 0, 578, 330, r); g.addColorStop(0, `rgba(150,136,255,${clamp(up * 3)})`); g.addColorStop(.5, `rgba(96,72,255,${clamp(up * 2.2)})`); g.addColorStop(1, 'rgba(60,34,216,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H); }
    c.restore();
  }
}
