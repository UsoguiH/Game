import type { Dir, Intent } from '../combat/types';
import { Gesture, isTrough } from './gestures';

const swipe = (x: number, y: number): Intent => ({ type: 'swipe', dir: { x, y } });
const KEYS: Record<string, Intent> = {
  ArrowLeft: swipe(-1, 0), ArrowRight: swipe(1, 0), ArrowUp: swipe(0, 1), ArrowDown: swipe(0, -1),
  KeyA: { type: 'dodge', side: -1 }, KeyD: { type: 'dodge', side: 1 }, KeyR: { type: 'super' }, Space: { type: 'tap' },
};
/** Buttons on the screen that act in the fight. */
export interface Buttons { left: HTMLElement; right: HTMLElement; shield: HTMLElement; super: HTMLElement; spell: HTMLElement; pause: HTMLElement }

/** Mouse, touch, keyboard, gamepad and the buttons on the screen, all reduced to the same few intents. */
export class Input {
  onIntent: (i: Intent) => void = () => {};
  /** Any press at all. Unlocks sound and moves past the title. */
  onPress: () => void = () => {};
  /** The spell button: opens the drawing, or finishes it for you. */
  onSpell: () => void = () => {};
  onPause: () => void = () => {};
  /** While the spell is being drawn: the stroke so far, then whether it was right. */
  onStroke: (path: readonly { x: number; y: number }[]) => void = () => {};
  onGlyph: (right: boolean) => void = () => {};
  drawing = false;
  private readonly gesture = new Gesture();
  private pointer: number | null = null;
  private stroke: { x: number; y: number }[] | null = null;
  private readonly keys = new Set<string>();
  private readonly holding = new Set<number>();
  private mouseBrace = false;
  private padBrace = false;
  private flicked = false;
  private leaned = false;
  private readonly padWas: boolean[] = [];

  constructor(private readonly el: HTMLElement, buttons: Buttons) {
    el.addEventListener('pointerdown', this.down);
    el.addEventListener('pointermove', this.move);
    el.addEventListener('pointerup', this.up);
    el.addEventListener('pointercancel', this.up);
    el.addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('keydown', this.key);
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => this.release());
    // They act on the way down: waiting for the finger to lift would cost the dodge.
    const press = (b: HTMLElement, act: () => void) => {
      b.addEventListener('pointerdown', (e) => { if (e.button) return; e.preventDefault(); this.onPress(); act(); });
      b.addEventListener('click', (e) => { if (e.detail === 0) act(); });      // From the keyboard or a screen reader.
      b.addEventListener('contextmenu', (e) => e.preventDefault());
    };
    press(buttons.left, () => this.onIntent({ type: 'dodge', side: -1 }));
    press(buttons.right, () => this.onIntent({ type: 'dodge', side: 1 }));
    press(buttons.super, () => this.onIntent({ type: 'super' }));
    press(buttons.spell, () => this.onSpell());
    buttons.pause.addEventListener('click', () => this.onPause());
    const s = buttons.shield;
    s.addEventListener('pointerdown', (e) => { if (e.button) return; e.preventDefault(); this.onPress(); s.setPointerCapture(e.pointerId); this.holding.add(e.pointerId); });
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) s.addEventListener(n, (e) => this.holding.delete(e.pointerId));
    s.addEventListener('contextmenu', (e) => e.preventDefault());
  }

  get brace(): boolean {
    return this.mouseBrace || this.padBrace || this.holding.size > 0 || this.keys.has('Space');
  }

  /** A stroke of the mark is under way. */
  get tracing(): boolean { return this.stroke !== null; }

  release(): void {
    this.keys.clear();
    this.holding.clear();
    this.mouseBrace = false;
    this.pointer = null;
    this.stroke = null;
    this.gesture.end();
  }

  private readonly down = (e: PointerEvent) => {
    this.onPress();
    this.el.setPointerCapture(e.pointerId);
    // With a mouse, a second button raises the event on pointermove; see `move`.
    if (e.button === 2) { this.mouseBrace = true; return; }
    this.onIntent({ type: 'tap' });
    this.startPath(e);
  };

  private get scale(): number { return Math.max(0.55, Math.min(innerWidth, innerHeight) / 720); }

  private startPath(e: PointerEvent): void {
    this.pointer = e.pointerId;
    if (this.drawing) { this.stroke = [{ x: e.clientX, y: e.clientY }]; return; }
    this.gesture.scale = this.scale;
    this.gesture.begin(e.clientX, e.clientY);
  }

  private readonly move = (e: PointerEvent) => {
    if (e.pointerType === 'mouse') {
      this.mouseBrace = (e.buttons & 2) !== 0;
      if (e.buttons & 1 && this.pointer === null) this.startPath(e);
      else if (!(e.buttons & 1) && this.pointer !== null) this.finish();
    }
    if (e.pointerId !== this.pointer) return;
    const path = e.getCoalescedEvents?.() ?? [];
    for (const p of path.length ? path : [e]) {
      if (this.stroke) { this.stroke.push({ x: p.clientX, y: p.clientY }); continue; }
      const i = this.gesture.move(p.clientX, p.clientY);
      if (i) this.onIntent(i);
    }
    if (this.stroke) this.onStroke(this.stroke);
  };

  private readonly up = (e: PointerEvent) => {
    if (e.pointerType === 'mouse' && e.button === 2) this.mouseBrace = false;
    if (e.pointerId === this.pointer) this.finish();
  };

  private finish(): void {
    this.pointer = null;
    this.gesture.end();
    const s = this.stroke;
    this.stroke = null;
    if (s && this.drawing && s.length > 2) this.onGlyph(isTrough(s, this.scale));
  }

  private readonly key = (e: KeyboardEvent) => {
    const on = e.target as HTMLElement;
    if (on.closest?.('input, select, textarea') || e.ctrlKey || e.metaKey) return;
    if (e.code === 'Escape' || e.code === 'KeyP') { if (!e.repeat) this.onPause(); return; }
    // A focused button keeps Space and Enter for itself, except on the fight screen.
    if (on.closest?.('button') && !on.closest('#hud') && (e.code === 'Space' || e.code === 'Enter')) return;
    if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault();
    if (e.repeat) return;
    this.keys.add(e.code);
    if (e.code !== 'Backquote') this.onPress();
    if (e.code === 'KeyQ') this.onSpell();
    const i = KEYS[e.code];
    if (i) this.onIntent(i);
  };

  /** Gamepads have no events, so read them every frame. */
  poll(): void {
    const pad = navigator.getGamepads?.().find((p) => p?.connected);
    if (!pad) { this.padBrace = false; return; }
    const on = (i: number) => pad.buttons[i]?.pressed ?? false;
    const hit = (i: number) => on(i) && !this.padWas[i];
    const rx = pad.axes[2] ?? 0, ry = -(pad.axes[3] ?? 0), len = Math.hypot(rx, ry), lx = pad.axes[0] ?? 0;
    if (len > 0.6 && !this.flicked) {
      this.flicked = true;
      this.onIntent({ type: 'swipe', dir: { x: rx / len, y: ry / len } as Dir });
    } else if (len < 0.35) this.flicked = false;
    const side = hit(14) ? -1 : hit(15) ? 1 : Math.abs(lx) > 0.65 && !this.leaned ? (lx < 0 ? -1 : 1) : 0;
    this.leaned = Math.abs(lx) > (this.leaned ? 0.35 : 0.65);
    if (side) this.onIntent({ type: 'dodge', side: side as -1 | 1 });
    if (hit(0) || hit(2)) this.onIntent({ type: 'tap' });
    if (hit(3)) this.onIntent({ type: 'super' });
    if (hit(1)) this.onSpell();
    if (hit(9)) this.onPause();
    this.padBrace = on(4) || on(6);
    for (let i = 0; i < pad.buttons.length; i++) {
      if (hit(i)) this.onPress();
      this.padWas[i] = on(i);
    }
  }
}
