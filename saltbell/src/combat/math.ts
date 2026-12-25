import type { Dir, Pos } from './types';

export const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeOut = (t: number) => 1 - (1 - t) ** 3;

export function normalize(d: Dir): Dir {
  const l = Math.hypot(d.x, d.y) || 1;
  return { x: d.x / l, y: d.y / l };
}

/** Degrees between two directions. */
export function angleBetween(a: Dir, b: Dir): number {
  const la = Math.hypot(a.x, a.y), lb = Math.hypot(b.x, b.y);
  if (!la || !lb) return 180;
  return (Math.acos(clamp((a.x * b.x + a.y * b.y) / (la * lb), -1, 1)) * 180) / Math.PI;
}

export const opposite = (d: Dir): Dir => ({ x: -d.x, y: -d.y });

/** Snaps to the nearest of left, right, up, down. */
export function cardinal(d: Dir): Dir {
  return Math.abs(d.x) >= Math.abs(d.y) ? { x: d.x < 0 ? -1 : 1, y: 0 } : { x: 0, y: d.y < 0 ? -1 : 1 };
}

export const dist = (a: Pos, b: Pos) => Math.hypot(a.x - b.x, a.z - b.z);

/** Small seedable generator, so tests and replays are repeatable. */
export function rng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
