// the lines of the main menu: a list at the left, a stroke of a dry brush behind the chosen line, and a storm that changes its colour with it
import * as T from './text.js'; import { stroke } from './menu.js';
const say = k => T.say(k), LOOK = { go: 'dusk', plus: 'storm', fresh: 'storm', wadi: 'blood', sea: 'dusk', options: 'storm', credits: 'storm', back: 'storm', lang: 'storm', flash: 'dusk', hint: 'storm', quality: 'storm' };
export class List {
  /** x: what the list may ask of the game */
  constructor(box, x) {
    this.x = x; this.box = box; this.page = 'main'; this.at = 0; this.open = false; box.style.setProperty('--w', `url(${stroke('#f4f6f3', 3).toDataURL()})`); box.style.setProperty('--r', `url(${stroke('#b3141a', 8).toDataURL()})`);
    box.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { const i = this.of(e); if (i >= 0) this.mark(i); } }); box.addEventListener('pointerdown', e => { const i = this.of(e); if (i >= 0) this.mark(i); });
    box.addEventListener('click', e => { const i = this.of(e); if (i >= 0) { this.mark(i); this.pick(); } });
    addEventListener('keydown', e => { if (!this.open || e.metaKey || e.ctrlKey || e.altKey || e.target.closest?.('#dbg')) return; const k = e.code, d = { ArrowDown: 1, KeyS: 1, ArrowUp: -1, KeyW: -1 }[k]; if (d) this.move(d); else if (e.repeat) return; else if (k === 'Enter' || k === 'NumpadEnter' || k === 'Space') this.pick(); else if (k === 'Escape' || k === 'Backspace') { if (this.page !== 'main') this.turn('main'); } else return; e.preventDefault(); }); }
  of(e) { const l = e.target.closest?.('button'); return l ? this.L.findIndex(q => q.e === l && !q.dim) : -1; }
  /** what stands in the list now: [name, words, dim, value] */
  lines() { const { d } = this.x.save, been = this.x.save.begun(); if (this.page === 'options') return [['lang', say('m_lang'), 0, T.lang === 'ar' ? 'العربية' : 'English'], ['flash', say('m_flash'), 0, say('m_flashes')[this.x.soft() ? 1 : 0]], ['hint', say('m_hint'), 0, say('m_onoff')[d.hint === false ? 1 : 0]], ['quality', say('m_quality'), 0, say('m_qualities')[['auto', 'high', 'medium', 'low'].indexOf(this.x.quality())]], ['back', say('m_back')]]; if (this.page === 'credits') return [['back', say('m_back')]]; return [['go', say('m_go'), !been], ['plus', say('m_plus'), !d.pass], ['fresh', this.sure ? say('m_sure') : say('m_new')], ['wadi', say('wadi')], ['sea', say('sea')], ['options', say('m_options')], ['credits', say('m_credits')]]; }
  draw(on) { const b = this.box; b.textContent = ''; b.className = this.page; if (this.page === 'credits') { const p = document.createElement('p'); p.dir = T.lang === 'ar' ? 'rtl' : 'ltr'; for (const [k, v] of say('m_people')) { const l = document.createElement('span'), a = document.createElement('b'); a.textContent = k; l.append(a, v); p.append(l); } b.append(p); } this.L = this.lines().map(([n, w, dim, v], i) => { const e = document.createElement('button'), t = document.createElement('span'); t.dir = 'auto'; e.type = 'button'; e.dataset.go = n; e.disabled = !!dim; t.textContent = w; e.append(t); if (v !== undefined) { const u = document.createElement('i'); u.dir = 'auto'; u.textContent = v; e.append(u); } e.style.setProperty('--i', i); if (n === 'wadi') e.classList.add('red'); b.append(e); return { n, dim, e }; }); const i = this.L.findIndex(q => q.n === on && !q.dim); this.at = -1; this.mark(i < 0 ? this.L.findIndex(q => !q.dim) : i, true); }
  mark(i, quiet) { if (i === this.at || !this.L[i] || this.busy) return; const was = this.L[this.at]; this.at = i; this.L.forEach((q, j) => q.e.classList.toggle('on', j === i)); if (this.sure && this.L[i].n !== 'fresh') { this.sure = false; const f = this.L.find(q => q.n === 'fresh'); if (f) f.e.firstChild.textContent = say('m_new'); } this.x.look(LOOK[this.L[i].n]); if (!quiet && was) this.x.tick(); }
  move(d) { let i = this.at; do i = (i + d + this.L.length) % this.L.length; while (this.L[i].dim); this.mark(i); }
  turn(page, on) { this.page = page; this.sure = false; this.draw(on); }
  pick() {
    const q = this.L[this.at], x = this.x; if (!q || q.dim || this.busy) return; const n = q.n; if (n === 'options' || n === 'credits') { x.tick(1); return this.turn(n); } if (n === 'back') { x.tick(1); return this.turn('main', this.page); }
    if (n === 'lang' || n === 'flash' || n === 'hint' || n === 'quality') { x.tick(1); x.change(n); return this.draw(n); }
    if (n === 'fresh' && x.save.begun() && !this.sure) { this.sure = true; x.tick(1); q.e.firstChild.textContent = say('m_sure'); return; }
    this.busy = true; q.e.classList.add('go'); x.ring(); x.go(n); }
  show() { this.open = true; this.busy = this.sure = false; this.page = 'main'; this.draw('go'); }
  hide() { this.open = this.busy = false; this.box.textContent = ''; this.L = []; }
}
