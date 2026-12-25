import * as THREE from 'three';
import type { Duel } from '../combat/duel';
import { clamp } from '../combat/math';

const HOME = new THREE.Vector3(3.2, 1.32, 3.85);
const LOOK = new THREE.Vector3(-0.1, 1.08, -0.1);
/** In the arena the fighters stand a little left of the middle, so the enemy is what we look at. */
const ASIDE = new THREE.Vector3(0.30, 0, -0.25);
const HOME_FOV = 40;
/** The picture is never taller than it is wide: the arena render ends there. The page behind shows above and below. */
export const pictureHeight = () => Math.min(innerHeight, innerWidth);

/** Low duel camera on the player's right. Moves little on purpose: Stage 2 projects a render from here. */
export class DuelCamera {
  reducedShake = false;
  private push = 0;
  private shake = new THREE.Vector2();
  private shakeTime = 1;
  close = 0;
  private closeHold = 0;
  private pushIn = 0;
  private readonly follow = new THREE.Vector3();
  private readonly look = new THREE.Vector3();
  private readonly want = new THREE.Vector3();
  /** Where the lens is focused, how open it is, and how much light it lets in. */
  readonly focus = new THREE.Vector3(0, 1.2, 0);
  aperture = 0.0045;
  stop = 1;
  /** True on the frame a close-up starts or ends. */
  cut = false;

  /** `projected`: the arena is a render seen from HOME, so the camera must stay near it and closes in with a longer lens instead. */
  constructor(readonly camera = new THREE.PerspectiveCamera(HOME_FOV, 16 / 9, 0.1, 400), private readonly projected = false) {}

  /** Directional kick for a heavy hit, along the blade path. */
  kick(x: number, y: number, amount: number): void {
    this.shake.set(x, y).multiplyScalar(amount * (this.reducedShake ? 0.2 : 1));
    this.shakeTime = 0;
  }

  /** `at`: where the two are shown, which is not quite where the rules have them. */
  update(duel: Duel, at: Record<'player' | 'enemy', { x: number; z: number }>, dt: number, time: number): void {
    const cam = this.camera;
    const { player, enemy } = duel;
    const clash = player.state === 'clash';
    // Return from the close-up only after the lock ends, held a moment so the break is seen.
    if (clash) this.closeHold = 0.22;
    else this.closeHold = Math.max(0, this.closeHold - dt);
    const close = clash || this.closeHold > 0 ? 1 : 0;
    this.cut = close !== this.close;
    this.close = close;

    const threat = enemy.state === 'windup' || enemy.state === 'strike' || duel.phase !== 'fight';
    this.push += ((threat ? 1 : 0) - this.push) * (1 - Math.exp(-dt * (threat ? 5 : 2.5)));

    const mx = (at.player.x + at.enemy.x) / 2, mz = (at.player.z + at.enemy.z) / 2;
    // Between the two, so both are sharp.
    this.focus.set(at.player.x * 0.6 + at.enemy.x * 0.4, 1.2, at.player.z * 0.6 + at.enemy.z * 0.4);
    this.aperture = 0.0045;
    this.stop = 1;
    if (this.close && this.projected) {
      // The same place, a long lens: the world behind stacks up and melts.
      cam.position.copy(HOME);
      this.look.set(mx + 0.06, 1.52, mz - 0.05);
      this.focus.set(mx, 1.4, mz);
      this.aperture = 0.024;
      this.stop = 0.88;
      const v = (16.0 - 1.6 * Math.min(1, this.pushIn += dt * 0.6)) * THREE.MathUtils.DEG2RAD;
      cam.fov = Math.max(v, 2 * Math.atan(Math.tan(v * 0.62) / cam.aspect)) * THREE.MathUtils.RAD2DEG;
      this.follow.set(clamp(mx * 0.35, -0.35, 0.35), 0, clamp(mz * 0.2, -0.3, 0.3));
    } else if (this.close) {
      // 85 mm profile, on the camera's own side of the line.
      const f = duel.forward(player);
      const aspect = Math.min(1, cam.aspect / 1.2);
      this.want.set(mx - f.z * 4.6, 1.42, mz + f.x * 4.6);
      cam.position.copy(this.want);
      this.look.set(mx, 1.36, mz);
      cam.fov = 2 * Math.atan(Math.tan((16.5 * Math.PI) / 360) / aspect) * THREE.MathUtils.RAD2DEG;
      this.follow.set(mx * 0.35, 0, mz * 0.2);
    } else {
      this.pushIn = 0;
      const room = this.projected ? 0.35 : 0.5;
      this.want.set(clamp(mx * 0.45, -room, room), 0, clamp(mz * 0.25, -0.35, 0.35));
      this.follow.lerp(this.want, 1 - Math.exp(-dt * 2.2));
      // Narrow screens: come round behind the player and widen, so both fighters still fit.
      const narrow = this.projected ? 0 : clamp((1.5 - cam.aspect) / 1, 0, 1);
      cam.position.copy(HOME);
      cam.position.x -= narrow * 1.15;
      cam.position.z += narrow * 1.6;
      cam.position.y += narrow * 0.25;
      this.look.copy(LOOK);
      if (this.projected) this.look.addScaledVector(ASIDE, clamp((cam.aspect - 0.9) / 0.6, 0, 1));
      this.look.y -= narrow * 0.1;
      cam.position.lerp(this.look, this.push * 0.06);
      cam.position.add(this.follow);
      this.look.add(this.follow);
      const minH = 44 * THREE.MathUtils.DEG2RAD;
      const v = Math.max(HOME_FOV * THREE.MathUtils.DEG2RAD, 2 * Math.atan(Math.tan(minH / 2) / cam.aspect));
      cam.fov = v * THREE.MathUtils.RAD2DEG;
    }

    // Handheld drift, under half a degree.
    const lens = this.close && this.projected ? 0.4 : 1, drift = (this.reducedShake ? 0.0015 : 0.0045) * lens;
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
