/**
 * Every combat number lives here. Times are milliseconds, distances are metres.
 * The debug panel edits this object live, so read values at the moment of use.
 */
export const defaults = {
  parry: {
    window: 170,
    windowEasy: 260,
    /** Largest angle between the swipe and the exact opposite of the blade path. */
    angle: 50,
    /** An opposing swipe this close to contact is read as a parry, not a cut. */
    intent: 420,
    whiffRecover: 220,
    successRecover: 70,
  },
  /** Under the blade and out to one side. Safe from `safe` to `until`. */
  dodge: { duration: 460, safe: 50, until: 420, recover: 170, side: 0.95, back: 0.25 },
  /** The guard is worn down by every blow it stops. */
  guard: { points: 25, light: 5, heavy: 10, raise: 40, broken: 0.5 },
  /** What each answer takes from the enemy's balance. At nothing he is open. */
  poise: { max: 100, parry: 21, dodge: 18, block: 10 },
  opening: { broken: 3300, lock: 2700, super: 3600, spell: 1700 },
  player: {
    health: 1000,
    cutWindup: 80, cutContact: 70, cutRecover: 270, cutChain: 130, blockedRecover: 330,
    hugeWindup: 220, hugeContact: 100, hugeRecover: 420, hugeChain: 260,
    superWindup: 420, superContact: 60, superRecover: 300,
    castWindup: 240, castContact: 80, castRecover: 320,
    cutDamage: 21, crossDamage: 64, tollDamage: 112, scratch: 4, blocked: 2, superDamage: 90,
    /** Added to each further hit in one opening, up to `rampMost`. */
    ramp: 0.03, rampMost: 0.45,
    reach: 2.6, contactDistance: 1.6, hitRecover: 300, heavyHitRecover: 460,
  },
  burn: { time: 3600, every: 400, damage: 2 },
  super: { start: 1, dealt: 0.012, taken: 0.11, parry: 0.03, dodge: 0.025 },
  spell: { recharge: 30000, damage: 150, slow: 0.08, time: 3500 },
  plates: { integrity: 6, exposed: 0.2 },
  enemy: {
    health: 2000,
    lightWindup: 640, followWindup: 540, heavyWindup: 900, feintWindup: 420, afterFeintWindup: 520, lockWindup: 860,
    lightContact: 100, heavyContact: 130,
    lightRecover: 560, heavyRecover: 820, heldRecover: 420, parriedRecover: 640,
    /** Thrown back by a parry, before the next blow of the same string. */
    recoil: 300,
    lightDamage: 75, heavyDamage: 150,
    /** The enemy stops tracking the player this long before contact. */
    trackLock: 200,
    contactDistance: 1.8,
    stringGap: 700, rouse: 1200,
  },
  /** How the Netwarden behaves. His attack list is in ai/netwarden.ts. */
  warden: {
    /** Share of health at which each phase starts. */
    phase2: 0.7, phase3: 0.35,
    /** Before his first blow: the time his line is on the screen. */
    first: 2600,
    /** Extra random wait between strings, on top of enemy.stringGap. */
    spread1: 1100, spread2: 700, spread3: 300,
    afterRouse: 250,
    /** Each cut thrown at his guard brings his next string this much nearer. */
    answer: 450,
    /** Closest and furthest he likes to stand, and how far he drifts off the line. */
    near: 2.4, far: 3.0, circle: 0.35,
  },
  /** `apart`: two blows that happen to meet lock the blades at most this often. */
  clash: { sync: 55, apart: 16000, duration: 2800, tap: 0.15, tapEasy: 0.21, back: 0.42, enough: 0.6, distance: 1.45 },
  freeze: { cut: 34, light: 50, heavy: 90, parry: 100, huge: 110 },
  finisher: { slow: 0.3, slowTime: 800, length: 2600 },
  input: { buffer: 170 },
  move: { distance: 2.7, playerWalk: 1.9, enemyWalk: 1.6, minGap: 1.25, arena: 6 },
  game: { speed: 1 },
};

export type Tuning = typeof defaults;

export const tuning: Tuning = structuredClone(defaults);

export function resetTuning(): void {
  for (const group of Object.keys(defaults) as (keyof Tuning)[]) Object.assign(tuning[group], defaults[group]);
}
