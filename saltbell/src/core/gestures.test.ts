import { expect, it } from 'vitest';
import { Gesture, isTrough } from './gestures';
import type { Intent } from '../combat/types';

function draw(g: Gesture, points: [number, number][]): Intent[] {
  g.begin(points[0][0], points[0][1]);
  return points.map(([x, y]) => g.move(x, y)).filter((i): i is Intent => Boolean(i));
}
const line = (x: number, y: number, n = 12): [number, number][] => Array.from({ length: n }, (_, i) => [300 + (x * i) / (n - 1), 300 + (y * i) / (n - 1)]);
const path = (...corners: [number, number][]) => corners.slice(1).flatMap((c, i) => Array.from({ length: 10 }, (_, k) => ({ x: corners[i][0] + ((c[0] - corners[i][0]) * k) / 9, y: corners[i][1] + ((c[1] - corners[i][1]) * k) / 9 })));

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

it('does nothing for a press that hardly moves', () => {
  expect(draw(new Gesture(), line(9, 4))).toEqual([]);
});

it('knows the spell mark either way round, and nothing else', () => {
  expect(isTrough(path([100, 100], [180, 300], [260, 110]))).toBe(true);
  expect(isTrough(path([260, 110], [170, 290], [100, 90]))).toBe(true);
  expect(isTrough(path([100, 100], [130, 260], [190, 300], [250, 250], [280, 120]))).toBe(true);
  expect(isTrough(path([100, 100], [300, 100]))).toBe(false);
  expect(isTrough(path([100, 100], [100, 300]))).toBe(false);
  expect(isTrough(path([100, 300], [180, 100], [260, 300]))).toBe(false);
  expect(isTrough(path([100, 100], [150, 300], [200, 110], [250, 300], [300, 100]))).toBe(false);
  expect(isTrough(path([100, 100], [106, 118], [112, 100]))).toBe(false);
});
