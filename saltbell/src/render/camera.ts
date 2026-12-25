import * as THREE from 'three';
import type { Duel } from '../combat/duel';
import { clamp } from '../combat/math';

const HOME = new THREE.Vector3(3.2, 1.32, 3.85);
const LOOK = new THREE.Vector3(-0.1, 1.08, -0.1);
const HOME_FOV = 40;

/** Low duel camera on the player's right. Moves little on purpose: Stage 2 projects a render from here. */
export class DuelCamera {
  readonly camera = new THREE.PerspectiveCamera(HOME_FOV, 16 / 9, 0.1, 400);
  reducedShake = false;
  private push = 0;
  private shake = new THREE.Vector2();
  private shakeTime = 1;
  private close = 0;
  private closeHold = 0;
  private readonly follow = new THREE.Vector3();
  private readonly look = new THREE.Vector3();
  private readonly want = new THREE.Vector3();

  /** Directional kick for a heavy hit, along the blade path. */
  kick(x: number, y: number, amount: number): void {
    this.shake.set(x, y).multiplyScalar(amount * (this.reducedShake ? 0.2 : 1));
    this.shakeTime = 0;
  }

  update(duel: Duel, dt: number, time: number): void {
    const cam = this.camera;
    const { player, enemy } = duel;
    const clash = player.state === 'clash';
    // Return from the close-up only after the lock ends, held a moment so the break is seen.
    if (clash) this.closeHold = 0.22;
    else this.closeHold = Math.max(0, this.closeHold - dt);
    this.close = clash || this.closeHold > 0 ? 1 : 0;

    const threat = enemy.state === 'windup' || enemy.state === 'strike' || duel.phase !== 'fight';
    this.push += ((threat ? 1 : 0) - this.push) * (1 - Math.exp(-dt * (threat ? 5 : 2.5)));

    const mx = (player.pos.x + enemy.pos.x) / 2, mz = (player.pos.z + enemy.pos.z) / 2;
    if (this.close) {
      // 85 mm profile, on the camera's own side of the line.
      const f = duel.forward(player);
      const aspect = Math.min(1, cam.aspect / 1.2);
      this.want.set(mx - f.z * 4.6, 1.42, mz + f.x * 4.6);
      cam.position.copy(this.want);
      this.look.set(mx, 1.36, mz);
      cam.fov = 2 * Math.atan(Math.tan((16.5 * Math.PI) / 360) / aspect) * THREE.MathUtils.RAD2DEG;
      this.follow.set(mx * 0.35, 0, mz * 0.2);
    } else {
      this.want.set(clamp(mx * 0.45, -0.5, 0.5), 0, clamp(mz * 0.25, -0.4, 0.4));
      this.follow.lerp(this.want, 1 - Math.exp(-dt * 2.2));
      // Narrow screens: come round behind the player and widen, so both fighters still fit.
      const narrow = clamp((1.5 - cam.aspect) / 1, 0, 1);
      cam.position.copy(HOME);
      cam.position.x -= narrow * 1.15;
      cam.position.z += narrow * 1.6;
      cam.position.y += narrow * 0.25;
      this.look.copy(LOOK);
      this.look.y -= narrow * 0.1;
      cam.position.lerp(this.look, this.push * 0.06);
      cam.position.add(this.follow);
      this.look.add(this.follow);
      const minH = 44 * THREE.MathUtils.DEG2RAD;
      const v = Math.max(HOME_FOV * THREE.MathUtils.DEG2RAD, 2 * Math.atan(Math.tan(minH / 2) / cam.aspect));
      cam.fov = v * THREE.MathUtils.RAD2DEG;
    }

    // Handheld drift, under half a degree.
    const drift = this.reducedShake ? 0.0015 : 0.0045;
    const dx = (Math.sin(time * 0.53) + Math.sin(time * 1.13 + 1) * 0.5) * drift;
    const dy = (Math.sin(time * 0.41 + 2) + Math.sin(time * 0.97) * 0.5) * drift;
    this.shakeTime += dt;
    const k = clamp(1 - this.shakeTime / 0.18, 0, 1);
    const s = k * k * Math.cos(this.shakeTime * 58);
    cam.lookAt(this.look);
    cam.rotateY(dx - this.shake.x * s);
    cam.rotateX(dy + this.shake.y * s);
    cam.updateProjectionMatrix();
  }
}
