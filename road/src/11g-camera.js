// =====================================================================
// 11g. CAMERA: a slow, heavy crane that keeps the courier in a composed picture
// =====================================================================
const damp = (o, k, target, T, dt) => { const w = 2 / T, x = w * dt, e = 1 / (1 + x + .48 * x * x + .235 * x * x * x), c = o[k] - target, v = o['v' + k] || 0, t = (v + w * c) * dt; o['v' + k] = (v - w * t) * e; o[k] = target + (c + t) * e; };
class Rig {
  constructor(m) { this.m = m; this.s = { x: 0, y: 0, z: 0, d: 1, p: 0, ax: 0, az: 0 }; this.a = { ...this.s }; this.moved = 0; this.kk = { x: 0, z: 0, vx: 0, vz: 0, ox: 0, oz: 0, t: 0 }; this.goal = {}; this.aim(1.6); Object.assign(this.s, this.goal); this.s.ax = this.s.az = 0; Object.assign(this.a, this.s); this.shown = { ...this.s }; }
  aim(asp) {                                                      // where the picture wants to be, from where the courier stands
    const C = CONFIG.camera, m = this.m, g = this.goal; let d = 1, p = 0, ox = 0, oz = 0, oy = 0, sum = 0; const free = this.moved;
    const push = (k, dist, pitch, fwd, right, up) => { sum += k; d += (dist - 1) * k; p += pitch * k; ox += (-fwd + right) * Math.SQRT1_2 * k; oz += (-fwd - right) * Math.SQRT1_2 * k; oy += up * k; };
    for (const z of CONFIG.views) { const q = Math.hypot(m.p.x - z.x, m.p.z - z.z); push((1 - sstep(z.r * .45, z.r, q)) * free, z.dist, z.pitch, z.fwd, z.right, z.up || 0); if (z.tallView && asp < 1.2) { const v = z.tallView, k = (1 - sstep(z.r * .45, z.r, q)) * free * sstep(1.2, .7, asp); d += v.dist * k; ox += v.right * Math.SQRT1_2 * k; oz -= v.right * Math.SQRT1_2 * k; oy += v.up * k; ox += (z.x - m.p.x) * v.hold * k; oz += (z.z - m.p.z) * v.hold * k; } if (z.hold) { const [tx, tz] = z.to || [z.x, z.z], h = z.hold * (1 - sstep(z.r * .45, z.r, Math.hypot(m.p.x - z.x, m.p.z - z.z))) * (z.tall ? 1 : Math.min(1, asp / 1.5)) * free; ox += (tx - m.p.x) * h; oz += (tz - m.p.z) * h; } }
    // in a fight the picture makes room for whoever is hunting the courier
    if (this.D && this.D.heat > .01) { let x = 0, z = 0, n = 0; for (const e of this.D.foes) if (e.awake) { const w = 1 - sstep(3.5, 6, Math.hypot(e.p.x - m.p.x, e.p.z - m.p.z)); x += (e.p.x - m.p.x) * w; z += (e.p.z - m.p.z) * w; n += w; } const k = this.D.heat * .34 / Math.max(1, n); ox += clamp(x * k, -1, 1); oz += clamp(z * k, -1, 1); d *= 1 + (asp < 1.5 ? .05 - .29 * clamp((Math.min(2.3, 1.5 / asp) - 1) / 1.3) : .05) * this.D.heat; }   // and on a phone held upright it steps closer
    const px = m.p.x, pz = m.p.z, wide = asp >= 1 ? 1 : 0, B = CONFIG.follow, T = C.target;
    // whatever a view asks for, the courier stays well inside the frame
    { const nr = asp < 1.5 ? Math.min(2.3, 1.5 / asp) : 1, half = B.dist * d * nr ** .38 * Math.tan(C.fov * Math.PI / 360) * asp * .62, r = (ox - oz) * Math.SQRT1_2, c = clamp(r, -half, half) - r; ox += c * Math.SQRT1_2; oz -= c * Math.SQRT1_2; }
    // the opening picture is held until the first steps, then the crane lets go of it
    g.x = lerp(lerp(HERO_POS.x + 1.9, T[0], wide), px + ox + B.fx, free); g.y = lerp(T[1], m.y + B.fy + oy, free); g.z = lerp(lerp(HERO_POS.z - 3.3, T[2], wide), pz + oz + B.fz, free); const nar = asp < 1.5 ? Math.min(2.3, 1.5 / asp) : 1; g.d = lerp(C.dist * nar ** .55, B.dist * d * nar ** .38, free);       // narrow screens step back, less once the courier leads
    g.p = lerp(C.pitch, B.pitch + p, free); if (this.over) this.over(g, asp, nar); return g;
  }
  snap(asp) { Object.assign(this.s, this.aim(asp)); this.s.ax = this.s.az = 0; Object.assign(this.a, this.s); }
  step(dt, asp) { this.jolt(dt); const m = this.m, s = this.s, B = CONFIG.follow; Object.assign(this.a, s); if (m.travel > .3) this.moved = Math.min(1, this.moved + dt / 1.8); const e = this.moved, k = this.moved; this.moved = k * k * (3 - 2 * k); const g = this.aim(asp); this.moved = e; const la = m.sp > .3 ? B.ahead / CONFIG.move.run : 0; damp(s, 'ax', m.vx * la, .95, dt); damp(s, 'az', m.vz * la, .95, dt); damp(s, 'x', g.x + s.ax * k, .34, dt); damp(s, 'z', g.z + s.az * k, .34, dt); damp(s, 'y', g.y, .60, dt); damp(s, 'd', g.d, 1.5, dt); damp(s, 'p', g.p, 1.5, dt); }
  // a blow pushes the crane along its direction and it swings back; being hurt adds a short tremble
  kick(dx, dz, k, shake) { const q = CONFIG.feel.shake, K = this.kk; K.vx += dx * k * 34 * q; K.vz += dz * k * 34 * q; K.t = Math.min(1, K.t + shake); }
  jolt(dt) { const K = this.kk, w = 30, z = .62; K.ox = K.x; K.oz = K.z; K.vx += (-K.x * w * w - 2 * z * w * K.vx) * dt; K.vz += (-K.z * w * w - 2 * z * w * K.vz) * dt; K.x += K.vx * dt; K.z += K.vz * dt; K.t = Math.max(0, K.t - dt * 3.4); }
  show(k) { for (const n of ['x', 'y', 'z', 'd', 'p']) this.shown[n] = lerp(this.a[n], this.s[n], k); const K = this.kk, t = K.t * K.t * .085 * CONFIG.feel.shake, q = time * 27, r = Math.SQRT1_2, a = t * noise3(q, 1, 4), b = t * noise3(q, 7, 9); this.shown.x += lerp(K.ox, K.x, k) + a * r; this.shown.z += lerp(K.oz, K.z, k) - a * r; this.shown.y += b; return this.shown; }
}
