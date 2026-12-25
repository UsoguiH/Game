import type { Duel } from '../combat/duel';
import type { Fighter } from '../combat/types';

const $ = <T extends Element = HTMLElement>(id: string) => document.getElementById(id) as unknown as T;
type Tone = 'good' | 'bad';

/** One health bar: what is left, and the piece just lost, which stays lit for a moment and then drains. */
class Bar {
  private readonly left: HTMLElement;
  private readonly lost: HTMLElement;
  private readonly text: HTMLElement;
  private shown = NaN;
  private ghost = 1;
  private hold = 0;
  private drawn = '';
  constructor(readonly box: HTMLElement) {
    this.left = box.querySelector('.left')!;
    this.lost = box.querySelector('.lost')!;
    this.text = box.querySelector('b')!;
  }
  reset(): void { this.shown = NaN; }
  update(f: Fighter, dt: number): void {
    const k = f.health / f.maxHealth;
    if (Number.isNaN(this.shown)) { this.shown = f.health; this.ghost = k; }
    if (f.health < this.shown - 0.5 && this.ghost - k > 0.004 && this.hold <= 0) this.hold = 0.45;
    // The number runs down to where it belongs.
    this.shown += (f.health - this.shown) * (1 - Math.exp(-dt * 16));
    if (Math.abs(this.shown - f.health) < 0.6) this.shown = f.health;
    if ((this.hold -= dt) <= 0) this.ghost = Math.max(k, this.ghost - dt * 0.35);
    const key = `${k.toFixed(4)}|${this.ghost.toFixed(4)}|${Math.ceil(this.shown)}`;
    if (key === this.drawn) return;
    this.drawn = key;
    this.left.style.transform = `scaleX(${k})`;
    this.lost.style.transform = `scaleX(${this.ghost})`;
    this.text.textContent = String(Math.ceil(this.shown));
    this.box.classList.toggle('low', k <= 0.25);
  }
}

/** Liquid in a glass: full when it is ready to use. */
class Orb {
  private drawn = '';
  private readonly liquid: SVGElement;
  constructor(readonly box: HTMLElement) { this.liquid = box.querySelector('.liquid')!; }
  update(k: number, time: number): void {
    const y = 100 - 92 * Math.min(1, k) + (k < 1 ? Math.sin(time * 2.6) * 1.6 : 0), key = `${y.toFixed(1)}|${k >= 1}`;
    if (key === this.drawn) return;
    this.drawn = key;
    this.liquid.setAttribute('transform', `translate(${(time * 22) % 50 - 50} ${y.toFixed(1)})`);
    this.box.classList.toggle('ready', k >= 1);
  }
}

/** Everything on the glass: two bars along the top, two orbs under them, the shield and the two dodges along the bottom, and the words of the fight. */
export class Hud {
  private readonly root = $('hud');
  private readonly mine = new Bar($('mine'));
  private readonly theirs = new Bar($('theirs'));
  private readonly meter = new Orb($('superOrb'));
  private readonly magic = new Orb($('spellOrb'));
  private readonly shield = $('shield');
  private readonly points = $('points');
  private readonly word = $('word');
  private readonly say = $('say');
  private readonly burning = $('burning');
  private readonly dazed = $('dazed');
  /** The same line three times, wide and faint to narrow and bright: a glow without a filter, which would cost a frame. */
  private readonly strokes = [...document.querySelectorAll('#trace polyline')];
  private readonly glyph = $('glyph');
  private readonly lock = $('lock');
  private readonly numbers: HTMLElement[];
  private nextNumber = 0;
  private time = 0;
  private flags = '';
  private wordTimer = 0;
  private timers: number[] = [];

  constructor() {
    this.numbers = Array.from({ length: 10 }, () => { const n = document.createElement('i'); n.className = 'num'; $('numbers').append(n); return n; });
  }

  show(on: boolean): void { this.root.classList.toggle('on', on); }

  /** A new duel: his line first, then the bars fade in. */
  begin(line: string): void {
    this.timers.forEach(clearTimeout);
    this.mine.reset(); this.theirs.reset();
    this.flags = '';
    this.word.className = ''; this.numbers.forEach((n) => { n.className = 'num'; });
    this.say.textContent = line;
    this.root.classList.add('quiet');
    this.say.classList.add('on');
    this.timers = [window.setTimeout(() => this.root.classList.remove('quiet'), 1300), window.setTimeout(() => this.say.classList.remove('on'), 3400)];
  }

  speak(line: string, ms = 2600): void {
    this.say.textContent = line;
    this.say.classList.add('on');
    this.timers.push(window.setTimeout(() => this.say.classList.remove('on'), ms));
  }

  /** One of the big words at the top. The newest always wins. */
  call(text: string, tone: Tone = 'good'): void {
    const w = this.word;
    w.textContent = text;
    restart(w, tone);
    clearTimeout(this.wordTimer);
    this.wordTimer = window.setTimeout(() => { w.className = ''; }, 1100);
  }

  /** A number falling away from the bar it was taken from. */
  hurt(who: Fighter['id'], damage: number, f: Fighter, big = false): void {
    if (damage < 1) return;
    const n = this.numbers[this.nextNumber++ % this.numbers.length], k = f.health / f.maxHealth, mine = who === 'player';
    n.textContent = `-${Math.round(damage)}`;
    // Just under the end of the bar, a little scattered so quick hits can be told apart.
    // Clear of the word in the middle, and of the orbs outside.
    const x = mine ? Math.min(big ? 25 : 28, Math.max(14, 3 + 41 * k)) : Math.max(big ? 76 : 72, Math.min(80, 97 - 41 * k)) + (this.nextNumber % 4) * 2.4 - 3.6;
    n.style.left = `${x}%`;
    n.style.marginTop = mine ? '' : `${big ? 0.5 : (this.nextNumber % 3) * 0.7}em`;
    restart(n, `num ${mine ? 'mine' : 'theirs'}${big ? ' big' : ''}`);
  }

  /** What the guard lost. */
  spent(cost: number): void {
    const c = $('cost');
    c.textContent = `-${cost}`;
    restart(c, 'go');
    restart(this.shield, 'taken');
  }

  dodge(side: -1 | 1): void { restart($(side < 0 ? 'dodgeL' : 'dodgeR'), 'chev lit'); }

  drawing(on: boolean): void {
    this.root.classList.toggle('draw', on);
    if (on) { this.trace([]); this.glyph.className = ''; }
  }
  trace(path: readonly { x: number; y: number }[]): void { const at = path.map((p) => `${p.x | 0},${p.y | 0}`).join(' '); for (const s of this.strokes) s.setAttribute('points', at); }
  wrongGlyph(): void { this.trace([]); restart(this.glyph, 'wrong'); }
  push(): void { restart(this.lock, 'beat'); }

  update(d: Duel, dt: number, bracing: boolean): void {
    this.time += dt;
    this.mine.update(d.player, dt);
    this.theirs.update(d.enemy, dt);
    this.meter.update(d.meter, this.time);
    this.magic.update(d.magic, this.time + 3);
    const lock = d.player.state === 'clash', burn = d.burning > 0, open = d.enemy.state === 'stagger', flags = `${lock}|${burn}|${open}|${d.guard}|${bracing}`;
    if (lock) this.lock.style.setProperty('--k', String(Math.max(0, Math.min(1, d.clash.value))));
    if (flags === this.flags) return;
    this.flags = flags;
    this.root.classList.toggle('locked', lock);
    this.burning.classList.toggle('on', burn);
    this.dazed.classList.toggle('on', open);
    this.points.textContent = String(d.guard);
    this.shield.classList.toggle('empty', d.guard <= 0);
    this.shield.classList.toggle('held', bracing && d.guard > 0);
    this.shield.setAttribute('aria-label', `Block, ${d.guard} left. Hold.`);
  }
}

/** Plays a class's animation again from the start. */
function restart(e: HTMLElement, name: string): void {
  if (e.id === 'shield') { e.classList.remove(name); void e.offsetWidth; e.classList.add(name); return; }
  e.className = '';
  void e.offsetWidth;
  e.className = name;
}
