import { describe, expect, it } from 'vitest';
import { defaults } from '../tuning';
import { COMBOS, Duel, type Answer, type Brain } from './duel';
import { rng } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type { Blow, Dir, DuelEvent } from './types';

const quiet = (answer: Answer = 'none'): Brain => ({ think: () => null, answerCut: () => answer, observe: () => {}, recovered: () => {}, place: () => null });
const make = (brain = quiet(), random = rng(1)) => new Duel(structuredClone(defaults), brain, random);
const blow = (path: Dir, kind: Blow['kind'] = 'light'): Blow => ({ kind, path });
const T = defaults, FULL = T.player.health;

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
/** Opens him with one parry. */
function broken(d = make()): Duel {
  d.enemy.poise = 1;
  d.startString([blow(RIGHT)]);
  until(d, 60);
  d.input({ type: 'swipe', dir: LEFT });
  run(d, 420);
  expect(d.enemy.state).toBe('stagger');
  return d;
}

describe('parry', () => {
  it.each([[T.parry.window - 10, true], [60, true], [T.parry.window + 20, false], [320, false]])('swiping %i ms before contact -> %s', (ms, ok) => {
    const d = make();
    d.startString([blow(RIGHT)]);
    until(d, ms);
    d.input({ type: 'swipe', dir: LEFT });
    expect(types(run(d, 500)).includes('parried')).toBe(ok);
    expect(d.player.health).toBe(ok ? FULL : FULL - T.enemy.lightDamage);
  });
  it('has a wider window on easy', () => {
    const d = make();
    d.easy = true;
    d.startString([blow(RIGHT)]);
    until(d, T.parry.windowEasy - 10);
    d.input({ type: 'swipe', dir: LEFT });
    expect(types(run(d, 500))).toContain('parried');
  });
  it.each([[T.parry.angle - 1, true], [T.parry.angle + 1, false]])('%i degrees off the path -> %s', (deg, ok) => {
    const d = make();
    d.startString([blow(RIGHT)]);
    until(d, 60);
    const a = Math.PI - (deg * Math.PI) / 180;
    d.input({ type: 'swipe', dir: { x: Math.cos(a), y: Math.sin(a) } });
    expect(d.player.state === 'parry').toBe(ok);
  });
  it('lets a string go on, so each blow needs its own answer', () => {
    const d = make();
    d.startString([blow(RIGHT), blow(LEFT), blow(DOWN)]);
    let n = 0;
    for (const dir of [LEFT, RIGHT, UP]) { until(d, 60); d.input({ type: 'swipe', dir }); n += types(run(d, 260)).filter((t) => t === 'parried').length; }
    expect(n).toBe(3);
    expect(d.player.health).toBe(FULL);
    expect(d.enemy.poise).toBe(T.poise.max - 3 * T.poise.parry);
  });
});

describe('dodge', () => {
  const at = (ms: number, path: Dir, side: -1 | 1) => {
    const d = make();
    d.startString([blow(path)]);
    until(d, ms);
    d.input({ type: 'dodge', side });
    return { e: types(run(d, 600)), lost: FULL - d.player.health, d };
  };
  it('leaves an overhead or a rising blow on either side', () => {
    for (const path of [UP, DOWN]) for (const side of [-1, 1] as const) expect(at(200, path, side)).toMatchObject({ lost: 0 });
  });
  it('leaves a sweep only on the side it is going to', () => {
    expect(at(200, RIGHT, 1).e).toContain('dodged');
    expect(at(200, LEFT, -1).e).toContain('dodged');
    for (const r of [at(200, RIGHT, -1), at(200, LEFT, 1)]) { expect(r.e).toContain('dodgeFail'); expect(r.lost).toBe(T.enemy.lightDamage); }
  });
  it('fails when it is too late or too early', () => {
    expect(at(T.dodge.safe - 20, DOWN, 1).e).toContain('dodgeFail');
    expect(at(T.dodge.until + 60, DOWN, 1).lost).toBe(T.enemy.lightDamage);
  });
  it('costs the enemy his balance', () => expect(at(200, DOWN, 1).d.enemy.poise).toBe(T.poise.max - T.poise.dodge));
});

describe('block', () => {
  it('spends the guard, not health', () => {
    const d = make();
    d.braceHeld = true;
    d.startString([blow(RIGHT), blow(LEFT, 'heavy')]);
    const e = run(d, 3000).filter((x) => x.type === 'blocked');
    expect(e.map((x) => (x.type === 'blocked' ? x.cost : 0))).toEqual([T.guard.light, T.guard.heavy]);
    expect(d.guard).toBe(T.guard.points - T.guard.light - T.guard.heavy);
    expect(d.player.health).toBe(FULL);
  });
  it('gives out in the end, and does not come back', () => {
    const d = make();
    d.guard = T.guard.light - 1;
    d.braceHeld = true;
    d.startString([blow(RIGHT)]);
    expect(types(run(d, 1500))).toContain('guardBreak');
    expect(d.player.health).toBe(FULL - Math.round(T.enemy.lightDamage * T.guard.broken));
    run(d, 5000);
    expect(d.guard).toBe(0);
    expect(d.player.state).toBe('idle');
  });
});

describe('opening him up', () => {
  it('lasts its time, then his guard is up again', () => {
    const d = broken();
    run(d, T.opening.broken - 700);
    expect(d.enemy.state).toBe('stagger');
    run(d, 800);
    expect(d.enemy.state).not.toBe('stagger');
    expect(d.enemy.poise).toBe(T.poise.max);
  });
  it('takes several good answers', () => {
    expect(Math.ceil(T.poise.max / T.poise.parry)).toBeGreaterThanOrEqual(5);
    expect(T.poise.parry).toBeGreaterThan(T.poise.dodge);
    expect(T.poise.dodge).toBeGreaterThan(T.poise.block);
  });
  it.each(COMBOS.map((c, i) => [i, c.path] as const))('combination %i ends in one great blow', (_, path) => {
    const d = broken(), hits: { heavy: boolean; damage: number }[] = [];
    for (const dir of path) { d.input({ type: 'swipe', dir }); for (const e of run(d, 460)) if (e.type === 'hit') hits.push(e); }
    expect(hits.map((h) => h.heavy)).toEqual(path.map((_, i) => i === path.length - 1));
    expect(hits[hits.length - 1].damage).toBeGreaterThan(hits[0].damage * 2.5);
    expect(d.burning).toBeGreaterThan(0);
  });
  it('the same cuts on a guarded man are blocked, and into his wind-up only scratch', () => {
    const d = make(quiet('brace'));
    d.input({ type: 'swipe', dir: LEFT });
    expect(types(run(d, 500))).toContain('blocked');
    expect(d.enemy.health).toBe(T.enemy.health - T.player.blocked);
    const g = make();
    g.startString([blow(DOWN, 'heavy')]);
    run(g, 50);
    g.input({ type: 'swipe', dir: LEFT });
    const hit = run(g, 260).find((e) => e.type === 'hit');
    expect(hit).toMatchObject({ who: 'enemy', scratch: true, damage: T.player.scratch });
    expect(g.enemy.state).toBe('windup');
  });
  it('a great blow tears off a plate that has worked loose', () => {
    const d = broken();
    d.plates[0].integrity = 0;
    const e: string[] = [];
    for (const dir of [LEFT, RIGHT, DOWN]) { d.input({ type: 'swipe', dir }); e.push(...types(run(d, 460))); }
    expect(e).toContain('plateOff');
    expect(d.plates[0].gone).toBe(true);
  });
  it('fire never takes the last of him', () => {
    const d = make();
    d.enemy.health = 3;
    d.burning = 60000;
    run(d, 20000);
    expect(d.enemy.health).toBe(1);
  });
});

describe('the two orbs', () => {
  it('the great blow needs a full orb, stuns him, and cannot be interrupted', () => {
    const d = make();
    d.meter = 0.99;
    d.input({ type: 'super' });
    expect(d.player.state).toBe('idle');
    d.meter = 1;
    d.startString([blow(DOWN)]);
    until(d, 100);
    d.input({ type: 'super' });
    const e = types(run(d, 900));
    expect(e).toContain('super');
    expect(d.player.health).toBe(FULL - T.enemy.lightDamage);
    expect(d.enemy.state).toBe('stagger');
    expect(d.meter).toBeLessThan(0.3);
  });
  it('fills as blows are taken and given', () => {
    const d = make();
    d.meter = 0;
    d.startString([blow(DOWN)]);
    run(d, 1200);
    expect(d.meter).toBeGreaterThan(0.05);
  });
  it('drawing the spell slows the fight, and only a finished mark spends it', () => {
    const d = make();
    expect(d.startDraw()).toBe(true);
    const before = d.time;
    run(d, 500);
    expect(d.time - before).toBeLessThan(60);
    d.endDraw(false);
    expect(d.magic).toBe(1);
    d.startDraw();
    d.endDraw(true);
    expect(types(run(d, 1200))).toContain('spell');
    expect(d.enemy.health).toBe(T.enemy.health - T.spell.damage);
    expect(d.magic).toBeLessThan(0.1);
    expect(d.startDraw()).toBe(false);
  });
  it('gives up by itself if nothing is drawn', () => {
    const d = make();
    d.startDraw();
    run(d, T.spell.time + 50);
    expect(d.drawing).toBe(false);
  });
  it('waits for a stroke that is still being drawn, but not for ever', () => {
    const d = make();
    d.startDraw();
    d.tracing = true;
    run(d, T.spell.time * 2);
    expect(d.drawing).toBe(true);
    run(d, T.spell.time * 1.1);
    expect(d.drawing).toBe(false);
  });
});

describe('crossed blades', () => {
  const fight = (every: number) => {
    const d = make();
    d.startClash();
    const e: DuelEvent[] = [];
    for (let i = 1; i < 4000 && d.player.state === 'clash'; i++) { if (every && i % every === 0) d.input({ type: 'tap' }); d.tick(1); e.push(...d.drain()); }
    return { won: e.find((x) => x.type === 'clashEnd'), d };
  };
  it('are won by tapping fast, which opens him', () => {
    const { won, d } = fight(150);
    expect(won).toMatchObject({ won: true });
    expect(d.enemy.state).toBe('stagger');
  });
  it('are lost by doing nothing or tapping slowly', () => {
    for (const every of [0, 600]) { const { won, d } = fight(every); expect(won).toMatchObject({ won: false }); expect(d.player.health).toBe(FULL - T.enemy.lightDamage); }
  });
  it('can be forced on you, unless you get out of the way', () => {
    const d = make();
    d.startString([blow(DOWN, 'lock')]);
    until(d, 60);
    d.input({ type: 'swipe', dir: UP });
    expect(types(run(d, 200))).toContain('clash');
    const g = make();
    g.startString([blow(DOWN, 'lock')]);
    until(g, 200);
    g.input({ type: 'dodge', side: 1 });
    expect(types(run(g, 400))).toContain('dodged');
  });
});

describe('input', () => {
  it('buffers for a moment and no longer', () => {
    for (const [wait, acts] of [[T.input.buffer - 30, true], [T.input.buffer + 50, false]] as const) {
      const d = make();
      d.input({ type: 'dodge', side: 1 });
      run(d, T.dodge.duration + T.dodge.recover - wait);
      d.input({ type: 'swipe', dir: LEFT });
      expect(types(run(d, wait + 5)).includes('windup')).toBe(acts);
    }
  });
  it('starts moving on the step the input arrives', () => {
    for (const [i, s] of [[{ type: 'swipe', dir: LEFT }, 'windup'], [{ type: 'dodge', side: 1 }, 'dodge'], [{ type: 'super' }, 'windup']] as const) {
      const d = make();
      d.input(i);
      expect(d.player.state).toBe(s);
    }
  });
});

describe('the enemy as a fighter', () => {
  it('hangs on a late blow after the first, never before the first', () => {
    const time = (blows: Blow[]) => { const d = make(); d.unhurt = true; d.startString(blows); const at: number[] = []; for (let t = 0; t < 4000; t++) { d.tick(1); if (d.drain().some((e) => e.type === 'hit')) at.push(d.time); } return at; };
    const plain = time([blow(RIGHT), blow(LEFT)]), late = time([blow(RIGHT), { ...blow(LEFT), late: 200 }]), first = time([{ ...blow(RIGHT), late: 200 }]);
    expect(late[1] - plain[1]).toBeCloseTo(200, -1);
    expect(first[0]).toBeCloseTo(plain[0], -1);
  });
});
