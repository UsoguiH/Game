import { c, W, H, G, LIME, DARK, LIGHT, begin, at, T, width, dot, disc, sq, bloub, tile, ring8, eyes, cover, paper, rings, pop, mix, icon } from './draw.js';
import { clamp, lerp, ramp, key, outCubic, smooth } from './util.js';
const RED = '#e8483f', BLUE = '#3b93f0', VIO = '#8b5cf6', PINK = '#e152b0', CY = '#9af0ee', OR = '#f67137', LI = '#e7cefc', PK = '#f19fec';
// ---- 1. scattered letters fall into one small word
const S1 = [ // on, off, x, y, colour, 1 = square
  [0, 97, 576.5, 177, '#fcfcfc', 0], [0, 98, 882.5, 500.5, '#fafafa', 1],   // the video's first frame
  [98, 101, 274, 439, '#e9a2de', 0], [97, 102, 679, 405, '#ed7b47', 1], [96, 104, 519.5, 438.5, '#f7f7f7', 1], [95, 107, 490.5, 275.5, '#fcfcfc', 0], [97, 111, 780.5, 275.5, '#fafafa', 0], [99, 108, 982.5, 405, '#aaf076', 1],
  [102, 114, 375.5, 275.5, '#fefefe', 1], [102, 111, 578, 342.5, '#fafafa', 0], [104, 116, 172.5, 275.5, '#a7cbc2', 1], [109, 123, 945, 275.5, '#f1a3f0', 1], [122, 138, 677.5, 255.5, '#99f0ef', 1], [122, 139, 478.5, 401, '#ee7744', 1],
  [124, 138, 479.5, 255.5, '#f9f9f9', 0], [124, 140, 677.5, 400.5, '#fbfbfb', 0], [124, 144, 412.5, 328, f => f < 137 ? '#fafafa' : '#b6fa85', 1], [124, 158, 730, 328, f => f < 137 ? '#f9f9f9' : f < 149 ? '#aef97f' : '#fdfdfb', 1],
  [129, 153, 332.7, 328, f => f < 145 ? '#f9f9f9' : '#b5f784', 0], [129, 158, 796, 328, f => f < 149 ? '#e2f762' : f < 153 ? '#a8ed6f' : '#f1fadd', 1], [133, 158, 270.3, 328, f => f < 152 ? '#a1eef0' : '#acf27d', 0], [133, 158, 885.3, 328, f => f < 153 ? '#dccde6' : '#ade67c', 0]];
const L1 = [['M', [[94, [219, 295.5, 131]], [98.5, [219, 344, 131]], [104, [219, 344, 131]], [107.5, [243, 344, 131]], [109.5, [243, 344, 131]], [112, [518.5, 342, 42]], [121, [518.5, 342, 42]], [124, [535.5, 342, 42]], [151, [535.5, 342, 42]], [154, [518.5, 342, 42]]]],
  ['e', [[97, [578, 160, 131]], [100.5, [578, 196, 131]], [104, [578, 196, 131]], [107.5, [578, 268, 131]], [114.6, [578, 268, 131]], [116, [590.6, 342, 42]], [151, [590.6, 342, 42]], [154, [573.6, 342, 42]]]],
  ['e', [[95.3, [369, 420, 131]], [99, [369, 456, 131]], [104, [369, 456, 131]], [107.5, [549, 456, 131]], [112.4, [549, 456, 131]], [114, [572, 364, 42]], [116, [572, 342, 42]], [151, [572, 342, 42]], [154, [555, 342, 42]]]],
  ['t', [[98.8, [866, 396, 131]], [102, [866, 431, 131]], [115, [866, 431, 131]], [116.6, [619, 342, 42]], [121, [619, 342, 42]], [124, [608.5, 342, 42]], [151, [608.5, 342, 42]], [154, [591.5, 342, 42]]]]];
function meet(f) {
  begin(DARK); paper(.55); rings(578, 328, 0, key(f, [[118, 0], [126, 130], [140, 300], [150, 480], [157, 640]]), key(f, [[118, .03], [140, .07], [157, .085]]), 6.6, 2.4);
  for (const [a, b, x, y, col, s] of S1) { if (f < a || f >= b) continue; const k = a ? pop(f, a, 3) : 1; dot(x, y, 15.4 * lerp(.4, 1, k), typeof col === 'function' ? col(f) : col, s); }
  L1.forEach(([ch, k], i) => { if (i && f < k[0][0]) return; const [x, y, s] = key(f, k); T(ch, x, y, s, { f: 'tin', ls: 0, col: '#f4f4f4' }); });
}
// ---- 2. the name types in while the ring grows
const NAME = 'Island', FS = 78;
export function lockup(x, y, { f = 0, t = 99, n = 8, rot = 0, col = '#080808', blinkAt = 0, gap = 0, tint, ringOnly = 0, open = 1 } = {}) { // x = ring centre, y = ring centre
  ring8(x, y, 27, 14.4, col, { n, rot, small: 7, tint }); if (open > 0) eyes(x + .5, y + 1, 21, { col, open });
  let w = x + 53; for (let i = 0; i < NAME.length; i++) { const on = 150 + i * 2.7, dx = 6 * (1 - pop(t, 160 + i * 4.2, 5)); const lw = width(NAME.slice(0, i + 1), FS, { f: 'arch', ls: -.027 }); if (t >= on) T(NAME[i], w + dx + width(NAME.slice(0, i) + NAME[i], FS, { f: 'arch', ls: -.027 }) - width(NAME[i], FS, { f: 'arch', ls: -.027 }), y + 22.5, FS, { f: 'arch', ls: -.027, col }); }
}
export const lockW = () => 53 + 27 + width(NAME, FS, { f: 'arch', ls: -.027 });
function logo(f) {
  begin('#e4e4e4'); paper(.8); const dy = key(f, [[192, 0], [194, -16], [196, -20], [198, -22], [202, -24], [220, -27], [246, -27.4]]), x = 578 - lockW() / 2 + 27;
  lockup(x, 323.4 + dy, { t: f, n: key(f, [[158, 2], [170, 5.4], [184, 7.7], [190, 8]]), rot: key(f, [[158, -.24], [170, -.12], [186, 0]]), open: f < 180 ? 0 : f < 186 ? ramp(f, 180, 186) : f > 218 && f < 228 ? Math.abs(f - 223) / 5 : 1 });
  if (f >= 193) T('github.com/UsoguiH/dynamic-island-windows', 578, 416 + dy, 27, { f: 'tin', al: 'c', col: '#2c2c2c', ls: -.03, a: ramp(f, 192, 196) });
}
// ---- 3. two words pushed apart by a row of dots
const DX = [431, 469, 506, 541, 574, 607, 641, 676];
function team(f) {
  begin('#321'); cover('team', (f - 246) / 2, 0, 0, W, H, { z: key(f, [[246, 1.03], [316, 1.005]]), fy: .5 });
  const l = key(f, [[246, 527], [248.5, 503], [253, 498], [256, 414], [275, 406], [316, 405]]), r = key(f, [[246, 622], [248.5, 641], [253, 645], [256, 700], [275, 706], [316, 702]]);
  T('Dynamic', l, 338, 41, { f: 'tin', al: 'r' }); T('Island', r, 338, 41, { f: 'tin' });
  const off = [306, 311, 306, 307, 300, 305, 301, 317], on = [255, 255, 254.5, 248, 0, 248, 254.5, 255];
  DX.forEach((x, i) => { if (f < on[i] || f >= off[i]) return; const x0 = i === 4 ? x : lerp(574, x, pop(f, on[i] - 1, 4)); dot(x0, 328, 14, i === 5 && f >= 264 && f < 285 ? '#ff6d33' : i === 0 && f >= 278 && f < 289 ? '#f0a5f5' : i === 6 && f >= 294 ? LIME : '#fff', i === 2 && f >= 288); });
  if (f >= 301) dot(641, 167, 14, LIME); if (f >= 302) dot(686, 496, 16, '#fff', 1); if (f >= 306) dot(315, 208, 15, '#fff', 1); if (f >= 310) dot(802, key(f, [[310, 185], [315, 176]]), 14, '#fff'); if (f >= 313) dot(380, 461, 14, LIME);
}
// ---- 4. blue room
function blue(f) {
  begin('#04203f'); cover('blue', (f - 316) / 2, 0, 0, W, H, { z: key(f, [[316, 1.02], [438, 1.06]]), fx: .45 });
  const up = key(f, [[317, 338], [322, 331], [324, 290], [326, 224], [330, 217], [345, 212], [366, 208]]), rise = key(f, [[366, 208], [437, 200]]);
  if (f < 367) T('Dynamic', 261, up, 41, { f: 'tin' }); else T('All in', 260, rise, 41, { f: 'tin' });
  if (f >= 383) { const e = T('one', 682, key(f, [[383, 432], [437, 440]]), 41, { f: 'tin' }); if (f >= 391) T('glance.', e + 9, key(f, [[383, 432], [437, 440]]), 41, { f: 'tin' }); }
  if (f < 324) dot(318, 208, 15, '#8ef5ee', 1); else dot(315, 285, 15 * lerp(.4, 1, pop(f, 325, 4)), '#fff', 1);
  dot(key(f, [[317, 641], [326, 607]]), key(f, [[317, 163], [330, 160]]), f > 424 ? 11 : 14.5, f < 329 ? LIME : '#fff', f > 342 && f < 424);
  dot(890, 171, f > 356 ? 12 : 15.5, f >= 329 && f < 341 ? CY : '#fff'); dot(865, 328, 15, '#fff', f < 368); dot(f < 376 ? 686 : 610, 495, f > 376 && f < 400 ? 12 : 14.5, f >= 356 && f < 366 ? LIME : '#fff');
  dot(336, 461, 14.5, f < 320 ? LIME : f < 341 ? CY : '#fff');
}
// ---- 5. hand and mouse
function mouse(f) {
  begin('#222'); cover('mouse', (f - 438) / 2, 0, 0, W, H, { z: key(f, [[438, 1.22], [460, 1.195], [480, 1.17], [500, 1.14], [520, 1.105], [544, 1.0]]), fx: .5, fy: .6 });
  const y = key(f, [[438, 334], [441, 336.5], [445, 338], [544, 338]]); T('Built for', 211, y, 41, { f: 'tin' });
  if (f < 532) dot(189, 333, 14, f < 448 ? '#f0a5f5' : '#fff'); if (f >= 443 && f < 538) dot(383, 335, 20 * lerp(.4, 1, pop(f, 443, 4)), f < 461 ? LIME : '#fff'); if (f >= 454) dot(426, 336, 14 * lerp(.4, 1, pop(f, 454, 4)), '#fff');
  if (f >= 465) { const e = T('Windows', 714, 338, 41, { f: 'tin' }); if (f >= 475) T('10 & 11', e + 10, 338, 41, { f: 'tin' }); }
}
function desk(f) { begin('#321'); cover('desk', (f - 545) / 2, 0, 0, W, H, { z: key(f, [[545, 1.1], [576, 1.02]]), fx: .5, fy: .4 }); }
// ---- 7. Keep you (Bloub) in the loop
const cell = (f, list, x, y) => { let k; for (const e of list) if (f >= e[0]) k = e; if (!k) return; const s = lerp(.72, 1, pop(f, k[0], 6)); at(() => k[1](f), x, y, s, k[2] ? lerp(-.5, 0, pop(f, k[0], 8)) : 0); };
const bl = (col, seed, d = 77) => f => bloub(0, 0, d, col, { f, seed, look: [Math.sin((f + seed * 9) / 11) * .7, -.1] }), two = (o, i, d, k = .5) => () => { disc(0, 0, d / 2, o); disc(0, 0, d * k / 2, i); };
const GR = [[463, 215.5, [[581, two('#def164', '#e9a49a', 23)], [615, two(PK, PK, 20)]]], [576, 211, [[589, bl(RED, 1)], [626, () => tile(0, 0, 68, LIME, 'timer')]]], [693.5, 217, [[581, two(LI, LI, 43)], [589, two(CY, CY, 44)], [614, two(PK, '#e6d678', 30)]]],
  [461.5, 328, [[583, two(LIME, LIME, 45)], [605, () => tile(0, 0, 69, OR, 'focus'), 1], [617, bl(BLUE, 2)]]], [694, 327.5, [[583, () => tile(0, 0, 68, LI, 'usage')], [617, bl(VIO, 3)]]],
  [461.5, 445, [[581, () => tile(0, 0, 69, OR, 'focus'), 1], [605, two('#a7f277', '#d9b0dc', 25)]]], [576.5, 445, [[589, bl(PINK, 4)], [626, () => tile(0, 0, 70, '#a4f0fc', 'servers')]]], [692.7, 443, [[581, two('#bfe67c', '#4e63d2', 25)]]]];
function loop(f) {
  begin(DARK); paper(.55); GR.forEach(([x, y, l]) => cell(f, l, x, y)); const d = key(f, [[577, 156], [579, 129], [581, 120], [583, 116.5], [654, 116.5]]), x = key(f, [[640, 578], [645, 577], [648, 575], [651, 572], [654, 567]]);
  bloub(x, 328.5, d, G, { q: 1, f, seed: 1.4, look: [f < 583 ? 0 : key(f, [[583, 0], [588, -.8], [604, -.8], [609, .8], [622, .8], [628, 0]]), 0] });
  if (f >= 581) { T('Keep you', key(f, [[581, 410], [583, 403], [587, 399], [591, 396], [595, 393], [603, 390.5], [612, 389], [621, 387], [654, 386]]), 339, 42, { f: 'tin', al: 'r', col: '#e6e6e6' }); T('in the loop', key(f, [[581, 743], [583, 750], [587, 753], [591, 757], [595, 760], [603, 763], [612, 764], [621, 766], [654, 767.5]]), 339, 42, { f: 'tin', col: '#e6e6e6' }); }
}
export const cuts = [[0, meet], [158, logo], [246, team], [316, blue], [438, mouse], [545, desk], [577, loop]];
