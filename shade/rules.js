// The rules of the world, with no drawing in them. The game, the shader (see game.js) and tools/solve.mjs all follow this file.
//   Shadow is ground: a point over the water holds you if some light would reach it, a pillar is in the way, and no other light touches it.
//   Glass is ground only while light touches it.
//   Units are metres. Rects are [x0, z0, x1, z1]. Pillars are [x, z, radius]. Fires are [x, z].
export const REACH = 12;
export const inRect = (r, x, z, m = 0) => x >= r[0] - m && x <= r[2] + m && z >= r[1] - m && z <= r[3] + m;
// > 0 inside the shadow this pillar throws, in metres to its nearest edge
export const shade = (lx, lz, p, x, z) => {
  const cx = p[0] - lx, cz = p[1] - lz, d = Math.hypot(cx, cz); if (d <= p[2] + .02) return -9;
  const ux = cx / d, uz = cz / d, qx = x - lx, qz = z - lz, a = qx * ux + qz * uz, s = Math.abs(qx * uz - qz * ux), k = p[2] / Math.sqrt(d * d - p[2] * p[2]);
  return a < d ? -9 : (a * k - s) * Math.sqrt(1 - (p[2] / d) ** 2);
};
export const covered = (L, l, x, z) => { let b = -9; for (const p of L.pillars) b = Math.max(b, shade(l[0], l[1], p, x, z)); return b; };
export const reach = (l, x, z) => (l[2] ?? REACH) - Math.hypot(x - l[0], z - l[1]);
export const lit = (L, l, x, z) => reach(l, x, z) > 0 && covered(L, l, x, z) <= 0;
export const kind = (L, lights, x, z) => {                         // what is under this point: 'stone', 'shadow', 'glass' or null
  for (const r of L.stone) if (inRect(r, x, z)) return 'stone';
  let any = false, dark = false; for (const l of lights) { if (reach(l, x, z) <= 0) continue; if (covered(L, l, x, z) > 0) dark = true; else any = true; }
  if (any) return L.glass.some(r => inRect(r, x, z)) ? 'glass' : null; return dark ? 'shadow' : null;
};
export const blocked = (L, x, z, m = .3) => L.pillars.some(p => (p[0] - x) ** 2 + (p[1] - z) ** 2 < (p[2] + m) ** 2) || L.fires.some(f => (f[0] - x) ** 2 + (f[1] - z) ** 2 < (.45 + m) ** 2);
