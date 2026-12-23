// =====================================================================
// 11l. THE SONG. It is written in layers, and the courier plays it: every leap sounds the next note of the chord
//      that is standing in the air, an unbroken chain brings in the bass, the drums, the strings, the voices.
//      Everything is synthesised; time comes from the simulation, so leaps and beats cannot drift apart.
// =====================================================================
const CH = { Bm: [47, [59, 62, 66, 71]], G: [43, [59, 62, 67, 71]], D: [50, [57, 62, 66, 69]], A: [45, [57, 61, 64, 69]], Em: [40, [59, 64, 67, 71]], Fs: [42, [57, 61, 66, 69]] };
const SONGS = { road: ['Bm', 'G', 'D', 'A'], night: ['Em', 'G', 'Bm', 'A'], hush: ['Bm', 'Bm', 'G', 'G'], crown: ['G', 'A', 'Bm', 'A'], sky: ['D', 'A', 'Bm', 'G'], home: ['D', 'D', 'D', 'D'] };
const midi = n => 440 * Math.pow(2, (n - 69) / 12);
const Tones = {
  tone(T, f, parts, seed = 1) { const n = Math.round(T * SR), o = new Float32Array(n); for (const [m, a, d, at = .002] of parts) { const w = TAU * f * m / SR, ph = m * 1.7 * seed; for (let i = 0; i < n; i++) { const t = i / SR; o[i] += Math.sin(w * i + ph) * a * Math.exp(-t / d) * Math.min(1, t / at); } } let k = 0; for (const v of o) k = Math.max(k, Math.abs(v)); for (let i = 0; i < n; i++) o[i] *= .9 / k * Math.min(1, (n - i) / 900); return o; },
  bell() { return this.tone(2.6, 440, [[1, 1, .95], [2, .42, .60], [3.01, .20, .34], [4.16, .13, .20], [5.43, .07, .12], [6.8, .05, .07], [.5, .18, .8]]); },
  harp() { return this.tone(1.5, 440, [[1, 1, .42], [2, .55, .28], [3, .30, .18], [4, .17, .12], [5, .10, .08], [7, .05, .05]]); },
  drum(f0, f1, T, d, nz, seed) { const n = Math.round(T * SR), o = new Float32Array(n), r = RNG(seed); let ph = 0, lp = 0; for (let i = 0; i < n; i++) { const t = i / SR; ph += TAU * (f1 + (f0 - f1) * Math.exp(-t * 26)) / SR; lp += ((r() * 2 - 1) - lp) * .22; o[i] = Math.tanh((Math.sin(ph) * Math.exp(-t / d) + lp * nz * Math.exp(-t / .035)) * 1.5) * .8 * Math.min(1, t * 900) * Math.min(1, (n - i) / 900); } return o; },
  hiss(T, d, hp, seed) { const n = Math.round(T * SR), o = new Float32Array(n), r = RNG(seed); let l = 0; for (let i = 0; i < n; i++) { const t = i / SR, x = r() * 2 - 1; l += (x - l) * hp; o[i] = (x - l) * Math.exp(-t / d) * Math.min(1, t / .004) * .6; } return o; },
  swell(T, seed) { const n = Math.round(T * SR), o = new Float32Array(n), r = RNG(seed); let a = 0, b = 0; for (let i = 0; i < n; i++) { const t = i / n, x = r() * 2 - 1, k = .02 + .42 * t * t; a += (x - a) * k; b += (a - b) * .004; o[i] = (a - b) * t * t * t * 1.1 * Math.min(1, (n - i) / 500); } return o; },
  // the voice of something very large, very far down
  call(T, seed) { const n = Math.round(T * SR), o = new Float32Array(n); let ph = 0; for (let i = 0; i < n; i++) { const t = i / n, f = 74 + 58 * Math.sin(Math.PI * Math.pow(t, .7)) + 9 * Math.sin(t * 21 + seed) * t; ph += TAU * f / SR; const e = Math.pow(Math.sin(Math.PI * Math.pow(t, .6)), 1.3); o[i] = (Math.sin(ph) + .55 * Math.sin(ph * 2 + .4) * (.5 + .5 * Math.sin(t * 9)) + .30 * Math.sin(ph * 3.0) * t + .16 * Math.sin(ph * 5.02)) * e * .42; } return o; },
};
const SONG_SOUNDS = { s_bell: () => Tones.bell(), s_harp: () => Tones.harp(), s_kick: () => Tones.drum(120, 46, .7, .20, .15, 3), s_taiko: () => Tones.drum(150, 62, 1.1, .30, .9, 5), s_boom: () => Tones.drum(95, 33, 2.2, .75, .5, 7), s_shake: () => Tones.hiss(.16, .03, .5, 9), s_crash: () => Tones.hiss(3.2, .9, .35, 11), s_swell: () => Tones.swell(2.4, 13), s_call: () => Tones.call(4.2, 1) };
class Song {
  constructor(snd) { this.s = snd; this.on = false; this.next = 0; this.level = 0; this.L = 0; this.name = 'hush'; this.off = null; this.beat0 = 0; this.run = 0; this.dip = 0; }
  begin() {
    const S = this.s, c = S.ctx; if (this.on || !c || !S.out) return; this.on = true; const mk = d => { const b = c.createBuffer(1, d.length, SR); b.copyToChannel(d, 0); return b; };
    this.b = {}; for (const k in SONG_SOUNDS) this.b[k.slice(2)] = mk(S.raw(k));
    this.main = c.createGain(); this.main.gain.value = .62; this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 16000; this.main.connect(this.lp).connect(S.out);
    const cv = c.createConvolver(), ir = S.raw('room', 4.2), ib = c.createBuffer(ir.length, ir[0].length, SR); ir.forEach((d, i) => ib.copyToChannel(d, i)); cv.buffer = ib; this.wet = c.createGain(); this.wet.gain.value = .5; this.wet.connect(cv).connect(this.lp);
    this.bus = {}; for (const [k, w] of [['pad', .5], ['bass', .05], ['harp', .5], ['drum', .16], ['big', .35], ['str', .3], ['choir', .8], ['play', .55]]) { const g = this.bus[k] = c.createGain(); g.gain.value = 0; g.connect(this.main); const s = c.createGain(); s.gain.value = w; g.connect(s).connect(this.wet); } this.bus.play.gain.value = 1;
  }
  at(t) { return this.off + t; }
  hit(buf, t, g, rate = 1, pan = 0, bus = 'play') { const c = this.s.ctx; if (!this.on || c.state !== 'running') return; const s = c.createBufferSource(), a = c.createGain(), p = c.createStereoPanner(); s.buffer = this.b[buf]; s.playbackRate.value = rate; a.gain.value = g; p.pan.value = pan; s.connect(a).connect(p).connect(this.bus[bus]); s.start(Math.max(c.currentTime, t)); }
  note(buf, n, t, g, pan = 0, bus = 'play') { this.hit(buf, t, g, midi(n) / 440, pan, bus); }
  // sustained voices: several detuned oscillators through one filter
  hold(notes, t, T, o) { const c = this.s.ctx, f = c.createBiquadFilter(), a = c.createGain(); f.type = 'lowpass'; f.Q.value = .4; f.frequency.setValueAtTime(o.f0, t); f.frequency.linearRampToValueAtTime(o.f1, t + T * .5); f.frequency.linearRampToValueAtTime(o.f0, t + T); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(o.g, t + o.a); a.gain.setValueAtTime(o.g, t + T - .1); a.gain.linearRampToValueAtTime(0, t + T + o.r); a.connect(this.bus[o.bus]);
    let into = f; if (o.form) { into = c.createGain(); for (const [q, g, Q] of o.form) { const b = c.createBiquadFilter(), k = c.createGain(); b.type = 'bandpass'; b.frequency.value = q; b.Q.value = Q; k.gain.value = g; into.connect(b).connect(k).connect(f); } } f.connect(a);
    for (const n of notes) for (const d of o.det) { const q = c.createOscillator(); q.type = o.type || 'sawtooth'; q.frequency.value = midi(n); q.detune.value = d; if (o.vib) { const l = c.createOscillator(), lg = c.createGain(); l.frequency.value = 4.6 + d * .03; lg.gain.setValueAtTime(0, t); lg.gain.linearRampToValueAtTime(o.vib, t + 1); l.connect(lg).connect(q.detune); l.start(t); l.stop(t + T + o.r + .05); } q.connect(into); q.start(t); q.stop(t + T + o.r + .05); } }
  chord(bar) { const p = SONGS[this.name]; return CH[p[((bar % p.length) + p.length) % p.length]]; }
  // the note a leap plays: it climbs with the chain and always belongs to the chord
  leap(time, grade, chain) { if (!this.on) return; const b = time / BEAT, C = this.chord(Math.floor((b + .3) / 4))[1], up = [0, 1, 2, 3, 2, 4, 3, 5, 4, 6, 5, 7][chain % 12] + Math.min(3, Math.floor(chain / 12)), n = C[up % 4] + 12 * Math.floor(up / 4) + 12, t = this.s.ctx.currentTime, p = clamp(((chain * 7) % 5 - 2) * .14, -.4, .4); this.note('bell', n, t, grade > 1 ? .34 : .22, p); if (grade > 1) { this.note('bell', n + 12, t + .02, .12, -p); this.note('harp', n - 12, t, .30, p); this.hit('kick', t, .55, 1.0); } else this.note('harp', n - 12, t, .16, p); }
  gem(k) { if (!this.on) return; const b = this.time / BEAT, C = this.chord(Math.floor(b / 4))[1]; this.note('harp', C[k % 4] + 24 + 12 * (k >> 2 & 1), this.s.ctx.currentTime, .15, (k % 3 - 1) * .3); }
  swellTo(time, beats = 4) { if (!this.on) return; this.hit('swell', this.at(time + beats * BEAT - 2.4), .5); }
  crash(g = .3) { if (!this.on) return; const t = this.s.ctx.currentTime; this.hit('crash', t, g); this.hit('boom', t, .95); }
  set(name, level) { this.name = name; this.level = level; }
  tick(time) {
    const S = this.s, c = S.ctx; this.time = time; if (!c) return; if (!this.on) this.begin(); if (!this.on || c.state !== 'running') return;
    const want = c.currentTime - time; if (this.off === null || Math.abs(want - this.off) > .09) this.off = want; else this.off += (want - this.off) * .02; const lat = Math.min(.09, c.outputLatency || .02);
    this.L += (this.level - this.L) * (this.level > this.L ? .035 : .06); this.dip *= .985; const L = this.L, k = (a, b) => sstep(a, b, L), set = (n, v) => { const g = this.bus[n].gain; g.value += (v - g.value) * .08; }; set('pad', .55 + .25 * k(0, 1) - .2 * k(4, 5)); set('bass', k(.6, 1.2)); set('harp', k(.9, 1.6) * .8); set('drum', k(1.6, 2.4)); set('big', k(2.6, 3.4)); set('str', k(2.2, 3.4) * .8); set('choir', k(3.4, 4.6)); this.lp.frequency.value = lerp(16000, 900, Math.min(1, this.dip));
    // look a tenth of a second ahead, in sixteenth notes
    const Q = BEAT / 4, end = time + .14 + lat; let i = Math.max(this.next, Math.ceil(time / Q)); for (; i * Q < end; i++) this.sixteenth(i, this.at(i * Q) - lat); this.next = i;
  }
  sixteenth(i, t) {
    t = Math.max(t, this.s.ctx.currentTime + .002); const q = i % 16, bar = Math.floor(i / 16), [root, C] = this.chord(bar), L = Math.max(this.L, this.level * .8), T = BEAT * 4;
    if (q === 0) { this.hold([root + 12, ...C], t, T, { g: .036, f0: 420 + 160 * L, f1: 800 + 420 * L, a: .5, r: .7, det: [-7, 6], bus: 'pad' });
      if (L > 2) this.hold([C[1] + 12, C[3] + 12, C[2] + 12], t, T, { g: .016, f0: 1500, f1: 3400, a: .35, r: .5, det: [-9, 0, 8], bus: 'str', vib: 7 });
      if (L > 3.2) { const ah = [[720, 1, 6], [1180, .7, 8], [2700, .28, 9]]; this.hold([C[0], C[2], C[3] + 12, C[1] + 12], t, T, { g: .26, f0: 3200, f1: 5200, a: .55, r: .8, det: [-11, 2, 12], bus: 'choir', form: ah, vib: 14 }); } }
    if (L > .5 && [0, 6, 8, 14].includes(q)) { const n = root - (root > 45 ? 12 : 0) + (q === 14 ? 7 : 0); this.hold([n, n + 12], t, q % 8 ? .16 : .55, { g: q % 8 ? .10 : .15, f0: 240, f1: 420 + 90 * L, a: .012, r: .12, det: [0], bus: 'bass', type: 'triangle' }); }
    if (L > .8 && i % 2 === 0) { const p = [0, 2, 1, 3, 2, 4, 3, 5][(i / 2) % 8]; this.note('harp', C[p % 4] + 12 * Math.floor(p / 4) + 12, t, .10 + .04 * (q % 8 === 0), ((i / 2) % 3 - 1) * .35, 'harp'); }
    if (L > 1.5) { if (q % 8 === 0) this.hit('kick', t, .62, 1, 0, 'drum'); if (q % 4 === 2) this.hit('shake', t, .15, 1, .2, 'drum'); if (L > 2.4) this.hit('shake', t, q % 4 ? .045 : .09, 1.25, -.25, 'drum'); }
    if (L > 2.6) { if ([0, 3, 6, 10, 12].includes(q)) this.hit('taiko', t, q ? .38 : .72, q === 3 || q === 10 ? 1.18 : 1, q % 6 ? .25 : -.1, 'big'); if (bar % 4 === 3 && q > 11) this.hit('taiko', t, .28 + .08 * (q - 12), 1.05 + .06 * (q - 12), .1, 'big'); if (L > 3.6 && q === 0) this.hit('boom', t, .5, 1, 0, 'big'); }
    if (L > 2.3) { const n = C[[0, 2, 1, 2][i % 4]] + (q > 7 ? 12 : 0); this.hold([n], t, .07, { g: .030, f0: 1300, f1: 2400 + 300 * L, a: .006, r: .06, det: [-6, 6], bus: 'str' }); }
  }
}
