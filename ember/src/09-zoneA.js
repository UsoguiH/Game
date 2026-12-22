// =====================================================================
// 9. ZONE A: THE DROWNED STAIR
//    Water level is y = 0. Camera looks towards (-x,-z).
//    Screen right = (+x,-z), into the scene = (-x,-z).
// =====================================================================
const ST = { rise: .145, run: .46, x: 4.6, i0: -15, i1: 12, y: i => -.07 + .145 * i, z: i => -.46 * i }   // shallower than the sun, so treads catch light;
const LAND = { y: ST.y(ST.i1), z0: ST.z(ST.i1), z1: -10.2 }, WEIR = -10.9;
const HERO_POS = V3(-.85, ST.y(3) + .012, ST.z(3) - .20);
const T0 = V3(...CONFIG.camera.target);
const F = (fwd, right) => [T0.x + (-fwd + right) * Math.SQRT1_2, T0.z + (-fwd - right) * Math.SQRT1_2];

function terrain(x, z) {                                     // lagoon bed and right bank
  let y = -2.35 - 2.2 * sstep(-8, -24, x) + .22 * fbm3(x * .3, 0, z * .3, 3);
  const bank = sstep(4.6, 8.4, x + fbm3(x * .25, 4, z * .25, 3) * 1.1 - sstep(-1, 6, z) * 2.6 + sstep(7, 18, z) * 4);
  y = lerp(y, .55 + (x - 8) * .10 + .35 * fbm3(x * .35, 8, z * .35, 3), bank);
  // sandbar: the way back from the beach to the stair
  { const ax = 5.0, az = 1.12, bx = 7.9, bz = .15, t = clamp(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)), d = Math.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t - .16 * Math.sin(t * 6)), top = lerp(-.33, -.12, t) + .05 * fbm3(x * .9, 3, z * .9, 3), k = sstep(2.0, .55, d); if (top > y) y = lerp(y, top, k); }
  const land = sstep(-5.05, -5.5, z) * sstep(4.4, 5.6, x); y = lerp(y, LAND.y - .10 + .10 * fbm3(x * .6, 2, z * .6, 3), land);
  // the passage between the rocks, down to the bronze door of the well
  if (x > 18) y = lerp(y, lerp(LAND.y - .08, .36, sstep(20.5, 26.6, x)) + .05 * fbm3(x * .8, 6, z * .8, 3), sstep(18, 20, x) * sstep(-10.6, -9.0, z) * sstep(-4.4, -5.6, z));
  return y;
}
function buildZoneA() {
  const cut = new G(), cliff = new G(), sand = new G(), wood = new G(), bark = new G(), brass = new G(), clayP = new G(), farCut = new G(), farRock = new G(), glow = new G(), leaves = new G();
  const inst = { frond: [[], [], []], grass: [[], []], reed: [[], []], pebble: [[], [], []], lily: [[], [], []] };
  const cloths = [], R = RNG(CONFIG.seed);
  const M4 = (x, y, z, ry = 0, s = 1, rx = 0, rz = 0) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), typeof s === 'number' ? V3(s, s, s) : V3(...s));
  const palm = (x, y, z, h, lean, dir, seed, fl = 2.5, n = 15) => { const r = RNG(seed * 3 + 1), tr = palmTrunk(h, lean, dir, seed), top = tr.top.clone().add(V3(x, y, z)); bark.add(tr.move(x, y, z));
    for (let i = 0; i < n; i++) { const t = i / n, a = i * 2.39996 + r.range(-.15, .15), el = lerp(.95, -.62, Math.pow(t, .85)) + r.range(-.08, .08), c = r.range(.42, .60); inst.frond[i % 3].push({ m: M4(top.x + Math.cos(a) * .05, top.y + (1 - t) * .12, top.z - Math.sin(a) * .05, a, fl / 2.5 * r.range(.85, 1.08) * (t < .15 ? .72 : 1), 0, el), t: [c, c * r.range(.95, 1.05), c * .92], p: top.clone().add(V3(.25, .75, .25)) }); }
    for (let i = 0; i < 5; i++) { const a = r() * TAU; bark.add(boulder(.07 * h / 5, seed * 7 + i, { det: 2, flat: 1 }).tint(.62, .40, .22).move(top.x + Math.cos(a) * .14, top.y - .12 - r() * .1, top.z + Math.sin(a) * .14)); } };
  const pebbles = (cx, cz, n, sp, y = null, s0 = .03, s1 = .11) => { for (let i = 0; i < n; i++) { const a = R() * TAU, r = sp * Math.pow(R(), .8), x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r, s = lerp(s0, s1, Math.pow(R(), 3)); inst.pebble[R.int(0, 2)].push({ x, z, y, s, ry: R() * TAU, t: R.range(.42, .58) }); } };
  const grass = (kind, cx, cz, n, sp, s0, s1, y = null) => { for (let i = 0; i < n; i++) { const a = R() * TAU, r = sp * Math.sqrt(R()); const t = R.range(.4, .62); inst[kind][R.int(0, 1)].push({ x: cx + Math.cos(a) * r, z: cz + Math.sin(a) * r, y, s: R.range(s0, s1), ry: R() * TAU, t: [t * R.range(.95, 1.2), t, t * .8] }); } };

  const sandSlab = (x, z) => cut.add(block(R.range(.55, .85), .16, R.range(.5, .75), { b: .025, cell: .25, chips: 2, crack: .5 }).rot(R.range(-.05, .05), R() * 1.2, R.range(-.05, .05)).move(x, terrain(x, z) - .02, z));
  // ---- the stair -------------------------------------------------------
  const wear = x => Math.exp(-Math.pow((x + .3) / 1.7, 2));
  for (let i = ST.i0; i <= ST.i1; i++) {
    let x = -ST.x - R() * .4; const last = i === ST.i1;
    while (x < ST.x - .02) { let w = R.range(.95, 1.75); if (ST.x - x - w < .45) w = ST.x - x; const X0 = Math.max(-ST.x, x), X1 = Math.min(ST.x, x + w), cx = (X0 + X1) / 2, wr = wear(cx); x += w;
      const gone = (i > 4 && Math.abs(cx) > 3.1 && R() < .10); const lower = gone ? .13 : 0;
      cut.add(block(X1 - X0 - .013, .40, ST.run + .14, { b: R.range(.020, .034), cell: .34, chips: R() < .5 ? R.int(1, 2) : 0, crack: .3, wear: wr * R.range(.7, 1), rough: .010, tint: .055 })
        .map((px, py, pz) => [px, py - (py > 0 ? .020 * wr * Math.exp(-Math.pow((px + cx + .3) / 1.4, 2)) * sstep(-.3, .2, pz) : 0), pz]).normals()
        .rot(R.range(-.010, .010), R.range(-.011, .011), R.range(-.007, .007)).move(cx + R.range(-.004, .004), ST.y(i) - .20 + R.range(-.009, .009) - lower, ST.z(i) - .14 + R.range(-.012, .012)));
      if (gone) pebbles(cx, ST.z(i) - .1, 16, .32, null, .03, .09); } }
  cut.add(block(9.0, 5.0, 8.0, { b: .05, cell: 1.2, tint: 0 }).tint(.3).rot(.305, 0, 0).move(0, -2.64, -.95));                    // mass under the steps
  // stepped parapets
  for (const s of [-1, 1]) for (let k = 0; k < 6; k++) { const i = -7 + k * 3; if (s < 0 && k === 3) continue; const gap = s > 0 && k === 1, hh = gap ? .60 : (s < 0 && k === 4) ? .62 : 1.0; const y = ST.y(i + 2) + .30;
    cut.add(block(.66, hh + .9, ST.run * 3 - .02, { b: .035, cell: .36, chips: 2, crack: .5 }).rot(0, R.range(-.012, .012), R.range(-.012, .012)).move(s * 4.98, y - (hh + .9) / 2 - (1 - hh), ST.z(i + 1) - .02));
    cut.add(block(.82, .13, ST.run * 3 + .05, { b: .03, cell: .3, chips: 2 }).rot(0, R.range(-.02, .02), R.range(-.01, .01)).move(s * 4.98, y + .055 - (1 - hh), ST.z(i + 1) - .02)); }
  for (const s of [-1, 1]) { cut.add(block(1.15, 3.6, 1.15, { b: .04, cell: .4, chips: 3 }).move(s * 5.02, -1.35, 2.95 + .1)); cut.add(block(1.36, .16, 1.36, { b: .04, cell: .4, chips: 3 }).move(s * 5.02, .52, 3.05)); }
  cut.add(statue(4).scale(1.05).rot(0, -.35, 0).move(-5.02, .60, 3.05));
  cut.add(statue(9).scale(1.05).map((x, y, z) => { const c = 1.35 + x * .5 + noise3(x * 6, y * 3, z * 6) * .1; return [x, Math.min(y, c), z]; }).normals().rot(0, -.7, 0).move(5.02, .60, 3.05));

  // ---- landing ---------------------------------------------------------
  cut.add(paving(-4.6, 7.2, LAND.z1, LAND.z0 - .52, LAND.y, { seed: 3, size: .98, wear: (x, z) => wear(x - .9 * (LAND.z0 - z) / 4) * .9, miss: .03 }));
  cut.add(block(12.2, 3.2, 5.2, { b: .1, cell: 1, tint: 0 }).tint(.4).move(1.4, LAND.y - .2 - 1.6, -7.5));
  cut.add(wall(12.4, 2.7, .7, { seed: 8, course: .46, bl: 1.1 }).move(-5.0, LAND.y - 2.85, LAND.z1 + .15));
  cut.add(wall(5.3, 2.9, .5, { seed: 18, course: .46, bl: 1.0 }).rot(0, Math.PI / 2, 0).move(-4.85, LAND.y - 3.05, -4.9));
  // low broken railing along the drop
  for (let k = 0, x = -4.4; x < -.9; k++) { const w = R.range(.7, 1.15); if (k !== 2) cut.add(block(w - .03, R.range(.36, .52), .42, { b: .03, cell: .3, chips: 2 }).rot(0, R.range(-.05, .05), R.range(-.02, .02)).move(x + w / 2, LAND.y + .22, LAND.z1 + .32)); x += w; }

  cut.add(wall(4.2, LAND.y + 1.0, .55, { seed: 71, course: .42, bl: .95, chips: .6 }).move(5.25, -1.02, -5.45));                          // retaining wall of the terrace
  { let x = 5.2; while (x < 9.3) { const w = R.range(.7, 1.15); cut.add(block(w - .014, .15, .74, { b: .03, cell: .3, chips: 2, crack: .4 }).rot(0, R.range(-.02, .02), R.range(-.01, .01)).move(x + w / 2, LAND.y + .02, -5.42)); x += w; } }
  // ---- the broken arch -------------------------------------------------
  const AX = 2.05, AZ = -8.7, AR = 2.0, AH = 2.15, D = .95, pier = (x, h, seed) => { let y = 0, r = RNG(seed); while (y < h - .05) { const c = Math.min(h - y, r.range(.42, .62)); if (r() < .45) cut.add(block(1.16, c - .012, D, { b: .026, cell: .3, chips: 1, crack: .3 }).rot(0, r.range(-.01, .01), 0).move(x, LAND.y + y + c / 2, AZ)); else { const k = r.range(.42, .72); for (const [a, b] of [[-.58, -.58 + 1.16 * k], [-.58 + 1.16 * k, .58]]) cut.add(block(b - a - .012, c - .012, D + r.range(-.02, .02), { b: .026, cell: .3, chips: 1, crack: .3 }).move(x + (a + b) / 2, LAND.y + y + c / 2, AZ)); } y += c; } };
  const pL = AX - AR - .58, pR = AX + AR + .58;
  pier(pL, 1.15, 5); pier(pR, AH, 6);
  for (const x of [pL, pR]) { cut.add(block(1.44, .24, D + .30, { b: .03, cell: .3, chips: 2 }).move(x, LAND.y + .12, AZ)); if (x < AX) continue; cut.add(block(1.40, .10, D + .26, { b: .03, cell: .3, chips: 1 }).move(x, LAND.y + AH - .02, AZ)); cut.add(block(1.54, .13, D + .38, { b: .035, cell: .3, chips: 2 }).move(x, LAND.y + AH + .10, AZ)); }
  const ay = LAND.y + AH + .17, keep = t => t < .53;
  cut.add(archRing(AR, .56, D, 17, { seed: 4, keep }).move(AX, ay, AZ)); cut.add(archRing(AR + .57, .15, D + .22, 21, { seed: 14, keep: t => t < .40 }).move(AX, ay, AZ));
  { const r = RNG(77), ends = [1.12, 1.10, .92, .60]; let y = 0; for (let k = 0; k < 4; k++) { const c = r.range(.42, .52), yc = y + c / 2, ro = AR + .74; let x = Math.sqrt(Math.max(0, ro * ro - yc * yc)) + .02; const xe = AR + ends[k]; while (x < xe - .06) { let w = r.range(.5, .8); if (xe - x - w < .28) w = xe - x; cut.add(block(w - .012, c - .012, D - .10 + r.range(-.02, .02), { b: .03, cell: .22, chips: 2, crack: .4 }).rot(0, r.range(-.01, .01), 0).move(AX + x + w / 2, ay + yc, AZ)); x += w; } y += c; } }
  cut.add(block(.52, .40, .72, { b: .03, cell: .2, chips: 4 }).rot(.05, .22, -.06).move(pL + .16, LAND.y + 1.36, AZ + .05));
  // what fell: big, then medium, then small
  cut.add(block(.95, .56, 1.0, { b: .03, cell: .2, chips: 4 }).rot(.12, .7, .32).move(-1.75, LAND.y + .24, -7.4)); cut.add(block(.7, .5, .8, { b: .03, cell: .2, chips: 4 }).rot(-.2, -.4, .15).move(-2.6, LAND.y + .2, -7.9)); for (const [x, z, a, t] of [[-.55, -7.55, .5, .1], [.25, -7.95, 1.9, -.12]]) cut.add(archRing(AR, .56, D, 17, { seed: 24, keep: q => q > .47 && q < .55 }).move(0, -AR - .28, 0).rot(t, a, .9).move(x, LAND.y + .30, z)); cut.add(block(.5, .4, .55, { b: .03, cell: .2, chips: 3 }).rot(.3, 1.2, -.25).move(-2.25, LAND.y + .17, -6.75));
  pebbles(-2.1, -7.4, 60, 1.0); pebbles(4.6, -7.9, 40, .8); pebbles(-3.9, -5.4, 34, .7); pebbles(3.9, -3.2, 40, .6); pebbles(-4.2, -2.4, 26, .4);

  // ---- drowned colonnade -----------------------------------------------
  const col = (x, z, h, br, sd, r = .36) => cut.add(column(h, r, { broken: br, seed: sd }).rot(R.range(-.018, .018), R() * 2, R.range(-.018, .018)).move(x, terrain(x, z) - .1, z));
  col(-7.4, -9.3, 5.6, 0, 21); col(-7.4, -6.3, 4.6, .5, 22); col(-7.5, -3.2, 3.35, .7, 23); col(-7.4, .2, 2.7, .8, 24);
  { const c = column(3.4, .36, { broken: .5, seed: 31, base: false }); cut.add(c.rot(0, 0, 1.44).rot(0, .62, 0).move(-3.0, -1.62, 5.7)); }

  // ---- drowned house, sunlit front facing +x -----------------------------
  const HX = -13.2, HZ = -5.6, HB = -2.6; cut.add(houseFront(4.6, 5.7, { seed: 2 }).move(HX + .1, HB, HZ));
  for (const s of [-1, 1]) cut.add(wall(1.5, 4.9, .5, { seed: 40 + s, course: .5, bl: .8 }).rot(0, Math.PI / 2, 0).move(HX - .05, HB, HZ + s * 1.52 + .75));
  cut.add(wall(1.6, 1.4, .5, { seed: 43, course: .46, bl: .9 }).rot(0, Math.PI / 2, 0).move(HX - .05, HB + 3.5, HZ + .8));
  cut.add(wall(4.0, 4.9, .5, { seed: 44, course: .5, bl: 1.1 }).move(HX - 4.2, HB, HZ + 2.05)); cut.add(wall(4.0, 4.9, .5, { seed: 45, course: .5, bl: 1.1 }).move(HX - 4.2, HB, HZ - 2.05));
  cut.add(paving(HX - 4.1, HX - .25, HZ - 2.0, HZ + 2.0, HB + 4.75, { seed: 9, size: 1.1, miss: .10, thick: .22 })); cut.add(block(3.9, .2, 4.2, { b: .03 }).tint(.25).move(HX - 2.2, HB + 1.0, HZ));
  // roofs just breaking the surface, a boat moored to one of them
  cut.add(paving(-13.4, -9.9, 1.6, 5.2, .24, { seed: 19, size: .95, miss: .06, thick: .22 })); cut.add(block(3.4, 3.0, 3.5, { b: .06, cell: .7 }).move(-11.6, -1.45, 3.4));
  cut.add(lathe([[1.12, 0, .4], [1.18, .05, 1], [1.18, .14, 1], [1.08, .20, .2], [1.02, .42, 0], [.86, .70, 0], [.60, .94, 0], [.30, 1.07, 0], [.14, 1.11, .4], [.13, 1.2, .8], [.07, 1.32, .8], [.01, 1.38, .8]], 34, { rough: .05, seed: 6 }).move(-11.9, .22, 3.0)); cut.add(block(.18, .7, .18, { b: .025, cell: .2 }).rot(.04, .3, .06).move(-10.2, .55, 4.7));
  wood.add(boat(3.1).rot(.02, .95, .04).move(-8.55, .27, 4.55)); for (let i = 0; i < 4; i++) wood.add(block(2.1 - Math.abs(i - 1.5) * .34, .03, .165, { b: .008, cell: .5 }).move(-.05, -.185, (i - 1.5) * .175).rot(.02, .95, .04).move(-8.55, .27, 4.55)); wood.add(rope(V3(-10.2, .72, 4.7), V3(-9.55, .36, 5.75), .12)); for (const s of [-1, 1]) wood.add(tube([V3(-1.3, 0, 0), V3(0, .01, 0), V3(1.0, 0, 0)], t => t > .85 ? .05 : .018, 6).rot(.05 * s, .95 + .12 * s, .05).move(-8.5, .41, 4.55 + .1 * s));

  // ---- lagoon bed: drowned street, weir, bank ------------------------------
  { const g = sand, x0 = -44, x1 = 27.6, z0 = -14.2, z1 = 30, n = 145, m = 95; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n), z = lerp(z0, z1, j / m); g.vert(x, terrain(x, z), z); } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; g.quad(a, a + n + 1, a + n + 2, a + 1); } g.normals(); }
  cut.add(paving(-9.4, 4.4, 5.4, 12.5, -2.12, { seed: 29, size: 1.25, miss: .16, jitter: .035 })); cut.add(paving(-6.9, -5.4, -10.4, 5.4, -2.10, { seed: 30, size: 1.15, miss: .18, jitter: .035 }));
  cut.add(wall(36, 3.0, .9, { seed: 60, course: .5, bl: 1.6, top: x => 2.62 + .32 * noise3(x * .55, 2, 1) + (Math.abs(x - 31) < 1.2 ? -.8 : 0) }).move(-41, -2.7, WEIR)); cut.add(wall(36, 6, 1.0, { seed: 61, course: 1.0, bl: 2.4 }).move(-41, -8.6, WEIR - .2));
  // ---- right bank: cliff shoulder, palms, reeds -----------------------------
  // the way up to the terrace: a long stair between the canyon and the sunken garden
  { const r = RNG(808), X = 10.9, Z0 = -7.4, Y0 = 1.6, y = z => Y0 + .4 * clamp(Z0 - z, 0, 10); cut.add(flight(3.0, 25, .16, .40, { seed: 4, miss: .06 }).move(X, Y0, Z0));
    for (let k = 0; k < 8; k++) { const z = Z0 - .62 - k * 1.25, h = k === 2 ? .34 : k === 5 ? .52 : .74, t = y(z - .6) + h; for (const s of [-1, 1]) { const hh = s < 0 ? h + .25 : h, T = t + (s < 0 ? .25 : 0) - (s > 0 && k === 4 ? .35 : 0); cut.add(block(.56, T + 1.4, 1.235, { b: .034, cell: .36, chips: 2, crack: .5 }).rot(0, r.range(-.01, .01), r.range(-.008, .008)).move(X + s * 1.80, (T - 1.4) / 2, z)); if (hh > .5) cut.add(block(.70, .12, 1.26, { b: .03, cell: .3, chips: 2 }).rot(0, r.range(-.02, .02), 0).move(X + s * 1.80, T + .06, z)); } }
    for (const s of [-1, 1]) { cut.add(block(.80, 1.9, .80, { b: .04, cell: .34, chips: 2 }).move(X + s * 1.86, Y0 + .25, Z0 + .28)); cut.add(block(.96, .14, .96, { b: .035, cell: .3, chips: 2 }).move(X + s * 1.86, Y0 + 1.27, Z0 + .28)); }
    clayP.add(jar(.62, 21).move(X + 1.86, Y0 + 1.34, Z0 + .28)); cut.add(boulder(.24, 77, { det: 5 }).move(X - 1.86, Y0 + 1.44, Z0 + .28));
    // rock under and behind it
    for (const [p, y1, sd] of [[[[8.9, -8.9], [9.2, -11.5], [9.2, -13.4], [7.6, -14], [6.7, -12], [7.4, -9.8]], 2.7, 12], [[[8.9, -11.8], [9.2, -14], [9.2, -16.4], [7.4, -17], [6.4, -14.6], [7.4, -12.4]], 4.0, 13], [[[8.8, -14.6], [9.1, -17.4], [8.3, -19.6], [6.8, -19.4], [6.4, -17], [7.4, -15]], 5.2, 14]]) cliff.add(mesa(p, -6, y1, { res: .24, amp: .4, seed: sd, crag: .55, fracture: .6, block: 1.3, thin: .07 }));
    // the terrace stands on this wall. A panel in it shows the city when its lamps still burned
    cut.add(wallAB(12.6, -14.35, 21.4, -14.35, -.4, 6.0, .7, { seed: 91, course: .50, bl: 1.15, chips: .5 })); for (const x of [13.6, 18.9]) { cut.add(block(.95, 5.2, .7, { b: .04, cell: .4, chips: 3 }).map((a, b, c) => [a, b, c * (1 - .10 * b)]).normals().move(x, 2.3, -13.85)); cut.add(block(1.1, .16, .85, { b: .03, cell: .3, chips: 2 }).move(x, 4.95, -13.85)); }
    cut.add(mural(0, 3).scale(1.22).move(16.25, 2.25, -13.92)); cut.add(block(4.3, .16, .6, { b: .03, cell: .3, chips: 2 }).move(16.25, 2.16, -13.80)); cut.add(statue(21).rot(0, -Math.PI / 2, 0).move(20.4, 1.42, -13.0));
    { const d = (x, z, s, sd) => clayP.add(jar(s, sd).move(x, terrain(x, z) + .02, z)); d(15.2, -13.35, .44, 41); d(15.65, -13.2, .32, 42); d(17.3, -13.4, .50, 43); clayP.add(dishG(.17, .06, 4, .5).move(16.3, terrain(16.3, -13.1) + .03, -13.1)); clayP.add(dishG(.13, .05, 5, .6).move(16.7, terrain(16.7, -13.0) + .02, -13.0)); }
    // the garden floor: a few slabs left, sand between them
    cut.add(paving(12.9, 19.8, -13.4, -6.6, LAND.y + .01, { seed: 57, size: 1.05, miss: .34, jitter: .03, thick: .2, inside: (x, z) => z < -6.6 + 1.2 * noise3(x, 1, 2) && (x < 18.6 || z < -6) }));
    palm(14.6, 1.45, -11.6, 4.6, 1.3, 2.7, 31, 2.4, 15); palm(18.6, 1.45, -9.9, 3.0, .8, -.8, 32, 2.1, 13);
    // the garden ends at a low wall that has half fallen
    cut.add(wallAB(12.4, -5.35, 19.8, -5.15, .9, 1.75, .5, { seed: 93, course: .38, bl: .9, chips: .7, top: u => 1.55 + .25 * noise3(u * .8, 3, 1) })); for (const [x, z, k, sd] of [[13.7, -5.75, .34, 71], [17.2, -5.7, .30, 72], [19.5, -5.5, .62, 73]]) cliff.add(boulder(k, sd, { det: 6 }).move(x, terrain(x, z) + k * .3, z));
    // the rocks on both sides of the passage
    cliff.add(mesa([[20.9, -14.0], [26.0, -14.0], [26.3, -9.0], [24, -8.6], [21.2, -9.2], [20.4, -11.4]], -1, 4.7, { res: .26, amp: .5, seed: 16, crag: .55, fracture: .6, block: 1.5, thin: .07 }).map((x, y, z) => [Math.min(x, 27.15 + .2 * noise3(y, z, 2)), y, z]).normals()); cliff.add(mesa([[19.6, -4.9], [23, -5.6], [26.0, -5.0], [26.3, 2], [25.6, 8], [21.5, 7], [19.2, 1]], -1, 3.7, { res: .28, amp: .5, seed: 17, crag: .55, fracture: .6, block: 1.5, thin: .07 }).map((x, y, z) => [Math.min(x, 27.15 + .2 * noise3(y, z, 2)), y, z]).normals()); cliff.add(mesa([[22.6, -3.2], [25.7, -3.4], [26.0, 3], [25.2, 6.6], [22.8, 4]], 3, 6.2, { res: .3, amp: .5, seed: 18, crag: .55, fracture: .6, block: 1.5, thin: .07 }).map((x, y, z) => [Math.min(x, 27.15 + .2 * noise3(y, z, 2)), y, z]).normals()); cut.add(wallAB(25.2, -9.25, 27.75, -9.25, -.2, 4.6, .6, { seed: 95, course: .5, bl: 1.1, top: x => 4.4 + .3 * noise3(x, 3, 1) })); cut.add(wallAB(25.0, -5.05, 27.75, -5.05, -.2, 2.6, .6, { seed: 96, course: .5, bl: 1.1, top: x => 1.6 + x * .35 })); }
  for (const [x, z, r, s] of [[9.7, -5.0, .95, 1], [10.6, -4.0, .5, 2], [9.5, -.3, .38, 3], [6.5, 2.15, .42, 4], [7.05, 2.35, .24, 5], [8.3, -8.0, .5, 6], [-5.7, 4.6, .5, 8], [-6.3, 4.9, .3, 9], [-8.3, -1.1, .4, 10]]) cliff.add(boulder(r, s, { det: 7 }).rot(R.range(-.2, .2), R() * 6, R.range(-.2, .2)).move(x, terrain(x, z) + r * .28, z));
  palm(8.0, terrain(8.0, -8.9) - .1, -8.9, 4.4, 1.0, -.5, 1, 2.3, 15); palm(8.5, terrain(8.5, -6.3) - .1, -6.3, 2.7, .6, .7, 2, 2.0, 13); palm(12.0, terrain(12.0, -3.1) - .1, -3.1, 3.2, .9, .9, 3, 2.3, 14);
  palm(-16.6, -1.4, -9.4, 6.6, 1.4, .6, 4, 2.6, 15); palm(-18.2, -1.4, -8.0, 5.2, 1.4, 2.4, 5, 2.4, 14);
  grass('reed', 5.9, .2, 14, .5, .8, 1.25); grass('reed', 6.2, 1.9, 16, .7, .7, 1.2); grass('reed', -6.0, 4.6, 12, .45, .7, 1.1, -.35); grass('reed', -8.0, 1.3, 8, .4, .6, 1.0, -.3); grass('reed', -10.0, -8.6, 14, .8, .8, 1.3, -.3);
  grass('grass', 7.2, -4.4, 26, .9, .5, 1.05); grass('grass', 5.9, -5.2, 18, .5, .4, .8); grass('grass', 4.25, -4.9, 9, .25, .35, .6); grass('grass', -4.35, -4.85, 12, .4, .4, .7); grass('grass', -1.9, -7.7, 14, .6, .35, .7); grass('grass', 4.3, -1.2, 7, .2, .3, .55); grass('grass', -4.45, -1.8, 8, .2, .3, .55); grass('grass', -11.8, 2.6, 16, 1.1, .35, .6, .22);
  pebbles(6.6, -1.2, 60, 1.4); pebbles(7.6, -4.2, 40, 1.1); pebbles(5.6, 1.9, 40, .9);
  for (const [cx, cz, n, sp] of [[-3.0, 2.9, 11, .75], [-5.9, 2.0, 6, .5], [2.4, 4.0, 9, .7], [-9.2, -1.2, 7, .7], [4.35, 2.0, 5, .35]]) for (let i = 0; i < n; i++) { const a = R() * TAU, r = Math.sqrt(R()) * sp; inst.lily[R.int(0, 2)].push({ m: M4(cx + Math.cos(a) * r * 1.3, .004, cz + Math.sin(a) * r, R() * 6, R.range(.6, 1.15)), t: (t => [t, t, t * .9])(R.range(.42, .58)), p: V3(cx, .1, cz) }); }
  leaves.add(vine([V3(pR + .3, ay + 2.2, AZ + .56), V3(pR + .1, ay + 1.2, AZ + .62), V3(pR - .1, ay + .3, AZ + .66), V3(pR + .1, ay - .6, AZ + .74), V3(pR - .05, ay - 1.7, AZ + .60)], 3)); leaves.add(vine([V3(pR + .58, ay + 2.0, AZ + .3), V3(pR + .62, ay + 1.0, AZ + .1), V3(pR + .70, ay + .1, AZ + .3), V3(pR + .63, ay - 1.0, AZ + .2)], 5)); leaves.add(vine([V3(AX + 1.2, ay + 2.75, AZ + .60), V3(AX + 1.05, ay + 2.2, AZ + .66), V3(AX + 1.1, ay + 1.75, AZ + .60)], 6)); leaves.add(vine([V3(-4.5, LAND.y + .02, -6.2), V3(-5.10, LAND.y - .1, -6.3), V3(-5.18, LAND.y - .8, -6.2), V3(-5.16, LAND.y - 1.7, -6.5)], 8)); leaves.add(vine([V3(HX + .3, HB + 5.5, HZ - 1.6), V3(HX + .48, HB + 4.7, HZ - 1.7), V3(HX + .42, HB + 3.5, HZ - 1.8), V3(HX + .4, HB + 2.7, HZ - 1.65)], 9));

  // ---- a broken guardian, long asleep under vines ----------------------------
  { const gx = 7.5, gz = -3.0, gy = terrain(gx, gz); cut.add(lathe([[.98, 0, .5], [1.02, .06, 1], [1.02, .34, 1], [.94, .42, 1], [.82, .42, .4], [.78, .34, 0], [.56, .34, 0], [.52, .41, .8], [.38, .41, .8], [.34, .32, 0], [.01, .32, 0]], 46, { rough: .05, seed: 3 }).map((x, y, z) => { const c = .62 + .2 * noise3(z * 3, 1, 2); return [Math.min(x, c + .02 * noise3(y * 9, z * 9, 1)), y, z]; }).normals().rot(.95, .55, .12).move(gx, gy + .42, gz));
    for (let i = 0; i < 10; i++) { const a = i / 10 * TAU; if (Math.cos(a) < .7) cut.add(block(.10, .20, .12, { b: .02, cell: .2 }).move(0, .40, .68).rot(0, a, 0).rot(.95, .55, .12).move(gx, gy + .42, gz)); }
    cut.add(block(.95, .72, .80, { b: .05, cell: .2, chips: 4 }).rot(.18, .9, -.22).move(6.15, terrain(6.15, -2.9) + .22, -2.9)); for (let k = 0; k < 4; k++) cut.add(block(.19, .26, .34, { b: .04, cell: .15, chips: 1 }).move((k - 1.5) * .225, -.12, .5).rot(.18, .9, -.22).move(6.15, terrain(6.15, -2.9) + .22, -2.9));
    cut.add(block(1.25, .66, .70, { b: .05, cell: .25, chips: 4 }).rot(-.10, -.35, .16).move(8.75, terrain(8.75, -4.0) + .18, -4.0)); cut.add(block(.6, .4, .5, { b: .04, cell: .2, chips: 3 }).rot(.3, .5, .3).move(6.9, terrain(6.9, -1.5) + .1, -1.5));
    leaves.add(vine([V3(gx - .7, gy + .15, gz - .5), V3(gx - .35, gy + .95, gz - .35), V3(gx + .10, gy + 1.10, gz + .12), V3(gx + .25, gy + .55, gz + .72), V3(gx + .55, gy + .06, gz + 1.0)], 11, { leaf: .10 })); leaves.add(vine([V3(gx + .9, gy + .05, gz - .4), V3(gx + .5, gy + .85, gz - .25), V3(gx + .05, gy + 1.0, gz - .10), V3(gx - .35, gy + .55, gz + .45)], 12, { leaf: .09 })); leaves.add(vine([V3(5.6, terrain(5.6, -2.6) + .05, -2.6), V3(6.0, terrain(6.1, -2.9) + .62, -2.7), V3(6.5, terrain(6.4, -2.9) + .55, -2.6), V3(7.0, terrain(7, -2.2) + .04, -2.0)], 13, { leaf: .09 }));
    grass('grass', gx, gz + .7, 26, .9, .4, .85); grass('grass', 6.2, -2.2, 16, .5, .4, .8); grass('grass', 9.0, -4.7, 34, .7, .5, 1.0); grass('grass', 8.7, -6.9, 30, .8, .5, 1.0); pebbles(gx, gz, 60, 1.5); pebbles(6.3, -2.6, 30, .8); pebbles(8.9, -1.0, 40, 1.4); grass('reed', 7.4, .1, 20, .8, .8, 1.3); grass('reed', 8.9, .5, 16, .8, .8, 1.3);
    for (let i = 0; i < 9; i++) { const t = i / 8, x = lerp(6.4, 9.2, t) + R.range(-.1, .1), z = lerp(-4.5, .4, t) + .7 * Math.sin(t * 5); sandSlab(x, z); } }
  // ---- offerings, jars, boat gear: the story -------------------------------
  for (const [x, z, s, sd, tilt] of [[3.95, -6.0, .78, 1, 0], [3.38, -5.95, .52, 2, 0], [4.18, -6.35, .44, 3, 0], [2.95, -6.35, .50, 4, 1.45], [-4.1, -2.75, .46, 6, 0]]) { const g = jar(s, sd); if (tilt) g.rot(0, .5, tilt).move(0, .17 * s / .5, 0); let y = LAND.y; if (z > LAND.z0) y = ST.y(Math.floor(-z / ST.run + .35)); clayP.add(g.rot(0, sd, 0).move(x, y + .005, z)); }
  { const l = lathe([[.01, 0], [.16, 0, .6], [.17, .03, 1], [.10, .07, .3], [.055, .14, .3], [.05, .9, .1], [.08, .95, .8], [.17, 1.0, 1], [.21, 1.06, 1], [.20, 1.09, 1], [.12, 1.06, .1], [.01, 1.04, 0]], 26); for (const [x, z] of [[-1.05, -6.55], [-3.9, -9.2]]) { brass.add(l.clone().move(x, LAND.y, z)); } }   // cold lamps, waiting for the first beacon

  // ---- coral cloth: the accent ----------------------------------------------
  const coral = [.64, .115, .07];
  { const a = V3(pR + .35, LAND.y + 2.75, AZ + .35), b = V3(7.25, LAND.y + 2.55, -8.0), c = V3(7.15, LAND.y + 2.0, -5.85), d = V3(4.75, LAND.y + 2.1, -5.95); for (const p of [b, c, d]) { const q = p.clone().add(V3(R.range(-.08, .08), 0, R.range(-.08, .08))); wood.add(tube(curve([q.clone().setY(LAND.y - .4), q.clone().lerp(p, .5).setY((LAND.y + p.y) / 2), p.clone().add(V3(0, .14, 0))], 8), t => .046 - .012 * t, 8)); }
    cloths.push(cloth((u, v) => { const p = a.clone().lerp(b, u).lerp(d.clone().lerp(c, u), v), e = Math.sin(Math.PI * u) * Math.sin(Math.PI * v), ed = Math.pow(Math.abs(2 * u - 1), 6) + Math.pow(Math.abs(2 * v - 1), 6), s = .46 * Math.pow(e, .8) + .13 * Math.sin(Math.PI * u) * (1 - Math.sin(Math.PI * v)) + .13 * Math.sin(Math.PI * v) * (1 - Math.sin(Math.PI * u)) + .035 * Math.sin((u * 1.0 + v * .6) * 26) * e; return [p.x, p.y - s, p.z, clamp(.42 * e + .04 * ed * e), 2.5, 2.9]; }, 48, 48, (u, v) => Math.hypot((u - .30) * 1.3, v - .66) < .055 + .035 * noise3(u * 30, v * 30, 2), 1, coral));
    cloths.push(cloth((u, v) => { const p = d.clone().lerp(c, u), g = Math.sin(Math.PI * u); return [p.x, p.y - .13 * g - v * (.26 + .06 * Math.sin(u * 9)), p.z + .015 + .03 * Math.sin(u * 34) * v, v * .6, 2.5, .3]; }, 60, 8, (u, v) => v > .55 && noise3(u * 22, 1, 3) > .15, 2, coral.map(q => q * .85)));
    for (const [p, q] of [[a, b], [b, c], [c, d], [d, a]]) wood.add(rope(p, q, .13, .013)); wood.add(rope(c, c.clone().add(V3(.9, -2.2, .9)), .05, .010)); }

  // ---- the deep canyon and the Great Gate -------------------------------------
  const p0 = CONFIG.camera.pitch * Math.PI / 180, eye = V3(T0.x + Math.SQRT1_2 * Math.cos(p0) * CONFIG.camera.dist, T0.y + Math.sin(p0) * CONFIG.camera.dist, T0.z + Math.SQRT1_2 * Math.cos(p0) * CONFIG.camera.dist);
  const sight = V3(AX - .92, LAND.y + 2.05, AZ).sub(eye), far = 112 / Math.hypot(sight.x, sight.z), gc = eye.clone().addScaledVector(sight, far);   // centre of the gate lies on the sight line through the arch
  const gp = [gc.x, gc.z], gy = gc.y - 7.0, rotY = 1.30, SC = .85, gate = greatGate(), gm = M4(gp[0], gy, gp[1], rotY, SC); farCut.add(gate.g.mat(gm)); glow.add(gate.glow.normals().mat(gm));
  const local = (x, z) => { const v = V3(x, 0, z).applyMatrix4(M4(gp[0], 0, gp[1], rotY, SC)); return [v.x, v.z]; };          // gate space: +z towards the court
  const RK = (pts, y0, y1, o) => farRock.add(mesa(pts.map(p => local(...p)), y0, y1, o));
  RK([[-10.5, 4.5], [-14, 8], [-30, 9], [-60, 5], [-95, 12], [-120, -30], [-60, -60], [-10.6, -40], [-9.9, -4]], gy - 2, gy + 34, { res: 1.35, amp: 1.5, seed: 21, topNoise: 1.0, fracture: 1.0 });
  RK([[10.8, -1.2], [15, -2.5], [34, -5], [70, 2], [110, 2], [120, -40], [60, -60], [10.6, -40], [9.9, -4]], gy - 2, gy + 24, { res: 1.35, amp: 1.5, seed: 24, topNoise: 1.0, fracture: 1.0 });
  RK([[-12, -3.4], [12, -3.4], [14, -20], [0, -30], [-14, -20]], gy - 2, gy + 33, { res: 1.3, amp: .9, seed: 27, topNoise: .8 });
  RK([[-12, -1.4], [0, -2.6], [12, -2.6], [14, -20], [0, -30], [-14, -20]], gy + 16.6, gy + 31, { res: 1.3, amp: 1.0, seed: 28, topNoise: .9 });
  RK([[-60, -30], [60, -30], [110, -70], [0, -130], [-110, -70]], gy + 28, gy + 50, { res: 3.2, amp: 2.2, seed: 41, topNoise: 1.5 });
  const Q = (f, r, rad, y1, sd, o = {}) => { const p = [], n = 9, rr = RNG(sd); for (let i = 0; i < n; i++) { const a = -i / n * TAU, k = rad * rr.range(.75, 1.25), c = F(f, r); p.push([c[0] + Math.cos(a) * k * (o.sx || 1), c[1] + Math.sin(a) * k]); } farRock.add(mesa(p, gy - 2, y1, { res: 1.05, amp: Math.min(1, rad / 10), seed: sd, topNoise: .6, fracture: 1, ...o })); };
  Q(44, -5, 7.5, -31, 51); Q(52, -19, 11, -24, 52, { res: 1.3 }); Q(38, -26, 8, -20, 53); Q(60, 4, 4.6, -41, 54); Q(33, 14, 5, -38, 55); Q(66, -36, 13, -20, 56, { res: 1.4 }); Q(58, 24, 4.4, gy + 9, 57); Q(47, 21, 3.0, gy + 5, 61); Q(74, 33, 6.5, gy + 14, 62); Q(30, -14, 4.6, -30, 58);
  if (0) { const c = F(60, 0), g = new G(), n = 40; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const x = c[0] + (i / n - .5) * 240, z = c[1] + (j / n - .5) * 240; g.vert(x, gy + .2 + .8 * fbm3(x * .05, 1, z * .05, 3), z); } for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; g.quad(a, a + n + 1, a + n + 2, a + 1); } farRock.add(g.normals()); }
  // lit windows and stairs of the far city, beside the gate
  { const r = RNG(5), add = (x, y, z) => { const p = V3(x, 0, z).applyMatrix4(M4(gp[0], 0, gp[1], rotY, SC)); for (const [w, h, d, yy, off] of [[1.5, .22, .5, 1.15, .1], [.24, 1.3, .4, .5, 0]]) if (w > 1) farCut.add(block(w, h, d, { b: .05, cell: 1 }).rot(0, rotY, 0).move(p.x, gy + y + yy, p.z)); else for (const s of [-1, 1]) { const q = V3(x + s * .5, 0, z).applyMatrix4(M4(gp[0], 0, gp[1], rotY, SC)); farCut.add(block(w, h, d, { b: .05, cell: 1 }).rot(0, rotY, 0).move(q.x, gy + y + yy, q.z)); }
      const g = new G(), a = g.vert(-.30, 0, 0), b = g.vert(.30, 0, 0), c = g.vert(.30, .95, 0), e = g.vert(-.30, .95, 0); g.quad(a, b, c, e); glow.add(g.normals().rot(0, rotY, 0).move(p.x + .15, gy + y + .1, p.z)); };
    for (const [x, y] of [[-17, 9], [-20.5, 10.2], [-24, 8], [-19, 15], [-28, 13], [16.5, 11], [20, 9], [23, 14], [28, 11], [-36, 9]]) add(x, y, (x > 0 ? -1.6 : 11.6) + r.range(-.2, .3)); }

  // ---- edges of the beach: rock falls and reeds, so the way ends for a reason ----
  { const r = RNG(503); const gy = (x, z) => terrain(x, z);
    // an old garden wall, half fallen, with palms leaning over it
    const wt = u => Math.max(1.62 + .34 * noise3(u * .7, 5, 2) - .72 * sstep(.9, .2, Math.abs(u - 6.3)) - .5 * sstep(1.0, .3, Math.abs(u - 2.2)), gy(12.0, u - 7.3) + .80);      // it breaks, but never low enough to climb
    cut.add(wall(8.6, 2.6, .52, { seed: 83, course: .40, bl: .95, chips: .7, top: u => wt(u + 1.6) }).rot(0, -Math.PI / 2, 0).move(12.25, .05, -5.7));
    for (let k = 0, z = -5.6; z < 2.6; k++) { const w = r.range(.7, 1.2), u = z + 7.3 + w / 2, top = wt(u); if (Math.abs(u - 6.3) > 1.1 && Math.abs(u - 2.2) > 1.1 && r() < .8) cut.add(block(.68, .13, w - .02, { b: .03, cell: .3, chips: 2, crack: .4 }).rot(r.range(-.02, .02), r.range(-.03, .03), r.range(-.02, .02)).move(12.25, .05 + top + .10, z + w / 2)); z += w; }
    for (const [x, z, a, b, c, s] of [[11.62, -1.45, .8, .34, .5, .4], [11.2, -.8, .5, .30, .42, 1.3], [12.75, -.6, .8, .4, .5, 2.2], [11.5, -5.0, .7, .30, .5, .9], [11.15, -4.9, .45, .30, .4, 2.6]]) cut.add(block(a, b, c, { b: .03, cell: .2, chips: 4, crack: .4 }).rot(r.range(-.2, .2), s, r.range(-.25, .25)).move(x, gy(x, z) + b * .32, z));
    { const c = column(2.7, .34, { broken: .6, seed: 61, base: false }); cut.add(c.rot(0, 0, 1.50).rot(0, -.95, 0).move(14.6, gy(14.6, .9) + .26, .9)); }
    palm(13.35, gy(13.35, -5.0) - .1, -5.0, 4.0, 1.1, 2.6, 21, 2.3, 15); palm(13.9, gy(13.9, -3.9) - .1, -3.9, 2.9, .8, .4, 22, 2.1, 13); palm(13.7, gy(13.7, 2.4) - .1, 2.4, 3.3, 1.0, -2.3, 23, 2.2, 14); palm(16.4, gy(16.4, -1.0) - .1, -1.0, 4.6, 1.0, 1.2, 24, 2.4, 15);
    for (const [x, z, k, s] of [[15.6, -4.6, .9, 61], [17.2, 1.6, 1.1, 62], [14.9, 4.3, .8, 63], [12.6, 4.9, .55, 64], [16.0, 6.4, 1.2, 65]]) cliff.add(boulder(k, s, { det: 7 }).rot(r.range(-.2, .2), r() * 6, r.range(-.2, .2)).move(x, gy(x, z) + k * .25, z));
    const rocks = [[11.75, -.9, .5, 42], [12.0, 2.5, .8, 43], [11.0, 3.35, .62, 44], [10.05, 3.75, .7, 45], [9.15, 3.55, .52, 46], [8.5, 3.95, .55, 47], [10.6, 2.75, .30, 48], [11.45, .1, .27, 49], [9.55, 3.0, .24, 50], [8.05, 3.35, .52, 51], [8.72, 3.42, .46, 52], [7.45, 3.75, .44, 53], [11.75, 3.05, .55, 54], [5.75, -10.35, .55, 56], [6.6, -10.5, .62, 57], [7.45, -10.35, .55, 58], [8.2, -10.2, .6, 59], [6.15, -9.85, .24, 60], [9.22, 3.72, .62, 63], [8.75, 4.1, .6, 66], [8.2, 3.95, .95, 67], [8.45, 4.55, .8, 68], [7.75, 3.5, .7, 69], [4.95, -10.75, .5, 64], [8.75, -9.75, .5, 65]], clear = (x, z) => rocks.every(q => Math.hypot(x - q[0], z - q[1]) > q[2] * 1.12) && Math.abs(x - 12.25) > .42;
    for (const [x, z, k, s] of rocks) cliff.add(boulder(k, s, { det: k > .5 ? 7 : 6 }).rot(r.range(-.2, .2), r() * 6, r.range(-.2, .2)).move(x, Math.max(terrain(x, z) + k * .26, x < 9 && z > 0 ? .10 + k * .12 : -9), z));
    const more = (kind, cx, cz, n, sp, a, b) => { for (let i = 0; i < n; i++) { const q = r() * TAU, d = sp * Math.sqrt(r()), t = r.range(.4, .62), X = cx + Math.cos(q) * d, Z = cz + Math.sin(q) * d; if (clear(X, Z)) inst[kind][r.int(0, 1)].push({ x: X, z: Z, y: null, s: r.range(a, b), ry: r() * TAU, t: [t * r.range(.95, 1.2), t, t * .8] }); } }, peb = (cx, cz, n, sp) => { for (let i = 0; i < n; i++) { const q = r() * TAU, d = sp * Math.pow(r(), .8), X = cx + Math.cos(q) * d, Z = cz + Math.sin(q) * d; if (clear(X, Z)) inst.pebble[r.int(0, 2)].push({ x: X, z: Z, y: null, s: lerp(.03, .11, Math.pow(r(), 3)), ry: r() * TAU, t: r.range(.42, .58) }); } };
    for (const [x, z, n, sp] of [[13.2, -5.6, 40, 1.1], [14.6, -2.2, 46, 1.4], [13.3, .4, 34, .9], [14.4, 2.6, 44, 1.3], [16.2, .2, 40, 1.5], [15.2, 5.2, 36, 1.4], [16.6, -3.4, 34, 1.4]]) more('grass', x, z, n, sp, .5, 1.15); for (const [x, z, n, sp] of [[14.0, -1.0, 60, 1.6], [15.0, 3.4, 60, 1.8]]) peb(x, z, n, sp);
    more('reed', 8.6, 2.6, 16, .55, .8, 1.35); more('reed', 9.4, 4.3, 18, .8, .8, 1.3); more('grass', 11.5, -3.6, 24, .5, .5, 1.0); more('grass', 11.3, 2.2, 22, .6, .5, 1.0); more('grass', 12.5, -6.2, 16, .4, .5, 1.0); more('grass', 15.0, -11.2, 40, 1.0, .5, 1.1); more('grass', 18.9, -10.4, 34, .8, .5, 1.0); more('grass', 13.2, -13.6, 14, .4, .4, .9); more('grass', 20.0, -12.0, 26, .6, .5, 1.1); more('grass', 19.2, -5.6, 26, .7, .5, 1.0); peb(16.5, -8.4, 60, 2.2); peb(21.5, -7.1, 40, 1.4); peb(25.2, -7.0, 30, 1.2); peb(11.2, 2.7, 46, 1.0); peb(11.4, -5.2, 40, .8); peb(11.6, -.5, 34, .6); peb(5.5, 1.2, 26, .6); peb(9.2, 3.1, 30, .7); }
  for (const l of inst.pebble) for (const e of l) if (e.sink === undefined) e.sink = e.s * .3;
  const S = new Stage('A', { inst, cloths, leaves, nav: { no: [[26.0, -15, 28.4, -9.0], [25.5, -5.3, 28.4, 9]], x0: -10.4, z0: -17.6, x1: 28.4, z1: 6.4, top: 9, low: -1 }, rect: [-46, -18.2, 29, 30], water: { y: 0, rect: [-42, -11.6, 64, 48], sheet: [-41, -10.8, 62, 40.7], rip: [-10.6, -1.9, 20.48, 10.24] } });
  [[-1.05, -6.55], [-3.9, -9.2]].forEach(([x, z], i) => S.flame(x, LAND.y + 1.13, z, { group: 1, key: 'e' + i }));
  Object.assign(S.parts, { cut, brass, clayP }); for (const [k, x, y, z, kind, s] of [['e2', 4.1, .37, -1.45, 'post', 1], ['e3', -4.1, .36, -1.45, 'post', 1], ['e4', 3.95, 1.52, -4.95, 'stand', 1], ['e5', 6.9, 1.67, -8.6, 'stand', 1], ['e7', -7.0, 3.78, -9.0, 'saucer', 2.2], ['e8', -8.75, .42, 4.35, 'saucer', 1.9]]) S.lamp(x, y, z, kind, { group: 1, key: k, s });
  S.flame(-4.72, 1.98, 2.92, { group: 1, key: 'e6', size: .9 });   // the bearer's empty bowl   // the cold lamps wake with the terrace
  S.parts = { cut, cliff, sand, wood, bark, brass, clayP, farCut, farRock }; S.data = { gm: gm.elements, SC, floorY: gy + .9, glow: { p: Float32Array.from(glow.p), i: Uint32Array.from(glow.i) }, gate: { p: gp, y: gy, rotY } }; return S;
}
