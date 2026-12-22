// Proves a chamber can be solved, and measures how lucky a random player would have to be.
import { kind, blocked, inRect, REACH } from '../rules.js';
const C = .4;        // grid step; the lantern is given half a metre less reach than in play, so no solution hangs on a hair
export function solve(L) {
  const all = [...L.stone, ...L.glass], x0 = Math.min(...all.map(r => r[0])) - 1, z0 = Math.min(...all.map(r => r[1])) - 1, x1 = Math.max(...all.map(r => r[2])) + 1, z1 = Math.max(...all.map(r => r[3])) + 1, W = Math.ceil((x1 - x0) / C), H = Math.ceil((z1 - z0) / C), X = i => x0 + (i % W + .5) * C, Z = i => z0 + (Math.floor(i / W) + .5) * C, N = W * H;
  const free = new Uint8Array(N), hold = new Uint8Array(N); for (let i = 0; i < N; i++) { free[i] = !blocked(L, X(i), Z(i)); hold[i] = free[i] && all.some(r => inRect(r, X(i), Z(i))); }
  const flood = (s, ok, mark, id) => { const q = [s]; mark[s] = id; for (let h = 0; h < q.length; h++) { const i = q[h], x = i % W; for (const j of [x > 0 ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) if (j >= 0 && j < N && !mark[j] && ok(j)) { mark[j] = id; q.push(j); } } return q; };
  const comp = new Int16Array(N), size = [0]; let n = 0; for (let i = 0; i < N; i++) if (hold[i] && !comp[i]) size.push(flood(i, j => hold[j], comp, ++n).length);
  const at = (x, z) => { let b = -1, m = 9; for (let i = 0; i < N; i++) if (comp[i]) { const d = Math.hypot(X(i) - x, Z(i) - z); if (d < m) { m = d; b = i; } } return comp[b]; };
  const from = at(...L.start), goal = at(...L.goal), dist = { [from]: 0 }, q = [from], edges = {};
  while (q.length) { const c = q.shift(), cells = []; for (let i = 0; i < N; i++) if (comp[i] === c) cells.push(i); const to = {}; let luck = 0;
    for (const p of cells) { const lights = [[X(p), Z(p), REACH - .5], ...L.fires], m = new Uint8Array(N), memo = new Int8Array(N), r = flood(p, j => free[j] && (memo[j] || (memo[j] = kind(L, lights, X(j), Z(j)) ? 1 : -1)) > 0, m, 1), s = new Set(); for (const j of r) if (comp[j]) s.add(comp[j]); for (const k of s) if (k !== c) (to[k] ??= []).push(p); }
    edges[c] = Object.fromEntries(Object.entries(to).map(([k, v]) => [k, { share: v.length / cells.length, ex: [X(v[v.length >> 1]), Z(v[v.length >> 1])].map(a => +a.toFixed(1)) }])); for (const k in to) if (!(k in dist)) { dist[k] = dist[c] + 1; q.push(+k); } }
  return { from, goal, steps: dist[goal] ?? null, comps: n, edges, stuck: Object.keys(dist).filter(k => +k !== goal && !reaches(edges, +k, goal)) };
}
function reaches(E, a, b) { const s = new Set([a]), q = [a]; while (q.length) { const c = q.pop(); if (c === b) return true; for (const k in E[c] || {}) if (!s.has(+k)) { s.add(+k); q.push(+k); } } return false; }
if (process.argv[1]?.endsWith('solve.mjs')) { const { LEVELS } = await import('../levels.js'); let bad = 0; for (const L of LEVELS) { const r = solve(L); if (r.steps === null || (r.steps < (L.min || 1))) bad = 1; console.log(L.name, '| placements needed', r.steps, '| islands', r.comps, '| dead ends', r.stuck.length); for (const c in r.edges) for (const k in r.edges[c]) console.log(`   ${c}${+c === r.from ? ' (start)' : ''} -> ${k}${+k === r.goal ? ' (goal)' : ''}: ${(r.edges[c][k].share * 100).toFixed(0)}% of spots work, e.g. ${r.edges[c][k].ex}`); } process.exitCode = bad; }
