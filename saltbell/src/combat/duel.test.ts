import { describe, expect, it } from 'vitest';
import { defaults } from '../tuning';
import { Duel, type Answer, type Brain } from './duel';
import { rng } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type { Blow, Dir, DuelEvent } from './types';

const quiet = (answer: Answer = 'none'): Brain => ({ think: () => null, answerCut: () => answer, observe: () => {}, parriedCut: () => {}, recovered: () => {}, place: () => null });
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

describe('the enemy as a fighter', () => {
  it('can slip a cut with a step, to the same rule as the player', () => {
    for (const dir of [LEFT, RIGHT, UP, DOWN]) {
      const d = make(quiet('step'));
      d.input({ type: 'swipe', dir });
      expect(types(run(d, 400))).toContain('whiff');
      expect(d.enemy.health).toBe(defaults.enemy.health);
    }
  });
  it('hangs on a late blow after the first, never before the first', () => {
    const time = (blows: Blow[]) => { const d = make(); d.unhurt = true; d.startString(blows); const at: number[] = []; for (let t = 0; t < 3000; t++) { d.tick(1); if (d.drain().some((e) => e.type === 'hit')) at.push(d.time); } return at; };
    const plain = time([light(RIGHT), light(LEFT)]), late = time([light(RIGHT), { ...light(LEFT), late: 200 }]), first = time([{ ...light(RIGHT), late: 200 }]);
    expect(late[1] - plain[1]).toBeCloseTo(200, -1);
    expect(first[0]).toBeCloseTo(plain[0], -1);
  });
  it('is swung round for longer by a sweep that finds nobody than by an overhead', () => {
    const open = (path: Dir) => { const d = make(); d.startString([{ kind: 'heavy', path }]); until(d, 180); d.input({ type: 'step', side: 1 }); run(d, 400); return d.enemy.why === 'swing' ? d.enemy.dur : 0; };
    expect(open(LEFT)).toBeGreaterThan(open(DOWN) + 200);
  });
});
