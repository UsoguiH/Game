import type { Dir, Intent } from '../combat/types';

const TURN_FOR_CIRCLE = 300;

/**
 * Turns one pointer's path into intents. Fires as soon as a direction is clear instead of waiting
 * for release, which is what makes a swipe feel immediate. Pure logic, so it can be tested.
 */
export class Gesture {
  /** Screen height over 720, so distances feel the same on every screen. */
  scale = 1;
  ringReady = false;
  private down = false;
  private start = { x: 0, y: 0, t: 0 };
  private anchor = { x: 0, y: 0, t: 0 };
  private last = { x: 0, y: 0 };
  private far = 0;
  private held = false;
  private fired: Dir | null = null;
  private heading: number | null = null;
  private turned = 0;

  begin(x: number, y: number, t: number): void {
    this.down = true;
    this.start = { x, y, t };
    this.anchor = { x, y, t };
    this.last = { x, y };
    this.far = 0;
    this.held = false;
    this.fired = null;
    this.heading = null;
    this.turned = 0;
  }

  move(x: number, y: number, t: number): Intent | null {
    if (!this.down) return null;
    // A still pointer sends no events, so judge the hold by how far it had gone before this one.
    if (!this.fired && t - this.start.t > 190 && this.far < 12 * this.scale) this.held = true;
    this.far = Math.max(this.far, Math.hypot(x - this.start.x, y - this.start.y));

    // Circle: total turning along the path.
    const sx = x - this.last.x, sy = y - this.last.y;
    if (Math.hypot(sx, sy) >= 7 * this.scale) {
      const h = (Math.atan2(sy, sx) * 180) / Math.PI;
      if (this.heading !== null) {
        const turn = ((h - this.heading + 540) % 360) - 180;
        // A sharp reversal is a zig-zag of cuts, not part of a circle.
        this.turned = Math.abs(turn) > 100 ? 0 : this.turned + turn;
      }
      this.heading = h;
      this.last = { x, y };
      if (this.ringReady && Math.abs(this.turned) >= TURN_FOR_CIRCLE) {
        this.down = false;
        return { type: 'ring' };
      }
    }

    if (this.fired) {
      // Without lifting, a clear reversal is the next cut.
      const along = (x - this.anchor.x) * this.fired.x - (y - this.anchor.y) * this.fired.y;
      if (along > 0) this.anchor = { x, y, t };
      if (this.ringReady) return null;
    }
    const dx = x - this.anchor.x, dy = y - this.anchor.y;
    const need = (this.fired ? 46 : this.ringReady ? 44 : 24) * this.scale;
    const d = Math.hypot(dx, dy);
    if (d < need) return null;
    const dir = { x: dx / d, y: -dy / d };
    if (this.fired && dir.x * this.fired.x + dir.y * this.fired.y > 0.2) return null;
    const hook = this.held && !this.fired && dir.y < -0.75;
    this.fired = dir;
    this.anchor = { x, y, t };
    return hook ? { type: 'hook' } : { type: 'swipe', dir };
  }

  /** Returns true if this was a tap. */
  end(t: number): boolean {
    const tap = this.down && !this.fired && this.far < 14 * this.scale && t - this.start.t < 260;
    this.down = false;
    return tap;
  }

  cancel(): void {
    this.down = false;
  }
}
