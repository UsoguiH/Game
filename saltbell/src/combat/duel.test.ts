import { describe, expect, it } from 'vitest';
import { attacks, Warden } from '../ai/warden';
import { defaults } from '../tuning';
import { Bot, type BotSkill } from './bot';
import { Duel, type Brain } from './duel';
import { rng } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type { Blow, Dir, DuelEvent } from './types';

const STEP = 1000 / 60;
const quiet = (answer: 'parry' | 'brace' | 'none' = 'none'): Brain => ({ think: () => null, answerCut: () => answer, observe: () => {}, parriedCut: () => {} });
const make = (brain = quiet(), random = rng(1)) => new Duel(structuredClone(defaults), brain, random);
const light = (path: Dir): Blow => ({ kind: 'light', path });

/** Runs in 1 ms steps until the enemy blade is `ms` from contact. */
function until(d: Duel, ms: number) {
  for (let i = 0; i < 5000 && d.timeToContact(d.enemy) > ms; i++) d.tick(1);
}
function run(d: Duel, ms: number, step = 1): DuelEvent[] {
  const out: DuelEvent[] = [];
  for (let t = 0; t < ms; t += step) { d.tick(step); out.push(...d.drain()); }
  return out;
}
const types = (e: DuelEvent[]) => e.map((x) => x.type);

describe('parry', () => {
  it.each([[125, true], [60, true], [140, false], [300, false]])('swiping %i ms before contact -> %s', (ms, ok) => {
    const d = make();
    d.startString([light(RIGHT)]);
    until(d, ms);
    d.input({ type: 'swipe', dir: LEFT });
    const e = types(run(d, 400));
    expect(e.includes('parried')).toBe(ok);
    expect(d.player.health).toBe(ok ? 100 : 88);
    expect(d.notes).toBe(ok ? 1 : 0);
  });

  it('has a wider window on easy', () => {
    const d = make();
    d.easy = true;
    d.startString([light(RIGHT)]);
    until(d, 190);
    d.input({ type: 'swipe', dir: LEFT });
    expect(types(run(d, 400))).toContain('parried');
  });

  it.each([[44, true], [46, false]])('%i degrees off the path -> %s', (deg, ok) => {
    const d = make();
    d.startString([light(RIGHT)]);
    until(d, 60);
    const a = Math.PI - (deg * Math.PI) / 180;
    d.input({ type: 'swipe', dir: { x: Math.cos(a), y: Math.sin(a) } });
    expect(d.player.state === 'parry').toBe(ok);
  });

  it('takes 25 footing from the attacker and freezes for 120 ms', () => {
    const d = make();
    d.startString([light(DOWN)]);
    until(d, 50);
    d.input({ type: 'swipe', dir: UP });
    while (d.enemy.footing === 100) d.tick(1);
    expect(d.enemy.footing).toBe(75);
    expect(d.freeze).toBeGreaterThan(115);
  });

  it('lets a string continue, so each blow needs its own answer', () => {
    const d = make();
    d.startString([light(RIGHT), light(LEFT)]);
    for (const dir of [LEFT, RIGHT]) {
      until(d, 60);
      d.input({ type: 'swipe', dir });
      run(d, 250);
    }
    expect(d.notes).toBe(2);
    expect(d.player.health).toBe(100);
  });
});

describe('step', () => {
  const at = (ms: number, path: Dir) => {
    const d = make();
    d.startString([light(path)]);
    until(d, ms);
    d.input({ type: 'step', side: 1 });
    run(d, 500);
    return d.player.health;
  };
  it('clears both sweeps and overheads inside the window', () => {
    expect(at(180, RIGHT)).toBe(100);
    expect(at(180, DOWN)).toBe(100);
  });
  it('fails when the body has not left the path yet', () => expect(at(15, DOWN)).toBe(88));
  it('fails when taken too early', () => expect(at(420, DOWN)).toBe(88));
});

describe('footing', () => {
  it('brace costs the defender 12 and no health', () => {
    const d = make();
    d.braceHeld = true;
    d.startString([light(RIGHT)]);
    run(d, 800);
    expect(d.player.health).toBe(100);
    expect(d.player.footing).toBe(88);
  });

  it('staggers for 2.2 s at zero, then recovers', () => {
    const d = make();
    d.enemy.footing = 15;
    d.startString([light(RIGHT)]);
    until(d, 60);
    d.input({ type: 'swipe', dir: LEFT });
    run(d, 300);
    expect(d.enemy.state).toBe('stagger');
    run(d, 1800);
    expect(d.enemy.state).toBe('stagger');
    run(d, 400);
    expect(d.enemy.state).toBe('idle');
    expect(d.enemy.footing).toBe(100);
  });
});

describe('greed', () => {
  it('a cut into a wind-up glances: small damage, no footing, no interruption', () => {
    const d = make();
    d.startString([light(DOWN)]);
    run(d, 50);
    d.input({ type: 'swipe', dir: LEFT });
    run(d, 230);
    expect(d.enemy.health).toBe(defaults.enemy.health - 2);
    expect(d.enemy.footing).toBe(100);
    expect(d.enemy.state).toBe('windup');
  });
});

describe('stagger combo', () => {
  const combo = (dirs: Dir[]) => {
    const d = make();
    for (const p of d.plates) p.integrity = 99;
    d.enemy.footing = 1;
    d.startString([light(RIGHT)]);
    until(d, 60);
    d.input({ type: 'swipe', dir: LEFT });
    run(d, 250);
    const hits: number[] = [];
    for (const dir of dirs) {
      d.input({ type: 'swipe', dir });
      for (const e of run(d, 330)) if (e.type === 'hit') hits.push(e.damage);
    }
    return { d, hits };
  };
  it('adds 10% per alternating cut and ends after five', () => {
    const { d, hits } = combo([LEFT, RIGHT, LEFT, UP, RIGHT]);
    expect(hits.map((h) => +(h / 5).toFixed(2))).toEqual([1, 1.1, 1.2, 1.3, 1.4]);
    expect(d.enemy.state).not.toBe('stagger');
  });
  it('adds nothing for repeats', () => {
    const { hits } = combo([LEFT, LEFT, LEFT]);
    expect(hits.map((h) => h / 5)).toEqual([1, 1, 1]);
  });
});

describe('clash', () => {
  const start = () => {
    const d = make();
    d.startString([light(RIGHT)]);
    until(d, 175); // The cut lands about 25 ms after the blow.
    d.input({ type: 'swipe', dir: UP });
    const e = run(d, 330);
    expect(types(e)).toContain('clash');
    return d;
  };
  it('is won by holding against the push', () => {
    const d = start();
    const e: DuelEvent[] = [];
    for (let i = 0; i < 1600; i++) {
      d.hold = { x: -d.clash.push.x, y: -d.clash.push.y };
      d.tick(1);
      e.push(...d.drain());
    }
    expect(e.find((x) => x.type === 'clashEnd')).toEqual({ type: 'clashEnd', won: true });
    expect(d.enemy.footing).toBeLessThan(80);
  });
  it('is lost by doing nothing, within 1.5 s', () => {
    const d = start();
    expect(run(d, 1550).find((x) => x.type === 'clashEnd')).toEqual({ type: 'clashEnd', won: false });
  });
});

describe('plates, ring and buffer', () => {
  it('hook pulls a loose plate only from an open enemy', () => {
    const d = make();
    d.plates[0].integrity = 0;
    d.input({ type: 'hook' });
    expect(types(run(d, 700))).toContain('hookSlip');
    d.startString([light(DOWN)]);
    until(d, 60);
    d.input({ type: 'swipe', dir: UP });
    run(d, 260);
    d.input({ type: 'hook' });
    expect(types(run(d, 450))).toContain('plateOff');
    expect(d.plates[0].gone).toBe(true);
  });
  it('ring needs four notes, then staggers', () => {
    const d = make();
    d.notes = 3;
    d.input({ type: 'ring' });
    expect(types(run(d, 500))).not.toContain('ring');
    d.notes = 4;
    d.input({ type: 'ring' });
    run(d, 400);
    expect(d.enemy.state).toBe('stagger');
    expect(d.notes).toBe(0);
  });
  it('buffers for 150 ms and no longer', () => {
    for (const [wait, acts] of [[120, true], [200, false]] as const) {
      const d = make();
      d.input({ type: 'step', side: 1 });
      run(d, defaults.step.duration + defaults.step.recover - wait);
      d.input({ type: 'swipe', dir: LEFT });
      expect(types(run(d, wait + 5)).includes('windup')).toBe(acts);
    }
  });
  it('starts moving on the step the input arrives', () => {
    const d = make();
    d.input({ type: 'swipe', dir: LEFT });
    expect(d.player.state).toBe('windup');
  });
});

describe('enemy choices', () => {
  it('never repeats an attack more than twice and always leaves 700 ms', () => {
    const r = rng(7);
    const w = new Warden(r);
    const d = make(w, r);
    d.unhurt = true;
    let end = -Infinity, prev = '', count = 0, strings = 0, busy = false;
    for (let t = 0; t < 600000; t += STEP) {
      d.tick(STEP);
      d.drain();
      const now = d.enemy.state === 'windup' || d.enemy.state === 'strike';
      if (now && !busy) {
        count = w.last === prev ? count + 1 : 1;
        prev = w.last;
        strings++;
        expect(count).toBeLessThanOrEqual(2);
        expect(t - end).toBeGreaterThanOrEqual(699);
      }
      if (now) end = t;
      busy = now;
    }
    expect(strings).toBeGreaterThan(150);
  });
  it('reads a player who repeats one cut', () => {
    const r = rng(3);
    const d = make(new Warden(r), r);
    let w = new Warden(r);
    const parries = (before: number, n = 500) => { let c = 0; for (let i = 0; i < n; i++) { w = new Warden(r); for (let k = 0; k < before; k++) w.observe('cut', LEFT); if (w.answerCut(d, LEFT) === 'parry') c++; } return c / n; };
    expect(parries(0)).toBeLessThan(0.2);
    expect(parries(4)).toBeGreaterThan(0.75);
  });
  it('has valid strings: a feint is always followed by a real blow', () => {
    for (const a of attacks) expect(a.blows.at(-1)!.kind).not.toBe('feint');
  });
});

function play(skill: BotSkill | 'mash', seed: number, easy: boolean) {
  const r = rng(seed);
  const d = make(new Warden(r), r);
  d.easy = easy;
  const bot = skill === 'mash' ? null : new Bot(skill, r);
  const n: Record<string, number> = {};
  let t = 0;
  for (; t < 400000 && d.phase !== 'over'; t += STEP) {
    if (bot) bot.tick(d, STEP);
    else if (r() < 0.12) d.input({ type: 'swipe', dir: [LEFT, RIGHT, UP, DOWN][Math.floor(r() * 4)] });
    d.tick(STEP);
    for (const e of d.drain()) { const k = 'who' in e ? `${e.type}:${e.who}` : e.type; n[k] = (n[k] ?? 0) + 1; }
  }
  return { won: d.winner === 'player', secs: t / 1000, hp: d.player.health, n };
}
const table = (skill: BotSkill | 'mash', easy = false) => {
  const all = Array.from({ length: 200 }, (_, i) => play(skill, i + 1, easy));
  const avg = (f: (x: (typeof all)[0]) => number) => all.reduce((s, x) => s + f(x), 0) / all.length;
  const secs = all.map((x) => x.secs).sort((a, b) => a - b);
  return {
    win: avg((x) => +x.won), p10: secs[20], median: secs[100], p90: secs[180], hp: avg((x) => x.hp),
    parries: avg((x) => x.n['parried:player'] ?? 0), staggers: avg((x) => x.n['stagger:enemy'] ?? 0),
    clashes: avg((x) => x.n.clash ?? 0), rings: avg((x) => x.n.ring ?? 0), plates: avg((x) => x.n.plateOff ?? 0),
  };
};

describe('pacing, 200 simulated duels each', () => {
  const good = table({ jitter: 38, read: 0.95, step: 0.2, reaction: 120 });
  const fair = table({ jitter: 65, read: 0.85, step: 0.25, reaction: 200 });
  const fairEasy = table({ jitter: 65, read: 0.85, step: 0.25, reaction: 200 }, true);
  const mash = table('mash');
  console.table({ good, fair, fairEasy, mash });
  it('lasts 60 to 150 seconds', () => {
    expect(good.median).toBeGreaterThan(60);
    expect(good.p90).toBeLessThan(150);
  });
  it('rewards reading over mashing', () => {
    expect(good.win).toBeGreaterThan(0.75);
    expect(fair.win).toBeGreaterThan(0.2);
    expect(mash.win).toBeLessThan(0.1);
  });
});
