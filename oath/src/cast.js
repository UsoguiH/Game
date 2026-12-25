// the two duellists: stance, breathing, weapons and cloth
import * as THREE from 'three'; import { V3, Qt, lerp, clamp, vnoise } from './util.js'; import { Fighter } from './fighter.js';
const E = (x, y, z, o = 'YXZ') => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, o)), mm = new THREE.Matrix4();
const curve = P => { const c = new THREE.CatmullRomCurve3(P.map(p => V3(...p))); return u => c.getPoint(clamp(u)); };
// slow drifting value in -1..1: breathing and balance must never look like a loop
const dr = (t, f, s) => vnoise(t * f + s * 17.3, s * 3.7) * 2 - 1;
export async function makeHero(cfg, onp) {
  const f = await Fighter.load('hero', onp); f.P = { yaw: Math.PI, pos: V3(...cfg.duel.hero) };
  f.stance = t => {
    const br = Math.sin(t * 1.55 + .35 * Math.sin(t * .37)), b2 = Math.sin(t * 1.55 - .7), sx = dr(t, .33, 1) * .010, sz = dr(t, .27, 2) * .012, P = f.P;
    Object.assign(P, { pel: [.01 + sx, .885 + .003 * br, -.02 + sz], hip: [.10, -.62, .015], spine: [.13 - .028 * br, .20 + .02 * dr(t, .2, 4), -.02], head: [.05, .02, -.03 + .01 * dr(t, .25, 5)], look: f.target || V3(0, 1.6, -2),
      foot: [{ x: .13, z: .34, yaw: -.20, knee: .10 }, { x: -.20, z: -.36, yaw: -1.02, knee: .25 }],
      sword: { grip: V3(-.44 + sx * 1.4, .97 + .008 * b2, -.02 + sz), dir: V3(-.72 + .010 * dr(t, .5, 7), -.22 + .012 * dr(t, .6, 8), -.36), edge: V3(-.1, -.86, .5) },
      arm: [{ pos: V3(.03 + sx, 1.235 + .010 * b2, .455 + sz * .8), fwd: V3(-.62, .30, .55), palm: V3(-.30, -.45, -.8), elbow: V3(.75, -.75, .1), curl: 1.12, shrug: [0, 0, -.04 + .02 * br] }, { grip: 0, roll: .10, tilt: .10, elbow: V3(-.45, .1, -.9), shrug: [0, .04, .03 - .02 * br] }] }); return P; };
  f.extra = () => { const { q, p, J } = f, F = E(0, f.P.yaw, 0); // buckler: strapped to the back of the left forearm
    const a = p['hand.L'].clone().sub(p['foarm.L']).normalize(), n = V3(.10, .16, 1).applyQuaternion(F); n.addScaledVector(a, -n.dot(a)).normalize(); const y = a.clone(), x = V3().crossVectors(y, n); q.buckler = Qt().setFromRotationMatrix(mm.makeBasis(x, y, n)); p.buckler.copy(p['foarm.L']).addScaledVector(a, .175).addScaledVector(n, .066); q.scab = q.hips.clone().multiply(E(-.26, 0, .04)); f.sw('scab'); };
  // half cloak on the left shoulder, tunic skirt, loose end of the headwrap
  const top = curve([[.168, 1.488, .135], [.205, 1.560, .085], [.215, 1.592, .015], [.195, 1.572, -.062], [.135, 1.528, -.118], [.045, 1.488, -.140], [-.045, 1.462, -.142]]);
  const N = 34; f.cloak = f.addCloth({ nx: N, ny: 26, bleach: .45, w: v => .80 + .60 * Math.pow(v, .8), h: .82, init: (u, v, o) => { const c = top(u), d = V3(c.x - .0, 0, c.z).normalize().multiplyScalar(v * .30 + .014 * Math.sin(u * 92)); f.world0(o.copy(c).add(d).add(V3(.05 * v, -.80 * v, 0))); }, pin: (u, v) => v === 0, color: [.017, .034, .074], back: [.026, .044, .080], fold: 1, band: [.30, .23, .15, .8], fray: .022, holes: .34, trans: .16, bend: .05, mass: 1.5, hemDust: 1.0, up: 2, uvScale: 1 }, Array.from({ length: N }, (_, i) => { const c = top(i / (N - 1)); c.add(V3(c.x, 0, c.z).normalize().multiplyScalar(i % 2 ? .011 : -.006)).setY(c.y + (i % 2 ? .003 : 0)); return o => f.pt('spine3', c, o); })); f.cloak.windK = .75;
  const M = 40, ring = u => { const a = u * 2 * Math.PI + Math.PI, r = [.178, .186, .200, .186, .157, .128, .115, .128, .157, .186, .200, .186], k = (u * 12 + 6) % 12, i = k | 0; return V3(Math.sin(a), 0, Math.cos(a)).multiplyScalar(lerp(r[i], r[(i + 1) % 12], k - i) - .012).setY(.985); };
  f.skirt = f.addCloth({ nx: M, ny: 14, closed: true, w: v => 1.04 + .85 * v, h: .50, init: (u, v, o) => { const c = ring(u); f.world0(o.set(c.x * (1 + v * .6), c.y - v * .47, c.z * (1 + v * .6))); }, pin: (u, v) => v === 0, slit: (i, j) => j > 3 && (i === 9 || i === 29), color: [.135, .088, .054], back: [.10, .064, .040], band: [.34, .20, .09, .75], fold: 1, bleach: .3, fray: .02, holes: .30, trans: .12, bend: .12, mass: 1.4, hemDust: .9, up: 2 }, Array.from({ length: M }, (_, i) => { const c = ring(i / M); return o => f.pt('hips', c, o); })); f.skirt.windK = .5;
  // two torn ends of the wrap, tied at the back of the head
  for (const [x0, w0, h0, wk, dx] of [[-.052, .062, .47, 3.2, -.10], [.0, .055, .33, 4.2, .03]]) { const n = 7, tail = f.addCloth({ nx: n, ny: 18, w: v => w0 * (1 + .7 * v), h: h0, init: (u, v, o) => f.world0(o.set(x0 + dx * v + (u - .5) * w0, 1.725 - v * h0 * .8, -.075 - v * .16)), pin: (u, v) => v === 0, color: [.40, .285, .17], back: [.34, .24, .145], fray: .018, holes: .45, trans: .3, bend: .035, fold: 1.3, hemDust: .5, up: 2 }, Array.from({ length: n }, (_, i) => { const c = V3(x0 + (i / (n - 1) - .5) * w0 * .55, 1.722 + .006 * (i % 2), -.048 - .010 * (i % 2)); return o => f.pt('head', c, o); })); tail.windK = wk; }
  return f;
}
export async function makeNoon(cfg, onp) {
  const f = await Fighter.load('noon', onp); f.P = { yaw: 0, pos: V3(...cfg.duel.noon) };
  f.stance = t => {
    const br = Math.sin(t * 1.18 + .3 * Math.sin(t * .31) + 1.1), b2 = Math.sin(t * 1.18 + .4), sx = dr(t, .22, 11) * .012, sz = dr(t, .19, 12) * .010, P = f.P;
    Object.assign(P, { pel: [.0 + sx, .955 + .004 * br, -.02 + sz], hip: [.04, -.42, 0], spine: [.05 - .035 * br, .22, .02], head: [.08, 0, .03 * dr(t, .17, 14)], look: f.target || V3(0, 1.5, 2),
      foot: [{ x: .20, z: .27, yaw: .05, knee: .12 }, { x: -.22, z: -.32, yaw: -.85, knee: .2 }],
      sword: { grip: V3(-.10 + sx, 1.17 + .010 * b2, .34 + sz), dir: V3(.50 + .008 * dr(t, .3, 15), .86, .04 + .01 * dr(t, .35, 16)), edge: V3(.62, -.36, .70) },
      arm: [{ grip: -.125, roll: .15, tilt: .05, elbow: V3(.75, -.70, .10), shrug: [0, 0, .02 * br] }, { grip: .055, roll: -.10, tilt: .10, elbow: V3(-.95, -.35, -.10), shrug: [0, 0, -.02 * br] }] }); return P; };
  const M = 44, R = [.192, .222, .238, .228, .200, .166, .142, .166, .200, .228, .238, .222], ring = u => { const a = u * 2 * Math.PI + Math.PI, k = (u * 12 + 6) % 12, i = k | 0; return V3(Math.sin(a), 0, Math.cos(a)).multiplyScalar(lerp(R[i], R[(i + 1) % 12], k - i) - .024).setY(1.02); };
  f.skirt = f.addCloth({ nx: M, ny: 16, closed: true, w: v => 1.20 + .85 * v, h: .60, init: (u, v, o) => { const c = ring(u); f.world0(o.set(c.x * (1 + v * .5), c.y - v * .57, c.z * (1 + v * .5))); }, pin: (u, v) => v === 0, slit: (i, j) => j > 4 && (i === 10 || i === 32), color: [.17, .040, .026], back: [.12, .030, .020], fray: .03, holes: .35, trans: .14, bend: .11, mass: 1.5, hemDust: 1.0, up: 2 }, Array.from({ length: M }, (_, i) => { const c = ring(i / M); return o => f.pt('hips', c, o); })); f.skirt.windK = .55;
  const K = 16, arc = u => { const a = Math.PI * (.52 + .96 * u); return V3(Math.sin(a) * .118, 1.695, .03 + Math.cos(a) * .128); };
  const veil = f.addCloth({ nx: K, ny: 14, w: v => .40 + .22 * v, h: .36, init: (u, v, o) => { const c = arc(u); f.world0(o.set(c.x * (1 + v * .7), c.y - v * .30, c.z * (1 + v * .8) - v * .06)); }, pin: (u, v) => v === 0, color: [.44, .30, .17], back: [.36, .24, .14], fray: .03, holes: .25, trans: .3, bend: .09, hemDust: .4, up: 2 }, Array.from({ length: K }, (_, i) => { const c = arc(i / (K - 1)); return o => f.pt('head', c, o); })); veil.windK = .8; return f;
}
