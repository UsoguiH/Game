// =====================================================================
// 2. MATHS, SEEDED RANDOM, NOISE
// =====================================================================
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lin = hex => { const c = new THREE.Color(hex); return V3(c.r, c.g, c.b); };   // sRGB hex -> linear

function RNG(seed) {
  let s = (seed * 2654435761) >>> 0 || 1;
  const f = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  f.range = (a, b) => a + (b - a) * f();
  f.sgn = () => (f() < 0.5 ? -1 : 1);
  f.pick = a => a[Math.floor(f() * a.length)];
  f.int = (a, b) => Math.floor(f.range(a, b + 0.9999));
  return f;
}
function hash3(x, y, z) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(z | 0, 2147483647 - 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function noise3(x, y, z) {                                   // value noise, -1..1, quintic
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
  const q = t => t * t * t * (t * (t * 6 - 15) + 10);
  const u = q(x - ix), v = q(y - iy), w = q(z - iz);
  const h = (a, b, c) => hash3(ix + a, iy + b, iz + c);
  return 2 * lerp(
    lerp(lerp(h(0, 0, 0), h(1, 0, 0), u), lerp(h(0, 1, 0), h(1, 1, 0), u), v),
    lerp(lerp(h(0, 0, 1), h(1, 0, 1), u), lerp(h(0, 1, 1), h(1, 1, 1), u), v), w) - 1;
}
function fbm3(x, y, z, o = 4) { let a = 0.5, s = 0, n = 0; for (let i = 0; i < o; i++) { s += a * noise3(x, y, z); n += a; a *= 0.5; x = x * 2.03 + 17.1; y = y * 2.03 + 3.7; z = z * 2.03 + 9.2; } return s / n; }
const nextFrame = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
const paint = () => new Promise(r => setTimeout(r, 0));
