import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { describe, expect, it } from 'vitest';
import { Duel, type Brain } from '../combat/duel';
import { DOWN, LEFT, RIGHT, UP } from '../combat/types';
import { defaults } from '../tuning';
import { Cues, type ClipMarks } from './cues';
import { Planter } from './planter';

const clips = JSON.parse(readFileSync('public/look/clips.json', 'utf8')) as Record<string, ClipMarks>;
const quiet: Brain = { think: () => null, answerCut: () => 'none', observe: () => {}, recovered: () => {}, place: () => null };
const make = (brain = quiet) => new Duel(structuredClone(defaults), brain, () => 0.5);

describe('planted feet', () => {
  it('never move while they are on the ground, however the body travels', () => {
    const p = new Planter(), was = [new THREE.Vector3(NaN), new THREE.Vector3(NaN)];
    let steps = 0;
    p.onFoot = () => { steps++; };
    for (let i = 0; i < 1200; i++) {
      const x = Math.sin(i / 90) * 1.4, z = Math.cos(i / 140);
      ([0, 1] as const).forEach((k) => {
        const f = p.feet[k], down = !f.moving;
        was[k].copy(f.at);
        p.step(k, new THREE.Vector3(x + (k ? -0.2 : 0.2), 0, z), i / 300, 1 / 60);
        if (down && !f.moving && i) expect(f.at.distanceTo(was[k])).toBe(0);
        expect(Math.hypot(f.at.x - x, f.at.z - z)).toBeLessThan(0.75);
      });
    }
    expect(steps).toBeGreaterThan(10);
  });
});

describe('clips', () => {
  it('has every move for both fighters', () => {
    for (const w of ['ivara', 'warden']) {
      for (const n of ['guard', 'weak', 'brace', 'stagger', 'clash', 'clash_drive', 'clash_yield', 'fall', 'step_left', 'step_right', 'finish_left', 'finish_right', 'finish_centre']) expect(clips[`${w}_${n}`], `${w}_${n}`).toBeTruthy();
      for (const m of ['cut', 'parry', 'recoil', 'hit']) for (const d of ['left', 'right', 'up', 'down']) expect(clips[`${w}_${m}_${d}`], `${w}_${m}_${d}`).toBeTruthy();
    }
    for (const d of ['left', 'right', 'up', 'down']) expect(clips[`warden_heavy_${d}`]).toBeTruthy();
    for (const n of ['ivara_leap', 'ivara_ring', 'ivara_cast', 'ivara_dodge_left', 'ivara_dodge_right', 'warden_rouse']) expect(clips[n], n).toBeTruthy();
    // The rules and the picture must agree on how long he takes to gather himself.
    expect(clips.warden_rouse.length * 1000).toBe(defaults.enemy.rouse);
  });

  it('marks wind-up, contact and recovery in that order', () => {
    for (const [n, c] of Object.entries(clips)) if (c.contact && c.strike !== undefined) {
      expect(c.strike, n).toBeLessThan(c.contact);
      expect(c.contact, n).toBeLessThan(c.length);
    }
  });
});

describe('cues', () => {
  it('shows the contact pose exactly when the blow lands, for every direction and kind', () => {
    for (const path of [LEFT, RIGHT, UP, DOWN]) for (const kind of ['light', 'heavy'] as const) {
      let sent = false;
      const d = make({ ...quiet, think: () => (sent ? null : (sent = true, [{ kind, path }])) }), cues = new Cues('warden', clips);
      let seen = 0, name = '', contact = -1;
      for (let i = 0; i < 400 && contact < 0; i++) {
        const c = cues.read(d, d.enemy, d.enemy.t, null);
        if (d.enemy.state === 'strike') { seen = c.time!; name = c.parts[0].name; }
        d.tick(1000 / 60);
        if (d.drain().some((e) => e.type === 'hit')) contact = i;
      }
      expect(contact, `${kind}`).toBeGreaterThan(0);
      expect(name).toContain(kind === 'heavy' ? 'heavy' : 'cut');
      expect(Math.abs(seen - clips[name].contact!)).toBeLessThan(0.035);
    }
  });

  it('changes pose on the very frame a cut starts', () => {
    const d = make(), cues = new Cues('ivara', clips), before = cues.read(d, d.player, 0, null).key;
    d.tick(1000 / 60);
    d.input({ type: 'swipe', dir: LEFT });
    expect(cues.read(d, d.player, d.player.t, null).key).not.toBe(before);
  });

  it('always has something to play, even when a cut in the picture has just cleared everything', () => {
    const d = make(), cues = new Cues('warden', clips);
    d.startClash();
    for (let i = 0; i < 400; i++) { d.tick(1000 / 60); expect(cues.read(d, d.enemy, d.enemy.t, null).parts.length).toBeGreaterThan(0); }
  });
});
