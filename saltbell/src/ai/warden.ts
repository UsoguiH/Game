import type { Brain, Duel } from '../combat/duel';
import { angleBetween, clamp } from '../combat/math';
import { DOWN, LEFT, RIGHT, UP } from '../combat/types';
import type { Blow, Dir } from '../combat/types';

interface Attack {
  id: string;
  /** Base chance, before habits and phase. */
  weight: number;
  /** Only below this share of health. */
  below?: number;
  blows: Blow[];
}

const b = (kind: Blow['kind'], path: Dir): Blow => ({ kind, path });

/** Practice opponent for the grey-box: one of each lesson the real wardens will teach. */
export const attacks: Attack[] = [
  { id: 'sweep right', weight: 3, blows: [b('light', RIGHT)] },
  { id: 'sweep left', weight: 3, blows: [b('light', LEFT)] },
  { id: 'rising cut', weight: 2, blows: [b('light', UP)] },
  { id: 'overhead', weight: 2.5, blows: [b('heavy', DOWN)] },
  { id: 'great sweep', weight: 1.5, blows: [b('heavy', LEFT)] },
  { id: 'there and back', weight: 2, blows: [b('light', RIGHT), b('light', LEFT)] },
  { id: 'feint, overhead', weight: 1.2, blows: [b('feint', RIGHT), b('light', DOWN)] },
  { id: 'feint, sweep', weight: 1.2, blows: [b('feint', DOWN), b('light', LEFT)] },
  { id: 'three tides', weight: 2.4, below: 0.6, blows: [b('light', LEFT), b('light', RIGHT), b('light', DOWN)] },
  { id: 'two and heavy', weight: 2, below: 0.4, blows: [b('light', RIGHT), b('light', LEFT), b('heavy', DOWN)] },
];

export class Warden implements Brain {
  /** Last eight player actions, newest last. */
  readonly memory: { action: string; dir?: Dir }[] = [];
  last = '';
  /** Debug switches. */
  active = true;
  only: string | null = null;

  private repeats = 0;
  private wait = 1100;
  /** Ready time since the last string, for the hard minimum gap. */
  private ready = 0;
  /** Cuts thrown at a closed guard lately. Each one makes the next easier to read. */
  private reckless = 0;
  private minGap = 0;

  constructor(private readonly random: () => number = Math.random) {}

  observe(action: string, dir?: Dir): void {
    this.memory.push({ action, dir });
    if (this.memory.length > 8) this.memory.shift();
  }

  think(duel: Duel, dt: number): Blow[] | null {
    if (!this.active) return null;
    // Only time spent ready counts, so the gap between strings is never shorter than the tuned one.
    this.wait -= dt;
    this.ready += dt;
    this.reckless = Math.max(0, this.reckless - dt / 1500);
    if (this.wait > 0 || duel.enemy.state === 'brace') return null;
    const attack = this.choose(duel);
    const T = duel.tune.enemy;
    const late = duel.enemy.health < duel.enemy.maxHealth * 0.5;
    this.minGap = T.stringGap;
    this.wait = T.stringGap + this.random() * (late ? T.gapSpreadLate : T.gapSpread);
    this.ready = 0;
    return attack.blows;
  }

  parriedCut(): void {
    this.wait = Math.max(0, this.minGap - this.ready);
  }

  private share(action: string): number {
    if (!this.memory.length) return 0;
    return this.memory.filter((m) => m.action === action).length / 8;
  }

  choose(duel: Duel): Attack {
    const forced = this.only && attacks.find((a) => a.id === this.only);
    if (forced) return forced;
    const health = duel.enemy.health / duel.enemy.maxHealth;
    const gap = Math.hypot(duel.player.pos.x - duel.enemy.pos.x, duel.player.pos.z - duel.enemy.pos.z);
    const open = duel.player.state === 'stagger';
    let total = 0;
    const weights = attacks.map((a) => {
      let w = a.weight;
      const has = (k: Blow['kind']) => a.blows.some((x) => x.kind === k);
      if (a.below !== undefined && health > a.below) w = 0;
      if (a.id === this.last && this.repeats >= 2) w = 0;
      // Someone who parries everything meets feints; someone who braces meets long strings;
      // someone who steps meets the second blow.
      if (has('feint')) w *= 0.5 + this.share('parry') * 4;
      if (a.blows.length > 1 && !has('feint')) w *= 1 + this.share('brace') * 2 + this.share('step') * 2;
      if (has('heavy')) w *= open ? 6 : gap > 2.9 ? 1.6 : 1;
      if (open && has('feint')) w = 0;
      total += w;
      return w;
    });
    let r = this.random() * total;
    let pick = attacks[0];
    for (let i = 0; i < attacks.length; i++) {
      if (weights[i] <= 0) continue;
      pick = attacks[i];
      r -= weights[i];
      if (r <= 0) break;
    }
    this.repeats = pick.id === this.last ? this.repeats + 1 : 1;
    this.last = pick.id;
    return pick;
  }

  answerCut(duel: Duel, dir: Dir): 'parry' | 'brace' | 'none' {
    if (!this.active) return 'none';
    const T = duel.tune.enemy;
    let repeats = 0;
    for (let i = this.memory.length - 1; i >= 0; i--) {
      const m = this.memory[i];
      if (m.action !== 'cut') continue;
      if (!m.dir || angleBetween(m.dir, dir) > 45) break;
      repeats++;
    }
    const chance = clamp(T.parryBase + T.parryPerRepeat * repeats + T.parryPerCut * this.reckless, 0, T.parryMax);
    this.reckless++;
    return this.random() < chance ? 'parry' : 'brace';
  }
}
