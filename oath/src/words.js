// the few words of the game, and the marks of light that show an answer the first time it is needed
import { say, touch } from './text.js';
const $ = s => document.querySelector(s), NS = 'http://www.w3.org/2000/svg';
/** the sign of the seven winds: one line through seven points, engraved */
export function sign(box) { const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', '-52 -52 104 104'); const at = (r, i, n = 7) => { const a = i / n * 2 * Math.PI - Math.PI / 2; return `${(r * Math.cos(a)).toFixed(2)} ${(r * Math.sin(a)).toFixed(2)}`; }, put = (d, c) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('class', c); p.setAttribute('pathLength', 100); s.appendChild(p); return p; }, star = (r, k) => 'M' + Array.from({ length: 7 }, (_, i) => at(r, i * k % 7)).join('L') + 'Z', ring = r => `M0 ${-r}A${r} ${r} 0 1 1 -.01 ${-r}Z`; put(ring(46), 'thin'); const l = [put(star(46, 3), 'line'), put(star(29.5, 2), 'line in')]; put(ring(8.6), 'thin'); for (let i = 0; i < 49; i++) if (i % 7) put(`M${at(47.6, i, 49)}L${at(i % 7 === 3 || i % 7 === 4 ? 50.4 : 49.2, i, 49)}`, 'thin'); for (let i = 0; i < 7; i++) put(`M${at(49, i)}L${at(51.5, i)}`, 'line'); box.appendChild(s); return x => { for (const p of l) p.setAttribute('stroke-dasharray', `${x} 200`); }; }
export class Words {
  constructor() { this.t = {}; this.h = $('#hint'); this.s = $('#sub'); this.n = $('#name'); this.c = $('#cue'); this.g = $('#gift'); this.e = $('#end'); this.w = $('#ways'); }
  /** shown for a number of milliseconds of the player's time, then it fades */
  put(e, text, ms) { clearTimeout(this.t[e.id]); if (text) { e.textContent = text; e.classList.add('on'); if (ms < 1e8) this.t[e.id] = setTimeout(() => e.classList.remove('on'), ms); } else e.classList.remove('on'); }
  title(on) { document.body.classList.toggle('title', on); }
  hint(text, ms = 4000) { this.put(this.h, text, ms); }
  say(text, sec = 4) { this.put(this.s, text, sec * 1000); }
  end(text) { this.put(this.e, text, 1e9); }
  /** under the title: the place to begin in, and how bright the lightning may be */
  ways(at) { for (const b of this.w.querySelectorAll('[data-go]')) { b.textContent = say(b.dataset.go); b.classList.toggle('at', b.dataset.go === at); } const f = this.w.querySelector('#soft'); f.textContent = say('flash')[this.soft ? 1 : 0]; }
  foe(name) { this.n.textContent = name; }
  /** the answer drawn in light: a stroke the way the finger goes, the two edges, or the place where the thumb rests */
  cue(need, angle = 0, side = '') { const c = this.c; c.className = need ? `on ${need} ${side}` : ''; if (need === 'parry') c.style.setProperty('--a', (-angle * 57.296).toFixed(1) + 'deg'); }
  nudge() { this.c.classList.remove('nudge'); void this.c.offsetWidth; this.c.classList.add('nudge'); }
  learn(name, how, cuts) { const g = this.g; if (!name) { g.classList.remove('on'); return; } const T = { L: 180, R: 0, D: 90, U: -90, DL: 135, DR: 45, UL: -135, UR: -45 }; g.querySelector('b').textContent = name; g.querySelector('em').textContent = how; g.querySelector('span').innerHTML = cuts.map((c, i) => `<svg viewBox="0 0 40 40" style="--d:${(1.1 + i * .75).toFixed(2)}s"><g transform="rotate(${T[c]} 20 20)"><path pathLength="100" d="M5 21.5C14 17.6 25 17.4 34 20"/><path class="tip" d="M27.5 14.8C29.8 17.4 32 19 34.6 20C31.8 20.9 29.6 22.6 27.8 25.4"/></g></svg>`).join(''); g.classList.add('on'); }
}
