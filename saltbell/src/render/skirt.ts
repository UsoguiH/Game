import * as THREE from 'three';

const STEP = 1 / 90, tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3(), side = new THREE.Vector3();
const half = new THREE.Vector3(), out = new THREE.Vector3();
export interface Capsule { a: THREE.Vector3; b: THREE.Vector3; r: number }

/** Moves a point out of a capsule. Says whether it had to. */
function push(p: THREE.Vector3, k: Capsule): boolean {
  tmp.subVectors(k.b, k.a);
  const u = THREE.MathUtils.clamp(out.subVectors(p, k.a).dot(tmp) / tmp.lengthSq(), 0, 1);
  side.copy(k.a).addScaledVector(tmp, u);
  const d = out.subVectors(p, side).length();
  if (d >= k.r || d < 1e-5) return false;
  p.copy(side).addScaledVector(out, k.r / d);
  return true;
}

/** `memory`: how firmly the cloth keeps its cut; `wind`: how much it catches; `grip`: how hard the sand holds what lies on it. */
export interface Weave { memory: number; wind: number; grip: number }
export const CANVAS: Weave = { memory: 0.038, wind: 1, grip: 0 }, NET: Weave = { memory: 0.0075, wind: 0.42, grip: 0.42 };

/** Hanging cloth, a coat's skirt or a cape: chains of points hung from one bone, kept apart, off the body and off the sand. */
export class Skirt {
  /** World positions, column by column, `rows + 1` points each. */
  readonly points: THREE.Vector3[];
  private readonly was: THREE.Vector3[];
  private readonly home: THREE.Vector3[];
  private readonly down: number[] = [];
  private readonly across: number[] = [];
  private acc = 0;
  private fresh = true;

  /** `rest`: the same points in the fighter's own frame, as modelled; `hips` is the bone they hang from. */
  constructor(readonly rest: THREE.Vector3[], private readonly columns: number, private readonly rows: number, scale: number, private readonly weave = CANVAS) {
    this.points = rest.map((p) => p.clone());
    this.was = rest.map((p) => p.clone());
    this.home = rest.map((p) => p.clone());
    const n = rows + 1;
    rest.forEach((p, i) => {
      this.down.push(i % n ? p.distanceTo(rest[i - 1]) * scale : 0);
      this.across.push(i >= n ? p.distanceTo(rest[i - n]) * scale : 0);
    });
  }

  reset(): void { this.fresh = true; }

  /** `hips` takes a rest point to where it would be if the cloth were stiff. */
  update(dt: number, hips: THREE.Matrix4, legs: Capsule[], time: number): void {
    const n = this.rows + 1, P = this.points;
    this.rest.forEach((p, i) => { this.home[i].copy(p).applyMatrix4(hips); });
    if (this.fresh) { P.forEach((p, i) => { p.copy(this.home[i]); this.was[i].copy(p); }); this.fresh = false; }
    this.acc = Math.min(this.acc + dt, STEP * 4);
    let steps = Math.floor(this.acc / STEP);
    this.acc -= steps * STEP;
    // The belt moves every frame, so the cloth is pinned to it even when no step is due.
    if (!steps) { for (let c = 0; c < this.columns; c++) P[c * n].copy(this.home[c * n]); return; }
    while (steps--) {
      const gust = 0.6 + 0.4 * Math.sin(time * 0.7), flap = Math.sin(time * 2.6);
      for (let c = 0; c < this.columns; c++) for (let r = 0; r < n; r++) {
        const i = c * n + r, p = P[i];
        if (!r) { this.was[i].copy(p); p.copy(this.home[i]); continue; }
        tmp.subVectors(p, this.was[i]).multiplyScalar(0.955);
        this.was[i].copy(p);
        p.add(tmp);
        const low = r / this.rows, a = STEP * STEP, { memory, wind, grip } = this.weave;
        p.y -= 9.8 * a;
        p.x += (-0.62 * gust * (1.5 + flap) + Math.sin(time * 3.7 + c) * 0.5) * low * a * wind;
        p.z += (-0.80 * gust * (1.5 + flap) + Math.sin(time * 3.1 + c * 1.7) * 0.5) * low * a * wind;
        if (grip && p.y < 0.075) { p.x += (this.was[i].x - p.x) * grip; p.z += (this.was[i].z - p.z) * grip; }      // It drags.
        // Heavy canvas remembers how it was cut, less so toward the hem.
        p.lerp(this.home[i], memory * (1.3 - low));
      }
      for (let pass = 0; pass < 4; pass++) {
        for (let c = 0; c < this.columns; c++) for (let r = 0; r < n; r++) {
          const i = c * n + r, p = P[i];
          if (c) {      // Neighbours may bunch up but not pull far apart.
            const q = P[i - n], d = tmp.subVectors(p, q).length(), L = this.across[i], want = THREE.MathUtils.clamp(d, L * 0.62, L * 1.12);
            if (d > 1e-5 && want !== d) { tmp.multiplyScalar(((want - d) / d) * (r ? 0.5 : 0)); p.add(tmp); q.sub(tmp); }
          }
          if (r) for (const k of legs) {
            push(p, k);
            // A leg must not slip out between two chains either, so the cloth halfway across is held off it too.
            if (c) { const q = P[i - n]; half.addVectors(p, q).multiplyScalar(0.5); tmp2.copy(half); if (push(half, k)) { half.sub(tmp2); p.add(half); q.add(half); } }
          }
          if (p.y < 0.03) p.y = 0.03;
          if (r) { const q = P[i - 1], d = tmp.subVectors(p, q).length(); if (d > 1e-5) p.copy(q).addScaledVector(tmp, this.down[i] / d); }
        }
      }
    }
  }
}
