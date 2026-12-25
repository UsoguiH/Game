import type { Duel } from '../combat/duel';

const $ = (id: string) => document.getElementById(id)!;

/** Health is oil in a lantern, resonance is four tally marks. Nothing else is needed to play. */
export class Hud {
  arc = true;
  private readonly root = $('hud');
  private readonly oil = $('oil');
  private readonly surface = $('surface');
  private readonly lantern = $('lantern');
  private readonly marks = [...$('notes').children];
  private readonly arcBox = $('arc');
  private readonly arcFill = $('arcFill');
  private shown = '';

  show(on: boolean): void {
    this.root.classList.toggle('on', on);
  }

  update(d: Duel): void {
    const p = d.player.health / d.player.maxHealth, e = d.enemy.health / d.enemy.maxHealth;
    const key = `${p.toFixed(3)}|${e.toFixed(3)}|${d.notes}|${this.arc}`;
    if (key === this.shown) return;
    this.shown = key;
    this.oil.style.transform = `scaleY(${p})`;
    this.surface.style.transform = `translateY(${(1 - p) * 54}px)`;
    this.lantern.classList.toggle('low', p <= 0.25);
    this.marks.forEach((m, i) => m.classList.toggle('on', i < d.notes));
    this.arcBox.style.display = this.arc ? '' : 'none';
    this.arcFill.style.strokeDasharray = `${e * 100} 100`;
    this.arcFill.style.opacity = e > 0 ? '1' : '0';
  }
}
