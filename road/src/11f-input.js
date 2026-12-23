// =====================================================================
// 11f. HANDS ON: keyboard, gamepad, touch. Direction is screen-relative: up walks into the picture.
// =====================================================================
class Input {
  constructor(el, onFirst) {
    this.x = 0; this.y = 0; this.keys = new Set(); this.held = false; this.taps = 0; this.device = touch ? 'touch' : 'keys'; this.touch = null; this.dir = { x: 0, z: 0 }; this.el = el; this.acts = []; this.padWas = {}; this.stick = document.getElementById('stick'); this.knob = document.getElementById('knob'); this.used = false;
    const map = { KeyW: 'u', ArrowUp: 'u', KeyS: 'd', ArrowDown: 'd', KeyA: 'l', ArrowLeft: 'l', KeyD: 'r', ArrowRight: 'r', ShiftLeft: 's', ShiftRight: 's' };
    addEventListener('keydown', e => { if (e.target.closest && e.target.closest('#dbg')) return; const q = { KeyJ: 'attack', Enter: 'attack', Space: 'roll', KeyK: 'roll' }[e.code]; if (q) { e.preventDefault(); this.device = 'keys'; onFirst(); if (!e.repeat) this.acts.push({ t: e.timeStamp }); this.held = true; return; } const k = map[e.code]; if (!k) { if (e.key.length === 1) onFirst(); return; } this.keys.add(k); this.device = 'keys'; onFirst(); if (e.code.startsWith('Arrow')) e.preventDefault(); });
    addEventListener('keyup', e => { if (['KeyJ', 'Enter', 'Space', 'KeyK'].includes(e.code)) this.held = false; const k = map[e.code]; if (k) this.keys.delete(k); }); addEventListener('blur', () => { this.held = false; this.keys.clear(); this.drop(); });
    for (const b of document.querySelectorAll('#acts button')) { b.addEventListener('pointerdown', e => { e.preventDefault(); this.device = 'touch'; this.held = true; onFirst(); this.acts.push({ t: e.timeStamp }); b.classList.add('hit'); }); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, () => { this.held = false; b.classList.remove('hit'); }); b.addEventListener('contextmenu', e => e.preventDefault()); }
    el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('pointerdown', e => { onFirst(); if (e.pointerType === 'mouse') { this.device = 'keys'; this.held = true; this.acts.push({ t: e.timeStamp }); return; } if (e.clientX > innerWidth * .42 || this.touch) { this.device = 'touch'; this.held = true; this.tap = e.pointerId; this.acts.push({ t: e.timeStamp }); return; } this.device = 'touch'; this.touch = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0 }; try { el.setPointerCapture(e.pointerId); } catch (_) {} });
    el.addEventListener('pointermove', e => { const t = this.touch; if (!t || e.pointerId !== t.id) return; const R = 54; let dx = e.clientX - t.x, dy = e.clientY - t.y; const l = Math.hypot(dx, dy); if (l > R * 1.35) { t.x += dx * (1 - R * 1.35 / l); t.y += dy * (1 - R * 1.35 / l); dx = e.clientX - t.x; dy = e.clientY - t.y; } const m = Math.min(1, Math.hypot(dx, dy) / R), a = Math.atan2(dy, dx); t.dx = Math.cos(a) * m; t.dy = Math.sin(a) * m; if (m > .12) { this.stick.classList.add('on'); this.stick.style.transform = `translate(${t.x}px,${t.y}px)`; this.knob.style.transform = `translate(${t.dx * 38}px,${t.dy * 38}px)`; } });
    for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, e => { onFirst(); if (this.touch && e.pointerId === this.touch.id) this.drop(); else this.held = false; });
  }
  drop() { this.touch = null; this.stick.classList.remove('on'); }
  presses() { if (navigator.getGamepads) for (const p of navigator.getGamepads()) { if (!p) continue; for (const [i, a] of [[2, 'attack'], [5, 'attack'], [7, 'attack'], [0, 'roll'], [1, 'roll'], [4, 'roll']]) { const d = !!(p.buttons[i] && p.buttons[i].pressed), k = p.index + ':' + i; if (d !== !!this.padWas[k]) this.held = d; if (d && !this.padWas[k]) { this.acts.push({ t: 0 }); this.device = 'pad'; } this.padWas[k] = d; } } const l = this.acts; this.acts = []; return l; }
  read() {
    let x = 0, y = 0; const k = this.keys; if (k.size) { x = (k.has('r') ? 1 : 0) - (k.has('l') ? 1 : 0); y = (k.has('u') ? 1 : 0) - (k.has('d') ? 1 : 0); const l = Math.hypot(x, y) || 1, s = k.has('s') ? .42 : 1; x *= s / l; y *= s / l; }
    const dead = (a, b) => { const l = Math.hypot(a, b); return l < .18 ? 0 : Math.min(1, (l - .18) / .76) / l; };
    if (!x && !y && this.touch) { const s = dead(this.touch.dx, this.touch.dy); x = this.touch.dx * s; y = -this.touch.dy * s; }
    if (!x && !y && navigator.getGamepads) for (const p of navigator.getGamepads()) { if (!p || p.axes.length < 2) continue; let gx = p.axes[0], gy = p.axes[1]; const b = p.buttons; if (b[15] && (b[12].pressed || b[13].pressed || b[14].pressed || b[15].pressed)) { gx = b[15].pressed - b[14].pressed; gy = b[13].pressed - b[12].pressed; } const s = dead(gx, gy); if (s) { x = gx * s; y = -gy * s; this.device = 'pad'; break; } }
    if (window.__input) { x = window.__input.x; y = window.__input.y; }
    const r = Math.SQRT1_2; this.dir.x = (x - y) * r; this.dir.z = (-x - y) * r; if (x || y) this.used = true; return this.dir;
  }
}
// --- the control hint: carved beside the courier, shown once, gone after the first steps ---------------
const HINT = {
  keys: `<g class="k">${[[0, -23], [-25, 3], [0, 3], [25, 3]].map(([x, y], i) => `<g transform="translate(${x} ${y})"><path d="M-9 -11H9L11 -9V9L9 11H-9L-11 9V-9Z"/><path class="a" d="${['M-4 2L0 -3L4 2', 'M2 -4L-3 0L2 4', 'M-4 -2L0 3L4 -2', 'M-2 -4L3 0L-2 4'][i]}"/></g>`).join('')}</g>`,
  pad: `<circle r="26"/><path d="M0 -20l3 4h-6zM0 20l3 -4h-6zM-20 0l4 -3v6zM20 0l-4 -3v6z"/><g class="mv"><circle r="11"/><circle r="7"/></g>`,
  touch: `<circle r="28" stroke-dasharray="3 5"/><path d="M0 -21l3 4h-6zM0 21l3 -4h-6zM-21 0l4 -3v6zM21 0l-4 -3v6z"/><g class="mv"><circle r="10"/><path d="M-6 5c0 -9 12 -9 12 0v13c0 6 -12 6 -12 0z"/></g>`,
};
class Hint {
  constructor() { this.e = document.getElementById('hint'); this.kind = ''; this.done = false; this.v = V3(); this.t = 0; }
  update(dt, input, m, cam, w, h) { if (this.done) return; this.t += dt; if (m.travel > 1.4) { this.done = true; this.e.classList.remove('on'); setTimeout(() => this.e.remove(), 700); return; } if (this.kind !== input.device) { this.kind = input.device; this.e.innerHTML = `<svg viewBox="-42 -42 84 84">${HINT[this.kind]}</svg>`; } if (this.t > 1.1) this.e.classList.add('on'); const v = this.v.set(m.p.x + .62, m.y + .02, m.p.z + .62).project(cam); this.e.style.transform = `translate(${(v.x * .5 + .5) * w}px,${(-v.y * .5 + .5) * h + 48}px)`; }
}
// --- combat hints: beside the courier, once each. Strike when the first machine wakes, roll when the first arm goes up ---------------------
const KEYCAP = (t, w = 30) => `<g class="b"><path class="d" d="M${-w} -14L${-w + 3} -17H${w - 3}L${w} -14V14L${w - 3} 17H${-w + 3}L${-w} 14Z"/><path d="M${-w} -14L${-w + 3} -17H${w - 3}L${w} -14V14L${w - 3} 17H${-w + 3}L${-w} 14Z"/>${t}</g>`;
const HINT2 = {
  attack: { keys: `<g class="b"><path class="d" d="M-15 -8a15 15 0 0 1 30 0v18a15 15 0 0 1 -30 0z"/><path d="M-15 -8a15 15 0 0 1 30 0v18a15 15 0 0 1 -30 0zM-15 -2H15M0 -23V-2"/><path fill="rgba(255,200,87,.55)" stroke="none" d="M-14 -3V-8a14 14 0 0 1 13 -14V-3z"/></g>`, pad: `<g class="b"><circle class="d" r="26"/><circle r="26"/><circle r="7" cx="0" cy="-14" stroke-opacity=".5"/><circle r="7" cx="14" cy="0" stroke-opacity=".5"/><circle r="7" cx="0" cy="14" stroke-opacity=".5"/><circle r="7" cx="-14" cy="0" fill="rgba(255,200,87,.6)"/></g>`, touch: 'ic-hit' },
  roll: { keys: KEYCAP('<path d="M-13 -2V5H13V-2"/>', 34), pad: `<g class="b"><circle class="d" r="26"/><circle r="26"/><circle r="7" cx="0" cy="-14" stroke-opacity=".5"/><circle r="7" cx="14" cy="0" stroke-opacity=".5"/><circle r="7" cx="-14" cy="0" stroke-opacity=".5"/><circle r="7" cx="0" cy="14" fill="rgba(255,200,87,.6)"/></g>`, touch: 'ic-roll' },
};
class FightHint {
  constructor() { this.e = document.getElementById('hint2'); this.done = {}; this.on = null; this.kind = ''; this.v = V3(); this.t = 0; }
  update(dt, input, m, D, cam, w, h) {
    const F = m.ft; if (F.did === 'swing') this.done.attack = true; if (F.did === 'roll') this.done.roll = true; const near = D.near(3.2), up = D.foes.some(f => f.st === 'windup' && f.dist < 3);
    if (this.on) { this.t += dt; if (this.done[this.on] || this.t > 7 || F.dying) { if (this.t > 7) this.done[this.on] = true; this.on = null; this.e.classList.remove('on'); this.wait = .35; } } else if ((this.wait = (this.wait || 0) - dt) < 0 && !F.dying) { const k = up && !this.done.roll ? 'roll' : near && !this.done.attack ? 'attack' : null; if (k) { this.on = k; this.t = 0; this.kind = ''; this.e.classList.add('on'); } }
    if (this.on && this.kind !== this.on + input.device) { this.kind = this.on + input.device; const q = HINT2[this.on][input.device]; this.e.innerHTML = `<svg viewBox="-48 -48 96 96">${q.startsWith('ic-') ? `<g class="b"><circle class="d" r="36"/><circle r="36"/><g transform="scale(.80)">${document.getElementById(q).innerHTML}</g></g>` : q}</svg>`; }
    if (this.on || this.wait > 0) { const v = this.v.set(m.p.x, m.y + 1.45, m.p.z).project(cam); this.e.style.transform = `translate(${(v.x * .5 + .5) * w}px,${(-v.y * .5 + .5) * h - 44}px)`; }
  }
}
