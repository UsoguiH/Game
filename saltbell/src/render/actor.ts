import * as THREE from 'three';
import type { Duel } from '../combat/duel';
import { clamp } from '../combat/math';
import type { Fighter, PlateSlot } from '../combat/types';
import type { Body } from './body';
import { Cues, type ClipMarks } from './cues';
import { Layers } from './layers';
import { Planter } from './planter';
import { NET, Skirt, type Capsule } from './skirt';

export interface ActorInfo { columns: number; rows: number; tips: number[][]; grips: Record<'L' | 'R', { pos: number[]; dir: number[] }>; lamp: number[]; face: number[]; cape?: { columns: number; rows: number; tips: number[][] } | null }
/** One sheet of hanging cloth: the bone it hangs from, and each of its own bones with its place in the list of points. */
interface Hanging { cloth: Skirt; from: number; hem: [number, number][] }
export interface ActorModel { rig: THREE.Object3D; heads: THREE.Vector3[]; bones: THREE.Bone[] }

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const A = V(), B = V(), C = V(), D = V(), E = V(), qa = Q(), qb = Q(), qc = Q(), m1 = new THREE.Matrix4(), ONE = V(1, 1, 1), UP = V(0, 1, 0), X = V(1, 0, 0);
const BLADE = V(0, 2.142, 0.086), MID = V(0, 1.62, 0.02);
/** Slots are named as the player sees them, so his left is the wearer's right arm. `id` is the mark in the mesh. */
export const PLATE: Record<PlateSlot, { id: number; bone: string }> = { right: { id: 1, bone: 'uparmL' }, left: { id: 2, bone: 'uparmR' }, chest: { id: 3, bone: 'spine3' } };
/** How far up the shaft a hand may slide. */
const HOLD = { L: [0.22, 1.2], R: [0.03, 0.9] } as const;

/** Where the middle joint of an arm or leg goes. `b` is pulled in if it is out of reach. */
function bend(a: THREE.Vector3, b: THREE.Vector3, l1: number, l2: number, hint: THREE.Vector3, joint: THREE.Vector3): void {
  const d = A.subVectors(b, a), most = (l1 + l2) * 0.9985;
  let len = d.length();
  if (len > most) { b.copy(a).addScaledVector(d, most / len); len = most; }
  d.normalize();
  const along = (l1 * l1 - l2 * l2 + len * len) / (2 * len), s = B.copy(hint).addScaledVector(d, -hint.dot(d));
  if (s.lengthSq() < 1e-8) s.set(0, 0, 1);
  joint.copy(a).addScaledVector(d, along).addScaledVector(s.normalize(), Math.sqrt(Math.max(0, l1 * l1 - along * along)));
}
const fx = V(), fy = V(), fz = V();
/** The turn that lays a bone along `d` with its hinge along `n`. */
function frame(d: THREE.Vector3, n: THREE.Vector3, out: THREE.Quaternion): THREE.Quaternion {
  fy.copy(d).normalize(); fx.copy(n).addScaledVector(fy, -n.dot(fy)).normalize(); fz.crossVectors(fx, fy);
  return out.setFromRotationMatrix(m1.makeBasis(fx, fy, fz));
}
interface Limb { a: number; b: number; c: number; l1: number; l2: number; hinge: THREE.Vector3; r1: THREE.Quaternion; r2: THREE.Quaternion; axis: THREE.Vector3 }

/**
 * A skinned fighter. The clips give the pose; this fits it to the moment: feet stay where they were planted, the blade
 * meets what it should meet, hands stay on the shaft, and the coat follows. Works in the rig's own frame (facing +z).
 */
export class Actor implements Body {
  readonly root = new THREE.Object3D();
  readonly tip = V();
  readonly mid = V();
  readonly chestAt = V();
  readonly lampAt = V();
  readonly faceAt = V();
  readonly planter = new Planter();
  readonly skeleton: THREE.Skeleton;
  /** x, y, z: how far each loose plate hangs off; w: 0 once it has been torn away. */
  readonly plates = [new THREE.Vector4(0, 0, 0, 1), new THREE.Vector4(0, 0, 0, 1), new THREE.Vector4(0, 0, 0, 1)];
  /** How hard the light in the helmet burns: 1 at rest. */
  burn = 1;
  /** How far the tips of the mane hang away from where they were set, in the world. */
  readonly drift = V();
  /** Where seawater runs out of the armour: elbows, wrists, knees, hips. */
  readonly joints = Array.from({ length: 9 }, () => V());
  readonly hot = { value: 0 };
  readonly previousBones: THREE.DataTexture;
  thrown: Partial<Record<PlateSlot, THREE.Mesh>> = {};

  private readonly ix: Record<string, number> = {};
  private readonly heads: THREE.Vector3[];
  private readonly pos: THREE.Vector3[];
  private readonly rot: THREE.Quaternion[];
  private readonly parent: number[];
  private readonly body: number[];
  private readonly steps: THREE.Object3D[];
  private readonly limbs: Record<'armL' | 'armR' | 'legL' | 'legR', Limb>;
  private readonly grips: Record<'L' | 'R', { pos: THREE.Vector3; dir: THREE.Vector3 }>;
  private readonly cues: Cues;
  private readonly layers: Layers;
  private readonly hanging: Hanging[];
  private readonly legs: Capsule[];
  private readonly trunk: Capsule[];
  private readonly lag = V(NaN);
  private readonly lagV = V();
  private heat = 1;
  private readonly solid: number[];
  private readonly weaponAt = V();
  private readonly weaponTurn = Q();
  private readonly lampRest: THREE.Vector3;
  private readonly faceRest: THREE.Vector3;
  private readonly kick = new THREE.Vector2();
  private readonly kickV = new THREE.Vector2();
  private readonly want = V();
  private readonly shift = V();
  private fall = 0;
  private bite = 0;
  private bob = 0;
  private fresh = true;
  private dt = 0;
  private time = 0;
  private state = 'idle';

  constructor(readonly id: Fighter['id'], readonly scale: number, model: ActorModel, info: ActorInfo, clips: THREE.AnimationClip[], marks: Record<string, ClipMarks>) {
    const who = id === 'player' ? 'ivara' : 'warden', { bones, heads } = model;
    this.root.scale.setScalar(scale);
    this.heads = heads;
    bones.forEach((b, i) => { this.ix[b.name] = i; b.matrixAutoUpdate = false; });
    this.parent = bones.map((b) => bones.indexOf(b.parent as THREE.Bone));
    this.pos = heads.map((h) => h.clone());
    this.rot = heads.map(() => Q());
    this.body = bones.map((_, i) => i).filter((i) => !/^(skirt|cape|weapon)/.test(bones[i].name));
    this.solid = [...this.body, this.ix.weapon];
    this.steps = ['stepL', 'stepR'].map((n) => model.rig.getObjectByName(n)!);
    this.skeleton = new THREE.Skeleton(bones, heads.map((h) => new THREE.Matrix4().makeTranslation(-h.x, -h.y, -h.z)));
    this.skeleton.computeBoneTexture();
    const now = this.skeleton.boneTexture!.image as { data: Float32Array; width: number; height: number };
    this.previousBones = new THREE.DataTexture(new Float32Array(now.data.length), now.width, now.height, THREE.RGBAFormat, THREE.FloatType);
    const limb = (a: string, b: string, c: string): Limb => {
      const i = [a, b, c].map((n) => this.ix[n]), u = V().subVectors(heads[i[1]], heads[i[0]]), v = V().subVectors(heads[i[2]], heads[i[1]]), hinge = V().crossVectors(u, v).normalize();
      return { a: i[0], b: i[1], c: i[2], l1: u.length(), l2: v.length(), hinge, r1: frame(u, hinge, Q()).invert(), r2: frame(v, hinge, Q()).invert(), axis: v.clone().normalize() };
    };
    this.limbs = { armL: limb('uparmL', 'foarmL', 'handL'), armR: limb('uparmR', 'foarmR', 'handR'), legL: limb('thighL', 'shinL', 'footL'), legR: limb('thighR', 'shinR', 'footR') };
    const grip = (s: 'L' | 'R') => ({ pos: V().fromArray(info.grips[s].pos), dir: V().fromArray(info.grips[s].dir) });
    this.grips = { L: grip('L'), R: grip('R') };
    this.lampRest = V().fromArray(info.lamp);
    this.faceRest = V().fromArray(info.face);
    this.cues = new Cues(who, marks);
    this.layers = new Layers(model.rig, clips, marks, who);
    const hang = (name: string, from: string, w: { columns: number; rows: number; tips: number[][] }, weave?: typeof NET): Hanging => {
      const rest: THREE.Vector3[] = [], hem: Hanging['hem'] = [];
      for (let c = 0; c < w.columns; c++) { for (let k = 0; k < w.rows; k++) { const b = this.ix[`${name}${c}_${k}`]; hem.push([b, rest.length]); rest.push(heads[b].clone()); } rest.push(V().fromArray(w.tips[c])); }
      return { cloth: new Skirt(rest, w.columns, w.rows, scale, weave), from: this.ix[from], hem };
    };
    this.hanging = [hang('skirt', 'hips', info)];
    if (info.cape) this.hanging.push(hang('cape', 'spine3', info.cape, NET));
    const capsule = (r: number): Capsule => ({ a: V(), b: V(), r: r * scale });
    this.legs = [capsule(0.135), capsule(0.092), capsule(0.135), capsule(0.092)];
    this.trunk = [...this.legs, capsule(0.165)];
  }

  get feet(): readonly { at: THREE.Vector3 }[] { return this.planter.feet; }
  /** Extra heading for the clash close-up, which is staged side on so both helmets show. */
  turned = 0;
  /** In that shot: the heading his head is brought to, and how firmly. */
  readonly glance = { yaw: 0, hold: 0 };
  /** Feet the legs could not reach last frame. */
  private readonly short = [false, false];
  /** How far, and to which side, the blade is being held off the other man, and where he stood when his bones were last set. */
  private readonly off = V();
  private onSide = 0;
  private readonly stood = V();

  get onFoot(): Planter['onFoot'] { return this.planter.onFoot; }
  set onFoot(f: Planter['onFoot']) { this.planter.onFoot = f; }

  flinch(x: number, y: number, amount: number): void {
    const own = this.id === 'player' ? 1 : -1;
    this.kickV.x += x * own * amount;
    this.kickV.y += y * amount;
  }

  plateMesh(slot: PlateSlot): THREE.Mesh | undefined {
    const m = this.thrown[slot];
    if (m) { m.matrixWorld.copy(this.skeleton.bones[this.ix[PLATE[slot].bone]].matrixWorld).multiply(m.userData.rest as THREE.Matrix4); m.matrixWorldAutoUpdate = false; }
    return m;
  }

  setHot(on: boolean): void { this.hot.value = on ? 1 : 0; }

  /** After a cut in time or place: nothing carries over. */
  reset(): void { this.fresh = true; this.planter.reset(); this.hanging.forEach((h) => h.cloth.reset()); this.lag.set(NaN, 0, 0); this.layers.reset(); this.kick.set(0, 0); this.kickV.set(0, 0); this.fall = 0; this.shift.set(0, 0, 0); this.off.set(0, 0, 0); this.onSide = 0; this.short.fill(false); }

  update(duel: Duel, f: Fighter, x: number, z: number, t: number, time: number, dt: number, still: boolean): void {
    this.pose(duel, f, x, z, t, time, dt, still);
    this.finish();
  }

  /** First half: clips, stance and where the blade wants to be. Nothing is final until `finish`. */
  pose(duel: Duel, f: Fighter, x: number, z: number, t: number, time: number, dt: number, still: boolean): void {
    const go = still ? 0 : Math.min(dt, 0.05), other = f.id === 'player' ? duel.enemy : duel.player, fw = duel.forward(f);
    this.dt = go; this.time = time; this.state = f.state;
    this.layers.update(this.cues.read(duel, f, t, this.layers.top), go);

    // The fight decides where he stands; he sinks into the sand only once he is down.
    const down = duel.phase !== 'fight' && duel.winner !== f.id && f.id === 'enemy' && t > 1500;
    this.fall = down ? Math.min(1, this.fall + go / 1.1) : 0;
    // The great blow at the end of a combination leaves the ground.
    const sw0 = f.swing, off = sw0?.kind === 'huge' && f.state !== 'recover' ? Math.sin(Math.PI * clamp(((f.state === 'windup' ? t : sw0.windup + t) - 50) / (sw0.windup + sw0.contact - 50), 0, 1)) : 0;
    this.root.position.set(x, -this.fall * 1.3 + off * 0.42, z);
    this.root.rotation.y = Math.atan2(fw.x, fw.z) + this.turned;
    this.root.visible = this.fall < 1;
    this.root.updateMatrixWorld();
    if (f.id === 'enemy') this.updatePlates(duel, time);

    const h = Math.min(dt, 0.033);
    this.kickV.addScaledVector(this.kick, -260 * h).multiplyScalar(Math.exp(-13 * h));
    this.kick.addScaledVector(this.kickV, h);
    this.forward();

    // Where the blade is, before anything corrects it.
    const w = this.skeleton.bones[this.ix.weapon];
    this.weaponAt.copy(w.position);
    this.weaponTurn.copy(w.quaternion);
    this.weaponAt.x -= this.kick.x * 0.10;
    if (f.state === 'clash') {
      // The hands stay below the chin: this is the one shot that is about the helmets. Whoever is winning leans the crossing over the other.
      this.want.set(0, -0.08, 0.03 + duel.clash.value * 0.05 * (f.id === 'player' ? 1 : -1));
    } else this.want.set(0, 0, 0);
    this.shift.lerp(this.want, 1 - Math.exp(-dt * 9));
    this.weaponAt.add(this.shift);

    // A blow has to arrive where its target stands, so the shaft runs through his hands until the tip bites and no further.
    const sw = f.swing, going = f.state === 'strike' && sw && !['super', 'cast', 'feint'].includes(sw.kind);
    const k = going ? clamp(t / sw.contact, 0, 1) ** 2 : f.state === 'finisher' && duel.winner === f.id ? clamp((t - 200) / 110, 0, 1) : 0;
    this.bite = k > 0 ? k : this.bite * Math.exp(-go * 9);
    if (this.bite > 0.01) {
      const gap = Math.hypot(other.pos.x - f.pos.x, other.pos.z - f.pos.z) / this.scale, end = A.copy(BLADE).applyQuaternion(this.weaponTurn).add(this.weaponAt), dir = B.copy(UP).applyQuaternion(this.weaponTurn);
      const over = clamp(end.z - (gap - 0.02), -0.12, 0.62) * this.bite * clamp(dir.z * 1.6, 0, 1);
      this.weaponAt.addScaledVector(dir, -over);
    }
  }

  /** The shaft and blade as a segment in the world. */
  blade(from: THREE.Vector3, to: THREE.Vector3): void {
    from.set(0, 0.75, 0).applyQuaternion(this.weaponTurn).add(this.weaponAt).applyMatrix4(this.root.matrixWorld);
    to.set(0, 2.08, 0.03).applyQuaternion(this.weaponTurn).add(this.weaponAt).applyMatrix4(this.root.matrixWorld);
  }

  /**
   * Keeps a blade that is not striking out of the other man. The shaft turns in the front hand, always to the side it is already on,
   * so it can neither pass through him nor flicker from side to side.
   */
  fend(other: Actor, free: boolean): void {
    this.blade(fa, fb);
    const bones = other.skeleton.bones, low = fc.setFromMatrixPosition(bones[other.ix.hips].matrixWorld), high = fd.setFromMatrixPosition(bones[other.ix.neck].matrixWorld);
    // Bones hold last frame's place; move them to where he stands now.
    fe.subVectors(other.root.position, other.stood); low.add(fe); high.add(fe);
    const r = 0.19 * other.scale, d = nearest(fa, fb, low, high), n = fe.crossVectors(ff.subVectors(high, low), fg.subVectors(fb, fa)).normalize(), s = fg.subVectors(pa, pb).dot(n);
    if (d >= r || !this.onSide) this.onSide = s < 0 ? -1 : 1;
    const want = free || d >= r ? 0 : this.onSide * Math.sqrt(Math.max(0, r * r - Math.max(0, d * d - s * s))) - s;
    this.off.lerp(fg.copy(n).multiplyScalar(want), 1 - Math.exp(-this.dt * (want ? 60 : 12)));
    if (this.off.lengthSq() < 1e-7) return;
    // Turn about the front hand where that is far enough away, or simply carry the weapon aside.
    const at = ff.copy(pa).sub(this.root.position).applyQuaternion(qa.copy(this.root.quaternion).invert()).divideScalar(this.scale), by = fg.copy(this.off).applyQuaternion(qa).divideScalar(this.scale);
    const hand = fc.copy(UP).applyQuaternion(this.weaponTurn).multiplyScalar(0.62).add(this.weaponAt);
    at.sub(hand);
    if (at.length() < 0.4) { this.weaponAt.add(by); return; }
    const turn = qb.setFromUnitVectors(fd.copy(at).normalize(), at.add(by).normalize());
    this.weaponAt.sub(hand).applyQuaternion(turn).add(hand);
    this.weaponTurn.premultiply(turn);
  }

  /** Moves the weapon by a distance in the world, before the hands are fitted to it. */
  nudge(by: THREE.Vector3): void { this.weaponAt.add(C.copy(by).applyQuaternion(qa.copy(this.root.quaternion).invert()).divideScalar(this.scale)); }

  finish(): void {
    const { ix, pos, rot } = this;
    this.plant();
    this.clearBody();
    this.hold('L', this.limbs.armL);
    this.hold('R', this.limbs.armR);
    pos[ix.weapon].copy(this.weaponAt);
    rot[ix.weapon].copy(this.weaponTurn);

    // Keep last frame's bones for motion blur, then write this frame's.
    const now = this.skeleton.boneMatrices as Float32Array, before = (this.previousBones.image as unknown as { data: Float32Array }).data;
    before.set(now);
    const world = this.root.matrixWorld, bones = this.skeleton.bones;
    for (const i of this.solid) bones[i].matrixWorld.multiplyMatrices(world, m1.compose(pos[i], rot[i], ONE));
    this.stood.copy(this.root.position);
    this.cloth();
    this.skeleton.update();
    if (this.fresh) { before.set(this.skeleton.boneMatrices as Float32Array); this.fresh = false; }
    this.previousBones.needsUpdate = true;

    this.tip.copy(BLADE).applyMatrix4(bones[ix.weapon].matrixWorld);
    this.mid.copy(MID).applyMatrix4(bones[ix.weapon].matrixWorld);
    this.chestAt.set(0, 0.17, 0.10).applyMatrix4(bones[ix.spine3].matrixWorld);
    this.lampAt.copy(this.lampRest).sub(this.heads[ix.hips]).applyMatrix4(bones[ix.hips].matrixWorld);
    this.faceAt.copy(this.faceRest).sub(this.heads[ix.head]).applyMatrix4(bones[ix.head].matrixWorld);
    JOINTS.forEach((n, i) => { this.joints[i].copy(this.pos[ix[n]]).applyMatrix4(this.root.matrixWorld); });
    this.express();
  }

  /** Turns and places every bone from the hips out, adding the knock of a blow on the way. */
  private forward(): void {
    const { ix, pos, rot, heads, parent } = this, bones = this.skeleton.bones;
    for (const i of this.body) {
      const p = parent[i], b = bones[i];
      if (p < 0) { rot[i].copy(b.quaternion); pos[i].copy(b.position); continue; }
      rot[i].multiplyQuaternions(rot[p], b.quaternion);
      if (i === ix.spine2 || i === ix.spine3) rot[i].premultiply(qa.setFromEuler(EU.set(this.kick.y * -0.16, -this.kick.x * 0.22, this.kick.x * 0.20)));
      if (i === ix.head) rot[i].premultiply(qa.setFromEuler(EU.set(this.kick.y * 0.20, this.kick.x * 0.25, -this.kick.x * 0.15)));
      if (this.turned && (i === ix.head || i === ix.neck)) rot[i].slerp(qa.setFromEuler(EU.set(0.08, this.glance.yaw, 0)), this.glance.hold * (i === ix.head ? 1 : 0.5));
      pos[i].subVectors(heads[i], heads[p]).applyQuaternion(rot[p]).add(pos[p]);
    }
  }

  /** Steps, knees, and hips low enough for both legs to reach. */
  private plant(): void {
    const { ix, pos, heads } = this, world = this.root.matrixWorld, y = this.root.rotation.y, still = this.root.position.y;
    const ankle = heads[ix.footL].y, walk = this.planter.feet;
    ([0, 1] as const).forEach((i) => {
      const s = this.steps[i];
      this.want.set(s.position.x, 0, s.position.z).applyMatrix4(world).setY(0);
      this.planter.step(i, this.want, y + 2 * Math.atan2(s.quaternion.y, s.quaternion.w), this.dt, this.short[i]);
    });
    // The body dips as a foot leaves the ground and catches itself as it lands.
    const lift = Math.max(walk[0].moving ? Math.sin(Math.PI * walk[0].t / walk[0].dur) : 0, walk[1].moving ? Math.sin(Math.PI * walk[1].t / walk[1].dur) : 0);
    this.bob += (lift - this.bob) * (1 - Math.exp(-this.dt * 30));
    let drop = -0.022 * this.bob;
    const at = [F0, F1], toes = [T0, T1];
    ([0, 1] as const).forEach((i) => {
      const f = walk[i], l = i ? this.limbs.legR : this.limbs.legL;
      at[i].copy(f.at).setY(f.at.y + still); this.root.worldToLocal(at[i]); at[i].y = f.at.y / this.scale + ankle;
      toes[i].setFromAxisAngle(UP, f.yaw - y);
      const hip = pos[l.a], flat = Math.hypot(at[i].x - hip.x, at[i].z - hip.z), long = (l.l1 + l.l2) * 0.985;
      drop = Math.min(drop, at[i].y + 0.055 + Math.sqrt(Math.max(0.05, long * long - flat * flat)) - hip.y);
    });
    // Everything the hips carry goes down together. Legs are laid afterwards, from the ground up.
    // In a long lunge the trailing heel comes up instead of the hips going all the way down.
    drop = Math.max(drop, -0.13);
    if (drop < 0) { for (const i of this.body) pos[i].y += drop; this.weaponAt.y += drop * 0.7; }
    ([0, 1] as const).forEach((i) => {
      const s = i ? 'R' : 'L', l = i ? this.limbs.legR : this.limbs.legL, hip = pos[l.a], foot = at[i], toe = toes[i], far = foot.distanceTo(hip) - (l.l1 + l.l2) * 0.985, toeBone = ix[`toe${s}`];
      const step = walk[i].moving ? Math.sin(Math.PI * Math.min(1, walk[i].t / walk[i].dur)) * 0.35 : 0, heel = Math.max(step, far > 0 ? Math.min(1.1, far * 5.5) : 0);
      qb.copy(toe).multiply(qa.setFromAxisAngle(X, heel));
      if (heel > 0) { D.subVectors(heads[toeBone], heads[l.c]); foot.add(E.copy(D).applyQuaternion(toe)).sub(E.copy(D).applyQuaternion(qb)); }       // Roll over the ball of the foot, which stays put.
      C.set(i ? -0.14 : 0.14, 0, 1).applyQuaternion(qc.identity().slerp(toe, 0.75));
      D.copy(foot);      // Not A or B: `bend` works in those.
      bend(hip, foot, l.l1, l.l2, C, pos[l.b]);
      this.short[i] = D.distanceToSquared(foot) > 1e-6;
      if (this.short[i]) this.planter.lift(i);      // Pulled off its mark, so it is already on its way: a foot never drags.
      pos[l.c].copy(foot);
      this.lay(l, E.copy(l.hinge).applyQuaternion(toe));
      this.rot[l.c].copy(qb);
      pos[toeBone].subVectors(heads[toeBone], heads[l.c]).applyQuaternion(qb).add(foot);
      this.rot[toeBone].copy(toe);
    });
  }

  /** Turns both bones of a limb to match its joints. `spare` is the hinge to use when it is straight. */
  private lay(l: Limb, spare: THREE.Vector3): void {
    const { pos, rot } = this;
    A.subVectors(pos[l.b], pos[l.a]); B.subVectors(pos[l.c], pos[l.b]); C.crossVectors(A, B);
    if (C.lengthSq() < 1e-7) C.copy(spare); else if (C.dot(spare) < 0) C.negate();
    frame(A, C, rot[l.a]).multiply(l.r1);
    frame(B, C, rot[l.b]).multiply(l.r2);
  }

  /** Pushes the shaft out of the trunk, the head and the thighs, lifts it off the sand, and brings it within reach. */
  private clearBody(): void {
    const { ix, pos } = this, w = this.weaponAt, dir = D.copy(UP).applyQuaternion(this.weaponTurn);
    for (let pass = 0; pass < 2; pass++) for (const [a, b, r] of BODY) {
      let best = 9; const from = pos[ix[a]], to = pos[ix[b]];
      for (let u = 0; u <= 1; u += 0.2) {
        A.lerpVectors(from, to, u); B.copy(w).addScaledVector(dir, clamp(E.subVectors(A, w).dot(dir), 0, 1.6)).sub(A);
        const d = B.length();
        if (d < best) { best = d; C.copy(B); }
      }
      if (best < r) { C.y *= 0.25; C.x -= 0.012; C.z += 0.02; w.addScaledVector(C.normalize(), (r - best) * 0.8); }
    }
    for (const [s, l] of [['L', this.limbs.armL], ['R', this.limbs.armR]] as const) {
      const most = l.l1 + l.l2 + 0.05, at = this.reach(s, dir, E), over = at.distanceTo(pos[l.a]) - most;
      if (over > 0) w.addScaledVector(A.subVectors(pos[l.a], at).normalize(), over * 0.9);
    }
    const low = 0.04 - (w.y + dir.y * 2.14);
    if (low > 0) { A.copy(dir).setY(dir.y + low / 1.36).normalize(); B.copy(w).addScaledVector(dir, 0.78); this.weaponTurn.premultiply(qa.setFromUnitVectors(dir, A)); w.copy(B).addScaledVector(A, -0.78); }
    if (w.y < 0.02) w.y = 0.02;
  }

  /** Where a hand holds the shaft: as near as it can to where the clip had it. */
  private reach(s: 'L' | 'R', dir: THREE.Vector3, out: THREE.Vector3): THREE.Vector3 {
    const h = this.ix[`hand${s}`], g = this.grips[s];
    out.copy(g.pos).applyQuaternion(this.rot[h]).add(this.pos[h]).sub(this.weaponAt);
    return out.copy(dir).multiplyScalar(clamp(out.dot(dir), HOLD[s][0], HOLD[s][1])).add(this.weaponAt);
  }

  private hold(s: 'L' | 'R', l: Limb): void {
    const { pos, rot } = this, g = this.grips[s], dir = D.copy(UP).applyQuaternion(this.weaponTurn), at = this.reach(s, dir, fz2);
    const elbow = E.copy(pos[l.b]).sub(A.addVectors(pos[l.a], pos[l.c]).multiplyScalar(0.5));       // Keep the elbow where the clip put it.
    const hand = rot[l.c];
    hand.premultiply(qa.setFromUnitVectors(A.copy(g.dir).applyQuaternion(hand).normalize(), dir));
    const wrist = pos[l.c].copy(at).sub(A.copy(g.pos).applyQuaternion(hand));
    const hint = hintV.copy(elbow);
    bend(pos[l.a], wrist, l.l1, l.l2, hint, pos[l.b]);
    this.lay(l, spareV.copy(l.hinge).applyQuaternion(rot[l.a]));
    // Half of the wrist's roll is carried by the forearm, as it is by the bones in a real one.
    qa.copy(rot[l.b]).invert().multiply(hand);
    const roll = 2 * Math.atan2(l.axis.x * qa.x + l.axis.y * qa.y + l.axis.z * qa.z, qa.w), r = Math.atan2(Math.sin(roll), Math.cos(roll));
    rot[l.b].multiply(qa.setFromAxisAngle(l.axis, r * 0.5));
  }

  private cloth(): void {
    const { ix, pos, heads } = this, world = this.root.matrixWorld, bones = this.skeleton.bones, legs = this.legs;
    ([['thighL', 'shinL', 'footL'], ['thighR', 'shinR', 'footR']] as const).forEach((n, i) => {
      const [a, b, c] = n.map((k) => ix[k]);
      legs[i * 2].a.copy(pos[a]).applyMatrix4(world); legs[i * 2].b.copy(pos[b]).applyMatrix4(world);
      legs[i * 2 + 1].a.copy(legs[i * 2].b); legs[i * 2 + 1].b.copy(pos[c]).applyMatrix4(world);
    });
    this.trunk[4].a.copy(pos[ix.hips]).applyMatrix4(world); this.trunk[4].b.copy(pos[ix.spine3]).applyMatrix4(world);
    for (const { cloth, from, hem } of this.hanging) {
      const at = m2.copy(bones[from].matrixWorld).multiply(m1.makeTranslation(A.copy(heads[from]).negate()));
      cloth.update(this.dt, at, from === ix.hips ? legs : this.trunk, this.time);
      const turn = qb.multiplyQuaternions(this.root.quaternion, this.rot[from]);
      for (const [i, n] of hem) {
        const p = cloth.points[n];
        A.subVectors(cloth.rest[n + 1], cloth.rest[n]).normalize().applyQuaternion(turn);
        B.subVectors(cloth.points[n + 1], p).normalize();
        bones[i].matrixWorld.compose(p, qa.setFromUnitVectors(A, B).multiply(turn), C.setScalar(this.scale));
      }
    }
  }

  /** There is no face to read, so the fire in the helmet says it: it flares with effort and gutters with pain. Behind it, the mane trails. */
  private express(): void {
    const s = this.state, k = 1 - Math.exp(-this.dt * 14), head = this.skeleton.bones[this.ix.head].matrixWorld,
      want = s === 'strike' || s === 'clash' ? 1.75 : s === 'windup' ? 1.45 : s === 'parry' || s === 'brace' ? 1.3 : s === 'dodge' ? 1.2 : s === 'stagger' ? 0.40 : s === 'finisher' && this.fall >= 0 && this.id === 'enemy' ? 0.12 : 1;
    this.heat += (want * Math.max(0.25, 1 - this.kickV.length() * 0.2) - this.heat) * k;
    this.burn = this.heat * (1 + 0.06 * Math.sin(this.time * 11.3 + this.scale * 9) + 0.05 * Math.sin(this.time * 17.9));
    // The mane: how far its tips have fallen behind the head, and how far off plumb the head has tipped it.
    A.set(0, 0.05, -0.12).applyMatrix4(head);
    if (Number.isNaN(this.lag.x)) { this.lag.copy(A); this.lagV.set(0, 0, 0); }
    const dt = Math.min(this.dt, 0.033);
    this.lagV.addScaledVector(B.subVectors(A, this.lag), 95 * dt).multiplyScalar(Math.exp(-11 * dt));
    this.lag.addScaledVector(this.lagV, dt);
    B.subVectors(this.lag, A).clampLength(0, 0.20);
    C.set(0, -1, 0).transformDirection(head);
    this.drift.set(0, -1, 0).sub(C).multiplyScalar(0.26).add(B);
  }

  /** A torn plate hangs away from the body and rattles, until a great blow takes it. */
  private updatePlates(duel: Duel, time: number): void {
    for (const p of duel.plates) {
      const i = PLATE[p.slot].id - 1, loose = p.integrity <= 0 ? 1 : 0, shake = Math.sin(time * 23 + i) * 0.006 * loose;
      this.plates[i].set((i === 0 ? 0.035 : i === 1 ? -0.035 : 0.008) * loose + shake, -0.045 * loose + shake * 0.6, (i === 2 ? 0.045 : 0.018) * loose + shake, p.gone ? 0 : 1);
    }
  }
}
const EU = new THREE.Euler(0, 0, 0, 'YXZ'), F0 = V(), F1 = V(), T0 = Q(), T1 = Q(), fz2 = V(), hintV = V(), spareV = V(), m2 = new THREE.Matrix4();
const JOINTS = ['foarmL', 'foarmR', 'handL', 'handR', 'shinL', 'shinR', 'hips', 'uparmL', 'uparmR'];
const BODY = [['hips', 'neck', 0.155], ['neck', 'head', 0.12], ['thighL', 'shinL', 0.085], ['thighR', 'shinR', 0.085]] as const;

const a0 = V(), a1 = V(), b0 = V(), b1 = V(), u = V(), v = V(), w = V(), pa = V(), pb = V();
const fa = V(), fb = V(), fc = V(), fd = V(), fe = V(), ff = V(), fg = V();
/** Nearest points of two segments, left in `pa` and `pb`. */
function nearest(a0: THREE.Vector3, a1: THREE.Vector3, b0: THREE.Vector3, b1: THREE.Vector3): number {
  u.subVectors(a1, a0); v.subVectors(b1, b0); w.subVectors(a0, b0);
  const a = u.dot(u), b = u.dot(v), c = v.dot(v), d = u.dot(w), e = v.dot(w), k = a * c - b * b;
  const s = k < 1e-6 ? 0.5 : clamp((b * e - c * d) / k, 0, 1), t = clamp((b * s + e) / c, 0, 1), s2 = clamp((b * t - d) / a, 0, 1);
  pa.copy(a0).addScaledVector(u, s2); pb.copy(b0).addScaledVector(v, t);
  return pa.distanceTo(pb);
}

/**
 * Brings two weapons together where the fight says they touch: a parry, a block, a lock.
 * Returns the point where they meet, or null when they are apart.
 */
export function engage(player: Actor, enemy: Actor, duel: Duel, out: THREE.Vector3): THREE.Vector3 | null {
  const p = duel.player, e = duel.enemy;
  // A cut is meant to land, and it is answered by a flinch, a stagger or a fall. Anything else stays out of the other man.
  const cutting = (f: Fighter) => f.state === 'strike' || f.state === 'clash' || f.state === 'finisher' || (f.state === 'recover' && f.why === 'swing' && f.t < 90);
  let much = 0, mine = 0.5;
  if (p.state === 'clash') much = 1;
  else for (const [att, def, share] of [[e, p, 0.65], [p, e, 0.35]] as const) {
    const guarding = def.state === 'parry' || def.state === 'brace' || (def.state === 'recover' && def.why === 'parry');
    const near = att.state === 'strike' && att.swing ? clamp((att.t / att.swing.contact - 0.35) / 0.65, 0, 1) : att.state === 'recover' && (att.why === 'parried' || att.why === 'blocked') ? 1 - clamp(att.t / 110, 0, 1) : 0;
    if ((guarding || near > 0 && att.state === 'recover') && near > much) { much = near; mine = share; }
  }
  const apart = () => { player.fend(enemy, cutting(p)); enemy.fend(player, cutting(e)); };
  if (much <= 0) { apart(); return null; }
  player.blade(a0, a1); enemy.blade(b0, b1);
  const gap = nearest(a0, a1, b0, b1), pull = gap > 1e-4 ? Math.min(1, 0.45 / gap) * much * (1 - 0.018 / Math.max(gap, 0.018)) : 0;
  u.subVectors(pb, pa).multiplyScalar(pull);
  player.nudge(v.copy(u).multiplyScalar(mine));
  enemy.nudge(v.copy(u).multiplyScalar(mine - 1));
  out.addVectors(pa, pb).multiplyScalar(0.5);
  apart();
  return out;
}
