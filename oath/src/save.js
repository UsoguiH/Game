// what is kept between visits. If the browser does not allow it, the game simply remembers for as long as it is open
const KEY = 'oath.save', blank = () => ({ v: 1, taught: false, seen: {}, falls: 0, won: false, skill: false });
export class Save {
  constructor() { this.d = blank(); try { const o = JSON.parse(localStorage.getItem(KEY)); if (o && o.v === 1) { this.d = { ...this.d, ...o, seen: Object.fromEntries(Object.entries(o.seen || {}).filter(([, n]) => Number.isFinite(n))) }; } } catch { } }
  write() { try { localStorage.setItem(KEY, JSON.stringify(this.d)); } catch { } }
  clear() { this.d = blank(); this.write(); }
}
