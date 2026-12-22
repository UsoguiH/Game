// =====================================================================
// 11b. WHERE THE COURIER CAN STAND
//    Built from the real geometry at load: vertical rays find every floor with headroom,
//    a flood fill keeps only what can be reached on foot, and a distance field to the nearest
//    edge lets the courier slide along walls. There is nothing to get stuck in.
// =====================================================================
function edt2(f, W, H) {                                        // squared distance transform of f (0 = source, 1e9 = empty), in place
  const INF = 1e9, n = Math.max(W, H), d = new Float32Array(n), v = new Int32Array(n), z = new Float32Array(n + 1), g = new Float32Array(n);
  const line = (len, at) => { for (let q = 0; q < len; q++) g[q] = f[at(q)]; let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF;
    for (let q = 1; q < len; q++) { let s; do { const p = v[k]; s = (g[q] + q * q - g[p] - p * p) / (2 * q - 2 * p); } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = INF; }
    k = 0; for (let q = 0; q < len; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) ** 2 + g[v[k]]; } for (let q = 0; q < len; q++) f[at(q)] = d[q]; };
  for (let x = 0; x < W; x++) line(H, q => q * W + x); for (let y = 0; y < H; y++) line(W, q => y * W + q); return f;
}
const NAV = { x0: -10.4, z0: -10.7, cell: .08, step: .21, head: 1.32, deep: -.60, radius: .19 };          // one lattice for the whole world
// vertical rays over one zone: up to three floors per cell. r = { x0, z0, x1, z1, top, low, no: hollow places behind walls, under: doorways, looked at from below their lintel }
function navRays(K, r, items) {
  const c = NAV.cell, i0 = Math.round((r.x0 - NAV.x0) / c), j0 = Math.round((r.z0 - NAV.z0) / c), W = Math.ceil((r.x1 - r.x0) / c), H = Math.ceil((r.z1 - r.z0) / c), n = W * H, L = 3, lay = new Float32Array(n * L).fill(-99), rock = new Uint8Array(n * L), top = r.top ?? 9, low = r.low ?? -1, name = tri => { const v = K.I[tri * 3]; let q = ''; for (const it of items) if (v >= it.start) q = it.name; return q; }; K.I = K.index;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = j * W + i, x = NAV.x0 + (i + i0 + .5 + (hash3(i + i0, j + j0, 1) - .5) * .7) * c, z = NAV.z0 + (j + j0 + .5 + (hash3(i + i0, j + j0, 2) - .5) * .7) * c; if (r.no && r.no.some(q => x > q[0] && x < q[2] && z > q[1] && z < q[3])) continue; let y = top, depth = 0, ceil = 1e3, m = 0; if (r.under) for (const q of r.under) if (x > q[0] && x < q[2] && z > q[1] && z < q[3]) y = q[4];
    for (let q = 0; q < 16 && m < L && y > low; q++) { if (!K.trace(x, y, z, 0, -1, 0, y - low + .2, false)) break; const h = K.hit(); y -= h.t; if (h.back) { if (depth > 0) depth--; if (!depth) ceil = y; } else { if (!depth && ceil - y > NAV.head) { const nm = name(h.i); rock[k * L + m] = nm.startsWith('cliff') ? 1 : nm.startsWith('void') || (nm.startsWith('wood') && nm !== 'wood@walk') || (nm.startsWith('brass') && nm !== 'brass@walk') || nm.startsWith('clayP') ? 2 : 0; lay[k * L + m++] = y; } depth++; } y -= .002; } }
  // a lone cell whose ray fell into a joint between two slabs: look again at three other points; a thin pole fails this, a floor does not
  for (let j = 1; j < H - 1; j++) for (let i = 1; i < W - 1; i++) { const k = j * W + i, has = (t, y) => { for (let m = 0; m < L; m++) if (rock[t * L + m] !== 2 && Math.abs(lay[t * L + m] - y) < .20) return true; return false; };
    for (let m0 = 0; m0 < L; m0++) { const y = lay[(k - 1) * L + m0]; if (y < -98 || rock[(k - 1) * L + m0] || has(k, y)) continue; let c8 = 0; for (const d of [-W - 1, -W, -W + 1, -1, 1, W - 1, W, W + 1]) if (has(k + d, y)) c8++; if (c8 < 6) continue; let good = 0, sum = 0, wall = false; for (const [u, v] of [[-.32, -.2], [.32, -.24], [.02, .34]]) if (K.trace(NAV.x0 + (i + i0 + .5 + u) * c, y + NAV.head, NAV.z0 + (j + j0 + .5 + v) * c, 0, -1, 0, NAV.head + .22, false)) { const h = K.hit(); if (h.back || h.t < NAV.head - .20) wall = true; else { good++; sum += y + NAV.head - h.t; } } if (wall || good < 2) continue; for (let m = 0; m < L; m++) if (lay[k * L + m] < -98 || m === L - 1) { lay[k * L + m] = sum / good; rock[k * L + m] = 0; break; } } }
  return { i0, j0, W, H, lay, rock, deep: (r.water ?? 0) + NAV.deep };
}
// flood out from where the courier stands, then measure how far every place is from the nearest edge
function navSolve(parts, start) {
  let a0 = 1e9, b0 = 1e9, a1 = -1e9, b1 = -1e9; for (const p of parts) { a0 = Math.min(a0, p.i0); b0 = Math.min(b0, p.j0); a1 = Math.max(a1, p.i0 + p.W); b1 = Math.max(b1, p.j0 + p.H); }
  const c = NAV.cell, W = a1 - a0, H = b1 - b0, n = W * H, L = 3, x0 = NAV.x0 + a0 * c, z0 = NAV.z0 + b0 * c, lay = new Float32Array(n * L).fill(-99), rock = new Uint8Array(n * L), deep = new Float32Array(n).fill(-99);
  for (const p of parts) for (let j = 0; j < p.H; j++) for (let i = 0; i < p.W; i++) { const s = (j * p.W + i) * L, t = (j + p.j0 - b0) * W + i + p.i0 - a0; deep[t] = Math.max(deep[t], p.deep); let q = 0; while (q < L && lay[t * L + q] > -98) q++; for (let m = 0; m < L && q < L; m++) if (p.lay[s + m] > -98) { let twin = false; for (let u = 0; u < q; u++) if (Math.abs(lay[t * L + u] - p.lay[s + m]) < .07 && rock[t * L + u] === p.rock[s + m]) twin = true; if (twin) continue; lay[t * L + q] = p.lay[s + m]; rock[t * L + q++] = p.rock[s + m]; } }
  const hgt = new Float32Array(n), ok = new Uint8Array(n), on = new Uint8Array(n), q = new Int32Array(n * 2); let a = 0, b = 0; const s = clamp(Math.floor((start.z - z0) / c), 0, H - 1) * W + clamp(Math.floor((start.x - x0) / c), 0, W - 1); let sy = -99; for (let m = 0; m < L; m++) if (Math.abs(lay[s * L + m] - (start.y ?? 0)) < Math.abs(sy - (start.y ?? 0))) sy = lay[s * L + m]; hgt[s] = sy; ok[s] = 1; q[b++] = s;
  while (a < b) { const k = q[a++], i = k % W, j = (k / W) | 0; for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = i + dx, w = j + dz; if (u < 0 || w < 0 || u >= W || w >= H) continue; const t = w * W + u; if (ok[t]) continue;
      for (let m = 0; m < L; m++) { const y = lay[t * L + m]; if (y < deep[t] || rock[t * L + m] === 2 || Math.abs(y - hgt[k]) > (rock[t * L + m] === 1 || on[k] ? .075 : NAV.step)) continue; ok[t] = 1; hgt[t] = y; on[t] = rock[t * L + m] === 1 ? 1 : 0; q[b++] = t; break; } } }
  for (let pass = 0; pass < 3; pass++) { const add = []; for (let j = 1; j < H - 1; j++) for (let i = 1; i < W - 1; i++) { const k = j * W + i; if (ok[k]) continue; let c2 = 0, sum = 0, lo = 9, hi = -9; for (const d of [-W - 1, -W, -W + 1, -1, 1, W - 1, W, W + 1]) if (ok[k + d]) { c2++; sum += hgt[k + d]; lo = Math.min(lo, hgt[k + d]); hi = Math.max(hi, hgt[k + d]); } if (c2 >= 5 && hi - lo < .24) { let solid = false; for (let m = 0; m < L; m++) if (lay[k * L + m] > sum / c2 + NAV.step) solid = true; if (!solid) add.push(k, sum / c2); } } for (let e = 0; e < add.length; e += 2) { ok[add[e]] = 1; hgt[add[e]] = add[e + 1]; } }   // joints between slabs
  // too steep to stand on: rises more than 0.34 m within 0.24 m
  { const bad = []; for (let j = 3; j < H - 3; j++) for (let i = 3; i < W - 3; i++) { const k = j * W + i; if (!ok[k]) continue; for (const d of [3, 3 * W]) if (ok[k + d] && ok[k - d] && Math.abs(hgt[k + d] - hgt[k - d]) > .50) { bad.push(k); break; } } for (const k of bad) ok[k] = 0; for (const k of bad) { let c = 0; for (const d of [-W - 1, -W, -W + 1, -1, 1, W - 1, W, W + 1]) c += ok[k + d]; if (c > 6) ok[k] = 1; } }
  const f = new Float32Array(n), g = new Float32Array(n); for (let k = 0; k < n; k++) { f[k] = ok[k] ? 1e9 : 0; g[k] = ok[k] ? 0 : 1e9; } edt2(f, W, H); edt2(g, W, H); const sdf = new Float32Array(n); for (let k = 0; k < n; k++) sdf[k] = ok[k] ? (Math.sqrt(f[k]) - .5) * c : -(Math.sqrt(g[k]) - .5) * c;
  // body height: floor blurred over reachable cells, so steps become a ramp for the hips while the feet still find every tread
  let h = Float32Array.from(hgt), w = Float32Array.from(ok); const blur = (src, d) => { const o = new Float32Array(n); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { let s = 0; for (let e = -3; e <= 3; e++) { const u = clamp(d ? i : i + e, 0, W - 1), v = clamp(d ? j + e : j, 0, H - 1); s += src[v * W + u]; } o[j * W + i] = s / 7; } return o; };
  for (let k = 0; k < n; k++) h[k] *= w[k]; for (const d of [0, 1, 0, 1]) { h = blur(h, d); w = blur(w, d); } const body = new Float32Array(n); for (let k = 0; k < n; k++) body[k] = w[k] > .02 ? h[k] / w[k] : hgt[k];
  return { x0, z0, W, H, hgt, ok, sdf, body, reach: b * c * c };
}
class Nav {
  constructor(ground, grid) { this.K = this.ground = ground; this.doors = []; this.use(grid); }
  use(g) { Object.assign(this, g); this.x1 = this.x0 + this.W * NAV.cell; this.z1 = this.z0 + this.H * NAV.cell; this.version = (this.version || 0) + 1; if (this.onuse) this.onuse(); }
  idx(x, z) { return clamp(Math.floor((z - this.z0) / NAV.cell), 0, this.H - 1) * this.W + clamp(Math.floor((x - this.x0) / NAV.cell), 0, this.W - 1); }
  bil(a, x, z) { const W = this.W, u = clamp((x - this.x0) / NAV.cell - .5, 0, W - 1.001), v = clamp((z - this.z0) / NAV.cell - .5, 0, this.H - 1.001), i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j, k = j * W + i; return (a[k] * (1 - s) + a[k + 1] * s) * (1 - t) + (a[k + W] * (1 - s) + a[k + W + 1] * s) * t; }
  // push a circle out of everything; returns true if it touched, and leaves the wall normal in nx, nz
  resolve(p, r = NAV.radius) { let hit = false; for (const d of this.doors) if (d.shut) { const c = Math.cos(d.a), s = Math.sin(d.a), dx = p.x - d.x, dz = p.z - d.z, u = dx * c - dz * s, v = dx * s + dz * c; if (Math.abs(u) < d.w / 2 + r && Math.abs(v) < d.d / 2 + r) { const q = Math.sign(v) || 1, m = d.d / 2 + r - Math.abs(v); p.x += s * q * m; p.z += c * q * m; this.nx = s * q; this.nz = c * q; hit = true; } } for (let k = 0; k < 5; k++) { const d = this.bil(this.sdf, p.x, p.z); if (d >= r) break; const e = NAV.cell; let gx = this.bil(this.sdf, p.x + e, p.z) - this.bil(this.sdf, p.x - e, p.z), gz = this.bil(this.sdf, p.x, p.z + e) - this.bil(this.sdf, p.x, p.z - e); const l = Math.hypot(gx, gz); if (l < 1e-5) break; gx /= l; gz /= l; const m = Math.min(r - d, .1) + 1e-4; p.x += gx * m; p.z += gz * m; this.nx = gx; this.nz = gz; hit = true; } return hit; }
  // exact floor under a foot, and what it is made of
  floor(x, z, y) { if (this.K.trace(x, y + .42, z, 0, -1, 0, 1.1, false)) { const h = this.K.hit(); if (!h.back) { this.kind = h.kind; return y + .42 - h.t; } } this.kind = 'cut'; return this.bil(this.hgt, x, z); }
}
// the ground under everybody: each finished zone brings its own tree, questions go to the ones that cover the place
class Ground {
  constructor() { this.zones = []; this.h = null; this.first = null; }
  add(p) { const K = bakeKernel(p.kernel); K.setSun(p.sun, p.pt); const z = { id: p.id, K, r: p.rect, items: p.batches.map(b => ({ name: b.mat, start: b.start })) }; this.zones = this.zones.filter(q => q.id !== p.id); this.zones.push(z); return z; }
  covers(z, x, y, zz) { const r = z.r; return x > r[0] && x < r[2] && zz > r[1] && zz < r[3] && (y > -30) === (r[4] !== 'low'); }
  trace(x, y, z, dx, dy, dz, far, any) { let best = null; for (const q of this.zones) { if (!this.covers(q, x, y, z) || !q.K.trace(x, y, z, dx, dy, dz, best ? best.t : far, any)) continue; best = { ...q.K.hit(), q }; if (any) break; } this.h = best; return !!best; }
  hit() { const h = this.h; if (h.kind === undefined) { const v = h.q.K.index[h.i * 3]; let r = 'cut'; for (const it of h.q.items) if (v >= it.start) r = it.name; h.kind = r; } return h; }
  // light arriving at a point in the open: bounce r g b, occlusion, then lamps burning, lamps to wake, beacon, and where the lamplight comes from
  probe(x, y, z, n = 16) { const o = [0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0]; let w = this.zones.find(q => q.id === this.first && this.covers(q, x, y, z)) || this.zones.find(q => this.covers(q, x, y, z)); if (w) { w.K.gather(x, y, z, 0, 1, 0, o, n); w.K.lamps(x, y, z, 0, 0, 0, o, 5); } return o; }
  height(x, z, y = 9) { return this.trace(x, y, z, 0, -1, 0, 100, false) ? { y: y - this.h.t } : null; }
}
