// what happens around the fighting: the title, the meeting, the teaching, the turn in the middle, the fall, the dawn, the gift.
// Every scene is a list of moments on the player's own clock, seen by the same camera in the same place. Nothing is a film
import { V3, lerp, clamp } from './util.js'; import { say } from './text.js';
const soft = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); }, UP = V3(0, 1, 0);
export class Story {
  constructor(x) { this.x = x; this.C = x.C; this.mode = 'off'; this.free = true; this.w = 0; this.t = 0; this.q = []; this.now = { p: V3(), l: V3(), f: 40, ap: 0, focus: 5 }; this.old = null; this.shotAt = 0; }
  // ---- time
  play(mode, dur, list, then, skip) { this.mode = mode; this.t = 0; this.dur = dur; this.q = list.map(([at, go]) => ({ at, go })); this.then = then; this.jump = skip; this.free = false; this.x.scene(true); }
  tick(real) {
    if (this.mode === 'off') return; this.t += real; this.shotT += real; while (this.q.length && this.t >= this.q[0].at) this.q.shift().go(); if (this.mode === 'fight') this.fight(real); if (this.blend) { const b = this.blend; b.t += real; this.w = lerp(b.a, b.b, soft(b.t / b.d)); if (b.t >= b.d) this.blend = null; }
    if (this.dur && this.t >= this.dur) { const f = this.then; this.dur = 0; this.then = null; f?.(); }
  }
  weight(b, d) { if (d <= 0) { this.w = b; this.blend = null; } else this.blend = { a: this.w, b, d, t: 0 }; }
  // ---- the camera of a scene. glide: seconds in which it comes over from where it was; 0 is a cut
  shot(name, glide = 0) { const s = this.C.shots[name]; if (glide > 0 && this.s && this.w > .01) this.old = { p: this.now.p.clone(), l: this.now.l.clone(), f: this.now.f, ap: this.now.ap, focus: this.now.focus, ex: this.now.ex || 1, d: glide }; else { this.old = null; if (!glide) this.x.cut(); } this.s = s; this.shotT = 0; if (glide === 0) this.weight(1, 0); }
  spot(a) { const { hero, noon, shrine, duo } = this.x, H = (duo.h || hero.P.pos).clone().setY(0), N = (duo.n || noon.P.pos).clone().setY(0); let d = N.clone().sub(H).normalize(), o = a === 'h' ? H : a === 'n' ? N : a === 'm' ? H.clone().add(N).multiplyScalar(.5) : V3(); if (a === 's') { d = V3(Math.sin(shrine.yaw), 0, Math.cos(shrine.yaw)); o = V3(shrine.x, 0, shrine.z); } return { o, d, r: V3().crossVectors(d, UP) }; }
  put([a, r, y, f]) { const { o, d, r: R } = this.spot(a); return o.clone().addScaledVector(R, r).addScaledVector(d, f).setY(y); }
  /** where it stands now */
  view(tall) {
    const s = this.s, n = this.now; if (!s) return n; const pick = k => tall && s['t' + k] || s[k], x = (s.lin ? clamp : soft)(this.shotT / s.d), p0 = pick('p'), p1 = pick('q') || p0, l0 = pick('l'), l1 = pick('m') || l0, fv = pick('f'); let p;
    if (s.arc && p1 !== p0) { const [, r0, y0, f0] = p0, [, r1, y1, f1] = p1, a0 = Math.atan2(r0, f0); let a1 = Math.atan2(r1, f1); while (a1 - a0 > Math.PI) a1 -= 2 * Math.PI; while (a1 - a0 < -Math.PI) a1 += 2 * Math.PI; const a = lerp(a0, a1, x), R = lerp(Math.hypot(r0, f0), Math.hypot(r1, f1), x); p = this.put([p0[0], Math.sin(a) * R, lerp(y0, y1, x), Math.cos(a) * R]); } else p = this.put(p0).lerp(this.put(p1), x);
    const l = this.put(l0).lerp(this.put(l1), s.arc ? soft(this.shotT / s.d * 1.05 - .05) : x), f = Array.isArray(fv) ? lerp(fv[0], fv[1], x) : fv; n.p.copy(p); n.l.copy(l); n.f = f; n.ap = s.ap ?? .0045; n.ex = s.ex || 1; const foc = s.focus ? this.put(s.focus) : l; n.focus = p.distanceTo(foc);
    const o = this.old; if (o) { const k = soft(this.shotT / o.d); if (k >= 1) this.old = null; else { n.p.lerpVectors(o.p, n.p, k); n.l.lerpVectors(o.l, n.l, k); n.f = lerp(o.f, n.f, k); n.ap = lerp(o.ap, n.ap, k); n.focus = lerp(o.focus, n.focus, k); n.ex = lerp(o.ex, n.ex, k); } } n.p.y = Math.max(n.p.y, this.x.height(n.p.x, n.p.z) + .18); return n;
  }
  // ---- a finger on the screen while nothing is being fought
  touch() { if (this.mode === 'off' || this.free) return; if (this.mode === 'title') { if (this.t > .15) this.begin(); return; } if (this.jump && this.t > .7) { const f = this.jump; this.jump = null; this.q.length = 0; this.dur = 0; f(); } }
  // ---- the title: a man in the wind
  title() { const { x } = this; x.set({ dist: this.C.story.dist, mood: 'title', rest: true }); x.words.title(true); x.words.hint(say('begin'), 1e9); x.music.go('title'); this.play('title', 0, [], null); this.shot('title'); }
  begin() { const { x } = this, { h, n } = x.duel; x.words.title(false); x.words.hint(''); x.music.go('meet'); x.mood.to('noon', 9);
    this.play('meet', 10.6, [[0, () => this.shot('reveal', 1.4)], [3.3, () => n.begin('salute', { up: 1.5, hold: 3.3 })], [3.5, () => this.shot('meet', 1.5)], [4.3, () => x.words.say(say('line1'), 4.2)], [6.3, () => h.begin('salute', { up: 1.0, hold: 1.1 })], [6.1, () => this.shot('honour', 1.8)], [9.1, () => this.weight(0, 2.6)]], () => this.live(), () => this.hurry()); }
  /** the short way: both take their guard at once */
  hurry() { const { x } = this, { h, n } = x.duel; x.words.say(''); x.words.hint(''); x.words.title(false); if (h.act?.type !== 'home') h.begin('home', { d: .8 }); if (n.act?.type !== 'home') n.begin('home', { d: .9 }); this.weight(0, 1.1); x.mood.to('noon', 5); this.live(); }
  /** again before him, after a defeat */
  back() { const { x } = this, { h, n } = x.duel; x.set({ dist: this.C.story.dist - .8, mood: 'noon', rest: true }); x.music.go('meet'); this.play('back', 3.5, [[0, () => { this.shot('honour'); h.begin('salute', { up: .8, hold: .7 }); n.begin('salute', { up: .9, hold: .7 }); }], [2.1, () => this.weight(0, 2.2)]], () => this.live(), () => this.hurry()); }
  live() { const { x } = this, D = x.duel, s = x.save.d; this.mode = 'fight'; this.t = 0; this.dur = 0; this.q = []; this.free = true; x.scene(false); D.asleep = false; D.M.t = s.taught ? 1.7 : .5; D.known = s.seen; D.skill = s.skill; D.lessons = s.taught ? null : this.C.teach.list.map(l => ({ ...l })); x.words.foe(say('foe')); x.music.go('fight'); }
  // ---- while they fight: the sun sinks with his strength
  fight(real) { const { x } = this, D = x.duel, n = D.hp.n; if (D.over) return; x.mood.to(D.phase > 1 || D.turning ? n < 24 ? 'gold' : 'storm' : n < 86 ? 'low' : 'noon', D.phase > 1 || D.turning ? n < 24 ? 10 : 5 : 26); }
  /** what the duel reports */
  tell(kind, d) {
    if (this.mode !== 'fight') return; const { x } = this, W = x.words, s = x.save;
    if (kind === 'lesson') W.hint(say(d.l.side ? 'side' : d.l.need), 1e9); if (kind === 'waiting') W.cue(d.l.need, d.k.need, d.l.side); if (kind === 'notquite') W.nudge(); if (kind === 'learned' || kind === 'again?') { W.cue(''); if (kind === 'learned') W.hint(''); } if (kind === 'taught') { s.d.taught = true; s.write(); }
    if (kind === 'break' && d.who === 'n') { x.music.held(true); if (!s.d.opened) { s.d.opened = true; W.hint(say('open'), 3400); } } if (kind === 'clash') { if (d.kind === 'perfect' && !s.d.late) s.d.late = true; else if (d.kind === 'parry' && !s.d.late && s.d.taught && (this.pn = (this.pn || 0) + 1) === 3) { s.d.late = true; W.hint(say('late'), 4200); } x.music.heat(d.kind === 'perfect' ? .5 : .3); }
    if (kind === 'hit') x.music.heat(.35); if (kind === 'wind') x.music.heat(.16); if (kind === 'turn') { x.music.go('storm'); W.hint(''); } if (kind === 'final') { x.music.go('silence'); x.mood.to('gold', 2.5); } if (kind === 'down') { W.hint(''); W.cue(''); if (d.who === 'h') x.music.go('fallen'); } if (kind === 'again') d.who === 'h' ? this.fall() : this.gift();
  }
  // ---- he is beaten: the wind covers him, and he wakes beside the road
  fall() {
    const { x } = this, D = x.duel, s = x.save.d; s.falls++; for (const k in D.met) s.seen[k] = Math.min(this.C.memory.most, (s.seen[k] || 0) + 1); x.save.write(); x.mood.to('buried', 3.5); this.x.words.foe('');
    this.play('fall', 7.0, [[0, () => { this.shot('fallen', 2.4); this.weight(1, .9); }], [.2, () => D.n.move(0, 1.2, D.away(D.n, .55), { world: true, keep: true })], [.7, () => D.n.begin('stand', { d: 1.7 })], [.5, () => x.bury(4.4)], [5.6, () => x.veil(true)]], () => this.dawn(), () => { x.veil(true); this.play('fall', 1.4, [], () => this.dawn()); });
  }
  dawn() { const { x } = this, { h } = x.duel; x.shrineside(); x.veil(false); x.music.go('dawn'); this.play('dawn', 9.6, [[0, () => this.shot('dawn')], [2.0, () => h.begin('rise')], [8.3, () => x.veil(true)]], () => { this.back(); x.veil(false); }, () => { x.veil(true); this.play('dawn', 1.4, [], () => { this.back(); x.veil(false); }); }); }
  // ---- he has won: the other kneels and gives what he knew, and the wind lies down
  gift() { const { x } = this, { h } = x.duel, s = x.save.d; s.won = s.skill = s.taught = true; x.save.write(); x.words.foe(''); x.mood.to('healed', 6.5); this.play('gift', 17, [[0, () => { this.shot('gift', 3.0); this.weight(1, 1.8); }], [.8, () => h.begin('salute', { up: 1.3, hold: 1.6 })], [2.6, () => x.words.say(say('line2'), 3.8)], [2.8, () => x.music.go('healed')], [7.2, () => { this.shot('healed', 5.0); h.begin('stand', { d: 1.4 }); }], [8.6, () => x.words.learn(say('skill'), say('how'), this.C.technique.cuts)], [15.6, () => { x.veil(true); x.words.learn(''); }]], () => { this.title(); x.veil(false); }, () => { x.veil(true); x.words.say(''); x.words.learn(''); this.play('gift', 1.4, [], () => { this.title(); x.veil(false); }); }); }
}
