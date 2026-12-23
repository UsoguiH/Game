// Small synthesised interface sounds. Browsers only allow audio after a click or key press.
let ac, out, on = true;
export const sound = { get on() { return on; }, set on(v) { on = v; }, wake() { if (!on) return; ac ||= new (window.AudioContext || window.webkitAudioContext)(); if (!out) { out = ac.createGain(); out.gain.value = .35; out.connect(ac.destination); } ac.state === 'suspended' && ac.resume(); } };
const ready = () => on && ac && ac.state === 'running';
function tone(f0, f1, d, v = .2, type = 'sine', at = 0) { const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .004); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(out); o.start(t); o.stop(t + d + .02); }
function noise(d, f0, f1, v = .2, q = .8, at = 0) { const t = ac.currentTime + at, n = ac.sampleRate * d | 0, b = ac.createBuffer(1, n, ac.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1; const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; f.type = 'bandpass'; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + d * .4); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(f).connect(g).connect(out); s.start(t); }
const bank = {
  tick: () => tone(1900, 1300, .035, .10, 'square'), click: () => { tone(720, 300, .05, .25, 'triangle'); noise(.03, 3000, 1800, .15); }, pop: () => tone(320, 760, .09, .22),
  whoosh: () => noise(.62, 300, 2400, .5, .6), page: () => { noise(.45, 500, 3200, .4, .6); tone(240, 620, .16, .18, 'sine', .04); }, coin: () => { tone(988, 988, .07, .16, 'square'); tone(1319, 1319, .34, .16, 'square', .07); }, back: () => { noise(.35, 2400, 500, .35, .6); },
};
export const play = n => ready() && bank[n]();
