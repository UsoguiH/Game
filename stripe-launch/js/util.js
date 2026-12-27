// Deterministic timeline helpers. Time is measured in frames at 60fps, frame 1 = t0.
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
export const smooth = t => t * t * (3 - 2 * t);
export const outCubic = t => 1 - Math.pow(1 - t, 3);

// Monotone cubic (PCHIP) interpolation through measured keyframes [[frame, v | [v...]], ...].
const cache = new WeakMap();
function prep(keys) {
  const x = keys.map(k => k[0]);
  const dims = Array.isArray(keys[0][1]) ? keys[0][1].length : 0;
  const cols = [];
  for (let d = 0; d < (dims || 1); d++) {
    const y = keys.map(k => (dims ? k[1][d] : k[1])), n = y.length, h = [], s = [], m = Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) { h[i] = x[i + 1] - x[i]; s[i] = (y[i + 1] - y[i]) / h[i]; }
    for (let i = 1; i < n - 1; i++) {
      if (s[i - 1] * s[i] > 0) { const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / s[i - 1] + w2 / s[i]); }
    }
    if (n > 1) { m[0] = s[0]; m[n - 1] = s[n - 2]; }
    cols.push({ y, m });
  }
  return { x, cols, dims };
}
export function key(f, keys) {
  let p = cache.get(keys); if (!p) cache.set(keys, p = prep(keys));
  const { x, cols, dims } = p, n = x.length;
  const ev = c => {
    if (f <= x[0]) return c.y[0]; if (f >= x[n - 1]) return c.y[n - 1];
    let i = 0; while (f > x[i + 1]) i++;
    const h = x[i + 1] - x[i], t = (f - x[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * c.y[i] + (t3 - 2 * t2 + t) * h * c.m[i] + (-2 * t3 + 3 * t2) * c.y[i + 1] + (t3 - t2) * h * c.m[i + 1];
  };
  return dims ? cols.map(ev) : ev(cols[0]);
}
export function el(html) { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; }
export const css = (e, o) => { for (const k in o) e.style[k] = o[k]; return e; };
export function rect(e, l, t, r, b) { return css(e, { left: l + 'px', top: t + 'px', width: Math.max(0, r - l) + 'px', height: Math.max(0, b - t) + 'px' }); }
export function hex(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; }
export function mixHex(a, b, t) { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(t)) * 255)).join(',')})`; }
