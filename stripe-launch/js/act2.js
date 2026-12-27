// Search panel → checkout editor → claims → CTA → sign-off  (frames 524–1222)
import { el, css, key, ramp, clamp, lerp, smooth, outCubic, rect, mixHex } from './util.js';
import { paint, PAL } from './gradient.js';
import { Txt, canvas, fit } from './kit.js';
import { word, ico } from './tiles.js';
import { mv } from './motion.js';
import { POINT, GRAB, chip } from './hands.js';

const MAG = '<svg viewBox="0 0 24 24" style="position:absolute;inset:0;width:100%;height:100%"><circle cx="10" cy="10" r="7.500" fill="none" stroke="#7a768e" stroke-width="1.700"/><path d="M15.600 15.600L22 22" stroke="#7a768e" stroke-width="1.700" stroke-linecap="round"/></svg>';
PAL.glow = { pos: PAL.brand.pos, col: new Float32Array([['e0','5a','ff'],['8a','4a','ff'],['5b','45','ff'],['5c','74','ff'],['8f','86','ff'],['b9','b2','ff'],['ff','ee','f6'],['ff','b8','63'],['ff','e9','da']].flat().map(h => parseInt(h, 16) / 255)) };

/* ---------- 6. dashboard panel + hero search bar ---------- */
const QUERY = 'payment link', KEYS = [596, 599, 602, 605, 608, 611, 612, 614.5, 617.5, 620.5, 623.5, 626.5];
const ICON = d => `<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#a5a2b6" stroke-width="1.700" stroke-linejoin="round" stroke-linecap="round">${d}</svg>`;
const HEART = 'M12 20s-7.500-4.700-7.500-10A4.200 4.200 0 0112 7.300 4.200 4.200 0 0119.500 10c0 5.300-7.500 10-7.500 10z';
export function scenePanel(root) {
  const bg = el('<div style="inset:0"></div>'); root.append(bg);
  const grid = el('<div style="inset:-400px;transform-origin:980.500px 645px"></div>'); bg.append(grid);
  css(grid, { backgroundImage: 'radial-gradient(circle,#b9b3dd 1.1px,#0000 1.5px),radial-gradient(circle,#b9b3dd 1.1px,#0000 1.5px)', backgroundSize: '63.700px 64px', backgroundPosition: '20px 3px,51.800px 35px' });
  for (const s of ['left:678px;top:0;bottom:0;width:1px', 'left:1283px;top:0;bottom:0;width:1px', 'top:520px;left:0;right:0;height:1px']) grid.append(el(`<div style="${s};background:#c6c1e6"></div>`));
  const chips = [[90,137,148,'<i style="font-style:normal;color:#ff9c5a">◆</i> Test mode','','fr'],[246,137,139,'All links','391','on'],[393,137,142,'One-time','159',''],[90,184,135,'SaaS &amp; UI'.replace(' &amp; UI', ' plans'),'165',''],[234,184,126,'Invoices','48',''],[368,184,138,'Marketplace','',''],[90,231,174,'Usage-based','5',''],[273,231,152,'Subscriptions','',''],[434,231,128,'Donations','18','']];
  const pn = el(`<div class="panel" style="width:620px;height:760px"><div class="hd">Stripe &nbsp;☰</div><div style="left:14px;top:57px;width:55px;height:55px;border-radius:50%;background:#0d0a26;border:1.500px solid #7f70ff"><div style="left:7px;top:19px">${word(17)}</div></div>
   <div class="ch" style="inset:0">${chips.map(([l, t, w, a, b, c]) => `<div class="chip ${c}" style="left:${l}px;top:${t}px;width:${w - 3}px">${a}${b ? `<span>${b}</span>` : ''}</div>`).join('')}</div>
   <div style="left:17px;top:281px;width:52px;height:52px;border-radius:14px;background:#ffffff10"></div>
   ${[['<path d="M4.500 10.500L12 4l7.500 6.500V20h-15z"/>', 295], ['<rect x="4" y="4" width="6.500" height="6.500" rx="1.500"/><rect x="13.500" y="4" width="6.500" height="6.500" rx="1.500"/><rect x="4" y="13.500" width="6.500" height="6.500" rx="1.500"/><rect x="13.500" y="13.500" width="6.500" height="6.500" rx="1.500"/>', 359], [`<path d="${HEART}"/>`, 424], ['<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4 4"/>', 487]].map(([d, y]) => `<div style="left:31px;top:${y}px">${ICON(d)}</div>`).join('')}
   <div class="cnt" style="left:90px;top:293px;font:500 18px Inter;letter-spacing:-.02em;color:#aba8bb;white-space:nowrap"><b style="color:#fff;font-weight:600">391</b> links</div>
   <div class="cards" style="inset:0"><div style="left:90px;top:329px;width:243px;height:330px;border-radius:22px;background:linear-gradient(140deg,#fbfaff,#dedaf0)"><div style="left:0;right:0;top:60px;text-align:center;font:900 21px/21px Inter;letter-spacing:.02em;color:#3f2fd0;transform:scaleX(1.12)">ONE LITTLE<br>PAY LINK</div><svg style="position:absolute;left:55px;top:135px" width="134" height="120">${(() => { let x = 0, s = '', r = 7; while (x < 132) { r = (r * 73 + 41) % 97; const w = 1 + r % 4; s += `<rect x="${x}" width="${w}" height="120" fill="#17142a"/>`; x += w + 1.5 + (r >> 3) % 3; } return s; })()}</svg></div>
     <div style="left:343px;top:329px;width:242px;height:330px;border-radius:22px;overflow:hidden;background:url(assets/img/bfcm.jpg) 60% 0/auto 330px"><div style="left:0;right:0;top:150px;text-align:center;font:900 38px Inter;letter-spacing:-.02em;color:#fff;text-shadow:0 2px 14px #0009">BFCM</div></div>
     ${[[286, 339, '#0005'], [537, 339, '#0003']].map(([x, y, c]) => `<div style="left:${x}px;top:${y}px;width:38px;height:38px;border-radius:50%;background:${c}"><svg style="position:absolute;left:10px;top:10px" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"><path d="${HEART}"/></svg></div>`).join('')}</div>
   <div class="res" style="inset:0"></div></div>`);
  bg.append(pn); const cards = pn.querySelector('.cards'), chs = [...pn.querySelectorAll('.chip')], res = pn.querySelector('.res'), cnt = pn.querySelector('.cnt');
  const flash = el('<div style="left:80px;top:285px;width:505px;height:300px"></div>'); res.append(flash);
  const pbtn = `<div style="left:0;top:0;width:151px;height:45px;border-radius:8px;background:linear-gradient(#fff,#e9e6ff);box-shadow:0 0 10px #c9c2ff,0 0 26px #8b7dff,0 0 60px #6a59ff;text-align:center;font:500 20px/45px Inter;letter-spacing:-.03em;color:#17142a">Pay</div>`;
  const btn = el(`<div style="left:141px;top:368px">${pbtn}<div style="left:94px;top:22px">${POINT(46)}</div></div>`); res.append(btn);
  const vid = el('<div style="left:346px;top:323px;width:240px;height:136px;overflow:hidden"></div>'), vc = canvas(vid); vid.append(el('<div style="left:98px;top:62px;width:43px;height:12px;border-radius:2px;background:#fff;font:500 6px/12px Inter;color:#17142a;text-align:center">Pay</div>')); vid.append(el(`<div style="left:130px;top:69px">${POINT(11)}</div>`)); res.append(vid); vc.width = 420; vc.height = 238; css(vc, { left: 0, top: 0, width: '240px', height: '136px' });
  // glow, ring, bar
  const glow = canvas(root), glow2 = canvas(root), ring = canvas(root), bar = el('<div class="bar"></div>'); root.append(bar);
  const mag = el(`<div>${MAG}</div>`); bar.append(mag); const btnC = el('<div style="overflow:hidden;border-radius:50%"></div>'), bc = canvas(btnC), arr = el('<div style="inset:0"><svg viewBox="0 0 24 24" style="position:absolute;inset:0;width:100%;height:100%"><path d="M6.500 12h11M12.800 7l5 5-5 5" fill="none" stroke="#1b1830" stroke-width="1.700"/></svg></div>'); btnC.append(arr); bar.append(btnC);
  const ph = new Txt(bar, 'Search links', { size: 21.5, ls: -.05, weight: 300, color: '#cfccdc' }), tq = new Txt(bar, [...QUERY].map(c => `<span>${c}</span>`).join(''), { size: 21.5, ls: -.04, weight: 300, color: '#cbc8d8' }), ty = [...tq.e.children];
  // drag chip and hands
  const drag = el(`<div>${chip('#a99fff', '#6a59ff', '#2a2270')}</div>`), hg = el(`<div style="left:-32px;top:-30px;transform-origin:32px 30px">${GRAB(64)}</div>`), hp = el(`<div style="left:-31px;top:-32px;transform-origin:32px 34px">${POINT(64)}</div>`), hand = el('<div style="left:0;top:0"></div>'); hand.append(drag, hp, hg); root.append(hand);
  return f => {
    const g = mv('grid', f); grid.style.transform = `scale(${g})`;
    const [top, pl, pr] = mv('pan', f), ps = (pr - pl) / 620; pn.style.transform = `translate(${pl}px,${top}px) scale(${ps})`;
    const blur = key(f, [[590,0],[612,1.1],[640,3],[655,3],[665,2.3],[680,1.1],[690,0]]); bg.style.filter = blur > .05 ? `blur(${blur}px)` : 'none';
    const L = mv('barL', f), R = mv('barR', f), [T, B] = mv('barY', f), H = B - T;
    chs.forEach((c, i) => { const row = i / 3 | 0; c.style.opacity = f < 640 ? 1 - ramp(f, [556, 562, 566][row], [566, 572, 584][row]) : ramp(f, [716, 710, 690][row], [726, 718, 712][row]); });
    cards.style.display = cnt.style.display = f < 669 ? '' : 'none'; res.style.display = f < 669 ? 'none' : '';
    if (f >= 669) { // results: a bright sweep crosses left to right, then the matching links
      const p = key(f, [[669,-8],[672,28],[674,56],[678,84],[684,106],[692,124],[705,150]]); flash.style.background = `linear-gradient(105deg,#17151f ${p - 60}%,#6b57ff ${p}%,#7a68ff ${p + 22}%,#3b25c8 ${p + 50}%,#17151f ${p + 88}%)`; flash.style.opacity = 1 - ramp(f, 684, 705);
      btn.style.display = f >= 681 ? '' : 'none'; vid.style.display = f >= 687 ? '' : 'none';
      paint(vc, [120, 40, 1100, 600], ctaState(1030 + (f - 700) * .3), PAL.coral);
      const dim = f >= 706 && f < 758; btn.firstElementChild.style.background = dim ? 'linear-gradient(#dcd8ff,#a99fff)' : 'linear-gradient(#fff,#e9e6ff)';
    }
    // bar
    rect(bar, L, T, R, B); bar.style.borderRadius = H / 2 + 'px'; const u = H / 63;
    css(mag, { left: 24 * u + 'px', top: 20.5 * u + 'px', width: 24 * u + 'px', height: 24 * u + 'px' });
    ph.at(67 * u, 39 * u, u).op(f < 593 ? 1 : 0); tq.at(67 * u, 39 * u, u); ty.forEach((t, i) => { t.style.opacity = f < 640 ? ramp(f, KEYS[i] - 1, KEYS[i] + 2.5) : 1; });
    const br = 21.7 * u, bx = R - L - 32.500 * u; rect(btnC, bx - br, H / 2 - br, bx + br, H / 2 + br); bc.width = bc.height = 160; css(bc, { left: 0, top: 0, width: '100%', height: '100%' });
    btnC.style.opacity = f < 600 ? ramp(f, 545, 558) * .55 : lerp(.55, 1, ramp(f, 600, 612));
    paint(bc, [0, 0, 100, 100], { cx: 50, S: 400, ph: .5, a: 0, k: lerp(-6, 4, ramp(f, 560, 640)), L: 4, streak: 0, blob: .25, t: f / 40, off: Array(7).fill(0), g: key(f, [[545,.62],[560,.60],[572,.25],[590,.02],[600,-.06],[612,-.30],[620,-.40],[630,-.52],[650,-.62],[665,-.70],[680,-.90],[692,-1.0],[700,-.86],[708,-.62],[716,-.34],[726,-.26],[768,-.24]]) });
    const an = f < 652 ? 1.15 * smooth(ramp(f, 628, 652)) : -1.15 * (1 - outCubic(ramp(f, 652, 668))); arr.style.transform = `translateX(${an * 80}%)`; arr.style.opacity = ramp(f, 602, 616) * (f < 620 ? lerp(.4, 1, ramp(f, 612, 620)) : 1);
    // glow
    const rt = key(f, [[568,0],[584,3],[600,13],[610,17],[640,17.5],[656,16],[670,9],[690,3],[704,0]]), go = key(f, [[540,0],[556,.35],[570,.8],[580,.95],[700,.95],[716,.55],[734,.22],[758,0]]);
    const gp = { cx: 578, S: 270, ph: .5, a: .12, b: .4, k: .15, L: 10, blob: .25, streak: 0, t: f / 45, off: [0, .02, .06, key(f, [[600,0],[620,-.30],[650,-.20],[680,.02]]), key(f, [[590,.02],[616,.06],[640,.02],[660,0]]), key(f, [[600,0],[624,-.26],[650,-.42],[680,-.02]]), key(f, [[600,.05],[640,.12],[660,-.2],[690,0]])], g: key(f, [[540,.38],[576,.26],[592,.10],[606,-.03],[624,-.17],[642,-.33],[656,-.48],[668,-.60],[686,-.68],[700,-.80],[708,-.94],[718,-1.05],[740,-1.12],[768,-1.16]]) };
    for (const [c, e, bl, o] of [[glow, 62, 58, go * .62], [glow2, 8 + rt * .8, 20, go * .85]]) { fit(c, L - e, T - e, R + e, B + e, .25); c.style.display = o > .01 ? '' : 'none'; css(c, { borderRadius: H / 2 + e + 'px', filter: `blur(${bl}px)`, opacity: o }); if (o > .01) paint(c, [L - e, T - e - 150, R + e, B + e - 150], gp, PAL.glow); }
    ring.style.display = rt > .1 ? '' : 'none'; if (rt > .1) { fit(ring, L - rt, T - rt, R + rt, B + rt, .75); css(ring, { borderRadius: H / 2 + rt + 'px' }); paint(ring, [L - rt, T - rt - 150, R + rt, B + rt - 150], gp, PAL.glow); }
    // hand
    const on = f >= 679 && f < 765; hand.style.display = on ? '' : 'none'; if (!on) return; const closed = f >= 705.5;
    const [hx, hy] = mv(closed ? 'hClosed' : 'hOpen', f);
    hand.style.transform = `translate(${hx + (closed ? 16 : 0)}px,${hy + (closed ? 5 : 0)}px)`; hp.style.transform = `rotate(${key(f, [[680,38],[684,30],[690,20],[696,13],[706,6]])}deg)`;
    const [ox, oy, tilt] = key(f, [[706,[-6,-20,6]],[712,[-9,-20,2]],[730,[-10,-19,0]],[745,[-14,-18,-5]],[757,[-17,-17,-10]],[767,[-24,-12,-22]]]); drag.style.transform = `translate(${ox}px,${oy}px) rotate(${tilt}deg)`; hg.style.transform = `rotate(${tilt}deg)`;
    hp.style.display = closed ? 'none' : ''; hg.style.display = drag.style.display = closed ? '' : 'none';
  };
}

/* ---------- 8. claims over blurple light ---------- */
// the light's path is one continuous curve fitted to the reference's luminance, so it glides and never stalls
const claimState = f => { let [g, L, ph, ...o] = mv('claim', f); g -= .32 * ramp(f, 962, 1006) ** 2.2; /* the closing rush */ return { cx: 640.7, S: 245.0, ph, a: 1.168, b: 0.086, k: 0.217, L, g, tw: 0, soft: .45, streak: key(f, [[856,.03],[960,.04],[985,.10],[1005,.18]]), blob: .10, t: f / 70, off: [0, ...o, 0] }; };
export function sceneClaims(root) {
  const c = canvas(root); fit(c, 0, 0, 1156, 650.25);
  const S = [['Cards. Wallets.', 303.5, 272, 491, 871, 935, 959], ['/', 303.5, 503, 0, 859], ['Global checkout. Pure speed.', 303.5, 525, 885, 855, 879, 901], ['Instant. Tax-ready.', 336.5, 126, 385, 861], ['/', 336.5, 396, 0, 863], ['Billing, when you need it.', 336.5, 419, 760, 857, 909, 933], ['/', 336.5, 769, 0, 855], ['recurring revenue', 336.5, 788, 979, 881], ['Payouts &amp; Invoicing', 369.5, 376, 594, 859, 959, 989], ['/', 369.5, 607, 0, 855], ['everywhere', 369.5, 628, 799, 875]];
  const T = S.map(([s, y, a, b, on, h0, h1]) => { const t = new Txt(root, s, { size: 30, ls: -.055, weight: 300, color: '#fff' }); return { t, y, a, b, on, h0, h1 }; });
  // re-flow each line around the reference's centre so the slashes keep an even rhythm
  const by = {}; T.forEach(t => (by[t.y] ??= []).push(t)); const X = new Map();
  for (const l of Object.values(by)) { const g = 13, W = l.reduce((s, t) => s + t.t.w + g, -g); const c0 = (l[0].a + (l.at(-1).b || l.at(-1).a)) / 2; let x = c0 - W / 2; for (const t of l) { X.set(t, x); x += t.t.w + g; } }
  return f => { paint(c, [0, 0, 1156, 650.25], claimState(f), PAL.iris); const z = 1 + .02 * smooth(ramp(f, 990, 1005));
    for (const t of T) { const h = t.h0 ? (f >= t.h0 ? 1 - ramp(f, t.h1, t.h1 + 3) : 0) : 0; t.t.e.style.fontWeight = 300 + 120 * h; t.t.at(578 + (X.get(t) - 578) * z, t.y, 1); t.t.op(f < t.on ? 0 : lerp(.74, 1, h)); } };
}

/* ---------- 9. call to action ---------- */
export const ctaState = f => ({ cx: 600, S: key(f, [[1006,420],[1050,440],[1076,440]]), ph: key(f, [[1006,.62],[1024,.50],[1076,.44]]), a: .7, b: .6, k: .22, L: key(f, [[1006,16],[1030,15],[1076,14.5]]), tw: 0, soft: .34, streak: .13, blob: .10, t: 3 + f / 160, off: [0, .02, -.03, .02, .40, .38, .3], g: key(f, [[1006,.02],[1016,-.03],[1030,-.055],[1050,-.075],[1076,-.085]]) });
export function sceneCTA(root) {
  const card = el('<div style="overflow:hidden"></div>'); root.append(card); const c = canvas(card);
  const b = el('<div style="background:#fff;border-radius:8px"></div>'); root.append(b); const hand = el(`<div style="left:0;top:0"><div style="left:-22px;top:-8px;transform-origin:22px 8px">${POINT(100)}</div></div>`); const t = new Txt(root, 'Start now', { size: 23.5, ls: -.05, weight: 360, color: '#17142a' }); root.append(hand);
  return f => {
    let v = [0, 0, 1156, 650.25, 0];
    if (f >= 1055) { const [a, b, e] = mv('ctaB', f), c = 325.5; v = [a, 2 * c - e, b, e, 22]; } else if (f >= 1049) { const [a, b] = mv('ctaA', f); v = [a, 0, b, 650.25, 0]; }
    const [x0, y0, x1, y1, r] = v;
    rect(card, x0, y0, x1, y1); card.style.borderRadius = r + 'px'; fit(c, 0, 0, x1 - x0, y1 - y0); paint(c, [x0, y0, x1, y1], ctaState(f), PAL.coral);
    const [a, d, h] = mv('btn', f); const pr = clamp(ramp(f, 1041, 1045) - ramp(f, 1046, 1050)), k = 1 - .07 * smooth(pr), m = (a + d) / 2; rect(b, m - (d - a) / 2 * k, 326.5 - h / 2 * k, m + (d - a) / 2 * k, 326.5 + h / 2 * k); t.mid(578.500, 326.5 + 8 * k, k);
    // the hand from the opening comes back for the last tap
    const u = 1 - (1 - ramp(f, 1012, 1040)) ** 3, o = ramp(f, 1050, 1066) ** 2; hand.style.display = f >= 1012 && f < 1066 ? '' : 'none'; hand.style.transform = `translate(${lerp(1010, 640, u) + 380 * o}px,${lerp(730, 346, 1 - (1 - ramp(f, 1012, 1040)) ** 2.3) + 420 * o}px) scale(${1 - .07 * pr})`; hand.firstElementChild.style.transform = `rotate(${lerp(32, -8, u) + 20 * o}deg)`;
  };
}

/* ---------- 10. sign-off ---------- */
export function sceneEnd(root) {
  const wrap = [0, 1].map(() => { const o = el(`<div style="overflow:hidden;top:276px;height:90px"></div>`), i = el(`<div>${word(82)}</div>`); o.append(i); root.append(o); return { o, i, m: i.firstElementChild }; });
  const bd = canvas(root); css(bd, { borderRadius: '13px' }); const bt = new Txt(root, 'Payments', { size: 28, ls: -.045, weight: 300, color: '#fff' });
  const tag = ['For', 'every', 'business'].map(s => new Txt(root, s, { size: 25.500, ls: -.05 })); const cut = 82 * 2.4 * (26.6 / 60);
  return f => {
    const br = mv('bdg', f), bl = br - mv('bdgW', f), W0 = (br - bl) * 1.27, c = 577.5 + ((bl + br) / 2 - 577.5) * .775, h = key(f, [[1076,70],[1080,63],[1086,61],[1100,60],[1222,58]]); fit(bd, c - W0 / 2, 326 - h / 2, c + W0 / 2, 326 + h / 2);
    paint(bd, [0, 0, 160, 60], { cx: 80, S: 60, ph: .3, a: 0, k: 1.8, L: 1.5, soft: .4, streak: .3, blob: .15, t: f / 60, off: [0, .05, -.04, .03, 0, .04, 0], g: key(f, [[1076,.42],[1090,.34],[1110,.36],[1130,.44],[1145,.38],[1160,.18],[1170,.05],[1180,.0],[1200,-.10],[1222,-.22]]) }, PAL.badge);
    bt.mid(c, 334.500, key(f, [[1076,1.12],[1086,1],[1222,.985]]));
    const s = key(f, [[1103,1],[1128,1],[1222,.968]]), lx = 401 + (mv('eX', f) - 380.6) * .85;
    const whole = f >= 1124;
    wrap.forEach(({ o, i, m }, k) => { const a = [1103, 1115][k]; o.style.display = f >= a && !(whole && k) ? '' : 'none'; css(o, { left: lx + (k ? cut * s : 0) + 'px', width: (whole ? 200 : k ? 82 * 2.4 - cut + 4 : cut) + 'px', transform: `scale(${s})`, transformOrigin: '0 50%' }); css(i, { left: k ? -cut + 'px' : 0, top: '4px', whiteSpace: 'nowrap' }); m.style.background = mixHex('#8b7bff', '#1b1830', smooth(ramp(f, a + 1, a + 8))); });
    const tw = tag.reduce((w, t) => w + t.w + 6, -6); let x = 577.5 - tw / 2; tag.forEach((t, i) => { t.e.style.display = f >= [1101, 1111, 1119][i] ? '' : 'none'; t.at(x, 553.5); x += t.w + 6; });
  };
}
