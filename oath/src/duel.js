// the exchange: who may do what to whom, and when. Runs on the fixed step of 1/120 s and knows nothing about pictures or sound; it only reports what happened.
// Outcomes are decided by attack data and timing. The two bodies are then led so that steel really meets steel, or body, at one point in space
import { V3, Qt, clamp, lerp } from './util.js'; 
const UP = V3(0, 1, 0), D8 = ['R', 'UR', 'U', 'UL', 'L', 'DL', 'D', 'DR'], turn = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }, soft = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const I = Qt(), STRIKE = { cut: 1, thrust: 1 };
/** nearest points of two segments */
export function nearest(p1, q1, p2, q2) { const d1 = q1.clone().sub(p1), d2 = q2.clone().sub(p2), r = p1.clone().sub(p2), a = d1.dot(d1), e = d2.dot(d2), f = d2.dot(r), c = d1.dot(r), b = d1.dot(d2), D = a * e - b * b; let s = D > 1e-9 ? clamp((b * f - c * e) / D) : 0, t = (b * s + f) / e; if (t < 0) { t = 0; s = clamp(-c / a); } else if (t > 1) { t = 1; s = clamp((b - c) / a); } return { p: p1.clone().addScaledVector(d1, s), q: p2.clone().addScaledVector(d2, t), s, t }; }
export class Duel {
  constructor(hero, noon, C, tell = () => { }) {
    this.H = hero; this.N = noon; const h = this.h = hero.ctl, n = this.n = noon.ctl; this.C = C; this.F = C.fight; this.tell = tell; h.foe = n; n.foe = h; this.rand = Math.random; this.t = 0; this.reset();
    h.before = (type, a) => { if (type === 'parry') this.judge(a); else if (type === 'cut') this.reach(a); }; h.onContact = A => this.heroLands(A); n.onContact = A => this.noonLands(A);
    h.guide = (P, ahead) => this.clear(h, noon, P, ahead); n.guide = (P, ahead) => this.clear(n, hero, P, ahead); this.out = new Map([[h, V3()], [n, V3()]]);
  }
  reset() { Object.assign(this, { shown: 0, rush: 9, swung: -9, hp: { h: 100, n: 100 }, posture: { h: 0, n: 0 }, calm: { h: 9, n: 9 }, breath: 0, buckler: 100, atk: null, touch: null, lure: null, kiss: null, over: null, blocked: 0, last: [], steps: [], early: 0, count: 0, idle: 0, log: [] }); this.M = { mode: 'circle', t: 1.6, side: 1, turn: 2, probe: 1.1, list: [] }; for (const c of [this.h, this.n]) { c.act = c.buf = null; c.moves = []; c.feet.hold[0] = c.feet.hold[1] = c.guardHeld = false; c.bind = null; c.lean.identity(); c.strain = 0; c.fatigue = 0; c.rate = 1; c.fix.set(0, 0, 0); c.lfix.set(0, 0, 0); c.vel2.set(0, 0, 0); } }
  // ------------------------------------------------ what the player asks for
  cut(a, power = 1, heavy = false) { if (this.over) return; const k = this.atk; this.rush = this.t - this.swung; this.swung = this.t; if (k && !k.done && !heavy) { const t = this.left(k) - this.since(); if (t > 0 && t < this.F.parry.look && this.off(k, a) <= this.F.parry.angle) return this.h.parry(a); } this.h.cut(a, power, heavy); }
  parry(a) { if (this.over) return; this.h.parry(a); }
  /** time since the last step of the duel at which the finger really moved: judged the same at 30 and at 60 pictures a second */
  since() { return 0; }
  step(s) { if (this.over) return; this.h.step(s); }
  guard(on) { this.h.guard(on && !this.over && this.buckler > 0); if (on && this.buckler <= 0) this.tell('noguard', {}); }
  charge(on) { if (!this.over || !on) this.h.charge(on); }
  widen(p) { this.h.widen(p); }
  // ------------------------------------------------ reading an attack
  /** time until his blade arrives */
  left(k) { return (k.A.T.meet - k.A.t); }
  /** degrees between a swipe and the direct answer to the blade. A thrust is beaten aside, to either side */
  off(k, a) { const d = x => Math.abs(turn(x, a)) * 57.296; return k.def.thrust ? Math.min(d(0), d(Math.PI)) : d(k.need); }
  judge(a) { const k = this.atk, F = this.F.parry; if (!k || k.done || k.answer) return; const t = this.left(k) - this.since(); if (t <= 0 || t > F.look) return; if (this.off(k, a.angle) > F.angle) { k.wrong = true; return; } k.answer = this.rush < F.calm ? 'early' : t <= F.perfect ? 'perfect' : t <= F.window ? 'parry' : 'early';          // a blade that was only just swung about is not ready to parry
    k.at = t; const left = Math.max(.004, this.left(k)); a.meet = clamp(left, F.least, .16); if (left > .16) a.meet = Math.min(left, .30); if (left < F.least) this.n.rate = left / F.least; k.with = a; const S = this.n.steelAt(k.A.T.meet); S.len = this.C.noon.steel[1]; a.pose = this.place(this.h, a.angle, S); }
  /** how far a cut has to carry the hero */
  reach(a) { const d = this.dist(), o = this.isOpen() || this.weak(), g = o ? this.F.body : this.F.clash - .10; a.adv = d - g > 1.05 ? .22 : clamp(d - g, 0, 1.05); a.far = d - g > 1.05; }
  dist() { return Math.hypot(this.h.pos.x - this.n.pos.x, this.h.pos.z - this.n.pos.z); }
  isOpen() { const A = this.n.act; return A?.type === 'open' && A.t < A.T.up; }
  /** just after a blow that failed he cannot defend himself */
  weak(at = 0) { const A = this.n.act; if (!A) return false; const t = A.t + at; if (STRIKE[A.type]) return !!(this.atk?.done || A.hit) && this.atk?.result !== 'hit' && t > A.T.contact + .05 && t < A.T.cancel + .12; return (A.type === 'recoil' && A.a.weak && t < A.T.cancel) || (A.type === 'flinch' && t < A.T.cancel * .75); }
  // ------------------------------------------------ one step of time
  tick(dt) {
    this.t += dt; const { h, n, F } = this; h.tick(dt); n.tick(dt); this.face(dt); this.lead(dt); if (this.touch) { const k = this.touch; if (!STRIKE[k.by.act?.type] || k.by.act !== k.A) this.touch = null; else if (k.A.t >= k.t) { this.touch = null; this.kiss = { t: this.t, body: k.p, by: k.by, tip: k.A.type === 'thrust' }; k.go(k); } }
    this.decide(); this.mind(dt); for (const [k, c, r] of [['h', h, F.regen.hero], ['n', n, F.regen.noon]]) { this.calm[k] += dt; if (this.calm[k] > F.regen.wait && c.act?.type !== 'open') this.posture[k] = Math.max(0, this.posture[k] - r * dt); const w = this.over ? 0 : clamp(this.posture[k] / 100 * .85 + (1 - this.hp[k] / 100) * .30); c.strain += (w - c.strain) * (1 - Math.exp(-dt * 3)); }
    if (this.over) { this.over.t += dt; if (this.over.t > this.over.stay && !this.over.told) { this.over.told = true; this.tell('again', {}); } }
  }
  /** both turn to each other; once his blow has broken loose Noon cannot follow any more */
  face(dt) {
    const { h, n } = this, yh = Math.atan2(n.pos.x - h.pos.x, n.pos.z - h.pos.z), A = n.act, hA = h.act; if (this.over) { const w = this.over.who === 'n' ? h : n, y = w === h ? yh : yh + Math.PI; w.yaw += clamp(turn(w.yaw, y), -dt, dt); return; }
    h.yaw += turn(h.yaw, yh) * (1 - Math.exp(-dt * (hA?.type === 'flinch' || hA?.type === 'open' ? 3 : 14))); let w = this.C.noon.turn; if (A) { if (STRIKE[A.type]) w = A.t < A.T.peak - this.F.dodge.lock ? 2.4 : A.t < A.T.settle ? 0 : .8; else if (A.type === 'open' || A.type === 'flinch' || A.type === 'recoil') w = .8; } n.yaw += clamp(turn(n.yaw, yh + Math.PI), -w * dt, w * dt);
  }
  // ------------------------------------------------ Noon strikes
  strike(name, wind) {
    const def = this.C.attacks[name], n = this.n, w = wind || def.wind, c = w + def.strike, T = { coil: w * .64, peak: w, contact: c, follow: c + .17, settle: c + .31, cancel: c + .60, end: c + 1.12, rush: 2.3, drag: 2.0 }, adv = clamp(this.dist() - this.F.clash - (def.reach || 0), 0, .85), i = D8.indexOf(def.cut);
    this.atk = { def, name, done: false, need: def.thrust ? 0 : -i * Math.PI / 4 }; n.vel2.set(0, 0, 0); if (def.thrust) n.begin('thrust', { T, adv }); else n.begin('cut', { angle: i * Math.PI / 4, power: 1, heavy: false, T, adv }); this.atk.A = n.act; n.act.meets = true; this.count++; this.tell('wind', { k: this.atk }); return this.atk;
  }
  /** the way his blade travels, in the world */
  travel(k) { const A = k.A; return k.def.thrust ? V3(0, 0, 1).applyAxisAngle(UP, this.n.yaw) : A.plane.v.clone().applyAxisAngle(UP, this.n.yaw); }
  local(c, v) { return v.clone().applyAxisAngle(UP, -c.yaw); }
  dodged(k) { const { h, n } = this, A = h.act, s = k.def.step; if (!s || A?.type !== 'step' || A.t < .05) return false; if (s !== 'both' && (s === 'left') !== (A.a.side > 0)) return false; const f = V3(Math.sin(n.yaw), 0, Math.cos(n.yaw)), d = h.pos.clone().sub(n.pos); return Math.abs(d.x * f.z - d.z * f.x) >= this.F.dodge.side; }
  covered() { const A = this.h.act; return A?.type === 'guard' && A.t >= this.F.guard.up && this.buckler > 0; }
  noonLands(A) {
    const k = this.atk; if (!k || k.A !== A || k.done) return; if (this.covered() && !k.answer && A.t < this.when(k) - .004) { A.hit = false; return; } this.n.rate = 1; k.done = true; const { h, n, F } = this, v = this.travel(k), lv = this.local(h, v), ln = this.local(n, v), W = k.def.weight;
    if (k.answer && h.act?.type === 'parry') { this.kiss = { t: this.t }; const m = this.meet(k.A.T.meet, h.act.t), p = m.p, q = k.answer; k.result = q; h.act.done = true; this.idle = 0;
      if (q === 'early') { this.hurt(k, F.hero.early, lv, p, v); n.shock.hit(ln.clone().negate(), .3, .4); this.follow(k, .35); this.tell('clash', { kind: 'early', p, v, w: W, m }); return; }
      const perfect = q === 'perfect'; this.take('n', F.gain[q]); this.blocked = 0; if (perfect) this.breath = Math.min(3, this.breath + 1); h.shock.hit(lv, perfect ? .28 : .50 * W, .3); if (!perfect) h.move(0, .22, this.away(h, .12), { world: true, keep: true, push: true, slide: 1 }); n.shock.hit(ln.clone().negate(), perfect ? 1.0 : .6, .5);
      this.tell('clash', { kind: q, p, v, w: W, m }); if (this.posture.n >= 100) return this.breakNoon(ln.clone().negate(), p); const more = !perfect && k.next; this.back(n, ln, perfect ? 1 : .62, perfect ? 1.15 : more ? .55 : .85, !more); if (perfect) { this.M.list = []; n.move(0, .5, this.away(n, .30), { world: true, keep: true, push: true }); } else n.move(0, .35, this.away(n, .10), { world: true, keep: true, push: true }); return; }
    if (this.covered()) { this.kiss = { t: this.t, shield: true }; const m = this.shield(this.when(k)); k.result = 'block'; this.buckler = Math.max(0, this.buckler - k.def.buckler); this.take('h', k.def.posture * .8); h.shock.hit(lv.clone().multiplyScalar(.6).add(V3(0, 0, -.8)), .85 * W, .5); h.move(0, .34, this.away(h, F.guard.push * W), { world: true, keep: true, push: true, slide: 1 }); this.tell('clash', { kind: 'block', p: m.p, v, w: W, left: this.buckler }); this.back(n, ln, .42, k.next ? .5 : .72, false); if (this.buckler <= 0) { this.tell('shatter', { p: m.p, v }); h.guard(false); h.begin('flinch', { v: lv, p: .7 }); } else if (this.posture.h >= 100) this.breakHero(lv); return; }
    if (this.dodged(k)) { k.result = 'miss'; this.take('n', F.gain.dodge); this.steps.push(h.act.a.side); if (this.steps.length > 6) this.steps.shift(); this.tell('miss', { k, v }); return; }
    if (this.dist() > F.clash + .75) { k.result = 'miss'; this.tell('miss', { k, v }); return; }
    // nothing stops it: the blow lands where the blade first reaches the body
    this.touch = { ...this.body(n, this.H, k.A, k.def.aim), by: n, A: k.A, go: b => { k.result = 'hit'; const lv = this.local(h, v); this.hurt(k, 1, lv, b.p, v); this.tell('hit', { on: 'h', p: b.p, v, w: W, n: b.n, heavy: true }); } };
  }
  /** the exact touch: after both bodies are posed, what is still missing between the two blades is shared out. true: pose them once more */
  close(i = 0) {
    const k = this.kiss; if (!k || this.t - k.t > .02 && k.t <= this.shown) return false; const { H, N, h, n } = this, Y = (f, s) => V3(0, s, 0).applyQuaternion(f.q.sword).add(f.p.sword);
    if (k.shield || k.body) { const hero = k.by === h, f = hero ? H : N, c = hero ? h : n, w = hero ? [Y(H, .16), Y(H, .88)] : [Y(N, k.tip ? 1.12 : k.shield ? .45 : .98), Y(N, 1.14)], m = k.shield ? this.disc(...w) : nearest(...w, k.body, k.body.clone().add(V3(0, 1e-3, 0))), p = k.shield ? m.q : k.body, d = p.clone().sub(m.p); if (d.length() < .004) return false;
      // first the blade is turned in the hands towards the point, only the rest is reached for with the arms
      if (i < 2) { const g = Y(f, 0), a = Y(f, 1).sub(g).normalize(), b = p.clone().sub(g).normalize(), r = Qt().setFromUnitVectors(a, b), x = 2 * Math.acos(clamp(r.w, -1, 1)); if (x > .012) { c.lean.premultiply(Qt().slerp(r, Math.min(1, (i ? .25 : .62) / x))); return true; } } if (k.shield) { h.lfix.addScaledVector(d, -.5); d.multiplyScalar(.5); } c.bind = d.clampLength(0, .16); return true; }
    const m = nearest(Y(N, .5 * 1.16), Y(N, 1.14), Y(H, .22), Y(H, .80)), d = m.q.clone().sub(m.p); if (d.length() < .003) return false; n.bind = d.clone().multiplyScalar(.5).clampLength(0, .16); h.bind = d.multiplyScalar(-.5).clampLength(0, .16); return true; }
  /** the hero is struck */
  hurt(k, f, lv, p, v) { const { h, F } = this; this.hp.h = Math.max(0, this.hp.h - k.def.dmg * f); this.take('h', k.def.posture * f); this.M.list = this.M.list.slice(0, f < 1 ? 9 : 1); const back = lv.clone().multiplyScalar(.7).add(V3(0, 0, -.75)).normalize(); h.buf = null; if (this.hp.h <= 0) { this.over = { who: 'h', t: 0, stay: 3.6 }; h.guardHeld = false; h.begin('yield', { v: lv }); this.atk = null; this.tell('down', { who: 'h', p, v }); return; } if (this.posture.h >= 100) return this.breakHero(lv); h.shock.hit(back, .9 * f, .5); h.begin('flinch', { v: back, p: clamp(.55 + .45 * f) }); h.move(0, .42, this.away(h, .34 * f).addScaledVector(v.clone().setY(0), .12 * f), { world: true, keep: true, push: true, slide: .6 }); }
  breakHero(lv) { const h = this.h; this.posture.h = 45; h.guardHeld = false; h.begin('open', { v: lv, dur: this.F.hero.breakTime + .55 }); h.move(0, .5, this.away(h, .40), { world: true, keep: true, push: true }); this.tell('break', { who: 'h' }); }
  breakNoon(lv, p) { const n = this.n; this.posture.n = 0; this.last = []; this.M.list = []; this.atk = null; n.shock.hit(lv, 1.1, .7); n.begin('open', { v: lv, dur: this.F.open + .55 }); n.move(0, .60, this.away(n, .42), { world: true, keep: true, push: true }); this.wait = 0; this.tell('break', { who: 'n', p }); }
  take(who, x) { this.posture[who] = Math.min(100, this.posture[who] + x); this.calm[who] = 0; }
  away(c, d) { const o = c.foe; return c.pos.clone().sub(o.pos).setY(0).normalize().multiplyScalar(d); }
  /** a blow that was stopped: the steel springs back the way it came */
  back(c, lv, p, d, weak) { const v = lv.clone().negate(); if (Math.abs(v.z) > .8) v.set(.75, .35, -.3); v.normalize(); c.begin('recoil', { v, p, d, weak }); }
  /** after a weak answer the blade goes on, only slower */
  follow(k, p) { this.back(this.n, this.local(this.n, this.travel(k)), p, .8, false); }
  // ------------------------------------------------ the hero strikes
  /** shortly before the hero's steel arrives it is known what it will meet */
  decide() {
    const { h, n, F } = this, A = h.act; if (this.over || A?.type !== 'cut' || A.met || A.hit) return; const left = A.T.contact - A.t, soon = A.T.meet - A.t; if (left > .135) return; if (this.dist() > F.clash + .55 || A.a.far && this.dist() > F.clash + .3) { A.met = 'air'; return; }
    const B = n.act, i = A.a.i, heavy = !!A.a.heavy; if (this.isOpen() || this.weak(left)) A.met = 'clean'; else if (B && STRIKE[B.type] && !B.hit) A.met = 'trade'; else { A.met = 'guard'; const v = this.local(n, A.plane.v.clone().applyAxisAngle(UP, h.yaw)); n.vel2.set(0, 0, 0); const S = h.steelAt(A.T.meet); S.len = this.C.hero.steel[1]; const to = Math.atan2(-v.y, v.x); n.begin('parry', { angle: to, pose: this.place(n, to, S), meet: Math.max(.085, soon) }); A.meets = true; if (soon < .085) h.rate = Math.max(.02, soon) / .085; }
    if (A.met === 'clean') { A.dmg = this.worth(i, heavy); if (this.hp.n - A.dmg <= 0) { A.final = true; this.tell('final', { A, left }); } }
  }
  worth(i, heavy) { const D = this.F.dmg, o = this.isOpen(), l = this.last; let d = o ? heavy ? D.openHeavy : D.open : heavy ? D.heavy : D.cut; if (o && l.length) d *= l.includes(i) ? l[l.length - 1] === i ? D.same : 1 : D.varied; return d; }
  heroLands(A) {
    const { h, n, F } = this, v = A.plane.v.clone().applyAxisAngle(UP, h.yaw), heavy = !!A.a.heavy, W = heavy ? 1.35 : 1; h.rate = 1; this.tell('swing', { A }); if (!A.met || A.met === 'air') return;
    if (A.met === 'guard' && n.act?.type === 'parry') { this.kiss = { t: this.t }; const m = this.meet(null, null, A); this.take('n', heavy ? F.gain.blockedHeavy : F.gain.blocked); this.blocked++; const ln = this.local(n, v), lh = this.local(h, v); n.shock.hit(ln, .35 * W, .4); h.shock.hit(lh.clone().negate(), .5, .4); if (heavy) n.move(0, .35, this.away(n, .22), { world: true, keep: true, push: true, slide: 1 }); this.tell('clash', { kind: 'guarded', p: m.p, v, w: W * .8, m }); this.back(h, lh, heavy ? .55 : .42, .52, false); if (this.posture.n >= 100) return this.breakNoon(ln, m.p); if (this.blocked >= F.patience && !this.over) { this.M.counter = .16; this.blocked = 0; } return; }
    const b = this.body(h, this.N, A, 0); this.touch = { ...b, by: h, A, go: b => this.wound(A, b, v, heavy, W) };
  }
  wound(A, b, v, heavy, W) {
    const { n, F } = this, ln = this.local(n, v), open = this.isOpen(); if (A.met === 'trade') { this.hp.n = Math.max(1, this.hp.n - F.dmg.trade); this.take('n', 3); n.shock.hit(ln, .28, .4); this.tell('hit', { on: 'n', p: b.p, v, n: b.n, w: .6, light: true }); return; }
    const d = A.dmg ?? this.worth(A.a.i, heavy); this.hp.n = Math.max(0, this.hp.n - d); this.last.push(A.a.i); if (this.last.length > 3) this.last.shift(); this.blocked = 0; this.wait = 0; const back = ln.clone().multiplyScalar(.8).add(V3(0, 0, -.55)).normalize();
    if (this.hp.n <= 0) { this.over = { who: 'n', t: 0, stay: 7.5, i: A.a.i }; this.atk = null; n.begin('fall', { v: ln, i: A.a.i }); n.shock.hit(back, .9, .5); this.tell('hit', { on: 'n', p: b.p, v, n: b.n, w: 1.5, heavy: true, last: true }); this.tell('down', { who: 'n', p: b.p, v }); return; }
    n.shock.hit(back, open ? 1.0 * W : .8, .5); this.tell('hit', { on: 'n', p: b.p, v, n: b.n, w: W, heavy, open }); if (open) { n.move(0, .3, this.away(n, .07 * W), { world: true, keep: true, push: true }); return; } this.take('n', F.gain.punish); if (this.posture.n >= 100) return this.breakNoon(back, b.p); this.M.list = []; this.atk = null; n.begin('flinch', { v: back, p: heavy ? .95 : .7 }); n.move(0, .4, this.away(n, heavy ? .3 : .2), { world: true, keep: true, push: true });
  }
  // ------------------------------------------------ steel meets steel at one point
  part(S, c, lo, hi) { const l = c.c.steel[1]; return [S.h.clone().addScaledVector(S.d, l * lo), S.h.clone().addScaledVector(S.d, l * hi)]; }
  /** a parry goes to where the other blade will be: the hilt is placed so that own steel (between lower third and middle) crosses the other's upper half, as near as possible to where this parry is most comfortable */
  place(c, angle, S) { const i = c.octant(angle), p = c.set.PARRIES[D8[i]], len = c.c.steel[1], L = S.len, g = V3(...p.grip), base = V3(...p.dir).normalize(), h = this.local(c, S.h.clone().sub(c.pos)), sd = this.local(c, S.d); let best = null; const y = [c.two ? .92 : .85, c.two ? 1.72 : 1.66];
    for (const w of [0, -.25, .25]) for (const l of [0, -.22, .22]) { const d = base.clone(); d.x += w * (Math.abs(base.y) > .5 ? 1 : 0); d.y += w * (Math.abs(base.y) > .5 ? 0 : 1); d.z += l; d.normalize(); const cr = Math.abs(d.dot(sd)); for (let a = .50; a < .92; a += .06) for (let b = .28; b < .80; b += .06) { const q = h.clone().addScaledVector(sd, L * a).addScaledVector(d, -len * b), o = q.clone(); o.x = clamp(o.x, c.two ? -.34 : -.52, c.two ? .28 : .30); o.y = clamp(o.y, y[0], y[1]); o.z = clamp(o.z, .26, c.two ? .52 : .58); const over = Math.max(0, Math.hypot(o.x + d.x * .06 + .20, o.y - (c.two ? 1.45 : 1.38), o.z - .06) - (c.two ? .56 : .52)) + (c.two ? Math.max(0, Math.hypot(o.x - d.x * .12 - .18, o.y - d.y * .12 - 1.45, o.z - d.z * .12 - .10) - .54) : 0), miss = o.distanceTo(q), e = miss * 5 + over * 7 + o.distanceTo(g) + .25 * (Math.abs(w) + Math.abs(l)) + cr * .5 + Math.abs(b - .5) * .15; if (!best || e < best.e) best = { e, h: o, d, miss }; } }
    return { grip: best.h.toArray(), dir: best.d.toArray(), miss: best.miss }; }
  /** where two blades will touch: both are led there while the blow is on its way */
  cross(tn, th) { const { h, n } = this, a = n.steelAt(tn), b = h.steelAt(th), [p1, q1] = this.part(a, n, .50, .90), [p2, q2] = this.part(b, h, .28, .82), m = nearest(p1, q1, p2, q2); return { d: m.q.clone().sub(m.p), p: m.p.clone().add(m.q).multiplyScalar(.5), a, b, m }; }
  meet(tn, th, A) { const { h, n } = this, m = A ? this.cross(n.act.t, A.T.meet) : this.cross(tn, th); const s = A ? .45 : .42; n.fix.copy(m.d).multiplyScalar(s).clampLength(0, .30); h.fix.copy(m.d).multiplyScalar(-(1 - s)).clampLength(0, .30); return { p: m.m.p.clone().add(n.fix).add(m.m.q.clone().add(h.fix)).multiplyScalar(.5), gap: m.d.length(), a: m.a, b: m.b }; }
  /** the point of the buckler's face that a blade meets first */
  /** the point where steel touches steel in this picture: blade and blade, or blade and buckler */
  spot() { const Y = (f, s) => V3(0, s, 0).applyQuaternion(f.q.sword).add(f.p.sword), { H, N } = this; if (this.kiss?.shield) return this.disc(Y(N, .45), Y(N, 1.14)).q; const m = nearest(Y(N, .5 * 1.16), Y(N, 1.14), Y(H, .22), Y(H, .80)); return m.p.clone().add(m.q).multiplyScalar(.5); }
  disc(a, b) { const { H } = this, f = V3(0, 0, 1).applyQuaternion(H.q.buckler), c = H.p.buckler.clone().addScaledVector(f, .05), m = nearest(a, b, c, c.clone().addScaledVector(f, .001)), r = m.p.clone().sub(c); r.addScaledVector(f, -r.dot(f)).clampLength(0, .13); return { p: m.p, q: c.add(r) }; }
  /** the moment on the arc of the blow at which the blade lies across the buckler, instead of pointing through it */
  when(k) { const { T } = k.A, { n, H } = this; if (k.at?.t === this.t) return k.at.v; const f = V3(0, 0, 1).applyQuaternion(H.q.buckler), c = H.p.buckler.clone().addScaledVector(f, .05), e = c.clone().addScaledVector(f, .001); let best = null; for (let i = 0; i <= 5; i++) { const t = lerp(T.meet, T.contact, i / 5), S = n.steelAt(t), [a, b] = this.part(S, n, .50, .92), m = nearest(a, b, c, e), d = m.p.distanceTo(c), q = d + .10 * Math.max(0, S.d.dot(f.clone().negate()) - .6); if (!best || q < best.q) best = { q, t }; } k.at = { t: this.t, v: best.t }; return best.t; }
  /** his blade against the boss of the buckler */
  shield(tn) { const { h, n, H } = this, S = n.steelAt(tn), face = V3(0, 0, 1).applyQuaternion(H.q.buckler), c = H.p.buckler.clone().addScaledVector(face, .05), [a, b] = this.part(S, n, .45, .95), m = nearest(a, b, c, c.clone().addScaledVector(face, .001)), d = c.clone().sub(m.p); n.fix.copy(d).multiplyScalar(.62).clampLength(0, .12); h.lfix.copy(d).multiplyScalar(-.38).clampLength(0, .18); return { p: m.p.clone().add(n.fix), d }; }
  /** first moment, from the contact pose on, at which a blade reaches a body, and the push that makes it land on the surface */
  body(c, foe, A, aim = 0) {
    const o = foe.ctl, p = foe.p, k = foe.name === 'noon' ? 1.12 : 1, side = V3(1, 0, 0).applyAxisAngle(UP, o.yaw), lo = p.pelvis.clone(), hi = p.neck_01.clone().addScaledVector(side, aim || 0), R = .150 * k; let best = null; for (let t = Math.max(A.t, A.T.contact - .035); t <= A.T.follow; t += 1 / 240) { const S = c.steelAt(t), m = nearest(A.type === 'thrust' ? S.b.clone().lerp(S.a, .02) : c === this.n ? S.b.clone().lerp(S.a, .16) : S.a, S.b, lo, hi), g = m.p.distanceTo(m.q) - R; if (!best || g < best.g) best = { g, t, m }; if (g <= (A.type === 'thrust' ? .07 : 0)) break; }
    const n = best.m.p.clone().sub(best.m.q); if (n.lengthSq() < 1e-6) n.copy(o.foe.pos).sub(o.pos); n.y *= .5; const f = c.pos.clone().sub(o.pos).setY(0).normalize(); if (n.dot(f) < 0 || A.type === 'thrust') n.copy(f); n.normalize(); const want = best.m.q.clone().addScaledVector(n, R), d = want.clone().sub(best.m.p); this.lure = { c, d: d.clampLength(0, c === this.n ? .20 : .10), t: best.t }; return { t: Math.max(best.t, A.t + .008), p: want, n };
  }
  /** before contact the corrections grow in, afterwards they fade */
  lead(dt) {
    const { h, n } = this, k = this.atk, A = h.act, ease = 1 - Math.exp(-dt * 11); let on = false;
    if (!this.kiss || this.t - this.kiss.t > .05) for (const c of [h, n]) c.lean.slerp(I, ease);
    if (k && !k.done && k.A === n.act) { const t = this.left(k) / Math.max(.05, n.rate), w = soft(1 - t / .13); if (w > 0) { if (k.answer && A?.type === 'parry') { const m = this.cross(k.A.T.meet, Math.min(A.t + t, A.T.meet)); n.fix.copy(m.d).multiplyScalar(.42).clampLength(0, .30).multiplyScalar(w); h.fix.copy(m.d).multiplyScalar(-.58).clampLength(0, .30).multiplyScalar(w); on = true; } else if (this.covered()) { if (!k.short) { k.short = true; const over = (k.def.thrust ? this.F.clash + .32 : this.F.clash + .14) - this.dist(); if (over > .02) n.move(0, Math.max(.08, t), this.away(n, Math.min(over, .36)), { world: true, keep: true, push: true }); } this.shield(this.when(k)); n.fix.multiplyScalar(w); h.lfix.multiplyScalar(w); on = true; } } }
    if (A?.type === 'cut' && A.met === 'guard' && !A.hit && n.act?.type === 'parry') { const t = (A.T.meet - A.t) / Math.max(.05, h.rate), w = soft(1 - t / .13), m = this.cross(Math.min(n.act.t + t, n.act.T.meet), A.T.meet); n.fix.copy(m.d).multiplyScalar(.45).clampLength(0, .30).multiplyScalar(w); h.fix.copy(m.d).multiplyScalar(-.55).clampLength(0, .30).multiplyScalar(w); on = true; }
    const l = this.lure; if (l) { if (!this.touch) this.lure = null; else { const w = soft(1 - (l.t - l.c.act.t) / .035); l.c.fix.lerp(l.d, w); on = true; } } if (!on) { h.fix.multiplyScalar(1 - ease); n.fix.multiplyScalar(1 - ease); h.lfix.multiplyScalar(1 - ease); }
  }
  /** no blade goes through a body: what would be inside is pushed out along the surface */
  clear(c, foe, P) {
    const out = this.out.get(c), p = foe.p, o = foe.ctl, k = foe.name === 'noon' ? 1.12 : 1; out.multiplyScalar(.80); if (!p.pelvis || Math.hypot(c.pos.x - o.pos.x, c.pos.z - o.pos.z) > 2.9) { if (out.lengthSq() < 1e-7) return; } const d = P.sword.dir.clone().normalize().applyAxisAngle(UP, c.yaw), h = P.sword.grip.clone().applyAxisAngle(UP, c.yaw).add(P.pos), f = c.pos.clone().sub(o.pos).setY(0).normalize(), caps = this.caps(foe, k), s = c.c.steel; h.add(c.fix);
    for (let i = 0; i < 4; i++) { let w = null; const a = h.clone().add(out).addScaledVector(d, s[0]), b = h.clone().add(out).addScaledVector(d, s[1]); for (const [u, v, r] of caps) { const m = nearest(a, b, u, v), g = r - m.p.distanceTo(m.q); if (g > .002 && (!w || g > w.g)) w = { g, n: m.p.clone().sub(m.q) }; } if (!w) break; w.n.y *= .35; if (w.n.lengthSq() < 1e-6) w.n.copy(f); w.n.normalize(); if (w.n.dot(f) < .25) w.n.addScaledVector(f, .8).normalize(); out.addScaledVector(w.n, w.g * 1.05); } out.clampLength(0, .55); P.sword.grip.add(this.local(c, out));
  }
  caps(f, k) { const p = f.p, J = f.J; return [[p.pelvis, f.pt('spine_03', J.spine_03.clone().add(V3(0, .15, .02))), .165 * k], [p.neck_01, f.pt('Head', J.Head.clone().add(V3(0, .09, .01))), .115 * k], [p.upperarm_l, p.upperarm_r, .10 * k], [p.thigh_l, p.calf_l, .095 * k], [p.thigh_r, p.calf_r, .095 * k], [p.calf_l, p.foot_l, .06 * k], [p.calf_r, p.foot_r, .06 * k]]; }
  // ------------------------------------------------ Noon thinks: he watches the distance, the player's habits and his own breath
  mind(dt) {
    const { h, n, M, F, C } = this, A = n.act, r = this.rand; if (this.over || this.asleep) { h.vel2.multiplyScalar(.9); n.vel2.multiplyScalar(.9); return; } const d = this.dist(), to = h.pos.clone().sub(n.pos).setY(0).normalize(), tg = V3(to.z, 0, -to.x), mid = h.pos.clone().add(n.pos).multiplyScalar(-.5).setY(0), home = mid.multiplyScalar(.22).clampLength(0, .28);
    // the hero keeps his own distance
    const hv = V3(); if (!h.act || h.act.type === 'guard' || h.act.type === 'charge') { if (d < F.closest) hv.addScaledVector(to, .55); else if (d > F.far + .15) hv.addScaledVector(to, -.45); if (d > 2.2) hv.add(home); } this.stroll(h, hv, dt, .6);
    if (this.isOpen()) { this.wait += dt; if (this.wait > F.hesitate && A.t < A.T.up - .05) { A.t = A.T.up; this.tell('gather', {}); } n.vel2.multiplyScalar(.9); return; }
    const busy = A && !(A.type === 'probe' || A.type === 'home') && !(STRIKE[A.type] && A.t > A.T.cancel) && !(A.type === 'recoil' && A.t > A.T.cancel) && !(A.type === 'parry' && A.t > A.T.cancel) && !(A.type === 'flinch' && A.t > A.T.cancel);
    if (this.atk && this.atk.A !== A) { this.atk = null; } if (A && STRIKE[A.type] && this.atk?.done && M.list.length && A.t >= A.T.settle - .06 && this.atk.result === 'miss') { this.next(); return; } if (M.counter !== undefined) { M.counter -= dt; if (M.counter <= 0 && !busy) { M.counter = undefined; M.list = [r() < .5 ? 'reap' : 'fall']; this.tell('counter', {}); this.next(.55); return; } }
    if (busy) { n.vel2.multiplyScalar(.9); M.after = true; return; } if (M.after) { M.after = false; if (M.list.length) { this.next(); return; } M.mode = 'circle'; M.t = .75 + 1.25 * r() * (1 - .4 * (1 - this.hp.n / 100)); M.probe = .5 + r(); }
    const v = V3(); M.t -= dt; M.turn -= dt; M.probe -= dt; if (M.turn <= 0) { M.turn = 1.4 + 2.2 * r(); M.side = r() < .22 ? 0 : -M.side || (r() < .5 ? 1 : -1); }
    if (M.mode === 'circle') { v.addScaledVector(to, clamp((d - F.far) * 1.6, -.7, .6)).addScaledVector(tg, M.side * .34).add(home); if (M.probe <= 0 && !A && M.t > .7) { M.probe = 1.6 + 2 * r(); n.begin('probe', { side: r() < .5 ? 1 : -1 }); this.tell('probe', {}); } if (M.t <= 0) { M.mode = 'close'; M.list = this.choose(); } }
    else { v.addScaledVector(to, clamp((d - F.near + .12) * 3, -.5, C.noon.walk)); if (d <= F.near + .04 && Math.abs(turn(n.yaw, Math.atan2(to.x, to.z))) < .25) { this.next(); return; } } this.stroll(n, v, dt, C.noon.walk);
  }
  /** walking: the body waits for a foot that is still behind */
  stroll(c, v, dt, max) { v.clampLength(0, max); const late = c.feet.set ? Math.max(...c.feet.s.map((q, i) => { if (q.w) return 0; const w = c.feet.want(i); return Math.hypot(w.x - q.x, w.z - q.z); })) : 0; v.multiplyScalar(clamp((.27 - late) / .09)); c.vel2.lerp(v, 1 - Math.exp(-dt * 5)); }
  next(wind) { const M = this.M, name = M.list.shift(); if (!name) return; M.mode = 'circle'; M.t = 1; const k = this.strike(name, wind || (M.chain ? this.C.chainWind : 0)); k.next = M.list[0]; M.chain = M.list.length > 0; }
  /** the habits of the player change what comes: a man who always steps left meets the blow that covers the left */
  choose() {
    const C = this.C, r = this.rand, l = this.steps.slice(-4), L = l.filter(x => x > 0).length, R = l.length - L, w = { fall: 1.1, reap: 1, turn: .8, cleave: 1, back: .9, rise: .7, thrust: .9 }; if (this.count === 0) return ['fall']; if (this.count === 1) return ['reap']; if (L >= 2) { w.back += L * .9; w.reap += L * .6; w.fall *= .6; w.thrust *= .6; w.cleave *= .5; } if (R >= 2) { w.cleave += R * .9; w.turn += R * .6; w.fall *= .6; w.thrust *= .6; w.back *= .5; } if (this.h.act?.type === 'guard') { w.fall += 1; w.cleave += .6; } if (this.was) w[this.was] *= .25;
    if (this.count > 4 && r() < .34) return [...C.chains[r() * C.chains.length | 0]]; let s = r() * Object.values(w).reduce((a, b) => a + b, 0); for (const k in w) if ((s -= w[k]) <= 0) { this.was = k; return [k]; } return ['fall'];
  }
}
