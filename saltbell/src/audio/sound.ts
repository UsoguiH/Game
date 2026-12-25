import type { SwingKind } from '../combat/types';

/** D minor add 9, one note per parry. Four notes are the arena's chord. */
const CHORD = [146.83, 220, 261.63, 329.63];
/** Bell partials: ratio, level, decay in seconds. */
const BELL = [[0.5, 0.35, 3.2], [1, 1, 2.4], [1.19, 0.5, 1.7], [1.5, 0.3, 1.3], [2, 0.45, 1], [2.74, 0.22, 0.6], [4.07, 0.12, 0.35]];

/** Stage 1 placeholders, all synthesised. The recorded set is listed in ASSETS_NEEDED.md. */
export class Sound {
  volume = 0.7;
  private ctx: AudioContext | null = null;
  private out!: GainNode;
  private noise!: AudioBuffer;

  /** Browsers only allow sound after a press. */
  unlock(): void {
    if (this.ctx) { if (this.ctx.state === 'suspended') void this.ctx.resume(); return; }
    try { this.ctx = new AudioContext({ latencyHint: 'interactive' }); } catch { return; }
    const c = this.ctx;
    this.out = c.createGain();
    this.out.gain.value = this.volume;
    const limit = c.createDynamicsCompressor();
    limit.threshold.value = -10;
    this.out.connect(limit).connect(c.destination);
    this.noise = c.createBuffer(1, c.sampleRate * 2, c.sampleRate);
    const d = this.noise.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.wind();
  }

  setVolume(v: number): void {
    this.volume = v;
    if (this.ctx) this.out.gain.value = v;
  }

  suspend(on: boolean): void {
    if (this.ctx) void (on ? this.ctx.suspend() : this.ctx.resume());
  }

  private wind(): void {
    const c = this.ctx!;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), lfo = c.createOscillator(), depth = c.createGain();
    s.buffer = this.noise; s.loop = true;
    f.type = 'bandpass'; f.frequency.value = 260; f.Q.value = 0.7;
    g.gain.value = 0.05;
    lfo.frequency.value = 0.11; depth.gain.value = 0.025;
    lfo.connect(depth).connect(g.gain);
    s.connect(f).connect(g).connect(this.out);
    s.start(); lfo.start();
  }

  /** Filtered noise with a moving centre. */
  private rush(level: number, from: number, to: number, time: number, attack = 0.01, q = 1.2, delay = 0): void {
    const c = this.ctx;
    if (!c) return;
    const t = c.currentTime + delay;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.noise;
    f.type = 'bandpass'; f.Q.value = q;
    f.frequency.setValueAtTime(from, t);
    f.frequency.exponentialRampToValueAtTime(to, t + time);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(level, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + time);
    s.connect(f).connect(g).connect(this.out);
    s.start(t, Math.random()); s.stop(t + time + 0.02);
  }

  private tone(freq: number, to: number, level: number, time: number, type: OscillatorType = 'sine', delay = 0): void {
    const c = this.ctx;
    if (!c) return;
    const t = c.currentTime + delay;
    const o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    o.frequency.exponentialRampToValueAtTime(to, t + time);
    g.gain.setValueAtTime(level, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + time);
    o.connect(g).connect(this.out);
    o.start(t); o.stop(t + time + 0.02);
  }

  private bell(freq: number, level: number, delay = 0): void {
    for (const [r, l, d] of BELL) this.tone(freq * r, freq * r * 0.999, level * l, d, 'sine', delay);
  }

  /** The sound of danger: a scrape that rises until the blade goes. Heavy groans lower and longer. */
  windup(kind: SwingKind, ms: number): void {
    const s = ms / 1000;
    if (kind === 'super') { this.rush(0.3, 140, 900, s, s * 0.9, 2.5); this.tone(70, 146, 0.2, s, 'triangle'); return; }
    if (kind === 'cut' || kind === 'huge' || kind === 'cast') return;
    if (kind === 'heavy' || kind === 'lock') {
      this.rush(0.22, 90, 420, s, s * 0.9, 3);
      this.tone(52, 88, 0.16, s, 'triangle');
    } else if (kind === 'feint') this.rush(0.12, 700, 1100, s * 0.8, s * 0.3, 3);
    else this.rush(0.16, 420, 1500, s, s * 0.92, 3);
  }
  swing(heavy: boolean, player: boolean): void {
    this.rush(heavy ? 0.6 : player ? 0.32 : 0.45, heavy ? 700 : 1500, heavy ? 160 : 420, heavy ? 0.32 : 0.2, 0.03);
  }
  hit(heavy: boolean): void {
    this.tone(heavy ? 110 : 160, 38, heavy ? 0.9 : 0.6, heavy ? 0.4 : 0.22);
    this.rush(heavy ? 0.7 : 0.5, 900, 180, 0.16, 0.002, 0.6);
    this.rush(0.1, 3000, 1200, 0.4, 0.01, 0.8, 0.03);
  }
  block(): void {
    this.tone(210, 90, 0.4, 0.14, 'triangle');
    this.rush(0.4, 2400, 700, 0.12, 0.002, 2);
  }
  /** `note` 1 to 4, or 0 for bare steel. */
  parry(note: number): void {
    this.rush(0.5, 5200, 2600, 0.14, 0.001, 1.5);
    this.tone(1900, 1750, 0.1, 0.25, 'square');
    if (note) this.bell(CHORD[note - 1] * 2, 0.26);
    else this.tone(330, 300, 0.2, 0.4, 'triangle');
  }
  dodge(): void { this.rush(0.22, 500, 1400, 0.18, 0.04, 0.8); }
  foot(hard: boolean): void { this.rush(hard ? 0.13 : 0.05, 1800, 500, 0.09, 0.004, 0.7); }
  stagger(): void {
    this.tone(74, 30, 0.8, 0.9);
    this.rush(0.3, 500, 120, 0.7, 0.02, 0.8);
  }
  /** A long breath through water as he draws the pole up. */
  rouse(): void {
    this.tone(46, 78, 0.3, 0.5, 'sawtooth');
    this.rush(0.34, 160, 620, 0.5, 0.42, 2.5);
  }
  /** The butt of the pole driven into the sand, and the net shaking after it. */
  slam(): void {
    this.tone(96, 28, 0.9, 0.7);
    this.rush(0.5, 600, 120, 0.35, 0.004, 0.7);
    for (let i = 0; i < 5; i++) this.rush(0.09, 3200 - i * 260, 1500, 0.07, 0.004, 4, 0.08 + i * 0.055);
  }
  plate(off: boolean): void {
    for (let i = 0; i < (off ? 4 : 2); i++) this.tone(700 + i * 310, 640 + i * 300, 0.08, 0.3, 'square', i * 0.035);
    if (off) this.rush(0.5, 1600, 300, 0.3, 0.005, 1);
  }
  /** Nothing left to guard with. */
  guardBreak(): void { this.plate(true); this.tone(160, 60, 0.5, 0.35, 'sawtooth'); }
  /** Pushing against his blade. */
  press(k: number): void { this.tone(260 + 240 * k, 240 + 220 * k, 0.14, 0.09, 'square'); this.rush(0.2, 3200, 2200, 0.07, 0.002, 4); }
  /** Water drawn back before a wave. */
  draw(): void { this.rush(0.3, 1400, 180, 0.9, 0.5, 1.2); this.tone(220, 110, 0.12, 0.9); }
  /** The wave itself. */
  spell(): void { this.tone(82, 30, 0.9, 1.1); this.rush(0.7, 260, 2600, 0.5, 0.06, 0.6); this.rush(0.4, 5200, 1400, 1.1, 0.02, 0.7, 0.1); for (let i = 0; i < 6; i++) this.tone(1300 + i * 370, 1250 + i * 360, 0.05, 0.5, 'sine', 0.05 + i * 0.04); }
  /** The blow that ends a combination. */
  huge(): void { this.hit(true); this.bell(CHORD[0], 0.35); }
  slip(): void { this.rush(0.2, 1800, 900, 0.12, 0.01, 2); }
  clash(): void { this.parry(0); this.rush(0.24, 2600, 3400, 1.3, 0.3, 9); }
  ring(): void {
    CHORD.forEach((f, i) => this.bell(f, 0.32, i * 0.03));
    this.tone(60, 28, 0.9, 1.4);
    this.rush(0.5, 200, 1800, 0.9, 0.12, 0.5);
  }
  end(won: boolean): void {
    if (won) this.bell(CHORD[0], 0.6, 0.3);
    else this.tone(98, 49, 0.4, 2.2, 'triangle', 0.2);
  }
}
