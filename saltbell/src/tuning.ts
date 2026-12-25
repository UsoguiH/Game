/**
 * Every combat number lives here. Times are milliseconds, distances are metres.
 * The debug panel edits this object live, so read values at the moment of use.
 */
export const defaults = {
  parry: {
    window: 130,
    windowEasy: 200,
    /** Largest angle between the swipe and the exact opposite of the blade path. */
    angle: 45,
    /** An opposing swipe this close to contact is read as a parry, not a cut. */
    intent: 350,
    whiffRecover: 240,
    successRecover: 70,
  },
  step: { window: 250, side: 1.05, back: 0.6, duration: 230, recover: 90, clearSide: 0.5, clearBack: 0.4 },
  brace: { raise: 60 },
  footing: {
    max: 100, parry: 25, brace: 12, hit: 15, clash: 30, hook: 10,
    stagger: 2200, regen: 8, regenDelay: 1400, afterStagger: 100,
  },
  player: {
    health: 100,
    cutWindup: 80, cutContact: 70, cutRecover: 250, cutChain: 110, blockedRecover: 330, parriedRecover: 520,
    cutDamage: 5, glance: 0.4, reach: 2.15, contactDistance: 1.6, hitRecover: 300, heavyHitRecover: 430,
    hookWindup: 210, hookContact: 90, hookRecover: 320,
    ringWindup: 200, ringContact: 60, ringRecover: 260,
  },
  combo: { maxCuts: 5, alternate: 0.1, enemyMaxHits: 2 },
  plates: { integrity: 5, exposed: 0.35 },
  enemy: {
    health: 500,
    lightWindup: 550, followWindup: 430, heavyWindup: 850, feintWindup: 400, afterFeintWindup: 480,
    lightContact: 100, heavyContact: 130,
    lightRecover: 460, heavyRecover: 760, whiffExtra: 260, parriedRecover: 680,
    lightDamage: 12, heavyDamage: 24,
    /** The enemy stops tracking the player this long before contact. */
    trackLock: 200,
    contactDistance: 1.8,
    stringGap: 700, gapSpread: 1000, gapSpreadLate: 450,
    parryBase: 0.05, parryPerRepeat: 0.3, parryPerCut: 0.14, parryMax: 0.9,
  },
  clash: { sync: 80, duration: 1500, gain: 1.15, loss: 0.95, turnAt: 720, turnChance: 0.5, distance: 1.45 },
  freeze: { light: 50, heavy: 90, parry: 120 },
  finisher: { slow: 0.3, slowTime: 800, length: 2600 },
  input: { buffer: 150 },
  move: { distance: 2.7, playerWalk: 1.5, enemyWalk: 1.7, minGap: 1.25, arena: 6 },
  game: { speed: 1 },
};

export type Tuning = typeof defaults;

export const tuning: Tuning = structuredClone(defaults);

export function resetTuning(): void {
  for (const group of Object.keys(defaults) as (keyof Tuning)[]) Object.assign(tuning[group], defaults[group]);
}
