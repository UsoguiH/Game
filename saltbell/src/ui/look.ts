import type * as THREE from 'three';
import type { Look, LookView } from '../look/look';
import type { LookSettings } from '../look/post';

const $ = (id: string) => document.getElementById(id)!;
const LAYERS: [keyof LookSettings, string][] = [
  ['fog', 'Fog and shafts'], ['ao', 'Contact shadow'], ['motionBlur', 'Motion blur'], ['dof', 'Focus'], ['bloom', 'Bloom'], ['grade', 'Colour grade'], ['grain', 'Grain and vignette'],
];

/** Opens, draws and closes the look test. Its code and pictures load only when asked for. */
export class LookScreen {
  open = false;
  look: Look | null = null;
  readonly stats = { frame: 16, calls: 0, triangles: 0, scale: 1 };
  private id = 0;
  private last = 0;
  private slow = 0;
  private settled = false;
  private before = 0;
  private numbers: HTMLElement | null = null;

  constructor(private readonly gl: THREE.WebGLRenderer, private readonly phone: boolean, private readonly changed: (open: boolean) => void) {
    $('lookOpen').addEventListener('click', () => { location.hash = 'look'; });
    $('lookClose').addEventListener('click', () => { location.hash = ''; });
    $('lookMore').addEventListener('click', () => {
      const p = $('lookPanel');
      p.hidden = !p.hidden;
      $('lookMore').setAttribute('aria-expanded', String(!p.hidden));
    });
    for (const b of document.querySelectorAll<HTMLElement>('[data-view]')) b.addEventListener('click', () => this.setView(b.dataset.view as LookView));
    const follow = () => { if ((location.hash === '#look') !== this.open) void (location.hash === '#look' ? this.show() : this.hide()); };
    addEventListener('hashchange', follow);
    queueMicrotask(follow);
  }

  setView(v: LookView): void {
    this.look?.setView(v);
    for (const b of document.querySelectorAll<HTMLElement>('[data-view]')) b.setAttribute('aria-pressed', String(b.dataset.view === v));
  }

  private async show(): Promise<void> {
    this.open = true;
    this.changed(true);
    if (!this.look) {
      const bar = $('lookDone') as HTMLProgressElement;
      bar.value = 0;
      bar.hidden = false;
      $('lookSay').textContent = 'Loading The Ribs';
      $('lookLoad').hidden = false;
      let look: Look | null = null;
      try {
        const { Look } = await import('../look/look');
        look = new Look(this.gl, this.phone);
        await look.load((v) => { bar.value = v; });
        this.look = look;
      } catch (e) {
        console.error(e);
        look?.dispose();
        bar.hidden = true;
        $('lookSay').textContent = 'The look test did not load. Go back and try again.';
        if (this.open) $('look').hidden = false;
        return;
      }
      this.buildPanel();
    }
    if (!this.open) return;                 // Closed while loading.
    $('lookLoad').hidden = true;
    $('look').hidden = false;
    this.resize();
    this.pause(false);
  }

  private hide(): void {
    this.open = false;
    this.pause(true);
    $('look').hidden = true;
    $('lookLoad').hidden = true;
    this.changed(false);
  }

  pause(on: boolean): void {
    cancelAnimationFrame(this.id);
    if (on || !this.look || !this.open) return;
    this.last = performance.now();
    this.id = requestAnimationFrame(this.run);
  }

  restore(): void { this.look?.restore(); this.pause(false); }

  resize(): void {
    if (!this.open || !this.look) return;
    const ratio = Math.min(devicePixelRatio, this.phone ? 1.25 : 1.5) * this.stats.scale;
    this.gl.setPixelRatio(ratio);
    this.gl.setSize(innerWidth, innerHeight, false);
    this.look.resize(innerWidth, innerHeight, ratio);
  }

  private readonly run = (now: number) => {
    this.id = requestAnimationFrame(this.run);
    const ms = Math.min(100, Math.max(1, now - this.last)), s = this.stats, info = this.gl.info.render;
    this.last = now;
    this.look!.frame(ms);
    s.frame += (ms - s.frame) * 0.05;
    s.calls = info.calls;
    s.triangles = info.triangles;
    if (this.numbers && !$('lookPanel').hidden) this.numbers.textContent = `${s.frame.toFixed(1)} ms, ${s.calls} draws, ${(s.triangles / 1000).toFixed(0)}k triangles, ${Math.round(s.scale * 100)}% size`;
    // Fewer pixels before fewer effects, and put them back if they were not the problem.
    this.slow = s.frame > 18.5 ? this.slow + 1 : 0;
    if (this.slow > 90 && !this.settled) {
      this.slow = 0;
      if (s.scale < 1 && s.frame > this.before * 0.96) { s.scale = Math.min(1, s.scale + 0.1); this.settled = true; }
      else if (s.scale > 0.55) { this.before = s.frame; s.scale -= 0.1; } else this.settled = true;
      this.resize();
    }
  };

  private buildPanel(): void {
    const p = $('lookPanel'), set = this.look!.settings;
    p.replaceChildren();
    for (const [key, name] of LAYERS) {
      const l = document.createElement('label'), i = document.createElement('input');
      i.type = 'checkbox';
      i.checked = Boolean(set[key]);
      i.addEventListener('change', () => { (set as unknown as Record<string, unknown>)[key] = i.checked; });
      l.append(name, i);
      p.append(l);
    }
    for (const [key, name, min, max] of [['fogDensity', 'Fog amount', 0, 2.5], ['exposure', 'Exposure', 0.4, 2]] as const) {
      const l = document.createElement('label'), i = document.createElement('input');
      Object.assign(i, { type: 'range', min: String(min), max: String(max), step: '0.05' });
      i.value = String(set[key]);
      i.addEventListener('input', () => { set[key] = Number(i.value); });
      l.append(name, i);
      p.append(l);
    }
    this.numbers = document.createElement('p');
    p.append(this.numbers);
  }
}
