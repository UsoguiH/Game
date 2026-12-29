import { c, box, rr, clip, shadow, flat, disc } from './draw.js';
// A thin-bezel screen with a soft Windows-like wallpaper; paint() draws inside it.
export function monitor(x, y, w, h, paint, { b = 14, r = 26, case_ = '#e3ef3c' } = {}) {
  shadow('#00000088', 40, 14); box(x, y, w, h, r + 10, case_); flat(); const g = c.createLinearGradient(x, y, x + w, y); g.addColorStop(0, '#0000003a'); g.addColorStop(.04, '#ffffff30'); g.addColorStop(.5, '#ffffff00'); g.addColorStop(.97, '#ffffff22'); g.addColorStop(1, '#00000044'); box(x, y, w, h, r + 10, g);
  box(x + 9, y + 9, w - 18, h - 18, r + 3, '#0c0c0e'); const X = x + 9 + b * .4, Y = y + 14, WW = w - 18 - b * .8, HH = h - 24;
  clip(() => rr(X, Y, WW, HH, r), () => { const q = c.createLinearGradient(X, Y, X + WW, Y + HH); q.addColorStop(0, '#dfe8f3'); q.addColorStop(.5, '#e9ebf0'); q.addColorStop(1, '#cfd9ea'); c.fillStyle = q; c.fillRect(X, Y, WW, HH);
    c.save(); c.filter = 'blur(26px)'; [['#6ea8ff66', -.2, .95, .5], ['#8b7bff55', .25, 1.05, .42], ['#5fd0ff55', .7, 1.1, .5]].forEach(([k, a, d, s]) => disc(X + WW * a, Y + HH * d, WW * s * .6, k)); c.restore(); paint(X, Y, WW, HH); });
}
