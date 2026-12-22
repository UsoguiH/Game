// =====================================================================
// 9f. ZONE F: THE DROWNED ROAD. Water as far as the eye goes, and the pillars that carry the courier over it
// =====================================================================
const GATE_AT = V3(0, 0, 0);
const bedF = (x, z) => { const k = sstep(-39, -47, x) + sstep(26, 32, z) > .001 ? 1 : 0; return k ? -4.3 + .5 * fbm3(x * .12, 1, z * .12, 3) + .5 * sstep(-100, -114, x) : terrain(x, z); };
// one pillar of the road, standing on y = 0: a carved shaft and a bronze bowl that waits for fire
function roadPillar(a, cut, brass, x = 0, y = 0, z = 0) {
  const s = a.r / .40; cut.add(column(a.h, a.r, { seed: 40 + a.i * 3 }).rot(0, a.i * 1.3, 0).move(x, y, z));
  brass.add(lathe([[.03, 0, .3], [.09, .02, .7], [.12, .08, .2], [.30, .20, .3], [.43, .33, .8], [.45, .38, 1], [.42, .39, 1], [.30, .27, .2], [.01, .22, 0]], 26, { flute: .03, flutes: 12, rough: .004, seed: a.i }).scale(s * (a.k === 'spin' ? .9 : 1)).move(x, y + a.h + .65, z));
  for (const h of [.34, .36 + .1 * s]) brass.add(lathe([[a.r * 1.06, 0, .8], [a.r * 1.16, .02, 1], [a.r * 1.16, .055, 1], [a.r * 1.06, .075, .8], [a.r * .8, .075, 0], [a.r * .8, 0, 0], [a.r * 1.06, 0, .8]], 26, { seed: 3 }).move(x, y + h, z));
}
const pillarFire = a => a.h + .65 + (a.k === 'spin' ? .80 : .30 * a.r / .4);
// the stone it stands on
function roadFoot(a, cut, x = 0, y = 0, z = 0, deep = 5) {
  const R = a.pr, n = R > 2 ? 14 : 9, rr = RNG(a.i * 31 + 5); cut.add(lathe([[R * .98, -deep, 0], [R * .99, -.24, .2], [R * 1.05, -.20, .9], [R * 1.05, -.10, .9], [R * .55, -.08, 0], [.01, -.08, 0]], n * 2, { rough: .03, seed: a.i }).move(x, y, z));
  for (const [r0, r1, m] of R > 2 ? [[R * .66, R, 14], [R * .30, R * .65, 9]] : [[R * .52, R, 9]]) for (let i = 0; i < m; i++) { const da = TAU / m, aa = (i + .5) * da, Rm = (r0 + r1) / 2; if (rr() < .06 && r1 === R) continue; cut.add(block(da * Rm - .018, .14, r1 - r0, { b: .028, cell: .24, chips: rr() < .5 ? 1 : 0, crack: .4, wear: .5 }).map((X, Y, Z) => { const q = aa - X / Rm, d = Rm + Z; return [Math.cos(q) * d, Y, Math.sin(q) * d]; }).normals().move(x, y - .07 + rr.range(-.012, .012), z)); }
  cut.add(lathe([[R * .56, -.12, 0], [R * .55, 0, .6], [.01, .005, 0]], 20, { rough: .01, seed: 2 }).move(x, y - .012, z));
}
function buildZoneF() {
  const S = new Stage('F', { seed: 77, ground: bedF, rect: [-125, -18, 29, 60], chunk: 14 }), cut = S.g('cut'), brass = S.g('brass'), cliff = S.g('cliff'), sand = S.g('sand'), wood = S.g('wood'), R = RNG(515);
  // the bed: deep, soft, dark
  for (const [x0, x1, z0, z1, n, m] of [[-124, -43.6, -14.2, 58, 80, 72], [-43.6, 27, 29.6, 58, 60, 28]]) { const o = sand.count; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n), z = lerp(z0, z1, j / m); sand.vert(x, bedF(x, z), z); } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = o + j * (n + 1) + i; sand.quad(a, a + n + 1, a + n + 2, a + 1); } } sand.normals();
  // the pillars that stay where they are
  for (const a of ROAD) { if (['fall', 'raft', 'isle', 'sky'].includes(a.k)) { if (a.k === 'fall') roadFoot(a, cut, a.x, a.y, a.z); continue; } if (a.k !== 'stair') roadFoot(a, cut, a.x, a.y, a.z, a.sec === 7 ? a.y + 4.4 : 5); roadPillar(a, cut, brass, a.x, a.y, a.z); S.flame(a.x, a.y + pillarFire(a), a.z, { group: 1, key: 'r' + a.i, size: a.k === 'spin' ? 5 : 3.0, reach: a.k === 'spin' ? 11 : 6.5 }); }
  for (const a of ROAD) if (['fall', 'raft', 'isle'].includes(a.k)) S.flame(a.x, a.y + pillarFire(a), a.z, { group: 1, key: 'r' + a.i, size: 3.0, reach: 6 });
  // first rest: a broken arch and somebody's boat
  { const a = ROAD[3]; cut.add(archRing(2.3, .5, .8, 17, { seed: 24, keep: t => t < .62 }).rot(0, .6, 0).move(a.x - 1.2, a.y + 1.2, a.z - 5.2)); for (const s of [-1, 1]) cut.add(block(1.0, 5.2, .9, { b: .04, cell: .4, chips: 3 }).rot(0, .6, 0).move(a.x - 1.2 + s * 2.55 * Math.cos(.6), a.y - 1.3, a.z - 5.2 - s * 2.55 * Math.sin(.6))); wood.add(boat(3.0).rot(.03, 2.2, .06).move(a.x + 3.2, .25, a.z + 1.6)); }
  // the great column's court: a high wall with one bite taken out of it
  { const w = ROAD[16], z = w.z - 11.5; cut.add(wall(30, 11.4, 1.1, { seed: 160, course: .62, bl: 1.7, chips: .6, top: x => { const d = Math.abs(x - 14.6); return 10.6 - 5.0 * sstep(4.6, 1.2, d) - 6.5 * sstep(9, 15, Math.abs(x - 15)) + .5 * noise3(x * .7, 4, 1); } }).move(w.x - 14.6, -4.6, z)); for (const s of [-1, 1]) { const st = statue(60 + s).scale(2.1); cut.add(st.rot(0, s * .3, 0).move(w.x + s * 5.6, .25, z + 2.6)); cut.add(block(2.6, 5, 2.6, { b: .06, cell: .6, chips: 3 }).move(w.x + s * 5.6, -2.2, z + 2.6)); }
    for (let i = 0; i < 6; i++) { const q = i / 6 * TAU + .5; cut.add(column(3 + 3.4 * R(), .5, { broken: .3 + .5 * R(), seed: 70 + i }).move(w.x + Math.cos(q) * 6.2, -1.2, w.z + Math.sin(q) * 6.2)); } }
  // the edge of the world, all along the north
  cut.add(wall(78, 3.0, .9, { seed: 62, course: .5, bl: 1.6, top: x => 2.62 + .32 * noise3(x * .55, 7, 1) }).move(-119, -2.7, WEIR)); cut.add(wall(78, 6, 1.0, { seed: 63, course: 1.0, bl: 2.4 }).move(-119, -8.6, WEIR - .2));
  for (let x = -116; x < -42; x += R.range(5, 9)) cut.add(block(.9, R.range(.6, 2.6), .9, { b: .05, cell: .35, chips: 3, crack: .5 }).rot(0, R.range(-.1, .1), R.range(-.06, .06)).move(x, .5, WEIR + .1));
  // the crown: in its middle a round pool wall and a sleeping stone king
  { const c = ROAD.crown; cut.add(statue(33).scale(3.0).rot(0, .8, 0).move(c.x, -1.0, c.z)); for (let i = 0; i < 9; i++) { const q = i / 9 * TAU; cut.add(block(1.5, 1.0, .6, { b: .05, cell: .35, chips: 2 }).rot(0, -q + Math.PI / 2, 0).move(c.x + Math.cos(q) * 2.9, .0, c.z + Math.sin(q) * 2.9)); } }
  // everything else that drowned: scattered, but never in the way
  const far = (x, z) => { let m = 99; for (let i = 0; i < ROAD.length; i++) { const a = ROAD[i], b = ROAD[Math.min(i + 1, ROAD.length - 1)], dx = b.x - a.x, dz = b.z - a.z, l = dx * dx + dz * dz || 1, t = clamp(((x - a.x) * dx + (z - a.z) * dz) / l); m = Math.min(m, Math.hypot(x - a.x - dx * t, z - a.z - dz * t)); } return m; };
  // the water where the great swimmer turns stays open
  const lane = (x, z) => ((x + 57) / 19) ** 2 + ((z - 14.5) / 11.5) ** 2 < 1; let k = 0;
  for (let gz = -5; gz < 52; gz += 7.5) for (let gx = -112; gx < 8; gx += 7.5) { const x = gx + R.range(-2.2, 2.2), z = gz + R.range(-2.2, 2.2), d = far(x, z), t = R(); if (d < 4.4 || d > 24 || lane(x, z) || x > -20 && z < 9 || x > -4 && z < 14) continue; k++;
    if (t < .30) cut.add(column(R.range(3.8, 7.5), .46, { broken: R.range(.3, .8), seed: 100 + k }).rot(R.range(-.05, .05), R() * 6, R.range(-.05, .05)).move(x, -4.2, z));
    else if (t < .44) { const w = R.range(2.6, 4.2), ry = R() * 3; cut.add(paving(-w / 2, w / 2, -w / 2, w / 2, 0, { seed: 200 + k, size: 1.0, miss: .10, thick: .22 }).rot(0, ry, 0).move(x, .24, z)); cut.add(block(w, 4.6, w, { b: .06, cell: .8 }).rot(0, ry, 0).move(x, -2.2, z)); if (R() < .6) S.palm(x + .4, .2, z, R.range(3, 5), 1.0, R() * 6, 300 + k, 2.3, 13); S.grass('grass', x, z, 18, w * .4, .35, .7, { y: .24 }); }
    else if (t < .56 && d > 6.5) cut.add(houseFront(4.6, 5.7, { seed: 2 + k }).rot(0, R.range(-.6, .6), 0).move(x, -3.2, z));
    else if (t < .66) cut.add(archRing(2.0, .5, .8, 15, { seed: 400 + k, keep: q => q < R.range(.5, 1) }).rot(0, R() * 3, R.range(-.1, .1)).move(x, -.7, z));
    else if (t < .74) { const s = R.range(1.3, 2.0); cut.add(statue(500 + k).scale(s).rot(R.range(-.12, .12), R() * 6, R.range(-.12, .12)).move(x, -1.3 * s + .3, z)); }
    else if (t < .86) { cliff.add(boulder(R.range(.9, 1.9), 600 + k, { det: 9 }).move(x, -.25, z)); cliff.add(boulder(R.range(.4, .9), 650 + k, { det: 7 }).move(x + 1.5, -.15, z + .8)); S.grass('reed', x + .6, z + .9, 14, 1.2, .8, 1.3, { y: -.25 }); }
    else S.pebbles(x, z, 1, .1); }
  for (const a of ROAD) if (a.k === 'col' && a.sec < 7 && a.pr > 1.4) { S.grass('grass', a.x, a.z, 5, a.pr * .9, .25, .5, { y: a.y - .02, keep: (x, z) => Math.hypot(x - a.x, z - a.z) > a.pr * .62 }); S.grass('reed', a.x, a.z, 7, a.pr * 1.35, .7, 1.1, { y: -.25, keep: (x, z) => Math.hypot(x - a.x, z - a.z) > a.pr * 1.08 }); }
  return S;
}
