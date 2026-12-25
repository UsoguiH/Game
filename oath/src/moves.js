// motion clips (Universal Animation Library 2, CC0) and their transfer onto our fighters' proportions
import { V3, Qt, gunzip, getJSON, clamp } from './util.js';
export class Moves {
  static async load(onp) { const [h, b] = await Promise.all([getJSON('assets/moves.json', onp), gunzip('assets/moves.bin', onp)]); return new Moves(h, b); }
  constructor(h, buf) {
    this.h = h; this.n = h.names.length; this.clips = {};
    for (const [k, c] of Object.entries(h.clips)) this.clips[k] = { ...c, name: k, root: new Float32Array(buf, c.off, c.frames * 11), rot: new Int16Array(buf, c.off + c.frames * 44, c.frames * this.n * 4) };
  }
  /** pelvis, ankles, contacts and all 65 local rotations at time t, written into s */
  sample(name, t, s) {
    const c = this.clips[name], x = clamp(t / c.dur) * (c.frames - 1), i = Math.min(c.frames - 2, x | 0), w = x - i, R = c.root, Q = c.rot, m = this.n * 4; s ??= { r: new Float32Array(11), q: Array.from({ length: this.n }, Qt) };
    for (let k = 0; k < 11; k++) s.r[k] = R[i * 11 + k] * (1 - w) + R[i * 11 + 11 + k] * w;
    for (let j = 0; j < this.n; j++) { const a = i * m + j * 4, b = a + m; s.q[j].set(Q[a] + (Q[b] - Q[a]) * w, Q[a + 1] + (Q[b + 1] - Q[a + 1]) * w, Q[a + 2] + (Q[b + 2] - Q[a + 2]) * w, Q[a + 3] + (Q[b + 3] - Q[a + 3]) * w).normalize(); } return s;
  }
}
