import * as THREE from 'three';
import type { ClipMarks, Cue } from './cues';

const LOWER = /^(hips|thigh|shin|foot|toe|step)/;
interface Playing { key: string; parts: { name: string; share: number; acts: THREE.AnimationAction[] }[]; time: number; age: number; fade: number; base: [number, number]; now: [number, number] }
const ease = (k: number) => 1 - (1 - Math.min(1, k)) ** 2.2;

/**
 * Plays the cues through one AnimationMixer in two layers: hips and legs, and everything above.
 * The legs take longer to change over than the arms, so weight shifts under a blade that is already moving.
 */
export class Layers {
  private readonly mixer: THREE.AnimationMixer;
  private readonly split = new Map<string, [THREE.AnimationClip, THREE.AnimationClip]>();
  private readonly pool = new Map<string, { acts: THREE.AnimationAction[]; used: boolean }[]>();
  private stack: Playing[] = [];

  constructor(rig: THREE.Object3D, clips: THREE.AnimationClip[], private readonly marks: Record<string, ClipMarks>, who: string) {
    this.mixer = new THREE.AnimationMixer(rig);
    for (const c of clips) {
      if (!c.name.startsWith(who)) continue;
      this.split.set(c.name, [new THREE.AnimationClip(`${c.name}/lower`, c.duration, c.tracks.filter((t) => LOWER.test(t.name))), new THREE.AnimationClip(`${c.name}/upper`, c.duration, c.tracks.filter((t) => !LOWER.test(t.name)))]);
      // Two of each are made at load: a cut can follow a cut the same way, and nothing is created during a fight.
      this.pool.set(c.name, [0, 1].map(() => ({ used: false, acts: this.split.get(c.name)!.map((x) => { const a = this.mixer.clipAction(x.clone()); a.play(); a.enabled = false; return a; }) })));
    }
  }

  get top(): { name: string; time: number } | null { const p = this.stack[this.stack.length - 1]; return p ? { name: p.parts[0].name, time: p.time } : null; }

  update(cue: Cue, dt: number): void {
    let top = this.stack[this.stack.length - 1];
    if (cue.key !== 'same' && (!top || top.key !== cue.key)) {
      for (const p of this.stack) p.base = [p.now[0], p.now[1]];
      // At most three deep: the oldest has all but faded by then.
      if (this.stack.length > 2) this.drop(this.stack.shift()!);
      top = { key: cue.key, time: 0, age: 0, fade: cue.fade / 1000, base: [1, 1], now: [0, 0], parts: cue.parts.map((p) => ({ ...p, acts: this.take(p.name) })) };
      this.stack.push(top);
    } else for (const p of cue.parts) { const q = top.parts.find((x) => x.name === p.name); if (q) q.share = p.share; }

    top.age += dt;
    for (const p of this.stack) p.time += dt;
    if (cue.time !== undefined) top.time = cue.time;
    const k = this.stack.length > 1 ? [ease(top.age / Math.min(0.15, top.fade * 1.5)), ease(top.age / top.fade)] : [1, 1];
    for (const p of this.stack) {
      for (const l of [0, 1] as const) p.now[l] = p === top ? k[l] : p.base[l] * (1 - k[l]);
      for (const q of p.parts) {
        const m = this.marks[q.name], at = m.loop ? p.time % m.length : Math.min(p.time, m.length - 0.002);
        q.acts.forEach((a, l) => { const w = p.now[l] * q.share; a.enabled = w > 1e-4; a.time = at; a.setEffectiveWeight(w); });
      }
    }
    while (this.stack.length > 1 && k[0] >= 0.999 && k[1] >= 0.999) this.drop(this.stack.shift()!);
    this.mixer.update(0);
  }

  reset(): void { for (const p of this.stack) this.drop(p); this.stack = []; }

  private take(name: string): THREE.AnimationAction[] {
    const all = this.pool.get(name);
    if (!all) throw new Error(`No clip called ${name}`);
    const free = all.find((x) => !x.used) ?? all[0];
    free.used = true;
    return free.acts;
  }

  private drop(p: Playing): void {
    for (const q of p.parts) { for (const a of q.acts) a.enabled = false; for (const x of this.pool.get(q.name)!) if (x.acts === q.acts) x.used = false; }
  }
}
