// Opening card → logo → customer panels → capability list → clock → tile ring  (frames 1–523)
import { el, css, key, ramp, clamp, lerp, smooth, outCubic, rect, mixHex } from './util.js';
import { paint, PAL } from './gradient.js';
import { Txt, canvas, fit } from './kit.js';
import { tile, place, word } from './tiles.js';
import { mv } from './motion.js';

/* ---------- 1. gradient card, "One platform / Every payment you'll ever need" ---------- */
export const g1 = f => { const v = mv('light1', f); return { cx: v[0], S: v[1], ph: v[2], a: v[3], b: v[4], k: v[5], L: v[6], g: v[7], off: v.slice(8), tw: .02, streak: lerp(.04, .16, ramp(f, 36, 46)), blob: lerp(.1, .05, ramp(f, 36, 46)), t: f / 60 }; };
// thumbnails: tile, size scale, [x,y] track, z, in, flash-in, out, flash colour
const TH = [
  ['wave', 456/362, [[45,[382,264]],[60,[382,264]],[92,[382,267]],[100,[383,275]]], 1, 49, 97, 101, '#8a7dff'],
  ['live', 280/325, [[54,[682,246]],[92,[682,237]],[111,[682,238]]], 2, 57, 109, 111, '#b3a6ff'],
  ['link', 298/347, [[50,[886,269]],[60,[886,279]],[92,[886,286]],[108,[886,294]]], 3, 53, 105, 109, '#bab7c6'],
  ['hills', 393/326, [[57,[546,484]],[60,[546,481]],[92,[546,456]],[116,[546,458]]], 4, 61, 111, 115, '#ff6fae'],
  ['super', 281/317, [[47,[823,433]],[60,[817,433]],[92,[811,433]],[104,[795,433]]], 5, 49, 101, 105, '#ffc27a'],
  ['phases', 280/373, [[43,[242,451]],[60,[245,451]],[80,[249,451]],[92,[257,451]],[97,[262,451]]], 6, 45, 93, 97, '#9b8cff'],
];
export function sceneOpen(root) {
  const th = TH.map(([n, s, tr, z, a, fl, out, col]) => { const e = tile(n); e.style.zIndex = z; e.append(el(`<div style="inset:0;background:${col};z-index:9"></div>`)); root.append(e); return { e, s, tr, a, fl, out }; });
  const logoWrap = el('<div style="inset:0;z-index:10"></div>'); root.append(logoWrap);
  const logo = el(`<div>${word(92)}</div>`); logoWrap.append(logo); const wm = logo.firstElementChild;
  const badge = canvas(logoWrap); css(badge, { borderRadius: '14px' });
  const bt = new Txt(logoWrap, 'Payments', { size: 33, ls: -.055, weight: 400 });
  const card = el('<div style="overflow:hidden;z-index:20"></div>'); root.append(card); const cg = canvas(card), inner = el('<div></div>'); card.append(inner);
  const one = [...'One platform'].map(c => new Txt(inner, c === ' ' ? '&nbsp;' : c, { size: 33, font: 'Inter', weight: 500, ls: 0, color: '#fff' }));
  const words = ['Every', 'payment', "you'll", 'ever', 'need'].map(w => new Txt(inner, w, { size: 37, font: 'Inter', weight: 500, ls: -.035, color: '#17142a' }));
  return f => {
    for (const { e, s, tr, a, fl, out } of th) {
      const on = f >= a && f < out; e.style.display = on ? '' : 'none'; if (!on) continue;
      const [x, y] = key(f, tr); place(e, x, y, s); const flash = f >= fl; e.style.opacity = flash ? .96 : .52; e.lastElementChild.style.display = flash ? '' : 'none';
    }
    const cOn = f < 111; card.style.display = cOn ? '' : 'none';
    if (cOn) {
      const [x0, y0, x1, y1] = mv(f < 102 ? 'card' : 'cardOut', f); rect(card, x0, y0, x1, y1); css(inner, { left: -x0 + 'px', top: -y0 + 'px' });
      fit(cg, 0, 0, x1 - x0, y1 - y0); paint(cg, [x0, y0, x1, y1], g1(f));
      const oneOn = f < 44.5; const W1 = one.reduce((a, t) => a + t.w - 1.1, 0), open = 17 * ramp(f, 22, 44) ** 2; let x = 578.5 + (mv('oneX', f) - 657) * .62 - W1 / 2 + 1 - open / 2; // the word gap opens as the card folds
      one.forEach((t, i) => { t.op(oneOn && (f >= 3 || i < one.length - 1) ? 1 : 0); t.at(x + Math.max(0, i - 7) * 3 * (1 - outCubic(ramp(f, 0, 9))), 336); x += t.w - 1.1 + (i === 3 ? 1 + open : 0); });
      const W = words.reduce((s, w) => s + w.w, 0) + 4 * 9.5, sc = key(f, [[45,1.02],[64,1],[109,.982]]); x = 578.5 - W * sc / 2 + mv('everyX', f);
      words.forEach((t, i) => { const a = [45, 49, 53, 57, 61][i]; t.op(f >= a ? 1 : 0); t.at(x + 9 * (1 - outCubic(ramp(f, a, a + 10))), 338.5, sc); x += (t.w + 9.5) * sc; });
    }
    const lOn = f >= 105; logoWrap.style.display = lOn ? '' : 'none'; if (!lOn) return;
    const dx = key(f, [[103,-12],[113,-9],[118,-5],[124,-2],[139,0],[148,-1],[154,-5],[157,-8],[160,-13],[164,-26]]), db = key(f, [[103,2],[124,0],[151,1],[157,3],[164,9]]);
    css(logo, { left: 388 + dx + 'px', top: 275 + 'px' }); wm.style.background = mixHex('#8b7bff', '#1b1830', smooth(ramp(f, 109, 118)));
    const bx = 620 + db; fit(badge, bx, 292, bx + 160, 353); badge.style.transform = `scale(${lerp(.9, 1, outCubic(ramp(f, 103, 110)))})`;
    paint(badge, [0, 0, 160, 61], { cx: 60, S: 300, ph: .4, k: 1.5, L: 2.6, off: Array(7).fill(0), g: key(f, [[103,.50],[118,.48],[126,.43],[139,.40],[150,.45],[156,.56],[164,.68]]), blob: .5, streak: 0, t: f / 70 });
    bt.mid(bx + 80, 334).op(1);
  };
}

/* ---------- 2. four customers ---------- */
export function scenePeople(root) {
  const P = [['retail', '58% 30%', 'Retail', 0, 273, 0, 'scale(1.25)'],
    ['cafe', '56% 50%', 'Hospitality', 273, 577, 0, 'scale(1.05)'],
    ['dev', '88% 50%', 'Software', 577, 881, 0, 'scale(1.1)'],
    ['chef', '78% 50%', 'Dining', 881, 1156, 0, 'scale(1.05)']];
  const it = P.map(([img, pos, label, l, r, tr, sc], n) => { const w = el('<div style="overflow:hidden;top:0;height:650.25px"></div>'); css(w, { left: l + 'px', width: r - l + 'px' }); const b = el(`<div style="inset:0 -75px;background:url(assets/img/${img}.jpg) ${pos}/cover;filter:saturate(.62) brightness(.86);transform:${sc}"></div>`); w.append(b, el('<div style="inset:0;background:#2a243c;opacity:.34"></div>')); root.append(w); const t = new Txt(w, label, { size: 49, ls: -.055, color: '#f8f6ff' }); return { b, t, l, n, sc }; });
  return f => it.forEach(({ b, t, l, n, sc }) => { t.mid(mv('lab' + n, f) - l, 341); b.style.transform = `translateX(${mv('pan' + n, f)}px) ${sc}`; });
}

/* ---------- 3. list with travelling gradient rules ---------- */
export function sceneList(root) {
  const o = { size: 47.5, ls: -.06, color: '#96939f' };
  const R = [
    { y: 142, b: 158, a: 223, RW: 529, LW: 78, L: 'Pay', RT: 'Checkout &amp; subscriptions', g: 0 },
    { y: 267.5, b: 283, a: 227, RW: 100, LW: 325, L: 'Online stores', RT: 'SaaS', g: -.04 },
    { y: 384, b: 399.5, a: 231, RW: 196, LW: 0, L: '', RT: 'Payouts', g: -.08 },
    { y: 510.5, b: 526, a: 235, RW: 191, LW: 233, L: 'Storefronts', RT: 'Invoicing', g: .03 }];
  for (const r of R) { r.c = canvas(root); css(r.c, { borderRadius: '3px' }); r.tl = new Txt(root, r.L || '&nbsp;', o); r.tr = new Txt(root, r.RT, o);  }
  return f => R.forEach((r, i) => {
    const on = f >= r.a; for (const e of [r.c, r.tl.e, r.tr.e]) e.style.display = on ? '' : 'none'; if (!on) return;
    const lx = r.L ? mv('l' + i, f) : 0, rx = mv('r' + i, f); if (r.L) r.tl.at(lx, r.b); r.tr.right(rx, r.b);
    // rules follow the tracked ends; the offset for our label widths eases in as each end reaches its label
    let x0 = r.L ? mv('x0' + i, f) : 66, x1 = mv('x1' + i, f); const near = (d) => smooth(clamp(1 - (d - 14) / 150));
    if (r.L) x0 += (r.tl.w - r.LW) * near(x0 - lx - r.LW); x1 += (r.RW - r.tr.w) * near(rx - r.RW - x1);
    fit(r.c, x0, r.y - 2.5, x1, r.y + 2.5);
    paint(r.c, [x0, r.y - 3, x1, r.y + 3], { cx: 578, S: 270, ph: .5, a: 0, k: 0, L: 60, tw: .10, blob: .08, streak: .06, t: f / 60 + i * 3, off: [0, .05, .02, -.13, .08, .02, 0], g: key(f, [[224,.52],[234,.46],[244,.27],[252,.18],[262,.09],[272,.04],[280,.16],[290,.38],[300,.50],[308,.55]]) + r.g - r.y / 6000 });
  });
}

/* ---------- 4. clock ---------- */
export function sceneClock(root) {
  const c = canvas(root), tmp = document.createElement('canvas'); tmp.width = 1920; tmp.height = 1080; fit(c, 0, 0, 1156, 650.25); c.width = 1920; c.height = 1080;
  const col = '#403d50', t1 = new Txt(root, 'Launch it', { size: 79, ls: -.06, color: col }), t2 = ['on', 'the', 'fly'].map(w => new Txt(root, w, { size: 220, ls: -.07, color: col }));
  const x = c.getContext('2d'), k = 1920 / 1156;
  return f => {
    const B = f >= 351, [cx, cy] = B ? [330, mv('ckYB', f)] : mv('ckX', f);
    const r = mv(B ? 'ckRB' : 'ckR', f), th = r * .18, hw = r * .141, am = B ? 40 : mv('ckM', f), ah = B ? -90 : mv('ckH', f);
    paint(tmp, [0, 0, 1156, 650.25], B ? { ...clockB(f) } : { cx: 578, S: 118, ph: .5, a: 0, k: .3, L: 5.2, blob: .1, streak: .05, tw: 0, t: f / 60, off: [0, 0, .06, .02, -.12, -.12, 0], g: key(f, [[308,.0],[314,-.06],[320,-.14],[332,-.24],[344,-.31],[352,-.33]]) });
    x.globalCompositeOperation = 'source-over'; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 1920, 1080); x.setTransform(k, 0, 0, k, 0, 0);
    x.lineWidth = th; x.beginPath(); x.arc(cx, cy, r - th / 2, 0, 7); x.stroke();
    x.globalCompositeOperation = 'source-over'; x.lineWidth = hw;
    const arm = (a, l) => { a *= Math.PI / 180; const X = Math.cos(a), Y = Math.sin(a); x.beginPath(); x.moveTo(cx - X * r * .128, cy - Y * r * .128); x.lineTo(cx + X * l * r, cy + Y * l * r); x.stroke(); };
    if (f >= 309) arm(ah, .515); arm(am, .72);
    x.globalCompositeOperation = 'source-in'; x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(tmp, 0, 0);
    if (!B) {
      const [rx, s] = mv('ckT', f); t1.right(rx, 352.500 + (s - 1) * 24, s);
    } else { const [rx, w] = mv('ckIt', f); t1.right(rx, mv('ckTY', f)[0], 3.18 * w / 122); }
    // "on the fly" pops word by word and settles
    const w0 = t2.map(t => t.w), sp = 46, full = w0[0] + w0[1] + w0[2] + 2 * sp, s2 = mv('ckW', f) / (full - 6), dy = mv('ckTY', f)[1]; let px = mv('ckL', f) - 8;
    t2.forEach((t, i) => { t.e.style.display = B && f >= 351 + i * 2 ? '' : 'none'; t.at(px, dy, s2); px += (w0[i] + sp) * s2; });
  };
}
const CB = [[352,[.02,0,.86,.18]],[358,[.0,.02,.82,.16]],[364,[-.06,.08,.78,.12]],[368,[-.22,.28,.62,.02]],[374,[-.30,.40,.52,.0]],[390,[-.36,.46,.46,0]],[404,[-.38,.50,.44,0]]];
const clockB = f => ({ cx: 230, S: 390, ph: .3, a: .55, b: .3, k: .25, L: 13, blob: .08, streak: .07, tw: .06, t: f / 60, off: [.1, .05, 0, key(f, [[352,0],[362,.03],[368,.08],[376,.12],[404,.16]]), key(f, [[352,.06],[362,.12],[368,.40],[376,.42],[404,.34]]), 0, 0], g: key(f, [[352,.02],[362,.04],[404,.06]]) });

/* ---------- 5. tile ring ---------- */
const RING = [['wave',.082,52,226,1.073],['link',.477,-52,165,1.045],['live',.945,-65,43,1.013],['hills',1.248,-147,-3,.979],['tap',1.699,-160,-120,.945],['super',2.096,-89,-195,.935],['board',2.547,29,-215,.909],['city',2.913,140,-229,.918],['word1',3.341,172,-177,.935],['checks',3.756,233,-103,.933],['art',4.18,273,1,.976],['apps',4.589,267,105,1.027],['shop',4.919,226,156,1.07],['open',5.276,203,202,1.086],['radar',5.627,169,232,1.083],['phases',5.99,135,245,1.055]];
// frame at which each late tile pops in
const IN = { city: 407.5, open: 407.5, radar: 407.5, phases: 409.5, checks: 409.5, wave: 411.5, link: 411.5, live: 415.5, super: 416.5, hills: 421.5 };
const ZO = { wave: 5, link: 6, live: 7, hills: 8, tap: 9, super: 10, board: 11, city: 9.5, word1: 8.500, checks: 7.500, art: 6.500, apps: 5.500, shop: 4.500, open: 3, radar: 2, phases: 3.500 };
export function sceneRing(root) {
  const ts = RING.map(([n, th, ox, oy, k0]) => { const e = tile(n); e.style.zIndex = Math.round(ZO[n] * 10); root.append(e); return { n, e, th, ox, oy, k0 }; });
  const a = new Txt(root, 'Any', { size: 70, ls: -.062 }), b = new Txt(root, 'scale', { size: 70, ls: -.062 }); a.e.style.zIndex = b.e.style.zIndex = 200;
  return f => {
    const phi = mv('phi', f);
    for (const t of ts) {
      t.e.style.display = f < (IN[t.n] ?? 405.5) ? 'none' : ''; const g = t.th + phi, m = 1 / (1 - .092 * Math.sin(g));
      if (t.n === 'super') t.e.style.zIndex = f < 484 ? 115 : 92; // the reference re-stacks this tile mid-spin
      place(t.e, 489.7 + m * (649.2 * Math.cos(g) + t.ox), 304.5 + m * (555 * Math.sin(g) + t.oy), m * t.k0);
    }
    const s = mv('anyS', f), gap = 13; const w = (a.w + b.w + gap) * s;
    const cx = mv('anyX', f); a.at(cx - w / 2, 347 - (1 - s) * 22, s); b.at(cx - w / 2 + (a.w + gap) * s, 347 - (1 - s) * 22, s);
    a.op(f < 405.5 || f >= 519 ? 0 : 1); b.op(f < 411.5 ? 0 : 1);
  };
}
