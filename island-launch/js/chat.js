import { c, W, H, G, LIME, DARK, LIGHT, INK, begin, at, T, width, dot, disc, sq, box, rr, line, bloub, ring8, cover, paper, rings, pop, icon, shadow, flat, clip } from './draw.js';
import { clamp, lerp, ramp, key, outCubic, smooth } from './util.js';
import { monitor } from './screen.js';
const RED = '#e8483f', BLUE = '#3b93f0', OR = '#f67137', CY = '#9af0ee', PK = '#f19fec';
export const me = (x, y, d) => cover('sam', 0, x - d / 2, y - d / 2, d, d, { r: d / 2, z: 1.12, fx: .2, fy: .3 }); // round photo
// ---- 8. the chat
function hi(f) {
  begin(LIGHT); const f1 = f < 749;
  if (f1) {
    const x = key(f, [[654, 344], [657, 336], [660, 332.5], [662, 330.5], [666, 327], [672, 326], [680, 324.5], [749, 325]]); bloub(x, 328.5, 105, G, { q: 1, f, seed: 1.95, look: [f < 660 ? 0 : key(f, [[660, 0], [666, .7], [740, .7]]), 0] });
    if (f >= 655) { let e = T('Hi,', 409, 357, 81, { col: INK, ls: -.05 }); if (f >= 686) T('I’m', e + 7, 357, 81, { col: INK, ls: -.05 }); }
    if (f >= 689) T('Bloub', key(f, [[689, 624.5], [696, 622.5], [749, 621]]), 357, 78, { f: 'arch', col: INK }); return;
  }
  const dy = key(f, [[824, 0], [826, -30], [828, -71.5], [830, -75.5], [832, -77], [834, -78], [838, -78.5], [866, -78.5], [868, -79.5], [870, -83], [872, -90.5], [876, -90.5]]), x = key(f, [[749, 290], [753, 288.5], [758, 288], [772, 287.5], [780, 287], [876, 287.5]]);
  bloub(x, 328.5 + dy, 74, G, { q: 1, f, seed: .2, look: [.7, f > 826 ? .5 : 0] }); const s = 28.4, o = { col: INK, ls: -.045 }; let e = T('Hi, I’m ', x + 62, 317 + dy, s, o); e = T('Bloub', e + 1, 317 + dy, s * .97, { f: 'arch', col: INK }); T(', Let’s get started.', e, 317 + dy, s, o);
  const w = [[749, 'Tell me'], [770, 'Tell me what'], [776, 'Tell me what you’re'], [788, 'Tell me what you’re building.']]; let t = ''; for (const k of w) if (f >= k[0]) t = k[1]; T(t, x + 62, 357 + dy, s, o);
  if (f >= 826.5) { const y = 470 + dy - key(f, [[826.5, 0], [828, -9], [834, 0]]), a = pop(f, 826.5, 3); at(() => { box(514, y - 57, 291, 108, 36, '#fff'); T('Hi I’m Sam,', 560, y - 11, 25.5, o); T('building a web app', 560, y + 23, 25.5, o); me(869, y - 6, 72); }, 0, 0, 1, 0, a); }
}
const URL = ['http://localhost:5173', '/aurora'];
function link(f) {
  begin(LIGHT); const y1 = key(f, [[876, 11.5], [878, 7], [881, 4], [884, 2], [890, 0], [938, 0]]), y2 = key(f, [[876, 24.5], [878, 15], [881, 10], [884, 4.5], [890, 2], [896, 0], [938, 0]]), g = key(f, [[926, 0], [929, 6], [931.5, 13], [935, 13.5], [938, 34]]), sh = key(f, [[926, 0], [929, 7], [931.5, 16.5], [935, 16], [938, 48]]);
  const o = { col: INK, ls: -.045 }; box(490 + sh, 95 + y1, 398, 143, 48, '#fff'); T('Hi I’m Sam,', 556 + sh, 160 + y1, 36.5, o); T('building a web app', 556 + sh, 208 + y1, 36.5, o); me(976.5 + sh, 165 + y1, 103);
  const hot = f >= 915.5, col = hot ? '#4468c8' : INK, q = { col, w: 500, ls: hot ? -.028 : -.034 }, S = 38, w0 = width(URL[0], S, q), w1 = width(URL[1], S, q), tw = w0 + w1 + g, bx = 574.5; box(bx - 313 - g * 1.3 - 2, 271 + y2, 626 + g * 2.6 + 4, 121, 56, '#fff');
  const x = 578 - tw / 2; T(URL[0], x, 346 + y2, S, q); T(URL[1], x + w0 + g, 346 + y2, S, q); c.fillStyle = col; c.fillRect(x, 351 + y2, tw, 2.2);
}
// ---- 9. the site they are building
const mono = { f: 'wix', w: 500, ls: .02 }, typed = (s, f, a, v = .8) => s.slice(0, Math.max(0, Math.floor((f - a) * v)));
function wave(x, y, r) { c.lineWidth = 1.4; c.strokeStyle = '#ffffffcc'; for (const s of [0, 1]) { const X = x + s * r * 1.25; c.beginPath(); c.arc(X, y, r, 0, 7); c.stroke(); for (const k of [-.5, 0, .5]) { c.beginPath(); c.ellipse(X, y + k * r * 1.1, r * Math.sqrt(1 - k * k * .9), r * .3, 0, 0, Math.PI); c.stroke(); } } }
export function site(f) {
  cover('peaks', (f - 938) / 2, 0, 0, W, H, { z: 1.02 }); c.save(); c.globalCompositeOperation = 'multiply'; const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#5aa4e6'); g.addColorStop(.55, '#b9dcf5'); g.addColorStop(1, '#fff'); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore();
  const x = key(f, [[938, 58], [942, 46], [948, 40], [953, 35], [966, 28], [979, 24], [992, 18], [1011, 14]]); c.save(); c.transform(1, 0, -.21, 1, 72, 0); T('AURORA', x, 348, 62, { f: 'arch', w: 800, ls: -.05 }); c.restore(); wave(x + 344, 326, 26);
  T(typed('CHASE THE', f, 936), 525, 320, 11, mono); T(typed('NORTHERN LIGHTS', f, 950), 525, 334, 11, mono); T(typed('LIVE FORECAST', f, 944), 770, 320, 11, mono); T(typed('EVERY NIGHT', f, 963), 770, 334, 11, mono);
  const bx = key(f, [[938, 998], [950, 1016], [970, 1024], [1011, 1026]]); disc(bx, 326, 10, LIME); icon('plus', bx, 326, 13, '#222', 2.6); box(bx + 16, 316, 76, 20, 10, '', '#fff', 1); T('START NOW', bx + 54, 330, 10.5, { ...mono, al: 'c' });
  box(28, 23, 46, 16, 8, LIME); T('HOME', 51, 34.6, 10, { ...mono, al: 'c', col: '#222' }); [['ABOUT', 134], ['FORECAST', 236], ['BLOG', 354]].forEach(([t, X]) => { disc(X - 9, 31, 2.4, LIME); T(t, X, 34.6, 10, mono); }); wave(1078, 31, 12);
  c.fillStyle = LIME; c.fillRect(0, 608, W, 45); const o = -((f - 938) * 2.05) % 540 - 40; for (let i = 0; i < 4; i++) { const X = o + i * 540; c.save(); c.transform(1, 0, -.21, 1, 132, 0); T('AURORA', X, 644, 37, { f: 'arch', w: 800, col: '#26330c' }); T('LIVE', X + 236, 627, 13, { f: 'arch', w: 600, col: '#26330c' }); T('FORECAST', X + 236, 640, 13, { f: 'arch', w: 600, col: '#26330c' }); for (let k = 0; k < 6; k++) { box(X + 344 + k * 19, 616, 14, 26, 1, '#26330c'); } c.restore(); disc(X + 205, 630, 11, '#26330c'); disc(X + 500, 630, 11, '#26330c'); disc(X + 512, 630, 11, '#26330c88'); }
}
// dots that ripple out from the middle, then thin out
let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, DOTS = []; [80, 128, 176, 226, 276, 326, 380, 434, 490, 548, 606].forEach((R, k) => { const n = Math.round(6 + R / 26 + rnd() * 3), p = rnd() * 7; for (let i = 0; i < n; i++) { const a = p + (i + rnd() * .5) * Math.PI * 2 / n, r = R + rnd() * 16 - 8, x = 578 + Math.cos(a) * r, y = 328 + Math.sin(a) * r; if (x < 5 || x > 1150 || y < 6 || y > 646) continue; const u = rnd(); DOTS.push({ x, y, r, s: rnd() < .55, on: 979 + r / 17 + rnd() * 3, off: r < 200 ? 1011 : 1012 + Math.pow(rnd(), 1.4) * 24 + Math.max(0, r - 220) / 400 * 44 * rnd(), col: u < .72 ? '#fff' : u < .8 ? OR : u < .87 ? CY : u < .94 ? G : PK }); } });
const dots = (f, plain) => DOTS.forEach(d => { if (f < d.on || f >= d.off) return; dot(d.x, d.y, 15 * lerp(.4, 1, pop(f, d.on, 4)), plain ? '#fff' : d.col, d.s); });
function web(f) {
  begin('#000'); site(f); c.save(); c.globalCompositeOperation = 'difference'; dots(f, 1); c.restore();
  if (f > 1006) { c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = ramp(f, 1006, 1010); c.fillStyle = '#7f7898'; c.fillRect(0, 0, W, H); c.restore(); c.save(); c.globalAlpha = ramp(f, 1007, 1010); dots(f, 1); c.restore(); }
}
function analyze(f) {
  begin(DARK); paper(.6); const g = key(f, [[1011, .07], [1030, .05], [1050, .03], [1070, .012], [1078, 0]]); if (g > .002) { c.save(); c.globalAlpha = g; c.filter = 'grayscale(1)'; site(1010); c.restore(); }
  rings(578, 328, 34, 700, key(f, [[1011, .075], [1030, .075], [1050, .06], [1066, .03], [1078, .012], [1100, 0]]), 13.5, 6); dots(f);
  const sp = key(f, [[1064, 0], [1068, 0], [1072, 1.4], [1077, 2]]); if (f < 1076) { T('Analyzing', 518 - sp, 339, 42, { f: 'tin', al: 'r', col: '#f4f4f4' }); T('project', 640 + sp, 339, 42, { f: 'tin', col: '#f4f4f4' }); }
  if (f < 1081) { const n = key(f, [[1013, .5], [1026, 3.6], [1040, 6], [1054, 8]]), gn = key(f, [[1060, 0], [1067, 5], [1073, 8]]); ring8(578, 328.5, key(f, [[1011, 18.5], [1076, 18.5], [1081.5, 23]]), key(f, [[1011, 11], [1076, 11], [1082, 9]]), '#fff', { n, small: 6, all: 1, tint: i => i * 5 % 8 < gn ? G : '#fff', rot: key(f, [[1075, 0], [1079, .4], [1081, .78]]) }); }
  if (f >= 1080.5) bloub(key(f, [[1100, 578], [1104, 577], [1107, 574], [1110, 566]]), 328.5, key(f, [[1080.5, 50], [1082, 62.5], [1085, 67], [1088, 73], [1110, 73]]), G, { q: 1, open: f < 1086 ? .1 : f < 1091 ? ramp(f, 1086, 1091) : 1, a: 1 });
}
// ---- 11. it brings in two agents
function onit(f) {
  begin('#f3f3f3'); const x = key(f, [[1110, 254], [1112, 251], [1116, 248], [1120, 246], [1124, 244.5], [1132, 243], [1144, 242], [1240, 242]]), y = key(f, [[1228, 0], [1230, 1.6], [1232, 4], [1236, 9], [1238, 24], [1240, 44]]), up = -21 * outCubic(ramp(f, 1155, 1161)), l1 = key(f, [[1211, 1], [1213, .55], [1216, .3], [1220, 0]]), l2 = key(f, [[1218, 1], [1221, .6], [1224, .2], [1228, 0]]);
  bloub(x, 327 + y, 76, G, { q: 1, f, seed: .55, look: [.75, f > 1158 ? .25 : 0] }); const o = { col: INK, ls: -.045 }, S = 38.5, b1 = 341 + up + y, b2 = 365 + y; let e = T('On it.', x + 60, b1, S, o); if (f >= 1127) e = T('I’ve brought in', e + 9, b1, S, o);
  if (f >= 1135) { const d = 33 * lerp(.6, 1, pop(f, 1135, 8)) * (f < 1210 ? 1 : 1 - ramp(f, 1209, 1212)), X = e + 9 + 42 * l1; if (d > 0) bloub(e + 25, b1 - 13, d, BLUE, { f, seed: 2 }); if (f >= 1138) e = T('aurora-web', X, b1, S * .955, { f: 'arch', col: INK, ls: -.045 }); if (f >= 1145) T('for dark mode', e + 9, b1, S, o); }
  if (f >= 1155) { e = T('and', x + 60, b2, S, o); if (f >= 1167) { const d = 33 * lerp(.6, 1, pop(f, 1167, 8)) * (f < 1217 ? 1 : 1 - ramp(f, 1216, 1219)), X = e + 9 + 42 * l2; if (d > 0) bloub(e + 25, b2 - 13, d, RED, { f, seed: 3 }); if (f >= 1171) e = T('pixel-api', X, b2, S * .955, { f: 'arch', col: INK, ls: -.045 }); if (f >= 1181) e = T('to fix the', e + 9, b2, S, o); if (f >= 1194) T('flaky tests', e + 9, b2, S, o); } }
}
// ---- 12. the island on their screen, counting up
function count(f) {
  begin('#333'); c.save(); c.filter = 'blur(9px)'; cover('wall', (f - 1240) / 3, -20, -20, W + 40, H + 40, { z: 1.25, fx: .75, fy: .7 }); c.restore(); const dy = key(f, [[1240, -5], [1244, 5], [1250, 10], [1262, 14.5], [1282, 16.5], [1302, 16.5], [1322, 19], [1337, 20]]), dx = key(f, [[1240, 0], [1282, -2.4], [1322, -4.7], [1337, -5.5]]);
  at(() => monitor(190, 72, 762, 660, () => {
    const n = f < 1260 ? 1 : 2, t = f < 1276 ? 2 : f < 1300 ? 3 : f < 1315 ? 4 : 5, wd = key(f, [[1240, 268], [1259, 268], [1264, 296], [1337, 296]]), X = 571 - wd / 2; box(X, 86, wd, 74, 37, '#000'); c.fillStyle = '#000'; c.fillRect(X, 86, wd, 38);
    const bx = X + 38; if (n > 1) bloub(bx + 23 * pop(f, 1260, 7), 126, 36, RED, { f, seed: 4 }); bloub(bx, 126, 36, BLUE, { f, seed: 1 }); let e = bx + (n > 1 ? 50 : 28); const wh = '#fff', r1 = pop(f, 1259, 6); e = T(String(n), e, 135, 27, { f: 'arch', col: wh }); e = T('agent' + (n > 1 ? 's' : ''), e + 5, 134, 17, { w: 500, col: '#c9c9d0' }); e = T('•', e + 6, 134, 17, { col: '#c9c9d0' });
    const chg = [1276, 1300, 1315].findLast(k => f >= k), k = chg ? pop(f, chg, 7) : 1; clip(() => rr(X, 100, wd, 46, 0), () => { if (k < 1) T('0' + (t - 1), e + 6, 135 - k * 22, 27, { f: 'arch', col: wh, a: 1 - k }); e = T('0' + t, e + 6, 135 + (1 - k) * 22, 27, { f: 'arch', col: wh, a: k }); }); T('tabs', e + 5, 134, 17, { w: 500, col: '#c9c9d0' });
    const o = { col: '#0b0822', ls: -.04 }; box(574, 420, 206, 78, 24, '#ffffffee'); T('Hi I’m Sam,', 604, 452, 17.5, o); T('building a web app', 604, 475, 17.5, o); me(826, 452, 52); box(458, 514, 322, 60, 24, '#ffffffee'); T(URL.join(''), 488, 551, 21, { ...o, w: 500 }); c.fillStyle = INK; c.fillRect(488, 554.5, width(URL.join(''), 21, { ...o, w: 500 }), 1.4);
  }), dx, dy);
}
export const cuts = [[654, hi], [876, link], [938, web], [1011, analyze], [1110, onit], [1240, count]];
