import type { Duel } from './duel';
import { opposite } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type { Dir } from './types';

export interface BotSkill {
  /** Spread of the parry timing, in ms. */
  jitter: number;
  /** Chance to read the direction correctly. */
  read: number;
  /** Chance to answer with a step instead of a parry. */
  step: number;
  /** Delay before punishing an opening. */
  reaction: number;
}

/** A stand-in for a person. Tests use it for pacing, the debug panel to watch a duel. */
export class Bot {
  private seen: object | null = null;
  private at = 0;
  private plan: 'parry' | 'step' = 'parry';
  private dir: Dir = UP;
  private openFor = 0;
  private cuts = 0;

  constructor(readonly skill: BotSkill, readonly random: () => number = Math.random) {}

  private gauss(): number {
    return (this.random() + this.random() + this.random() - 1.5) * 2;
  }

  tick(duel: Duel, dt: number): void {
    if (duel.phase !== 'fight') return;
    const { player: p, enemy: e } = duel;
    if (p.state === 'clash') {
      duel.hold = p.t > 250 && this.random() < 0.97 ? opposite(duel.clash.push) : { x: 0, y: 0 };
      return;
    }
    const s = e.swing;
    if (s && !s.resolved && e.state === 'windup' && this.seen !== s) {
      this.seen = s;
      this.plan = this.random() < this.skill.step ? 'step' : 'parry';
      // A person learns the rhythm, aims for the middle of the window and misses by a bit.
      const aim = this.plan === 'step' ? 170 : duel.parryWindow * 0.5;
      this.at = aim + this.gauss() * this.skill.jitter;
      this.dir = this.random() < this.skill.read ? opposite(s.path) : [LEFT, RIGHT, UP, DOWN][Math.floor(this.random() * 4)];
    }
    if (s && !s.resolved && this.seen === s && s.kind !== 'feint' && duel.timeToContact(e) <= this.at) {
      this.at = -Infinity;
      if (this.plan === 'step') duel.input({ type: 'step', side: this.random() < 0.5 ? -1 : 1 });
      else duel.input({ type: 'swipe', dir: this.dir });
    }
    const open = e.state === 'stagger' || e.state === 'recover';
    this.openFor = open ? this.openFor + dt : 0;
    if (duel.notes >= 4 && e.state === 'idle') duel.input({ type: 'ring' });
    else if (this.openFor > this.skill.reaction && (p.state === 'idle' || p.state === 'recover')) {
      const left = e.dur - e.t;
      if (e.state === 'stagger' || left > 160) {
        if (duel.plates.some((x) => !x.gone && x.integrity <= 0)) {
          if (left > 330) duel.input({ type: 'hook' });
        } else duel.input({ type: 'swipe', dir: [LEFT, RIGHT, UP, DOWN][this.cuts++ % 4] });
      }
    }
  }
}
