import type { Answer, Brain, Duel, Place } from '../combat/duel';
import { angleBetween, clamp } from '../combat/math';
import type { Blow, Dir } from '../combat/types';
import { netwarden } from './netwarden';

export interface Attack {
  id: string;
  /** Base chance, before distance, habits and phase. */
  weight: number;
  /** First phase it appears in. */
  phase?: number;
  /** Where it is at home. Elsewhere it is rare. */
  range?: 'far' | 'near';
  blows: Blow[];
}

/** What makes one enemy different from another. The numbers behind it are in tuning.ts. */
export interface Profile { name: string; opening: string[]; attacks: Attack[] }

/** What the player keeps doing, each as a share of the last eight actions. */
export interface Habits { parry: number; early: number; step: number; brace: number; cut: number }

const has = (a: Attack, k: Blow['kind']) => a.blows.some((b) => b.kind === k);
const between = (a: number, b: number, k: number) => a + (b - a) * k;

/**
 * How a warden fights. It decides four things: where to stand, when to attack, with what, and how to answer a cut.
 * It sees only what a person across from you would: distance, what you have been doing, and how the fight is going.
 */
export class Warden implements Brain {
  /** Last eight player actions, newest last. */
  readonly memory: { action: string; dir?: Dir }[] = [];
  last = '';
  phase = 1;
  /** Debug switches. */
  active = true;
  only: string | null = null;

  private strings = 0;
  private repeats = 0;
  private wait = 1300;
  /** Ready time since the last string, for the hard minimum gap. */
  private ready = 0;
  private minGap = 0;
  /** Cuts thrown at a closed guard lately. Each one makes the next easier to read. */
  private reckless = 0;
  private readonly stand: Place = { gap: 3.1, x: 0 };
  private standFor = 0;

  constructor(private readonly random: () => number = Math.random, readonly profile: Profile = netwarden) {}

  observe(action: string, dir?: Dir): void {
    this.memory.push({ action, dir });
    if (this.memory.length > 8) this.memory.shift();
  }

  get habits(): Habits {
    const share = (k: string) => this.memory.reduce((n, m) => n + (m.action === k ? 1 : 0), 0) / 8;
    return { parry: share('parry'), early: share('early'), step: share('step'), brace: share('brace'), cut: share('cut') };
  }

  // ---------------------------------------------------------------- when

  think(duel: Duel, dt: number): Blow[] | 'rouse' | null {
    if (!this.active) return null;
    const W = duel.tune.warden, health = duel.enemy.health / duel.enemy.maxHealth;
    // Only time spent ready counts, so the gap between strings is never shorter than the tuned one.
    this.wait -= dt;
    this.ready += dt;
    this.reckless = Math.max(0, this.reckless - dt / 1500);
    const phase = health <= W.phase3 ? 3 : health <= W.phase2 ? 2 : 1;
    if (phase > this.phase) {
      this.phase = phase;
      this.standFor = 0;
      this.wait = Math.max(this.wait, W.afterRouse);
      return 'rouse';
    }
    if (this.wait > 0 || duel.enemy.state === 'brace') return null;
    const attack = this.choose(duel);
    const spread = [W.spread1, W.spread2, W.spread3][this.phase - 1];
    this.minGap = duel.tune.enemy.stringGap;
    this.wait = this.minGap + this.random() * spread;
    this.ready = 0;
    this.strings++;
    this.standFor = 0;
    return attack.blows;
  }

  parriedCut(): void {
    this.wait = Math.max(0, this.minGap - this.ready);
  }

  /** Coming round from a stagger, he needs a moment before he can attack. */
  recovered(): void {
    this.wait = Math.max(this.wait, 450);
    this.reckless = 0;
  }

  // ---------------------------------------------------------------- where

  place(duel: Duel, dt: number): Place | null {
    if (!this.active) return null;
    this.standFor -= dt;
    if (this.standFor <= 0) {
      const W = duel.tune.warden, r = this.random();
      this.standFor = 1300 + this.random() * 1500;
      // Far and patient at first, then moving in and out, then pressing.
      const [a, b] = this.phase === 1 ? [between(W.near, W.far, 0.55), W.far] : this.phase === 2 ? [W.near, W.far] : [W.near, between(W.near, W.far, 0.6)];
      this.stand.gap = between(a, b, r);
      // Four notes mean the Ring is coming, and a loose plate the hook. He would rather not be close for either.
      if (duel.notes >= 4 || duel.plates.some((p) => !p.gone && p.integrity <= 0)) this.stand.gap = between(this.stand.gap, W.far, 0.7);
      // Somebody who only waits is walked down.
      if (this.strings > 3 && this.memory.length < 2) this.stand.gap = W.near;
      this.stand.x = (this.random() * 2 - 1) * W.circle;
    }
    return this.stand;
  }

  // ---------------------------------------------------------------- with what

  choose(duel: Duel): Attack {
    const { attacks, opening } = this.profile;
    const forced = this.only && attacks.find((a) => a.id === this.only);
    const taught = this.phase === 1 && this.strings < opening.length && duel.player.state !== 'stagger' ? attacks.find((a) => a.id === opening[this.strings]) : undefined;
    return this.take(forced || taught || this.draw(duel));
  }

  private take(a: Attack): Attack {
    this.repeats = a.id === this.last ? this.repeats + 1 : 1;
    this.last = a.id;
    return a;
  }

  /** Chance of each attack right now. Zero means he will not. */
  weigh(duel: Duel, a: Attack): number {
    if ((a.phase ?? 1) > this.phase || (a.id === this.last && this.repeats >= 2)) return 0;
    const W = duel.tune.warden, h = this.habits, open = duel.player.state === 'stagger';
    const gap = Math.hypot(duel.player.pos.x - duel.enemy.pos.x, duel.player.pos.z - duel.enemy.pos.z), far = clamp((gap - W.near) / (W.far - W.near), 0, 1);
    const long = a.blows.length > 1 && !has(a, 'feint'), late = a.blows.some((b) => b.late);
    let w = a.weight;
    if (a.range === 'far') w *= between(0.3, 1.5, far);
    if (a.range === 'near') w *= between(1.5, 0.3, far);
    // Somebody who parries everything is lied to, and one who swipes early is made to wait.
    if (has(a, 'feint')) w *= 0.45 + h.parry * 2.6 + h.early * 3;
    if (late) w *= 0.7 + h.parry * 1.2 + h.early * 4;
    // Somebody who steps has to do it twice, and somebody who hides behind a guard loses his footing to long strings.
    if (long) w *= 1 + h.step * 1.8 + h.brace * 2.6;
    if (a.blows.length === 1 && has(a, 'heavy')) w *= 1 - h.brace * 0.5;
    // The heavy blows are for breaking a fresh opponent. Before the last phase he does not waste them on one who is already sinking.
    if (has(a, 'heavy') && this.phase < 3 && duel.player.health < duel.player.maxHealth * 0.45) w *= W.mercy;
    // New tricks are shown off soon after he learns them.
    if (a.phase === this.phase) w *= 1.35;
    // A staggered player gets the slow heavy blow, never a lie.
    if (open) w *= has(a, 'feint') || long ? 0 : has(a, 'heavy') ? 6 : 1;
    return w;
  }

  private draw(duel: Duel): Attack {
    const all = this.profile.attacks, weights = all.map((a) => this.weigh(duel, a));
    let r = this.random() * weights.reduce((s, w) => s + w, 0), pick = all[0];
    for (let i = 0; i < all.length; i++) {
      if (weights[i] <= 0) continue;
      pick = all[i];
      r -= weights[i];
      if (r <= 0) break;
    }
    return pick;
  }

  // ---------------------------------------------------------------- answering a cut

  answerCut(duel: Duel, dir: Dir): Answer {
    if (!this.active) return 'none';
    const W = duel.tune.warden;
    let repeats = 0;
    for (let i = this.memory.length - 1; i >= 0; i--) {
      const m = this.memory[i];
      if (m.action !== 'cut') continue;
      if (!m.dir || angleBetween(m.dir, dir) > 45) break;
      repeats++;
    }
    // He watches the side that has lost its plate.
    const bare = duel.plates.some((p) => p.gone && p.slot === duel.slotFor(dir));
    const parry = clamp(W.parryBase + W.parryPerRepeat * repeats + W.parryPerCut * this.reckless + (bare ? W.parryBare : 0), 0, W.parryMax);
    this.reckless++;
    const r = this.random();
    if (r < parry) return 'parry';
    // The later in the fight, the less he is willing to stand there and take it on the pole.
    return r < parry + (1 - parry) * W.slip * (this.phase - 1) ? 'step' : 'brace';
  }
}
