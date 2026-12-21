// Characters: compact skinned meshes, clip sampling, procedural layers (hunch, IK weapon arcs) and cloth.
import * as THREE from 'three';
import { patch } from './engine.js';

const V3 = THREE.Vector3, QT = THREE.Quaternion, M4 = THREE.Matrix4;
const B = {}; ['hips', 'spine1', 'spine2', 'spine3', 'neck', 'head', 'shoulderL', 'uparmL', 'foarmL', 'handL', 'thighL', 'shinL', 'footL', 'toeL', 'shoulderR', 'uparmR', 'foarmR', 'handR', 'thighR', 'shinR', 'footR', 'toeR'].forEach((n, i) => B[n] = i);
export { B };
const NB = 22, v1 = new V3(), v2 = new V3(), v3 = new V3(), v4 = new V3(), q1 = new QT(), q2 = new QT(), q3 = new QT(), m1 = new M4();
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, smooth = t => t * t * (3 - 2 * t);
export { clamp, lerp, smooth };

export class Rig {
  constructor(j, bin, anim, tex, tint) {
    this.j = j; const n = j.nv; let o = 0; const g = this.geo = new THREE.BufferGeometry(); const F = c => { const a = new Float32Array(bin, o, n * c); o += n * c * 4; return a; };
    g.setAttribute('position', new THREE.BufferAttribute(F(3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(F(3), 3)); g.setAttribute('uv', new THREE.BufferAttribute(F(2), 2));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint8Array(bin, o, n * 4), 4)); o += n * 4; g.setAttribute('skinWeight', new THREE.BufferAttribute(new Uint8Array(bin, o, n * 4), 4, true)); o += n * 4; g.setIndex(new THREE.BufferAttribute(new Uint32Array(bin, o, j.ni), 1));
    this.J = j.J.map(p => new V3(...p)); this.par = j.par.map(p => p === null ? -1 : j.bones.indexOf(p)); this.off = this.J.map((p, i) => this.par[i] < 0 ? p.clone() : p.clone().sub(this.J[this.par[i]]));
    this.inv = this.J.map(p => new M4().makeTranslation(-p.x, -p.y, -p.z)); this.tex = tex; this.clips = {};
    for (const [k, c] of Object.entries(j.clips)) this.clips[k] = { n: c.n, dur: c.dur, q: new Int16Array(anim, c.off, c.n * NB * 4), h: new Float32Array(anim.slice(c.off + c.n * NB * 8, c.off + c.n * NB * 8 + c.n * 12)) };
    const s = this; this.arm = ['L', 'R'].map(S => { const u = B['uparm' + S], f = B['foarm' + S], h = B['hand' + S], a = s.J[f].clone().sub(s.J[u]), b = s.J[h].clone().sub(s.J[f]); const hinge = a.clone().cross(b).normalize(), G = j.grip[S], d = new V3(...G.dir).normalize(), e = b.clone().normalize(); e.addScaledVector(d, -e.dot(d)).normalize(); return { u, f, h, sh: B['shoulder' + S], a: a.length(), b: b.length(), bu: basis(a.clone().normalize(), hinge), bf: basis(b.clone().normalize(), hinge), bg: basis(d, e), gp: new V3(...G.pos), d, e }; });
    this.reach = this.arm[1].a + this.arm[1].b;
  }
  material(o = {}) { const m = new THREE.MeshStandardMaterial({ map: this.tex.c, normalMap: this.tex.n, roughnessMap: this.tex.o, metalnessMap: this.tex.o, aoMap: this.tex.o, roughness: 1, metalness: 1, ...o.mat }); m.normalScale.set(1.25, 1.25); return patch(m, { rim: .55, ...o }); }
}
function basis(d, h) { const z = h.clone().addScaledVector(d, -h.dot(d)).normalize(), y = z.clone().cross(d); return new QT().setFromRotationMatrix(new M4().makeBasis(d, y, z)); }
const _x = new V3(), _y = new V3(), _z = new V3();
function basisTo(out, d, h) { _x.copy(d); _z.copy(h).addScaledVector(d, -h.dot(d)); if (_z.lengthSq() < 1e-8) _z.set(0, 1, .01); _z.normalize(); _y.copy(_z).cross(_x); return out.setFromRotationMatrix(m1.makeBasis(_x, _y, _z)); }

export class Pose {
  constructor() { this.q = new Float32Array(NB * 4); this.h = new V3(0, 1, 0); }
  sample(c, t, loop = true) {
    let f = t / c.dur * (c.n - 1); f = loop ? ((f % (c.n - 1)) + c.n - 1) % (c.n - 1) : clamp(f, 0, c.n - 1.001); const i = f | 0, a = f - i, A = c.q, o = i * NB * 4, p = Math.min(i + 1, c.n - 1) * NB * 4, Q = this.q;
    for (let k = 0; k < NB * 4; k += 4) { let x = lerp(A[o + k], A[p + k], a), y = lerp(A[o + k + 1], A[p + k + 1], a), z = lerp(A[o + k + 2], A[p + k + 2], a), w = lerp(A[o + k + 3], A[p + k + 3], a); const l = 1 / (Math.hypot(x, y, z, w) || 1); Q[k] = x * l; Q[k + 1] = y * l; Q[k + 2] = z * l; Q[k + 3] = w * l; }
    const H = c.h, n = Math.min(i + 1, c.n - 1); this.h.set(lerp(H[i * 3], H[n * 3], a), lerp(H[i * 3 + 1], H[n * 3 + 1], a), lerp(H[i * 3 + 2], H[n * 3 + 2], a)); return this;
  }
  blend(p, w, mask) { if (w <= 0) return this; const Q = this.q, P = p.q; for (let b = 0; b < NB; b++) { const m = mask ? w * mask[b] : w; if (m <= 0) continue; const k = b * 4; let d = Q[k] * P[k] + Q[k + 1] * P[k + 1] + Q[k + 2] * P[k + 2] + Q[k + 3] * P[k + 3]; const s = d < 0 ? -m : m, r = 1 - m; let x = Q[k] * r + P[k] * s, y = Q[k + 1] * r + P[k + 1] * s, z = Q[k + 2] * r + P[k + 2] * s, u = Q[k + 3] * r + P[k + 3] * s; d = 1 / (Math.hypot(x, y, z, u) || 1); Q[k] = x * d; Q[k + 1] = y * d; Q[k + 2] = z * d; Q[k + 3] = u * d; } if (!mask || mask[0]) this.h.lerp(p.h, w); return this; }
}
export const UPPER = new Float32Array(NB).fill(0); for (const k in B) if (!/hips|thigh|shin|foot|toe/.test(k)) UPPER[B[k]] = 1; UPPER[B.spine1] = .5;
const FEET = [B.footL, B.footR, B.toeL, B.toeR], FT = { [B.footL]: 1, [B.footR]: -1 };
const tmpP = new Pose(), tmpP2 = new Pose();

// ---- weapon arcs. h: hand target in reach units relative to the chest (x right, y up, z forward); d: blade direction; yaw/pit: torso twist
const K = (t, h, d, yaw = 0, pit = 0, x = {}) => ({ t, h, d, yaw, pit, ...x });
export const ARCS = {
  guard: [K(0, [.34, -.42, .42], [-.18, .72, .66], -.28, .04)],
  slashA: [K(0, [.34, -.3, .4], [-.2, .8, .5], -.3), K(.26, [.62, .34, -.12], [.45, .62, -.65], -.85, -.06), K(.40, [.52, .12, .62], [.62, .1, .78], -.1, .12), K(.50, [-.08, -.08, .86], [-.35, -.06, .94], .5, .2), K(.62, [-.52, -.3, .5], [-.95, -.22, .1], .92, .2), K(.8, [-.5, -.36, .36], [-.9, .1, .1], .8, .12), K(1, [.3, -.4, .42], [-.18, .72, .66], -.1)],
  slashB: [K(0, [-.45, -.3, .4], [-.85, .2, .2], .75, .1), K(.24, [-.62, .16, .2], [-.7, .5, -.5], 1.0, .02), K(.40, [-.32, .06, .74], [-.62, .06, .78], .4, .12), K(.50, [.3, .04, .84], [.5, .05, .86], -.3, .14), K(.62, [.78, .02, .26], [.96, .12, -.2], -.85, .1), K(.8, [.66, -.12, .1], [.8, .4, -.3], -.7, .06), K(1, [.34, -.4, .42], [-.18, .72, .66], -.28)],
  slam: [K(0, [.4, -.1, .3], [.1, .9, .1], -.4), K(.34, [.24, .82, -.06], [.05, .34, -.94], -.3, -.26, { y: .02, two: 1 }), K(.46, [.12, .66, .52], [0, .72, .7], -.05, .1, { two: 1 }), K(.56, [.04, -.14, .84], [0, -.12, 1], .1, .52, { y: -.12, two: 1 }), K(.68, [.04, -.42, .72], [0, -.42, .9], .12, .6, { y: -.16, two: 1 }), K(.84, [.08, -.42, .66], [0, -.2, .95], .05, .4, { y: -.1, two: 1 }), K(1, [.34, -.42, .42], [-.18, .72, .66], -.28)],
  thrust: [K(0, [.34, -.3, .3], [0, .3, .95], -.4), K(.3, [.5, -.16, -.3], [-.1, .1, 1], -1.0, 0), K(.46, [.1, .0, .97], [0, .02, 1], .5, .18), K(.62, [.08, -.02, .95], [0, .02, 1], .5, .18), K(1, [.34, -.42, .42], [-.18, .72, .66], -.28)],
  chop: [K(0, [.45, -.1, .3], [.2, .9, .2], -.35), K(.42, [.5, .74, -.1], [.3, .5, -.8], -.8, -.2), K(.56, [.3, .4, .7], [.1, .6, .8], -.1, .2), K(.66, [-.16, -.26, .8], [-.4, -.4, .8], .55, .45), K(.8, [-.34, -.44, .56], [-.7, -.4, .5], .7, .45), K(1, [.4, -.25, .4], [.1, .9, .3], -.35)],
  raised: [K(0, [.66, .52, .1], [.10, .96, .22], -.45, .1)],
  low: [K(0, [.18, -.36, .56], [-.62, .42, .66], -.35, .12)],
};
const hermite = (a, b, c, d, t) => .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
export function arcAt(A, t, o) {
  if (A.length === 1) { const k = A[0]; o.h.set(...k.h); o.d.set(...k.d).normalize(); o.yaw = k.yaw; o.pit = k.pit; o.y = k.y || 0; o.two = k.two || 0; return o; }
  let i = 0; while (i < A.length - 2 && t > A[i + 1].t) i++; const a = A[Math.max(0, i - 1)], b = A[i], c = A[i + 1], d = A[Math.min(A.length - 1, i + 2)], u = clamp((t - b.t) / (c.t - b.t)), H = (f, k) => hermite(f(a)[k], f(b)[k], f(c)[k], f(d)[k], u);
  o.h.set(H(z => z.h, 0), H(z => z.h, 1), H(z => z.h, 2)); o.d.set(H(z => z.d, 0), H(z => z.d, 1), H(z => z.d, 2)).normalize(); o.yaw = hermite(a.yaw, b.yaw, c.yaw, d.yaw, u); o.pit = hermite(a.pit, b.pit, c.pit, d.pit, u); o.y = lerp(b.y || 0, c.y || 0, u); o.two = lerp(b.two || 0, c.two || 0, u); return o;
}
export const mkArc = () => ({ h: new V3(), d: new V3(0, 1, 0), yaw: 0, pit: 0, y: 0, two: 0 });

export class Actor {
  constructor(rig, mat, scale = 1) {
    this.rig = rig; this.g = new THREE.Group(); this.g.scale.setScalar(scale); this.scale = scale; this.bones = rig.J.map((_, i) => { const b = new THREE.Bone(); b.position.copy(rig.off[i]); return b; }); rig.par.forEach((p, i) => p >= 0 && this.bones[p].add(this.bones[i]));
    this.mat = mat; this.mesh = new THREE.SkinnedMesh(rig.geo, mat); this.mesh.add(this.bones[0]); this.mesh.bind(new THREE.Skeleton(this.bones, rig.inv), new M4()); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.g.add(this.mesh);
    this.pose = new Pose(); this.W = rig.J.map(() => new QT()); this.P = rig.J.map(() => new V3()); this.L = rig.J.map(() => new QT()); this.t = Math.random() * 3; this.ph = Math.random(); this.arc = mkArc(); this.lastH = new V3(); this.edge = new V3(0, 0, 1);
    this.m = { armW: 0, twist: 0, pitch: 0, hunch: 0, headYaw: 0, headPitch: 0, dy: 0, wide: 0, leftW: 0, lh: new V3(-.42, -.36, .34), roll: 0, lean: 0 };
  }
  hold(obj, side = 'R') { const a = this.rig.arm[side === 'R' ? 1 : 0], h = new THREE.Group(); h.position.copy(a.gp); h.quaternion.copy(basis(a.d, a.e)); const f = new THREE.Group(); f.rotation.z = -Math.PI / 2; h.add(f); f.add(obj); this.bones[a.h].add(h); return h; } // model +Y -> grip dir, +X -> -edge
  attach(obj, bone, p, r) { const w = new THREE.Group(); w.position.set(...p).sub(this.rig.J[bone]); if (r) w.rotation.set(...r); w.add(obj); this.bones[bone].add(w); return w; }
  /** locomotion: base clip + speed-matched walk/jog/sprint, phase-locked */
  locomote(dt, sp, clips = ['idle', 'walk', 'jog', 'sprint'], v = [0, 1.5, 3.6, 6.2], rate = 1) {
    const C = this.rig.clips, S = this.scale * this.rig.J[0].y / .95; sp /= S; this.t += dt * rate; let i = 0; while (i < 2 && sp > v[i + 1]) i++; const w = clamp((sp - v[i]) / (v[i + 1] - v[i])); const a = C[clips[i]], b = C[clips[i + 1]];
    const da = i === 0 ? b.dur : a.dur * clamp(v[i] / Math.max(sp, .3), .6, 1.6), db = b.dur * clamp(v[i + 1] / Math.max(sp, .3), .7, 1.8); this.ph = (this.ph + dt / lerp(da, db, w)) % 1;
    if (i === 0) this.pose.sample(a, this.t); else this.pose.sample(a, this.ph * a.dur); if (w > .001) this.pose.blend(tmpP.sample(b, this.ph * b.dur), w); return this.pose;
  }
  layer(clip, t, w, loop = false, mask) { this.pose.blend(tmpP2.sample(this.rig.clips[clip], t, loop), w, mask); }
  solve(dt) {
    const r = this.rig, { W, P, L, m, pose } = this, Q = pose.q, right = v4.set(-1, 0, 0);
    for (let i = 0; i < NB; i++) {
      const p = r.par[i], k = i * 4; q1.set(Q[k], Q[k + 1], Q[k + 2], Q[k + 3]);
      if (p < 0) { W[i].copy(q1); P[i].copy(pose.h); P[i].y += m.dy; if (m.lean) W[i].premultiply(q2.setFromAxisAngle(v1.set(1, 0, 0), m.lean)); if (m.roll) W[i].premultiply(q2.setFromAxisAngle(v1.set(0, 0, 1), m.roll)); }
      else { W[i].copy(W[p]).multiply(q1); P[i].copy(r.off[i]).applyQuaternion(W[p]).add(P[p]); }
      if (i >= B.spine1 && i <= B.spine3) { const s = i === B.spine3 ? .4 : .3; if (m.twist) W[i].premultiply(q2.setFromAxisAngle(v1.set(0, 1, 0), m.twist * s)); const pt = m.pitch * s + m.hunch * [.45, .35, .2][i - 1]; if (pt) W[i].premultiply(q2.setFromAxisAngle(v1.set(Math.cos(m.twist * .5), 0, -Math.sin(m.twist * .5)), pt)); }
      else if (i === B.neck || i === B.head) { const a = -(m.pitch * .4 + m.hunch * (i === B.neck ? .3 : 1.0)) + m.headPitch * .5; if (a) W[i].premultiply(q2.setFromAxisAngle(v1.set(1, 0, 0), a)); const y = m.headYaw * .5 - m.twist * .42; if (y) W[i].premultiply(q2.setFromAxisAngle(v1.set(0, 1, 0), y)); }
      else if (m.wide && (i === B.thighL || i === B.thighR)) { const s = i === B.thighL ? 1 : -1; W[i].premultiply(q2.setFromAxisAngle(v1.set(0, 0, 1), s * m.wide)); W[i].premultiply(q2.setFromAxisAngle(v1.set(1, 0, 0), -m.wide * 1.7)); }
      else if (m.wide && (i === B.shinL || i === B.shinR)) W[i].premultiply(q2.setFromAxisAngle(v1.set(1, 0, 0), m.wide * 2.6));
      else if (m.wide && FT[i]) { W[i].premultiply(q2.setFromAxisAngle(v1.set(1, 0, 0), -m.wide * .9)); W[i].premultiply(q2.setFromAxisAngle(v1.set(0, 0, 1), -FT[i] * m.wide * .9)); }
    }
    { let lo = 9; for (const f of FEET) lo = Math.min(lo, P[f].y - r.J[f].y); const dy = (lo - (m.air || 0)) * (m.gnd ?? 1); for (let i = 0; i < NB; i++) P[i].y -= dy; }
    if (m.armW > .001) { const o = this.arc, c = v1.copy(P[B.uparmL]).add(P[B.uparmR]).multiplyScalar(.5), T = v2.set(-o.h.x, o.h.y, o.h.z).multiplyScalar(r.reach).add(c); this.ik(1, T, v3.set(-o.d.x, o.d.y, o.d.z), dt, m.armW); if (o.two > .02) { const a = r.arm[1], q = v2.copy(a.gp).applyQuaternion(W[a.h]).add(P[a.h]).addScaledVector(v3.set(-o.d.x, o.d.y, o.d.z), -.11); q.sub(v1.copy(r.arm[0].gp).applyQuaternion(W[B.handL])); this.ik(0, q, null, dt, o.two * m.armW); } }
    if (m.leftW > .001) { const c = v1.copy(P[B.uparmL]).add(P[B.uparmR]).multiplyScalar(.5); this.ik(0, v2.set(-m.lh.x, m.lh.y, m.lh.z).multiplyScalar(r.reach).add(c), null, dt, m.leftW); }
    for (let i = 0; i < NB; i++) { const p = r.par[i]; if (p < 0) { L[i].copy(W[i]); this.bones[i].position.copy(P[i]); } else L[i].copy(W[p]).invert().multiply(W[i]); this.bones[i].quaternion.copy(L[i]); }
  }
  ik(s, T, D, dt, w) {
    const r = this.rig, a = r.arm[s], { W, P } = this, S = P[a.u], d = _t1.copy(T).sub(S); let l = d.length(); const mx = (a.a + a.b) * .995; if (l > mx) { d.multiplyScalar(mx / l); l = mx; } l = Math.max(l, Math.abs(a.a - a.b) + .03); d.normalize();
    const pole = _t2.set(s ? -.75 : .75, -1, -.35).normalize(), x = (a.a * a.a - a.b * a.b + l * l) / (2 * l), h = Math.sqrt(Math.max(0, a.a * a.a - x * x)); pole.addScaledVector(d, -pole.dot(d)).normalize();
    const E = _t3.copy(S).addScaledVector(d, x).addScaledVector(pole, h), H = _t4.copy(S).addScaledVector(d, l), u = _t5.copy(E).sub(S).normalize(), f = _t6.copy(H).sub(E).normalize(), hinge = _t7.copy(u).cross(f).normalize();
    const qa = basisTo(_q1, u, hinge).multiply(_q3.copy(a.bu).invert()); W[a.u].slerp(qa, w); const qb = basisTo(_q2, f, hinge).multiply(_q3.copy(a.bf).invert()); W[a.f].slerp(qb, w); P[a.f].copy(r.off[a.f]).applyQuaternion(W[a.u]).add(S); P[a.h].copy(r.off[a.h]).applyQuaternion(W[a.f]).add(P[a.f]);
    if (D) { // blade edge leads along the hand's motion
      const e = _t1.copy(T).sub(this.lastH); if (e.lengthSq() > 1e-5 && e.lengthSq() < .3) { e.normalize(); this.edge.lerp(e, 1 - Math.exp(-dt * 18)); } this.lastH.copy(T); const ee = _t2.copy(this.edge).multiplyScalar(.8).addScaledVector(f, .9); const qh = basisTo(_q1, D, ee).multiply(_q3.copy(a.bg).invert()); const ang = 2 * Math.acos(Math.min(1, Math.abs(qh.dot(W[a.f])))); if (ang > 1.45) qh.slerp(W[a.f], 1 - 1.45 / ang); W[a.h].slerp(qh, w);
    } else W[a.h].slerp(W[a.f], w);
  }
  bonePos(i, out) { return out.copy(this.P[i]).applyMatrix4(this.g.matrixWorld); }
}
const [_t1, _t2, _t3, _t4, _t5, _t6, _t7] = Array.from({ length: 7 }, () => new V3()), _q1 = new QT(), _q2 = new QT(), _q3 = new QT();

/** Verlet strip pinned to a bone: coat tails, scarf ends */
export class Cloth {
  constructor(actor, bone, top, down, rows, len, mat, o = {}) {
    Object.assign(this, { actor, bone, rows, cols: top.length, o }); const n = rows * this.cols; this.p = new Float32Array(n * 3); this.q = new Float32Array(n * 3); this.top = top.map(t => new V3(...t).sub(actor.rig.J[bone])); this.init = 0; this.seg = len / (rows - 1); this.down = new V3(...down); this.w = []; for (let i = 1; i < this.cols; i++) this.w.push(this.top[i].distanceTo(this.top[i - 1]) * actor.scale);
    const g = this.geo = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); const uv = [], ix = []; for (let j = 0; j < rows; j++) for (let i = 0; i < this.cols; i++) { uv.push(i / (this.cols - 1) * (o.uw || .4), j / (rows - 1) * (o.uh || .9)); if (j && i) { const a = (j - 1) * this.cols + i - 1; ix.push(a, a + this.cols, a + 1, a + 1, a + this.cols, a + this.cols + 1); } }
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setIndex(ix); this.mesh = new THREE.Mesh(g, mat); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; this.taper = o.taper || 1; this.t = Math.random() * 9;
  }
  update(dt, wind) {
    const A = this.actor, C = this.cols, R = this.rows, p = this.p, q = this.q, b = A.bones[this.bone], M = b.matrixWorld, sc = A.scale; this.t += dt; const down = v3.copy(this.down).transformDirection(A.g.matrixWorld);
    for (let i = 0; i < C; i++) { v1.copy(this.top[i]).applyMatrix4(M); const k = i * 3; p[k] = v1.x; p[k + 1] = v1.y; p[k + 2] = v1.z; }
    if (!this.init || Math.abs(p[0] - this.lx) + Math.abs(p[2] - this.lz) > 2.5) { this.init = 1; for (let j = 1; j < R; j++) for (let i = 0; i < C; i++) { const k = (j * C + i) * 3, t = i * 3; for (let a = 0; a < 3; a++) q[k + a] = p[k + a] = p[t + a] + [down.x, down.y, down.z][a] * this.seg * j; } }
    this.lx = p[0]; this.lz = p[2]; const st = Math.min(2, Math.max(1, Math.round(dt * 60))), h = Math.min(dt, .04) / st, drag = Math.pow(this.o.drag ?? .12, h * 1.4);
    const cap = this.caps ||= [[B.hips, B.thighL, .16], [B.hips, B.thighR, .16], [B.thighL, B.shinL, .105], [B.thighR, B.shinR, .105], [B.shinL, B.footL, .08], [B.shinR, B.footR, .08], [B.spine1, B.spine3, .155], [B.spine3, B.neck, .17]]; const cs = this.cs ||= cap.map(() => [new V3(), new V3()]); cap.forEach((c, i) => { A.bonePos(c[0], cs[i][0]); A.bonePos(c[1], cs[i][1]); });
    for (let s = 0; s < st; s++) {
      for (let j = 1; j < R; j++) for (let i = 0; i < C; i++) { const k = (j * C + i) * 3, fl = this.o.flutter ?? 1, tt = this.t * 5.2 + j * .85 + i * .5; const gust = (.75 + .5 * Math.sin(tt * .5 + i)) * j / R; const F = [wind.x * gust + Math.sin(tt) * fl, -7.5 * (this.o.grav ?? 1) + Math.sin(tt * 1.3) * fl * .8 + wind.y, wind.z * gust + Math.cos(tt * .9) * fl]; for (let a = 0; a < 3; a++) { const x = p[k + a], v = (x - q[k + a]) * drag; q[k + a] = x; p[k + a] = x + v + F[a] * h * h; } }
      const con = (a, b, L, pin) => { const dx = p[b] - p[a], dy = p[b + 1] - p[a + 1], dz = p[b + 2] - p[a + 2], l = Math.hypot(dx, dy, dz) || 1e-5, f = (l - L) / l * (pin ? 1 : .5); if (!pin) { p[a] += dx * f; p[a + 1] += dy * f; p[a + 2] += dz * f; } p[b] -= dx * f; p[b + 1] -= dy * f; p[b + 2] -= dz * f; };
      for (let it = 0; it < 4; it++) { for (let j = 1; j < R; j++) { const tp = lerp(1, this.taper, j / (R - 1)); for (let i = 0; i < C; i++) { const k = (j * C + i) * 3; con(k - C * 3, k, this.seg * sc, j === 1); if (i) con(k - 3, k, this.w[i - 1] * tp, false); if (i > 1) con(k - 6, k, (this.w[i - 1] + this.w[i - 2]) * tp * .97, false); } } }
      for (let j = 1; j < R; j++) for (let i = 0; i < C; i++) { const k = (j * C + i) * 3; for (let c = 0; c < cap.length; c++) { const a = cs[c][0], b2 = cs[c][1], r = cap[c][2] * sc; const bx = b2.x - a.x, by = b2.y - a.y, bz = b2.z - a.z, px = p[k] - a.x, py = p[k + 1] - a.y, pz = p[k + 2] - a.z, t = clamp((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz + 1e-6)), ex = px - bx * t, ey = py - by * t, ez = pz - bz * t, l = Math.hypot(ex, ey, ez); if (l < r && l > 1e-5) { const f = (r - l) / l; p[k] += ex * f; p[k + 1] += ey * f; p[k + 2] += ez * f; } } if (p[k + 1] < .03) { p[k + 1] = .03; } }
    }
    this.geo.attributes.position.needsUpdate = true; this.geo.computeVertexNormals();
  }
}
