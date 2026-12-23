// Geometry, stickers and pixel displays shared by both machines.
import { THREE } from './stage.js';
export const C = { purple: '#a267f5', purpleD: '#8447dd', blue: '#008cff', yellow: '#fabb1e', yellowD: '#e3a10b', ink: '#2c2925', lens: '#2d1f48', led: '#e4dcf3', cyan: '#1fe5dc', lime: '#a5f52a', red: '#f4174f', grey: '#dedede', greyD: '#bdbdbd', white: '#ffffff', magenta: '#e61ab4', cable: '#7a4ecb', wire: '#6ec9ec' };
const V2 = THREE.Vector2, V3 = THREE.Vector3;

export function roundPoly(pts, r) {            // polygon with rounded corners → Shape; r = number or per-corner
  const s = new THREE.Shape(), n = pts.length; for (let i = 0; i < n; i++) { const p = new V2(...pts[i]), a = new V2(...pts[(i + n - 1) % n]), b = new V2(...pts[(i + 1) % n]); const R = Math.min(pts[i][2] ?? r, p.distanceTo(a) * .48, p.distanceTo(b) * .48); const q = p.clone().add(a.sub(p).setLength(R)), t = p.clone().add(b.sub(p).setLength(R)); i ? s.lineTo(q.x, q.y) : s.moveTo(q.x, q.y); s.quadraticCurveTo(p.x, p.y, t.x, t.y); } s.closePath(); return s;
}
export const rr = (w, h, r) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; r = Math.min(r, w / 2, h / 2); s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); return s; };
export const plate = (shape, d, seg = 8) => { const g = new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: false, curveSegments: seg }); g.translate(0, 0, -d / 2); return g; };
export const box = (w, h, d, r = .05, b = .02) => { const g = new THREE.ExtrudeGeometry(rr(w - b * 2, h - b * 2, r), { depth: d - b * 2, bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 6 }); g.translate(0, 0, -(d - b * 2) / 2); return g; };
export const flat = (shape, seg = 10) => { const g = new THREE.ShapeGeometry(shape, seg); g.computeBoundingBox(); const b = g.boundingBox, p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - b.min.x) / (b.max.x - b.min.x), (p.getY(i) - b.min.y) / (b.max.y - b.min.y)); return g; };
export const cyl = (r, h, n = 18, r2 = r) => new THREE.CylinderGeometry(r2, r, h, n);
export const cylZ = (r, h, n = 24, r2 = r) => { const g = cyl(r, h, n, r2); g.rotateX(Math.PI / 2); return g; };
export const ball = (r, a = 20, b = 14) => new THREE.SphereGeometry(r, a, b);
export const tube = (pts, r, seg = 40, n = 10, t = .35) => { const c = pts.isCurve ? pts : new THREE.CatmullRomCurve3(pts.map(p => new V3(...p)), false, 'catmullrom', t); return new THREE.TubeGeometry(c, seg, r, n, false); };
export function bend(pts, rad, r, n = 10) {    // pipe: straight runs, rounded corners
  const P = pts.map(p => new V3(...p)), c = new THREE.CurvePath(); let a = P[0]; for (let i = 1; i < P.length - 1; i++) { const p = P[i], q = p.clone().add(P[i - 1].clone().sub(p).setLength(rad)), t = p.clone().add(P[i + 1].clone().sub(p).setLength(rad)); c.add(new THREE.LineCurve3(a, q)); c.add(new THREE.QuadraticBezierCurve3(q, p, t)); a = t; } c.add(new THREE.LineCurve3(a, P.at(-1))); c.isCurve = true; const g = new THREE.TubeGeometry(c, 64, r, n, false); return g;
}

export function canvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw && draw(g, w, h); return c; }
export function tex(c, smooth = true) { const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.generateMipmaps = smooth; t.minFilter = smooth ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; return t; }
export const paint = (w, h, draw) => tex(canvas(w, h, draw));
export const rrp = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };

export function hazard(g, w, h, a = C.yellow, b = C.ink, step = 46, slope = .55) { g.fillStyle = a; g.fillRect(0, 0, w, h); g.fillStyle = b; for (let y = -w * slope - step * 2; y < h + step; y += step * 2) { g.beginPath(); g.moveTo(0, y + w * slope); g.lineTo(w, y); g.lineTo(w, y + step); g.lineTo(0, y + w * slope + step); g.fill(); } }
export function stripes(g, w, h, a = C.yellow, b = C.yellowD, s = 62) { g.fillStyle = a; g.fillRect(0, 0, w, h); g.fillStyle = b; for (let x = -h; x < w + h; x += s * 2) { g.beginPath(); g.moveTo(x + h * .6, 0); g.lineTo(x + h * .6 + s, 0); g.lineTo(x + s, h); g.lineTo(x, h); g.fill(); } }
export function panel(g, w, h, r = 60, m = 26) {   // purple housing: white inner line and four screws
  g.fillStyle = C.purple; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = Math.max(5, m * .22); rrp(g, m, m, w - m * 2, h - m * 2, r); g.stroke(); g.fillStyle = C.purpleD; g.globalAlpha = .55; g.fillRect(m * 1.6, h - m * 2.2, w - m * 3.2, m * .5); g.globalAlpha = 1; g.fillStyle = '#fff'; for (const [x, y] of [[2.3, 2.3], [-2.3, 2.3], [2.3, -2.3], [-2.3, -2.3]]) { g.beginPath(); g.arc((x < 0 ? w : 0) + x * m, (y < 0 ? h : 0) + y * m, m * .32, 0, 7); g.fill(); } }
export function chevron(g, x, y, s, t = .42) { g.beginPath(); g.moveTo(x + s * .55, y - s * .5); g.lineTo(x + s * (.55 + t), y - s * .5); g.lineTo(x + s * t, y); g.lineTo(x + s * (.55 + t), y + s * .5); g.lineTo(x + s * .55, y + s * .5); g.lineTo(x, y); g.closePath(); g.fill(); }

// Stickers: die-cut art with a white border. Each draws in a 200×200 box.
const die = (g, path, fill, bw = 16) => { g.lineJoin = 'round'; g.strokeStyle = '#fff'; g.lineWidth = bw * 2; g.stroke(path); g.fillStyle = fill; g.fill(path); };
export const STICK = {
  cube(g) { const p = new Path2D('M100 18L168 78 142 176 62 184 30 92Z'); die(g, p, C.lime); g.strokeStyle = '#1d2a10'; g.lineWidth = 9; g.stroke(new Path2D('M100 62L136 80V122L100 144 64 122V80ZM64 80L100 100 136 80M100 100V144')); },
  sun(g) { g.translate(100, 100); const p = new Path2D(); for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283, r = i % 2 ? 62 : 82; p[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } p.closePath(); die(g, p, '#e6f51f'); g.strokeStyle = g.fillStyle = '#2a2a12'; g.lineWidth = 9; g.beginPath(); g.arc(0, 0, 22, 0, 7); g.stroke(); for (let i = 0; i < 8; i++) { g.save(); g.rotate(i * .785); g.fillRect(-4, 34, 8, 16); g.restore(); } },
  flame(g) { const p = new Path2D('M52 24C60 58 84 58 92 82 104 74 112 58 134 60 150 92 172 112 158 152 144 184 96 188 66 176 32 160 30 112 48 92 42 70 40 44 52 24Z'); die(g, p, C.red); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(82, 128, 23, 26, .2, 0, 7); g.ellipse(132, 126, 18, 22, -.1, 0, 7); g.fill(); g.fillStyle = '#200a10'; g.beginPath(); g.arc(89, 130, 11, 0, 7); g.arc(134, 129, 9, 0, 7); g.fill(); },
  chat(g) { const p = new Path2D('M20 74L150 46 186 92 158 138 88 146 52 164 50 138Z'); die(g, p, C.cyan); g.strokeStyle = '#0b4b50'; g.lineWidth = 9; g.lineCap = 'round'; g.stroke(new Path2D('M66 98q10 -10 20 0M124 88q10 -10 20 0M92 112q12 12 26 -3')); },
  tag(g) { g.rotate(.12); const p = new Path2D('M18 62L70 52 74 70 120 60 124 78 186 66 170 96 190 124 112 140 108 124 64 134 60 116 22 124Z'); die(g, p, '#8f16ec', 13); g.fillStyle = '#fff'; g.font = '800 40px Inter,sans-serif'; g.save(); g.rotate(-.12); g.fillText('1-UP', 48, 122); g.restore(); },
  note(g) { const p = new Path2D('M30 56L92 40 98 62 170 48 160 92 176 132 104 148 98 132 38 146 44 102Z'); die(g, p, C.yellow, 13); g.fillStyle = '#4a3708'; g.font = '800 36px Inter,sans-serif'; g.rotate(-.16); g.fillText('PLAY', 30, 124); },
  star(g) { for (const [x, y, s, c] of [[70, 78, 46, '#ffd21f'], [132, 124, 38, '#ffd21f']]) { const p = new Path2D(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 - 1.57, r = i % 2 ? s * .45 : s; p[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * r, y + Math.sin(a) * r); } p.closePath(); die(g, p, c, 9); } },
  bolt(g) { const p = new Path2D('M116 14L46 112H92L78 188 156 82H108Z'); die(g, p, '#ff5bd0'); },
};
export const sticker = n => paint(256, 256, g => { g.scale(1.28, 1.28); STICK[n](g); });
export const stamp = (g, n, x, y, s, a = 0) => { g.save(); g.translate(x, y); g.rotate(a); g.scale(s / 200, s / 200); g.translate(-100, -100); STICK[n](g); g.restore(); };

// 5×7 dot-matrix type
const F = '0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906 324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543'.split(' ');
export function ledText(set, str, x, y) { for (const ch of str.toUpperCase()) { const f = F[ch.charCodeAt(0) - 32] || F[0]; for (let c = 0; c < 5; c++) { const b = parseInt(f.substr(c * 2, 2), 16); for (let r = 0; r < 7; r++) if (b >> r & 1) set(Math.round(x) + c, y + r); } x += 6; } }
export const ledW = s => s.length * 6 - 1;
export class Led {                  // a pixel display on a dark lens, with the gloss of the traffic light in the reference
  constructor(cols, rows, px, r = 0) { this.c = cols; this.r = rows; this.px = px; this.cv = canvas(cols * px, rows * px); this.g = this.cv.getContext('2d'); this.t = tex(this.cv); this.rad = r; this.buf = new Float32Array(cols * rows); }
  clear() { this.buf.fill(0); return this; }
  set = (x, y, v = 1) => { if (x >= 0 && y >= 0 && x < this.c && y < this.r) this.buf[y * this.c + x] = v; };
  img(b, k = 1, dx = 0) { for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) { const X = x + dx | 0; if (X >= 0 && X < this.c && y < this.r) this.buf[y * this.c + X] = b.d[y * b.w + x] * k; } }
  text(s, x, y) { ledText(this.set, s, x, y); }
  flush() {
    const { g, px, c, r, buf } = this, W = c * px, H = r * px; g.fillStyle = C.lens; g.fillRect(0, 0, W, H); const s = Math.max(1, px - 1); for (let i = 0; i < buf.length; i++) { const v = buf[i]; if (v < .06) continue; const q = v; g.fillStyle = `rgb(${45 + 183 * q | 0},${31 + 189 * q | 0},${72 + 171 * q | 0})`; g.fillRect((i % c) * px, (i / c | 0) * px, s, s); }
    g.fillStyle = 'rgba(255,255,255,.42)'; g.beginPath(); g.ellipse(W * .87, H * .13, H * .085, H * .065, -.35, 0, 7); g.fill(); this.t.needsUpdate = true;
  }
}
export function bitmap(img, w, h) {   // picture → brightness grid
  const c = canvas(w, h, g => { g.imageSmoothingQuality = 'high'; const k = Math.max(w / img.width, h / img.height); g.drawImage(img, (w - img.width * k) / 2, (h - img.height * k) / 2, img.width * k, img.height * k); }), p = c.getContext('2d').getImageData(0, 0, w, h).data, d = new Float32Array(w * h); let lo = 1, hi = 0; for (let i = 0; i < d.length; i++) { const v = (p[i * 4] * .3 + p[i * 4 + 1] * .59 + p[i * 4 + 2] * .11) / 255; d[i] = v; lo = Math.min(lo, v); hi = Math.max(hi, v); } const s = [...d].sort((a, b) => a - b); lo = s[s.length * .04 | 0]; hi = s[s.length * .97 | 0]; for (let i = 0; i < d.length; i++) d[i] = Math.pow(Math.min(1, Math.max(0, (d[i] - lo) / (hi - lo + .01))), .9); return { w, h, d };
}
