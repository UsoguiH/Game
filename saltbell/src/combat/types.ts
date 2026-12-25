/** Directions are in the duel frame: +x is the player's right, +y is up. */
export interface Dir { x: number; y: number }
/** Ground position. The enemy starts on -z, the player on +z. */
export interface Pos { x: number; z: number }

export const LEFT: Dir = { x: -1, y: 0 };
export const RIGHT: Dir = { x: 1, y: 0 };
export const UP: Dir = { x: 0, y: 1 };
export const DOWN: Dir = { x: 0, y: -1 };

export type State =
  | 'idle' | 'windup' | 'strike' | 'recover' | 'brace'
  | 'parry' | 'step' | 'stagger' | 'clash' | 'finisher';

/** 'held': the blow was stopped by a guard, so he is back in balance quickly and never really open. */
export type RecoverWhy = 'swing' | 'whiff' | 'parried' | 'blocked' | 'hit' | 'parry' | 'step' | 'clash' | 'rouse' | 'held';

export type SwingKind = 'cut' | 'light' | 'heavy' | 'feint' | 'hook' | 'ring';

export interface Swing {
  kind: SwingKind;
  path: Dir;
  windup: number;
  /** Milliseconds from the start of the strike to contact. */
  contact: number;
  recover: number;
  resolved: boolean;
  /** It landed on a guard. */
  held?: boolean;
}

/** One blow in an enemy string. */
export interface Blow {
  kind: 'light' | 'heavy' | 'feint';
  path: Dir;
  /** Extra milliseconds the blade hangs before it comes. Only for blows after the first. */
  late?: number;
}

export type PlateSlot = 'left' | 'right' | 'chest';
export interface Plate { slot: PlateSlot; integrity: number; gone: boolean }

export interface Fighter {
  id: 'player' | 'enemy';
  pos: Pos;
  state: State;
  /** Time in the current state. */
  t: number;
  /** Length of the current state, Infinity if open-ended. */
  dur: number;
  why: RecoverWhy;
  health: number;
  maxHealth: number;
  footing: number;
  sinceFootingLoss: number;
  swing: Swing | null;
  /** Direction of the last parry, step or received blow. */
  dir: Dir;
  /** Where the current lunge, step or knock-back started and ends. */
  from: Pos;
  to: Pos;
}

export type Intent =
  | { type: 'swipe'; dir: Dir }
  | { type: 'step'; side: -1 | 1 }
  | { type: 'hook' }
  | { type: 'ring' };

export type FinisherKind = 'centre' | 'left' | 'right';

export type DuelEvent =
  | { type: 'windup'; who: Fighter['id']; swing: Swing }
  | { type: 'strike'; who: Fighter['id']; swing: Swing }
  | { type: 'hit'; who: Fighter['id']; swing: Swing; damage: number; heavy: boolean; combo: number }
  | { type: 'blocked'; who: Fighter['id']; swing: Swing }
  | { type: 'parried'; who: Fighter['id']; swing: Swing; notes: number }
  | { type: 'parryMiss'; who: Fighter['id'] }
  | { type: 'whiff'; who: Fighter['id']; swing: Swing; stepped: boolean }
  | { type: 'step'; who: Fighter['id'] }
  | { type: 'stagger'; who: Fighter['id'] }
  | { type: 'rouse' }
  | { type: 'plateLoose'; slot: PlateSlot }
  | { type: 'plateOff'; slot: PlateSlot }
  | { type: 'hookSlip' }
  | { type: 'ring' }
  | { type: 'clash'; push: Dir }
  | { type: 'clashTurn'; push: Dir }
  | { type: 'clashEnd'; won: boolean }
  | { type: 'finisher'; loser: Fighter['id']; kind: FinisherKind }
  | { type: 'over'; winner: Fighter['id'] };

/** What the last enemy blow and the player's answer looked like. Shown in the debug panel. */
export interface Judgement { text: string; offset: number | null }
