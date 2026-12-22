// =====================================================================
// 11c. HOW THE COURIER MOVES
//    Fixed 60 Hz step. The body is steered; the feet are placed in the world and stay there until
//    they lift, so they cannot slide. Hips, spine, head, arms and satchel follow from the feet and
//    from the accelerations. Everything is a blend or a spring: nothing is ever set at once.
// =====================================================================
const T9 = V3(), TUMBLE = [[2, .205], [0, .115], [9, .045], [12, .045], [8, .045], [11, .045], [4, .04], [6, .04]], BLADE_E = new THREE.Quaternion().setFromEuler(new THREE.Euler(.95, .25, .10, 'YXZ')), BLADE_INV = BLADE_E.clone().invert(), BLADE_GRIP = V3(0, .040, 0).applyQuaternion(BLADE_E).add(V3(-.166, .350, .060)).sub(RIG.blade);
const spring = (s, target, w, z, dt) => { const a = (target - s.x) * w * w - 2 * z * w * s.v; s.v += a * dt; s.x += s.v * dt; return s.x; };
const wrap = a => a - TAU * Math.round(a / TAU);
const ease = (o, k, target, rate, dt) => (o[k] += (target - o[k]) * (1 - Math.exp(-rate * dt)));
class Motion {
  constructor(hero, nav, start, yaw) {
    this.h = hero; this.nav = nav; this.p = V3(start.x, 0, start.z); this.y = nav.bil(nav.body, start.x, start.z); this.vx = 0; this.vz = 0; this.yaw = yaw; this.yawV = 0; this.sp = 0; this.phase = 0; this.time = 0;
    this.ground = this.y; this.depth = 0; this.kind = 'cut'; this.idle = 0; this.moving = false; this.pivot = 0; this.stopT = 9; this.travel = 0; this.wet = 0; this.wetTop = 0; this.teeter = 0; this.ev = []; this.look = null;
    this.feet = [0, 1].map(s => { const f = { s, sg: s ? -1 : 1, pos: V3(), from: V3(), to: V3(), down: true, u: 0, s0: 0, yaw, yaw0: yaw, pitch: 0, kind: 'cut', age: 9 }; this.home(f, f.pos); return f; });
    const S = () => ({ x: 0, v: 0 }); this.s = { pitch: S(), roll: S(), drop: S(), sway: S(), pyaw: S(), cyaw: S(), hyaw: S(), hpit: S(), hrol: S(), blade: S(), lean: S(), leanD: S(), headY: S() };
    this.w = { run: 0, walk: 0, wade: 0, skid: 0, warm: 0, teet: 0 }; this.hand = [V3(), V3()]; this.bag = V3(); this.bagP = V3(); this.first = true;
    this.cur = { p: new Float32Array(NB * 3), q: new Float32Array(NB * 4) }; this.prev = { p: new Float32Array(NB * 3), q: new Float32Array(NB * 4) }; this.head = V3(); this.headV = V3(); this.headM = new THREE.Matrix4(); this.chestM = new THREE.Matrix4(); this.caps = Array.from({ length: 9 }, () => new Float32Array(7)); this.tip = V3(0, -.37, 0).applyEuler(new THREE.Euler(.95, .25, .10)).add(V3(-.166, .350, .060)).sub(RIG.blade);        // limbs and blade as capsules, for the cape
    this.fist = V3(); this.wt = Array.from({ length: 4 }, () => V3()); this.wq = new THREE.Quaternion(); this.edge = [V3(), V3()]; this.t = Array.from({ length: 14 }, () => V3()); this.qa = Array.from({ length: 6 }, () => new THREE.Quaternion()); this.eu = new THREE.Euler(0, 0, 0, 'YXZ'); this.m4 = new THREE.Matrix4();
  }
  place(x, z, yaw, cape) { this.p.set(x, 0, z); this.nav.resolve(this.p); this.y = this.nav.bil(this.nav.body, this.p.x, this.p.z); this.ground = this.y; this.vx = this.vz = this.sp = this.yawV = 0; this.yaw = yaw; this.first = true; this.hy = undefined; this.ay = undefined; for (const f of this.feet) { f.down = true; f.yaw = yaw; f.age = 9; this.home(f, f.pos); } cape.first = true; cape.fresh = true; }
  home(f, out) { const ft = this.ft, sw = ft && ft.act === 'swing', y = sw ? ft.yaw : this.yaw, c = Math.cos(y), s = Math.sin(y); let x = f.sg * (.078 + (this.stanceW || 0)), z = f.s ? .022 : -.016; if (ft) { const l = f.s === ft.lead ? 1 : -1, g = sw ? 1 : ft.act === 'roll' ? .6 : ft.guard; z = lerp(z, l > 0 ? (sw && ft.n === 2 ? .165 : .115) : (sw && ft.n === 2 ? -.135 : -.10), g); x += f.sg * .022 * g; if (ft.dead > .01) { z = lerp(z, -.13 + f.sg * .02, ft.dead); } } out.x = this.p.x + x * c + z * s + (ft ? ft.ox : 0); out.z = this.p.z - x * s + z * c + (ft ? ft.oz : 0); this.footAt(out); return out; }
  footAt(o) { this.nav.resolve(o, .055); o.y = this.nav.floor(o.x, o.z, this.y); return o; }
  emit(type, f, k = 1) { this.ev.push({ type, x: f.pos ? f.pos.x : f.x, y: f.pos ? f.pos.y : f.y, z: f.pos ? f.pos.z : f.z, s: f.s || 0, yaw: f.yaw || this.yaw, kind: f.kind || this.kind, k, sp: this.sp }); }

  step(dt, inp) {
    if (this.air) return this.fly(dt); const nav = this.nav, C = CONFIG.move, F = this.feet, ft = this.ft; this.time += dt; this.ev.length = 0; inp = ft.step(dt, inp, this); const act = ft.act, still0 = ft.hold || act === 'roll';
    // --- steering -------------------------------------------------------
    const mag = Math.min(1, Math.hypot(inp.x, inp.z)), wx = mag > .05 ? inp.x : 0, wz = mag > .05 ? inp.z : 0; this.depth = Math.max(0, U.uWaterY.value - this.ground);
    const wade = sstep(.06, .55, this.depth), top = C.run * lerp(1, .42, wade) * (this.kind === 'sand' ? .93 : 1);
    let tx = wx * top, tz = wz * top; const v0 = Math.hypot(this.vx, this.vz), t0 = Math.hypot(tx, tz), dot = v0 > .01 && t0 > .01 ? (tx * this.vx + tz * this.vz) / v0 / t0 : 1;
    if (this.pivot <= 0 && !act && dot < -.35 && v0 > C.run * .55 && t0 > 1 && wade < .5) { this.pivot = C.pivot; this.emit('pivot', this.p); }
    let acc = t0 > .05 ? C.accel : C.brake; if (this.pivot > 0) { this.pivot -= dt; acc = C.brake * 1.5; if (dot < 0) { tx *= .12; tz *= .12; } } acc *= lerp(1, .5, wade);
    let ox = this.vx, oz = this.vz; if (ft.drive) { ox += (ft.vx - ox) * .55; oz += (ft.vz - oz) * .55; if (act === 'hurt' || ft.dying) { ox = ft.vx; oz = ft.vz; } this.vx = ft.vx; this.vz = ft.vz; this.pivot = 0; } else { const dx = tx - ox, dz = tz - oz, dl = Math.hypot(dx, dz), m = Math.min(1, acc * dt / Math.max(dl, 1e-6)); this.vx += dx * m; this.vz += dz * m; }
    const px = this.p.x, pz = this.p.z; let hit = false; const n = Math.max(1, Math.ceil(Math.hypot(this.vx, this.vz) * dt / .04)); for (let i = 0; i < n; i++) { this.p.x += this.vx * dt / n; this.p.z += this.vz * dt / n; hit = nav.resolve(this.p) || hit; }
    if (hit) { const d = this.vx * nav.nx + this.vz * nav.nz; if (d < 0) { this.vx -= d * nav.nx; this.vz -= d * nav.nz; } }
    const mx = (this.p.x - px) / dt, mz = (this.p.z - pz) / dt, real = Math.hypot(mx, mz); this.sp += (real - this.sp) * Math.min(1, dt * 22); this.travel += real * dt;
    // standing at a drop and still pushing: lose balance a little
    { let t = 0; if (hit && !act && t0 > .5 && real < 1) { const f = nav.K.trace(this.p.x - nav.nx * .42, this.y + .5, this.p.z - nav.nz * .42, 0, -1, 0, 1.0, false); if (!f) t = 1; } ease(this, 'teeter', t, t ? 5 : 4, dt); }
    // --- facing: quick, but the body still has to come round ---------------
    { const fc = ft.face(null, t0 > .1), want = fc ? fc.a : t0 > .1 ? Math.atan2(tx, tz) : this.yaw, d = wrap(want - this.yaw), w = fc ? fc.w : this.pivot > 0 ? 17 : 14.5, mxv = fc ? fc.max : 15; this.yawV += (d * w * w - 2 * w * this.yawV) * Math.min(dt, .9 / w); this.yawV = clamp(this.yawV, -mxv, mxv); if (Math.abs(this.yawV * dt) > Math.abs(d) && this.yawV * d > 0) this.yawV = d / dt; this.yaw = wrap(this.yaw + this.yawV * dt); }
    const gy = nav.bil(nav.body, this.p.x, this.p.z); this.ground = gy; this.y += (gy - this.y) * (1 - Math.exp(-dt * 17));
    const sy = Math.sin(this.yaw), cy = Math.cos(this.yaw), sp = this.sp, run = sstep(1.15, 2.35, sp), go = sstep(.12, .7, sp);
    const af = ((this.vx - ox) * sy + (this.vz - oz) * cy) / dt, as = ((this.vx - ox) * cy - (this.vz - oz) * sy) / dt;     // acceleration forwards, and towards the left hand
    // --- gait -------------------------------------------------------------
    const was = this.moving; this.moving = !still0 && sp > (was ? .20 : .30) && (t0 > .05 || sp > .7); if (act || ft.draw > .05 || ft.dying) this.idle = 0; if (this.moving) { this.idle = 0; this.stopT = 0; } else { this.idle += dt; if (was && !act) { this.emit('stop', this.p, sstep(1, 2.6, v0)); this.s.drop.v -= .55 * sstep(.8, 2.6, v0); } this.stopT += dt; }
    const L = (.13 + .19 * sp + .12 * run) * lerp(1, .86, wade), fr = clamp(sp / (2 * L), .6, 2.3), duty = lerp(.62, .25, sstep(.9, 2.35, sp)); if (this.moving && !was) { const lag = f => (f.pos.x - this.p.x) * this.vx + (f.pos.z - this.p.z) * this.vz, r = !F[0].down ? 0 : !F[1].down ? 1 : lag(F[0]) < lag(F[1]) ? 0 : 1; this.phase = duty - r * .5; this.emit('start', this.p, 1); }
    if (this.moving) this.phase += fr * dt; this.fr = fr; this.duty = duty;
    const quick = act === 'swing' ? .105 : act === 'hurt' ? .12 : .19; if (act === 'roll' && ft.t / FT.roll.time > .70 && !this.placed) { this.placed = true; for (const f of F) { f.down = true; f.u = 1; f.age = 9; f.yaw = ft.yaw; this.home(f, f.pos); f.pitch = 0; } } if (act !== 'roll') this.placed = false;
    if (act !== 'roll') for (const f of F) { f.age += dt; const o = F[1 - f.s];
      if (this.moving) { const ph = ((this.phase + f.s * .5) % 1 + 1) % 1;
        if (f.down) { const rx = this.p.x - f.pos.x, rz = this.p.z - f.pos.z; const back = (rx * this.vx + rz * this.vz) / Math.max(sp, .1); if (ph >= duty || back > .30) this.lift(f, ph >= duty ? (ph - duty) / (1 - duty) : 0); }
        if (!f.down) { const s = ph < duty ? 1 : (ph - duty) / (1 - duty); f.u = Math.max(f.u, clamp((s - f.s0) / Math.max(.05, 1 - f.s0))); if (ph < duty && f.u < .5 && f.age < .09) f.u = Math.min(1, f.u + dt * 9);
          const land = (1 - f.u) * (1 - f.s0) * (1 - duty) / fr + duty / fr * .5, k = Math.min(land, .30), w = lerp(.066, .040, run); f.to.x = this.p.x + this.vx * k + f.sg * w * cy; f.to.z = this.p.z + this.vz * k - f.sg * w * sy; this.footAt(f.to); f.yaw = this.yaw - f.sg * .06; } }
      else if (f.down) { this.home(f, f.to); const d = Math.hypot(f.to.x - f.pos.x, f.to.z - f.pos.z), a = Math.abs(wrap(this.yaw - f.yaw)); if (still0 ? o.down && f.age > .03 && (d > .05 || a > .6) && (f.s === ft.lead || Math.hypot(this.home(o, T9).x - o.pos.x, T9.z - o.pos.z) < .06 || o.age < .3) : o.down && o.age > .05 && f.age > .1 && (d > (this.stopT < .5 ? .05 : .10) || a > .55)) { this.lift(f, 0); } }
      else { this.home(f, f.to); f.yaw = (act === 'swing' ? ft.yaw : this.yaw) + f.sg * (ft.guard > .3 || act ? (f.s === ft.lead ? .05 : .55) : .16); f.u += dt / quick; }
      if (!f.down && f.u >= 1) { f.down = true; f.u = 1; f.pos.copy(f.to); f.kind = nav.kind; nav.floor(f.pos.x, f.pos.z, this.y); f.kind = nav.kind; this.kind = f.kind; f.age = 0; f.vy = 0; this.emit('step', f, this.moving ? lerp(.45, 1, run) : act === 'swing' ? .55 + .2 * ft.n : .3); }
      if (!f.down) { const u = f.u, e = u * u * (3 - 2 * u), kick = run * (this.moving ? 1 : 0), dy = f.to.y - f.from.y, up = (this.moving ? .052 + .045 * run : .035) + Math.max(0, dy) * .55 + wade * .05; f.pos.x = lerp(f.from.x, f.to.x, e); f.pos.z = lerp(f.from.z, f.to.z, e); f.pos.y = lerp(f.from.y, f.to.y, sstep(dy > 0 ? 0 : .35, dy > 0 ? .6 : 1, u)) + up * Math.sin(Math.PI * Math.pow(u, .8)) + kick * .085 * Math.sin(Math.PI * clamp(u / .62)) ** 2; } }

    this.pose(dt, { act, ft, F, sy, cy, run, go, af, as, duty });
  }
  pose(dt, { act, ft, F, sy, cy, run, go, af, as, duty }) {
    // --- blends -------------------------------------------------------------
    const W = this.w; ease(W, 'run', run * go, 12, dt); ease(W, 'walk', go * (1 - run), 10, dt); ease(W, 'wade', sstep(.16, .5, this.depth), 5, dt); ease(W, 'skid', this.pivot > 0 ? 1 : 0, this.pivot > 0 ? 26 : 9, dt); ease(W, 'teet', this.teeter, 8, dt);
    const ic = this.idle % 24, looking = this.idle > 6 && ic > 6 && ic < 10.6, warming = this.idle > 6 && ic >= 11.2 && ic < 18.5; ease(W, 'warm', warming ? 1 : 0, warming ? 3.2 : 7, dt); this.warming = W.warm;
    const PP = ft.P, fw = ft.w, tk = ft.tuck, dd = ft.dead; const s = this.s, P2 = TAU * this.phase, mid = Math.cos(2 * (P2 - Math.PI * duty)), st = Math.cos(P2 - Math.PI * duty), breath = Math.sin(this.time * 1.75), shiftT = Math.sin(this.time * .42 + 1.3 * Math.sin(this.time * .17)), still = 1 - go;
    this.stanceW = .012 * W.warm + .03 * W.teet;
    // --- hips ----------------------------------------------------------------
    spring(s.pitch, (this.air ? this.air.pitch || 0 : 0) + clamp(af * .0165, -.34, .30) + W.run * .20 + W.walk * .05 + W.wade * go * .10 - W.skid * .30 + W.teet * .10 * Math.sin(this.time * 9), 13, .72, dt);
    spring(s.roll, clamp(as * .013, -.26, .26) * go + W.teet * .10 * Math.sin(this.time * 7.1), 12, .75, dt); spring(s.drop, 0, 15, .62, dt);
    spring(s.sway, W.walk * .020 * st + still * .016 * shiftT, 16, 1, dt);
    const pyaw = -(W.run * .17 + W.walk * .12) * Math.cos(P2), roll2 = -(W.run * .07 + W.walk * .055) * st;
    let hipY = RIG.hipY - .006 + breath * .0016 * still - W.run * .026 - W.walk * .008 - W.skid * .055 - W.wade * .010 - W.warm * .010 + (W.walk * .009 - W.run * .030) * mid * go + s.drop.x - .010 * Math.abs(shiftT) * still - PP.dr * fw - .130 * tk - .152 * dd;
    const T = this.t, A = T[0].set(this.p.x + s.sway.x * cy + PP.fw * fw * sy, 0, this.p.z - s.sway.x * sy + PP.fw * fw * cy); let lim = 9;
    if (act !== 'roll') for (const f of F) if (f.down) { const ax = f.pos.x - (A.x + f.sg * RIG.hipX * cy), az = f.pos.z - (A.z - f.sg * RIG.hipX * sy), back = -(ax * sy + az * cy), rise = Math.min(.055, Math.max(0, back - .05) * .45), h2 = Math.max(.02, (.2795) ** 2 - ax * ax - az * az); lim = Math.min(lim, f.pos.y + RIG.ankle + rise + Math.sqrt(h2) - this.y); }
    this.hy = this.hy === undefined ? hipY : this.hy + (Math.max(lerp(.225, .150, Math.max(tk, dd)), Math.min(hipY, lim)) - this.hy) * (1 - Math.exp(-dt * 38)); A.y = this.y + this.hy;
    const Q = this.qa, qp = Q[0].setFromEuler(this.eu.set(s.pitch.x * .62 + PP.hp * fw + .10 * tk + .34 * dd, this.yaw + pyaw * (1 - fw) + PP.hy * fw, s.roll.x * .8 + roll2 + still * .025 * shiftT, 'YXZ')); this.set(BN.pel, A, qp);
    // --- chest: turns against the hips ------------------------------------------
    const wa = T[1].set(0, RIG.waist - RIG.hipY, 0).applyQuaternion(qp).add(A), lookT = looking ? Math.sin((ic - 6) / 4.6 * TAU) : 0, qc = Q[1].setFromEuler(this.eu.set(s.pitch.x + breath * .014 * still + W.warm * .10 + W.run * .035 * mid + PP.cp * fw + 1.72 * tk + (.86 + .03 * Math.sin(this.time * 3)) * dd, this.yaw + PP.cy * fw - pyaw * (1 - fw) * 1.25 + lookT * .22 + W.skid * -.35 * Math.sign(this.yawV || 1), s.roll.x - roll2 * .7 - still * .035 * shiftT + PP.cr * fw + .10 * dd, 'YXZ')); this.set(BN.chest, wa, qc);
    this.chestM.compose(wa, qc, T[13].set(1, 1, 1)); this.chestM.multiply(this.m4.makeTranslation(-BIND[1].x, -BIND[1].y, -BIND[1].z));
    // --- head: steadier than the body, and curious -------------------------------
    const hd = T[2].set(0, .715 - RIG.waist, 0).applyQuaternion(qc).add(wa); let ly = 0, lp = -.04;
    { let best = 0; this.look = null; for (const q of ft.look && !dd ? [{ x: ft.look.p.x, y: ft.look.y + ft.look.k.height, z: ft.look.p.z, r: 9, k: 3 }] : this.poi || []) { const ex = q.x - hd.x, ez = q.z - hd.z, d = Math.hypot(ex, ez), a = wrap(Math.atan2(ex, ez) - this.yaw), k = (1 - d / q.r) * (Math.abs(a) < 1.9 ? 1 : 0) * q.k; if (k > best) { best = k; ly = clamp(a, -1.15, 1.15); lp = clamp(-Math.atan2(q.y - hd.y, d), -.42, .5); this.look = q; } }
      const k = lerp(1, ft.look ? .8 : .38, W.run) * sstep(0, .12, best) * (act === 'swing' ? .6 : 1); ly *= k; lp = lerp(-.04, lp, k); }
    if (looking) { ly = lookT * 1.0; lp = -.12 + .16 * Math.sin((ic - 6) * 1.9); } ly = lerp(ly, .06 * Math.sin(this.time * 2.1), W.warm); lp = lerp(lp, .34, W.warm) + 1.02 * dd; ly *= 1 - Math.max(tk, dd); if (this.moving) ly = clamp(ly + this.yawV * .05, -1.15, 1.15);
    spring(s.hyaw, ly + .05 * Math.sin(this.time * .37) * still, 7.5, .85, dt); spring(s.hpit, lp + s.pitch.x * .32 - W.teet * .1, 9, .8, dt); spring(s.hrol, -s.hyaw.x * .13 + s.roll.x * .35 + .05 * shiftT * still, 8, .8, dt);
    const bob = spring(s.headY, 0, 24, .5, dt); s.headY.v -= (A.y - (this.ay ?? A.y)) * 7; this.ay = A.y; hd.y += clamp(bob, -.02, .02);
    const qh = Q[2].setFromEuler(this.eu.set(s.hpit.x + 2.15 * tk + PP.cp * fw * .35, this.yaw + s.hyaw.x + PP.cy * fw * .18, s.hrol.x + dd * .12, 'YXZ')); hd.add(T[3].set(HEAD.x, HEAD.y - .715, HEAD.z).applyQuaternion(qh)); if (!this.first) this.headV.set((hd.x - this.head.x) / dt, (hd.y - this.head.y) / dt, (hd.z - this.head.z) / dt); this.head.copy(hd); this.set(BN.head, hd, qh);
    // --- legs -------------------------------------------------------------------
    for (const f of F) { const hip = T[3].set(f.sg * RIG.hipX, 0, 0).applyQuaternion(qp).add(A), an = T[4].copy(f.pos); an.y += RIG.ankle; if (tk > 0) { const u = T[5].set(f.sg * .078, -.085, .165).applyQuaternion(Q[3].setFromEuler(this.eu.set(0, this.yaw, 0))).add(A); an.lerp(u, tk); } const bx = hip.x - f.pos.x, bz = hip.z - f.pos.z, back = bx * sy + bz * cy; let pit;
      if (f.down) { const r = clamp((back - .045) * 5.2, 0, .85) * go; pit = r - .32 * Math.exp(-f.age * 34) * W.walk; const toe = .058; an.y += Math.sin(r) * toe * 1.15; an.x += (1 - Math.cos(r)) * toe * sy; an.z += (1 - Math.cos(r)) * toe * cy; } else if (act === 'roll') pit = 0; else pit = (this.moving ? lerp(.55, 1.05, run) * Math.sin(Math.PI * clamp(f.u * 1.25)) - .30 * sstep(.6, 1, f.u) : .30 * Math.sin(Math.PI * f.u));
      pit = lerp(pit, .75, tk); pit = lerp(pit, 1.15, dd); if (dd > .02) { an.y += .012 * dd; } f.pitch += (pit - f.pitch) * (1 - Math.exp(-dt * 40)); const pole = T[5].set(sy + f.sg * .16 * cy, .15, cy - f.sg * .16 * sy); this.ik(hip, an, RIG.leg[0], RIG.leg[1], pole, BN.th[f.s], BN.sh[f.s]);
      const fq = Q[3].setFromEuler(this.eu.set(f.pitch, f.down ? f.yaw : lerp(f.yaw0, f.yaw, sstep(0, .6, f.u)), 0, 'YXZ')); this.set(BN.ft[f.s], T[6], fq); }
    // --- arms --------------------------------------------------------------------
    for (const k of [0, 1]) { const sg = k ? -1 : 1, H = this.hand[k], sw = (k ? 1 : -1) * Math.cos(P2), O = T[7];
      k ? O.set(-.172, .374, .090) : O.set(.088, .530, .122); O.y += breath * .004 * still;                                              // right hand by the hilt, left on the satchel strap
      const arm = (amp, bnd, out, back) => { const a = amp * sw - back, b = bnd + .22 * sw * amp; return T[8].set(sg * (RIG.shX + out), RIG.shY - RIG.arm[0] * Math.cos(a) - RIG.arm[1] * Math.cos(a + b), RIG.arm[0] * Math.sin(a) + RIG.arm[1] * Math.sin(a + b)); };
      O.lerp(arm(.42, .42, .045, .02), W.walk * .92); O.lerp(arm(1.02, 1.35, .030, .30), W.run); O.lerp(T[8].set(sg * .285, .60 + .035 * Math.sin(this.time * 2.3 + k * 2), .070 + .05 * sw * go), W.wade * .9);
      O.lerp(T[8].set(sg * .27, .66, k ? .10 : -.06), W.skid * .85); O.lerp(T[8].set(sg * .29, .66 + .10 * Math.sin(this.time * 10 + k * 2.4), .06 + .09 * Math.cos(this.time * 10 + k * 2.4)), W.teet);
      const rub = Math.sin(this.time * 5.2) * sstep(.6, 1, Math.sin(this.time * .9) * .5 + .8); O.lerp(T[8].set(sg * .072, .762 + sg * .014 * rub, .222 + .008 * Math.sin(this.time * 1.3 + k)), W.warm);
      if (fw > .001) { if (k) { const ce = Math.cos(PP.el); O.lerp(T[8].set(-RIG.shX + PP.r * Math.sin(PP.az) * ce, RIG.shY + PP.r * Math.sin(PP.el), PP.r * Math.cos(PP.az) * ce), fw); } else O.lerp(T[8].set(PP.lx, PP.ly, PP.lz), fw); }
      if (ft.fling > .01) O.lerp(T[8].set(sg * .30, .70 + .05 * sg, -.02), ft.fling * .8 * (1 - fw)); if (tk > 0) O.lerp(T[8].set(sg * .150, .470, .150), tk); if (dd > .01) O.lerp(T[8].set(sg * .125, .372, .100), dd);
      if (this.first) H.copy(O); const kk = act === 'swing' && k ? lerp(1 - Math.exp(-dt * 26), 1, sstep(0, .05, ft.t)) : 1 - Math.exp(-dt * (act ? 34 : 26)); H.lerp(O, kk);
      const sh = T[9].set(sg * RIG.shX, RIG.shY, 0).applyMatrix4(this.chestM), ha = T[10].copy(H).applyMatrix4(this.chestM), pole = T[11].set(sg * lerp(.55, .8, W.warm), -.35, -.85).applyQuaternion(qc); this.ik(sh, ha, RIG.arm[0], RIG.arm[1], pole, BN.ua[k], BN.fa[k], true); this.cap(k * 2, sh, this.cur.p, BN.fa[k], .046); this.cap(k * 2 + 1, null, this.cur.p, BN.fa[k], .040, ha); if (k) this.fist.copy(T[6]); }
    // --- satchel: a weight on a strap; blade: stiff, with a little rattle ------------
    { const a = T[3].copy(RIG.bag).sub(BIND[0]).applyQuaternion(qp).add(A), Ln = .13, b = this.bag, c = this.bagP; if (this.first) { b.set(a.x, a.y - Ln, a.z); c.copy(b); } const ax = b.x - c.x, ay = b.y - c.y, az = b.z - c.z; c.copy(b); b.x += ax * .955; b.y += ay * .955 - 9.8 * dt * dt; b.z += az * .955;
      for (let i = 0; i < 3; i++) { b.sub(a); b.multiplyScalar(Ln / Math.max(.01, b.length())); const out = b.x * cy - b.z * sy; if (out < .004) { b.x += (.004 - out) * cy; b.z -= (.004 - out) * sy; } if (out > .075) { b.x += (.075 - out) * cy; b.z -= (.075 - out) * sy; } b.add(a); }
      const d = T[4].subVectors(b, a).normalize(), z = T[5].set(sy, 0, cy); this.basis(d, z, Q[3]); this.set(BN.bag, a, Q[3]); }
    spring(s.blade, clamp(-af * .012, -.3, .3) + W.run * (.10 + .10 * mid), 14, .35, dt); { const o = T[3].copy(RIG.blade).sub(BIND[0]).applyQuaternion(qp).add(A); Q[3].setFromEuler(this.eu.set(s.blade.x, 0, 0)).premultiply(qp); if (ft.draw > .001) this.wield(o, Q[3], qc, ft, fw); this.set(BN.blade, o, Q[3]); const c = this.caps[8], e = T[4].copy(this.tip).applyQuaternion(Q[3]).add(o); c[0] = o.x; c[1] = o.y; c[2] = o.z; c[3] = e.x; c[4] = e.y; c[5] = e.z; c[6] = .022; }
    for (const k of [0, 1]) { const P = this.cur.p, t = BN.th[k] * 3, h = BN.sh[k] * 3, f = BN.ft[k] * 3, a = this.caps[4 + k * 2], b = this.caps[5 + k * 2]; for (let e = 0; e < 3; e++) { a[e] = P[t + e]; a[e + 3] = b[e] = P[h + e]; b[e + 3] = P[f + e]; } a[6] = .060; b[6] = .048; }
    if (act === 'roll' && ft.rho > 0) this.tumble(ft);
    // --- water on the clay ------------------------------------------------------------
    if (this.depth > .04) { this.wet = 1; this.wetTop = Math.max(this.wetTop - dt * .02, this.depth + .05); } else { this.wet = Math.max(0, this.wet - dt / 11); this.wetTop = Math.max(.05, this.wetTop - dt * .016); }
    // --- flame: heavier than air, always late ----------------------------------------------
    { const r = Math.SQRT1_2, vr = (this.headV.x - this.headV.z) * r, vd = (this.headV.x + this.headV.z) * r; spring(s.lean, clamp(-vr * .20, -.75, .75), 11, .42, dt); spring(s.leanD, clamp(vd * .06, -.2, .2), 9, .5, dt); }
    if (this.first) { this.prev.p.set(this.cur.p); this.prev.q.set(this.cur.q); this.first = false; }
  }
  // the blade leaves the hip for the hand: handle in the fist, edge turned into the cut
  wield(o, q, qc, ft, w) {
    const P = ft.P, [D, X, Z, H] = this.wt, ba = lerp(-2.75, P.ba, w), be = lerp(-.35, P.be, w), v = P.v * w, ce = Math.cos(be), se = Math.sin(be), ca = Math.cos(ba), sa = Math.sin(ba); D.set(sa * ce, se, ca * ce); X.set(lerp(ca, sa * se, v), lerp(0, -ce, v), lerp(-sa, ca * se, v)); X.addScaledVector(D, -X.dot(D)).normalize(); D.applyQuaternion(qc); X.applyQuaternion(qc);
    const e = this.m4.elements; Z.set(-D.x, -D.y, -D.z); H.crossVectors(X, Z); e[0] = X.x; e[1] = X.y; e[2] = X.z; e[3] = 0; e[4] = Z.x; e[5] = Z.y; e[6] = Z.z; e[7] = 0; e[8] = H.x; e[9] = H.y; e[10] = H.z; e[11] = 0; e[12] = e[13] = e[14] = 0; e[15] = 1; const qh = this.wq.setFromRotationMatrix(this.m4).multiply(BLADE_INV), k = sstep(0, 1, ft.draw); H.copy(BLADE_GRIP).applyQuaternion(qh).multiplyScalar(-1).add(this.fist); q.slerp(qh, k); o.lerp(H, k);
    this.edge[0].copy(D).multiplyScalar(.12).add(this.fist); this.edge[1].copy(D).multiplyScalar(.435).add(this.fist);
  }
  // the roll: the tucked body is one stiff ball that turns once and always rests on the ground
  tumble(ft) {
    const c = this.cur, P = c.p, k = ft.tuck, q = this.wq.setFromAxisAngle(this.wt[0].set(ft.az, 0, -ft.ax), ft.rho), C = this.wt[1].set(this.p.x + ft.ax * .16 * k, this.y + .33 - .06 * k, this.p.z + ft.az * .16 * k), v = this.wt[2], b = this.wt[3], r = this.qa[4]; let low = 9; const turn = (a, i) => { v.set(a[i] - C.x, a[i + 1] - C.y, a[i + 2] - C.z).applyQuaternion(q).add(C); a[i] = v.x; a[i + 1] = v.y; a[i + 2] = v.z; };
    for (let i = 0; i < NB; i++) { turn(P, i * 3); r.fromArray(c.q, i * 4).premultiply(q).normalize().toArray(c.q, i * 4); } for (const [i, rad] of TUMBLE) low = Math.min(low, P[i * 3 + 1] - rad); v.set(0, .15, 0).applyQuaternion(r.fromArray(c.q, BN.chest * 4)); low = Math.min(low, P[BN.chest * 3 + 1] + v.y - .125); const up = (this.y - low) * sstep(0, .12, ft.t / FT.roll.time) * (1 - sstep(.88, 1, ft.t / FT.roll.time)); for (let i = 0; i < NB; i++) P[i * 3 + 1] += up;
    for (const a of this.caps) { turn(a, 0); turn(a, 3); a[1] += up; a[4] += up; } this.m4.makeRotationFromQuaternion(q); b.copy(C).applyQuaternion(q); this.m4.setPosition(C.x - b.x, C.y - b.y + up, C.z - b.z); this.chestM.premultiply(this.m4); const h = BN.head * 3; this.head.set(P[h], P[h + 1], P[h + 2]);
  }
  // carried: somebody else says where the body is. a = { x, y, z, yaw, pitch, roll, tuck, rho, open, stand }
  fly(dt) {
    const a = this.air, ft = this.ft, F = this.feet; this.time += dt; this.ev.length = 0; const vx = (a.x - this.p.x) / dt, vz = (a.z - this.p.z) / dt, vy = (a.y - this.y) / dt; this.p.x = a.x; this.p.z = a.z; this.y = this.ground = a.y; this.depth = 0; this.vx = clamp(vx, -16, 16); this.vz = clamp(vz, -16, 16); this.vy = vy; this.idle = 0; this.moving = false; this.pivot = 0;
    const d = wrap(a.yaw - this.yaw), w = 24; this.yawV += (d * w * w - 2 * w * this.yawV) * Math.min(dt, .9 / w); this.yawV = clamp(this.yawV, -24, 24); this.yaw = wrap(this.yaw + this.yawV * dt); this.sp += ((a.stand ? 0 : Math.hypot(this.vx, this.vz)) - this.sp) * Math.min(1, dt * 12);
    const sy = Math.sin(this.yaw), cy = Math.cos(this.yaw), fold = a.tuck > .02; ft.act = fold ? 'roll' : null; ft.tuck = a.tuck; ft.rho = fold ? a.rho : 0; ft.ax = sy; ft.az = cy; ft.t = FT.roll.time * .5; ft.fling += ((a.open || 0) - ft.fling) * (1 - Math.exp(-dt * 14)); ft.hold = ft.drive = false; ft.dead = 0; ft.w *= Math.exp(-dt * 12); ft.draw *= Math.exp(-dt * 12);
    // legs: standing on something that moves, or trailing behind the body
    for (const f of F) { const kick = Math.sin(this.time * 9 + f.s * 2.6) * .035, tr = a.stand ? 0 : .20 + .06 * f.sg, wid = a.stand ? .105 : .075, up = a.stand ? 0 : .10 + .05 * f.sg + kick; f.down = !!a.stand; f.age = 9; f.u = 1; f.yaw = f.yaw0 = this.yaw + (a.stand ? f.sg * .3 : 0); f.pos.set(a.x + f.sg * wid * cy - sy * (tr - (a.stand ? f.sg * .06 : 0)), a.y + up, a.z - f.sg * wid * sy - cy * (tr - (a.stand ? f.sg * .06 : 0))); f.kind = 'cut'; }
    this.pose(dt, { act: ft.act, ft, F, sy, cy, run: 0, go: 0, af: 0, as: clamp(this.yawV, -8, 8) * 1.4, duty: .5 });
  }
  // back on two feet
  touch(nav, dir) { this.air = null; this.nav = nav; const ft = this.ft; ft.act = null; ft.tuck = 0; ft.rho = 0; for (const f of this.feet) { f.down = true; f.age = 9; f.yaw = this.yaw; this.home(f, f.pos); } this.s.drop.v -= 1.5; this.s.pitch.v += 3; this.vx *= .25; this.vz *= .25; this.stopT = 0; }
  begin() { this.prev.p.set(this.cur.p); this.prev.q.set(this.cur.q); }
  lift(f, s0) { f.down = false; f.u = 0; f.s0 = clamp(s0, 0, .9); f.from.copy(f.pos); f.yaw0 = f.yaw; f.age = 0; this.emit('lift', f, this.moving ? 1 : .3); }
  cap(i, a, P, j, r, b) { const c = this.caps[i], m = j * 3; for (let e = 0; e < 3; e++) { c[e] = a ? a.getComponent(e) : P[m + e]; c[e + 3] = b ? b.getComponent(e) : P[m + e]; } c[6] = r; }
  set(i, p, q) { const c = this.cur; c.p[i * 3] = p.x; c.p[i * 3 + 1] = p.y; c.p[i * 3 + 2] = p.z; c.q[i * 4] = q.x; c.q[i * 4 + 1] = q.y; c.q[i * 4 + 2] = q.z; c.q[i * 4 + 3] = q.w; }
  basis(dir, pole, q) { const e = this.m4.elements, yx = -dir.x, yy = -dir.y, yz = -dir.z; let d = pole.x * yx + pole.y * yy + pole.z * yz, zx = pole.x - yx * d, zy = pole.y - yy * d, zz = pole.z - yz * d; let l = Math.hypot(zx, zy, zz); if (l < 1e-4) { zx = 0; zy = -yz; zz = yy; l = Math.hypot(zy, zz) || 1; } zx /= l; zy /= l; zz /= l; e[0] = yy * zz - yz * zy; e[1] = yz * zx - yx * zz; e[2] = yx * zy - yy * zx; e[3] = 0; e[4] = yx; e[5] = yy; e[6] = yz; e[7] = 0; e[8] = zx; e[9] = zy; e[10] = zz; e[11] = 0; e[12] = e[13] = e[14] = 0; e[15] = 1; return q.setFromRotationMatrix(this.m4); }
  // two bones to a target; the joint bends towards the pole. Leaves the reached end point in t[6]
  ik(a, b, l1, l2, pole, i1, i2, back = false) { const T = this.t, D = T[12].subVectors(b, a), len = D.length() || 1e-4, d = clamp(len, Math.abs(l1 - l2) + .01, (l1 + l2) * .9995); D.multiplyScalar(1 / len); const c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), sn = Math.sqrt(1 - c * c), pd = pole.dot(D), P = T[13].copy(pole).addScaledVector(D, -pd); P.multiplyScalar(1 / (P.length() || 1));
    const jx = a.x + (D.x * c + P.x * sn) * l1, jy = a.y + (D.y * c + P.y * sn) * l1, jz = a.z + (D.z * c + P.z * sn) * l1, ex = a.x + D.x * d, ey = a.y + D.y * d, ez = a.z + D.z * d, v = T[6], q = this.qa[4]; if (back) P.negate();
    v.set(jx - a.x, jy - a.y, jz - a.z).multiplyScalar(1 / l1); this.basis(v, P, q); this.set(i1, a, q); v.set(ex - jx, ey - jy, ez - jz).multiplyScalar(1 / l2); this.basis(v, P, q); T[6].set(jx, jy, jz); this.set(i2, T[6], q); T[6].set(ex, ey, ez); }
  // blend the last two steps and hand the bones to the GPU
  show(k) { const { prev: a, cur: b } = this, q = this.qa[5], v = this.t[13], o = this.t[12], one = this.t[11].set(1, 1, 1); for (let i = 0; i < NB; i++) { const p = i * 3, r = i * 4, s = a.q[r] * b.q[r] + a.q[r + 1] * b.q[r + 1] + a.q[r + 2] * b.q[r + 2] + a.q[r + 3] * b.q[r + 3] < 0 ? -1 : 1; q.set(lerp(a.q[r] * s, b.q[r], k), lerp(a.q[r + 1] * s, b.q[r + 1], k), lerp(a.q[r + 2] * s, b.q[r + 2], k), lerp(a.q[r + 3] * s, b.q[r + 3], k)).normalize(); v.set(lerp(a.p[p], b.p[p], k), lerp(a.p[p + 1], b.p[p + 1], k), lerp(a.p[p + 2], b.p[p + 2], k)); if (i === BN.head) this.headM.compose(v, q, one); v.sub(o.copy(BIND[i]).applyQuaternion(q)); this.h.bones[i].compose(v, q, one); } }
}
