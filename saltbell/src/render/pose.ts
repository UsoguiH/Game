import type { Duel } from '../combat/duel';
import { clamp, easeOut, lerp } from '../combat/math';
import type { Fighter, Swing } from '../combat/types';

/**
 * A whole-body pose in the fighter's own frame: R to its right, U up, F toward the opponent.
 * Angles in degrees. The weapon is a pivot (front hand) and a shaft direction toward the blade.
 */
export interface Pose {
  hipR: number; hipU: number; hipF: number;
  lean: number; side: number; twist: number; nod: number;
  gripR: number; gripU: number; gripF: number;
  dirR: number; dirU: number; dirF: number;
  /** Extra reach of the front foot. */
  stride: number;
}

export const makePose = (): Pose => ({
  hipR: 0, hipU: 0.9, hipF: 0, lean: 5, side: 0, twist: 0, nod: 0,
  gripR: 0.1, gripU: 1.1, gripF: 0.4, dirR: 0, dirU: 0.4, dirF: 0.9, stride: 0,
});

const KEYS = Object.keys(makePose()) as (keyof Pose)[];

export function copyPose(from: Pose, to: Pose): void {
  for (const k of KEYS) to[k] = from[k];
}

/** Blend, taking the blade around the front of the body when the two directions oppose. */
export function mixPose(a: Pose, b: Pose, t: number, out: Pose): void {
  const dot = a.dirR * b.dirR + a.dirU * b.dirU + a.dirF * b.dirF;
  const arc = dot < 0.3 ? Math.sin(Math.PI * t) * (0.3 - dot) : 0;
  for (const k of KEYS) out[k] = lerp(a[k], b[k], t);
  out.dirF += arc * 0.7;
  out.dirU += arc * 0.35;
  const l = Math.hypot(out.dirR, out.dirU, out.dirF) || 1;
  out.dirR /= l; out.dirU /= l; out.dirF /= l;
}

function put(p: Pose, v: Partial<Pose>): void {
  Object.assign(p, v);
}

const D = Math.PI / 180;

/**
 * The heart of the readability. `theta` runs along the blade's arc: negative is wound up on the
 * far side of the path, 0 is contact straight ahead, positive is follow-through.
 */
function arcPose(px: number, py: number, theta: number, weight: number, p: Pose): void {
  const k = clamp(theta / 100, -1.25, 1.1);
  const back = Math.max(0, -k), through = Math.max(0, k), near = Math.max(0, 1 - Math.abs(k));
  const s = Math.sin(theta * D), c = Math.cos(theta * D);
  const v = Math.abs(py);
  p.dirF = c;
  p.dirR = px * s;
  p.dirU = py * s + (0.1 + back * 0.34) * (1 - v);
  p.gripR = 0.05 + px * k * 0.34 + v * 0.2;
  p.gripU = 1.14 + py * k * (py < 0 ? 0.5 : 0.3) * (k > 0 ? 0.7 : 1);
  p.gripF = 0.32 + near * 0.26 - back * 0.14;
  p.twist = px * k * 58 + v * k * 24;
  p.side = px * k * 10;
  p.nod = 0;
  p.hipR = px * k * 0.05;
  p.hipF = -0.16 * back * weight + 0.16 * near + 0.1 * through;
  p.hipU = 0.88 - 0.05 * near;
  p.lean = 6 + 12 * near;
  p.stride = 0.24 * near + 0.18 * through;
  if (py < 0) { // Overhead: tall and open, then folded over the blade.
    p.hipU += 0.06 * back - 0.16 * through;
    p.lean += -22 * back * weight + 26 * through;
  } else if (py > 0) { // Rising: coiled low with the blade dragged behind, then tall.
    p.hipU += -0.24 * back * Math.min(1.15, weight) + 0.08 * through;
    p.lean += 24 * back - 14 * through;
  } else {
    p.hipU -= 0.07 * back * weight;
  }
}

function guard(f: Fighter, time: number, p: Pose): void {
  const breath = Math.sin(time * 1.7 + (f.id === 'enemy' ? 1.3 : 0));
  const weak = 1 - f.footing / 100;
  // Footing is never shown as a number: the stance sinks and starts to sway.
  const sway = Math.sin(time * 3.1) * weak * 7;
  if (f.id === 'player') {
    put(p, {
      hipR: 0, hipU: 0.87, hipF: 0, lean: 9, side: 2, twist: 24, nod: 0,
      gripR: 0.02, gripU: 0.98, gripF: 0.36, dirR: 0.04, dirU: 0.1, dirF: 0.99, stride: 0,
    });
  } else {
    put(p, {
      hipR: 0, hipU: 0.88, hipF: 0, lean: 6, side: 0, twist: 14, nod: 6,
      gripR: 0.1, gripU: 1.1, gripF: 0.36, dirR: -0.14, dirU: 0.84, dirF: 0.52, stride: 0,
    });
  }
  p.gripU += breath * 0.013 - weak * 0.1;
  p.hipU += breath * 0.006 - weak * 0.1;
  p.lean += breath * 0.7 + weak * 11;
  p.side += sway;
  p.dirU -= weak * 0.18;
}

/** Remembers what a fighter was doing, so states can flow out of one another. */
export class Poser {
  readonly out = makePose();
  private readonly from = makePose();
  private readonly aim = makePose();
  private key: unknown = null;
  private keySwing: Swing | null = null;
  private last: Swing | null = null;
  /** Real milliseconds since the last change. Runs on through hit-stop, so a parry snaps into place. */
  private since = 0;

  /** `t` is the interpolated time in the current state, `dt` real seconds. */
  update(duel: Duel, f: Fighter, t: number, time: number, dt: number): Pose {
    if (f.swing) this.last = f.swing;
    this.since += dt * 1000;
    // A strike continues its wind-up, so it does not restart the blend.
    const key = f.state === 'strike' ? 'windup' : `${f.state}:${f.why}`;
    if (key !== this.key || (f.swing && f.swing !== this.keySwing)) {
      this.key = key;
      this.keySwing = f.swing;
      this.since = 0;
      copyPose(this.out, this.from);
    }
    const p = this.aim;
    const own = f.id === 'player' ? 1 : -1;
    const s = this.last;
    const px = s ? s.path.x * own : 0, py = s ? s.path.y : 0;
    const player = f.id === 'player';
    let blend = 1;

    switch (f.state) {
      case 'windup':
      case 'strike': {
        const sw = f.swing!;
        if (sw.kind === 'hook') blend = this.hook(sw, f.state === 'strike' ? sw.windup + t : t, p);
        else if (sw.kind === 'ring') blend = this.ring(f.state === 'strike' ? sw.windup + t : t, sw.windup, p);
        else {
          const heavy = sw.kind === 'heavy';
          // The camera looks across the line, so a blade wound up on the player's left would point
          // straight away from it. Hold that one further forward and it stays in plain sight.
          const start = player ? -80 : py < 0 ? -138 : py === 0 && px < 0 ? -84 : heavy ? -122 : -112;
          let theta: number;
          if (f.state === 'windup') {
            const u = clamp(t / sw.windup, 0, 1);
            // The last coil before the blade goes is the tell to time against.
            const coil = player ? 0 : clamp((u - 0.76) / 0.24, 0, 1);
            theta = start - 14 * coil * coil;
            blend = player ? easeOut(u) : easeOut(clamp(u / (heavy ? 0.55 : 0.6), 0, 1));
          } else {
            const v = clamp(t / sw.contact, 0, 1);
            theta = sw.resolved
              ? lerp(0, 60, clamp((t - sw.contact) / 40, 0, 1))
              : lerp(player ? start : start - 14, 0, v ** 1.5);
          }
          arcPose(px, py, theta, heavy ? 1.35 : 1, p);
          if (heavy && f.state === 'windup' && t > sw.windup * 0.5) p.gripR += Math.sin(time * 70) * 0.006;
        }
        break;
      }
      case 'recover': {
        const total = f.dur;
        switch (f.why) {
          case 'swing': {
            if (s?.kind === 'hook') {
              guard(f, time, p);
              const pull = 1 - clamp(t / total, 0, 1);
              p.gripF -= 0.25 * pull; p.lean -= 24 * pull; p.hipF -= 0.2 * pull;
              blend = easeOut(clamp(t / 140, 0, 1));
              break;
            }
            if (s?.kind === 'ring') { guard(f, time, p); blend = clamp(t / total, 0, 1); break; }
            const heavy = s?.kind === 'heavy';
            const end = py < 0 ? 62 : 104;
            const rest = clamp((t / total - 0.42) / 0.58, 0, 1);
            const theta = lerp(60, end, easeOut(clamp(t / 130, 0, 1)));
            arcPose(px, py, theta, heavy ? 1.35 : 1, p);
            if (rest > 0) {
              const g = this.scratch;
              guard(f, time, g);
              mixPose(p, g, rest * rest * (3 - 2 * rest), p);
            }
            blend = clamp(t / 45, 0, 1);
            break;
          }
          case 'parried':
          case 'blocked': {
            // The blade is thrown back the way it came and the chest opens.
            const big = f.why === 'parried' ? 1 : 0.55;
            const back = easeOut(clamp(t / 170, 0, 1));
            arcPose(px, py, lerp(-48, -105 * big, back), 1, p);
            p.lean = lerp(p.lean, -20 * big, back); p.hipF = -0.2 * big * back; p.stride = -0.1 * back;
            const rest = clamp((t / total - 0.55) / 0.45, 0, 1);
            if (rest > 0) {
              const g = this.scratch;
              guard(f, time, g);
              mixPose(p, g, rest * rest * (3 - 2 * rest), p);
            }
            blend = easeOut(clamp(this.since / 55, 0, 1));
            break;
          }
          case 'hit':
          case 'clash': {
            guard(f, time, p);
            const k = 1 - easeOut(clamp(t / total, 0, 1));
            const dx = f.dir.x * own;
            p.side += dx * 24 * k; p.twist += dx * 40 * k;
            p.lean += (f.dir.y < 0 ? 26 : -24) * k;
            p.hipF -= 0.14 * k; p.hipU -= 0.08 * k;
            p.gripU -= 0.12 * k; p.dirU -= 0.4 * k;
            blend = clamp(t / 50, 0, 1);
            break;
          }
          case 'parry':
            this.parry(f, 1, time, p);
            blend = easeOut(clamp(this.since / 40, 0, 1));
            break;
          default:
            guard(f, time, p);
            blend = easeOut(clamp(t / Math.max(total, 120), 0, 1));
        }
        break;
      }
      case 'brace':
        guard(f, time, p);
        put(p, { gripR: 0.2, gripU: 1.24, gripF: 0.46, dirR: -0.86, dirU: 0.46, dirF: 0.12, lean: 13, twist: 6, stride: 0.05 });
        p.hipU -= 0.08;
        blend = easeOut(clamp(t / 70, 0, 1));
        break;
      case 'parry':
        this.parry(f, easeOut(clamp(t / 85, 0, 1)), time, p);
        blend = easeOut(clamp(t / 45, 0, 1));
        break;
      case 'step': {
        const side = f.dir.x * own;
        const k = Math.sin(Math.PI * clamp(t / f.dur, 0, 1) ** 0.7);
        guard(f, time, p);
        p.side += side * 20 * k; p.hipU -= 0.17 * k; p.lean += 8 * k; p.twist += side * -24 * k;
        p.gripU -= 0.1 * k; p.dirU -= 0.3 * k;
        blend = easeOut(clamp(t / 60, 0, 1));
        break;
      }
      case 'stagger': {
        guard(f, time, p);
        const reel = clamp(1 - t / 260, 0, 1);
        const wake = clamp((t - f.dur + 300) / 300, 0, 1);
        const w = (1 - reel) * (1 - wake);
        const g = this.scratch;
        put(g, {
          hipR: Math.sin(time * 2.3) * 0.05, hipU: 0.63, hipF: -0.08, lean: 34 + Math.sin(time * 2.9) * 4,
          side: Math.sin(time * 2.3) * 8, twist: -12, nod: 24,
          gripR: 0.22, gripU: 0.82, gripF: 0.32, dirR: 0.74, dirU: -0.45, dirF: 0.5, stride: 0.1,
        });
        mixPose(p, g, w, p);
        p.lean -= 34 * reel; p.hipF -= 0.12 * reel;
        blend = easeOut(clamp(t / 90, 0, 1));
        break;
      }
      case 'clash': {
        const c = duel.clash;
        const lean = c.value * (player ? 1 : -1);
        const shake = Math.sin(time * 55 + (player ? 0 : 2)) * 0.007;
        const cx = c.push.x * own * (0.6 - c.value * 0.5), cy = c.push.y * (0.6 - c.value * 0.5);
        put(p, {
          hipR: 0, hipU: 0.8, hipF: 0.06 + lean * 0.1, lean: 17 + lean * 10, side: cx * 16, twist: 16, nod: -4,
          gripR: 0.06 + cx * 0.26 + shake, gripU: 1.18 + cy * 0.2 + shake, gripF: 0.36,
          dirR: -0.3 + cx * 0.3, dirU: 0.86, dirF: 0.4, stride: 0.16,
        });
        blend = easeOut(clamp(t / 90, 0, 1));
        break;
      }
      case 'finisher':
        blend = this.finish(duel, f, t, time, p);
        break;
      default:
        guard(f, time, p);
        blend = easeOut(clamp(t / 170, 0, 1));
    }
    mixPose(this.from, p, blend, this.out);
    return this.out;
  }

  private readonly scratch = makePose();

  /** The shaft crosses the incoming path and drives it outward. */
  private parry(f: Fighter, k: number, time: number, p: Pose): void {
    const qx = f.dir.x * (f.id === 'player' ? 1 : -1), qy = f.dir.y;
    guard(f, time, p);
    p.lean = 12; p.hipF = 0.08;
    if (Math.abs(qx) >= Math.abs(qy)) {
      const side = Math.sign(qx);
      put(p, {
        dirR: side * 0.16, dirU: 0.93, dirF: 0.34, gripU: 1.0, gripF: 0.5,
        gripR: side * lerp(-0.1, 0.36, k), twist: side * 26 * k, side: side * 7 * k,
      });
    } else {
      const up = Math.sign(qy);
      put(p, {
        dirR: -0.92, dirU: up * 0.14, dirF: 0.36, gripR: 0.24, gripF: 0.48,
        gripU: up > 0 ? lerp(1.15, 1.62, k) : lerp(1.15, 0.74, k),
        lean: up > 0 ? 2 : 24, hipU: up > 0 ? 0.92 : 0.74, twist: 0,
      });
    }
  }

  private hook(sw: Swing, t: number, p: Pose): number {
    const k = clamp(t / (sw.windup + sw.contact), 0, 1);
    arcPose(0, -1, lerp(-70, 6, k ** 2), 1, p);
    p.gripF += 0.22 * k;
    return easeOut(clamp(t / 90, 0, 1));
  }

  private ring(t: number, windup: number, p: Pose): number {
    const k = clamp((t - windup * 0.6) / (windup * 0.6), 0, 1);
    put(p, {
      hipR: 0, hipU: lerp(0.94, 0.72, k), hipF: 0.05, lean: lerp(-6, 20, k), side: 0, twist: 0, nod: 0,
      gripR: 0.12, gripU: lerp(1.6, 0.86, k * k), gripF: 0.44, dirR: 0, dirU: 0.99, dirF: 0.1, stride: 0.1,
    });
    return easeOut(clamp(t / 90, 0, 1));
  }

  private finish(duel: Duel, f: Fighter, t: number, time: number, p: Pose): number {
    if (duel.winner !== f.id) {
      const k = easeOut(clamp((t - 120) / 700, 0, 1));
      put(p, {
        hipR: 0, hipU: lerp(0.84, 0.38, k), hipF: -0.05, lean: lerp(-18, 46, k), side: 6 * k, twist: 10, nod: 34 * k,
        gripR: 0.3, gripU: lerp(0.9, 0.34, k), gripF: 0.3, dirR: 0.72, dirU: -0.12, dirF: 0.68, stride: 0.1,
      });
      return easeOut(clamp(t / 160, 0, 1));
    }
    // One ending for each part of the circle.
    const own = f.id === 'player' ? 1 : -1;
    const [px, py] = duel.finisher === 'centre' ? [0, -1] : duel.finisher === 'left' ? [-1 * own, 0] : [0, 1];
    const sweep = clamp((t - 60) / 260, 0, 1);
    arcPose(px, py, lerp(-120, py < 0 ? 58 : 100, sweep * sweep * (3 - 2 * sweep)), 1.2, p);
    const rest = clamp((t - 700) / 700, 0, 1);
    if (rest > 0) {
      const g = this.scratch;
      guard(f, time, g);
      g.hipU = 0.92; g.lean = 1;
      g.dirR = 0.1; g.dirU = 0.96; g.dirF = 0.2; g.gripU = 1.12;
      mixPose(p, g, easeOut(rest), p);
    }
    return easeOut(clamp(t / 70, 0, 1));
  }
}
