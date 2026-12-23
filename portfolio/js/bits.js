// Pieces used by both machines: animated sign faces and the grey object that opens a page.
import { Part, THREE } from './stage.js';
import { C, canvas, tex, chevron, rr, roundPoly, plate, flat, box, paint, Led } from './kit.js';

// Road-sign face. At rest it reads; hovered, the text slides off and chevrons run through it.
export function signTexture(w, h, text, o = {}) {
  const cv = canvas(w, h), g = cv.getContext('2d'), t = tex(cv), S = { t, k: 0, last: '', w, h };
  S.draw = k => {              // k = seconds of hover (0 = resting)
    const key = k <= 0 ? 'rest' : k.toFixed(3); if (key === S.last) return; S.last = key; g.fillStyle = o.bg || C.blue; g.fillRect(0, 0, w, h); g.fillStyle = o.fg || '#fff'; g.textBaseline = 'middle'; g.font = o.font || `600 ${h * .62 | 0}px Inter,sans-serif`;
    const cx = o.plain ? 0 : h * .92, tw = g.measureText(text).width, fit = Math.min(1, (w - cx - h * .3) / tw), x0 = o.plain ? (w - tw * fit) / 2 : cx + (w - cx - tw * fit) / 2 - h * .04, slide = k <= 0 ? 0 : k < .22 ? .05 * Math.sin(k / .22 * 3.14) : -Math.pow(Math.min(1, (k - .22) / .2), 2) * 1.35;
    const text_ = (dx, a) => { g.globalAlpha = a; g.save(); g.translate(x0 + dx * w, h * (o.plain ? .56 : .53)); g.scale(fit, 1); g.fillText(text, 0, 0); g.restore(); g.globalAlpha = 1; };
    if (slide < -.1) for (let i = 0; i < 5; i++) text_(slide + i * .035, .2); else text_(slide, 1); if (!o.plain) chevron(g, h * .20 + Math.min(0, slide) * w, h * .5, h * .66);
    if (k > .34) { const u = (k - .34) * 1.05, s = h * .62, gap = s * 1.18, n = Math.ceil(w / gap) + 2; for (let i = 0; i < n; i++) { const p = u - i * .13; if (p < 0) continue; const x = w * 1.05 - (1 - Math.exp(-p * 3.4)) * (w * 1.02 - i * gap); g.globalAlpha = Math.min(1, p * 6); chevron(g, x, h * .5, s); } g.globalAlpha = 1; if (u > 1.7) S.loop = 1; }
    t.needsUpdate = true;
  };
  Promise.all([document.fonts.load('600 40px Inter'), document.fonts.load('700 40px Overpass')]).then(() => { S.last = ''; S.draw(0); }); S.draw(0); return S;
}

function carry(part, extra) {          // spins, eased by the page code
  const o = { part, root: part.group, yaw: 0, vel: 0, update() { }, ...extra }; part.group.visible = false; part.u.uReveal.value = 1; part.u.uKeep.value = 1; return o;
}
// Game cartridge
export function cartridge(scene, name) {
  const p = new Part('prop', scene), A = '#dededf', B = '#c8c8ca';
  const out = [[-.78, -.62, .12], [-.78, .62, .16], [.78, .62, .16], [.78, -.62, .12], [.60, -.62, .02], [.60, -.80, .05], [-.60, -.80, .05], [-.60, -.62, .02]];
  p.add(plate(roundPoly(out, .1), .34, 8), { color: A }); p.add(plate(rr(1.02, .74, .07), .36), { color: B, p: [0, .06, 0] }); p.add(plate(rr(.92, .64, .05), .37), { color: A, p: [0, .06, 0] });
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) p.add(box(.09, .06, .39, .02, .01), { color: B, p: [s * .655, .34 - i * .14, 0] });
  for (let i = 0; i < 7; i++) p.add(box(.09, .09, .355, .01, .005), { color: B, p: [-.42 + i * .14, -.735, 0] });
  for (const z of [.187, -.187]) p.add(flat(roundPoly([[-.16, -.16], [-.16, .28], [.22, .06]].map(([x, y]) => [z > 0 ? x : -x, y]), .05)), { color: B, p: [0, 0, z] }); return carry(p, { s: .98 });
}
// Tool case with a handle, carried by the robot
export function floppy(scene) {
  const p = new Part('prop', scene), A = '#dededf', B = '#c8c8ca';
  p.add(plate(roundPoly([[-.74, -.76, .1], [-.74, .76, .1], [.56, .76, .06], [.74, .58, .06], [.74, -.76, .1]], .1), .2, 8), { color: A }); p.add(plate(rr(.86, .50, .05), .22), { color: B, p: [-.02, .51, 0] }); p.add(plate(rr(.26, .36, .04), .235), { color: A, p: [.18, .51, 0] });
  p.add(plate(rr(1.08, .74, .07), .22), { color: B, p: [0, -.36, 0] }); for (let i = 0; i < 3; i++) p.add(plate(rr(.78, .055, .027), .235), { color: A, p: [0, -.18 - i * .17, 0] }); return carry(p, { s: .98 });
}
