import { el, css } from './util.js';
export const SC = 1920 / 1156;
const mc = document.createElement('canvas').getContext('2d'), bl = {};
// Text placed by (x, baseline) in stage pixels.
export class Txt {
  constructor(parent, str, { size, font = 'Host', weight = 400, ls = -.05, color = 'var(--ink)' }) {
    this.e = el('<div class="t"></div>'); this.e.innerHTML = str; parent.append(this.e);
    css(this.e, { font: `${weight} ${size}px/1 ${font}`, letterSpacing: ls + 'em', color });
    const k = font; if (!bl[k]) { mc.font = `400 100px ${font}`; const m = mc.measureText('x'); bl[k] = (100 - (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent)) / 200 + m.fontBoundingBoxAscent / 100; }
    this.size = size; this.b = bl[k] * size; this.ls = ls;
  }
  get w() { return this._w ??= this.e.offsetWidth + this.ls * this.size; }
  at(x, base, s = 1) { this.e.style.transform = `translate(${x}px,${base - this.b * s}px) scale(${s})`; return this; }
  right(x, base, s = 1) { return this.at(x - this.w * s, base, s); }
  mid(x, base, s = 1) { return this.at(x - this.w * s / 2, base, s); }
  op(o) { this.e.style.opacity = o; return this; }
}
export function canvas(parent, cls = '') { const c = el(`<canvas class="${cls}"></canvas>`); parent.append(c); return c; }
// Position a canvas in stage px and match its backing store to device pixels.
export function fit(c, l, t, r, b, q = 1) {
  const w = Math.max(1, Math.min(1920, Math.round((r - l) * SC * q))), h = Math.max(1, Math.min(1080, Math.round((b - t) * SC * q)));
  if (c.width !== w) c.width = w; if (c.height !== h) c.height = h;
  css(c, { left: l + 'px', top: t + 'px', width: r - l + 'px', height: b - t + 'px' }); return c;
}
