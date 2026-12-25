import { Bot, type BotSkill } from '../combat/bot';
import { Duel } from '../combat/duel';
import { rng } from '../combat/math';
import { DOWN, LEFT, RIGHT, UP } from '../combat/types';
import { defaults, type Tuning } from '../tuning';
import { Warden } from './warden';

const STEP = 1000 / 60;
/** People who are not trying to read him. None of these may be a way to win. */
export type Trick = 'mash' | 'one cut' | 'turtle' | 'statue' | 'roll';
export type Player = BotSkill | Trick;
const ANY = [LEFT, RIGHT, UP, DOWN];

/** One whole duel without a picture. Used by the tests. */
export function play(who: Player, seed: number, easy = false, tune: Tuning = structuredClone(defaults)) {
  const r = rng(seed), w = new Warden(r), d = new Duel(tune, w, r), bot = typeof who === 'string' ? null : new Bot(who, r);
  d.easy = easy;
  const n: Record<string, number> = {}, attacks: Record<string, number> = {}, phases = [0, 0, 0];
  let t = 0, strings = 0, busy = false, wait = 0;
  for (; t < 400000 && d.phase !== 'over'; t += STEP) {
    wait -= STEP;
    if (bot) bot.tick(d, STEP);
    else {
      const now = wait <= 0, open = d.enemy.state === 'stagger';
      if (who === 'mash' && r() < 0.12) d.input(r() < 0.1 ? { type: 'dodge', side: r() < 0.5 ? -1 : 1 } : { type: 'swipe', dir: ANY[Math.floor(r() * 4)] });
      else if (who === 'one cut' && r() < 0.12) d.input({ type: 'swipe', dir: LEFT });
      else if (who === 'turtle') { d.braceHeld = !open; if (open && now) { d.input({ type: 'swipe', dir: ANY[Math.floor(r() * 4)] }); wait = 340; } }
      // Throws himself to one side over and over, never looking.
      else if (who === 'roll' && now) { d.input(open ? { type: 'swipe', dir: ANY[Math.floor(r() * 4)] } : { type: 'dodge', side: r() < 0.5 ? -1 : 1 }); wait = open ? 340 : 650; }
      if (who !== 'statue' && d.player.state === 'clash' && now) { d.input({ type: 'tap' }); wait = 170; }
    }
    d.tick(STEP);
    phases[w.phase - 1] += STEP / 1000;
    const now = d.enemy.state === 'windup' || d.enemy.state === 'strike' || (d.enemy.why === 'parried' && d.string.length > 0);
    if (now && !busy) { strings++; attacks[w.last] = (attacks[w.last] ?? 0) + 1; }
    busy = now;
    for (const e of d.drain()) { const k = 'who' in e ? `${e.type}:${e.who}` : e.type; n[k] = (n[k] ?? 0) + 1; }
  }
  return { won: d.winner === 'player', over: d.phase === 'over', secs: t / 1000, hp: d.player.health / d.player.maxHealth, left: d.enemy.health / d.enemy.maxHealth, n, attacks, strings, phases };
}

export function table(who: Player, duels = 200, easy = false, tune?: Tuning) {
  const all = Array.from({ length: duels }, (_, i) => play(who, i + 1, easy, tune)), avg = (f: (x: (typeof all)[0]) => number) => +(all.reduce((s, x) => s + f(x), 0) / all.length).toFixed(2);
  const secs = all.map((x) => x.secs).sort((a, b) => a - b), q = (k: number) => Math.round(secs[Math.floor(k * (duels - 1))]);
  return {
    win: avg((x) => +x.won), p10: q(0.1), median: q(0.5), p90: q(0.9), hp: avg((x) => x.hp), left: avg((x) => x.left), parries: avg((x) => x.n['parried:player'] ?? 0), hits: avg((x) => x.n['hit:player'] ?? 0),
    opens: avg((x) => x.n.open ?? 0), clashes: avg((x) => x.n.clash ?? 0), supers: avg((x) => x.n.super ?? 0), spells: avg((x) => x.n.spell ?? 0), plates: avg((x) => x.n.plateOff ?? 0), dodges: avg((x) => x.n.dodged ?? 0), blocks: avg((x) => x.n['blocked:player'] ?? 0),
    phase1: avg((x) => x.phases[0]), phase2: avg((x) => x.phases[1]), phase3: avg((x) => x.phases[2]),
  };
}

export const SKILL = {
  good: { jitter: 38, read: 0.96, dodge: 0.2, reaction: 160, rhythm: 0.15, combos: true, taps: 7 },
  fair: { jitter: 72, read: 0.88, dodge: 0.25, reaction: 260, rhythm: 0.35, pace: 400, taps: 6 },
  /** Goes under nearly everything instead of meeting it. */
  dodger: { jitter: 60, read: 0.93, dodge: 0.85, reaction: 200, rhythm: 0.25, combos: true, taps: 6.5 },
  /** First evening: slow, and hides behind the guard half the time. */
  new: { jitter: 105, read: 0.75, dodge: 0.25, brace: 0.3, reaction: 420, rhythm: 0.55, pace: 480, taps: 5 },
} satisfies Record<string, BotSkill>;
