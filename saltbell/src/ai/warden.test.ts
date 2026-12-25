import { describe, expect, it } from 'vitest';
import { Duel } from '../combat/duel';
import { rng } from '../combat/math';
import { LEFT } from '../combat/types';
import { defaults } from '../tuning';
import { netwarden } from './netwarden';
import { play, SKILL, table } from './play';
import { Warden } from './warden';

const STEP = 1000 / 60;
const pair = (seed = 1, health = 1) => {
  const r = rng(seed), w = new Warden(r), d = new Duel(structuredClone(defaults), w, r);
  d.unhurt = true;
  d.enemy.health = d.enemy.maxHealth * health;
  return { w, d };
};
const find = (id: string) => netwarden.attacks.find((a) => a.id === id)!;

describe('the attack list', () => {
  it('has unique names, and every feint is followed by a real blow', () => {
    expect(new Set(netwarden.attacks.map((a) => a.id)).size).toBe(netwarden.attacks.length);
    for (const a of netwarden.attacks) expect(a.blows[a.blows.length - 1].kind).not.toBe('feint');
    for (const id of netwarden.opening) expect(find(id).phase ?? 1).toBe(1);
  });
  it('is mostly sweeps, the blows that teach stepping', () => {
    const real = netwarden.attacks.flatMap((a) => a.blows.filter((b) => b.kind !== 'feint').map((b) => ({ flat: b.path.x !== 0, w: a.weight })));
    const sum = (l: typeof real) => l.reduce((s, b) => s + b.w, 0);
    expect(sum(real.filter((b) => b.flat)) / sum(real)).toBeGreaterThan(0.55);
  });
});

describe('the Netwarden choosing', () => {
  it('never repeats an attack more than twice, and leaves 700 ms between strings', () => {
    for (const health of [1, 0.6, 0.3]) {
      const { w, d } = pair(4, health);
      let last = '', run = 0, ended = -1e9, busy = false, strings = 0;
      for (let t = 0; t < 240000; t += STEP) {
        d.tick(STEP);
        const now = d.enemy.state === 'windup' || d.enemy.state === 'strike';
        if (now && !busy) {
          run = w.last === last ? run + 1 : 1;
          last = w.last;
          strings++;
          expect(run).toBeLessThanOrEqual(2);
          expect(t - ended).toBeGreaterThanOrEqual(699);
        }
        // Between blows of one string he never leaves these two states.
        if (now) ended = t;
        busy = now;
      }
      expect(strings).toBeGreaterThan(40);
    }
  });
  it('opens every duel with the same lesson', () => {
    for (const seed of [1, 2, 3]) {
      const { w, d } = pair(seed), seen: string[] = [];
      for (let t = 0, was = false; seen.length < 3 && t < 30000; t += STEP) {
        d.tick(STEP);
        const now = d.enemy.state === 'windup';
        if (now && !was && seen[seen.length - 1] !== w.last) seen.push(w.last);
        was = now;
      }
      expect(seen).toEqual(netwarden.opening);
    }
  });
  it('keeps later attacks for later phases', () => {
    const { w, d } = pair();
    expect(w.weigh(d, find('false cast'))).toBe(0);
    w.phase = 2;
    expect(w.weigh(d, find('false cast'))).toBeGreaterThan(0);
    expect(w.weigh(d, find('three hauls'))).toBe(0);
  });
  it('prefers long sweeps from far and short ones from near', () => {
    const { w, d } = pair(), at = (gap: number, id: string) => { d.enemy.pos.x = 0; d.enemy.pos.z = d.player.pos.z - gap; return w.weigh(d, find(id)); };
    expect(at(3.4, 'wide haul')).toBeGreaterThan(at(2.5, 'wide haul') * 3);
    expect(at(2.5, 'short haul')).toBeGreaterThan(at(3.4, 'short haul') * 3);
  });
  it('answers what the player keeps doing in the last eight actions', () => {
    const { w, d } = pair();
    w.phase = 2;
    const after = (action: string, id: string) => { for (let i = 0; i < 8; i++) w.observe(action); expect(w.memory.length).toBe(8); return w.weigh(d, find(id)); };
    expect(after('parry', 'false cast')).toBeGreaterThan(after('cut', 'false cast') * 3);
    expect(after('early', 'slack line')).toBeGreaterThan(after('cut', 'slack line') * 3);
    expect(after('step', 'out and in')).toBeGreaterThan(after('cut', 'out and in') * 1.5);
    expect(after('brace', 'out and in')).toBeGreaterThan(after('cut', 'out and in') * 2);
  });
  it('reads a repeated cut', () => {
    const parries = (repeat: number) => {
      let n = 0;
      for (let s = 0; s < 400; s++) { const { w, d } = pair(s); for (let i = 0; i < repeat; i++) w.observe('cut', LEFT); if (w.answerCut(d, LEFT) === 'parry') n++; }
      return n / 400;
    };
    expect(parries(3)).toBeGreaterThan(parries(1) + 0.3);
  });
  it('gathers himself once at each new phase', () => {
    const { w, d } = pair();
    let n = 0;
    for (const h of [1, 0.6, 0.6, 0.2, 0.2]) {
      d.enemy.health = d.enemy.maxHealth * h;
      for (let t = 0; t < 9000; t += STEP) { d.tick(STEP); n += d.drain().filter((e) => e.type === 'rouse').length; }
    }
    expect(n).toBe(2);
    expect(w.phase).toBe(3);
  });
  it('keeps his distance within reach and inside the arena', () => {
    const { d } = pair(9, 0.6);
    for (let t = 0; t < 120000; t += STEP) {
      d.tick(STEP);
      const g = Math.hypot(d.player.pos.x - d.enemy.pos.x, d.player.pos.z - d.enemy.pos.z);
      expect(g).toBeGreaterThan(1.2);
      expect(g).toBeLessThan(4.5);
    }
  });
});

describe('the fight', () => {
  it('is won by care, in about a minute', () => {
    const good = table(SKILL.good), step = table(SKILL.stepper);
    expect(good.win).toBeGreaterThan(0.9);
    // The lesson of this enemy: stepping works as well as parrying.
    expect(step.win).toBeGreaterThan(0.9);
    for (const x of [good, step]) { expect(x.median).toBeGreaterThan(60); expect(x.p90).toBeLessThan(120); }
  });
  it('is an even match for an average player, and kinder with easier parries', () => {
    const fair = table(SKILL.fair), easy = table(SKILL.fair, 200, true);
    expect(fair.win).toBeGreaterThan(0.35);
    expect(fair.win).toBeLessThan(0.75);
    expect(easy.win).toBeGreaterThan(fair.win + 0.15);
  });
  it('shows a beginner most of the fight', () => {
    expect(table(SKILL.new).left).toBeLessThan(0.65);
    expect(table(SKILL.new, 200, true).win).toBeGreaterThan(0.12);
  });
  it('cannot be won without reading him', () => {
    for (const t of ['mash', 'one cut', 'statue'] as const) expect(table(t, 100).win).toBeLessThan(0.03);
    expect(table('turtle', 30).win).toBeLessThan(0.1);
  });
  it('uses his whole list over a few duels', () => {
    const seen = new Set<string>();
    for (let s = 1; s <= 30; s++) Object.keys(play(SKILL.good, s).attacks).forEach((a) => seen.add(a));
    expect(seen.size).toBe(netwarden.attacks.length);
  });
});
