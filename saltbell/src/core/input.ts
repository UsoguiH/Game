import type { Dir, Intent } from '../combat/types';
import { Gesture } from './gestures';

const ZERO: Dir = { x: 0, y: 0 };
const KEYS: Record<string, Intent> = {
  ArrowLeft: { type: 'swipe', dir: { x: -1, y: 0 } },
  ArrowRight: { type: 'swipe', dir: { x: 1, y: 0 } },
  ArrowUp: { type: 'swipe', dir: { x: 0, y: 1 } },
  ArrowDown: { type: 'swipe', dir: { x: 0, y: -1 } },
  KeyA: { type: 'step', side: -1 },
  KeyD: { type: 'step', side: 1 },
  KeyE: { type: 'hook' },
  KeyR: { type: 'ring' },
};
/** Keys that count as pushing, for the clash. */
const PUSH: Record<string, Dir> = {
  ArrowLeft: { x: -1, y: 0 }, ArrowRight: { x: 1, y: 0 }, ArrowUp: { x: 0, y: 1 }, ArrowDown: { x: 0, y: -1 },
  KeyA: { x: -1, y: 0 }, KeyD: { x: 1, y: 0 }, KeyW: { x: 0, y: 1 }, KeyS: { x: 0, y: -1 },
};

/** Mouse, touch, keyboard and gamepad, all reduced to the same few intents. */
export class Input {
  onIntent: (i: Intent) => void = () => {};
  /** Any press at all. Unlocks sound and moves past the title. */
  onPress: () => void = () => {};
  ringReady = false;
  private readonly gesture = new Gesture();
  private pointer: number | null = null;
  private readonly touches = new Set<number>();
  private readonly at = { x: 0, y: 0 };
  private readonly anchor = { x: 0, y: 0 };
  private readonly keys = new Set<string>();
  private mouseBrace = false;
  private padBrace = false;
  private readonly padHold = { x: 0, y: 0 };
  private flicked = false;
  private readonly padWas: boolean[] = [];

  constructor(private readonly el: HTMLElement) {
    el.addEventListener('pointerdown', this.down);
    el.addEventListener('pointermove', this.move);
    el.addEventListener('pointerup', this.up);
    el.addEventListener('pointercancel', this.up);
    el.addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('keydown', this.key);
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => this.release());
  }

  get brace(): boolean {
    return this.mouseBrace || this.padBrace || this.touches.size >= 2 || this.keys.has('Space');
  }

  /** Direction being pushed right now, for the clash. */
  get hold(): Dir {
    for (const k of this.keys) if (PUSH[k]) return PUSH[k];
    if (Math.hypot(this.padHold.x, this.padHold.y) > 0.4) return this.padHold;
    if (this.pointer !== null) {
      const dx = this.at.x - this.anchor.x, dy = this.at.y - this.anchor.y;
      const l = Math.hypot(dx, dy);
      if (l > 16) return { x: dx / l, y: -dy / l };
    }
    return ZERO;
  }

  /** Measure pushes from where the pointer is now. */
  anchorHold(): void {
    this.anchor.x = this.at.x;
    this.anchor.y = this.at.y;
  }

  release(): void {
    this.keys.clear();
    this.touches.clear();
    this.mouseBrace = false;
    this.pointer = null;
    this.gesture.cancel();
  }

  private readonly down = (e: PointerEvent) => {
    this.onPress();
    this.el.setPointerCapture(e.pointerId);
    if (e.pointerType === 'touch') {
      this.touches.add(e.pointerId);
      if (this.touches.size >= 2) { this.gesture.cancel(); return; }
    }
    // With a mouse, a second button raises the event on pointermove; see `move`.
    if (e.button === 2) { this.mouseBrace = true; return; }
    this.startPath(e);
  };

  private startPath(e: PointerEvent): void {
    this.pointer = e.pointerId;
    this.at.x = this.anchor.x = e.clientX;
    this.at.y = this.anchor.y = e.clientY;
    this.gesture.scale = Math.max(0.55, Math.min(innerWidth, innerHeight) / 720);
    this.gesture.ringReady = this.ringReady;
    this.gesture.begin(e.clientX, e.clientY, e.timeStamp);
  }

  private readonly move = (e: PointerEvent) => {
    if (e.pointerType === 'mouse') {
      this.mouseBrace = (e.buttons & 2) !== 0;
      if (e.buttons & 1 && this.pointer === null) this.startPath(e);
      else if (!(e.buttons & 1) && this.pointer !== null) { this.pointer = null; this.gesture.end(e.timeStamp); }
    }
    if (e.pointerId !== this.pointer) return;
    this.at.x = e.clientX;
    this.at.y = e.clientY;
    const path = e.getCoalescedEvents?.() ?? [];
    for (const p of path.length ? path : [e]) {
      const i = this.gesture.move(p.clientX, p.clientY, p.timeStamp);
      if (i) this.onIntent(i);
    }
  };

  private readonly up = (e: PointerEvent) => {
    this.touches.delete(e.pointerId);
    if (e.pointerType === 'mouse' && e.button === 2) this.mouseBrace = false;
    if (e.pointerId !== this.pointer) return;
    this.pointer = null;
    if (!this.gesture.end(e.timeStamp)) return;
    const x = e.clientX / innerWidth;
    if (x < 0.3) this.onIntent({ type: 'step', side: -1 });
    else if (x > 0.7) this.onIntent({ type: 'step', side: 1 });
  };

  private readonly key = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement).closest?.('input, select, textarea') || e.ctrlKey || e.metaKey) return;
    if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault();
    if (e.repeat) return;
    this.keys.add(e.code);
    if (e.code !== 'Backquote') this.onPress();
    const i = KEYS[e.code];
    if (i) this.onIntent(i);
  };

  /** Gamepads have no events, so read them every frame. */
  poll(): void {
    const pad = navigator.getGamepads?.().find((p) => p?.connected);
    if (!pad) { this.padBrace = false; this.padHold.x = this.padHold.y = 0; return; }
    const on = (i: number) => pad.buttons[i]?.pressed ?? false;
    const hit = (i: number) => on(i) && !this.padWas[i];
    const rx = pad.axes[2] ?? 0, ry = -(pad.axes[3] ?? 0);
    const len = Math.hypot(rx, ry);
    this.padHold.x = rx; this.padHold.y = ry;
    if (len > 0.6 && !this.flicked) {
      this.flicked = true;
      this.onIntent({ type: 'swipe', dir: { x: rx / len, y: ry / len } });
    } else if (len < 0.35) this.flicked = false;
    if (hit(0) && Math.abs(pad.axes[0]) > 0.3) this.onIntent({ type: 'step', side: pad.axes[0] < 0 ? -1 : 1 });
    if (hit(7)) this.onIntent({ type: 'hook' });
    if ((hit(5) && on(4)) || (hit(4) && on(5))) this.onIntent({ type: 'ring' });
    this.padBrace = on(4) && !on(5);
    for (let i = 0; i < pad.buttons.length; i++) {
      if (hit(i)) this.onPress();
      this.padWas[i] = on(i);
    }
  }
}
