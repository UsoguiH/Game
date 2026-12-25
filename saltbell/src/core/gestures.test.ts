import { expect, it } from 'vitest';
import { Gesture } from './gestures';
import type { Intent } from '../combat/types';

function draw(g: Gesture, points: [number, number][], hold = 0): Intent[] {
  const out: Intent[] = [];
  g.begin(points[0][0], points[0][1], 0);
  let t = hold;
  if (hold) g.move(points[0][0], points[0][1], t);
  for (const [x, y] of points) {
    const i = g.move(x, y, (t += 8));
    if (i) out.push(i);
  }
  return out;
}
const line = (x: number, y: number, n = 12): [number, number][] => Array.from({ length: n }, (_, i) => [300 + (x * i) / (n - 1), 300 + (y * i) / (n - 1)]);

it('reads one swipe with screen-up as up', () => {
  const r = draw(new Gesture(), line(0, -120));
  expect(r).toHaveLength(1);
  expect(r[0]).toMatchObject({ type: 'swipe', dir: { x: 0, y: 1 } });
});

it('reads a zig-zag without lifting as alternating cuts', () => {
  const there = line(120, 0), back = there.slice().reverse();
  const r = draw(new Gesture(), [...there, ...back, ...there]);
  expect(r.map((i) => (i.type === 'swipe' ? Math.sign(i.dir.x) : 0))).toEqual([1, -1, 1]);
});

it('reads hold then down as hook', () => {
  expect(draw(new Gesture(), line(0, 100), 250)).toEqual([{ type: 'hook' }]);
  expect(draw(new Gesture(), line(100, 0), 250)[0].type).toBe('swipe');
});

it('notices a hold even when a still pointer sends nothing until it moves', () => {
  const g = new Gesture();
  g.begin(300, 300, 0);
  const out = [320, 340, 360].map((y, i) => g.move(300, y, 280 + i * 8)).filter(Boolean);
  expect(out).toEqual([{ type: 'hook' }]);
});

it('reads a circle as ring only when it is ready', () => {
  const circle: [number, number][] = Array.from({ length: 60 }, (_, i) => [300 + Math.cos(i / 9) * 90, 300 + Math.sin(i / 9) * 90]);
  const g = new Gesture();
  g.ringReady = true;
  expect(draw(g, circle).at(-1)).toEqual({ type: 'ring' });
  expect(draw(new Gesture(), circle).some((i) => i.type === 'ring')).toBe(false);
});

it('reads a short press as a tap', () => {
  const g = new Gesture();
  g.begin(10, 10, 0);
  g.move(12, 11, 60);
  expect(g.end(120)).toBe(true);
});
