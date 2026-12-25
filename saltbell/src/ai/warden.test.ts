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
  it('is mostly strings of two to four blows', () => {
    const sum = (l: typeof netwarden.attacks) => l.reduce((s, a) => s + a.weight, 0);
    for (const a of netwarden.attacks) expect(a.blows.length).toBeLessThanOrEqual(4);
    expect(sum(netwarden.attacks.filter((a) => a.blows.length > 1)) / sum(netwarden.attacks)).toBeGreaterThan(0.85);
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
    expect(w.weigh(d, find('short haul'))).toBeGreaterThan(0);
    w.phase = 3;
    expect(w.weigh(d, find('false cast'))).toBeGreaterThan(0);
    // The very first lesson is not repeated later.
    expect(w.weigh(d, find('short haul'))).toBe(0);
  });
  it('keeps his long strings for when he is far', () => {
    const { w, d } = pair(), at = (gap: number) => { d.enemy.pos.x = 0; d.enemy.pos.z = d.player.pos.z - gap; return w.weigh(d, find('wide haul')); };
    expect(at(defaults.warden.far)).toBeGreaterThan(at(defaults.warden.near) * 3);
  });
  it('answers what the player keeps doing in the last eight actions', () => {
    const { w, d } = pair();
    w.phase = 3;
    const after = (action: string, id: string) => { for (let i = 0; i < 8; i++) w.observe(action); expect(w.memory.length).toBe(8); return w.weigh(d, find(id)); };
    expect(after('parry', 'false cast')).toBeGreaterThan(after('cut', 'false cast') * 3);
    expect(after('early', 'slack line')).toBeGreaterThan(after('cut', 'slack line') * 3);
    expect(after('dodge', 'four hauls')).toBeGreaterThan(after('cut', 'four hauls') * 2);
    expect(after('brace', 'long line')).toBeGreaterThan(after('cut', 'long line') * 2);
  });
  it('leaves room between locks', () => {
    const { w, d } = pair();
    let since = 9;
    for (let i = 0; i < 400; i++) { const lock = w.choose(d).blows.some((b) => b.kind === 'lock'); if (lock) { expect(since).toBeGreaterThanOrEqual(3); since = 0; } else since++; }
  });
  it('stops every cut thrown at his guard, and attacks the sooner for it', () => {
    const first = (cuts: number) => {
      const { w, d } = pair();
      d.tick(STEP);
      for (let i = 0; i < cuts; i++) expect(w.answerCut(d, LEFT)).toBe('brace');
      let t = 0;
      while (d.enemy.state !== 'windup' && t < 9000) { d.tick(STEP); t += STEP; }
      return t;
    };
    expect(first(3)).toBeLessThan(first(0) - 800);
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
  it('is won by care, in about a minute, by parrying or by dodging', () => {
    for (const x of [table(SKILL.good), table(SKILL.dodger)]) {
      expect(x.win).toBeGreaterThan(0.95);
      expect(x.median).toBeGreaterThan(40);
      expect(x.p90).toBeLessThan(120);
    }
  });
  it('is won more often than not by an average player, and always with easier parries', () => {
    const fair = table(SKILL.fair), easy = table(SKILL.fair, 200, true);
    expect(fair.win).toBeGreaterThan(0.6);
    expect(fair.win).toBeLessThan(0.95);
    expect(easy.win).toBeGreaterThan(fair.win);
  });
  it('shows a beginner most of the fight', () => {
    expect(table(SKILL.new).left).toBeLessThan(0.5);
    expect(table(SKILL.new, 200, true).win).toBeGreaterThan(0.3);
  });
  it('cannot be won without reading him', () => {
    for (const t of ['mash', 'one cut', 'statue', 'turtle', 'roll'] as const) expect(table(t, 60).win, t).toBeLessThan(0.03);
  });
  it('uses his whole list over a few duels', () => {
    const seen = new Set<string>();
    for (let s = 1; s <= 30; s++) Object.keys(play(SKILL.fair, s).attacks).forEach((a) => seen.add(a));
    expect(netwarden.attacks.map((a) => a.id).filter((a) => !seen.has(a))).toEqual([]);
  });
});
