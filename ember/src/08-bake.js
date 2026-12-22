// =====================================================================
// 8. BAKED LIGHT
//    Occlusion + one bounce of sunlit colour, cast against a three-mesh-bvh
//    tree of the whole static world. Nearby vertices with the same facing
//    share a sample point. The tree is walked by a small allocation-free
//    kernel that runs in worker threads (or on this thread if workers are
//    refused), so the load stays short without thinning vertices.
// =====================================================================
function bakeKernel(d) {
  const { P, N, A, I, pts, sunDir: s } = d, f = new Float32Array(d.nodes), u = new Uint32Array(d.nodes), h = new Uint16Array(d.nodes), stack = new Int32Array(128), dirs = d.dirs, nd = dirs.length / 3;
  let hitT = 0, hitI = -1, back = false; const K = { index: I };
  const trace = K.trace = (ox, oy, oz, dx, dy, dz, far, any) => {
    const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz; let sp = 0, best = far; hitI = -1; stack[sp++] = 0;
    while (sp) { const n = stack[--sp];
      let a = (f[n] - ox) * ix, b = (f[n + 3] - ox) * ix, t0 = a < b ? a : b, t1 = a < b ? b : a; a = (f[n + 1] - oy) * iy; b = (f[n + 4] - oy) * iy; if (a > b) { const t = a; a = b; b = t; } if (a > t0) t0 = a; if (b < t1) t1 = b; a = (f[n + 2] - oz) * iz; b = (f[n + 5] - oz) * iz; if (a > b) { const t = a; a = b; b = t; } if (a > t0) t0 = a; if (b < t1) t1 = b;
      if (t1 < 0 || t0 > t1 || t0 > best) continue;
      if (h[n * 2 + 15] === 0xffff) { const o = u[n + 6], e = o + h[n * 2 + 14];
        for (let t = o; t < e; t++) { const i0 = I[t * 3] * 3, i1 = I[t * 3 + 1] * 3, i2 = I[t * 3 + 2] * 3, ax = P[i0], ay = P[i0 + 1], az = P[i0 + 2], e1x = P[i1] - ax, e1y = P[i1 + 1] - ay, e1z = P[i1 + 2] - az, e2x = P[i2] - ax, e2y = P[i2 + 1] - ay, e2z = P[i2 + 2] - az;
          const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz; if (det > -1e-12 && det < 1e-12) continue; const inv = 1 / det, tx = ox - ax, ty = oy - ay, tz = oz - az, U = (tx * px + ty * py + tz * pz) * inv; if (U < 0 || U > 1) continue;
          const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, V = (dx * qx + dy * qy + dz * qz) * inv; if (V < 0 || U + V > 1) continue; const T = (e2x * qx + e2y * qy + e2z * qz) * inv; if (T > 0 && T < best) { best = T; hitI = t; back = det < 0; if (any) return true; } } }
      else { const l = n + 8, r = u[n + 6], ax = u[n + 7], dd = ax === 0 ? dx : ax === 1 ? dy : dz; if (dd >= 0) { stack[sp++] = r; stack[sp++] = l; } else { stack[sp++] = l; stack[sp++] = r; } } }
    hitT = best; return hitI >= 0; };
  K.hit = () => ({ t: hitT, i: hitI, back }); K.setSun = (sun, pt) => { K.sun = sun; K.pt = pt; };
  // ghosts: stone that only the sun knows about (it shapes the beam of the well, like a flag on a film set)
  const Gh = d.ghosts || [], shaded = (x, y, z) => { for (let t = 0; t < Gh.length; t += 9) { const e1x = Gh[t + 3] - Gh[t], e1y = Gh[t + 4] - Gh[t + 1], e1z = Gh[t + 5] - Gh[t + 2], e2x = Gh[t + 6] - Gh[t], e2y = Gh[t + 7] - Gh[t + 1], e2z = Gh[t + 8] - Gh[t + 2], px = s[1] * e2z - s[2] * e2y, py = s[2] * e2x - s[0] * e2z, pz = s[0] * e2y - s[1] * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-9) continue; const q = 1 / det, tx = x - Gh[t], ty = y - Gh[t + 1], tz = z - Gh[t + 2], U = (tx * px + ty * py + tz * pz) * q; if (U < 0 || U > 1) continue; const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, V = (s[0] * qx + s[1] * qy + s[2] * qz) * q; if (V >= 0 && U + V <= 1 && (e2x * qx + e2y * qy + e2z * qz) * q > 0) return true; } return false; };
  K.sunAt = (x, y, z) => shaded(x, y, z) || trace(x, y, z, s[0], s[1], s[2], 400, true) ? 0 : 1;
  // small flames: [x, y, z, reach, group, strength]. Group 0 burns from the start, group 1 wakes with the beacon, group 2 is the beacon itself (visibility only)
  const Lm = d.lamps || []; K.lamps = (x, y, z, nx, ny, nz, o, k = 0) => { let a = 0, b = 0, c = 0, dx = 0, dy = 0, dz = 0; const bare = !nx && !ny && !nz;
    for (let i = 0; i < Lm.length; i += 6) { const lx = Lm[i] - x, ly = Lm[i + 1] - y, lz = Lm[i + 2] - z, d2 = lx * lx + ly * ly + lz * lz, r = Lm[i + 3]; if (d2 > r * r) continue; const q = Math.sqrt(d2) || 1e-3, ux = lx / q, uy = ly / q, uz = lz / q;
      if (Lm[i + 4] > 1) { let v = 0; for (let e = 0; e < 4; e++) { const w = e * 1.571 + .6, jx = lx + .34 * Math.cos(w), jy = ly + .25 * (e & 1), jz = lz + .34 * Math.sin(w), jl = Math.hypot(jx, jy, jz); if (jl < .5 || !trace(x, y, z, jx / jl, jy / jl, jz / jl, jl - .45, true)) v += .25; } c = Math.max(c, v); continue; }
      const w = d2 / (r * r), l = bare ? .5 : Math.max(0, (nx * ux + ny * uy + nz * uz) * .85 + .15), v = q < .3 || !trace(x, y, z, ux, uy, uz, q - .16, true) ? 1 : 0, E = (1 - w) * (1 - w) / (d2 + .35) * Lm[i + 5] * (l * v + .07); if (Lm[i + 4]) b += E; else a += E; dx += ux * E; dy += uy * E; dz += uz * E; }
    const l = Math.hypot(dx, dy, dz) || 1; o[k] = a; o[k + 1] = b; o[k + 2] = c; o[k + 3] = dx / l; o[k + 4] = dy / l; o[k + 5] = dz / l; return o; };
  K.gather = (x, y, z, nx, ny, nz, out, n = nd) => {                 // out: r g b ao; returns share of rays that began inside a solid
    const up = Math.abs(ny) > .9, a0 = up ? 1 : 0, a1 = up ? 0 : 1; let tx = a1 * nz, ty = -a0 * nz, tz = a0 * ny - a1 * nx; const l = Math.hypot(tx, ty, tz); tx /= l; ty /= l; tz /= l; const bx = ny * tz - nz * ty, by = nz * tx - nx * tz, bz = nx * ty - ny * tx; let R = 0, G = 0, B = 0, ao = 0, inside = 0; const step = nd / n;
    for (let k = 0; k < n; k++) { const q = Math.floor(k * step) * 3, c = dirs[q], e = dirs[q + 1], g = dirs[q + 2], dx = tx * c + bx * e + nx * g, dy = ty * c + by * e + ny * g, dz = tz * c + bz * e + nz * g;
      if (!trace(x, y, z, dx, dy, dz, 160, false)) { ao += dy > -.02 ? 1 : .35; continue; } if (back) { inside++; continue; }
      let t = (hitT - 3) / 19; t = t < 0 ? 0 : t > 1 ? 1 : t; ao += .38 * t * t * (3 - 2 * t);
      const i0 = I[hitI * 3] * 3, i1 = I[hitI * 3 + 1] * 3, i2 = I[hitI * 3 + 2] * 3, ux = P[i1] - P[i0], uy = P[i1 + 1] - P[i0 + 1], uz = P[i1 + 2] - P[i0 + 2], vx = P[i2] - P[i0], vy = P[i2 + 1] - P[i0 + 1], vz = P[i2 + 2] - P[i0 + 2]; let wx = uy * vz - uz * vy, wy = uz * vx - ux * vz, wz = ux * vy - uy * vx; const wl = Math.hypot(wx, wy, wz) || 1, nl = Math.max(0, (wx * s[0] + wy * s[1] + wz * s[2]) / wl), E = K.sun[K.pt[i0 / 3]] * nl + .035; R += A[i0] * E; G += A[i0 + 1] * E; B += A[i0 + 2] * E; }
    out[0] = R / n; out[1] = G / n; out[2] = B / n; out[3] = ao / n; return inside / n; };
  const E = .05, at = i => [P[i * 3] + N[i * 3] * E, P[i * 3 + 1] + N[i * 3 + 1] * E, P[i * 3 + 2] + N[i * 3 + 2] * E];
  K.job = (kind, a, b) => { if (kind === 'sun') { const o = new Float32Array(b - a); for (let p = a; p < b; p++) { const q = at(pts[p * 3]); o[p - a] = K.sunAt(q[0], q[1], q[2]); } return o; }
    const o = new Float32Array((b - a) * 11), t = [0, 0, 0, 0]; for (let p = a; p < b; p++) { let bi = 9; for (let k = 0; k < 3 && bi > .3; k++) { const i = pts[p * 3 + k]; if (i < 0) break; const q = at(i), ins = K.gather(q[0], q[1], q[2], N[i * 3], N[i * 3 + 1], N[i * 3 + 2], t); if (ins < bi) { bi = ins; const w = (p - a) * 11; K.lamps(q[0], q[1], q[2], N[i * 3], N[i * 3 + 1], N[i * 3 + 2], o, w + 5); o[w] = t[0]; o[w + 1] = t[1]; o[w + 2] = t[2]; o[w + 3] = t[3]; o[w + 4] = k ? K.sunAt(q[0], q[1], q[2]) : K.sun[p]; } } } return o; };
  return K;
}
class Baker {
  constructor() { this.items = []; this.lamps = []; this.ghosts = []; }
  add(geo, albedo, cell, name) { this.items.push({ geo, albedo, cell, name }); return geo; }
  async build(rays) {
    const fast = typeof MeshBVH !== 'undefined';
    let nv = 0, ni = 0; for (const { geo } of this.items) { nv += geo.attributes.position.count; ni += geo.index.count; }
    const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), A = new Float32Array(nv * 3), I0 = new Uint32Array(ni), cellOf = this.cellOf = new Float32Array(nv);
    let v = 0, q = 0; for (const it of this.items) { const g = it.geo, n = g.attributes.position.count, c = g.attributes.aCol.array; it.start = v; P.set(g.attributes.position.array, v * 3); N.set(g.attributes.normal.array, v * 3); cellOf.fill(it.cell, v, v + n);
      for (let k = 0; k < n; k++) for (let e = 0; e < 3; e++) A[(v + k) * 3 + e] = it.albedo[e] * c[k * 4 + e] * 2; const ix = g.index.array; for (let k = 0; k < ix.length; k++) I0[q++] = ix[k] + v; v += n; }
    let ser; if (fast) { const m = new THREE.BufferGeometry(); m.setAttribute('position', new THREE.BufferAttribute(P, 3)); m.setIndex(new THREE.BufferAttribute(I0, 1)); ser = MeshBVH.serialize(new MeshBVH(m, { maxLeafSize: 6, maxLeafTris: 6 }), { cloneBuffers: false }); } else ser = growTree(P, I0);
    const pt = this.pt = new Int32Array(nv), map = this.map = new Map(), pts = []; for (let i = 0; i < nv; i++) { const k = i * 3, c = cellOf[i], K = this.key(P[k], P[k + 1], P[k + 2], c, N[k], N[k + 1], N[k + 2]); let p = map.get(K); if (p === undefined) { p = pts.length / 3; pts.push(i, -1, -1); map.set(K, p); } else if (i % 3 === 0) { if (pts[p * 3 + 1] < 0) pts[p * 3 + 1] = i; else if (pts[p * 3 + 2] < 0) pts[p * 3 + 2] = i; } pt[i] = p; }
    const dirs = new Float32Array(rays * 3); for (let i = 0; i < rays; i++) { const u = (i + .5) / rays, a = i * 2.39996323, r = Math.sqrt(u); dirs.set([Math.cos(a) * r, Math.sin(a) * r, Math.sqrt(1 - u)], i * 3); }     // cosine-weighted, stratified, fixed, so gradients stay smooth
    this.count = nv; this.tris = ni / 3; this.points = pts.length / 3; this.data = { P, N, A, I: ser.index, nodes: ser.roots[0], pts: Int32Array.from(pts), dirs, sunDir: this.sunDir || U.uSunDir.value.toArray(), lamps: Float32Array.from(this.lamps.flat()), ghosts: Float32Array.from(this.ghosts) }; this.K = bakeKernel(this.data);
  }
  nc(n) { return Math.round(n * 1.3) + 1; }
  key(x, y, z, c, a, b, d) { return ((((Math.floor(x / c) + 4096) * 8192 + (Math.floor(y / c) + 4096)) * 8192 + (Math.floor(z / c) + 4096)) * 27 + this.nc(a) * 9 + this.nc(b) * 3 + this.nc(d)) * 2 + (c > .6 ? 1 : 0); }
  async run(progress) {
    const np = this.points, { P, N } = this.data, cellOf = this.cellOf, sun = this.sun = new Float32Array(np), res = new Float32Array(np * 4), ext = new Float32Array(np * 6), workers = []; const nw = Math.max(1, Math.min(8, (navigator.hardwareConcurrency || 4)));
    try { if (this.alone) throw 0; const url = URL.createObjectURL(new Blob([`${bakeKernel}\nlet K;onmessage=e=>{const m=e.data;if(m.data){K=bakeKernel(m.data);postMessage({ok:1})}else if(m.sun){K.setSun(m.sun,m.pt);postMessage({ok:1})}else{const r=K.job(m.kind,m.a,m.b);postMessage({r,a:m.a},[r.buffer])}}`], { type: 'text/javascript' }));
      for (let i = 0; i < nw; i++) workers.push(new Worker(url)); await Promise.race([Promise.all(workers.map(w => new Promise((ok, no) => { w.onerror = no; w.onmessage = ok; w.postMessage({ data: this.data }); }))), new Promise((_, no) => setTimeout(no, 6000))]); } catch (e) { workers.forEach(w => w.terminate()); workers.length = 0; }
    this.workers = workers.length;
    const pool = async (kind, put, p0, p1) => { const size = kind === 'sun' ? 8192 : 768; let next = 0, done = 0;
      if (!workers.length) { let t0 = performance.now(); for (let a = 0; a < np; a += 256) { put(this.K.job(kind, a, Math.min(np, a + 256)), a); if (performance.now() - t0 > 30) { progress(lerp(p0, p1, a / np)); await nextFrame(); t0 = performance.now(); } } return; }
      await Promise.all(workers.map(w => new Promise((ok, no) => { const go = () => { if (next >= np) return ok(); const a = next; next = Math.min(np, a + size); w.postMessage({ kind, a, b: next }); }; w.onerror = no; w.onmessage = e => { put(e.data.r, e.data.a); done += size; progress(lerp(p0, p1, Math.min(1, done / np))); go(); }; go(); }))); };
    await pool('sun', (r, a) => sun.set(r, a), 0, .08); this.K.setSun(sun, this.pt); await Promise.all(workers.map(w => new Promise(ok => { w.onmessage = ok; w.postMessage({ sun, pt: this.pt }); })));
    const sun2 = new Float32Array(np); await pool('gather', (r, a) => { for (let i = 0; i < r.length / 11; i++) { for (let e = 0; e < 4; e++) res[(a + i) * 4 + e] = r[i * 11 + e]; sun2[a + i] = r[i * 11 + 4]; for (let e = 0; e < 6; e++) ext[(a + i) * 6 + e] = r[i * 11 + 5 + e]; } }, .08, .95); workers.forEach(w => w.terminate());
    // soften across neighbouring cells of equal facing
    const sm = new Float32Array(np * 4), ss = new Float32Array(np), sl = new Float32Array(np * 3), pts = this.data.pts, NB = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
    for (let p = 0; p < np; p++) { const i = pts[p * 3], c = cellOf[i], k = i * 3; let w = 2, s = sun2[p] * 2; const o = [res[p * 4] * 2, res[p * 4 + 1] * 2, res[p * 4 + 2] * 2, res[p * 4 + 3] * 2], L = [ext[p * 6] * 4, ext[p * 6 + 1] * 4, ext[p * 6 + 2] * 4]; let wl = 4; for (const [x, y, z] of NB) { const q = this.map.get(this.key(P[k] + x * c, P[k + 1] + y * c, P[k + 2] + z * c, c, N[k], N[k + 1], N[k + 2])); if (q === undefined) continue; w += .7; for (let e = 0; e < 4; e++) o[e] += res[q * 4 + e] * .7; s += sun2[q] * .7; wl += .5; for (let e = 0; e < 3; e++) L[e] += ext[q * 6 + e] * .5; } for (let e = 0; e < 4; e++) sm[p * 4 + e] = o[e] / w; ss[p] = s / w; for (let e = 0; e < 3; e++) sl[p * 3 + e] = L[e] / wl; }
    for (const it of this.items) { const n = it.geo.attributes.position.count, b = new Float32Array(n * 4), s = new Float32Array(n * 4), d = new Int8Array(n * 4); for (let k = 0; k < n; k++) { const p = this.pt[it.start + k]; for (let e = 0; e < 4; e++) b[k * 4 + e] = sm[p * 4 + e]; s[k * 4] = ss[p]; for (let e = 0; e < 3; e++) { s[k * 4 + 1 + e] = sl[p * 3 + e]; d[k * 4 + e] = Math.round(ext[p * 6 + 3 + e] * 127); } } it.bake = b; it.lit = s; it.dir = d; }
    progress(1);
  }
}
// A bounding tree with the same memory layout as three-mesh-bvh, for threads that have no library: split at the best of 12 slices of the longest axis
function growTree(P, I) {
  const nt = I.length / 3, C = new Float32Array(nt * 3), B = new Float32Array(nt * 6), ord = new Uint32Array(nt); for (let t = 0; t < nt; t++) { ord[t] = t; for (let e = 0; e < 3; e++) { const a = P[I[t * 3] * 3 + e], b = P[I[t * 3 + 1] * 3 + e], c = P[I[t * 3 + 2] * 3 + e], lo = Math.min(a, b, c), hi = Math.max(a, b, c); B[t * 6 + e] = lo; B[t * 6 + 3 + e] = hi; C[t * 3 + e] = (lo + hi) / 2; } }
  let buf = new ArrayBuffer(Math.ceil(nt / 2 + 64) * 64), f = new Float32Array(buf), u = new Uint32Array(buf), h = new Uint16Array(buf), n = 0; const BN = 12, cnt = new Int32Array(BN), bb = new Float32Array(BN * 6), rb = new Float32Array(BN), area = (b, o) => { const x = b[o + 3] - b[o], y = b[o + 4] - b[o + 1], z = b[o + 5] - b[o + 2]; return x < 0 ? 0 : x * y + y * z + z * x; }, grow = (b, o, a, q) => { for (let e = 0; e < 3; e++) { if (a[q + e] < b[o + e]) b[o + e] = a[q + e]; if (a[q + 3 + e] > b[o + 3 + e]) b[o + 3 + e] = a[q + 3 + e]; } };
  const make = (lo, hi) => { const id = n; n += 8; if (n + 16 > f.length) { const nb = new ArrayBuffer(buf.byteLength * 2); new Uint8Array(nb).set(new Uint8Array(buf)); buf = nb; f = new Float32Array(buf); u = new Uint32Array(buf); h = new Uint16Array(buf); }
    const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], c = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = lo; i < hi; i++) { const t = ord[i]; grow(b, 0, B, t * 6); for (let e = 0; e < 3; e++) { const v = C[t * 3 + e]; if (v < c[e]) c[e] = v; if (v > c[3 + e]) c[3 + e] = v; } } for (let e = 0; e < 3; e++) { f[id + e] = b[e] - 1e-4; f[id + 3 + e] = b[e + 3] + 1e-4; }
    const s = [c[3] - c[0], c[4] - c[1], c[5] - c[2]], ax = s[0] > s[1] ? (s[0] > s[2] ? 0 : 2) : s[1] > s[2] ? 1 : 2; let mid = -1; if (hi - lo > 6 && s[ax] > 1e-6) { cnt.fill(0); for (let i = 0; i < BN; i++) { bb.fill(1e9, i * 6, i * 6 + 3); bb.fill(-1e9, i * 6 + 3, i * 6 + 6); } const k = BN * .9999 / s[ax]; for (let i = lo; i < hi; i++) { const t = ord[i], q = Math.floor((C[t * 3 + ax] - c[ax]) * k); cnt[q]++; grow(bb, q * 6, B, t * 6); }
      const r = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; let m = 0; for (let i = BN - 1; i > 0; i--) { grow(r, 0, bb, i * 6); m += cnt[i]; rb[i] = area(r, 0) * m; } const l = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; let best = 1e30, at = 0; m = 0; for (let i = 0; i < BN - 1; i++) { grow(l, 0, bb, i * 6); m += cnt[i]; if (!m || m === hi - lo) continue; const w = area(l, 0) * m + rb[i + 1]; if (w < best) { best = w; at = i; } }
      let a = lo, e = hi - 1; while (a <= e) { const t = ord[a]; if (Math.floor((C[t * 3 + ax] - c[ax]) * k) <= at) a++; else { ord[a] = ord[e]; ord[e--] = t; } } mid = a > lo && a < hi ? a : (lo + hi) >> 1; } else if (hi - lo > 60) mid = (lo + hi) >> 1;
    if (mid < 0) { u[id + 6] = lo; h[id * 2 + 14] = hi - lo; h[id * 2 + 15] = 0xffff; } else { make(lo, mid); const r = make(mid, hi); u[id + 6] = r; u[id + 7] = ax; } return id; };
  make(0, nt); const J = new Uint32Array(nt * 3); for (let i = 0; i < nt; i++) for (let e = 0; e < 3; e++) J[i * 3 + e] = I[ord[i] * 3 + e]; return { index: J, roots: [buf.slice(0, n * 4)] };
}
