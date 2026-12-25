import type { Duel } from '../combat/duel';
import { clamp } from '../combat/math';
import type { Fighter, Swing } from '../combat/types';

export interface ClipMarks { length: number; loop: boolean; strike?: number; contact?: number; end?: number }
export interface Part { name: string; share: number }
/** What a fighter should be playing now. `time` is set while the fight owns the clock; undefined lets the clip run on. */
export interface Cue { key: string; parts: Part[]; time?: number; fade: number }

/** A direction seen by its owner. The two fighters face each other, so the enemy's right is the player's left. */
export function side(x: number, y: number, own: number): 'left' | 'right' | 'up' | 'down' {
  return Math.abs(x) >= Math.abs(y) ? (x * own < 0 ? 'left' : 'right') : y < 0 ? 'down' : 'up';
}

/** Chooses clips from the fight. Pure, so it can be tested without a picture. */
export class Cues {
  private last: Swing | null = null;
  private lastT = 0;
  private lastState = '';
  private count = 0;
  private hits = 0;
  private struck = 0;

  constructor(private readonly who: 'ivara' | 'warden', private readonly clips: Record<string, ClipMarks>) {}

  /** `t`: milliseconds in the current state. `playing`: seconds into the clip that is on now, and its name. */
  read(duel: Duel, f: Fighter, t: number, playing: { name: string; time: number } | null): Cue {
    const own = f.id === 'player' ? 1 : -1, w = this.who, state = `${f.state}:${f.why}`;
    if (f.swing && f.swing !== this.last) { this.last = f.swing; this.count++; }
    else if (state !== this.lastState || t < this.lastT - 1) this.count++;
    this.lastState = state;
    this.lastT = t;
    const one = (name: string, fade: number, time?: number, key = `${name}#${this.count}`): Cue => ({ key, parts: [{ name: `${w}_${name}`, share: 1 }], time, fade });
    const guard = (fade: number): Cue => {
      // The enemy sags as his balance goes, the player as his blood does.
      const weak = f.id === 'enemy' ? clamp(1.1 - (f.poise / duel.tune.poise.max) * 1.1, 0, 1) : clamp(0.9 - (f.health / f.maxHealth) * 1.5, 0, 0.8);
      return { key: 'guard', parts: [{ name: `${w}_guard`, share: 1 - weak }, { name: `${w}_weak`, share: weak }], fade };
    };
    /** Lets the clip on now finish before the guard comes back. */
    const settle = (fade: number): Cue => {
      const m = playing && this.clips[playing.name];
      return m && !m.loop && playing.time < m.length - 0.08 && !/_(stagger|fall|finish)/.test(playing.name) ? { key: 'same', parts: [], fade } : guard(fade);
    };
    const s = this.last;

    switch (f.state) {
      case 'windup':
      case 'strike': {
        const sw = f.swing ?? s;
        if (!sw) return guard(120);
        const name = this.swing(sw, own), m = this.clips[`${w}_${name}`], strike = m.strike!, contact = m.contact!;
        const time = f.state === 'windup' ? (sw.kind === 'super' ? 1 - (1 - clamp(t / sw.windup, 0, 1)) ** 2 : clamp(t / sw.windup, 0, 1)) * strike
          : t < sw.contact ? strike + (t / sw.contact) * (contact - strike) : contact + (t - sw.contact) / 1000;
        return one(name, 80, time, `swing#${this.count}`);
      }
      case 'recover':
        // Nothing is on just after a cut in the picture, such as the one that ends a lost lock.
        if (f.why === 'swing' || f.why === 'held' || f.why === 'whiff') return playing ? { key: 'same', parts: [], fade: 80 } : guard(80);
        if (f.why === 'rouse') return one('rouse', 120);
        if (f.why === 'parry' || f.why === 'dodge') return settle(140);
        if (f.why === 'hit' || f.why === 'clash') return one(`hit_${side(f.dir.x, f.dir.y, own)}`, 80);
        return one(`recoil_${s ? side(s.path.x, s.path.y, own) : 'down'}`, 80);
      case 'brace': return one('brace', 80, undefined, 'brace');
      case 'parry': return one(`parry_${side(f.dir.x, f.dir.y, own)}`, 80);
      case 'dodge': return one(`${w === 'ivara' ? 'dodge' : 'step'}_${f.dir.x * own < 0 ? 'left' : 'right'}`, 70);
      case 'stagger':
        // Every cut that lands on an open man throws him the way it was going.
        if (f.struck < this.struck) this.hits++;
        this.struck = f.struck;
        if (f.struck < 300) return one(`hit_${side(f.dir.x, f.dir.y, own)}`, 55, undefined, `struck#${this.hits}`);
        return one('stagger', 90, clamp(t / f.dur, 0, 1) * (this.clips[`${w}_stagger`].length - 0.01));
      case 'clash': {
        const v = clamp(duel.clash.value * own, -1, 1);
        return { key: 'clash', parts: [{ name: `${w}_clash`, share: 1 - Math.abs(v) }, { name: `${w}_clash_drive`, share: Math.max(0, v) }, { name: `${w}_clash_yield`, share: Math.max(0, -v) }], fade: 100 };
      }
      case 'finisher':
        return duel.winner === f.id ? one(`finish_${duel.finisher}`, 100, t / 1000) : one('fall', 120, Math.max(0, t / 1000 - 0.3));
      default: return settle(150);
    }
  }

  private swing(sw: Swing, own: number): string {
    if (sw.kind === 'super') return 'ring';
    if (sw.kind === 'cast') return 'cast';
    if (sw.kind === 'huge') return 'leap';
    return `${sw.kind === 'heavy' || sw.kind === 'lock' ? 'heavy' : 'cut'}_${side(sw.path.x, sw.path.y, own)}`;
  }
}
