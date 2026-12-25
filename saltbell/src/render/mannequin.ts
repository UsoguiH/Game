import * as THREE from 'three';
import type { Duel } from '../combat/duel';
import type { Fighter, PlateSlot } from '../combat/types';
import { Poser } from './pose';
import type { Pose } from './pose';
import type { Body } from './body';

const D = THREE.MathUtils.DEG2RAD;
const UPPER_ARM = 0.3, FOREARM = 0.29, THIGH = 0.45, SHIN = 0.45;
export const BLADE_REACH = 1.36, BUTT = 0.78;
const UP = new THREE.Vector3(0, 1, 0);

interface Foot { at: THREE.Vector3; from: THREE.Vector3; t: number; dur: number; moving: boolean }

/** Which way a knee or elbow bends, and where it ends up. */
function bend(a: THREE.Vector3, b: THREE.Vector3, l1: number, l2: number, hint: THREE.Vector3, joint: THREE.Vector3): void {
  const dir = tmpA.subVectors(b, a);
  const reach = (l1 + l2) * 0.998;
  let d = dir.length();
  if (d > reach) { b.copy(a).addScaledVector(dir, reach / d); d = reach; }
  dir.normalize();
  const along = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
  const out = Math.sqrt(Math.max(0, l1 * l1 - along * along));
  const side = tmpB.copy(hint).addScaledVector(dir, -hint.dot(dir));
  if (side.lengthSq() < 1e-6) side.set(0, 0, 1);
  joint.copy(a).addScaledVector(dir, along).addScaledVector(side.normalize(), out);
}
const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3(), tmpC = new THREE.Vector3(), tmpQ = new THREE.Quaternion();

/**
 * The grey-box stand-in: a jointed capsule figure, used only when The Ribs and its fighters cannot be loaded.
 */
export class Mannequin implements Body {
  readonly root = new THREE.Group();
  readonly poser = new Poser();
  /** World positions, refreshed each frame. */
  readonly tip = new THREE.Vector3();
  readonly mid = new THREE.Vector3();
  readonly chestAt = new THREE.Vector3();
  readonly feet: [Foot, Foot];
  /** Called when a foot lands. */
  onFoot: ((at: THREE.Vector3, hard: boolean) => void) | null = null;

  readonly blade: THREE.MeshStandardMaterial;
  private readonly parts: Record<string, THREE.Mesh> = {};
  private readonly plates = new Map<PlateSlot, THREE.Mesh>();
  private readonly chest = new THREE.Group();
  private readonly p: Record<string, THREE.Vector3> = {};
  private readonly scale: number;
  private kick = new THREE.Vector2();
  private kickV = new THREE.Vector2();
  private fall = 0;

  constructor(readonly id: Fighter['id'], colours: { body: number; limb: number; head: number; metal: number }) {
    this.scale = id === 'enemy' ? 1.14 : 1;
    this.root.scale.setScalar(this.scale);
    const mat = (color: number, roughness = 0.8, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness, metalness });
    const body = mat(colours.body), limb = mat(colours.limb), head = mat(colours.head, 0.6);
    const wood = mat(0x8a745c, 0.7);
    this.blade = mat(0xc8d0d4, 0.28, 0.85);

    const capsule = (name: string, r: number, len: number, m: THREE.Material, parent: THREE.Object3D = this.root) => {
      const mesh = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 14), m);
      mesh.castShadow = mesh.receiveShadow = true;
      this.parts[name] = mesh;
      parent.add(mesh);
      return mesh;
    };
    capsule('torso', 0.17, 0.3, body, this.chest).position.y = 0.27;
    this.parts.torso.scale.set(1.12, 1, 0.78);
    capsule('pelvis', 0.145, 0.1, body);
    capsule('head', 0.098, 0.07, head);
    // A brow ridge, so the facing direction is always visible.
    const brow = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.035, 0.05), limb);
    brow.position.set(0, 0.03, -0.09);
    this.parts.head.add(brow);
    for (const s of ['L', 'R']) {
      capsule(`upper${s}`, 0.056, UPPER_ARM, body);
      capsule(`fore${s}`, 0.046, FOREARM, limb);
      capsule(`thigh${s}`, 0.078, THIGH, limb);
      capsule(`shin${s}`, 0.058, SHIN, limb);
      capsule(`foot${s}`, 0.05, 0.14, head);
    }
    this.root.add(this.chest);

    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.02, BUTT + BLADE_REACH - 0.4, 8), wood);
    shaft.position.y = (BLADE_REACH - 0.4 - BUTT) / 2;
    const blade = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.46, 0.1), this.blade);
    blade.position.y = BLADE_REACH - 0.2;
    const hook = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.05, 0.2), this.blade);
    hook.position.set(0, BLADE_REACH - 0.38, 0.1);
    const weapon = new THREE.Group();
    weapon.add(shaft, blade, hook);
    for (const m of [shaft, blade, hook]) m.castShadow = true;
    this.parts.weapon = weapon as unknown as THREE.Mesh;
    this.root.add(weapon);

    if (id === 'enemy') {
      const metal = mat(colours.metal, 0.45, 0.6);
      const plate = (slot: PlateSlot, w: number, h: number, d: number, x: number, y: number, z: number, tilt: number) => {
        const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), metal);
        m.position.set(x, y, z);
        m.rotation.z = tilt;
        m.userData = { x, y, z, tilt };
        m.castShadow = true;
        this.plates.set(slot, m);
        this.chest.add(m);
      };
      // Slots are named from the player's side, and the enemy faces the player: left is +x here.
      plate('left', 0.27, 0.06, 0.3, 0.27, 0.5, 0, -0.35);
      plate('right', 0.27, 0.06, 0.3, -0.27, 0.5, 0, 0.35);
      plate('chest', 0.32, 0.34, 0.05, 0, 0.3, -0.16, 0);
    }
    for (const n of ['hip', 'neck', 'head', 'shL', 'shR', 'haL', 'haR', 'elL', 'elR', 'hiL', 'hiR', 'knL', 'knR', 'ftL', 'ftR', 'toe', 'dir', 'grip']) this.p[n] = new THREE.Vector3();
    const foot = (): Foot => ({ at: new THREE.Vector3(NaN, 0, 0), from: new THREE.Vector3(), t: 0, dur: 1, moving: false });
    this.feet = [foot(), foot()];
  }

  /** A blow lands: knock the upper body along the blade's path. */
  flinch(x: number, y: number, amount: number): void {
    const own = this.id === 'player' ? 1 : -1;
    this.kickV.x += x * own * amount;
    this.kickV.y += y * amount;
  }

  setHot(on: boolean): void { this.blade.emissive.set(on ? 0xffa040 : 0x000000); }

  plateMesh(slot: PlateSlot): THREE.Mesh | undefined {
    return this.plates.get(slot);
  }

  /** `dt` in seconds of real time; `still` during hit-stop. */
  update(duel: Duel, f: Fighter, x: number, z: number, t: number, time: number, dt: number, still: boolean): void {
    const pose = this.poser.update(duel, f, t, time, dt);
    const fw = duel.forward(f);
    this.root.position.set(x, 0, z);
    this.root.rotation.y = Math.atan2(-fw.x, -fw.z);

    const h = Math.min(dt, 0.033);
    this.kickV.addScaledVector(this.kick, -260 * h).multiplyScalar(Math.exp(-13 * h));
    this.kick.addScaledVector(this.kickV, h);

    const dying = duel.phase !== 'fight' && duel.winner !== f.id && f.id === 'enemy' && t > 900;
    this.fall = dying ? Math.min(1, this.fall + dt / 1.1) : 0;
    this.root.position.y = -this.fall * 1.2;
    this.root.visible = this.fall < 1;

    this.solve(pose, still ? 0 : dt, time);
    this.updatePlates(duel, time);
    this.root.updateMatrixWorld();
    this.tip.set(0, BLADE_REACH, 0).applyMatrix4(this.parts.weapon.matrixWorld);
    this.mid.set(0, BLADE_REACH - 0.5, 0).applyMatrix4(this.parts.weapon.matrixWorld);
    this.chestAt.set(0, 0.32, 0).applyMatrix4(this.chest.matrixWorld);
  }

  private updatePlates(duel: Duel, time: number): void {
    if (!this.plates.size) return;
    for (const plate of duel.plates) {
      const m = this.plates.get(plate.slot)!;
      m.visible = !plate.gone;
      const u = m.userData;
      const loose = plate.integrity <= 0 ? 1 : 0;
      // A loose plate hangs away from the body and rattles, which is the cue for the hook.
      m.rotation.set(loose * (0.28 + Math.sin(time * 23) * 0.06), 0, u.tilt * (1 + loose * 1.1) + loose * Math.sin(time * 19) * 0.09);
      m.position.set(u.x * (1 + loose * 0.14), u.y - loose * 0.05, u.z - loose * 0.045);
    }
  }

  private solve(o: Pose, dt: number, time: number): void {
    const p = this.p;
    p.hip.set(o.hipR, o.hipU, -o.hipF);
    this.chest.position.copy(p.hip);
    this.chest.rotation.set(-(o.lean + this.kick.y * -20) * D, -o.twist * D - this.kick.x * 0.5, -(o.side + this.kick.x * 26) * D, 'YXZ');
    this.chest.updateMatrix();
    const local = (v: THREE.Vector3, x: number, y: number, z: number) => v.set(x, y, z).applyMatrix4(this.chest.matrix);
    local(p.neck, 0, 0.53, 0);
    local(p.shL, -0.205, 0.45, 0);
    local(p.shR, 0.205, 0.45, 0);

    const head = this.parts.head;
    head.rotation.set((-o.lean * 0.35 - o.nod) * D, -o.twist * 0.25 * D + Math.sin(time * 0.6) * 0.03, -o.side * 0.3 * D, 'YXZ');
    head.position.set(0, 0.17, 0).applyEuler(head.rotation).add(p.neck);

    const pelvis = this.parts.pelvis;
    pelvis.position.copy(p.hip);
    pelvis.rotation.set(0, -o.twist * 0.5 * D, Math.PI / 2);
    const py = -o.twist * 0.5 * D;
    p.hiL.set(-0.11, -0.03, 0).applyAxisAngle(UP, py).add(p.hip);
    p.hiR.set(0.11, -0.03, 0).applyAxisAngle(UP, py).add(p.hip);

    // Weapon. The blade may skim the ground but never goes through it.
    p.grip.set(o.gripR + o.hipR * 0.7, o.gripU + (o.hipU - 0.88) * 0.5, -(o.gripF + o.hipF * 0.8));
    p.dir.set(o.dirR, o.dirU, -o.dirF);
    const low = (0.05 - p.grip.y) / BLADE_REACH;
    if (p.dir.y < low) {
      const flat = Math.hypot(p.dir.x, p.dir.z) || 1;
      const want = Math.sqrt(Math.max(0, 1 - low * low)) / flat;
      p.dir.set(p.dir.x * want, low, p.dir.z * want);
    }
    const butt = p.grip.y - p.dir.y * BUTT;
    if (butt < 0.03) p.grip.y += 0.03 - butt;
    this.parts.weapon.position.copy(p.grip);
    this.parts.weapon.quaternion.setFromUnitVectors(UP, p.dir.normalize());

    p.haL.copy(p.grip);
    p.haR.copy(p.grip).addScaledVector(p.dir, -0.48);
    this.arm('L', p.shL, p.haL, p.elL, -1);
    this.arm('R', p.shR, p.haR, p.elR, 1);

    this.step(0, -0.15, 0.24 + o.stride + o.hipF * 0.5, dt);
    this.step(1, 0.17, -0.3 + o.hipF * 0.2, dt);
    this.leg('L', p.hiL, 0, p.knL, p.ftL);
    this.leg('R', p.hiR, 1, p.knR, p.ftR);
  }

  private arm(s: 'L' | 'R', shoulder: THREE.Vector3, hand: THREE.Vector3, elbow: THREE.Vector3, side: number): void {
    bend(shoulder, hand, UPPER_ARM, FOREARM, tmpC.set(side * 0.7, -1, 0.35), elbow);
    this.limb(`upper${s}`, shoulder, elbow);
    this.limb(`fore${s}`, elbow, hand);
  }

  private leg(s: 'L' | 'R', hip: THREE.Vector3, i: 0 | 1, knee: THREE.Vector3, ankle: THREE.Vector3): void {
    ankle.copy(this.feet[i].at);
    ankle.y -= this.root.position.y;
    this.root.worldToLocal(ankle);
    ankle.y = this.feet[i].at.y / this.scale + 0.08;
    bend(hip, ankle, THIGH, SHIN, tmpC.set(i ? 0.25 : -0.12, 0, -1), knee);
    this.limb(`thigh${s}`, hip, knee);
    this.limb(`shin${s}`, knee, ankle);
    const foot = this.parts[`foot${s}`];
    foot.position.set(ankle.x, ankle.y - 0.03, ankle.z - 0.06);
    foot.rotation.set(Math.PI / 2, 0, i ? -0.5 : 0.1);
  }

  private limb(name: string, a: THREE.Vector3, b: THREE.Vector3): void {
    const m = this.parts[name];
    m.position.addVectors(a, b).multiplyScalar(0.5);
    m.quaternion.copy(tmpQ.setFromUnitVectors(UP, tmpA.subVectors(b, a).normalize()));
  }

  /** Feet are planted in the world and only move by taking a step, so they never slide. */
  private step(i: 0 | 1, right: number, forward: number, dt: number): void {
    const foot = this.feet[i], other = this.feet[1 - i];
    const want = tmpC.set(right, 0, -forward);
    this.root.updateMatrixWorld();
    want.applyMatrix4(this.root.matrixWorld).setY(0);
    if (Number.isNaN(foot.at.x)) foot.at.copy(want);
    const err = Math.hypot(foot.at.x - want.x, foot.at.z - want.z);
    if (!foot.moving && err > (other.moving ? 0.5 : 0.17)) {
      foot.moving = true;
      foot.from.copy(foot.at);
      foot.t = 0;
      foot.dur = THREE.MathUtils.clamp(0.24 - err * 0.16, 0.09, 0.2);
    }
    if (!foot.moving) return;
    foot.t += dt;
    const k = Math.min(1, foot.t / foot.dur);
    const e = k * k * (3 - 2 * k);
    foot.at.lerpVectors(foot.from, want, e);
    foot.at.y = Math.sin(Math.PI * k) * (0.05 + Math.min(0.1, foot.from.distanceTo(want) * 0.1));
    if (k >= 1) {
      foot.moving = false;
      foot.at.y = 0;
      this.onFoot?.(foot.at, foot.dur < 0.13);
    }
  }
}
