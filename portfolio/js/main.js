// Timeline and interaction. Times on the intro are video frames (60 per second), measured from the reference:
//   0–80 loader · 80 blueprint · 94–160 cursors fly in · 155–268 selection frames paint parts
//   268–286 parts pop to full colour · 316–382 spin and slide to the right · 334–395 text · 344–440 glyphs
import { Stage, THREE, VIEW_H } from './stage.js';
import { arcade } from './arcade.js';
import { robot } from './robot.js';
import { bitmap, ledW } from './kit.js';
import { Ribbons } from './ribbon.js';
import { play, sound } from './sfx.js';
import { content as X } from './content.js';

const $ = s => document.querySelector(s), card = $('#card'), col = $('#col'), over = $('#over'), pop = $('#pop'), pill = $('#pill'), checker = $('#checker'), page = $('#page'), scroll = $('#scroll'), index = $('#index');
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, out3 = k => 1 - (1 - cl(k)) ** 3, out5 = k => 1 - (1 - cl(k)) ** 5, io = k => (k = cl(k), k * k * (3 - 2 * k));
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), md = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, Q = new URLSearchParams(location.search);
// smooth keyframes (monotone cubic)
function keys(k) { const n = k.length, m = k.map((p, i) => { if (!i || i === n - 1) return 0; const a = (p[1] - k[i - 1][1]) / (p[0] - k[i - 1][0]), b = (k[i + 1][1] - p[1]) / (k[i + 1][0] - p[0]); return a * b <= 0 ? 0 : 2 * a * b / (a + b); }); return x => { if (x <= k[0][0]) return k[0][1]; if (x >= k[n - 1][0]) return k[n - 1][1]; let i = 0; while (x > k[i + 1][0]) i++; const h = k[i + 1][0] - k[i][0], t = (x - k[i][0]) / h, t2 = t * t, t3 = t2 * t; return k[i][1] * (2 * t3 - 3 * t2 + 1) + m[i] * h * (t3 - 2 * t2 + t) + k[i + 1][1] * (3 * t2 - 2 * t3) + m[i + 1] * h * (t3 - t2); }; }

// ───────────────────────── measured curves
const YAW0 = keys([[80, -152], [85, -141], [97, -118], [109, -104], [121, -91], [133, -80], [145, -70], [157, -60], [170, -50], [181, -42], [190, -36], [202, -29], [214, -23], [226, -18], [238, -13], [250, -10], [262, -7], [274, -5], [286, -3], [300, -1], [310, 2]]);
const SPIN = keys([[310, 0], [316, .018], [322, .06], [328, .127], [331, .165], [334, .215], [337, .29], [340, .41], [343, .485], [346, .585], [349, .675], [352, .765], [355, .825], [358, .87], [361, .912], [364, .941], [370, .976], [376, .991], [382, .997], [400, 1]]);
const SCALE = keys([[80, .60], [85, .62], [97, .67], [121, .745], [145, .80], [190, .87], [214, .925], [262, .985], [286, 1]]);
const POSX = keys([[310, 0], [316, .01], [331, .12], [334, .185], [337, .265], [340, .375], [343, .515], [346, .575], [349, .645], [352, .715], [355, .775], [358, .82], [361, .85], [364, .875], [370, .92], [382, .965], [394, .985], [430, 1]]);
const PANEL = keys([[312, 1.03], [322, .967], [328, .935], [334, .814], [340, .594], [343, .47], [346, .37], [349, .30], [352, .25], [358, .163], [364, .093], [370, .062], [376, .039], [382, .018], [394, .003], [400, 0]]);
const TX = keys([[334, 92], [340, 67], [346, 45], [352, 31], [358, 19], [364, 10], [370, 6], [376, 3], [382, 1], [394, 0]]), TY = keys([[334, 42], [340, 34], [346, 25], [352, 18], [358, 9], [364, 5], [370, 3], [382, 0]]);
const TS = keys([[334, .68], [340, .745], [346, .825], [352, .885], [358, .925], [364, .96], [370, .98], [376, .99], [394, 1]]), TR = keys([[334, -8], [340, -5.6], [346, -3.6], [352, -2.3], [358, -1.2], [364, -.5], [376, 0]]);
const PYAW = keys([[2, -30], [4, 5], [6, 45], [9, 88], [12, 132], [15, 150], [18, 158], [30, 166], [48, 168]]);

// ───────────────────────── content → DOM
const ic = {
  x: '<svg viewBox="0 0 20 20"><path d="M11.7 8.6 18 1.4h-1.5l-5.5 6.300L6.600 1.400H1.500l6.700 9.600-6.700 7.600H3l5.800-6.700 4.700 6.700h5zM9.700 10.900l-.700-1L3.600 2.500h2.300l4.400 6.200.700 1 5.600 7.900h-2.300z"/></svg>',
  discord: '<svg viewBox="0 0 24 20"><path d="M20 3.200A17 17 0 0 0 15.700 2l-.6 1.200a16 16 0 0 0-6.200 0L8.300 2A17 17 0 0 0 4 3.200C1.300 7.200.6 11 .9 14.900A17 17 0 0 0 6.200 17.500l1.100-1.900-1.800-.9.500-.4a12 12 0 0 0 12 0l.500.400-1.800.900 1.100 1.900a17 17 0 0 0 5.300-2.600c.400-4.500-.800-8.300-3.100-11.700zM8.400 12.700c-1 0-1.900-1-1.900-2.200s.8-2.200 1.900-2.200 1.900 1 1.900 2.200-.8 2.200-1.900 2.200zm7.200 0c-1 0-1.900-1-1.900-2.200s.8-2.200 1.900-2.200 1.900 1 1.900 2.200-.8 2.200-1.900 2.200z"/></svg>',
  github: '<svg viewBox="0 0 20 20"><path d="M10 .800a9.400 9.400 0 0 0-3 18.300c.500.100.650-.200.650-.450v-1.700c-2.600.600-3.200-1.200-3.200-1.200-.400-1.100-1-1.400-1-1.400-.900-.600.050-.600.050-.600 1 .050 1.450 1 1.450 1 .850 1.450 2.200 1 2.750.800.100-.600.350-1 .600-1.250-2.100-.250-4.300-1.050-4.300-4.650 0-1 .350-1.850 1-2.500-.100-.250-.450-1.200.100-2.500 0 0 .800-.250 2.600.950a9 9 0 0 1 4.700 0c1.800-1.200 2.600-.950 2.600-.950.500 1.300.200 2.250.100 2.500.600.650 1 1.500 1 2.500 0 3.600-2.200 4.400-4.300 4.650.350.300.650.850.650 1.750v2.600c0 .250.150.550.650.450A9.400 9.400 0 0 0 10 .800z"/></svg>',
  on: '<svg viewBox="0 0 22 20"><path d="M2 7.200h3.600L10.500 3v14L5.600 12.800H2z"/><path d="M13.500 6.800q2 3.200 0 6.400M16.500 4.500q3.700 5.500 0 11" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linecap="round"/></svg>',
  off: '<svg viewBox="0 0 22 20"><path d="M2 7.200h3.600L10.500 3v14L5.600 12.800H2z"/><path d="M14 7.500l5 5M19 7.500l-5 5" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linecap="round"/></svg>',
};
const gly = '<span class="gl"><svg></svg></span>', words = X.work;
col.innerHTML = `<h1>${esc(X.headline)}</h1><p id="sub">I work in ${gly}<b>${esc(words[0])}</b>, ${gly}<b>${esc(words[1])}</b> and ${gly}<b>${esc(words[2])}</b>.</p><div class="sp1"></div><div class="low">
<section id="about"><h2>About</h2>${X.about.map(p => `<p>${md(p)}</p>`).join('')}</section><div class="sp2"></div>
<section id="stack"><h2>Stack</h2><dl>${X.stack.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${b.map(esc).join(' · ')}</dd>`).join('')}</dl></section><div class="sp3"></div><div id="icons"></div></div>`;
$('#icons').innerHTML = X.socials.map(s => s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener" aria-label="${esc(s.label)}">${ic[s.id]}</a>` : `<button class="off" data-tip="${esc(s.label)} is not linked yet" aria-label="${esc(s.label)}, not linked yet">${ic[s.id]}</button>`).join('') + `<button id="snd" aria-label="Sound" aria-pressed="true">${ic.on}</button>`;

// every word gets a mask so lines can slide up into place
function mask(el) { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), t = []; while (w.nextNode()) if (w.currentNode.data.trim() && !w.currentNode.parentNode.closest('svg')) t.push(w.currentNode); const r = []; for (const n of t) { const f = document.createDocumentFragment(); for (const p of n.data.split(/(\s+)/)) { if (!p) continue; if (/^\s+$/.test(p)) { f.append(' '); continue; } const a = document.createElement('span'), i = document.createElement('i'); a.className = 'w'; i.textContent = p; a.append(i); f.append(a); r.push(i); } n.replaceWith(f); } return r; }
const T = []; const reg = (el, t0) => T.push({ el, is: mask(el), t0, v: -1 });
reg($('h1'), 333.5); reg($('#sub'), 338); reg($('#about h2'), 348); document.querySelectorAll('#about p').forEach((p, i) => reg(p, 349.5 + i * 5)); reg($('#stack h2'), 365); document.querySelectorAll('dt').forEach((e, i) => { reg(e, 367.5 + i * 5); reg(e.nextElementSibling, 367.5 + i * 5); });
const lineOf = new Map(); function lines() { for (const t of T) { let y = null, n = -1; for (const i of t.is) { const o = i.parentNode.offsetTop; if (y === null || Math.abs(o - y) > 4) { y = o; n++; } lineOf.set(i, n); } } }
function text(f, x = -1) {           // f = intro frame, x = frames since leaving the page (or -1)
  for (const t of T) { const key = x >= 0 ? 1000 + x : cl(f - t.t0, 0, 24); if (key === t.v) continue; t.v = key; for (const i of t.is) { const n = lineOf.get(i) || 0; let y; if (x >= 0) y = -115 * io((x - 1 - (t.t0 > 345 ? 1.5 : 0) - n * .4) / 5); else y = 115 * (1 - out5((f - t.t0 - n * 1.1) / 17)); i.style.transform = Math.abs(y) < .05 ? '' : `translateY(${y.toFixed(1)}%)`; } }
  const icn = $('#icons'); icn.style.opacity = x >= 0 ? 1 - cl(x / 6) : cl((f - 384) / 10); icn.style.pointerEvents = f > 390 && x < 0 ? '' : 'none';
}
// glyphs inside the second line
const G = [...document.querySelectorAll('.gl')], B = [...document.querySelectorAll('#sub b')], gsvg = [
  k => { const a = out3((k - 340) / 8) * (1 - io((k - 385) / 5)), b = out3((k - 361) / 6); return [a <= 0 ? 0 : mix(.92, 1.86, b) * a, `<g transform="scale(${a})"><path d="M0 100L46 8 92 100Z" transform="translate(${mix(-90, 0, b)} 0)" opacity="${b}"/><circle cx="${mix(42, 138, b)}" cy="55" r="${46 * cl((k - 339) / 7)}"/></g>`]; },
  k => { const a = out3((k - 360) / 7) * (1 - io((k - 409) / 5)), b = out3((k - 383) / 7); return [a <= 0 ? 0 : mix(1.35, 1.75, b) * a, `<g fill="none" stroke="currentColor" stroke-width="17"><path d="M48 14L12 54 48 94"/><path d="M${mix(76, 116, b)} 14l36 40-36 40"/><path d="M96 6L66 104" opacity="${b}" transform="translate(0 ${(1 - b) * 40})"/></g>`]; },
  k => { const a = out3((k - 387) / 7) * (1 - io((k - 435) / 5)), b = out3((k - 408) / 6); return [a <= 0 ? 0 : mix(.95, 1.85, b) * a, `<g transform="translate(0 55) scale(${a}) translate(0 -55)"><path d="M4 8L88 55 4 102Z"/><path d="M4 8L88 55 4 102Z" transform="translate(${mix(20, 88, b)} 0)" opacity="${b}"/></g>`]; }];
let gk = -1; function glyphs(f) { const q = f > 445 ? 445 : f < 335 ? 335 : f; if (q === gk) return; gk = q; G.forEach((g, i) => { const [w, h] = gsvg[i](q); g.style.width = w * .78 + 'em'; g.style.marginRight = w > .02 ? .30 * Math.min(1, w) + 'em' : 0; const s = g.firstChild; s.setAttribute('viewBox', `0 0 ${Math.max(1, w * 100)} 110`); s.setAttribute('preserveAspectRatio', 'xMinYMid slice'); s.innerHTML = h; }); B.forEach((b, i) => b.classList.toggle('on', q > [341, 362, 389][i])); }

// ───────────────────────── stage
const fonts = Promise.all([document.fonts.load('600 40px Inter'), document.fonts.load('700 40px Overpass')]).catch(() => { });
const st = new Stage($('#gl')), rib = new Ribbons();
const data = { name: X.name, sections: X.sections }, M = { arcade: arcade(st.scene, data), robot: robot(st.scene, data) }; let m = null, W, H, u, port, R0 = { x: 0, y: 0, w: 1, h: 1 };
let mode = 'intro', f = 0, tau = -1, pageName = 'work', hot = null, pin = false, pinOwner = null, hoverT = 0, popK = 0, popFor = null, mouse = [0, 0], msm = [0, 0], ptr = [-1e4, -1e4], idleAt = 0, slideT = 0, slideI = 0, live = 0, spun = 0, frames = null, boxes = {}, target = null;
const bits = {}; for (const p of X.projects) p.images.forEach(n => { const i = new Image(); i.onload = () => bits[n] = i; i.src = `img/${n}.webp`; });

function layout() {
  const b = card.getBoundingClientRect(); W = b.width; H = b.height; port = innerWidth <= innerHeight; u = port ? W / 387 : Math.min(W / 774, H / 440); document.documentElement.style.setProperty('--u', u + 'px'); card._r = b; stageRect(); st.size(W, H, Math.min(R0.h / VIEW_H, R0.w / (port ? 3.5 : 3.6)), Math.min(devicePixelRatio || 1, 2)); over.setAttribute('viewBox', `0 0 ${W} ${H}`); lines(); T.forEach(t => t.v = -1); gk = -1; frames = null; mark();
}
function stageRect() { const e = port ? $('.sp1') : $('#stage'), r = e.getBoundingClientRect(), c = card._r; R0 = { x: port ? 0 : r.left - c.left, y: r.top - c.top, w: port ? W : r.width, h: r.height }; }
const partIs = (n, k) => n === k || n.startsWith(k + ':');
function pose(fr) {                  // place the machine for an intro frame
  const P = port ? { ...m.pose, ...m.poseP } : m.pose, sp = SPIN(fr), yaw = (fr < 310 ? YAW0(fr) : mix(2, 360 + P.yaw * 57.2958, sp)) * Math.PI / 180, k = POSX(fr), c = st.world(W / 2, H / 2), d = st.world(R0.x + R0.w / 2, R0.y + R0.h / 2), s = SCALE(fr) * P.s, e = io((fr - 330) / 45);
  m.root.position.set(mix(c[0], d[0] + P.dx, k), mix(c[1], d[1], k) + P.dy + (1 - SCALE(fr)) * .55, 0); m.root.scale.setScalar(s); m.root.rotation.set(mix(.02, P.pitch, e) + msm[1] * .05 * live, yaw + msm[0] * .13 * live, P.roll * e, 'ZXY'); st.focus.copy(m.root.position);
}
function selFrames() {                // selection rectangles, taken from where the parts sit near the end of the slow turn
  const keep = f; pose(262); m.root.updateMatrixWorld(true); frames = m.frames.map((o, i) => { const b = st.box(o), w = b[2] - b[0], h = b[3] - b[1], q = u; return i === 0 ? [b[0] - w * .13, Math.max(9 * q, b[1] - 12 * q), b[2] + w * .13, b[3] + 9 * q] : i === 1 ? [b[0] + w * .10, b[1] - 12 * q, b[0] + w * .74, b[3] + 12 * q] : [b[0] + w * .02, b[1] - 9 * q, b[2] + 10 * q, b[3] + 14 * q]; }); pose(keep);
}
// growth of each selection frame, and the drag of the middle one (measured)
const GR = [[keys([[167, 0], [181, .045], [190, .205], [196, .35], [199, .69], [202, .88], [208, 1]]), 165, .8], [keys([[178, 0], [190, .06], [196, .10], [202, .27], [208, .66], [214, 1]]), 176, .8], [keys([[156, .02], [169, .17], [181, .85], [190, 1]]), 155, 1]];
const DRAG = keys([[208, -.60], [214, -.86], [226, -.86], [232, -.80], [238, -.50], [244, -.19], [250, -.05], [258, 0]]);
const CUR = [[242, -44, 9, 109], [-250, -92, 9.5, 121], [255, 24, 8.5, 90]];
function overlay(fr) {
  if (fr >= 312 || mode !== 'intro') { if (over.firstChild) over.innerHTML = ''; for (let i = 0; i < 3; i++) st.rect(i, null); return; } let h = ''; const cx = W / 2, cy = H / 2;
  if (fr < 84) h += loader(fr, cx, cy);
  if (fr > 86 && !frames) selFrames();
  if (frames) for (let i = 0; i < 3; i++) {
    const F = frames[i], [g, t0] = GR[i], k = g(fr), w = F[2] - F[0], hh = F[3] - F[1], dx = i === 1 ? DRAG(fr) * w * (fr < 208 ? cl((fr - 196) / 12) : 1) : 0, gx = i === 2 ? Math.pow(k, .8) : k, x0 = F[0] + dx, y0 = F[1], x1 = x0 + w * gx, y1 = y0 + hh * k, end = m.pops[[1, 2, 4][i]][1] + 1, on = fr > t0 && fr < end + 6, a = on ? 1 - cl((fr - end) / 6) : 0;
    st.rect(i, on && fr < end ? [x0, y0, x1, y1] : null);
    if (a > 0) { const s = Math.max(1, u * .9), q = 3.1 * u * .5 + .6, lw = 27 * u * .8, ly = y1 + 4 * u, mx = (x0 + x1) / 2; h += `<g opacity="${a}"><rect x="${x0}" y="${y0}" width="${x1 - x0}" height="${y1 - y0}" fill="none" stroke="#7fcde2" stroke-width="${s}"/>` + [[x0, y0], [x1, y0], [x0, y1], [x1, y1]].map(p => `<rect x="${p[0] - q}" y="${p[1] - q}" width="${q * 2}" height="${q * 2}" fill="#fff" stroke="#7fcde2" stroke-width="${s}"/>`).join('') + `<rect x="${mx - lw / 2}" y="${ly}" width="${lw}" height="${6.4 * u}" rx="${u * .8}" fill="#27a5dd"/><text x="${mx}" y="${ly + 4.9 * u}" text-anchor="middle" font-size="${4.6 * u}" font-weight="600" fill="#fff" font-family="Inter">${Math.round((x1 - x0) / u * 1.5)} × ${Math.round((y1 - y0) / u * 1.5)}</text></g>`; }
    // cursor
    const [ox, oy, tt, c0] = CUR[i], ap = Math.exp(-(fr - c0) / tt); if (fr < c0) continue; let px = x0 + ox * u * ap * (fr < t0 ? 1 : cl(1 - (fr - t0) / 6)), py = y0 + oy * u * ap, sz = (3.2 + 14 * ap) * u, rot = ap * [-30, 60, 0][i]; if (fr > t0) { px += (x1 - x0); py += (y1 - y0); }
    let al = 1; if (i === 2 && fr > 206) { const q = fr - 206; px += Math.sin(q / 24) * 116 * u; py -= 240 * u * io(q / 34); al = 1 - cl((fr - 236) / 12); } if (i === 0 && fr > 214) { const q = fr - 214; px += 150 * u * io((q - 10) / 24); py += 80 * u * Math.sin(q / 14); al = 1 - cl((q - 16) / 10); } if (i === 1 && fr > 258) { const q = fr - 258, e2 = io((fr - 285) / 24); px += -70 * u * e2 - w * .55 * io(q / 14); py -= hh * .55 * io(q / 14) + 150 * u * e2; al = 1 - cl((fr - 302) / 8); }
    if (al > 0) h += `<path d="M0 0L5.500 16.500 8.400 9.600 15.600 7.200Z" transform="translate(${px} ${py}) rotate(${rot}) scale(${sz / 15})" fill="#e61ab4" stroke="#fff" stroke-width="1.200" opacity="${al}"/>`;
  }
  over.innerHTML = h;
}
function loader(fr, x, y) {          // small grey figure of the machine, a spinner for its head; shrinks as it finishes
  const k = fr < 31 ? 1 : mix(1, .52, io((fr - 31) / 30)), a = fr < 6 ? fr / 6 : 1 - cl((fr - 80) / 4), solid = cl((fr - 56) / 6), t = fr / 60, s = u * k; let h = `<g opacity="${a}" transform="translate(${x} ${y + 2 * u}) scale(${s})" fill="#e5e5e8" stroke="none">`; const sp = (cx, cy, r) => { let q = ''; for (let i = 0; i < 8; i++) q += `<rect x="-1.150" y="${-r}" width="2.300" height="${r * .5}" rx="1" transform="translate(${cx} ${cy}) rotate(${i * 45})" fill="#a9a9ad" opacity="${.25 + .75 * (((i - Math.floor(t * 12)) % 8 + 8) % 8) / 7}"/>`; return `<g opacity="${1 - solid}">${q}</g><circle cx="${cx}" cy="${cy}" r="${r * .72}" fill="none" stroke="#d9d9dd" stroke-width="${r * .42}" opacity="${solid}"/>`; };
  if (m.id === 'arcade') { const q = Math.sin(t * 5.2) * 24; h += `<g transform="translate(0 16) rotate(${q})"><rect x="-2.800" y="-30" width="5.600" height="32" rx="2.800"/>${sp(0, -39, 8)}</g><path d="M-13 14h26a6 6 0 0 1 6 6v9h-38v-9a6 6 0 0 1 6-6z"/>`; }
  else { const q = Math.sin(t * 6) * 26; h += `<g transform="translate(0 -28)">${sp(0, 0, 9)}</g><rect x="-9" y="-16" width="18" height="21" rx="5"/>` + [[1, -12], [-1, 12]].map(([d, X_]) => `<rect x="-2.400" y="0" width="4.800" height="18" rx="2.400" transform="translate(${X_} -13) rotate(${q * d})"/><rect x="-2.900" y="0" width="5.800" height="24" rx="2.900" transform="translate(${-X_ * .38} 3) rotate(${q * d})"/>`).join(''); }
  return h + '</g>';
}

// ───────────────────────── per-part look
const pivot = new THREE.Vector3();
function prepare(mm) { for (const p of Object.values(mm.parts)) { p.base = p.group.position.clone(); const b = new THREE.Box3(), t = new THREE.Vector3(); mm.root.updateMatrixWorld(true); const inv = p.group.parent.matrixWorld.clone().invert(); for (const o of p.meshes) { o.geometry.computeBoundingBox(); const q = o.geometry.boundingBox.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld)); b.union(q); } p.center = b.getCenter(t); p.grey = 0; p.sc = 1; } }
function parts(fr, dt) {
  const hs = hot || (mode === 'toPage' && target);
  for (const [n, p] of Object.entries(m.parts)) {
    const q = m.pops.find(x => partIs(n, x[0])) || m.pops.at(-1), k = fr - q[1], intro = mode === 'intro' && fr < 330, shown = !intro || k >= 0; p.u.uReveal.value = shown ? 1 : 0; const e = intro && shown ? 1 - out3(k / 13) : 0; p.u.uFade.value = e * .92; p.u.uWire.value = cl((fr - 80) / 5);
    const fam = hs && (n === hs || (hs === 'deck' && n.startsWith('btn')) || (n === 'screen' && (hs === 'deck' || hs.startsWith('btn')))); p.grey += ((hs && !fam ? 1 : 0) - p.grey) * Math.min(1, dt * 7.5); if (Math.abs(p.grey) < .003) p.grey = 0; p.u.uGrey.value = p.grey;
    let s = 1 + e * .10; const want = hs === n && !n.startsWith('btn') ? 1.035 : 1; p.sc += (want - p.sc) * Math.min(1, dt * 12); s *= p.sc; if (mode === 'toPage' && n === target) { const g = out3(tau / 4); s *= mix(1, 1.42, g); p.u.uFade.value = io((tau - 4) / 4) * .7; } p.group.scale.setScalar(s); p.group.position.copy(p.center).addScaledVector(pivot.copy(p.center).sub(p.base), -s);
  }
}

// ───────────────────────── what the pixel screens show
const cache = {}; const SL = []; for (const p of X.projects) for (const n of p.images) if (!/title|gear/.test(n)) SL.push([n, p.name]);
function screens(t, dt) {
  const L = m.led.clear(), c = L.c, r = L.r; if (mode === 'intro' && f < 268) { if (Math.floor(t * 2) % 2) L.text('LOADING', (c - ledW('LOADING')) / 2, r / 2 - 4); L.flush(); return; }
  const sec = hot?.startsWith('btn:') && X.sections.find(s => 'btn:' + s.id === hot)?.label;
  if (sec) { L.text(sec, (c - ledW(sec)) / 2, r / 2 - 6); L.text('PRESS', (c - 29) / 2, r - 14); for (let x = 0; x < c; x += 2) { L.set(x, 6, .5); L.set(x, r - 22, .5); } L.flush(); return; }
  slideT += dt; if (slideT > 3.6) { slideT = 0; slideI = (slideI + 1) % SL.length; }
  const get = i => { const [n] = SL[(i + SL.length) % SL.length], k = m.id + n; return cache[k] ||= bits[n] && bitmap(bits[n], c, r - 12); }; const a = get(slideI), z = get(slideI - 1), w = io(slideT / .5); if (z && w < 1) L.img(z, 1, -w * c | 0); if (a) L.img(a, 1, (1 - w) * c | 0);
  for (let y = r - 12; y < r; y++) for (let x = 0; x < c; x++) L.set(x, y, 0); const s = SL[slideI][1].toUpperCase() + '  -  ', sw = s.length * 6, off = (t * 26) % sw; for (let x = -off; x < c; x += sw) L.text(s, Math.round(x), r - 9); L.flush();
}

// ───────────────────────── popovers
const gh = X.socials.find(s => s.url) || X.socials[0];
const POP = {
  about: ['above', () => { const d = new Date(), q = d.getHours() % 12 * 30 + d.getMinutes() / 2, n = d.getMinutes() * 6; return `<div class="clock"><svg viewBox="0 0 60 60" stroke="#8d8d92" stroke-width="1" stroke-linecap="round">${[...Array(12)].map((_, i) => `<path d="M30 6v${i % 3 ? 4 : 7}" transform="rotate(${i * 30} 30 30)"/>`).join('')}<path d="M30 30V16" stroke="#fff" stroke-width="1.800" transform="rotate(${q} 30 30)"/><path d="M30 30V11" stroke="#fff" stroke-width="1.100" transform="rotate(${n} 30 30)"/><path d="M30 33V9" stroke="#a267f5" stroke-width=".7" transform="rotate(${d.getSeconds() * 6} 30 30)"/></svg><div><b>${esc(X.name)}</b> makes games<br>with <b>three.js</b> and <b>Blender</b></div></div>`; }],
  socials: ['below', () => `<div class="soc">${gh.url ? `<a href="${esc(gh.url)}" target="_blank" rel="noopener">${ic[gh.id]}<span>github.com/<b>${esc(gh.handle)}</b></span></a>` : `<span class="row">No links yet</span>`}<div class="prof"><canvas width="24" height="24"></canvas><div><b>${esc(X.name)}</b><br>@${esc(gh.handle)}</div></div><div class="links">${X.socials.map(s => s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener" aria-label="${esc(s.label)}">${ic[s.id]}</a>` : `<span title="${esc(s.label)}: not linked yet">${ic[s.id]}</span>`).join('')}</div></div>`],
  cv: ['below', () => `<div class="sheet"><b>Curriculum vitae</b><button data-go="cv">Open CV</button><i><b>${esc(X.name)}</b>${esc(X.stack[1][1].slice(0, 3).join(', '))}<br>${X.projects.length} projects</i></div>`],
  contact: ['left', () => `<div class="coinp"><b>One coin, one message</b><br>${X.email ? esc(X.email) + `<button data-copy="${esc(X.email)}">Copy email</button>` : `Find me on ${esc(gh.label)}<button data-copy="${esc(gh.url)}">Copy link</button>`}</div>`],
};
const popOf = n => n && ({ marquee: 'about', head: 'about', antenna: 'socials', card: 'cv', coin: 'contact' }[n] || (n.startsWith('btn:') && pin && POP[n.slice(4)] ? n.slice(4) : null));
const PILL = { screen: 'Explore work', chest: 'Explore work', deck: 'Move the stick' }; const pillOf = n => n && (PILL[n] || (n.startsWith('btn:') && !popOf(n) ? X.sections.find(s => 'btn:' + s.id === n)?.label : ''));
function face(c) { const g = c.getContext('2d'); g.fillStyle = '#e61ab4'; g.fillRect(0, 0, 24, 24); g.fillStyle = '#fff'; g.fillRect(5, 6, 14, 12); g.fillRect(11, 2, 2, 4); g.fillStyle = '#2d1f48'; g.fillRect(7, 9, 10, 6); g.fillStyle = '#1fe5dc'; g.fillRect(8, 10, 2, 4); g.fillRect(14, 10, 2, 4); }
let ps = { w: 0, h: 0, x: 0, y: 0, side: '' };
function popover(dt) {
  const want = mode === 'home' ? popOf(hot) : null, src = hot;
  if (want && (popFor !== want || ps.src !== src) && popK < .35) { popFor = want; ps.src = src; const [side, html] = POP[want]; pop.innerHTML = html(); pop.querySelectorAll('canvas').forEach(face); ps.side = m.side?.[src] || side; ps.w = pop.offsetWidth; ps.h = pop.offsetHeight; popK = 0; placePop(); play('pop'); }
  const up = want && want === popFor && ps.src === src; popK = cl(popK + (up ? dt / .26 : -dt / .15)); if (popK <= 0) { if (pop.style.visibility !== 'hidden') { pop.style.visibility = 'hidden'; pop.style.opacity = 0; } if (!want) popFor = null; return; }
  placePop(); const k = up ? 1 - Math.pow(1 - popK, 3) * Math.cos(popK * 3.4) : io(popK), s = mix(.55, 1, k); pop.style.visibility = 'visible'; pop.style.opacity = cl(popK * 2.4); pop.style.filter = popK < 1 && !port ? `blur(${((1 - popK) * 5).toFixed(1)}px) brightness(${mix(1.9, 1, popK).toFixed(2)})` : ''; pop.style.transform = `translate(${ps.x}px,${ps.y}px) rotate(${((1 - k) * 4).toFixed(2)}deg) scale(${s.toFixed(3)})`; pop.style.pointerEvents = up && popFor !== 'about' ? 'auto' : 'none'; const c = pop.querySelector('.clock'); if (c && Math.floor(performance.now() / 1000) !== ps.sec) { ps.sec = Math.floor(performance.now() / 1000); c.outerHTML = POP.about[1](); }
}
function placePop() {
  const p = m.parts[ps.src]; if (!p) return; const b = st.box(ps.src.startsWith('btn') ? [p.cap] : p.anchor || p.meshes.slice(0, 2)), g = 11; let { w, h, side } = ps, x, y, nx, ny, cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; if (port && side === 'left') side = 'above';
  if (side === 'left' && b[0] - w - g < 6) side = 'above'; if (side === 'above' && b[1] - h - g < 6) side = 'below'; if (side === 'below' && b[3] + h + g > H - 6) side = b[0] - w - g > 6 ? 'left' : 'above';
  if (side === 'above') { x = cx - w * .62; y = b[1] - h - g; ny = h; } else if (side === 'below') { x = cx - w * .5; y = b[3] + g; ny = 0; } else { x = b[0] - w - g; y = cy - h * .5; } x = cl(x, 8, W - w - 8); y = cl(y, 8, H - h - 8); if (side === 'left') { nx = w; ny = cl(cy - y, 16, h - 16); } else nx = cl(cx - x, 18, w - 18); ps.x = x; ps.y = y; pop.style.setProperty('--nx', nx + 'px'); pop.style.setProperty('--ny', ny + 'px'); pop.style.transformOrigin = `${nx}px ${ny}px`;
}
let ledT = 0, pk = 0, px = 0, py = 0, tip = '', tipAt = null;
function pillUp(dt) { const s = (mode === 'home' && !(popK > 0 && popOf(hot)) && pillOf(hot)) || (tipAt && tipAt.dataset.tip) || ''; if (s && s !== tip) { pill.textContent = tip = s; } let tx = ptr[0] + 8, ty = ptr[1] + 16; if ((stepped || ptr[0] < -999) && hot && m.parts[hot]) { const b = st.box(hot.startsWith('btn') ? [m.parts[hot].cap] : m.parts[hot].meshes.slice(0, 1)); tx = (b[0] + b[2]) / 2 - pill.offsetWidth / 2; ty = (b[1] + b[3]) / 2 - 12; if (hot.startsWith('btn')) ty = b[1] - 34; } if (pk < .03) { px = tx; py = ty; } const q = Math.min(1, dt * 15); px += (tx - px) * q; py += (ty - py) * q; pk = cl(pk + (s ? dt / .14 : -dt / .12)); if (pk <= 0) tip = ''; pill.style.opacity = pk; pill.style.transform = `translate(${cl(px, 6, W - pill.offsetWidth - 6)}px,${cl(py, 6, H - 34)}px) scale(${mix(.7, 1, out3(pk))},${mix(.85, 1, pk)})`; }

// ───────────────────────── picking and actions
let stepped = false, drag = null, graceT = 0;
const reachable = () => ['deck'].concat(m.order).map(n => m.parts[n]).filter(Boolean);
function setHot(n, by) { if (n === hot) return; hot = n; if (by !== 'keep') pin = false; card.classList.toggle('hot', !!n); if (n) play('tick'); }
function act(n) {
  if (!n || mode !== 'home') return; const id = n.startsWith('btn:') ? n.slice(4) : m.act[n]; if (n.startsWith('btn:')) { m.press = n; setTimeout(() => m.press = null, 140); play('click'); }
  if (id === 'work' || id === 'cv') { if (id === 'cv' && n === 'card' && coarse && !pin) { pin = true; return; } return open(id, n); }
  if (id === 'about' || id === 'stack') { col.classList.add('pick'); for (const s of ['about', 'stack']) $('#' + s).classList.toggle('sel', s === id); clearTimeout(act.t); act.t = setTimeout(() => col.classList.remove('pick'), 2600); if (port) $('#' + id).scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'center' }); if (n === 'marquee' || n === 'head') pin = true; return; }
  if (id === 'contact') { m.coin(); play('coin'); if (n.startsWith('btn:')) { hot = 'coin'; } pin = true; stepped = true; return; }
  pin = true; stepped = true; if (id === 'socials') play('click');
}
let coarse = matchMedia('(pointer: coarse)').matches;
const local = e => [e.clientX - card._r.left, e.clientY - card._r.top];
card.addEventListener('pointermove', e => {
  const p = local(e); const dx = p[0] - ptr[0]; ptr = p; mouse = [cl((p[0] / W - .5) * 2, -1, 1), cl((p[1] / H - .5) * 2, -1, 1)]; tipAt = e.target.closest?.('[data-tip]'); if (e.pointerType === 'touch' && !drag) return;
  if (drag) { const k = 34 * u; m.stickV = [cl((p[0] - drag[0]) / k, -1, 1), cl((drag[1] - p[1]) / k, -1, 1)]; step(); return; }
  if (mode !== 'home') return; if (e.target.closest?.('#pop')) { graceT = 0; return; } if (e.target.closest?.('#icons,#col section')) { if (hot && !pin) graceT ||= performance.now(); return; }
  const h = st.pick(p[0], p[1], reachable().concat(m.parts.body)), n = h && h.part.name !== 'body' ? h.part.name : null; if (m.nudge && h && Math.abs(dx) < 90) m.nudge(cl(dx, -30, 30) * .0016);
  if (stepped && Math.hypot(e.movementX || 0, e.movementY || 0) < 1) return; if (n) { if (pin && n === hot) { graceT = 0; return; } stepped = false; graceT = 0; setHot(n); } else if (hot) graceT ||= performance.now();
});
card.addEventListener('pointerleave', () => { graceT ||= performance.now(); tipAt = null; mouse = [0, 0]; });
card.addEventListener('pointerdown', e => {
  sound.wake(); coarse = e.pointerType === 'touch'; if (mode !== 'home' || e.target.closest('a,button,#pop')) return; const p = ptr = local(e), h = st.pick(p[0], p[1], reachable().concat(m.parts.body)); card._down = [...p, h && h.part.name];
  if (h?.part.name === 'deck' && m.id === 'arcade') { const s = st.project(m.stickAt()); if (Math.hypot(p[0] - s[0], p[1] - s[1]) < 62 * u) { drag = p; card.setPointerCapture(e.pointerId); e.preventDefault(); stepped = false; setHot('deck'); } }
});
const up = e => { if (drag) { drag = null; m.stickV = [0, 0]; stepAt = 0; if (hot === 'deck') graceT = performance.now(); return; } const d = card._down; card._down = null; if (!d || mode !== 'home') return; const p = local(e); if (Math.hypot(p[0] - d[0], p[1] - d[1]) > 9) return; const n = d[2] === 'body' || d[2] === 'deck' ? null : d[2]; if (!n) { if (hot) { pin = false; setHot(null); } return; } const first = hot !== n; if (first) setHot(n); stepped = false; graceT = 0; act(n); };
card.addEventListener('pointerup', up); card.addEventListener('pointercancel', () => { drag = null; m.stickV = [0, 0]; card._down = null; });
let stepAt = 0; function step() { const [x, y] = m.stickV, a = Math.abs(x) > Math.abs(y) ? x : -y; if (Math.abs(a) < .55) { stepAt = 0; return; } const n = performance.now(); if (n < stepAt) return; stepAt = n + 420; move(a > 0 ? 1 : -1); }
function move(d) { const o = m.order, i = o.indexOf(hot), n = o[(i < 0 ? (d > 0 ? 0 : o.length - 1) : i + d + o.length) % o.length]; stepped = true; graceT = 0; setHot(n); }
addEventListener('keydown', e => {
  sound.wake(); if (e.metaKey || e.ctrlKey || e.altKey) return; const dirs = { ArrowRight: [1, 0], ArrowDown: [0, -1], ArrowLeft: [-1, 0], ArrowUp: [0, 1] }[e.key];
  if (mode === 'page' && e.key === 'Escape') return close(); if (mode !== 'home') return; if (dirs && !e.target.closest('#icons,#pop')) { e.preventDefault(); m.stickV = dirs; if (m.nudge) m.nudge(dirs[0] * .12); move(dirs[0] - dirs[1] > 0 ? 1 : -1); setTimeout(() => m.stickV = [0, 0], 130); } else if ((e.key === 'Enter' || e.key === ' ') && hot && !e.target.closest('a,button')) { e.preventDefault(); act(hot); } else if (e.key === 'Escape') { pin = false; setHot(null); }
});
pop.addEventListener('click', async e => { const g = e.target.closest('[data-go]'), c = e.target.closest('[data-copy]'); if (g) return open(g.dataset.go, hot); if (c) { m.coin(); play('coin'); try { await navigator.clipboard.writeText(c.dataset.copy); c.textContent = 'Copied'; } catch { c.textContent = c.dataset.copy; } } });
$('#snd').onclick = e => { sound.on = !sound.on; const b = $('#snd'); b.innerHTML = sound.on ? ic.on : ic.off; b.setAttribute('aria-pressed', sound.on); sound.wake(); play('click'); };

// ───────────────────────── pages
function build(name) {
  pageName = name; rib.clear(); page.className = 'view on ' + name; page.setAttribute('aria-hidden', 'false'); const P = X.projects; let arts, idx;
  if (name === 'work') { arts = P.map((p, i) => `<article id="p${i}"><h2>${p.url.startsWith('#') ? `<a href="${p.url}">${esc(p.name)}</a>` : `<a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.name)}</a>`}</h2><p>${esc(p.text)}</p><div class="rib" tabindex="0" role="group" aria-label="${esc(p.name)} pictures">${p.images.map(n => `<span data-src="img/${n}.webp" role="img" aria-label="${esc(p.name)}"></span>`).join('')}</div></article>`); idx = P.map(p => [p.name, p.images.length]); }
  else { arts = [['Profile', X.about.map(p => `<p>${md(p)}</p>`).join('')], ['Skills', `<dl>${X.stack.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${b.map(esc).join(' · ')}</dd>`).join('')}</dl>`], ['Projects', `<ul>${P.map(p => `<li><b>${esc(p.name)}</b><span>${esc(p.text)}</span></li>`).join('')}</ul>`], ['Contact', `<ul>${X.email ? `<li><b>Email</b><span>${esc(X.email)}</span></li>` : ''}${X.socials.filter(s => s.url).map(s => `<li><b>${esc(s.label)}</b><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.url.replace('https://', ''))}</a></li>`).join('')}</ul>${X.cvFile ? `<a class="btn" href="${esc(X.cvFile)}" target="_blank" rel="noopener">Download PDF</a>` : ''}`]].map(([h, b], i) => `<article id="p${i}"><h2>${h}</h2>${b}</article>`); idx = ['Profile', 'Skills', 'Projects', 'Contact'].map((n, i) => [n, ['', X.stack.length, P.length, ''][i]]); }
  scroll.innerHTML = `<header><button id="back" aria-label="Back"><svg viewBox="0 0 8 14"><path d="M7 1L1 7l6 6"/></svg></button><h1>${name === 'work' ? 'Projects &amp; Work.' : 'Curriculum vitae.'}</h1></header>` + arts.join(''); scroll.scrollTop = 0; index.innerHTML = `<i></i>` + idx.map(([n, c], i) => `<li><button data-i="${i}">${esc(n)}<span>${c}</span></button></li>`).join('');
  PT = []; const h = scroll.querySelector('h1'); PT.push({ is: mask(h), t0: 9 }); scroll.querySelectorAll('article').forEach((a, i) => { a.querySelectorAll('h2').forEach(e => PT.push({ is: mask(e), t0: 17 + i * 6 })); a.querySelectorAll('p,li,dt,dd').forEach((e, j) => PT.push({ is: mask(e), t0: 21 + i * 6 + Math.min(j, 8) * 1.2 })); }); if (name === 'work') scroll.querySelectorAll('.rib').forEach((r, i) => { rib.row(r, [...r.children]); dragRow(r); });
  $('#back').onclick = close; seen = 0; mark();
}
let PT = [], seen = 0, cur = -1, sv = 0, lastS = 0;
index.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { play('tick'); const a = $('#p' + b.dataset.i); scroll.scrollTo({ top: a.offsetTop - scroll.clientHeight * .16, behavior: still ? 'auto' : 'smooth' }); } });
scroll.addEventListener('scroll', () => mark(), { passive: true });
function mark() { const a = [...scroll.querySelectorAll('article')]; if (!a.length) return; const y = scroll.scrollTop + scroll.clientHeight * .40; let c = 0; a.forEach((e, i) => { if (e.offsetTop < y) c = i; }); if (scroll.scrollTop + scroll.clientHeight > scroll.scrollHeight - 4) c = a.length - 1; if (c !== cur && mode === 'page') play('tick'); cur = c; seen = Math.max(seen, c); const b = [...index.querySelectorAll('button')]; b.forEach((e, i) => { e.className = i === c ? 'cur' : i <= seen ? 'seen' : ''; }); const i = index.querySelector('i'), l = b[c]; if (i && l) { i.style.height = l.offsetHeight + 'px'; i.style.transform = `translateY(${l.parentNode.offsetTop}px)`; } }
function dragRow(r) { let d = null, v = 0, last = 0; r.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' || e.button) return; d = [e.clientX, r.scrollLeft]; last = e.clientX; v = 0; r.setPointerCapture(e.pointerId); r.classList.add('drag'); }); r.addEventListener('pointermove', e => { if (!d) return; r.scrollLeft = d[1] - (e.clientX - d[0]); v = mix(v, last - e.clientX, .5); last = e.clientX; }); const end = () => { if (!d) return; d = null; r.classList.remove('drag'); const g = () => { if (d || Math.abs(v) < .3) return; r.scrollLeft += v; v *= .94; requestAnimationFrame(g); }; g(); }; r.addEventListener('pointerup', end); r.addEventListener('pointercancel', end); r.addEventListener('keydown', e => { const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); r.scrollBy({ left: k * r.children[0].offsetWidth, behavior: 'smooth' }); } }); }
const from = new THREE.Vector3(), hold = new THREE.Vector3();
function open(name, n) { if (mode !== 'home') return; target = n && m.parts[n] ? n : m.id === 'arcade' ? 'screen' : 'chest'; build(name); m.parts[target].group.getWorldPosition(from); m.root.updateMatrixWorld(true); from.copy(m.parts[target].center); m.parts[target].group.parent.localToWorld(from); mode = 'toPage'; tau = 0; pin = false; hot = null; card.classList.remove('hot'); play('page'); setHash(); }
function close() { if (mode !== 'page' && mode !== 'toPage') return; play('back'); mode = 'toHome'; tau = 0; setHash(''); }
function pageDraw(t, dt) {            // tau = frames since the click
  const x = tau, leave = mode === 'toHome'; for (const q of PT) q.is.forEach(i => { const y = leave ? -115 * io(x / 7) : 115 * (1 - out5((x - q.t0) / 17)); i.style.transform = Math.abs(y) < .05 ? '' : `translateY(${y.toFixed(1)}%)`; });
  const bk = $('#back'); if (bk) bk.style.opacity = leave ? 1 - cl(x / 6) : cl((x - 14) / 8); $('#side').style.opacity = leave ? 1 - cl(x / 7) : cl((x - 8) / 10); index.querySelectorAll('li').forEach((e, i) => { const k = leave ? 1 : out3((x - 28 - i * 2.4) / 14); e.style.opacity = k; e.style.transform = `translateY(${(1 - k) * 10}px)`; }); index.querySelector('i').style.opacity = cl((x - 30) / 8);
  rib.rows.forEach((r, i) => { r.dx = leave ? -io(x / 8) * W * .9 : (1 - out5((x - 15 - i * 5) / 74)) * W * .95; });
}
function propDraw(dt) {
  const P = m.prop, g = P.root, on = mode === 'toPage' || mode === 'page' || mode === 'toHome'; g.visible = on && !(mode === 'toPage' && tau < 1); if (!g.visible) return; const r = $('#prop').getBoundingClientRect(), c = card._r, a = st.world(r.left - c.left + r.width / 2, r.top - c.top + r.height / 2 - (port ? scroll.scrollTop : 0)), w = Math.min(r.width * .74, r.height * .86) / st.unit / 1.56, x = tau, k = io((x - 5) / 24), s = scroll.scrollTop, v = s - lastS; lastS = s; sv += v * .0032; sv *= Math.pow(.05, dt); if (!isFinite(sv)) sv = 0; spun += sv * dt * 9;
  spun -= spun * Math.min(1, dt * (Math.abs(sv) > .05 ? .2 : 2.2)); let q = Math.min(1, out3((x - 1) / 7)); if (mode === 'toHome') q = 1 - io(x / 7); g.position.set(mix(from.x, a[0], k), mix(from.y, a[1], k) + Math.sin(performance.now() / 900) * .02 * cl((x - 40) / 30), mix(1.2, 0, k)); g.scale.setScalar(Math.max(.001, q * mix(.62, w, k))); g.rotation.set(-.06 + msm[1] * .12, (PYAW(x) + 0) * Math.PI / 180 + spun + msm[0] * .22, mix(.05, -.035, k)); P.part.u.uDark.value = 1 - out3((x - 6) / 26); P.part.u.uFade.value = 0;
}

// ───────────────────────── loop
function setHash(h) { const a = '#' + m.id + (h === '' ? '' : mode === 'toPage' ? '-' + pageName : ''); if (location.hash !== a) history.replaceState(null, '', a); }
function choose(id, start = 0) { for (const k in M) { M[k].root.visible = k === id; M[k].prop.root.visible = false; } m = M[id]; st.dirty = 1; frames = null; document.querySelectorAll('#swap a').forEach(a => { const c = a.hash === '#' + id; a.className = c ? 'cur' : ''; c ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); }); hot = null; pin = false; mode = 'intro'; f = start; tau = -1; page.className = 'view'; page.setAttribute('aria-hidden', 'true'); rib.clear(); st.cu.uVanish.value = 0; T.forEach(t => t.v = -1); gk = -1; live = 0; $('#home').scrollTop = 0; vh(); }
function vh() { let n = $('#keys'); if (!n) { n = document.createElement('nav'); n.id = 'keys'; n.className = 'vh'; n.setAttribute('aria-label', 'Machine controls'); card.prepend(n); n.addEventListener('focusin', e => { stepped = true; graceT = 0; setHot(e.target.dataset.n); }); n.addEventListener('focusout', () => graceT = performance.now()); n.addEventListener('click', e => act(e.target.dataset.n)); } const nm = { screen: 'Projects', chest: 'Projects', marquee: 'About', head: 'About', card: 'CV', antenna: 'Socials', coin: 'Contact' }; n.innerHTML = m.order.map(o => `<button data-n="${o}">${nm[o] || X.sections.find(s => 'btn:' + s.id === o).label}</button>`).join(''); }
addEventListener('hashchange', route); function route() { const [id, pg] = location.hash.slice(1).split('-'), k = M[id] ? id : 'arcade'; if (m?.id === k && !pg) { if (mode === 'page') close(); return; } choose(k, m || still ? (still ? 460 : 0) : 0); if (pg === 'work' || pg === 'cv') { f = 460; mode = 'home'; frame(0); open(pg); tau = 120; } }
$('#swap').addEventListener('click', e => { const a = e.target.closest('a'); if (a && a.hash === '#' + m.id && mode !== 'intro') { e.preventDefault(); choose(m.id, 0); } sound.wake(); });

const CUES = [[158, 'tick'], [168, 'tick'], [178, 'tick'], [208, 'click'], [215, 'click'], [268, 'pop'], [274, 'pop'], [280, 'pop'], [320, 'whoosh'], [366, 'tick'], [390, 'tick']];
function frame(dt) {
  const now = performance.now() / 1000, f0 = f; msm[0] += (mouse[0] - msm[0]) * Math.min(1, dt * 5); msm[1] += (mouse[1] - msm[1]) * Math.min(1, dt * 5);
  if (mode === 'intro') { f += dt * 60; for (const [k, s] of CUES) if (f0 < k && f >= k) play(s); if (f > 402) { mode = 'home'; } } else if (mode === 'home') f = Math.min(f + dt * 60, 600); else tau += dt * 60;
  if (mode === 'home' || mode === 'toPage') live += (1 - live) * Math.min(1, dt * 1.6);
  if (mode === 'toPage' && tau > 100) mode = 'page'; if (mode === 'toHome' && tau > 9) { mode = 'intro'; choose(m.id, 331); }
  if (graceT && !pin && performance.now() - graceT > (popOf(hot) ? 260 : 90)) { graceT = 0; if (!drag) setHot(null); } if (graceT && pin) graceT = 0;
  if (hot && !hot.startsWith('btn') && hot !== 'deck') hoverT += dt; else hoverT = 0; const sg = hot === 'marquee' || hot === 'card' ? hoverT : 0; m.sign.draw(sg > 2.6 ? .34 + (sg - 2.6) % 2.2 + .0 : sg); const s2 = m.coinPlate || m.belt; s2.draw(hot === 'coin' || hot === 'chest' ? (hoverT > 2.6 ? .34 + (hoverT - 2.6) % 2.2 : hoverT) : 0);
  if (drag) step(); if (port) stageRect();
  const pg = mode === 'page', out = mode === 'toHome'; pose(f); if (m.look) { const h = st.project(new THREE.Vector3(m.root.position.x, m.root.position.y + .9, 0)); if (ptr[0] > -999 && f > 380) m.look = [cl((ptr[0] - h[0]) / (W * .34), -1, 1), cl((ptr[1] - h[1]) / (H * .5), -1, 1)]; else m.look = [Math.sin(now * .7) * .6 * live, 0]; }
  m.root.visible = !pg && !out && f > 79 && !(mode === 'toPage' && tau > 12); parts(f, dt); m.update(now, dt, { hot, live }); ledT += dt; if (m.root.visible && (ledT > .045 || !dt)) { screens(now, ledT); ledT = 0; }
  overlay(f); const lv = mode === 'toPage' ? tau : pg || out ? 99 : -1; text(f, lv); glyphs(f);
  if (f < 396 && lv < 0) col.style.transform = f < 333 ? 'translateX(-200vw)' : `translate(${TX(f) * u * (port ? .3 : 1)}px,${TY(f) * u * (port ? .4 : 1)}px) rotate(${TR(f)}deg) skewX(${TR(f) * .8}deg) scale(${TS(f)})`; else if (col.style.transform) col.style.transform = '';
  $('#home').style.visibility = lv > 14 ? 'hidden' : ''; $('#home').style.overflow = mode === 'home' || !port ? '' : 'hidden';
  const pn = PANEL(f); checker.style.cssText = `left:${R0.x}px;top:${port ? 0 : R0.y}px;width:${R0.w}px;height:${port ? R0.y + R0.h : R0.h}px;transform:translateX(${(pn * 100).toFixed(2)}%);opacity:${lv >= 0 ? 1 - cl((lv - 2) / 8) : 1}`;
  st.cu.uVanish.value = mode === 'toPage' ? cl((tau - 3) / 7) : 0; st.cu.uAlpha.value = mode === 'intro' && f < 90 ? cl((f - 79) / 5) : 1;
  if (mode === 'toPage' || pg || out) pageDraw(now, dt); propDraw(dt); popover(dt); pillUp(dt);
  st.render(r => { if (mode === 'toPage' || pg || out) { const b = scroll.getBoundingClientRect(); rib.draw(r, { x: 0, w: b.width }, W, H, st.dpr, card._r); } });
}
let lastT = 0; function loop(t) { const dt = cl((t - lastT) / 1000, 0, .05); lastT = t; frame(dt); requestAnimationFrame(loop); }
for (const k in M) prepare(M[k]); choose('arcade'); layout(); new ResizeObserver(layout).observe(card); addEventListener('resize', layout);
if (Q.has('step')) { window.SITE = { seek(x) { f = x; frame(0); }, run(n) { for (let i = 0; i < n; i++) frame(1 / 60); }, get s() { return { f, mode, hot, tau, pin, popK }; }, set hot(n) { stepped = true; setHot(n); }, open, close, act, choose, st, get m() { return m; }, to(n, x) { choose(n, x); }, pinned() { pin = true; } }; fonts.then(() => { layout(); window.READY = 1; }); route(); }
else fonts.then(() => { layout(); m = null; route(); lastT = performance.now(); requestAnimationFrame(loop); });
