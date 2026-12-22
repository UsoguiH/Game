// =====================================================================
// 11k. THE COURIER FIGHTS: swings, rolls, being hurt, going out
//      A pose is a set of numbers: where the hand is on its arc round the shoulder, where the blade points, how the body twists.
//      Phases are measured in seconds; a blow lands when the blade really passes the target.
// =====================================================================
// az/el/r = hand round the shoulder, ba/be = blade direction, v = 0 edge leads sideways, 1 edge leads downwards, cy/cp/cr = chest, hy/hp = hips, dr = crouch, fw = weight forward, lx/ly/lz = left hand
const PK = ['az', 'el', 'r', 'ba', 'be', 'v', 'cy', 'cp', 'cr', 'hy', 'hp', 'dr', 'fw', 'lx', 'ly', 'lz'];
const PO = (...a) => Object.fromEntries(PK.map((k, i) => [k, a[i]]));
const GUARD = PO(-.10, -.52, .205, .30, .62, 0, -.16, .10, 0, -.10, .03, .022, .00, .135, .520, .165);
const SWING = [
  { a: PO(-2.05, .10, .215, -2.70, .42, 0, -.66, -.02, -.05, -.30, .02, .026, -.030, .165, .600, .150), b: PO(.98, -.42, .240, 1.95, -.22, 0, .66, .20, .06, .28, .08, .036, .045, .215, .560, -.070) },     // right to left
  { a: PO(1.18, -.30, .205, 2.55, -.18, 0, .74, .08, .05, .34, .04, .036, .010, .200, .520, -.060), b: PO(-1.62, .20, .245, -2.10, .34, 0, -.62, .04, -.06, -.28, .06, .030, .050, .160, .610, .160) },    // back again, rising
  { a: PO(-.62, 1.32, .225, -.30, 2.35, 1, -.44, -.30, -.04, -.22, -.08, -.004, -.050, .150, .700, .165), b: PO(.42, -.95, .235, .22, -.62, 1, .40, .58, .04, .24, .26, .072, .085, .190, .470, -.090) },      // over the head and down
];
class Fight {
  constructor(m) { this.m = m; m.ft = this; this.reset(); }
  reset() { this.act = null; this.t = 0; this.n = 0; this.buf = null; this.P = { ...GUARD }; this.P0 = { ...GUARD }; this.w = 0; this.draw = 0; this.since = 99; this.tuck = 0; this.rho = 0; this.inv = 0; this.hurtT = 9; this.dead = 0; this.dying = false; this.deadT = 0; this.vx = this.vz = 0; this.target = null; this.lead = 0; this.ax = 1; this.az = 0; this.fast = false; this.combo = 0; this.rest = 9; this.fling = 0; this.ox = 0; this.oz = 0; this.guard = 0; this.look = null; this.roll0 = null; this.drive = false; this.hold = false; this.strike = false; this.did = null; this.cool = 0; }
  press(k) { this.buf = { k, t: 0 }; }
  get busy() { return !!this.act || this.dying; }
  get phase() { if (!this.act || this.act === 'roll' || this.act === 'hurt') return this.act || 'none'; const q = FT.swing[this.n]; return this.t < q[0] ? 'anticipation' : this.t < q[0] + q[1] ? 'strike' : 'recovery'; }
  start(k, inp) {
    const m = this.m, mag = Math.hypot(inp.x, inp.z), D = this.D; this.buf = null; m.idle = 0;
    if (k === 'roll') { const a = mag > .2 ? Math.atan2(inp.x, inp.z) : m.yaw; this.act = 'roll'; this.t = 0; this.ax = Math.sin(a); this.az = Math.cos(a); this.yaw = a; this.combo = 0; this.rest = 9; this.since = Math.min(this.since, 1.2); m.emit('roll', m.p, 1); D.noiseUp(3.6); this.did = 'roll'; return; }
    this.n = this.rest < .32 && this.combo < 2 ? this.combo + 1 : 0; this.combo = this.n; this.act = 'swing'; this.t = 0; this.since = 0; this.did = 'swing'; Object.assign(this.P0, this.P); this.cap0 = { ...this.P }; this.hits = new Set(); this.struck = false; this.lead = this.n === 1 ? 0 : 1;
    // help the hand: turn towards what the player is clearly aiming at, and step so the blade arrives with its middle, not its tip
    let a = mag > .2 ? Math.atan2(inp.x, inp.z) : m.yaw, best = 9; this.target = null; if (this.aimYaw !== undefined && this.aimYaw !== null) a = this.aimYaw; for (const e of D.foes) { if (e.dead) continue; const dx = e.p.x - m.p.x, dz = e.p.z - m.p.z, d = Math.hypot(dx, dz) - e.k.r, t = Math.abs(wrap(Math.atan2(dx, dz) - a)); if (d > 1.75 || t > (mag > .2 ? 1.25 : 2.2) || Math.abs(e.y - m.y) > .8) continue; const s = d + t * .55; if (s < best) { best = s; this.target = e; } }
    let step = FT.step[this.n]; if (this.target) { const e = this.target, dx = e.p.x - m.p.x, dz = e.p.z - m.p.z; a = Math.atan2(dx, dz); step = clamp(Math.hypot(dx, dz) - e.k.r - (this.n === 2 ? .50 : .46), -.04, step + .34); } if (this.aimYaw !== undefined && this.aimYaw !== null) { a = this.aimYaw; this.aimYaw = null; step = .10; this.target = null; } this.yaw = a; this.ax = Math.sin(a); this.az = Math.cos(a); this.step_ = step;
  }
  hurt(dx, dz, big) { const m = this.m; this.act = 'hurt'; this.t = 0; this.hurtT = 0; this.big = big; this.buf = null; this.combo = 0; this.rest = 9; const v = big ? 4.6 : 3.3; this.vx = dx * v; this.vz = dz * v; this.inv = .85; const s = Math.sin(m.yaw), c = Math.cos(m.yaw), f = dx * s + dz * c, l = dx * c - dz * s; m.s.pitch.v += f * (big ? 9 : 6.5); m.s.roll.v -= l * (big ? 9 : 6.5); m.s.hpit.v -= f * 9; m.s.drop.v -= big ? 1.0 : .6; this.fling = 1; m.idle = 0; this.lead = l > 0 ? 0 : 1; }
  die(dx, dz) { this.dying = true; this.deadT = 0; this.act = null; this.vx = dx * 2.0; this.vz = dz * 2.0; m0(this.m); this.buf = null; }
  // returns the movement the legs should follow
  step(dt, inp, m) {
    if (this.buf && (this.buf.t += dt) > FT.buffer + 1e-6) this.buf = null; this.rest += dt; this.since += dt; this.hurtT += dt; this.cool -= dt; if (this.act !== 'roll') this.inv = Math.max(0, this.inv - dt); this.fast = false; this.strike = false; this.drive = false; this.hold = false; this.ox = this.oz = 0; let mx = inp.x, mz = inp.z; if (!this.D) return inp; const R = FT.roll, wade = sstep(.10, .55, m.depth);
    if (this.dying) { this.deadT += dt; const f = Math.exp(-dt * 7); this.vx *= f; this.vz *= f; this.drive = this.hold = true; this.dead += (1 - this.dead) * (1 - Math.exp(-dt * 5.5)); this.w += (0 - this.w) * dt * 6; this.draw *= Math.exp(-dt * 5); this.tuck *= Math.exp(-dt * 14); this.rho = 0; return { x: 0, z: 0 }; }
    this.dead *= Math.exp(-dt * 7);
    if (this.buf && !this.act) this.start(this.buf.k, inp);
    let want = 0, tk = 0; const P = this.P;
    if (this.act === 'swing') {
      const [A, S, C] = FT.swing[this.n], q = SWING[this.n]; this.t += dt; let t = this.t;
      if (t >= A + S && this.buf) { const u = (t - A - S) / C; if (this.buf.k === 'roll' || (u >= FT.link && this.n < 2) || u >= 1) { const k = this.buf.k; this.rest = 0; this.act = null; this.start(k, inp); if (this.act === 'roll') return this.step(0, inp, m); t = this.t = dt * .5; } }
      if (this.act === 'swing') { const [A, S, C] = FT.swing[this.n], q = SWING[this.n]; want = 1; this.hold = true; this.drive = true; this.fast = true; const T1_ = A + S;
        if (t < A) { const u = t / A, e = 1 - Math.pow(1 - u, this.n === 2 ? 2.6 : 2.0); for (const k of PK) P[k] = lerp(this.P0[k], q.a[k], e); }
        else if (t < T1_) { const u = (t - A) / S, e = lerp(u, u * u * (3 - 2 * u), .35); for (const k of PK) P[k] = lerp(q.a[k], q.b[k], e); this.strike = true; this.u = u; if (!this.struck) { this.struck = true; m.emit('swing', m.p, this.n); this.D.noiseUp(3.0); } }
        else { const u = clamp((t - T1_) / C), o = .10 * Math.exp(-u * 7) * (1 - Math.exp(-u * 22)) * 3.0, h = sstep(this.n === 2 ? .42 : .30, 1, u); for (const k of PK) P[k] = lerp(q.b[k] + (q.b[k] - q.a[k]) * o * .5, GUARD[k], h); if (this.n === 2 && u < .1 && !this.thud) { this.thud = true; } if (inp.x * inp.x + inp.z * inp.z > .1 && u > .72) this.hold = false; if (u >= 1) { this.act = null; this.rest = 0; } }
        if (this.n !== 2 || t < A) this.thud = false;
        // the step: starts as the blade comes round, ends as it lands
        const s0 = A * .35, s1 = T1_ + .03, f = x => sstep(0, 1, clamp((x - s0) / (s1 - s0))), v = this.step_ * (f(t) - f(t - dt)) / dt * lerp(1, .7, wade); this.vx = this.ax * v; this.vz = this.az * v; const left = this.step_ * (1 - f(t)); this.ox = this.ax * left; this.oz = this.az * left; if (!this.hold) { this.drive = false; } mx *= .25; mz *= .25;
      }
    } else if (this.act === 'roll') {
      this.t += dt; const u = this.t / R.time, k = R.dist / R.time * lerp(1, .68, wade), v = k * (1.42 - .84 * clamp(u)) ; this.vx = this.ax * v; this.vz = this.az * v; this.drive = true; this.inv = this.t >= R.safe[0] && this.t <= R.safe[1] ? 1e-3 : 0; tk = sstep(0, .20, u) * (1 - sstep(.74, 1, u)); const e = clamp((u - .05) / .87); this.rho = TAU * lerp(e, e * e * (3 - 2 * e), .45); this.fast = true; { const q = clamp(u), l = R.dist * lerp(1, .68, wade) * Math.max(0, 1 - 1.42 * q + .42 * q * q); this.ox = this.ax * l; this.oz = this.az * l; }
      if (u >= 1) { this.act = null; this.ox = this.oz = 0; this.rho = 0; this.rest = 9; m.emit('land', m.p, .8); this.cool = .04; }
    } else if (this.act === 'hurt') { this.t += dt; const f = Math.exp(-dt * (this.big ? 6.5 : 8)); this.vx *= f; this.vz *= f; this.drive = this.hold = true; const T = this.big ? .46 : .32; if (this.t > T * .6 && this.buf && this.buf.k === 'roll') { this.act = null; this.start('roll', inp); return this.step(0, inp, m); } if (this.t > T) this.act = null; mx = mz = 0; }
    if (this.act !== 'roll') this.rho = 0; this.tuck = this.act === 'roll' ? tk : this.tuck * Math.exp(-dt * 20); this.fling *= Math.exp(-dt * 5);
    // blade in the hand while there is something to fight, back to the hip when it has been quiet
    const near = this.D.near(4.2), ready = !!this.act || this.since < 1.5 || (near && near.awake); if (this.act === 'swing') this.draw = Math.min(1, this.draw + dt / .055); else if (this.act !== 'roll') this.draw = clamp(this.draw + (ready && (this.since < 90 || (near && near.awake)) ? dt / .16 : -dt / .34)); if (!ready) this.since = Math.max(this.since, 99);
    const stand = m.sp < .5 ? 1 : 0; if (this.act !== 'swing') { want = this.draw > .5 && ready && this.act !== 'roll' ? lerp(.30, 1, stand) * (this.act === 'hurt' ? .3 : 1) : 0; for (const k of PK) P[k] += (GUARD[k] - P[k]) * (1 - Math.exp(-dt * 10)); } this.w += (want - this.w) * (1 - Math.exp(-dt * (this.act === 'swing' ? 60 : 9))); this.guard += ((ready && !this.act && stand ? 1 : 0) - this.guard) * (1 - Math.exp(-dt * 8)); this.look = near && near.awake ? near : null;
    return { x: mx, z: mz };
  }
  // facing: attacks and rolls turn hard, otherwise a standing courier keeps an eye on what is hunting it
  face(want, moving) { if (this.dying) return null; if (this.act === 'swing') return { a: this.yaw, w: this.t < FT.swing[this.n][0] + .02 ? 36 : 16, max: 30 }; if (this.act === 'roll') return { a: this.yaw, w: 34, max: 34 }; if (this.act === 'hurt') return { a: this.m.yaw, w: 8, max: 8 }; if (!moving && this.look && this.draw > .3) return { a: Math.atan2(this.look.p.x - this.m.p.x, this.look.p.z - this.m.p.z), w: 11, max: 9 }; return null; }
}
const m0 = m => { m.s.pitch.v += 2; m.s.drop.v -= .4; };

// --- arcs of light behind fast metal: one mesh for everybody ------------------------------------------------------------------
const AN = 4, AP = 16, AS = 7;
class Arcs {
  constructor() {
    this.src = Array.from({ length: AN }, () => ({ who: null, a: Array.from({ length: AP }, () => V3()), b: Array.from({ length: AP }, () => V3()), n: 0, t: 9, k: 1, col: V3() })); const N = AN * AP * AS * 2, g = this.g = new THREE.BufferGeometry(); this.p = new Float32Array(N * 3); this.d = new Float32Array(N * 3); this.c = new Float32Array(N * 3); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('aD', new THREE.BufferAttribute(this.d, 3)); g.setAttribute('aC', new THREE.BufferAttribute(this.c, 3)); for (const k in g.attributes) g.attributes[k].setUsage(THREE.DynamicDrawUsage); const I = new Uint16Array(AN * AP * AS * 6); g.setIndex(new THREE.BufferAttribute(I, 1)); this.I = I;
    this.m = new THREE.ShaderMaterial({ ...FXBASE, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, ...S }, vertexShader: `attribute vec3 aD,aC; varying vec3 vD,vC,vP; void main(){ vD=aD; vC=aC; vP=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec3 vD,vC,vP;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float age=clamp(vD.x,0.,1.),v=clamp(vD.y,0.,1.),f=1.-age; float n=texture(tNoise,vec2(v*.55+.1,vD.z*.05)).r; float body=smoothstep(age*.75,1.,v+(n-.5)*.35*age)*smoothstep(1.,.955,v)*f*f; float edge=smoothstep(.80,.965,v)*smoothstep(1.,.965,v)*pow(f,1.5); float a=(body*.42+edge)*softDepth(vP,.03); gl_FragColor=vec4(vC*(body*1.05+edge*2.9)*softDepth(vP,.03),min(1.,body*.85+edge)*softDepth(vP,.03)); }` });
    this.o = new THREE.Mesh(g, this.m); this.o.frustumCulled = false; this.o.renderOrder = 4; this.o.visible = false; this.v = V3(); this.w = V3();
  }
  push(who, a, b, col = null) { let s = this.src.find(q => q.who === who && q.t < .03); if (!s) { s = this.src.reduce((x, y) => x.t > y.t ? x : y); s.who = who; s.n = 0; s.col.copy(col || DANGER); s.k = col ? 1.25 : .55; } if (s.n === AP) { const x = s.a.shift(), y = s.b.shift(); s.a.push(x); s.b.push(y); s.n--; } s.a[s.n].copy(a); s.b[s.n].copy(b); s.n++; s.t = 0; }
  step(dt) { for (const s of this.src) s.t += dt; }
  show(k) {                                                       // smooth curve through the stored edges, its head held back to where the blade is drawn
    let v = 0, q = 0; const cr = (L, x, n, o) => { const i = Math.min(n - 2, Math.floor(x)), t = x - i, g = j => L[clamp(j, 0, n - 1)], a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2); for (const e of ['x', 'y', 'z']) o[e] = .5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t * t * t); return o; };
    for (const s of this.src) { const life = .17; if (s.n < 2 || s.t > life) continue; const head = Math.max(.02, s.n - 1 - (s.t < .02 ? 1 - k : 0)), M = Math.min(AP * AS - 1, Math.ceil(head * AS)), v0 = v; for (let i = 0; i <= M; i++) { const x = head * i / M, age = ((s.n - 1 - x) / 60 + s.t) / life; cr(s.a, x, s.n, this.v); cr(s.b, x, s.n, this.w); for (const [P, e] of [[this.v, 0], [this.w, 1]]) { this.p[v * 3] = P.x; this.p[v * 3 + 1] = P.y; this.p[v * 3 + 2] = P.z; this.d[v * 3] = age; this.d[v * 3 + 1] = e; this.d[v * 3 + 2] = x; this.c[v * 3] = s.col.x * s.k; this.c[v * 3 + 1] = s.col.y * s.k; this.c[v * 3 + 2] = s.col.z * s.k; v++; } if (i) { const a = v0 + i * 2; this.I[q++] = a - 2; this.I[q++] = a - 1; this.I[q++] = a + 1; this.I[q++] = a - 2; this.I[q++] = a + 1; this.I[q++] = a; } } }
    this.o.visible = q > 0; if (q) { this.g.setDrawRange(0, q); for (const n in this.g.attributes) this.g.attributes[n].needsUpdate = true; this.g.index.needsUpdate = true; }
  }
}
// --- the lantern is the courier's life --------------------------------------------------------------------------------------------
const LAMP = [[0, lin('#C0180C'), .30, 2.0, .46], [.2, lin('#E03512'), .50, 2.7, .60], [.5, lin('#FF8234'), .74, 3.8, .80], [1, null, 1, 5, 1]];      // life, colour, strength, metres, flame size
class Lamp {
  constructor() { this.max = FT.light; this.hp = this.max; this.l = { x: 1, v: 0 }; this.flick = 0; this.warm = 0; this.col = V3(); this.halo = V3(); this.out = 0; this.k = 1; this.r = 5; this.size = 1; }
  step(dt) { spring(this.l, this.hp / this.max, this.warm > .05 ? 6.5 : 13, this.warm > .05 ? .42 : .8, dt); this.flick = Math.max(0, this.flick - dt / .75); this.warm *= Math.exp(-dt * 1.7); const o = this.hp > 0 ? 0 : 1; this.out += (o - this.out) * (1 - Math.exp(-dt * (o ? 3.2 : 2.4))); }
  show(t) { const x = clamp(this.l.x), i = x < .2 ? 0 : x < .5 ? 1 : 2, A = LAMP[i], B = LAMP[i + 1], k = clamp((x - A[0]) / (B[0] - A[0])), full = LAMP_FULL; this.col.lerpVectors(A[1], B[1] || full, k); const over = Math.max(0, this.l.x - 1), low = 1 - sstep(.15, .6, x), f = this.flick, n = (q, o) => noise3(t * q, o, 3.7);
    // hurt: the flame tears and nearly dies, several times, then holds. Low: it never quite settles
    let g = 1 - low * (.20 * Math.max(0, n(5.5, 1)) + .30 * Math.max(0, n(13, 2) - .1)); if (f > 0) g *= lerp(1, .12 + 1.1 * Math.abs(n(26, 5)), Math.pow(f, .6)); g *= 1 + .55 * this.warm + over * 1.5; g *= 1 - this.out; this.k = lerp(A[2], B[2], k) * g; this.r = (lerp(A[3], B[3], k) / 5) * CONFIG.lantern.radius * (1 + .12 * this.warm); this.size = lerp(A[4], B[4], k) * (1 + .22 * this.warm + over) * lerp(1, .55 + .6 * Math.abs(n(21, 9)), f * .8) * (1 - this.out); this.life = clamp(x * 1.25); this.halo.copy(this.col).multiplyScalar(this.k); }
}
const LAMP_FULL = lin(CONFIG.lantern.color);

// --- the director: who may attack, what a blow does to the world, who is still standing ----------------------------------------------
class Director {
  constructor(m, nav, lamp) { this.m = m; this.nav = nav; this.lamp = lamp; this.foes = []; this.arcs = new Arcs(); this.time = 0; this.stop = 0; this.noise = 1; this.lastTake = -9; this.calm = 9; this.heat = 0; this.down = false; this.ev = []; this.fl = [{ p: V3(), c: V3(), t: 9, T: .1, k: 0, r: 2.5 }, { p: V3(), c: V3(), t: 9, T: .1, k: 0, r: 2.5 }]; this.fi = 0; this.embers = []; this.R = RNG(911); this.kills = 0; this.hits = 0; this.field = new Map(); this.stat = { most: 0 };
    this.map(nav); }
  map(nav) { this.field.clear(); const c = this.fc = .24, W = this.fw = Math.ceil((nav.x1 - nav.x0) / c), H = this.fh = Math.ceil((nav.z1 - nav.z0) / c); this.open = new Float32Array(W * H); this.fy = new Float32Array(W * H); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = nav.x0 + (i + .5) * c, z = nav.z0 + (j + .5) * c; this.fy[j * W + i] = nav.bil(nav.hgt, x, z); this.open[j * W + i] = this.fy[j * W + i] > .06 ? nav.bil(nav.sdf, x, z) : -1; } }
  add(f) { this.foes.push(f); return f; }
  noiseUp(r) { this.burst = Math.max(this.burst || 0, r); }
  near(r) { let b = null, d = r; for (const e of this.foes) { if (e.dead) continue; const q = Math.hypot(e.p.x - this.m.p.x, e.p.z - this.m.p.z) - (e.awake ? .8 : 0); if (q < d) { d = q; b = e; } } return b; }
  take(e) { const n = this.foes.filter(f => f !== e && f.attacking).length; if (n >= 2 || this.time - this.lastTake < .55 || this.m.ft.dying) return false; this.lastTake = this.time; this.stat.most = Math.max(this.stat.most, n + 1); return true; }
  // a path that never gets stuck: straight if the way is clear, otherwise down a distance field flooded out from the goal
  steer(e, gx, gz) {
    const p = e.p, dx = gx - p.x, dz = gz - p.z, L = Math.hypot(dx, dz) || 1, n = this.nav, r = e.k.r + .02; let clear = true; for (let s = .2; s < L - .3; s += .16) { const x = p.x + dx / L * s, z = p.z + dz / L * s; if (n.bil(n.sdf, x, z) < r || n.bil(n.hgt, x, z) < .05) { clear = false; break; } } if (clear) return { x: dx / L, z: dz / L };
    const c = this.fc, W = this.fw, H = this.fh, ix = (x, z) => clamp(Math.floor((z - this.nav.z0) / c), 0, H - 1) * W + clamp(Math.floor((x - this.nav.x0) / c), 0, W - 1), key = e; let F = this.field.get(key); if (!F) this.field.set(key, F = { d: new Int16Array(W * H), q: new Int32Array(W * H), t: -9 });
    if (this.time - F.t > .3) { F.t = this.time; const { d, q } = F; d.fill(-1); let a = 0, b = 0; const s = ix(gx, gz); d[s] = 0; q[b++] = s; while (a < b) { const k = q[a++], i = k % W; for (const o of [1, -1, W, -W]) { const t = k + o; if (t < 0 || t >= W * H || (o === 1 && i === W - 1) || (o === -1 && !i) || d[t] >= 0 || Math.abs(this.fy[t] - this.fy[k]) > .30) continue; if (this.open[t] < e.k.r && d[k] > 2 && this.open[k] >= e.k.r) continue;   // tight places only where the goal itself stands in one
      d[t] = d[k] + 1; q[b++] = t; } } }
    const k0 = ix(p.x, p.z), i0 = k0 % W, j0 = (k0 / W) | 0, own = F.d[k0], nook = this.open[k0] < e.k.r; let best = 1e9, bd = 1e9, x = 0, z = 0;
    for (let v = -2; v <= 2; v++) for (let u = -2; u <= 2; u++) { const i = i0 + u, j = j0 + v; if ((!u && !v) || i < 0 || j < 0 || i >= W || j >= H) continue; const q = j * W + i, o = this.open[q], d = F.d[q]; if (nook ? o <= this.open[k0] : d < 0 || o < e.k.r) continue; const s = nook ? -o * 9 + (d < 0 ? 4 : 0) : d - Math.min(1, o) * .8 + Math.hypot(u, v) * .02; if (s < best) { best = s; bd = d; x = n.x0 + (i + .5) * c - p.x; z = n.z0 + (j + .5) * c - p.z; } }
    const l = Math.hypot(x, z) || 1, none = best > 1e8 || (!nook && own >= 0 && bd >= own); return none ? { x: 0, z: 0, none } : { x: x / l, z: z / l, none }; }
  flash(x, y, z, col, k, T, r) { const f = this.fl[this.fi++ % 2]; f.p.set(x, y, z); f.c.copy(col); f.k = k; f.t = 0; f.T = T; f.r = r; }
  kick(dx, dz, k, shake) { if (this.rig) this.rig.kick(dx, dz, k, shake); }
  // the courier's blade: compare where it points now with where every machine stands
  strike() { return;                                               // the ember does the work now (11m)
    const m = this.m, F = m.ft; if (!F.strike) return; for (const e of this.foes) { if (e.dead || F.hits.has(e) || e.st === 'rebuild') continue; const dx = e.p.x - m.p.x, dz = e.p.z - m.p.z, L = Math.hypot(dx, dz) || 1, d = L - e.k.r, a = wrap(Math.atan2(dx, dz) - m.yaw), wide = Math.asin(clamp(e.k.r / L, 0, .95)); if (d > FT.reach + (F.n === 2 ? .12 : 0) || Math.abs(e.y - m.y) > .8) continue; const at = F.n === 0 ? (a + 1.35) / 2.6 : F.n === 1 ? (1.35 - a) / 2.6 : .52; if (F.n === 2 ? Math.abs(a) > .55 + wide : Math.abs(a) > 1.5 + wide * .5) continue; if (F.u < clamp(at, .12, .80)) continue;
      F.hits.add(e); const ux = Math.sin(m.yaw), uz = Math.cos(m.yaw), sg = F.n === 0 ? 1 : F.n === 1 ? -1 : 0; let hx = dx / L + uz * sg * .55, hz = dz / L - ux * sg * .55; const hl = Math.hypot(hx, hz); hx /= hl; hz /= hl; this.land(e, F.n, hx, hz, dx / L, dz / L); }
  }
  land(e, n, hx, hz, nx, nz) {
    const heavy = n === 2, r = e.hit(FT.damage[n], hx, hz, heavy), y = e.y + (e.kind === 'sweeper' ? lerp(.12, .30, e.rise) + .06 : .62 + (heavy ? .10 : 0)), x = e.p.x - nx * e.k.r * 1.04, z = e.p.z - nz * e.k.r * 1.04; e.u.uHit.value.set(x, y, z); this.hits++; this.last = { n, behind: r.behind, dead: r.dead, t: this.time };
    this.stop = Math.round(FT.stop[r.dead ? 3 : r.behind ? 2 : n] * 60); e.jolt = heavy || r.behind ? .022 : .014; e.jx = hx; e.jz = hz; this.kick(hx, hz, heavy ? .17 : .10, heavy ? .30 : r.behind ? .26 : .13); this.flash(x - nx * .22, y + .14, z - nz * .22, HOT, heavy || r.behind ? 5.2 : 3.4, .11, heavy ? 3.0 : 2.4);
    this.ev.push({ type: 'hit', x, y, z, hx, hz, nx, nz, n, heavy, behind: r.behind, dead: r.dead, foe: e }); if (r.dead) { this.kills++; this.spill(e); }
  }
  // gold leaves the broken machine and looks for a flame
  spill(e) { for (let i = 0; i < 6; i++) { const a = this.R() * TAU; this.embers.push({ x: e.p.x + Math.cos(a) * .12, y: e.y + .3, z: e.p.z + Math.sin(a) * .12, vx: Math.cos(a) * (.5 + this.R()), vy: 1.6 + this.R() * 1.3, vz: Math.sin(a) * (.5 + this.R()), t: -i * .07, w: .55 + this.R() * .5, give: 2 / 6 }); } }
  // something reaches the courier. Returns true when it is over (hit or rolled through it for good)
  hurt(dmg, dx, dz, foe) {
    const m = this.m, F = m.ft; if (F.dying) return false; if (F.act === 'roll' && F.inv > 0) { if (!F.slip) { F.slip = true; this.ev.push({ type: 'slip', x: m.p.x, y: m.y, z: m.p.z }); } return false; } if (F.inv > 0) return false; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; const big = dmg > 1; this.lamp.hp = Math.max(0, this.lamp.hp - dmg); this.lamp.flick = 1; F.hurt(dx, dz, big); this.stop = Math.round(FT.stop[3] * 60); this.kick(dx, dz, big ? .26 : .20, big ? .95 : .75); this.flash(m.p.x - dx * .3, m.y + .7, m.p.z - dz * .3, DANGER, 3.6, .16, 2.6);
    this.ev.push({ type: 'hurt', x: m.p.x - dx * .16, y: m.y + .5, z: m.p.z - dz * .16, hx: dx, hz: dz, big, dead: this.lamp.hp <= 0 }); if (this.lamp.hp <= 0) { F.die(dx, dz); this.down = true; } return true;
  }
  step(dt, frozen) {
    this.time += dt; const m = this.m; this.noise = m.sp > 1.6 ? 3.7 : m.sp > .3 ? 1.12 : .8; if (this.burst) { this.noise = Math.max(this.noise, this.burst); this.burst = Math.max(0, this.burst - dt * 8); } for (const f of this.fl) f.t += dt; this.arcs.step(dt); if (frozen) { for (const e of this.foes) e.freeze(); return; }
    if (m.ft.act !== 'roll') m.ft.slip = false;
    for (const e of this.foes) e.step(dt); this.strike();
    // nobody stands inside anybody
    for (let i = 0; i < this.foes.length; i++) { const a = this.foes[i]; if (a.dead) continue; const far = m.ft.act === 'roll' ? .10 : NAV.radius - .02, dx = m.p.x - a.p.x, dz = m.p.z - a.p.z, d = Math.hypot(dx, dz) || 1, o = a.k.r + far - d; if (o > 0 && Math.abs(m.y - a.y) < .9) { const k = Math.min(o, .05), h = a.st === 'dormant' ? 1 : .75; m.p.x += dx / d * k * h; m.p.z += dz / d * k * h; m.nav.resolve(m.p); if (h < 1) { a.p.x -= dx / d * k * .25; a.p.z -= dz / d * k * .25; } } for (let j = i + 1; j < this.foes.length; j++) { const b = this.foes[j]; if (b.dead) continue; const x = b.p.x - a.p.x, z = b.p.z - a.p.z, q = Math.hypot(x, z) || 1, v = a.k.r + b.k.r + .25 - q; if (v > 0) { const s = Math.min(v, .04) * .5; a.p.x -= x / q * s; a.p.z -= z / q * s; b.p.x += x / q * s; b.p.z += z / q * s; } } }
    const hot = this.foes.some(e => e.awake && e.st !== 'home'); this.calm = hot ? 0 : this.calm + dt; this.heat += ((hot ? 1 : 0) - this.heat) * (1 - Math.exp(-dt * (hot ? 2.5 : .8)));
    for (const b of this.embers) { b.t += dt; if (b.t < 0) continue; const h = m.head; if (b.t < b.w || this.down) { b.vy -= 2.6 * dt; const f = Math.exp(-dt * 2.6); b.vx *= f; b.vy *= f; b.vz *= f; const g = m.nav.bil(m.nav.body, b.x, b.z) + .25; if (b.y < g) b.vy += 5 * dt; if (this.down && b.t > 9) b.done = true; } else { const dx = h.x - b.x, dy = h.y - b.y, dz = h.z - b.z, d = Math.hypot(dx, dy, dz) || 1, v = Math.min(9, 1.2 + (b.t - b.w) * 9), k = 1 - Math.exp(-dt * 7); b.vx += (dx / d * v - b.vx) * k; b.vy += (dy / d * v - b.vy) * k; b.vz += (dz / d * v - b.vz) * k; if (d < .22 || b.t > 7) { b.done = true; const L = this.lamp; L.hp = Math.min(L.max, L.hp + b.give); L.warm = Math.min(1, L.warm + .38); this.ev.push({ type: 'heal', x: h.x, y: h.y, z: h.z }); } } b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; } if (this.embers.length) this.embers = this.embers.filter(b => !b.done); if (!this.embers.length && this.lamp.hp > this.lamp.max - .02) this.lamp.hp = this.lamp.max;
  }
  lights(k) {                                                     // slot 0 is the lantern; two flashes, two glowing machines, the drifting gold
    const P = U.uLPos.value, C = U.uLCol.value; this.fl.forEach((f, i) => { const q = f.t < f.T ? Math.pow(1 - f.t / f.T, 1.6) : 0; if (q > 0) { P[1 + i].set(f.p.x, f.p.y, f.p.z, f.r); C[1 + i].copy(f.c).multiplyScalar(f.k * q); } else { P[1 + i].set(0, -999, 0, 1); C[1 + i].set(0, 0, 0); } });
    const L = this.foes.filter(e => e.glow > .03 && !(e.dead && e.ts > 3)).sort((a, b) => a.dist - b.dist); for (let i = 0; i < 2; i++) { const e = L[i]; if (!e) { P[3 + i].set(0, -999, 0, 1); C[3 + i].set(0, 0, 0); continue; } const sw = e.kind === 'sweeper', b = sw ? SW.blade : SN.disc, q = e.cur.p, s = e.tel > .15 || !sw ? 1 : 0; P[3 + i].set(lerp(e.p.x + Math.sin(e.yaw) * .55, q[b * 3], s), lerp(e.y + .22, q[b * 3 + 1] + (sw ? .1 : .2), s), lerp(e.p.z + Math.cos(e.yaw) * .55, q[b * 3 + 2], s), sw ? 1.9 : 2.6); C[3 + i].copy(DANGER).multiplyScalar(e.glow * (sw ? .95 : 1.25) * (1 + e.glint * 1.6)); }
    if (this.embers.length) { let x = 0, y = 0, z = 0; for (const b of this.embers) { x += b.x; y += b.y; z += b.z; } const n = this.embers.length; P[5].set(x / n, y / n, z / n, 2.4); C[5].copy(EMBER).multiplyScalar(.35 * n / 6 + .15); } else { P[5].set(0, -999, 0, 1); C[5].set(0, 0, 0); }
  }
}
const HOT = V3(1, .80, .52);
