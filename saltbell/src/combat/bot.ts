import type { Duel } from './duel';
import { opposite } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type { Dir } from './types';

export interface BotSkill {
  /** Spread of the parry timing, in ms. */
  jitter: number;
  /** Chance to read the direction correctly. */
  read: number;
  /** Chance to answer with a dodge instead of a parry. */
  dodge: number;
  /** Chance to answer with the guard instead, while it lasts. */
  brace?: number;
  /** Chance to answer a follow-up by rhythm instead of by eye, and so be early when it hangs. */
  rhythm?: number;
  /** Delay before punishing an opening. */
  reaction: number;
  /** Milliseconds between cuts in an opening. */
  pace?: number;
  /** Taps a second when the blades are crossed. */
  taps?: number;
  /** Knows the combinations. */
  combos?: boolean;
}

const TOLL = [LEFT, RIGHT, UP, DOWN], ANY = [LEFT, RIGHT, UP, DOWN];

/** A stand-in for a person. Tests use it for pacing, the debug panel to watch a duel. */
export class Bot {
  private seen: object | null = null;
  private at = 0;
  private plan: 'parry' | 'dodge' | 'brace' = 'parry';
  private dir: Dir = UP;
  private openFor = 0;
  private cuts = 0;
  private next = 0;
  private tap = 0;
  private ready = 0;

  constructor(readonly skill: BotSkill, readonly random: () => number = Math.random) {}

  private gauss(): number {
    return (this.random() + this.random() + this.random() - 1.5) * 2;
  }

  tick(duel: Duel, dt: number): void {
    if (duel.phase !== 'fight') return;
    const { player: p, enemy: e } = duel, k = this.skill;
    if (p.state === 'clash') {
      this.tap -= dt;
      if (this.tap <= 0 && p.t > 350) { this.tap = (1000 / (k.taps ?? 6)) * (0.8 + this.random() * 0.4); duel.input({ type: 'tap' }); }
      return;
    }
    if (duel.drawing) { this.ready += dt; if (this.ready > 700) duel.endDraw(true); return; }
    this.ready = 0;
    const s = e.swing;
    if (s && !s.resolved && e.state === 'windup' && this.seen !== s) {
      this.seen = s;
      const r = this.random(), b = duel.guard > 0 ? k.brace ?? 0 : 0;
      this.plan = r < b ? 'brace' : r < b + k.dodge ? 'dodge' : 'parry';
      // A person learns the rhythm, aims for the middle of the window and misses by a bit.
      const aim = this.plan === 'dodge' ? 220 : duel.parryWindow * 0.5, T = duel.tune.enemy;
      const usual = s.kind === 'heavy' ? T.heavyWindup : T.followWindup;
      const hung = s.kind !== 'feint' && s.kind !== 'lock' && s.windup > usual && s.windup !== T.lightWindup ? s.windup - usual : 0;
      this.at = aim + this.gauss() * k.jitter + (hung && this.random() < (k.rhythm ?? 0) ? hung : 0);
      const right = this.random() < k.read;
      this.dir = this.plan === 'dodge' ? (right ? (s.path.x > 0 ? RIGHT : LEFT) : this.random() < 0.5 ? LEFT : RIGHT) : right ? opposite(s.path) : ANY[Math.floor(this.random() * 4)];
    }
    // The guard goes up early and comes down once the string is over.
    duel.braceHeld = this.plan === 'brace' && Boolean(s) && !s!.resolved;
    if (this.plan !== 'brace' && s && !s.resolved && this.seen === s && s.kind !== 'feint' && duel.timeToContact(e) <= this.at) {
      this.at = -Infinity;
      if (this.plan === 'dodge') duel.input({ type: 'dodge', side: this.dir.x < 0 ? -1 : 1 });
      else duel.input({ type: 'swipe', dir: this.dir });
    }
    this.next -= dt;
    const open = e.state === 'stagger';
    this.openFor = open ? this.openFor + dt : 0;
    if (!open) this.cuts = 0;
    if (duel.meter >= 1 && e.state === 'idle') duel.input({ type: 'super' });
    else if (open && this.openFor > k.reaction && e.dur - e.t > 250) {
      if (duel.magic >= 1 && this.cuts > 3 && e.dur - e.t < 900) duel.startDraw();
      else if (this.next <= 0) { this.next = k.pace ?? 360; duel.input({ type: 'swipe', dir: k.combos ? TOLL[this.cuts++ % 4] : ANY[Math.floor(this.random() * 4)] }); }
    }
  }
}
