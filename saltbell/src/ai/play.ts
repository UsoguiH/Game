import { Bot, type BotSkill } from '../combat/bot';
import { Duel } from '../combat/duel';
import { opposite, rng } from '../combat/math';
import { DOWN, LEFT, RIGHT, UP } from '../combat/types';
import { defaults, type Tuning } from '../tuning';
import { Warden } from './warden';

const STEP = 1000 / 60;
/** People who are not trying to read him. None of these may be a way to win. */
export type Trick = 'mash' | 'one cut' | 'turtle' | 'statue' | 'step only';
export type Player = BotSkill | Trick;

/** One whole duel without a picture. Used by the tests. */
export function play(who: Player, seed: number, easy = false, tune: Tuning = structuredClone(defaults)) {
  const r = rng(seed), w = new Warden(r), d = new Duel(tune, w, r), bot = typeof who === 'string' ? null : new Bot(who, r);
  d.easy = easy;
  const n: Record<string, number> = {}, attacks: Record<string, number> = {}, phases = [0, 0, 0];
  let t = 0, strings = 0, busy = false, wait = 0;
  for (; t < 400000 && d.phase !== 'over'; t += STEP) {
    wait -= STEP;
    if (bot) bot.tick(d, STEP);
    else if (who === 'mash') { if (r() < 0.12) d.input({ type: 'swipe', dir: [LEFT, RIGHT, UP, DOWN][Math.floor(r() * 4)] }); }
    else if (who === 'one cut') { if (r() < 0.12) d.input({ type: 'swipe', dir: LEFT }); }
    else if (who === 'turtle') {
      // Hides behind the guard and only cuts when he is plainly open.
      const open = (d.enemy.state === 'recover' && d.enemy.t > 60) || d.enemy.state === 'stagger';
      d.braceHeld = !open;
      if (open && wait <= 0) { d.input({ type: 'swipe', dir: [LEFT, UP, RIGHT][Math.floor(r() * 3)] }); wait = 340; }
    } else if (who === 'step only' && d.timeToContact(d.enemy) < 170 && wait <= 0 && d.enemy.swing?.kind !== 'feint') { d.input({ type: 'step', side: r() < 0.5 ? -1 : 1 }); wait = 300; }
    if (!bot && d.player.state === 'clash') d.hold = who === 'mash' ? { x: r() - 0.5, y: r() - 0.5 } : opposite(d.clash.push);
    d.tick(STEP);
    phases[w.phase - 1] += STEP / 1000;
    const now = d.enemy.state === 'windup' || d.enemy.state === 'strike';
    if (now && !busy) { strings++; attacks[w.last] = (attacks[w.last] ?? 0) + 1; }
    busy = now;
    for (const e of d.drain()) { const k = 'who' in e ? `${e.type}:${e.who}` : e.type; n[k] = (n[k] ?? 0) + 1; }
  }
  return { won: d.winner === 'player', over: d.phase === 'over', secs: t / 1000, hp: d.player.health, left: d.enemy.health / d.enemy.maxHealth, n, attacks, strings, phases };
}

export function table(who: Player, duels = 200, easy = false, tune?: Tuning) {
  const all = Array.from({ length: duels }, (_, i) => play(who, i + 1, easy, tune)), avg = (f: (x: (typeof all)[0]) => number) => +(all.reduce((s, x) => s + f(x), 0) / all.length).toFixed(2);
  const secs = all.map((x) => x.secs).sort((a, b) => a - b), q = (k: number) => Math.round(secs[Math.floor(k * (duels - 1))]);
  return {
    win: avg((x) => +x.won), p10: q(0.1), median: q(0.5), p90: q(0.9), hp: avg((x) => x.hp), left: avg((x) => x.left), parries: avg((x) => x.n['parried:player'] ?? 0), hits: avg((x) => x.n['hit:player'] ?? 0),
    staggers: avg((x) => x.n['stagger:enemy'] ?? 0), clashes: avg((x) => x.n.clash ?? 0), rings: avg((x) => x.n.ring ?? 0), plates: avg((x) => x.n.plateOff ?? 0), slips: avg((x) => x.n['step:enemy'] ?? 0),
    phase1: avg((x) => x.phases[0]), phase2: avg((x) => x.phases[1]), phase3: avg((x) => x.phases[2]),
  };
}

export const SKILL = {
  good: { jitter: 38, read: 0.95, step: 0.2, reaction: 120, rhythm: 0.15 },
  fair: { jitter: 65, read: 0.85, step: 0.25, reaction: 200, rhythm: 0.35 },
  /** Learns the lesson of this fight: steps nearly everything. */
  stepper: { jitter: 45, read: 0.9, step: 0.8, reaction: 170, rhythm: 0.25 },
  /** First evening: slow, and hides behind the guard half the time. */
  new: { jitter: 95, read: 0.7, step: 0.2, brace: 0.3, reaction: 300, rhythm: 0.55 },
} satisfies Record<string, BotSkill>;
