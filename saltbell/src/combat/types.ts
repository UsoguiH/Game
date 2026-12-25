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
  | 'parry' | 'dodge' | 'stagger' | 'clash' | 'finisher';

/** 'held': the blow was stopped by a guard, so he is back in balance quickly. */
export type RecoverWhy = 'swing' | 'whiff' | 'parried' | 'blocked' | 'hit' | 'parry' | 'dodge' | 'clash' | 'rouse' | 'held';

/** Player: 'cut', 'huge' (the end of a combination), 'super' and 'cast'. Enemy: the rest; a 'lock' ends in crossed blades. */
export type SwingKind = 'cut' | 'huge' | 'super' | 'cast' | 'light' | 'heavy' | 'feint' | 'lock';

export interface Swing {
  kind: SwingKind;
  /** One of the four directions: it picks the pose and the side it lands on. */
  path: Dir;
  /** The direction as it was drawn. */
  aim: Dir;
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
  kind: 'light' | 'heavy' | 'feint' | 'lock';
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
  /** How much more the enemy can have turned aside before he is open. */
  poise: number;
  swing: Swing | null;
  /** Direction of the last parry, dodge or received blow. */
  dir: Dir;
  /** Time since a blow last landed on him while he was open. */
  struck: number;
  /** Where the current lunge, dodge or knock-back started and ends. */
  from: Pos;
  to: Pos;
}

export type Intent =
  | { type: 'swipe'; dir: Dir }
  | { type: 'dodge'; side: -1 | 1 }
  | { type: 'super' }
  | { type: 'tap' };

export type FinisherKind = 'centre' | 'left' | 'right';
/** What finally opened the enemy up. */
export type Opening = 'parry' | 'dodge' | 'block' | 'lock' | 'super' | 'spell';

export type DuelEvent =
  | { type: 'windup'; who: Fighter['id']; swing: Swing }
  | { type: 'strike'; who: Fighter['id']; swing: Swing }
  | { type: 'hit'; who: Fighter['id']; swing: Swing; damage: number; heavy: boolean; combo: number; scratch: boolean }
  | { type: 'blocked'; who: Fighter['id']; swing: Swing; damage: number; cost: number }
  | { type: 'guardBreak' }
  | { type: 'parried'; who: Fighter['id']; swing: Swing }
  | { type: 'parryMiss' }
  | { type: 'dodge'; side: -1 | 1 }
  | { type: 'dodged'; swing: Swing }
  | { type: 'dodgeFail' }
  | { type: 'open'; by: Opening }
  | { type: 'closed' }
  | { type: 'burn'; damage: number }
  | { type: 'rouse' }
  | { type: 'plateLoose'; slot: PlateSlot }
  | { type: 'plateOff'; slot: PlateSlot }
  | { type: 'super' }
  | { type: 'draw' }
  | { type: 'drawEnd'; cast: boolean }
  | { type: 'spell'; damage: number }
  | { type: 'clash' }
  | { type: 'clashTap' }
  | { type: 'clashEnd'; won: boolean }
  | { type: 'finisher'; loser: Fighter['id']; kind: FinisherKind }
  | { type: 'over'; winner: Fighter['id'] };

/** What the last enemy blow and the player's answer looked like. Shown in the debug panel. */
export interface Judgement { text: string; offset: number | null }
