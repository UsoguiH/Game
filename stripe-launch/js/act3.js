// The Pay tile lands in a checkout that builds itself, gets paid, and the first sale becomes the first million (513 frames)
import { el, css, key, ramp, clamp, lerp, smooth, outCubic, rect } from './util.js';
import { paint, PAL } from './gradient.js';
import { Txt, canvas, fit, SC } from './kit.js';
import { ico } from './tiles.js';
import { POINT, GRAB, chip } from './hands.js';
const outExpo = t => t >= 1 ? 1 : 1 - 2 ** (-10 * t), W = 1156, H = 650.25, hash = n => { const x = Math.sin(n * 91.7 + 4.1) * 43758.5453; return x - Math.floor(x); };
const IC = (n, s, c, st = '') => ico(n, s, c).replace('"></span>', `;${st}"></span>`);

export function sceneCheckout(root) {
  root.style.background = 'var(--bg)';
  const grid = el('<div style="inset:-300px;background-image:radial-gradient(circle,#b9b3dd 1.1px,#0000 1.5px),radial-gradient(circle,#b9b3dd 1.1px,#0000 1.5px);background-size:63.7px 64px;background-position:20px 3px,51.8px 35px"></div>'); root.append(grid);
  const halo = el('<div style="left:128px;top:60px;width:900px;height:560px;border-radius:50%;background:radial-gradient(closest-side,#8f7bff66,#ffb0dc33 55%,#0000)"></div>'); root.append(halo);
  const eye = el('<div style="inset:0;perspective:1500px;perspective-origin:50% 50%"></div>'), box = el('<div style="left:148px;top:92px;width:860px;height:466px;transform-style:preserve-3d"></div>'); const cam = el('<div style="inset:0;transform-origin:776px 502px"></div>'); root.append(cam); cam.append(eye); eye.append(box);
  const f1 = 'font-family:Inter;letter-spacing:-.025em;color:#1b1830;white-space:nowrap;', pay = (l, name, w, dark) => `<div style="left:0;top:0;width:188px;height:48px;border-radius:9px;background:${dark ? '#0b0914' : '#fff'};${dark ? '' : 'box-shadow:inset 0 0 0 1.5px #dcd8ec'}"><div style="left:${94 - w / 2}px;top:0;width:${w}px;height:48px;display:grid;place-items:center">${IC(name, w, dark ? '#fff' : '#1b1830', 'height:48px')}</div></div>`;
  // part: x, y, w, h, html, [from: dx, dy, dz, rx, ry], first frame
  const P = [
    [0, 0, 860, 466, '<div style="inset:0;border-radius:24px;background:#fff;box-shadow:0 40px 90px #2a13a830,0 6px 20px #2a13a81c"></div>', [0, 90, -260, 0, 0], 1],
    [0, 0, 396, 466, '<div style="inset:0;border-radius:24px 0 0 24px;background:url(assets/img/headphones.jpg) 66% 50%/auto 118%"></div>', [-300, -60, 300, 0, 34], 5],
    [24, 24, 92, 34, `<div style="inset:0;border-radius:17px;background:#fff;font:500 14px/34px Inter;letter-spacing:-.02em;text-align:center;color:#1b1830">New drop</div>`, [-260, -240, 520, 0, 0], 17],
    [24, 396, 220, 46, `<div style="inset:0;border-radius:12px;background:#17142ae0;color:#fff;font:500 15px/46px Inter;letter-spacing:-.02em"><div style="left:16px;white-space:nowrap">★ 4.9 &nbsp;·&nbsp; 2,318 reviews</div></div>`, [-240, 260, 560, 0, 0], 21],
    [432, 34, 392, 62, `<div style="${f1}font-size:27px;font-weight:600;left:0;top:0;line-height:30px">Studio headphones</div><div style="${f1}font-size:16px;left:0;top:35px;color:#85809a">Matte black · Qty 1</div><div style="${f1}font-size:27px;font-weight:600;right:0;top:0;line-height:30px">$249.00</div>`, [260, -260, 420, -30, 0], 9],
    [432, 122, 188, 48, pay(0, 'applepay', 58, true), [330, -90, 640, 0, -40], 13],
    [636, 122, 188, 48, pay(0, 'googlepay', 62, false), [430, -60, 480, 0, -40], 16],
    [432, 186, 392, 20, `<div style="left:0;top:10px;width:118px;height:1.5px;background:#e4e0f2"></div><div style="right:0;top:10px;width:118px;height:1.5px;background:#e4e0f2"></div><div style="left:0;right:0;text-align:center;font:500 13.5px/20px Inter;letter-spacing:-.02em;color:#85809a">or pay with card</div>`, [300, 0, 260, 0, 0], 20],
    [432, 220, 392, 52, `<div style="inset:0;border-radius:10px 10px 0 0;box-shadow:inset 0 0 0 1.5px #dcd8ec;background:#fff"><div style="${f1}font:500 17px/52px Inter;left:18px"><span class="num"></span></div><div style="right:14px;top:0;height:52px;display:flex;gap:8px;align-items:center">${IC('visa', 34, '#1434cb', 'height:34px')}${IC('mastercard', 28, '#eb5a1b', 'height:28px')}${IC('americanexpress', 24, '#016fd0', 'height:24px')}</div></div>`, [420, 40, 560, 0, -34], 24],
    [432, 270.5, 197, 52, `<div style="inset:0;border-radius:0 0 0 10px;box-shadow:inset 0 0 0 1.5px #dcd8ec;background:#fff"><div style="${f1}font:500 17px/52px Inter;left:18px"><span class="exp"></span></div></div>`, [300, 220, 420, 24, 0], 28],
    [627.5, 270.5, 196.5, 52, `<div style="inset:0;border-radius:0 0 10px 0;box-shadow:inset 0 0 0 1.5px #dcd8ec;background:#fff"><div style="${f1}font:500 17px/52px Inter;left:18px"><span class="cvc"></span></div></div>`, [480, 260, 620, 24, 0], 31],
    [432, 340, 392, 26, `<div style="${f1}font:500 16px/26px Inter;left:0;color:#85809a">Total due today</div><div style="${f1}font:600 18px/26px Inter;right:0">$249.00</div>`, [260, 260, 340, 0, 0], 35],
    [432, 382, 392, 56, '<div class="slot" style="inset:0;border-radius:12px;box-sizing:border-box;border:2px dashed #b3a8ff;background:#f3f0ff"></div>', [320, 320, 520, 0, 0], 39]];
  const it = P.map(([x, y, w, h, html, from, at], i) => { const e = el(`<div style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${html}</div>`); box.append(e); return { e, from, at, i }; });
  const slot = box.querySelector('.slot'), num = box.querySelector('.num'), exp = box.querySelector('.exp'), cvc = box.querySelector('.cvc');
  // the button that grows from the tile
  const btn = el('<div style="left:0;top:0;overflow:hidden;background:#533afd"></div>'), sheen = canvas(btn), lab = new Txt(btn, 'Pay $249.00', { size: 21, font: 'Inter', weight: 500, ls: -.03, color: '#fff' }), done = new Txt(btn, 'Paid', { size: 23, font: 'Inter', weight: 600, ls: -.03, color: '#fff' });
  const spin = el('<svg viewBox="0 0 24 24" width="26" height="26" style="position:absolute"><circle cx="12" cy="12" r="9" fill="none" stroke="#ffffff55" stroke-width="2.6"/><path d="M12 3a9 9 0 019 9" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></svg>'), tick = el('<svg viewBox="0 0 24 24" width="28" height="28" style="position:absolute"><path d="M4.500 12.800l5 5L19.500 7" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/></svg>');
  btn.append(spin, tick); cam.append(btn); const cf = canvas(cam), cx = cf.getContext('2d'); fit(cf, 0, 0, W, H);
  const drag = el(`<div>${chip('#a99fff', '#6a59ff', '#2a2270')}</div>`), hg = el(`<div style="left:-32px;top:-30px;transform-origin:32px 30px">${GRAB(66)}</div>`), hp = el(`<div style="left:-15px;top:-5px;transform-origin:15px 5px">${POINT(68)}</div>`), hand = el('<div style="left:0;top:0"></div>'); hand.append(drag, hg, hp); cam.append(hand);
  const wash = el('<div style="overflow:hidden"></div>'), world = el(`<div style="left:0;top:0;width:${W}px;height:${H}px;overflow:hidden"></div>`); wash.append(world); const earn = sceneEarn(world), wc = canvas(wash); root.append(wash);
  const type = (s, f, a, d) => s.slice(0, Math.max(0, Math.floor((f - a) / d)));
  return f => {
    const t = outExpo(ramp(f, -6, 92)), back = Math.sin((f - 60) / 40) * ramp(f, 60, 110), kick = f >= 84 ? Math.exp(-(f - 84) / 7) * Math.sin((f - 84) / 3.2) : 0;
    box.style.transform = `translateZ(${lerp(-240, 0, t) - 26 * kick}px) rotateX(${lerp(56, 0, t) + .9 * back}deg) rotateY(${lerp(-16, 0, t) + 1.2 * back}deg) rotateZ(${lerp(-34, 0, t)}deg)`;
    const open = (u => u < .5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2)(ramp(f, 186, 232)), beat = smooth(ramp(f, 135, 141)) * (1 - smooth(ramp(f, 141, 172))), push = 1 + .19 * smooth(ramp(f, 86, 214)) + .03 * beat; cam.style.transform = `scale(${push * (1 + .5 * open)})`;
    grid.style.transform = `translate(${lerp(-70, 0, t)}px,${lerp(46, 0, t)}px) scale(${lerp(1.22, 1, t)})`;
    for (const { e, from, at } of it) { const q = 1 - outExpo(ramp(f, at, at + 38)), on = f >= at; e.style.display = on ? '' : 'none'; if (on) e.style.transform = `translate3d(${from[0] * q}px,${from[1] * q}px,${from[2] * q + .3}px) rotateX(${from[3] * q}deg) rotateY(${from[4] * q}deg)`; }
    num.textContent = type('4242 4242 4242 4242', f, 52, 1.35); exp.textContent = type('08 / 29', f, 76, 1.5); cvc.textContent = type('•••', f, 88, 3);
    slot.style.display = f < 85 ? '' : 'none'; slot.style.borderColor = f > 66 ? '#533afd' : '#b3a8ff';
    /* hand: carries the tile in from the right, lets go, taps */
    const bx = 148 + 432 + 196, by = 92 + 382 + 28, closed = f < 84; hand.style.display = f < 190 && f >= 30 ? '' : 'none';
    const u = 1 - (1 - ramp(f, 30, 83)) ** 3, tilt = lerp(-26, 0, u) - 7 * Math.sin(u * Math.PI);
    const hx = closed ? lerp(1290, bx, u) : key(f, [[84, bx + 12], [98, bx + 92], [110, bx + 88], [134, bx + 96], [154, bx + 130], [190, bx + 520]]), hy = closed ? lerp(300, by, u) - 90 * Math.sin(u * Math.PI) * (1 - u) : key(f, [[84, by + 8], [98, by + 30], [108, by + 12], [111, by + 10], [116, by + 16], [134, by + 26], [154, by + 48], [190, by + 280]]);
    const pr = clamp(ramp(f, 106, 110) - ramp(f, 111, 115)); hand.style.transform = `translate(${hx}px,${hy}px)`;
    drag.style.display = hg.style.display = closed ? '' : 'none'; hp.style.display = closed ? 'none' : ''; hg.style.transform = `translate(12px,16px) rotate(${tilt}deg)`; drag.style.transform = `rotate(${tilt * .7}deg)`; hp.style.transform = `rotate(${lerp(10, -10, ramp(f, 84, 104))}deg) scale(${1 - .08 * pr})`;
    /* tile → button → spinner → paid */
    btn.style.display = f >= 84 && f < 200 ? '' : 'none';
    if (f >= 84) {
      const q = outExpo(ramp(f, 84, 102)), pop = .06 * beat, green = outCubic(ramp(f, 135, 144)), sc = 1 - .045 * smooth(pr) + pop, w = lerp(62, 392, q) * sc, h = lerp(62, 56, q) * sc, dx = -2.2 * back, paid = f >= 137;
      rect(btn, bx - w / 2 + dx, by - h / 2, bx + w / 2 + dx, by + h / 2); btn.style.borderRadius = lerp(15, 12, q) + 'px'; const g = Math.max(1 - ramp(f, 84, 112), paid ? 1 - ramp(f, 137, 205) : 0); btn.style.boxShadow = `0 0 ${14 + 30 * g}px ${paid ? '#19c99a' : '#7f70ff'}${g > .02 ? 'cc' : '55'},0 0 ${110 * g}px ${paid ? '#2fdca5' : '#6a59ff'}`;
      fit(sheen, 0, 0, w, h); paint(sheen, [0, 0, 392, 90], { cx: 190, S: 90, ph: .5, a: 0, k: .8, L: 2.4, soft: .45, streak: .16, blob: .1, t: f / 50, off: [0, .04, -.05, .05, 0, .03, 0], g: .38 - (f - 84) * .004 }, PAL.badge); sheen.style.opacity = .8 * ramp(f, 86, 96) * (1 - green); btn.style.background = green > 0 ? `radial-gradient(circle at 50% 50%,#12b98a ${green * 112 - 12}%,#533afd ${green * 112}%)` : '#533afd';
      lab.mid(w / 2, h / 2 + 7.4).op(f >= 88 && f < 112 ? 1 : 0); const sp = f >= 113 && !paid; spin.style.display = sp ? '' : 'none'; spin.style.left = w / 2 - 13 + 'px'; spin.style.top = h / 2 - 13 + 'px'; spin.style.transform = `rotate(${(f - 113) * 15}deg)`;
      done.at(w / 2 - 10, h / 2 + 8).op(paid ? 1 : 0); tick.style.display = paid ? '' : 'none'; tick.style.left = w / 2 - 46 + 'px'; tick.style.top = h / 2 - 14 + 'px'; tick.firstElementChild.style.strokeDashoffset = 1 - outCubic(ramp(f, 137, 155));
    }
    /* burst */
    cx.setTransform(SC, 0, 0, SC, 0, 0); cx.clearRect(0, 0, W, H);
    for (const [a, k, n, c0] of [[84, 0, 22, ['#a99fff', '#7f70ff', '#533afd', '#ffb8e0']], [137, 40, 60, ['#2fdca5', '#533afd', '#ff9c3f', '#ff7fc4', '#a99fff']]]) { const v = f - a, D = k ? 72 : 34; if (v < 0 || v > D) continue; for (let i = 0; i < n; i++) { const an = i / n * 6.283 + hash(i + k) * .4, sp = 90 + 330 * hash(i + k + 9), d = outExpo(v / D) * sp, x = bx + Math.cos(an) * (150 * (k ? 1 : .3) + d), y = by + Math.sin(an) * (22 + d * .8) + (k ? .035 : .09) * v * v, s = (1 - v / D) * (5 + 6 * hash(i + k + 3)) * (k ? outCubic(ramp(v, 0, 5)) : 1); cx.save(); cx.translate(x, y); cx.rotate(an + v * .12 * (i % 2 ? 1 : -1)); cx.fillStyle = c0[i % c0.length]; cx.beginPath(); cx.roundRect(-s, -s * .45, s * 2, s * .9, s * .3); cx.fill(); cx.restore(); } }
    /* the paid button is a window: it opens until the chart behind it is the whole picture, so there is no cut */
    const fill = outCubic(ramp(f, 177, 195)); wash.style.display = fill > 0 ? '' : 'none';
    if (fill > 0) {
      const w = lerp(392 * push, W, open) * fill, h = lerp(56 * push, H, open), x = lerp(bx, W / 2, open), y = lerp(by, H / 2, open), z = lerp(.47, 1, open), veil = 1 - smooth(ramp(f, 189, 203));
      rect(wash, x - w / 2, y - h / 2, x + w / 2, y + h / 2); wash.style.borderRadius = lerp(14, 0, open ** 2) + 'px'; wash.style.boxShadow = `0 0 ${70 * Math.sin(Math.PI * open)}px rgba(106,89,255,.75)`;
      earn(f); world.style.transform = `translate(${w / 2 - W / 2}px,${h / 2 - H / 2}px) scale(${z})`;
      wc.style.display = veil > 0 ? '' : 'none'; if (veil > 0) { fit(wc, 0, 0, w, h, .7); wc.style.opacity = veil; paint(wc, [x - w / 2, y - h / 2, x + w / 2, y + h / 2], { cx: 578, S: 260, ph: .5, a: .4, b: .3, k: .45, L: 7, soft: .02, streak: .1, t: f / 40, g: .30 - (f - 177) * .002 }); }
    }
  };
}

/* ---------- first sale → first million ---------- */
export function sceneEarn(root) {
  root.style.background = '#0a0428';
  const cv = canvas(root), c = cv.getContext('2d'); fit(cv, 0, 0, W, H);
  const img = Object.fromEntries(['headphones', 'coffee', 'ceramic', 'lamp', 'plant', 'watch', 'store', 'grocery'].map(n => { const i = new Image(); i.src = `assets/img/${n}.jpg`; return [n, i]; }));
  const money = new Txt(root, '$249', { size: 114, ls: -.035, weight: 500, color: '#fff' }), A = ['First', 'sale.'].map(s => new Txt(root, s, { size: 58, ls: -.055, color: '#b8aeff' })), Bm = ['First', 'million.'].map(s => new Txt(root, s, { size: 58, ls: -.055, color: '#fff' }));
  const WX = 5200, WY = 3000, yv = x => { const e = 3.6; return (Math.exp(e * x) - 1) / (Math.exp(e) - 1) + .012 * Math.sin(x * 34) * (.4 + x) + .008 * Math.sin(x * 71 + 1) * (.3 + x); };
  const EV = [[.075, 'headphones', 'Studio headphones', '+$249.00'], [.15, 'coffee', 'Coffee, Dublin', '+€4.50'], [.215, 'ceramic', 'Clay set, Kyoto', '+¥9,800'], [.285, null, 'New subscriber', '+$29/mo'], [.35, 'lamp', 'Desk lamp, Berlin', '+€129.00'], [.41, 'plant', 'Aloe, São Paulo', '+R$84'], [.47, null, 'Invoice paid', '+$12,400'], [.53, 'watch', 'Smart watch, Riyadh', '+SAR 799'], [.59, null, 'Payout sent', '$48,210'], [.65, 'store', 'In-store, London', '+£310'], [.71, null, 'New subscriber', '+$99/mo'], [.77, 'grocery', 'Groceries, Lagos', '+₦18,200'], [.805, null, 'Invoice paid', '+$36,000'], [.89, 'headphones', 'Studio headphones', '+$249.00']];
  const Bk = ['First', 'ten', 'thousand.'].map(s => new Txt(root, s, { size: 58, ls: -.055, color: '#d6cfff' }));
  // how far along the line is: flows, gathers speed into the million (429), then glides
  const HIT = 429, OUT = 487, END = 513, head = f => f < HIT ? .035 + .22 * outCubic(ramp(f, 208, 325)) + .505 * ramp(f, 208, HIT) ** 1.9 : .76 + .085 * outCubic(ramp(f, HIT, END)) + .05 * ramp(f, OUT, END) ** 2.4;
  const born = EV.map(([x]) => { let q = 208; while (q < END && head(q) < x) q += .25; return q; });
  return f => {
    c.setTransform(SC, 0, 0, SC, 0, 0); const bg = c.createRadialGradient(820, 260, 40, 700, 330, 900); bg.addColorStop(0, '#2a1896'); bg.addColorStop(.5, '#120851'); bg.addColorStop(1, '#080322'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    // the head of the line drives everything; the camera backs off as the numbers grow
    const h = head(f), zm = lerp(1.05, .36, smooth(ramp(f, 226, 450)) ** .9) - .03 * ramp(f, 400, END), sx = lerp(520, 905, smooth(ramp(f, 212, 400))), sy = lerp(400, 176, smooth(ramp(f, 232, 440))) - 330 * ramp(f, OUT, END) ** 2.6;
    const hx = h * WX, hy = yv(h) * WY, X = x => sx + (x * WX - hx) * zm, Y = x => sy - (yv(x) * WY - hy) * zm, x0 = Math.max(0, h - (sx + 60) / (WX * zm)), N = 220;
    const gs = 260 * zm, k0 = Math.floor((hx - sx / zm) / 260); c.lineWidth = 1; for (let i = 0; i < W / gs + 2; i++) { const x = sx + ((k0 + i) * 260 - hx) * zm; c.fillStyle = `rgba(150,135,255,${.10 * clamp(gs / 90)})`; c.fillRect(x, 0, 1, H); } const j0 = Math.floor((hy + (sy - H) / zm) / 260); for (let j = 0; j < H / gs + 2; j++) c.fillRect(0, sy - ((j0 + j) * 260 - hy) * zm, W, 1);
    const path = new Path2D(); for (let i = 0; i <= N; i++) { const x = lerp(x0, h, i / N); path[i ? 'lineTo' : 'moveTo'](X(x), Y(x)); }
    const area = new Path2D(path); area.lineTo(sx, H + 20); area.lineTo(X(x0), H + 20); area.closePath(); let g = c.createLinearGradient(0, sy - 20, 0, H); g.addColorStop(0, 'rgba(140,110,255,.50)'); g.addColorStop(1, 'rgba(83,58,253,.02)'); c.fillStyle = g; c.fill(area);
    g = c.createLinearGradient(X(x0), 0, sx, 0); [[0, '#533afd'], [.45, '#8f7bff'], [.72, '#ff7fc4'], [.92, '#ffab6b'], [1, '#fff1e2']].forEach(([a, b]) => g.addColorStop(a, b)); c.strokeStyle = g; c.lineJoin = c.lineCap = 'round'; for (const [w, o] of [[34, .10], [17, .20], [6.5, 1]]) { c.globalAlpha = o; c.lineWidth = w; c.stroke(path); } c.globalAlpha = 1;
    const r = 58 + 5 * Math.sin(f / 4); g = c.createRadialGradient(sx, sy, 0, sx, sy, r); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.14, 'rgba(255,236,220,.95)'); g.addColorStop(.3, 'rgba(255,170,150,.42)'); g.addColorStop(1, 'rgba(255,127,196,0)'); c.fillStyle = g; c.fillRect(sx - r, sy - r, r * 2, r * 2);
    if (f >= HIT) { const q = Math.exp(-(f - HIT) / 11); c.fillStyle = `rgba(150,120,255,${.42 * q})`; c.fillRect(0, 0, W, H); }
    for (const d of [0, 7, 14]) { const q = ramp(f, HIT + d, HIT + 46 + d); if (q > 0 && q < 1) { c.strokeStyle = `rgba(255,214,190,${(1 - q) * .9})`; c.lineWidth = 16 * (1 - q); c.beginPath(); c.arc(sx, sy, 900 * outExpo(q), 0, 7); c.stroke(); } }
    // each payment pops as the line passes it
    EV.forEach(([x, im, a, b], i) => { if (h < x) return; const e = outExpo(ramp(f, born[i], born[i] + 24)), px = X(x), py = Y(x), S = lerp(1.12, .72, smooth(ramp(f, 226, 450))); if (px < -260 || e <= .01) return;
      const w = 226, hh = 58, up = i % 2 ? 1 : -1, oy = up < 0 ? -30 : 30; c.fillStyle = '#fff'; c.beginPath(); c.arc(px, py, 6 * e * S, 0, 7); c.fill(); c.save(); c.translate(px, py + oy * S); c.scale(e * S, e * S); if (up < 0) c.translate(-w * .82, -hh); else c.translate(-w * .12, 0);
      c.shadowColor = 'rgba(5,0,40,.5)'; c.shadowBlur = 26; c.shadowOffsetY = 12; c.fillStyle = '#fff'; c.beginPath(); c.roundRect(0, 0, w, hh, 15); c.fill(); c.shadowColor = 'transparent';
      c.save(); c.beginPath(); c.roundRect(9, 9, 40, 40, 9); c.clip(); if (im) { const I = img[im], q = Math.min(I.width, I.height), ox = im === 'headphones' ? I.width - q : (I.width - q) / 2; c.drawImage(I, ox, (I.height - q) / 2, q, q, 9, 9, 40, 40); } else { c.fillStyle = '#533afd'; c.fillRect(9, 9, 40, 40); c.strokeStyle = '#fff'; c.lineWidth = 3.4; c.beginPath(); c.moveTo(20, 30); c.lineTo(27, 37); c.lineTo(39, 22); c.stroke(); } c.restore();
      c.textBaseline = 'alphabetic'; c.textAlign = 'left'; c.fillStyle = '#7a758f'; c.font = '500 13px Inter'; c.fillText(a, 59, 25); c.fillStyle = '#17142a'; c.font = '600 17px Inter'; c.fillText(b, 59, 45); c.restore(); });
    // the total
    const n = f < HIT ? Math.round(249 * (1e6 / 249) ** (ramp(f, 240, HIT) ** .92)) : 1e6; money.e.textContent = '$' + n.toLocaleString('en-US'); const z = 1 + .10 * (1 - outExpo(ramp(f, HIT, HIT + 34))) * (f >= HIT ? 1 : 0), lead = -170 * ramp(f, OUT, END) ** 2.4;
    money.at(62 + lead, 150, z); money.e.style.fontVariantNumeric = 'tabular-nums';
    const row = (L, on, off) => { let q = 66 + lead; L.forEach((t, i) => { t.op(f >= on + i * 5 && f < off ? 1 : 0); t.at(q, 214); q += t.w + 14; }); }; row(A, 218, 323); row(Bk, 323, HIT); row(Bm, HIT, 999);
  };
}
