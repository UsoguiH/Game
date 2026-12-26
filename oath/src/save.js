// what is kept between visits. If the browser does not allow it, the game simply remembers for as long as it is open
const KEY = 'oath.save', blank = () => ({ v: 1, taught: false, seen: {}, falls: 0, won: false, skill: false, at: 'wadi', seen3: {}, fell3: 0, pass: false, round: 0, soft: null });
export class Save {
  constructor() { this.d = blank(); try { const o = JSON.parse(localStorage.getItem(KEY)); if (o && o.v === 1) { this.d = { ...this.d, ...o, ...Object.fromEntries(['seen', 'seen3'].map(k => [k, Object.fromEntries(Object.entries(o[k] || {}).filter(([, n]) => Number.isFinite(n)))])) }; if (!['wadi', 'sea'].includes(this.d.at)) this.d.at = 'wadi'; } } catch { } }
  write() { try { localStorage.setItem(KEY, JSON.stringify(this.d)); } catch { } }
  clear() { this.d = blank(); this.write(); }
}
