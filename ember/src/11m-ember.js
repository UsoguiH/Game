// =====================================================================
// 11m. THE EMBER: the whole game in one verb.
//      The courier takes the flame out of its own head and strikes it. It lights whatever it meets and always comes back.
//      Strike it again at the moment it arrives. Every clean strike makes it faster, brighter and one note higher.
//      All timing is measured in seconds along the flight, so it stays exact however the courier moves.
// =====================================================================
const EM = {
  perfect: .078, early: .225, late: .125, lock: .24,               // seconds around the moment of contact
  speed: 6.4, gain: .055, top: 20, out: [.24, .80], back: [.46, 1.25],   // metres per second, more per strike in a rally, seconds a flight may take
  water: [-.70, -1.45, -2.05],                                      // how far the sea has fallen after each wave
};
const LAMPS_A = ['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7', 'e8'];
const GOLD = V3(1, .56, .18), WHITE = V3(1, .84, .62), BLUE = V3(.72, .86, 1), RED = V3(1, .10, .16);

// --- light that is drawn, not baked: soft glows, rings and pools that lie on the real ground because they read the depth of the picture
function makeGlows(max = 90) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const mk = () => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); return a; }, A = mk(), B = mk(), C = mk(); g.setAttribute('iA', A); g.setAttribute('iB', B); g.setAttribute('iC', C);
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S },
    // iA = place, size   iB = colour, kind (0 glow, 1 ring on the ground, 2 pool of light)   iC = ring radius, ring width
    vertexShader: `attribute vec4 iA,iB,iC; varying vec2 q; varying vec3 vP,vC; varying vec4 vB,vR; void main(){ q=position.xy; vB=iB; vR=vec4(iC.xy,iA.w,0.); vC=iA.xyz; vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); vP=iA.xyz+(r*q.x+u*q.y)*iA.w*(iB.w>.5?1.12:1.); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `varying vec2 q; varying vec3 vP,vC; varying vec4 vB,vR;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + /* glsl */`
    void main(){ vec3 c; if(vB.w<.5){ float r=length(q); if(r>1.) discard; c=vB.rgb*(.55*pow(1.-r,2.8)+3.2*exp(-r*r*70.))*mix(.25,1.,softDepth(vP,.25)); }
      else { vec2 uv=gl_FragCoord.xy/uRes; vec3 W=worldAt(uv), d=W-vC;
        if(vB.w<1.5){ float r=length(d.xz); c=vB.rgb*exp(-pow((r-vR.x)/vR.y,2.))*(1.-smoothstep(.35,1.1,abs(d.y))); }
        else { float k=max(0.,1.-dot(d,d)/(vR.z*vR.z)); vec3 s=max(textureLod(tScene,uv,0.).rgb,vec3(0.)); c=vB.rgb*k*k*(s/(dot(s,vec3(.33))+.16)*.42+s*.35); } }
      gl_FragColor=vec4(min(max(c,vec3(0.)),vec3(30.)),1.); }` });
  const o = new THREE.Mesh(g, m); o.renderOrder = 7; o.frustumCulled = false; let n = 0;
  o.begin = () => { n = 0; }; o.put = (kind, x, y, z, size, col, k = 1, rad = 0, wid = .05) => { if (n >= max || k < .004) return; A.setXYZW(n, x, y, z, size); B.setXYZW(n, col.x * k, col.y * k, col.z * k, kind); C.setXYZW(n, rad, wid, 0, 0); n++; }; o.end = () => { g.instanceCount = n; o.visible = n > 0; A.needsUpdate = B.needsUpdate = C.needsUpdate = true; }; return o;
}

// --- the machines, taught to play: they stand off, draw back while the ember comes, and send it home ------------------------------------
const player = Base => class extends Base {
  constructor(D, at, seed, max) { super(D, at, seed); this.max = this.guard = max; }
  reset() { super.reset(); this.guard = this.max || 3; this.held = false; this.solid = 1e9; this.call = null; }
  get ready() { return this.awake && this.st !== 'alert'; }
  rouse() { this.guard = this.max; this.hurt = 0; this.go('alert'); this.call = 'wake'; }
  // the ember is on its way and will be here in T seconds
  expect(T) { const cap = this.kind === 'sweeper' ? .52 : .74; this.go('windup'); this.ts = Math.max(0, cap - T); this.cap = cap; this.held = false; this.reached = true; this.side = this.R() < .5 ? -1 : 1; this.call = this.kind === 'sweeper' ? 'windup' : 'draw'; }
  give(x, z) { const l = Math.hypot(x - this.p.x, z - this.p.z) || 1; this.lx = (x - this.p.x) / l; this.lz = (z - this.p.z) / l; if (this.kind === 'sentinel') this.aim.set(x, this.y + .6, z); this.go('attack'); this.held = false; this.reached = true; this.sy0 = this.arm ? this.arm.sy : 0; this.call = this.kind === 'sweeper' ? 'sweep' : 'thrust'; }
  think(dt) {
    const m = this.D.m, A = this.dist ? Math.atan2(this.dx, this.dz) : this.yaw, ux = this.dx / (this.dist || 1), uz = this.dz / (this.dist || 1); this.arcOn = false; this.glint = Math.max(0, this.glint - dt * 5); this.solid = 1e9; if (this.call) { this.emit(this.call, this.p.x, this.y + .8, this.p.z); this.call = null; }
    switch (this.st) {
      case 'alert': this.rise = Math.min(1, this.rise + dt / .8); this.bury = Math.max(.12, this.bury - dt * 1.1); if (this.ts < .6 && this.R() < .4) this.emit('shake', this.p.x, this.y + .2, this.p.z); if (this.ts > .4) this.turn(A, 3, dt); this.drive(0, 0, 9, dt); if (this.ts > 1.25) this.go('circle'); break;
      case 'circle': { this.turn(A, 4, dt); if (this.blocked && this.ts > .4) { this.side *= -1; this.ts = 0; } const want = this.kind === 'sweeper' ? 3.0 : 3.5, e = this.dist - want, v = this.kind === 'sweeper' ? .85 : .42; if (e > 1.2) { const g = this.way(m.p.x, m.p.z), k = this.kind === 'sweeper' ? 2.1 : 1.25; this.drive(g.x * k, g.z * k, 6, dt); } else this.drive(ux * clamp(e * 1.4, -1.1, .9) + uz * v * this.side, uz * clamp(e * 1.4, -1.1, .9) - ux * v * this.side, 5, dt); break; }
      case 'windup': { this.drive(0, 0, 8, dt); this.turn(A, 6, dt); if (!this.held && this.ts > this.cap) this.ts = this.cap; if (this.kind === 'sentinel') this.aim.lerp(T1.set(m.p.x, m.y + .6, m.p.z), 1 - Math.exp(-dt * 9)); else this.ts = Math.min(this.ts, .74); if (!this.held && this.D.time > (this.until || 0)) this.go('circle'); break; }
      case 'attack': { this.yawV *= .6; const T = this.kind === 'sweeper' ? FT.sweeper.sweep : FT.sentinel.thrust, u = this.ts / T; this.drive(this.lx * 1.4 * Math.max(0, 1 - u), this.lz * 1.4 * Math.max(0, 1 - u), 60, dt); this.arcOn = this.kind === 'sweeper' && u > .1; if (u > 1.15) this.go('recover'); break; }
      case 'recover': this.drive(0, 0, 8, dt); this.turn(A, 2.5, dt); if (this.ts > .42) { this.go('circle'); if (this.R() < .4) this.side *= -1; } break;
      default: this.drive(0, 0, 9, dt); if (this.st === 'stagger' && this.ts > .6) this.go('circle');
    }
  }
};
const SweeperP = player(Sweeper), SentinelP = player(Sentinel);

// --- sound: struck bronze that climbs a hijaz scale, and a drum that joins in when the rally deserves it ----------------------------------
const HIJAZ = [0, 1, 4, 5, 7, 8, 10, 12, 13, 16, 17, 19, 20, 22, 24], hz = i => 293.66 * Math.pow(2, HIJAZ[clamp(i, 0, 14)] / 12);
class Voice {
  constructor(sound) { this.s = sound; this.beat = 0; this.next = 0; this.level = 0; }
  get on() { return this.s.ctx && this.s.ctx.state === 'running'; }
  tone(f, g, d, type = 'sine', at = 0, bend = 1, wet = true) { const c = this.s.ctx, t = c.currentTime + at, o = c.createOscillator(), a = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (bend !== 1) o.frequency.exponentialRampToValueAtTime(f * bend, t + d); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .004); a.gain.exponentialRampToValueAtTime(.0006, t + d); o.connect(a); a.connect(this.s.out); if (wet) a.connect(this.s.send); o.start(t); o.stop(t + d + .02); o.onended = () => a.disconnect(); }
  hiss(f, q, g, d, at = 0) { const c = this.s.ctx, t = c.currentTime + at; if (!this.n) { const b = this.n = c.createBuffer(1, SR, SR), x = b.getChannelData(0); for (let i = 0; i < SR; i++) x[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.n; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; a.gain.setValueAtTime(g, t); a.gain.exponentialRampToValueAtTime(.0006, t + d); s.connect(b).connect(a).connect(this.s.out); s.start(t, Math.random() * .5, d + .02); s.onended = () => a.disconnect(); }
  strike(n, perfect) { if (!this.on) return; const i = n < 14 ? n : 10 + n % 5, f = hz(i); this.tone(f, perfect ? .24 : .12, perfect ? 1.3 : .5); this.tone(f * 2.76, perfect ? .07 : .03, .28); this.tone(f * 5.4, perfect ? .035 : .01, .12); this.tone(perfect ? 96 : 130, perfect ? .5 : .22, .16, 'sine', 0, .45, false); this.hiss(perfect ? 3200 : 1400, .8, perfect ? .22 : .12, .07); if (perfect) { this.tone(f * 1.5, .09, 1.0, 'sine', .035); this.tone(f * 2, .06, 1.4, 'triangle', .07); } }
  answer(n, big) { if (!this.on) return; const f = hz(n % 7) / 2; this.tone(f, .20, .5, 'triangle'); this.tone(f * 1.41, .06, .2, 'square'); this.tone(80, .34, .14, 'sine', 0, .5, false); if (big) this.hiss(900, 1, .2, .12); }
  kindle(k) { if (!this.on) return; [0, 4, 7].forEach((d, i) => this.tone(hz(k % 7) * Math.pow(2, d / 12), .10, 1.8, 'sine', i * .06)); this.hiss(700, .7, .3, .5); }
  miss() { if (!this.on) return; this.tone(170, .22, .4, 'triangle', 0, .5); }
  step(rally, alive) {
    if (!this.on) return; const c = this.s.ctx, S = 60 / 104 / 2, L = [1, 0, 0, 2, 1, 0, 2, 0], want = alive && rally > 2 ? Math.min(1, rally / 9) : 0; this.level += (want - this.level) * .02; if (this.next < c.currentTime - .5) this.next = c.currentTime + .05;
    while (this.next < c.currentTime + .10) { const at = this.next - c.currentTime, k = L[this.beat % 8], g = this.level; if (g > .05) { if (k === 1) { this.tone(105, .42 * g, .26, 'sine', at, .5, false); } if (k === 2) this.hiss(2300, 1.6, .20 * g, .06, at); if (g > .5 && k === 0) this.hiss(5200, 2, .06 * g, .03, at); if (g > .75 && this.beat % 16 === 0) this.tone(146.83, .10 * g, 2.2, 'triangle', at); } this.beat++; this.next += S; }
  }
}

// --- seals: each one changes what the ember does, and they stack --------------------------------------------------------------------------
const SEALS = {
  twin: { n: 'التوأم', t: 'كل ضربة مثالية تطلع منها شرارة ثانية تروح لأقرب هدف.', i: '<circle cx="-9" cy="4" r="8"/><circle class="f" cx="11" cy="-7" r="5"/><path d="M-20 18C-8 24 14 18 20 4"/>' },
  chain: { n: 'السلسلة', t: 'الجمرة تنط من هدف إلى هدف ثاني قبل ما ترجع لك.', i: '<circle class="f" cx="-18" cy="12" r="5"/><circle cx="0" cy="-12" r="5"/><circle cx="18" cy="12" r="5"/><path d="M-15 7L-4 -8M4 -8L15 7"/>' },
  burst: { n: 'الانفجار', t: 'كل ثالث ضربة مثالية تنفجر على كل الآلات حولك.', i: '<circle class="f" r="6"/><path d="M0 -13V-24M0 13V24M-13 0H-24M13 0H24M-9 -9L-17 -17M9 -9L17 -17M-9 9L-17 17M9 9L17 17"/>' },
  breath: { n: 'النَفَس', t: 'الوقت يبطى لحظة وصول الجمرة، وتوقيتك يصير أوسع.', i: '<path d="M-14 -22H14M-14 22H14M-11 -22C-11 -6 11 6 11 22M11 -22C11 -6 -11 6 -11 22"/><path class="f" d="M-7 19C-4 12 4 12 7 19Z"/>' },
};

class Ember {
  constructor(m, D, lamp) { this.m = m; this.D = D; this.lamp = lamp; this.p = V3(); this.q = V3(); this.a = V3(); this.v = V3(); this.trail = Array.from({ length: 16 }, () => V3(0, -99, 0)); this.o = makeGlows(); this.voice = new Voice(sound); this.rings = []; this.col = V3().copy(GOLD); this.out = 0; this.seals = {}; this.best = 0; try { this.best = +localStorage.getItem('jamra-best') || 0; } catch (_) {} this.clear(); this.stat = { hits: 0, perfect: 0, top: 0 }; }
  clear() { this.st = 'home'; this.t = 0; this.T = 1; this.rally = 0; this.chain = 0; this.lock = 0; this.sparks = []; this.holder = null; this.hot = false; this.slow = 1; this.slowT = 0; this.pn = 0; this.goal = null; this.passes = 0; }
  get lamps() { return world.flames.filter(f => f.key); }
  get tau() { return this.st === 'back' ? this.t - this.T : null; }
  // --- what the courier is aiming at: the stick decides, distance settles ties, things that still need fire come first ---
  targets() { const l = []; for (const e of this.D.foes) if (e.ready) l.push({ e, x: e.p.x, y: e.y + (e.kind === 'sweeper' ? .45 : .95), z: e.p.z, w: 0 }); const duel = l.length > 0; for (const f of this.lamps) if (Math.hypot(f.x - this.m.p.x, f.z - this.m.p.z) < 11) l.push({ f, x: f.x, y: f.y + .1, z: f.z, w: (world.lit[f.key] ? 2.6 : duel ? .9 : 0) }); return l; }
  pick(except) { const m = this.m, i = input.dir, mag = Math.hypot(i.x, i.z), a = Math.atan2(i.x, i.z); let b = null, s = 1e9; for (const t of this.targets()) { if (t.e && t.e === except || t.f && t.f === except) continue; const dx = t.x - m.p.x, dz = t.z - m.p.z, d = Math.hypot(dx, dz), o = Math.abs(wrap(Math.atan2(dx, dz) - a)); const v = t.w + d * .14 + (mag > .25 ? Math.min(o, 1.6) * 2.6 : 0); if (v < s) { s = v; b = t; } } if (b && mag > .25 && Math.abs(wrap(Math.atan2(b.x - m.p.x, b.z - m.p.z) - a)) > 1.2 && !b.e) return null; return b; }
  pace() { return EM.speed * (1 + EM.gain * Math.min(EM.top, this.rally)) * (game.fast || 1); }
  hand(o) { const m = this.m, dx = this.a.x - m.p.x, dz = this.a.z - m.p.z, l = Math.hypot(dx, dz) || 1; return o.set(m.p.x + dx / l * .42, m.y + .72, m.p.z + dz / l * .42); }
  fly(st, T, side = 0, up = .3) { this.st = st; this.t = 0; this.T = T; this.a.copy(this.p); this.side = side; this.up = up; }
  comeBack(from, k = 1) { const d = Math.hypot(this.p.x - this.m.p.x, this.p.z - this.m.p.z); let T = clamp(d / (this.pace() * .82), ...EM.back) * k; if (!this.hot) T = Math.max(T, .55); this.fly('back', T, (this.rally % 2 ? 1 : -1) * (this.hot ? .35 : .7), this.hot ? .25 : .6); }
  // --- the button ---
  press() {
    const m = this.m, F = m.ft; if (F.dying) return; if (this.lock > 0) { this.lock = Math.max(this.lock, .17); return; }   // hammering the button never finds the moment
    const t = this.tau; this.cued = false;
    if (this.st === 'home') { this.p.copy(m.head); this.a.copy(m.head); this.send(false, true); return; }
    if (t !== null && t > -EM.early && t < EM.late) { this.send(Math.abs(t - .012) <= EM.perfect * (this.seals.breath ? 1.25 : 1), false); return; }
    this.lock = EM.lock; F.press('attack'); if (t !== null && t > -.7) { this.voice.miss(); game.say('بدري', .7, 'low'); }      // too soon: the hand is past, but there may still be time
  }
  send(perfect, serve) {
    const m = this.m, g = this.goal = this.pick(null), i = input.dir; this.hot = false; this.passes = 0; this.power = perfect ? 2 : 1; this.lock = .10; this.stat.hits++; m.ft.press('attack');
    if (!serve) { this.rally++; if (perfect) { this.stat.perfect++; this.pn++; } } this.stat.top = Math.max(this.stat.top, this.rally); if (this.rally > this.best) { this.best = this.rally; try { localStorage.setItem('jamra-best', this.best); } catch (_) {} }
    let tx, ty, tz; if (g) { tx = g.x; ty = g.y; tz = g.z; } else { const l = Math.hypot(i.x, i.z), a = l > .25 ? Math.atan2(i.x, i.z) : m.yaw; tx = m.p.x + Math.sin(a) * 5; ty = m.y + 1; tz = m.p.z + Math.cos(a) * 5; }
    this.far = V3(tx, ty, tz); m.ft.aimYaw = Math.atan2(tx - m.p.x, tz - m.p.z); const d = Math.hypot(tx - this.p.x, tz - this.p.z), T = clamp(d / this.pace(), ...EM.out); this.fly('out', T, (this.rally % 2 ? -1 : 1) * .3, .22); if (g && g.e) { g.e.expect(T); g.e.until = this.D.time + T + .3; }
    const h = this.p, dx = (tx - m.p.x) / (d || 1), dz = (tz - m.p.z) / (d || 1); this.voice.strike(serve ? 0 : this.rally, perfect);
    if (perfect) { this.D.stop = 4 + Math.min(3, this.rally >> 2); this.D.kick(dx, dz, .16, .22); this.D.flash(h.x, h.y + .1, h.z, WHITE, 5 + Math.min(5, this.rally * .4), .16, 3.6); this.ring(m.p.x, m.y, m.p.z, .5, 3.2 + Math.min(2.4, this.rally * .16), .42, WHITE, 1.5); traces.spray(2, h.x, h.y, h.z, dx, dz, 12, 4.2, 1.2, .030, .6, .6); traces.spray(4, h.x, h.y, h.z, dx, dz, 10, 6, .8, .36, .26, .5); this.flare = 1; if (navigator.vibrate) navigator.vibrate(14); if (this.lamp.hp < this.lamp.max && this.pn % 5 === 0) { this.lamp.hp++; this.lamp.warm = 1; }
      if (this.seals.twin) this.spark(h, this.pick(g && (g.e || g.f)), 1); if (this.seals.burst && this.pn % 3 === 0) this.burst(); }
    else { this.D.stop = 1; this.D.kick(dx, dz, .07, .05); if (!serve) this.ring(m.p.x, m.y, m.p.z, .4, 1.3, .25, GOLD, .6); if (navigator.vibrate) navigator.vibrate(5); }
    game.onstrike(perfect, serve);
  }
  spark(from, g, power) { if (!g) return; this.sparks.push({ a: V3().copy(from), p: V3().copy(from), g, t: 0, T: .34, s: this.D.R() < .5 ? -1 : 1, power }); }
  burst() { const m = this.m; this.ring(m.p.x, m.y, m.p.z, .4, 7, .55, GOLD, 2.4); this.voice.answer(3, true); this.D.kick(0, 0, 0, .5); for (const e of this.D.foes) if (e.ready) this.touch({ e }, 1, false); }
  ring(x, y, z, r0, r1, T, col, k) { this.rings.push({ x, y, z, r0, r1, T, t: 0, col, k }); }
  // --- fire meets something. Returns true if a machine is still standing and holds the ember now ---
  touch(g, power, main) {
    if (g.f) { const f = g.f, was = world.lit[f.key]; world.lit[f.key] = true; f.flare = 1; this.ring(f.x, f.y - .8, f.z, .2, was ? 1.4 : 2.8, .5, GOLD, was ? .5 : 1.2); this.D.flash(f.x, f.y + .2, f.z, GOLD, was ? 2 : 4.5, .2, 3.4); traces.spray(2, f.x, f.y, f.z, 0, 1, was ? 4 : 12, 1.6, 3.1, .028, .9, 1.4); if (!was) { this.voice.kindle(game.count()); game.onlamp(f); } else this.voice.tone && this.voice.on && this.voice.tone(hz(this.rally % 14) / 2, .08, .7); return false; }
    const e = g.e; if (!e || e.dead) return false; const m = this.m, dx = e.p.x - m.p.x, dz = e.p.z - m.p.z, l = Math.hypot(dx, dz) || 1, ux = dx / l, uz = dz / l; e.guard -= power; e.hurt = clamp(1 - e.guard / e.max) * .9;
    if (e.guard <= 0) { e.hp = 1; this.D.land(e, 2, ux, uz, ux, uz); this.D.stop = 7; this.slow = .30; this.slowT = .55; this.ring(e.p.x, e.y, e.p.z, .3, 4.6, .6, WHITE, 2); this.D.flash(e.p.x, e.y + .8, e.p.z, WHITE, 9, .25, 5); this.voice.strike(this.rally, true); this.voice.strike(Math.max(0, this.rally - 4), true); if (navigator.vibrate) navigator.vibrate([20, 30, 40]); if (this.holder === e) this.holder = null; game.onbreak(e); return false; }
    e.flash = 2; e.flashT = .034; e.kx += ux * 1.1; e.kz += uz * 1.1; e.s.pit.v += main ? 2.0 : 1; this.D.flash(e.p.x - ux * .4, e.y + .8, e.p.z - uz * .4, HOT, 3.2, .1, 2.4); traces.spray(4, e.p.x - ux * .4, e.y + .7, e.p.z - uz * .4, -ux, -uz, 9, 4.6, 1.1, .3, .26, .5); if (main) this.voice.answer(this.rally, power > 1); return true;
  }
  arrive() {                                                       // the end of an outward flight
    const g = this.goal; let held = false; if (g && !(g.e && g.e.dead)) held = this.touch(g, this.power, true); this.D.stop = Math.max(this.D.stop, 1);
    if (held) { const e = this.holder = g.e; e.held = true; this.st = 'held'; this.t = 0; this.T = e.kind === 'sweeper' ? .13 : [.30, .55, .85][Math.floor(e.R() * 3)] * (this.rally > 8 ? .8 : 1); this.warned = false; if (this.seals.chain) { const n = this.other(e); if (n) this.spark(this.p, n, 1); } return; }
    if (this.seals.chain && !this.linked) { const n = this.other(g && (g.e || g.f)); if (n) { this.linked = true; this.goal = n; this.power = 1; this.fly('out', clamp(Math.hypot(n.x - this.p.x, n.z - this.p.z) / this.pace(), .16, .5), .2, .2); if (n.e) { n.e.expect(this.T); n.e.until = this.D.time + this.T + .3; } return; } } this.linked = false; this.comeBack(null, g ? 1 : 1.1);
  }
  other(not) { let b = null, s = 6; for (const t of this.targets()) { if (t.e === not && t.e || t.f === not && t.f || t.f && world.lit[t.f.key]) continue; const d = Math.hypot(t.x - this.p.x, t.z - this.p.z); if (d < s) { s = d; b = t; } } return b; }
  letGo() { const e = this.holder, m = this.m; this.holder = null; this.linked = false; const mates = this.D.foes.filter(o => o !== e && o.ready && !o.held && o.st === 'circle'); if (mates.length && this.passes < 1 && e.R() < .38) { const o = mates[Math.floor(e.R() * mates.length)]; this.passes++; e.give(o.p.x, o.p.z); this.goal = { e: o, x: o.p.x, y: o.y + .7, z: o.p.z }; this.power = 0; this.hot = true; const T = clamp(Math.hypot(o.p.x - e.p.x, o.p.z - e.p.z) / this.pace(), .26, .6); this.fly('out', T, .3, .3); o.expect(T); o.until = this.D.time + T + .3; return; } e.give(m.p.x, m.p.z); this.hot = true; this.comeBack(e); this.voice.answer(this.rally + 2, false); }
  lost() {                                                         // nobody struck it in time
    const m = this.m, dx = m.p.x - this.a.x, dz = m.p.z - this.a.z; if (this.hot) { const l = Math.hypot(dx, dz) || 1; if (m.ft.act === 'roll' && m.ft.inv > 0) { this.D.hurt(1, dx, dz); this.p.set(m.p.x + dx / l * 1.8, m.y + .9, m.p.z + dz / l * 1.8); this.hot = false; this.comeBack(null, 1.5); return; } this.D.hurt(1, dx, dz); game.say('', 0); } this.voice.miss(); game.onlost(this.rally, this.hot); this.rally = 0; this.pn = 0; this.hot = false; this.fly('limp', .35, 0, .5); }
  step(dt) {
    const m = this.m; this.q.copy(this.p); this.lock -= dt; this.t += dt; this.flare = Math.max(0, (this.flare || 0) - dt * 2.4); if (this.D.down && this.st !== 'home') { this.clear(); }
    const h = this.hand(this.v), along = (to, u) => { const a = this.a, dx = to.x - a.x, dz = to.z - a.z, l = Math.hypot(dx, dz) || 1, s = Math.sin(Math.PI * u) * this.side; this.p.set(a.x + dx * u - dz / l * s, lerp(a.y, to.y, u) + Math.sin(Math.PI * u) * this.up, a.z + dz * u + dx / l * s); };
    if (this.st === 'home') { this.p.copy(m.head); this.q.copy(m.head); }
    else if (this.st === 'out') { const g = this.goal; if (g && g.e) this.far.set(g.e.p.x, g.e.y + (g.e.kind === 'sweeper' ? .45 : .95), g.e.p.z); else if (g) this.far.set(g.x, g.y, g.z); const u = clamp(this.t / this.T); along(this.far, 1 - Math.pow(1 - u, 1.25)); if (u >= 1) this.arrive(); }
    else if (this.st === 'held') { const e = this.holder; if (!e || e.dead) { this.holder = null; this.hot = false; this.comeBack(null, 1.2); } else { const b = (e.kind === 'sweeper' ? SW.blade : SN.fa[1]) * 3, q = e.cur.p; this.p.lerp(T2.set(q[b], q[b + 1], q[b + 2]), 1 - Math.exp(-dt * 22)); if (e.kind === 'sentinel') { e.ts = Math.min(e.ts, .8); if (!this.warned && this.T - this.t < .24) { this.warned = true; e.glint = 1.25; e.call = 'flash'; } } if (this.t >= this.T) this.letGo(); } }
    else if (this.st === 'back') { const u = Math.min(1.25, this.t / this.T); along(h, Math.min(1, u)); if (this.t > this.T + EM.late) this.lost(); }
    else if (this.st === 'limp') { const u = clamp(this.t / this.T); along(m.head, u); if (u >= 1) { this.st = 'home'; this.lock = .1; this.lamp.warm = Math.max(this.lamp.warm, .5); } }
    for (const s of this.sparks) { s.t += dt; const g = s.g, x = g.e ? g.e.p.x : g.x, z = g.e ? g.e.p.z : g.z, u = clamp(s.t / s.T), dx = x - s.a.x, dz = z - s.a.z, l = Math.hypot(dx, dz) || 1, w = Math.sin(Math.PI * u) * 1.1 * s.s; s.p.set(s.a.x + dx * u - dz / l * w, lerp(s.a.y, g.e ? g.e.y + .7 : g.y, u) + Math.sin(Math.PI * u) * .7, s.a.z + dz * u + dx / l * w); if (u >= 1) { s.done = true; this.touch(g, s.power, false); } } this.sparks = this.sparks.filter(s => !s.done);
    for (const r of this.rings) r.t += dt; this.rings = this.rings.filter(r => r.t < r.T); { const x = this.trail.pop(); x.copy(this.p); if (this.st === 'home') x.y = -99; this.trail.unshift(x); }
    if (this.st !== 'home' && traces.R() < .5) traces.bits.add(2, this.p.x, this.p.y, this.p.z, (traces.R() - .5) * .5, .2 + .4 * traces.R(), (traces.R() - .5) * .5, .018, .5, .9);
    this.out += ((this.st === 'home' ? 0 : 1) - this.out) * (1 - Math.exp(-dt * 16)); this.voice.step(this.rally, this.st !== 'home');
    const heat = clamp(this.rally / 14), c = this.col; this.want = this.hot ? RED : T3.copy(GOLD).lerp(WHITE, Math.min(1, heat * 1.6)).lerp(BLUE, Math.max(0, heat - .6) * 1.6); c.lerp(this.want, 1 - Math.exp(-dt * 18));
  }
  // time bends in two places only: when a machine breaks, and just before contact while learning or with the seal of breath
  bend(dt) { if (this.slowT > 0) { this.slowT -= dt; return this.slow; } const t = this.tau; if (t === null || this.D.stop > 0) return 1; if (game.teach > 0 && t > -.10 && t < .06 && !input.acts.length) {   // a press always gets its step at once, however slow time is
      if (t > -.02 && !this.cued) { this.cued = true; game.say('الحين! اضرب', 0); } return t > -.02 ? .02 : .25; } if (this.seals.breath && t > -.20 && t < .10) return .5; return 1; }
  // the head is nearly dark while its flame is away
  dim() { const L = this.lamp, d = 1 - .80 * this.out; L.k *= d; L.size *= 1 - .62 * this.out; L.halo.multiplyScalar(d); L.r *= 1 - .25 * this.out; }
  show(k) {
    const o = this.o, m = this.m, x = lerp(this.q.x, this.p.x, k), y = lerp(this.q.y, this.p.y, k), z = lerp(this.q.z, this.p.z, k), c = this.col, heat = 1 + Math.min(1, this.rally / 12), fl = 1 + .10 * noise3(time * 9, 2, 5); o.begin();
    const P = U.uLPos.value, C = U.uLCol.value; if (this.st !== 'home') { P[5].set(x, y + .1, z, 4.6 + heat); C[5].copy(c).multiplyScalar(2.6 * heat * fl); o.put(0, x, y, z, .62 * heat * fl, c, 3.0); o.put(0, x, y, z, 1.9 * heat, c, .20); for (let i = 1; i < 16; i++) { const t = this.trail[i]; if (t.y > -50) o.put(0, t.x, t.y, t.z, (.40 - i * .021) * heat, c, 1.5 * Math.pow(1 - i / 16, 1.6)); } } else { P[5].set(0, -999, 0, 1); C[5].set(0, 0, 0); }
    for (const s of this.sparks) { o.put(0, s.p.x, s.p.y, s.p.z, .5, GOLD, 3); o.put(2, s.p.x, s.p.y, s.p.z, 1.8, GOLD, .8); }
    // the moment, drawn on the ground: one ring closes on another. When they meet, strike
    const t = this.tau; if (t !== null) { const near = clamp(1 + t / .62), w = Math.abs(t - .012) < EM.perfect, col = w ? WHITE : this.hot ? RED : GOLD, X = U.uHero.value.x, Z = U.uHero.value.z; o.put(1, X, m.y, Z, 1.3, col, (.6 + (w ? 2.2 : 0)) * near, .62, .04); if (t < .02) o.put(1, X, m.y, Z, 3.0, col, 1.9 * near * near, .62 + Math.max(0, -t) * 2.9, .045 + .03 * near); }
    if (game.live && this.st !== 'held') { const g = this.st === 'out' ? this.goal : this.pick(null); if (g && !(g.f && world.lit[g.f.key] && !(Math.hypot(input.dir.x, input.dir.z) > .25))) { const b = g.e ? g.e.y : g.y - (g.f && g.f.stand !== undefined ? g.f.stand : 1.0), r = g.e ? .58 : .42; o.put(1, g.x, b, g.z, 1.2, g.e ? RED : GOLD, .55 + .2 * Math.sin(time * 6), r + .03 * Math.sin(time * 6), .03); if (g.f) o.put(0, g.x, g.y, g.z, .5, GOLD, .35 + .2 * Math.sin(time * 6)); } }
    for (const r of this.rings) { const u = r.t / r.T, e = 1 - Math.pow(1 - u, 2.4), R = lerp(r.r0, r.r1, e); o.put(1, r.x, r.y, r.z, R + .5, r.col, r.k * Math.pow(1 - u, 1.4), R, .05 + .14 * e); }
    for (const f of this.lamps) if (f.on > .02) { f.flare = Math.max(0, (f.flare || 0) - .02); const a = f.on * (.62 + .1 * noise3(time * 5, f.s * 9, 1) + .7 * (f.flare || 0) + .45 * (this.flare || 0) * Math.min(1, this.rally / 6)); o.put(2, f.x, f.y + .15, f.z, 3.3, GOLD, a * 1.25); o.put(0, f.x, f.y + .1, f.z, 1.3, GOLD, .16 * a); }
    o.end();
  }
}

// --- the evening: learn, three waves, the sea that falls, and what it was hiding --------------------------------------------------------
const FOES_A = [['sweeper', 1.6, -5.4, 2.4, 11, 6], ['sentinel', -2.4, -7.7, 1.2, 23, 9], ['sweeper', 5.4, -7.6, -1.1, 41, 8], ['sentinel', 6.4, -5.4, -1.3, 53, 12]];
const WAVES = [[0], [1, 2], [0, 3, 1]];
class Game {
  constructor() { this.$ = id => document.getElementById(id); this.live = false; this.teach = 3; this.wave = -1; this.t = 0; this.phase = 'learn'; this.queue = []; this.sea = 0; this.seaV = 0; this.seaTo = 0; this.last = 0; this.waitT = 0; this.fast = 1; this.endless = 0; }
  begin() { for (const [k, x, z, yaw, sd, g] of FOES_A) { const e = new (k === 'sweeper' ? SweeperP : SentinelP)(D, { x, z, yaw }, sd, g); e.zone = 'A'; addFoe(e); } this.live = true; this.say(touch ? 'اسحب بإصبعك عشان تتحرك، واضغط الزر الكبير وارمِ شعلتك' : 'تحرك بـ WASD، وارمِ شعلتك بكليك يسار أو J', 0); }
  count() { return LAMPS_A.filter(k => world.lit[k]).length; }
  say(t, T = 2.6, cls = '') { const e = this.$('em-say'); if (this.phase === 'end') return; e.textContent = t; e.className = (t ? 'on ' : '') + cls; clearTimeout(this.sayT); if (T) this.sayT = setTimeout(() => { e.className = ''; }, T * 1000); }
  score(n, hit) { const e = this.$('em-n'); if (n > 1) { e.textContent = n; e.className = 'on' + (hit ? ' hit' : '') + (n > 11 ? ' blue' : n > 5 ? ' white' : ''); if (hit) { void e.offsetWidth; e.classList.add('go'); } } else e.className = ''; }
  onstrike(perfect, serve) { if (serve) { if (this.teach === 3) this.say('ترجع لك دايم. إذا انطبقت الحلقتين اضرب!', 0); return; } this.score(E.rally, perfect); if (this.teach > 0 && --this.teach === 0) this.say('كذا! كل ضربة مثالية أسرع وأقوى', 2.6); else if ([5, 10, 15, 20, 30, 40].includes(E.rally)) this.say({ 5: 'حلو!', 10: 'مولّع!', 15: 'مجنون!', 20: 'أسطوري!' }[E.rally] || E.rally + '!', 1.1); }
  onlost(n, hot) { this.score(0); if (this.teach > 0) this.say('جرّب مرة ثانية: اضرب وقت ما توصل', 0); else if (n > 6) this.say('سلسلة ' + n + (n >= E.best ? '، أطول سلسلة لك!' : ''), 2.2); }
  // every flame gives the evening a little of its colour back
  glow() { const k = .42 * this.count() / LAMPS_A.length; world.from = copyLook(LOOK); world.goal = mixLook(lookOf('A', false), lookOf('A', true), k, lookOf('A', false)); world.t = 0; }
  onlamp() { const n = this.count(); this.glow(); if (this.phase === 'learn' && n >= 2 && this.teach === 0) this.next(1.8); if (this.phase === 'lamps') { if (n >= LAMPS_A.length) this.finale(); else this.say('باقي ' + (LAMPS_A.length - n), 1.4); } }
  onbreak() { if (this.phase !== 'fight') return; if (this.up().every(e => e.dead)) { this.phase = 'calm'; this.t = 0; this.say(this.endless ? 'جولة ' + this.endless : 'البحر ينزل..', 3); if (!this.endless) this.seaTo = EM.water[this.wave]; life.lift(); sound.play('grind', .7, .5); } }
  up() { return (this.now || []).map(i => D.foes[i]); }
  next(wait = 1) { this.phase = 'wake'; this.t = -wait; }
  wakeUp() { if (this.endless) { const n = Math.min(4, 1 + (this.endless >> 1)), l = [0, 1, 2, 3].sort(() => D.R() - .5).slice(0, n); this.now = l; this.fast = 1 + Math.min(.5, this.endless * .05); } else this.now = WAVES[this.wave]; for (const e of this.up()) { if (e.dead) { e.reset(); e.cur.p.fill(0); e.first = true; } e.max = (this.endless ? 3 + Math.min(6, this.endless) : FOES_A[D.foes.indexOf(e)][5]); e.rouse(); } this.phase = 'fight'; this.say(this.wave === 0 && !this.endless ? 'صحّيت أحد.. ردّها عليه!' : this.wave === 1 && !this.endless ? 'هذا يمسكها قبل يردّها. لا تستعجل' : '', 3.4); }
  // --- choosing a seal: the picture holds its breath ---
  offer() { const own = E.seals, l = Object.keys(SEALS).filter(k => !own[k]); if (!l.length) return this.next(.6); while (l.length > 3) l.splice(Math.floor(D.R() * l.length), 1); this.phase = 'offer'; paused = true; const e = this.$('em-seals'); e.innerHTML = '<h2>اختر ختم لجمرتك</h2><div>' + l.map(k => `<button data-k="${k}"><svg viewBox="-34 -34 68 68" aria-hidden="true"><circle r="31"/>${SEALS[k].i}</svg><b>${SEALS[k].n}</b><span>${SEALS[k].t}</span></button>`).join('') + '</div>'; e.classList.add('on'); this.$('em-n').className = ''; e.querySelectorAll('button').forEach(b => b.onclick = () => this.take(b.dataset.k)); }
  take(k) { if (this.phase !== 'offer') return; E.seals[k] = true; this.$('em-seals').classList.remove('on'); paused = false; input.acts.length = 0; sound.play('swell', .8, 1); this.next(1.0); }
  finale() { this.phase = 'last'; this.t = 0; this.say('', 0); const B = world.z.A.uBeacon.value, m = motion; B.set(m.p.x, m.y + 1.5, m.p.z, 0); world.lit.B = true; world.seq = { id: 'A', t: 0 }; sound.hush(); E.clear(); this.seaTo = -2.6; }
  end() { this.phase = 'end'; const s = E.stat, e = this.$('em-end'), p = s.hits ? Math.round(100 * s.perfect / Math.max(1, s.hits)) : 0; e.innerHTML = `<p style="--d:0s">المدينة ما غرقت لحالها.</p><p style="--d:2.6s">أحد فتح النهر عليها.</p><p style="--d:5.2s">كان يحاول يطفي <em>آخر جمرة</em>.</p><div style="--d:8.2s"><small>أطول سلسلة ${s.top}، وضربات مثالية ${p}%</small><button id="em-more">كمّل بلا نهاية</button><button id="em-again">من البداية</button></div>`; e.classList.add('on'); this.$('em-more').onclick = () => { e.classList.remove('on'); this.phase = 'calm'; this.endless = 1; E.clear(); this.next(1); }; this.$('em-again').onclick = () => this.restart(); }
  restart() { this.$('em-end').classList.remove('on'); for (const k of [...LAMPS_A, 'A', 'B']) world.lit[k] = false; world.z.A.uBeacon.value.w = 0; world.mood(true); this.sea = this.seaTo = 0; this.wave = -1; this.endless = 0; this.fast = 1; this.phase = 'learn'; this.teach = 1; E.seals = {}; E.stat = { hits: 0, perfect: 0, top: 0 }; E.clear(); lamp.hp = lamp.max; for (const e of D.foes) { e.reset(); e.first = true; } motion.place(HERO_POS.x, HERO_POS.z, 1.30, hero.cape); this.say('اضرب شعلتك على القنديل', 3); }
  onrevive() { E.clear(); this.score(0); if (this.phase === 'fight') this.next(1.6); this.say('قم. الجمرة ما انطفت', 2.4); }
  step(dt) {
    this.t += dt; if (this.phase === 'learn' && this.teach === 0 && this.count() >= 2 && E.rally === 0) this.next(1);
    if (this.phase === 'wake' && this.t > 0) { if (!this.endless && !this.resume) this.wave++; this.resume = false; this.wakeUp(); } if (this.phase === 'calm' && this.t > 3.6) { if (this.endless) { this.endless++; if (this.endless % 2 === 0 && Object.keys(E.seals).length < 4) this.offer(); else this.next(.4); } else if (this.wave >= WAVES.length - 1) { if (this.count() >= LAMPS_A.length) this.finale(); else { this.phase = 'lamps'; this.say('ولّع باقي القناديل', 3); } } else this.offer(); }
    if (this.phase === 'last' && this.t > 7.5) this.end();
    this.sea += (this.seaTo - this.sea) * (1 - Math.exp(-dt * .85)); const w = world.z.A.waterMesh; if (world.shore === 'A' && Math.abs(U.uWaterY.value - this.sea) > 1e-4) { U.uWaterY.value = this.sea; w.position.y = this.sea; w.updateMatrixWorld(); }
  }
}
let E = null, game = null;
