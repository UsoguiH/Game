// =====================================================================
// 5b. A POCKET MATHS KIT FOR THE WORKERS
//    The other zones are carved, baked and measured in background threads
//    while the courier explores the first one. Those threads get the kit
//    below instead of the whole of three.js, so they need no network.
//    Names and results match three.js exactly (tools/check-mini.mjs).
// =====================================================================
const MINI = (() => {
  class Vector3 {
    constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; }
    set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; } setY(y) { this.y = y; return this; } copy(v) { return this.set(v.x, v.y, v.z); } clone() { return new Vector3(this.x, this.y, this.z); }
    add(v) { return this.set(this.x + v.x, this.y + v.y, this.z + v.z); } sub(v) { return this.set(this.x - v.x, this.y - v.y, this.z - v.z); } subVectors(a, b) { return this.set(a.x - b.x, a.y - b.y, a.z - b.z); }
    addScaledVector(v, s) { return this.set(this.x + v.x * s, this.y + v.y * s, this.z + v.z * s); } multiplyScalar(s) { return this.set(this.x * s, this.y * s, this.z * s); }
    dot(v) { return this.x * v.x + this.y * v.y + this.z * v.z; } lengthSq() { return this.dot(this); } length() { return Math.sqrt(this.lengthSq()); } normalize() { return this.multiplyScalar(1 / (this.length() || 1)); } distanceTo(v) { return Math.hypot(this.x - v.x, this.y - v.y, this.z - v.z); }
    crossVectors(a, b) { return this.set(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); } lerp(v, t) { return this.set(this.x + (v.x - this.x) * t, this.y + (v.y - this.y) * t, this.z + (v.z - this.z) * t); }
    applyMatrix3(m) { const e = m.elements, { x, y, z } = this; return this.set(e[0] * x + e[3] * y + e[6] * z, e[1] * x + e[4] * y + e[7] * z, e[2] * x + e[5] * y + e[8] * z); }
    applyMatrix4(m) { const e = m.elements, { x, y, z } = this, w = 1 / (e[3] * x + e[7] * y + e[11] * z + e[15]); return this.set((e[0] * x + e[4] * y + e[8] * z + e[12]) * w, (e[1] * x + e[5] * y + e[9] * z + e[13]) * w, (e[2] * x + e[6] * y + e[10] * z + e[14]) * w); }
    setFromMatrixPosition(m) { const e = m.elements; return this.set(e[12], e[13], e[14]); } fromBufferAttribute(a, i) { return this.fromArray(a.array, i * 3); } fromArray(a, i = 0) { return this.set(a[i], a[i + 1], a[i + 2]); }
  }
  class Euler { constructor(x = 0, y = 0, z = 0, order = 'XYZ') { this.x = x; this.y = y; this.z = z; this.order = order; } }
  class Quaternion { constructor(x = 0, y = 0, z = 0, w = 1) { this.x = x; this.y = y; this.z = z; this.w = w; }
    setFromEuler(e) { const c1 = Math.cos(e.x / 2), c2 = Math.cos(e.y / 2), c3 = Math.cos(e.z / 2), s1 = Math.sin(e.x / 2), s2 = Math.sin(e.y / 2), s3 = Math.sin(e.z / 2); if (e.order !== 'YXZ') throw Error('order'); this.x = s1 * c2 * c3 + c1 * s2 * s3; this.y = c1 * s2 * c3 - s1 * c2 * s3; this.z = c1 * c2 * s3 - s1 * s2 * c3; this.w = c1 * c2 * c3 + s1 * s2 * s3; return this; } }
  class Matrix4 {
    constructor() { this.elements = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; }
    compose(p, q, s) { const te = this.elements, x = q.x, y = q.y, z = q.z, w = q.w, x2 = x + x, y2 = y + y, z2 = z + z, xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2, sx = s.x, sy = s.y, sz = s.z;
      te[0] = (1 - (yy + zz)) * sx; te[1] = (xy + wz) * sx; te[2] = (xz - wy) * sx; te[3] = 0; te[4] = (xy - wz) * sy; te[5] = (1 - (xx + zz)) * sy; te[6] = (yz + wx) * sy; te[7] = 0; te[8] = (xz + wy) * sz; te[9] = (yz - wx) * sz; te[10] = (1 - (xx + yy)) * sz; te[11] = 0; te[12] = p.x; te[13] = p.y; te[14] = p.z; te[15] = 1; return this; }
    makeRotationFromEuler(e) { return this.compose(new Vector3(), new Quaternion().setFromEuler(e), new Vector3(1, 1, 1)); } makeScale(x, y, z) { this.elements = [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1]; return this; }
    determinant() { const e = this.elements; return e[0] * (e[5] * e[10] - e[6] * e[9]) - e[4] * (e[1] * e[10] - e[2] * e[9]) + e[8] * (e[1] * e[6] - e[2] * e[5]); }
  }
  class Matrix3 { constructor() { this.elements = [1, 0, 0, 0, 1, 0, 0, 0, 1]; }
    getNormalMatrix(m) { const e = m.elements, a = e[0], b = e[4], c = e[8], d = e[1], f = e[5], g = e[9], h = e[2], i = e[6], j = e[10], A = f * j - g * i, B = g * h - d * j, C = d * i - f * h, k = 1 / (a * A + b * B + c * C); this.elements = [A * k, (c * i - b * j) * k, (b * g - c * f) * k, B * k, (a * j - c * h) * k, (c * d - a * g) * k, C * k, (b * h - a * i) * k, (a * f - b * d) * k]; return this; } }
  // Catmull-Rom through points, sampled by parameter or by arc length
  class CatmullRomCurve3 {
    constructor(points = [], closed = false, type = 'centripetal', tension = .5) { Object.assign(this, { points, closed, type, tension }); }
    getPoint(t) { const P = this.points, l = P.length, p = (l - (this.closed ? 0 : 1)) * t; let i = Math.floor(p), w = p - i; if (this.closed) i += i > 0 ? 0 : (Math.floor(Math.abs(i) / l) + 1) * l; else if (w === 0 && i === l - 1) { i = l - 2; w = 1; }
      const p0 = this.closed || i > 0 ? P[(i - 1) % l] : new Vector3().subVectors(P[0], P[1]).add(P[0]), p1 = P[i % l], p2 = P[(i + 1) % l], p3 = this.closed || i + 2 < l ? P[(i + 2) % l] : new Vector3().subVectors(P[l - 1], P[l - 2]).add(P[l - 1]), o = new Vector3();
      const D2 = (a, b) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2, cub = (a, b, ta, tb) => { const c2 = -3 * a + 3 * b - 2 * ta - tb, c3 = 2 * a - 2 * b + ta + tb; return a + ta * w + c2 * w * w + c3 * w * w * w; };
      if (this.type === 'catmullrom') { for (const k of ['x', 'y', 'z']) o[k] = cub(p1[k], p2[k], this.tension * (p2[k] - p0[k]), this.tension * (p3[k] - p1[k])); return o; }
      let d0 = Math.pow(D2(p0, p1), .25), d1 = Math.pow(D2(p1, p2), .25), d2 = Math.pow(D2(p2, p3), .25); if (d1 < 1e-4) d1 = 1; if (d0 < 1e-4) d0 = d1; if (d2 < 1e-4) d2 = d1;
      for (const k of ['x', 'y', 'z']) { let t1 = (p1[k] - p0[k]) / d0 - (p2[k] - p0[k]) / (d0 + d1) + (p2[k] - p1[k]) / d1, t2 = (p2[k] - p1[k]) / d1 - (p3[k] - p1[k]) / (d1 + d2) + (p3[k] - p2[k]) / d2; o[k] = cub(p1[k], p2[k], t1 * d1, t2 * d1); } return o; }
    getPoints(n) { return Array.from({ length: n + 1 }, (_, i) => this.getPoint(i / n)); }
    getLengths() { if (this.L) return this.L; const L = [0]; let last = this.getPoint(0), s = 0; for (let i = 1; i <= 200; i++) { const c = this.getPoint(i / 200); s += c.distanceTo(last); L.push(s); last = c; } return this.L = L; } getLength() { return this.getLengths()[200]; }
    getPointAt(u) { const L = this.getLengths(), T = u * L[200]; let lo = 0, hi = 200, i; while (lo <= hi) { i = Math.floor(lo + (hi - lo) / 2); const c = L[i] - T; if (c < 0) lo = i + 1; else if (c > 0) hi = i - 1; else { hi = i; break; } } i = hi; if (L[i] === T) return this.getPoint(i / 200); return this.getPoint((i + (T - L[i]) / (L[i + 1] - L[i])) / 200); }
    getSpacedPoints(n) { return Array.from({ length: n + 1 }, (_, i) => this.getPointAt(i / n)); }
  }
  class IcosahedronGeometry { constructor(radius, detail) { const t = (1 + Math.sqrt(5)) / 2, V = [-1, t, 0, 1, t, 0, -1, -t, 0, 1, -t, 0, 0, -1, t, 0, 1, t, 0, -1, -t, 0, 1, -t, t, 0, -1, t, 0, 1, -t, 0, -1, -t, 0, 1], I = [0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1], out = [], N = detail + 1, at = k => new Vector3().fromArray(V, I[k] * 3);
      for (let f = 0; f < I.length; f += 3) { const a = at(f), b = at(f + 1), c = at(f + 2), v = []; for (let i = 0; i <= N; i++) { v[i] = []; const aj = a.clone().lerp(c, i / N), bj = b.clone().lerp(c, i / N), r = N - i; for (let j = 0; j <= r; j++) v[i][j] = j === 0 && i === N ? aj : aj.clone().lerp(bj, j / r); } for (let i = 0; i < N; i++) for (let j = 0; j < 2 * (N - i) - 1; j++) { const k = Math.floor(j / 2); for (const q of j % 2 === 0 ? [v[i][k + 1], v[i + 1][k], v[i][k]] : [v[i][k + 1], v[i + 1][k + 1], v[i + 1][k]]) { const n = q.clone().normalize().multiplyScalar(radius); out.push(n.x, n.y, n.z); } } }
      this.attributes = { position: { array: new Float32Array(out), count: out.length / 3 } }; } }
  return { Vector3, Euler, Quaternion, Matrix3, Matrix4, CatmullRomCurve3, IcosahedronGeometry };
})();
