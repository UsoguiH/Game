// light and weather as one thing: the height and colour of the sun, the sky, the haze and the wind move together, slowly
import { V3, lerp } from './util.js'; import { G } from './glsl.js';
export class Mood {
  constructor(cfg, arena, C, first = 'noon') { this.cfg = cfg; this.arena = arena; this.C = C; this.az = Math.atan2(arena.sun.x, arena.sun.z); this.base = [...arena.sunCol]; this.bounce = 1; this.m = {}; this.set(first); }
  /** at once */
  set(name) { this.a = this.b = this.flat(name); this.k = 1; this.T = 1; this.name = name; this.apply(this.b); }
  flat(n) { const o = {}, c = typeof n === 'string' ? this.cfg[n] : n; for (const k in c) o[k] = Array.isArray(c[k]) ? [...c[k]] : c[k]; return o; }
  /** over a number of seconds */
  to(name, sec) { if (this.name === name) return; this.name = name; this.a = this.flat(this.m); this.b = this.flat(name); this.k = 0; this.T = sec; }
  mix(a, b, x) { const o = {}; for (const k in b) o[k] = Array.isArray(b[k]) ? b[k].map((v, i) => lerp(a[k][i], v, x)) : lerp(a[k], b[k], x); return o; }
  tick(dt) { if (this.k >= 1) return false; this.k = Math.min(1, this.k + dt / this.T); const x = this.k; this.apply(this.mix(this.a, this.b, x * x * (3 - 2 * x))); return true; }
  apply(m) { this.m = m; const e = m.el * Math.PI / 180, A = this.arena; A.sun.set(Math.sin(this.az) * Math.cos(e), Math.sin(e), Math.cos(this.az) * Math.cos(e)); G.uSun.value.copy(A.sun); G.uSunCol.value.setRGB(...this.base.map((v, i) => v * m.sun[i])); G.uAmb.value.set(...m.amb); G.uSkyT.value.set(...m.sky); G.uFogSky.value.set(...m.fogSky); G.uFogSun.value.set(...m.fogSun); G.uDustK.value = m.dust; this.C.wind.speed = m.wind; this.C.wind.gust = m.gust; A.mood?.(m); }
}
