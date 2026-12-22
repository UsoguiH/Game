// Searches for chambers worth playing: node tools/find.mjs <two|fire|last> <seed> <seconds>
import { solve } from './solve.mjs'; import { inRect } from '../rules.js';
const [, , T, seed0 = 1, secs = 40] = process.argv; let s = +seed0 * 7919; const R = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 2 ** 32; }, r = (a, b) => Math.round((a + (b - a) * R()) * 5) / 5, out = [], end = Date.now() + secs * 1000; let tried = 0;
const gap = (a, b) => Math.max(Math.max(a[0], b[0]) - Math.min(a[2], b[2]), Math.max(a[1], b[1]) - Math.min(a[3], b[3]));
const isle = (x, z, w, d) => [x, z, +(x + w).toFixed(1), +(z + d).toFixed(1)], on = (I, m = .9) => [r(I[0] + m, I[2] - m), r(I[1] + m, I[3] - m), r(.45, .75)];
while (Date.now() < end) { tried++;
  const A = isle(-7, r(-4, -2.5), r(6, 7.4), r(5, 7.5)), S = [A]; const n = T === 'last' ? 4 : 3; let x = A[2], z = 0, ok = 1;
  for (let i = 1; i < n; i++) { const side = R() < .5 ? -1 : 1, w = r(3, 5.4), d = r(3, 5.4); const I = R() < .55 ? isle(r(x + 2.6, x + 5.4), r(z - 6, z + 3), w, d) : isle(r(x - 4, x + 1), side > 0 ? r(z + 5.5, z + 8) : r(z - 12, z - 8), w, d); if (S.some(q => gap(q, I) < 2.6)) { ok = 0; break; } S.push(I); x = I[2]; z = (I[1] + I[3]) / 2; }
  if (!ok) continue; const G = S[n - 1], P = [on(A)], glass = [], fires = [];
  for (let i = 1; i < n - 1; i++) if (R() < .8) P.push(on(S[i])); if (R() < .5) P.push(on(A));
  if (T !== 'two') { const I = S[Math.floor(R() * (n - 1))]; fires.push(on(I).slice(0, 2)); }
  if (T === 'last') { const I = S[Math.floor(R() * (n - 1))], e = R(); glass.push(e < .5 ? isle(I[2], r(I[1], I[3] - 1.8), r(3, 6), 1.8) : e < .75 ? isle(r(I[0], I[2] - 1.8), I[3], 1.8, r(3, 6)) : isle(r(I[0], I[2] - 1.8), +(I[1] - 4).toFixed(1), 1.8, 4)); if (S.some(q => q !== I && gap(q, glass[0]) < .8)) continue; if (R() < .6) P.push(on(glass[0], .6)); }
  const objs = [...P.map(p => [p[0], p[1]]), ...fires]; if (objs.some((a, i) => objs.some((b, j) => j > i && Math.hypot(a[0] - b[0], a[1] - b[1]) < 1.9))) continue;
  const start = [A[0] + .8, A[3] - .8], goal = [+((G[0] + G[2]) / 2).toFixed(1), +((G[1] + G[3]) / 2).toFixed(1)], L = { stone: S, glass, pillars: P, fires, start, goal }; if (objs.some(o => Math.hypot(o[0] - start[0], o[1] - start[1]) < 1.4)) continue;
  const q = solve(L), want = T === 'last' ? 3 : 2; if (q.steps === null || q.steps < want || q.stuck.length) continue;
  // forward chances along the shortest way
  const d = { [q.goal]: 0 }, Q = [q.goal]; while (Q.length) { const c = Q.shift(); for (const k in q.edges) if (q.edges[k][c] && !(k in d)) { d[k] = d[c] + 1; Q.push(+k); } } const ch = Object.keys(q.edges).filter(k => +k !== q.goal && k in d).map(k => { let b = 0; for (const j in q.edges[k]) if (d[j] < d[k]) b += q.edges[k][j].share; return b; }); if (Math.min(...ch) < (T === 'two' ? .12 : .07) || Math.max(...ch) > (T === 'last' ? .5 : .34)) continue;
  if (fires.length && T !== 'last') { const w = solve({ ...L, fires: [] }); const need = w.steps === null || w.steps !== q.steps; if (!need) continue; } if (glass.length) { const w = solve({ ...L, glass: [] }); if (w.steps !== null && w.steps < q.steps) continue; }
  if (P.some((_, i) => { const w = solve({ ...L, pillars: P.filter((_, j) => j !== i) }); return w.steps !== null && w.steps < q.steps + (T === 'last' ? 0 : 1); })) continue;      // every pillar must matter
  out.push([q.steps * 10 - ch.reduce((a, b) => a + b) * 8, ch.map(c => +c.toFixed(2)), L]); }
out.sort((a, b) => b[0] - a[0]); console.log(T, seed0, 'tried', tried, 'kept', out.length); for (const o of out.slice(0, 3)) console.log(o[0].toFixed(1), JSON.stringify(o[1]), JSON.stringify(o[2]));
