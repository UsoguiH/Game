// what is kept between visits. If the browser does not allow it, the game simply remembers for as long as it is open
const KEY = 'oath.save', blank = () => ({ v: 1, taught: false, seen: {}, falls: 0, won: false, skill: false, at: 'wadi', seen3: {}, pass: false, round: 0, soft: null, lang: null, hint: true });
export class Save {
  constructor() { this.d = blank(); try { const o = JSON.parse(localStorage.getItem(KEY)); if (o && o.v === 1) { this.d = { ...this.d, ...o, ...Object.fromEntries(['seen', 'seen3'].map(k => [k, Object.fromEntries(Object.entries(o[k] || {}).filter(([, n]) => Number.isFinite(n)))])) }; if (!['wadi', 'sea'].includes(this.d.at)) this.d.at = 'wadi'; } } catch { } }
  write() { try { localStorage.setItem(KEY, JSON.stringify(this.d)); } catch { } }
  /** has the road been walked at all? */
  begun() { const d = this.d; return !!(d.taught || d.won || d.falls || d.round || Object.keys(d.seen).length || Object.keys(d.seen3).length); }
  /** the road from its beginning. What the player has set, and that he once saw the end, stays */
  fresh() { const { soft, lang, hint, pass } = this.d; this.d = { ...blank(), soft, lang, hint, pass }; this.write(); }
  clear() { this.d = blank(); this.write(); }
}
