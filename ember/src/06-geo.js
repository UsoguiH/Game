// =====================================================================
// 6. GEOMETRY TOOLKIT
//    G = plain growable mesh. aCol.rgb is a tint (0.5 = neutral),
//    aCol.a marks worn edges. uv.x = foot wear, uv.y = per-piece random.
// =====================================================================
class G {
  constructor() { this.p = []; this.n = []; this.c = []; this.u = []; this.i = []; }
  get count() { return this.p.length / 3; }
  vert(x, y, z, e = 0, u = 0, v = 0) { this.p.push(x, y, z); this.c.push(.5, .5, .5, e); this.u.push(u, v); return this.p.length / 3 - 1; }
  tri(a, b, c) { this.i.push(a, b, c); }
  quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  map(fn) { const p = this.p; for (let i = 0; i < p.length; i += 3) { const r = fn(p[i], p[i + 1], p[i + 2], i / 3); p[i] = r[0]; p[i + 1] = r[1]; p[i + 2] = r[2]; } this.n.length = 0; return this; }
  move(x, y, z) { const p = this.p; for (let i = 0; i < p.length; i += 3) { p[i] += x; p[i + 1] += y; p[i + 2] += z; } return this; }
  mat(m) { const v = V3(), p = this.p, n = this.n, e = m.elements, nm = new THREE.Matrix3().getNormalMatrix(m);
    for (let i = 0; i < p.length; i += 3) { v.set(p[i], p[i + 1], p[i + 2]).applyMatrix4(m); p[i] = v.x; p[i + 1] = v.y; p[i + 2] = v.z; }
    for (let i = 0; i < n.length; i += 3) { v.set(n[i], n[i + 1], n[i + 2]).applyMatrix3(nm).normalize(); n[i] = v.x; n[i + 1] = v.y; n[i + 2] = v.z; }
    if (m.determinant() < 0) this.flip(); return this; }
  rot(x, y, z) { return this.mat(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(x, y, z, 'YXZ'))); }
  scale(x, y = x, z = x) { return this.mat(new THREE.Matrix4().makeScale(x, y, z)); }
  flip() { const t = this.i; for (let k = 0; k < t.length; k += 3) { const a = t[k]; t[k] = t[k + 1]; t[k + 1] = a; } return this; }
  tint(r, g = r, b = r) { for (let k = 0; k < this.c.length; k += 4) { this.c[k] = r; this.c[k + 1] = g; this.c[k + 2] = b; } return this; }
  uvs(fn) { for (let k = 0; k < this.count; k++) { const r = fn(this.p[k * 3], this.p[k * 3 + 1], this.p[k * 3 + 2], k); this.u[k * 2] = r[0]; this.u[k * 2 + 1] = r[1]; } return this; }
  // area-weighted normals on welded vertices: big faces stay flat, bevels roll the light
  normals() { const p = this.p, t = this.i, n = this.n = new Array(p.length).fill(0);
    for (let k = 0; k < t.length; k += 3) { const a = t[k] * 3, b = t[k + 1] * 3, c = t[k + 2] * 3;
      const ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2];
      const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
      for (const q of [a, b, c]) { n[q] += x; n[q + 1] += y; n[q + 2] += z; } }
    for (let k = 0; k < n.length; k += 3) { const l = Math.hypot(n[k], n[k + 1], n[k + 2]) || 1; n[k] /= l; n[k + 1] /= l; n[k + 2] /= l; }
    return this; }
  add(o) { if (!o.n.length) o.normals(); if (!this.n.length && this.p.length) this.normals(); const b = this.count;
    for (const k of ['p', 'n', 'c', 'u']) { const s = o[k], d = this[k]; for (let q = 0; q < s.length; q++) d.push(s[q]); }
    for (let q = 0; q < o.i.length; q++) this.i.push(o.i[q] + b); return this; }
  clone() { const g = new G(); for (const k of ['p', 'n', 'c', 'u', 'i']) g[k] = this[k].slice(); return g; }
  raw() { if (!this.n.length) this.normals(); const a = (l, k) => ({ array: new Float32Array(l), count: l.length / k }), n = this.count;
    return { attributes: { position: a(this.p, 3), normal: a(this.n, 3), aCol: a(this.c, 4), uv: a(this.u, 2) }, index: { array: new Uint32Array(this.i), count: this.i.length }, count: n }; }
  build() { const r = this.raw(), b = new THREE.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['aCol', 4], ['uv', 2]]) b.setAttribute(k, new THREE.BufferAttribute(r.attributes[k].array, n));
    b.setIndex(new THREE.BufferAttribute(this.count > 65535 ? r.index.array : new Uint16Array(r.index.array), 1)); return b; }
}

// Bevelled, worn, optionally chipped block. Origin at its centre.
let blockSeed = 1;
function block(w, h, d, o = {}) {
  const { b = 0.022, cell = 0.5, rough = 0.006, chips = 0, wear = 0, tint = 0.05, crack = 0 } = o;
  const sd = blockSeed++ * 13.37, rnd = RNG(blockSeed * 7919 + 11);
  const axis = L => { const H = L / 2, bb = Math.min(b, H * .45), inn = H - bb, n = Math.max(1, Math.ceil(2 * inn / cell)), a = [-H]; for (let k = 0; k <= n; k++) a.push(-inn + 2 * inn * k / n); a.push(H); a.inn = inn; return a; };
  const X = axis(w), Y = axis(h), Z = axis(d), nx = X.length, ny = Y.length, nz = Z.length, g = new G(), ids = new Map();
  const cr = rnd() < crack ? 1 : rnd() * .3;
  const at = (i, j, k) => { const key = i + nx * (j + ny * k); let id = ids.get(key); if (id !== undefined) return id;
    const cx = clamp(X[i], -X.inn, X.inn), cy = clamp(Y[j], -Y.inn, Y.inn), cz = clamp(Z[k], -Z.inn, Z.inn);
    let dx = X[i] - cx, dy = Y[j] - cy, dz = Z[k] - cz; const l = Math.hypot(dx, dy, dz) || 1, outs = (dx !== 0) + (dy !== 0) + (dz !== 0);
    const bb = Math.max(Math.abs(dx), Math.abs(dy), Math.abs(dz)); dx /= l; dy /= l; dz /= l;
    let r = bb; if (outs > 1) r = bb * (.95 - .55 * Math.max(0, noise3(X[i] * 5 + sd, Y[j] * 5, Z[k] * 5 - sd)));   // uneven wear along the edge
    const nn = fbm3(X[i] * 1.3 + sd, Y[j] * 1.3, Z[k] * 1.3 + sd * .7, 3) * rough;
    id = g.vert(cx + dx * (r + nn), cy + dy * (r + nn), cz + dz * (r + nn), outs > 1 ? 1 : 0, wear, cr); ids.set(key, id); return id; };
  const face = (A, B, f, rev) => { for (let a = 0; a < A - 1; a++) for (let c = 0; c < B - 1; c++) { const q = [f(a, c), f(a + 1, c), f(a + 1, c + 1), f(a, c + 1)]; rev ? g.quad(q[3], q[2], q[1], q[0]) : g.quad(...q); } };
  face(ny, nz, (a, c) => at(nx - 1, a, c)); face(ny, nz, (a, c) => at(0, a, c), true);
  face(nz, nx, (a, c) => at(c, ny - 1, a)); face(nz, nx, (a, c) => at(c, 0, a), true);
  face(nx, ny, (a, c) => at(a, c, nz - 1)); face(nx, ny, (a, c) => at(a, c, 0), true);
  for (let q = 0; q < chips; q++) {                                  // broken corners: push nearby vertices behind a noisy plane
    const s = [rnd.sgn(), rnd.sgn(), rnd.sgn()], C = [s[0] * w / 2, s[1] * h / 2, s[2] * d / 2]; if (rnd() < .6) { const ax = rnd.int(0, 2); C[ax] *= rnd() * .8; s[ax] = 0; }
    const R = rnd.range(.10, .26) * Math.min(1, Math.max(w, h, d)), l = Math.hypot(...s);
    g.map((x, y, z, i) => { const e = ((x - C[0]) * s[0] + (y - C[1]) * s[1] + (z - C[2]) * s[2]) / l, D = Math.hypot(x - C[0], y - C[1], z - C[2]), lim = -R * .42 + noise3(x * 9 + sd, y * 9, z * 9) * R * .16;
      if (D < R * 1.4 && e > lim) { const m = e - lim; g.c[i * 4 + 3] = .55; return [x - s[0] / l * m, y - s[1] / l * m, z - s[2] / l * m]; } return [x, y, z]; });
  }
  const t = .5 + rnd.range(-tint, tint), hue = rnd.range(-.018, .018);
  g.tint(t + hue, t, t - hue); return g.normals();
}

// Lathe with flutes, cuts and optional closing. prof = [[radius, y, edge], ...] from bottom to top
function lathe(prof, seg = 24, o = {}) {
  const g = new G(), { flute = 0, flutes = 16, rough = 0, seed = 1, arc = Math.PI * 2, off = 0 } = o, closed = arc > 6.28, cols = closed ? seg : seg + 1;
  for (const [r, y, e = 0, f = 1] of prof) for (let k = 0; k < cols; k++) { const a = off + k / seg * arc; let R = r; if (flute && f) R -= flute * r * Math.pow(Math.abs(Math.cos(a * flutes / 2)), .6);
    if (rough) R += rough * fbm3(Math.cos(a) * r * 2 + seed, y * 2, Math.sin(a) * r * 2, 3); g.vert(Math.cos(a) * R, y, Math.sin(a) * R, e, 0, .3); }
  for (let j = 0; j < prof.length - 1; j++) for (let k = 0; k < seg; k++) { const a = j * cols + k, b = j * cols + (k + 1) % cols; g.quad(a, a + cols, b + cols, b); }
  return g.normals();
}
// Tube along points with radius function r(t, angle)
function tube(pts, rad, seg = 10, o = {}) {
  const g = new G(), n = pts.length, T = V3(), N = V3(), B = V3(), prev = V3(0, 0, 1); const { edge = () => 0, cap = true } = o;
  for (let i = 0; i < n; i++) { T.subVectors(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]).normalize(); B.crossVectors(T, prev); if (B.lengthSq() < 1e-6) B.crossVectors(T, V3(1, 0, 0)); B.normalize(); N.crossVectors(B, T).normalize(); prev.copy(N);
    const t = i / (n - 1); for (let k = 0; k < seg; k++) { const a = k / seg * Math.PI * 2, r = typeof rad === 'function' ? rad(t, a) : rad; const c = Math.cos(a) * r, s = Math.sin(a) * r;
      g.vert(pts[i].x + N.x * c + B.x * s, pts[i].y + N.y * c + B.y * s, pts[i].z + N.z * c + B.z * s, edge(t, a), k / seg, t); } }
  for (let i = 0; i < n - 1; i++) for (let k = 0; k < seg; k++) { const a = i * seg + k, b = i * seg + (k + 1) % seg; g.quad(a, b, b + seg, a + seg); }
  if (cap) for (const [e, r] of [[0, true], [n - 1, false]]) { const c = g.vert(pts[e].x, pts[e].y, pts[e].z, 0, 0, e / (n - 1)); for (let k = 0; k < seg; k++) { const a = e * seg + k, b = e * seg + (k + 1) % seg; r ? g.tri(c, b, a) : g.tri(c, a, b); } }
  return g.normals();
}
const curve = (pts, n) => new THREE.CatmullRomCurve3(pts).getPoints(n);

// Boulder: subdivided sphere pushed to a faceted, bedded form
function boulder(r, seed, o = {}) {
  const { flat = .72, det = 5 } = o, ico = new THREE.IcosahedronGeometry(1, det), pos = ico.attributes.position, g = new G(), ids = new Map();
  const rnd = RNG(seed * 31 + 5), planes = Array.from({ length: 11 }, () => { const v = V3(rnd() * 2 - 1, (rnd() * 2 - 1) * .9, rnd() * 2 - 1).normalize(); return [v, rnd.range(.62, .92)]; });
  const v = V3(); const id = i => { v.fromBufferAttribute(pos, i); const k = `${Math.round(v.x * 5e3)},${Math.round(v.y * 5e3)},${Math.round(v.z * 5e3)}`; let q = ids.get(k); if (q !== undefined) return q;
    const n = v.clone(); let near = 9; for (const [p, dd] of planes) { const e = v.dot(p) - dd; near = Math.min(near, Math.abs(e)); if (e > 0) v.addScaledVector(p, -e * .94); }
    const s = 1 + .07 * fbm3(n.x * 2.4 + seed, n.y * 2.4, n.z * 2.4, 4); q = g.vert(v.x * r * s, v.y * r * s * flat, v.z * r * s, near < .035 ? .8 : 0, 0, rnd() * .6); ids.set(k, q); return q; };
  for (let i = 0; i < pos.count; i += 3) g.tri(id(i), id(i + 1), id(i + 2));
  return g.normals();
}

// Strata shared by every cliff in the world, so ledges line up across the canyon
const STRATA = (() => { const r = RNG(91), a = []; let y = -60; while (y < 40) { const h = r() < .3 ? r.range(1.6, 3.6) : r.range(.35, 1.3); a.push([y, h, r.range(-1, 1)]); y += h; } return a; })();
function strata(y, k = .06) { let lo = 0, hi = STRATA.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; STRATA[m][0] <= y ? lo = m : hi = m - 1; } const s = STRATA[lo], n = STRATA[Math.min(lo + 1, STRATA.length - 1)]; const w = Math.min(k, s[1] * .4); return lerp(s[2], n[2], sstep(s[0] + s[1] - w, s[0] + s[1], y)); }
// Closed layered cliff: path is a loop of [x,z] seen from above, counter-clockwise = outside normals out
function mesa(path, y0, y1, o = {}) {
  const { res = 1, amp = .8, batter = .08, seed = 1, topNoise = .35, crag = 1, fracture = .5, notch = null } = o;
  const loop = new THREE.CatmullRomCurve3(path.map(p => V3(p[0], 0, p[1])), true, 'catmullrom', .35), L = loop.getLength(), nu = Math.max(8, Math.round(L / res)), nv = Math.max(3, Math.round((y1 - y0) / (res * .55)));
  const P = loop.getSpacedPoints(nu), g = new G(); let area = 0; for (let i = 0; i < nu; i++) area += P[i].x * P[i + 1].z - P[i + 1].x * P[i].z; const sg = area > 0 ? 1 : -1;
  const outw = i => { const a = P[(i + nu - 1) % nu], b = P[(i + 1) % nu]; return V3((b.z - a.z), 0, -(b.x - a.x)).normalize().multiplyScalar(sg); };
  const top = [], bw = o.block ?? 2.4 * Math.max(1, res), cells = Math.max(4, Math.round(L / bw)), thin = o.thin ?? .10 * Math.max(1, res);
  // jointed bedding: every stratum breaks into blocks of its own, with recessed joints and thin laminations between
  const joint = (i, y) => { let l = 0, h = STRATA.length - 1; while (l < h) { const m = (l + h + 1) >> 1; STRATA[m][0] <= y ? l = m : h = m - 1; } const u = i / nu * cells + hash3(l, 7, seed) * 5, c = Math.floor(u), f = u - c, a = hash3(((c % cells) + cells) % cells, l, seed), b = hash3((((c + 1) % cells) + cells) % cells, l, seed), e = Math.min(f, 1 - f) * bw; return (lerp(a, b, sstep(.955, 1, f)) - .5) * .75 - .30 * Math.exp(-Math.pow(e / (.09 * Math.max(1, res)), 2)) - .22 * Math.exp(-Math.pow((y - STRATA[l][0]) / (.07 * Math.max(1, res)), 2)); };
  for (let j = 0; j <= nv; j++) { const t = j / nv; for (let i = 0; i < nu; i++) { const n = outw(i), x = P[i].x, z = P[i].z; const lipY = y1 + topNoise * fbm3(x * .14 + seed, 3, z * .14, 3) * 2.2, y = lerp(y0, lipY, t);
      const big = fbm3(x * .085 + seed, y * .03, z * .085, 3) * 2.6 * crag, st = strata(y + fbm3(x * .06, 1, z * .06, 2) * 1.2) * 1.05;
      const col = Math.pow(1 - Math.abs(noise3(x * .55 + seed, y * .06, z * .55)), 5) * -fracture - Math.pow(1 - Math.abs(noise3(x * 1.7, y * .11 + seed, z * 1.7)), 6) * fracture * .4;
      let d = amp * (big * .75 + st + col * .6 + joint(i, y) * (o.jointed ?? 1)) + thin * (noise3(7.3, y * 3.1, seed) + .8 * fbm3(x * 1.9, y * 2.6, z * 1.9, 3)) - (y - y0) * batter; if (t > .97) d -= amp * .35 * (t - .97) / .03; if (notch) d += notch(x, y, z);
      const id = g.vert(x + n.x * d, y, z + n.z * d, sstep(.05, .5, st + joint(i, y) * .8) * .6, 0, .2); if (j === nv) top.push(id); } }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * nu + i, b = j * nu + (i + 1) % nu; sg > 0 ? g.quad(a, a + nu, b + nu, b) : g.quad(b, b + nu, a + nu, a); }
  let cx = 0, cz = 0; for (const q of P) { cx += q.x; cz += q.z; } cx /= P.length; cz /= P.length;
  // the top: rings that lose vertices as they shrink, so nothing pinches together in the middle; weathered into low ledges
  const rings = Math.max(3, Math.min(18, Math.round(Math.sqrt(Math.abs(area) / 2 / Math.PI) / (res * 1.4)))); let prev = top;
  const stitch = (A, B) => { let a = 0, b = 0; const na = A.length, nb = B.length; while (a < na || b < nb) { const p = A[a % na], q = B[b % nb]; if (b >= nb || (a < na && (a + 1) / na <= (b + 1) / nb)) { const r = A[++a % na]; sg > 0 ? g.tri(p, q, r) : g.tri(p, r, q); } else { const r = B[++b % nb]; sg > 0 ? g.tri(p, q, r) : g.tri(p, r, q); } } };
  for (let r = 1; r <= rings; r++) { const cur = [], t = r / rings, m = r === rings ? 1 : Math.max(5, Math.min(prev.length, Math.round(nu * (1 - t) * 1.15))); for (let i = 0; i < m; i++) { const u = i / m * nu, i0 = Math.floor(u), f = u - i0, a = top[i0 % nu] * 3, b = top[(i0 + 1) % nu] * 3, X = lerp(g.p[a], g.p[b], f), Y = lerp(g.p[a + 1], g.p[b + 1], f), Z = lerp(g.p[a + 2], g.p[b + 2], f), jt = m > 1 ? t + (hash3(i, r, seed) - .5) * .5 / rings : 1, x = lerp(X, cx, jt), z = lerp(Z, cz, jt), led = fbm3(x * .32 / Math.max(1, res) + seed, 4, z * .32 / Math.max(1, res), 3);
      cur.push(g.vert(x, lerp(Y, y1, Math.min(1, t * 1.5)) + topNoise * fbm3(x * .2 + seed, 9, z * .2, 4) * 1.5 * Math.min(1, t * 3) + Math.min(.5, t * 2) * topNoise + topNoise * .55 * sstep(-.05, .08, led) * Math.min(1, t * 4), z, .25 * Math.exp(-Math.pow((led - .06) / .06, 2)))); }
    if (m === 1) for (let i = 0; i < prev.length; i++) sg > 0 ? g.tri(prev[i], cur[0], prev[(i + 1) % prev.length]) : g.tri(prev[(i + 1) % prev.length], cur[0], prev[i]); else stitch(prev, cur); prev = cur; }
  return g.normals();
}
