// what happens around the fighting: the title, the meeting, the teaching, the turn in the middle, the fall, the dawn, the gift.
// Every scene is a list of moments on the player's own clock, seen by the same camera in the same place. Nothing is a film
import { V3, lerp, clamp } from './util.js'; import { say } from './text.js';
const soft = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); }, UP = V3(0, 1, 0);
export class Story {
  constructor(x) { this.x = x; this.mode = 'off'; this.free = true; this.w = 0; this.t = 0; this.q = []; this.now = { p: V3(), l: V3(), f: 40, ap: 0, focus: 5 }; this.old = null; this.shotAt = 0; }
  get C() { return this.x.C; }
  get sea() { return this.x.W.name === 'sea'; }
  /** words and memory belong to the man he stands before */
  line(k) { return say((this.sea ? 'sea_' : '') + k); }
  get seen() { const s = this.x.save.d; return this.sea ? s.seen3 : s.seen; }
  /** when the road is walked again the weather is another one */
  sky(n) { const a = this.x.save.d.round > 0 && this.C.again.moods[this.x.W.name]; return a && a[n] || n; }
  // ---- time
  play(mode, dur, list, then, skip) { this.mode = mode; this.t = 0; this.dur = dur; this.q = list.map(([at, go]) => ({ at, go })); this.then = then; this.jump = skip; this.free = false; this.x.scene(true); }
  tick(real) {
    if (this.mode === 'off') return; this.t += real; this.shotT += real; while (this.q.length && this.t >= this.q[0].at) this.q.shift().go(); if (this.mode === 'fight') this.fight(real); if (this.blend) { const b = this.blend; b.t += real; this.w = lerp(b.a, b.b, soft(b.t / b.d)); if (b.t >= b.d) this.blend = null; }
    if (this.dur && this.t >= this.dur) { const f = this.then; this.dur = 0; this.then = null; f?.(); }
  }
  weight(b, d) { if (d <= 0) { this.w = b; this.blend = null; } else this.blend = { a: this.w, b, d, t: 0 }; }
  // ---- the camera of a scene. glide: seconds in which it comes over from where it was; 0 is a cut
  shot(name, glide = 0) { const s = this.C.shots[name]; if (glide > 0 && this.s && this.w > .01) this.old = { p: this.now.p.clone(), l: this.now.l.clone(), f: this.now.f, ap: this.now.ap, focus: this.now.focus, ex: this.now.ex || 1, d: glide }; else { this.old = null; if (!glide) this.x.cut(); } this.s = s; this.shotT = 0; if (glide === 0) this.weight(1, 0); }
  spot(a) { const { hero, foe, shrine, duo } = this.x, H = (duo.h || hero.P.pos).clone().setY(0), N = (duo.n || foe.P.pos).clone().setY(0); let d = N.clone().sub(H).normalize(), o = a === 'h' ? H : a === 'n' ? N : a === 'm' ? H.clone().add(N).multiplyScalar(.5) : V3(); if (a === 's') { d = V3(Math.sin(shrine.yaw), 0, Math.cos(shrine.yaw)); o = V3(shrine.x, 0, shrine.z); } return { o, d, r: V3().crossVectors(d, UP) }; }
  put([a, r, y, f]) { const { o, d, r: R } = this.spot(a); return o.clone().addScaledVector(R, r).addScaledVector(d, f).setY(y); }
  /** where it stands now */
  view(tall) {
    const s = this.s, n = this.now; if (!s) return n; const pick = k => tall && s['t' + k] || s[k], x = (s.lin ? clamp : soft)(this.shotT / s.d), p0 = pick('p'), p1 = pick('q') || p0, l0 = pick('l'), l1 = pick('m') || l0, fv = pick('f'); let p;
    if (s.arc && p1 !== p0) { const [, r0, y0, f0] = p0, [, r1, y1, f1] = p1, a0 = Math.atan2(r0, f0); let a1 = Math.atan2(r1, f1); while (a1 - a0 > Math.PI) a1 -= 2 * Math.PI; while (a1 - a0 < -Math.PI) a1 += 2 * Math.PI; const a = lerp(a0, a1, x), R = lerp(Math.hypot(r0, f0), Math.hypot(r1, f1), x); p = this.put([p0[0], Math.sin(a) * R, lerp(y0, y1, x), Math.cos(a) * R]); } else p = this.put(p0).lerp(this.put(p1), x);
    const l = this.put(l0).lerp(this.put(l1), s.arc ? soft(this.shotT / s.d * 1.05 - .05) : x), f = Array.isArray(fv) ? lerp(fv[0], fv[1], x) : fv; n.p.copy(p); n.l.copy(l); n.f = f; n.ap = s.ap ?? .0045; n.ex = s.ex || 1; const foc = s.focus ? this.put(s.focus) : l; n.focus = p.distanceTo(foc);
    const o = this.old; if (o) { const k = soft(this.shotT / o.d); if (k >= 1) this.old = null; else { n.p.lerpVectors(o.p, n.p, k); n.l.lerpVectors(o.l, n.l, k); n.f = lerp(o.f, n.f, k); n.ap = lerp(o.ap, n.ap, k); n.focus = lerp(o.focus, n.focus, k); n.ex = lerp(o.ex, n.ex, k); } } n.p.y = Math.max(n.p.y, this.x.height(n.p.x, n.p.z) + .18); return n;
  }
  // ---- a finger on the screen while nothing is being fought
  touch() { if (this.mode === 'off' || this.free) return; if (this.mode === 'title') return; if (this.jump && this.t > .7) { const f = this.jump; this.jump = null; this.q.length = 0; this.dur = 0; f(); } }
  // ---- the main menu, and the ways out of it
  async title() { const { x } = this; this.play('title', 0, [], null); this.leaving = false; x.words.hint(''); x.music.go('title'); await x.menu(true); x.words.title(true); }
  async start(k) {
    if (this.mode !== 'title' || this.leaving) return; this.leaving = true; const { x } = this; if (k === 'fresh') x.save.fresh(); const s = x.save.d; if (k === 'plus') s.round = Math.max(1, s.round || 0); if (k !== 'go') s.at = k === 'sea' ? 'sea' : 'wadi'; x.save.write(); const at = s.at; x.ahead(at); await x.wait(.45); x.veil(true); await x.wait(1.35); await x.menu(false); x.words.title(false); if (at !== x.W.name) await this.go(at); this.meeting(); x.veil(false); }
  begin() { const { x } = this, { h, n } = x.duel; x.words.title(false); x.words.hint(''); x.music.go('meet'); x.mood.to(this.sky('noon'), 9);
    this.play('meet', 10.6, [[0, () => this.shot('reveal', 1.4)], [3.3, () => n.begin('salute', { up: 1.5, hold: 3.3 })], [3.5, () => this.shot('meet', 1.5)], [4.3, () => x.words.say(this.line('line1'), 4.2)], [6.3, () => h.begin('salute', { up: 1.0, hold: 1.1 })], [6.1, () => this.shot('honour', this.C.shots.honour.glide ?? 1.8)], [9.1, () => this.weight(0, 2.6)]], () => this.live(), () => this.hurry()); }
  /** the short way: both take their guard at once */
  hurry() { const { x } = this, { h, n } = x.duel; x.words.say(''); x.words.hint(''); x.words.title(false); if (h.act?.type !== 'home') h.begin('home', { d: .8 }); if (n.act?.type !== 'home') n.begin('home', { d: .9 }); this.weight(0, 1.1); x.mood.to(this.sky('noon'), 5); this.live(); }
  /** again before him, after a defeat */
  back() { const { x } = this, { h, n } = x.duel; x.set({ dist: this.C.story.dist - .8, mood: this.sky('noon'), rest: true }); x.music.go('meet'); this.play('back', 3.5, [[0, () => { this.shot('honour'); h.begin('salute', { up: .8, hold: .7 }); n.begin('salute', { up: .9, hold: .7 }); }], [2.1, () => this.weight(0, 2.2)]], () => this.live(), () => this.hurry()); }
  live() { const { x } = this, D = x.duel, s = x.save.d; this.mode = 'fight'; this.t = 0; this.dur = 0; this.q = []; this.free = true; x.scene(false); D.asleep = false; D.M.t = s.taught ? 1.7 : .5; D.known = this.seen; D.skill = s.skill; D.pass = s.pass; D.quick = s.round > 0; D.lessons = s.taught || this.sea ? null : this.C.teach.list.map(l => ({ ...l })); x.announce(this.line('foe')); x.music.go('fight'); }
  // ---- while they fight: the sun sinks with his strength
  fight(real) { const { x } = this, D = x.duel, n = D.hp.n; if (D.over) return; x.mood.to(D.phase > 1 || D.turning ? n < 24 ? 'gold' : 'storm' : n < 86 ? this.sky('low') : this.sky('noon'), D.phase > 1 || D.turning ? n < 24 ? 10 : 5 : 26); }
  /** what the duel reports */
  tell(kind, d) {
    if (this.mode !== 'fight') return; const { x } = this, W = x.words, s = x.save;
    if (kind === 'lesson') W.hint(say(d.l.side ? 'side' : d.l.need), 1e9); if (kind === 'waiting') W.cue(d.l.need, d.k.need, d.l.side); if (kind === 'notquite') W.nudge(); if (kind === 'learned' || kind === 'again?') { W.cue(''); if (kind === 'learned') W.hint(''); } if (kind === 'taught') { s.d.taught = true; s.write(); }
    if (kind === 'break' && d.who === 'n') { x.music.held(true); if (!s.d.opened) { s.d.opened = true; W.hint(say('open'), 3400); } } if (kind === 'clash') { if (d.kind === 'perfect' && !s.d.late) s.d.late = true; else if (d.kind === 'parry' && !s.d.late && s.d.taught && (this.pn = (this.pn || 0) + 1) === 3) { s.d.late = true; W.hint(say('late'), 4200); } x.music.heat(d.kind === 'perfect' ? .5 : .3); }
    if (kind === 'hit') x.music.heat(.35); if (kind === 'wind') x.music.heat(.16); if (kind === 'turn') { x.music.go('storm'); W.hint(''); } if (kind === 'final') { x.music.go('silence'); x.mood.to('gold', 2.5); } if (kind === 'down') { W.hint(''); W.cue(''); if (d.who === 'h') x.music.go('fallen'); } if (kind === 'again') d.who === 'h' ? this.fall() : this.sea ? this.ending() : this.gift();
  }
  // ---- he is beaten: the wind covers him, and he wakes beside the road
  fall() {
    const { x } = this, D = x.duel, s = x.save.d; s.falls++; const m = this.seen; for (const k in D.met) m[k] = Math.min(this.C.memory.most, (m[k] || 0) + 1); x.save.write(); x.mood.to('buried', 3.5);
    this.play('fall', 7.0, [[0, () => { this.shot('fallen', 2.4); this.weight(1, .9); }], [.2, () => D.n.move(0, 1.2, D.away(D.n, .55), { world: true, keep: true })], [.7, () => D.n.begin('stand', { d: 1.7 })], [.5, () => x.bury(4.4)], [5.6, () => x.veil(true)]], () => this.dawn(), () => { x.veil(true); this.play('fall', 1.4, [], () => this.dawn()); });
  }
  dawn() { const { x } = this, { h } = x.duel; x.shrineside(); x.veil(false); x.music.go('dawn'); this.play('dawn', 9.6, [[0, () => this.shot('dawn')], [2.0, () => h.begin('rise')], [8.3, () => x.veil(true)]], () => { this.back(); x.veil(false); }, () => { x.veil(true); this.play('dawn', 1.4, [], () => { this.back(); x.veil(false); }); }); }
  // ---- he has won: the other kneels and gives what he knew, and the wind lies down
  gift() { const { x } = this, { h } = x.duel, s = x.save.d, on = () => this.road(); s.won = s.skill = s.taught = true; s.at = 'sea'; x.save.write(); x.ahead('sea'); x.mood.to('healed', 6.5); this.play('gift', 17, [[0, () => { this.shot('gift', 0); this.weight(1, 1.8); }], [.8, () => h.begin('salute', { up: 1.3, hold: 1.6 })], [2.6, () => x.words.say(say('line2'), 3.8)], [2.8, () => x.music.go('healed')], [7.2, () => { this.shot('healed', 5.0); h.begin('stand', { d: 1.4 }); }], [8.6, () => x.words.learn(say('skill'), say('how'), this.C.technique.cuts)], [15.6, () => { x.veil(true); x.words.learn(''); }]], on, () => { x.veil(true); x.words.say(''); x.words.learn(''); this.play('gift', 1.4, [], on); }); }
  /** the way from one place to the next, in the dark: loading is part of it */
  async go(name) { this.play('dark', 0, [], null); this.x.veil(true); await this.x.travel(name); }
  /** a man walks out over the mirror until he finds the one who taught him */
  async road() { const { x } = this; await this.go('sea'); x.set({ dist: 19, mood: 'title', rest: true }); const D = x.duel, h = D.h, on = () => { D.march = null; x.veil(true); this.play('walk', 1.3, [], () => { this.meeting(); x.veil(false); }); }; x.words.title(false); x.words.hint(''); x.music.go('far'); D.march = h.pos.clone().set(0, 0, -1.02); this.play('walk', 14.5, [[0, () => { this.shot('walk1'); x.veil(false); }], [6.4, () => this.shot('walk2')], [8.0, () => x.words.hint(say('sea'), 4200)]], on, on); }
  /** before him, without the title */
  meeting() { const { x } = this; x.set({ dist: this.C.story.dist, mood: 'title', rest: true }); this.shot('title'); this.begin(); }
  // ---- the last of it. He kneels, opens his hand, and seven winds go home
  ending() {
    const { x } = this, D = x.duel, { h } = D, s = x.save.d; s.pass = true; s.at = 'wadi'; s.round = Math.min(9, (s.round || 0) + 1); x.save.write(); x.ahead('wadi'); x.mood.to('gold', 3); const on = async () => { x.words.end(''); x.words.learn(''); await this.go('wadi'); await this.title(); x.veil(false); };
    this.play('ending', 41, [[0, () => { this.shot('gift', 0); this.weight(1, 1.8); }], [.8, () => h.begin('salute', { up: 1.4, hold: 2.4 })], [2.8, () => x.words.say(this.line('line2'), 4.4)], [3.0, () => x.music.go('healed')], [8.0, () => { x.mood.to('healed', 13); x.winds(); }], [8.2, () => { this.shot('winds', 3.5); h.begin('stand', { d: 1.6 }); x.music.go('ending'); }], [17.0, () => x.words.learn(this.line('skill'), this.line('how'), [])], [23.5, () => x.words.learn('')], [21.0, () => this.shot('sky', 6.5)], [28.5, () => x.words.end(say('end'))], [35.0, () => x.words.end(say('again'))], [39.4, () => { x.veil(true); x.words.end(''); }]], on, () => { x.veil(true); x.words.say(''); x.words.end(''); this.play('ending', 1.4, [], on); });
  }
}
