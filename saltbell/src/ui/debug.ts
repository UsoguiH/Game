import type { Warden } from '../ai/warden';
import { netwarden } from '../ai/netwarden';
import type { Duel } from '../combat/duel';
import { defaults, resetTuning, tuning } from '../tuning';
import type { Tuning } from '../tuning';

/** Switches the panel owns. main.ts reads them each frame. */
export interface Options {
  easy: boolean;
  reducedShake: boolean;
  reducedFlash: boolean;
  enemyActive: boolean;
  only: string;
  /** Phase the duel starts in. */
  phase: number;
  unhurt: boolean;
  bot: boolean;
  showWindow: boolean;
  volume: number;
}

export interface Stats { frame: number; worst: number; calls: number; triangles: number; latency: number; scale: number }

export class DebugPanel {
  private readonly panel = document.getElementById('panel')!;
  private readonly toggle = document.getElementById('panelToggle')!;
  /** Opened from the pause sheet; closing it goes back there. */
  onClose: () => void = () => {};
  private readonly read = document.createElement('pre');
  private readonly numbers: { input: HTMLInputElement; group: keyof Tuning; key: string }[] = [];
  private readonly boxes = new Map<string, HTMLInputElement>();
  private next = 0;
  private volume: HTMLInputElement | null = null;

  constructor(readonly options: Options, private readonly changed: () => void, private readonly restart: () => void) {
    this.toggle.addEventListener('click', () => this.open(false));
    addEventListener('keydown', (e) => { if (e.code === 'Backquote') this.open(this.panel.hidden !== false); });
    this.build();
  }

  /** Puts the whole panel away while another screen is up. */
  hide(): void { this.open(false); }

  open(on: boolean): void {
    const was = !this.panel.hidden;
    this.panel.hidden = this.toggle.hidden = !on;
    if (was && !on) this.onClose();
  }

  /** Reflect a switch changed elsewhere, such as on the title screen. */
  sync(): void {
    if (this.volume) this.volume.value = String(this.options.volume);
    for (const [k, box] of this.boxes) box.checked = Boolean(this.options[k as keyof Options]);
  }

  private heading(text: string): void {
    const h = document.createElement('h2');
    h.textContent = text;
    this.panel.append(h);
  }

  private check(key: keyof Options, text: string): void {
    const l = document.createElement('label'), i = document.createElement('input');
    i.type = 'checkbox';
    i.checked = Boolean(this.options[key]);
    i.addEventListener('change', () => { (this.options[key] as boolean) = i.checked; i.blur(); this.changed(); });
    l.append(text, i);
    this.boxes.set(key, i);
    this.panel.append(l);
  }

  private button(text: string, act: (b: HTMLButtonElement) => void, to: HTMLElement): void {
    const b = document.createElement('button');
    b.textContent = text;
    b.addEventListener('click', () => { act(b); b.blur(); });
    to.append(b);
  }

  private build(): void {
    this.heading('Now');
    this.panel.append(this.read);

    this.heading('Practice');
    const l = document.createElement('label'), s = document.createElement('select');
    s.append(new Option('Any', ''), ...netwarden.attacks.map((a) => new Option(a.id, a.id)));
    s.addEventListener('change', () => { this.options.only = s.value; s.blur(); this.changed(); });
    l.append('Enemy attack', s);
    this.panel.append(l);
    const pl = document.createElement('label'), ps = document.createElement('select');
    ps.append(...[1, 2, 3].map((n) => new Option(String(n), String(n))));
    ps.addEventListener('change', () => { this.options.phase = +ps.value; ps.blur(); this.restart(); });
    pl.append('Start in phase', ps);
    this.panel.append(pl);
    this.check('enemyActive', 'Enemy fights');
    this.check('unhurt', 'Take no damage');
    this.check('showWindow', 'Light the blade in the parry window');
    this.check('bot', 'Let the computer play');
    const row = document.createElement('div');
    row.className = 'row';
    this.button('Restart duel', this.restart, row);
    this.panel.append(row);

    this.heading('Options');
    this.check('easy', 'Easier parries');
    this.check('reducedShake', 'Reduced shake');
    this.check('reducedFlash', 'Reduced flashes');
    const vl = document.createElement('label'), v = document.createElement('input');
    v.type = 'range'; v.min = '0'; v.max = '1'; v.step = '0.05'; v.value = String(this.options.volume);
    v.addEventListener('input', () => { this.options.volume = +v.value; this.changed(); });
    this.volume = v;
    vl.append('Volume', v);
    this.panel.append(vl);

    this.heading('Numbers');
    for (const group of Object.keys(defaults) as (keyof Tuning)[]) {
      const box = document.createElement('details'), sum = document.createElement('summary');
      sum.textContent = group;
      box.append(sum);
      for (const key of Object.keys(defaults[group])) {
        const values = tuning[group] as Record<string, number>, base = (defaults[group] as Record<string, number>)[key];
        const label = document.createElement('label'), i = document.createElement('input');
        i.type = 'number';
        i.step = String(base >= 10 ? 5 : 0.05);
        i.value = String(values[key]);
        i.addEventListener('input', () => {
          if (i.value === '' || !Number.isFinite(+i.value)) return;
          values[key] = +i.value;
          i.classList.toggle('changed', +i.value !== base);
        });
        label.append(key.replace(/[A-Z]/g, (c) => ` ${c.toLowerCase()}`), i);
        box.append(label);
        this.numbers.push({ input: i, group, key });
      }
      this.panel.append(box);
    }
    const row2 = document.createElement('div');
    row2.className = 'row';
    this.button('Copy numbers', (b) => {
      navigator.clipboard.writeText(JSON.stringify(tuning, null, 2)).then(() => (b.textContent = 'Copied'), () => (b.textContent = 'Copy was refused'));
      setTimeout(() => (b.textContent = 'Copy numbers'), 1500);
    }, row2);
    this.button('Reset numbers', () => {
      resetTuning();
      for (const n of this.numbers) {
        n.input.value = String((tuning[n.group] as Record<string, number>)[n.key]);
        n.input.classList.remove('changed');
      }
    }, row2);
    this.panel.append(row2);
  }

  update(d: Duel, w: Warden, s: Stats, now: number): void {
    if (this.panel.hidden || now < this.next) return;
    this.next = now + 100;
    const f = (x: Duel['player']) => `${x.state}${x.state === 'recover' ? ` (${x.why})` : ''} ${Math.round(x.t)} ms`;
    const j = d.judgement, h = w.habits, pc = (v: number) => `${Math.round(v * 100)}%`;
    this.read.textContent = [
      `Player  ${f(d.player)}`,
      `  health ${Math.ceil(d.player.health)}  guard ${d.guard}, meter ${Math.round(d.meter * 100)}%`,
      `Warden  ${f(d.enemy)}`,
      `  health ${Math.ceil(d.enemy.health)}  balance ${Math.round(d.enemy.poise)}`,
      `  phase ${w.phase}, attack ${w.last || 'none yet'}`,
      `  sees parry ${pc(h.parry)} early ${pc(h.early)} dodge ${pc(h.dodge)}`,
      `       brace ${pc(h.brace)} cut ${pc(h.cut)}`,
      `Answer  ${j.text || 'none yet'}`,
      ...(j.offset !== null ? [`  window ${d.parryWindow} ms, you ${Math.round(j.offset)} ms`] : []),
      `Frame   ${s.frame.toFixed(1)} ms, worst ${s.worst.toFixed(0)}`,
      `Input   ${s.latency.toFixed(0)} ms to drawn frame`,
      `Draws   ${s.calls}, triangles ${(s.triangles / 1000).toFixed(0)}k, scale ${s.scale.toFixed(2)}`,
    ].join('\n');
  }
}
