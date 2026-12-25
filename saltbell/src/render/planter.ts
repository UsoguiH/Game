import * as THREE from 'three';

export interface Foot { at: THREE.Vector3; yaw: number; from: THREE.Vector3; fromYaw: number; t: number; dur: number; moving: boolean }
/** Metres a foot may be out of place before it steps, and before it leaves the ground while the other is still in the air. */
const STEP = 0.17, LEAP = 0.36;
const turn = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

/**
 * Feet are planted in the world and only move by taking a step, so they never slide.
 * The clips say where a foot would like to be; this decides when it goes there.
 */
export class Planter {
  readonly feet: [Foot, Foot];
  onFoot: ((at: THREE.Vector3, hard: boolean) => void) | null = null;
  constructor() {
    const foot = (): Foot => ({ at: new THREE.Vector3(NaN, 0, 0), yaw: 0, from: new THREE.Vector3(), fromYaw: 0, t: 0, dur: 1, moving: false });
    this.feet = [foot(), foot()];
  }

  reset(): void { for (const f of this.feet) { f.at.x = NaN; f.moving = false; } }

  /** The leg came up short: the foot leaves the ground now, and lands where `step` next wants it. */
  lift(i: 0 | 1): void { const f = this.feet[i]; if (!f.moving) this.leave(f, STEP); }

  private leave(foot: Foot, err: number): void {
    foot.moving = true;
    foot.from.copy(foot.at);
    foot.fromYaw = foot.yaw;
    foot.t = 0;
    foot.dur = THREE.MathUtils.clamp(0.24 - err * 0.16, 0.09, 0.2);
  }

  /** `must`: the leg can no longer reach where the foot is standing. */
  step(i: 0 | 1, want: THREE.Vector3, yaw: number, dt: number, must = false): void {
    const foot = this.feet[i], other = this.feet[1 - i];
    if (Number.isNaN(foot.at.x)) { foot.at.copy(want).setY(0); foot.yaw = yaw; }
    const err = Math.hypot(foot.at.x - want.x, foot.at.z - want.z) + Math.abs(turn(yaw - foot.yaw)) * 0.12;
    if (!foot.moving && (must || err > (other.moving ? LEAP : STEP))) this.leave(foot, err);
    if (!foot.moving) return;
    foot.t += dt;
    const k = Math.min(1, foot.t / foot.dur), e = k * k * (3 - 2 * k);
    foot.at.lerpVectors(foot.from, want, e);
    foot.yaw = foot.fromYaw + turn(yaw - foot.fromYaw) * e;
    foot.at.y = Math.sin(Math.PI * k) * (0.05 + Math.min(0.1, foot.from.distanceTo(want) * 0.1));
    if (k >= 1) {
      foot.moving = false;
      foot.at.y = 0;
      this.onFoot?.(foot.at, foot.dur < 0.13);
    }
  }
}
