import type * as THREE from 'three';
import type { Duel } from '../combat/duel';
import type { Fighter, PlateSlot } from '../combat/types';

/** What the game needs from a fighter's body, whether it is the real one or the grey-box stand-in. */
export interface Body {
  readonly root: THREE.Object3D;
  /** World positions, refreshed each frame. */
  readonly tip: THREE.Vector3;
  readonly mid: THREE.Vector3;
  readonly chestAt: THREE.Vector3;
  readonly feet: readonly { at: THREE.Vector3 }[];
  /** Called when a foot lands. */
  onFoot: ((at: THREE.Vector3, hard: boolean) => void) | null;
  /** `t` is the interpolated time in the current state, `dt` real seconds; `still` during hit-stop. */
  update(duel: Duel, f: Fighter, x: number, z: number, t: number, time: number, dt: number, still: boolean): void;
  /** A blow lands: knock the upper body along the blade's path. */
  flinch(x: number, y: number, amount: number): void;
  plateMesh(slot: PlateSlot): THREE.Mesh | undefined;
  setHot(on: boolean): void;
}
