import type { Dir, Intent } from '../combat/types';

/**
 * Turns one pointer's path into cuts. Fires as soon as a direction is clear instead of waiting
 * for release, which is what makes a swipe feel immediate. Pure logic, so it can be tested.
 */
export class Gesture {
  /** Screen height over 720, so distances feel the same on every screen. */
  scale = 1;
  private down = false;
  private anchor = { x: 0, y: 0 };
  private fired: Dir | null = null;

  begin(x: number, y: number): void {
    this.down = true;
    this.anchor = { x, y };
    this.fired = null;
  }

  move(x: number, y: number): Intent | null {
    if (!this.down) return null;
    if (this.fired) {
      // Without lifting, a clear turn is the next cut.
      const along = (x - this.anchor.x) * this.fired.x - (y - this.anchor.y) * this.fired.y;
      if (along > 0) this.anchor = { x, y };
    }
    const dx = x - this.anchor.x, dy = y - this.anchor.y, d = Math.hypot(dx, dy);
    if (d < (this.fired ? 46 : 24) * this.scale) return null;
    const dir = { x: dx / d, y: -dy / d };
    if (this.fired && dir.x * this.fired.x + dir.y * this.fired.y > 0.2) return null;
    this.fired = dir;
    this.anchor = { x, y };
    return { type: 'swipe', dir };
  }

  end(): void {
    this.down = false;
  }
}

/** Is this path the spell's mark: one stroke down and back up, like the trough of a wave? Either way round, and not fussy. */
export function isTrough(path: readonly { x: number; y: number }[], scale = 1): boolean {
  if (path.length < 5) return false;
  const xs = path.map((p) => p.x), ys = path.map((p) => p.y), w = Math.max(...xs) - Math.min(...xs), low = Math.max(...ys), h = low - Math.min(...ys);
  if (h < 70 * scale || w < 0.3 * h || w > 3.5 * h) return false;
  const at = ys.indexOf(low), a = path[0], b = path[path.length - 1], bottom = path[at];
  if (low - a.y < 0.55 * h || low - b.y < 0.55 * h) return false;
  const inside = (bottom.x - Math.min(a.x, b.x)) / Math.max(1, Math.abs(a.x - b.x));
  if (inside < 0.1 || inside > 0.9) return false;
  // One trough, not a scribble: hardly any of the way is spent going the wrong way.
  let wrong = 0;
  for (let i = 1; i < ys.length; i++) { const d = ys[i] - ys[i - 1]; if (i <= at ? d < 0 : d > 0) wrong += Math.abs(d); }
  return wrong < 0.25 * h;
}
