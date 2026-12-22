// =====================================================================
// 7. MODULAR KIT
// =====================================================================
const TAU = Math.PI * 2;
// --- columns: fluted drums on a moulded base, with a stepped-petal capital -------------
function column(h, r, o = {}) {
  const { broken = 0, seed = 1, capital = true, base = true } = o, rnd = RNG(seed * 97 + 3), g = new G(); let y = 0;
  if (base) { g.add(block(r * 3.1, .16, r * 3.1, { b: .03, chips: 2, cell: .3 }).move(0, .08, 0)); y = .16;
    g.add(lathe([[r * 1.45, y, 0, 0], [r * 1.5, y + .04, .6, 0], [r * 1.5, y + .10, .6, 0], [r * 1.38, y + .15, 1, 0], [r * 1.22, y + .18, 0, 0], [r * 1.18, y + .24, .4, 0], [r * 1.26, y + .28, 1, 0], [r * 1.20, y + .33, .5, 0], [r * 1.0, y + .35, 0, 0]], 28)); y += .33; }
  let k = 0; while (y < h - .01) { let dh = Math.min(h - y, rnd.range(.62, .95)); if (h - y - dh < .3) dh = h - y; const last = y + dh >= h - .01, taper = v => r * (1 - .10 * v / Math.max(h, 3)), prof = [], n = 5;
    prof.push([taper(y) * .97, y, .7], [taper(y), y + .025, .8]); for (let q = 1; q < n; q++) prof.push([taper(y + dh * q / n), y + dh * q / n, 0]); prof.push([taper(y + dh), y + dh - .025, .8], [taper(y + dh) * .97, y + dh, .7], [r * .5, y + dh, 0], [.01, y + dh, 0]);
    const d = lathe(prof, 48, { flute: .10, flutes: 16, rough: .012, seed: seed + k });
    if (last && broken) { const tx = rnd.range(-1, 1) * broken, tz = rnd.range(-1, 1) * broken, y0 = y; d.map((x, yy, z, i) => { const cut = y0 + dh * .72 + x * tx * 1.6 + z * tz * 1.6 + fbm3(x * 5 + seed, 2, z * 5, 3) * .22; if (yy > cut) { d.c[i * 4 + 3] = .5; return [x, cut + noise3(x * 11, yy * 3, z * 11) * .025, z]; } return [x, yy, z]; }).normals(); }
    const a = rnd.range(-.012, .012); d.rot(0, rnd() * .3, 0).move(rnd.range(-.012, .012), 0, rnd.range(-.012, .012)); const t = rnd.range(.45, .55); d.tint(t + .01, t, t - .01); g.add(d); y += dh; k++; }
  if (!broken && capital) { const R = r * .92; g.add(lathe([[R, y, 0, 0], [R * 1.12, y + .03, 1, 0], [R * 1.12, y + .08, 1, 0], [R * 1.0, y + .11, 0, 0], [R * 1.06, y + .2, 0, 0], [R * 1.3, y + .36, .3, 0], [R * 1.62, y + .46, 1, 0], [R * 1.55, y + .5, .5, 0], [.01, y + .5, 0, 0]], 32));
    for (let q = 0; q < 8; q++) { const a = q / 8 * TAU; g.add(block(.09, .22, .07, { b: .02, cell: .2 }).rot(0, 0, -.32).move(R * 1.28, y + .3, 0).rot(0, a, 0)); }
    g.add(block(r * 3.3, .17, r * 3.3, { b: .025, chips: 1, cell: .3 }).move(0, y + .58, 0)); }
  return g;
}
// --- arch from tapered voussoirs; keep(t) decides which stones survive -------------------
function archRing(R, th, depth, n, o = {}) {
  const { keep = () => true, seed = 3, a0 = 0, a1 = Math.PI, proud = 0 } = o, g = new G(), rnd = RNG(seed); const da = (a1 - a0) / n;
  for (let i = 0; i < n; i++) { const t = (i + .5) / n; if (!keep(t)) continue; const a = a0 + (i + .5) * da, Rm = R + th / 2, key = Math.abs(t - .5) < .5 / n; const ex = key ? .12 : rnd.range(0, .025);
    const v = block(da * Rm - .014, th + ex, depth + (key ? .1 : rnd.range(-.03, .03)) + proud, { b: .024, cell: .22, chips: rnd() < .5 ? 2 : 0, crack: .3 });
    v.map((x, y, z) => { const aa = a - x / Rm, rr = Rm + ex / 2 + y; return [Math.cos(aa) * rr, Math.sin(aa) * rr, z]; }).normals(); g.add(v); }
  return g;
}
// --- running wall of coursed blocks, origin at left-bottom, along +x, thickness in z ---------
function wall(len, h, th, o = {}) {
  const { course = .42, seed = 1, top = null, skip = 0, bl = 1, chips = .35 } = o, rnd = RNG(seed * 57 + 1), g = new G(); let y = 0, r = 0;
  while (y < h - .05) { const ch = Math.min(h - y, course * rnd.range(.85, 1.18)); let x = r % 2 ? -rnd.range(.2, .5) * bl : 0;
    while (x < len - .02) { let w = bl * rnd.range(.65, 1.3); if (len - x - w < .3) w = len - x; const X0 = Math.max(0, x), X1 = Math.min(len, x + w); const cx = (X0 + X1) / 2; const lim = top ? top(cx) : h; const gone = y + ch * .5 > lim || (y > course && rnd() < skip);
      if (X1 - X0 > .06 && !gone) g.add(block(X1 - X0 - .012, ch - .01, th + rnd.range(-.035, .035), { b: .02, cell: .45, chips: rnd() < chips ? 1 : 0, crack: .3 }).rot(0, rnd.range(-.008, .008), rnd.range(-.004, .004)).move(cx, y + ch / 2, rnd.range(-.015, .015)));
      x += w; } y += ch; r++; }
  return g;
}
// --- paving: irregular slabs -------------------------------------------------------------
function paving(x0, x1, z0, z1, y, o = {}) {
  const { size = .95, seed = 1, wear = () => 0, miss = .04, thick = .16, jitter = .012, inside = () => true } = o, rnd = RNG(seed * 131 + 7), g = new G();
  let z = z0; while (z < z1 - .05) { let d = Math.min(z1 - z, size * rnd.range(.75, 1.15)); if (z1 - z - d < .3) d = z1 - z; let x = x0 - rnd() * .3; while (x < x1 - .02) { let w = size * rnd.range(.7, 1.5); if (x1 - x - w < .3) w = x1 - x; const X0 = Math.max(x0, x), X1 = Math.min(x1, x + w), cx = (X0 + X1) / 2, cz = z + d / 2;
      if (X1 - X0 > .1 && rnd() > miss && inside(cx, cz)) g.add(block(X1 - X0 - .014, thick, d - .014, { b: .018, cell: .48, chips: rnd() < .4 ? 1 : 0, crack: .28, wear: wear(cx, cz) }).rot(rnd.range(-.009, .009), rnd.range(-.012, .012), rnd.range(-.009, .009)).move(cx, y - thick / 2 + rnd.range(-jitter, jitter), cz)); x += w; } z += d; }
  return g;
}
// --- palm: ringed curved trunk + bent fronds made of real leaflets ---------------------------
function palmTrunk(h, lean, dir, seed) {
  const rnd = RNG(seed * 11), pts = []; for (let i = 0; i <= 8; i++) { const t = i / 8; const l = lean * (t * t * .75 + t * .25) + Math.sin(t * 3.1) * lean * .16; pts.push(V3(Math.cos(dir) * l + rnd.range(-.03, .03) * h * .3, t * h, Math.sin(dir) * l + rnd.range(-.03, .03) * h * .3)); }
  const rings = Math.round(h * 7), P = curve(pts, rings * 4); const g = tube(P, (t, a) => { const s = (t * rings) % 1, k = a / TAU * 7 + Math.floor(t * rings) * .5; return h * .031 * (1.18 - .42 * t + .5 * Math.exp(-t * 16) + .28 * sstep(.9, 1, t)) * (1 + .13 * s + .045 * Math.cos(k * TAU)); }, 14, { edge: t => { const s = (t * rings) % 1; return s > .6 ? 1 : 0; } });
  g.top = P[P.length - 1]; return g;
}
function frond(seed, len = 2.5) {
  const rnd = RNG(seed * 19 + 1), g = new G(), n = 30, droop = rnd.range(.75, 1.1), side = rnd.range(-.22, .22), at = t => V3(len * (t - .10 * t * t * droop), len * (.40 * t - .82 * droop * t * t), side * t * t * len * .6);
  const rp = []; for (let i = 0; i <= 14; i++) rp.push(at(i / 14)); const r = tube(rp, t => .024 * (1 - t * .85) * len / 2.5, 5); for (let k = 0; k < r.count; k++) r.u[k * 2] = .1; for (let k = 3; k < r.c.length; k += 4) r.c[k] = .25; g.add(r);
  for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const t = .10 + .9 * (i + rnd() * .5) / n, o = at(t), f = at(Math.min(1, t + .03)).sub(at(t - .03)).normalize(); if (rnd() < .05) continue;
    const L = len * .30 * Math.pow(Math.sin(Math.PI * Math.min(1, t * .80 + .17)), .7) * rnd.range(.85, 1.1), ang = lerp(1.25, .42, t) + rnd.range(-.08, .08), up = V3(0, 1, 0), lat = V3().crossVectors(up, f).normalize().multiplyScalar(s), nrm = V3().crossVectors(f, lat).multiplyScalar(s).normalize();
    const dir = f.clone().multiplyScalar(Math.cos(ang)).addScaledVector(lat, Math.sin(ang)).addScaledVector(nrm, .24).normalize(), wv = V3().crossVectors(nrm, dir).normalize(), W = .030 * len / 2.5; let prev = null; const S = 4;
    for (let q = 0; q <= S; q++) { const u = q / S, c = o.clone().addScaledVector(dir, L * u); c.y -= L * u * u * rnd.range(.34, .42); const w = W * (q === S ? .06 : Math.sin(Math.PI * (u * .72 + .2))); const e = clamp(.35 + u * .8); const a = g.vert(c.x - wv.x * w, c.y - wv.y * w + w * .35, c.z - wv.z * w, e, u, t), m = g.vert(c.x, c.y - w * .25, c.z, e, u, t), b = g.vert(c.x + wv.x * w, c.y + wv.y * w + w * .35, c.z + wv.z * w, e, u, t); if (prev) { g.quad(prev[0], prev[1], m, a); g.quad(prev[1], prev[2], b, m); } prev = [a, m, b]; } }
  g.n = []; return g.normals();
}
// --- grass / reed clump: uv.y = height for wind bending ------------------------------------
function blades(seed, o = {}) {
  const { n = 26, h = .55, spread = .16, w = .011, bend = .5 } = o, rnd = RNG(seed * 23 + 9), g = new G();
  for (let i = 0; i < n; i++) { const a = rnd() * TAU, r = Math.sqrt(rnd()) * spread, H = h * rnd.range(.5, 1.1), bx = Math.cos(a) * r, bz = Math.sin(a) * r, la = a + rnd.range(-.7, .7), B = bend * H * rnd.range(.3, 1.1), px = -Math.sin(la) * w, pz = Math.cos(la) * w, t = rnd.range(.38, .62); let p = null; const S = 5;
    for (let q = 0; q <= S; q++) { const u = q / S, k = 1 - Math.pow(u, 2.2) * .96, x = bx + Math.cos(la) * B * u * u, z = bz + Math.sin(la) * B * u * u, y = H * (u - .22 * u * u * bend) - .03; const c = [g.vert(x - px * k, y, z - pz * k, 1, u, u * Math.min(1.2, H / h)), g.vert(x + px * k, y, z + pz * k, 1, u, u * Math.min(1.2, H / h))]; for (const v of c) { g.c[v * 4] = t; g.c[v * 4 + 1] = t; g.c[v * 4 + 2] = t; } if (p) g.quad(p[0], p[1], c[1], c[0]); p = c; } }
  return g.normals();
}
function vine(pts, seed, o = {}) {                                   // creeping vine: stem + paired leaves
  const { leaf = .075, every = .06, tubeR = .010 } = o, rnd = RNG(seed * 5 + 2), P = curve(pts, 26), g = new G(), st = tube(P, t => tubeR * (1 - .6 * t), 5); for (let k = 0; k < st.count; k++) { st.u[k * 2] = 0; st.u[k * 2 + 1] = .05; } g.add(st);
  const L = new THREE.CatmullRomCurve3(pts), n = Math.round(L.getLength() / every); for (let i = 0; i < n; i++) { const p = L.getPoint(i / n), a = rnd() * TAU, s = leaf * rnd.range(.5, 1.25), lf = new G(), t = rnd.range(.36, .64); const c = lf.vert(0, 0, 0, .3, 0, .2), N = 7; const ring = []; for (let q = 0; q < N; q++) { const an = q / (N - 1) * 5 - 2.5, rr = s * (1.05 - .38 * Math.abs(an) / 2.5) * (q % 2 ? .82 : 1); ring.push(lf.vert(Math.cos(an) * rr * .8 + s * .5, -Math.abs(Math.sin(an)) * s * .18, Math.sin(an) * rr, .5, .8, .25)); } for (let q = 0; q < N - 1; q++) lf.tri(c, ring[q + 1], ring[q]); lf.tint(t); g.add(lf.normals().rot(rnd.range(-.5, .3), a, rnd.range(-.9, .2)).move(p.x + rnd.range(-.03, .03), p.y, p.z + rnd.range(-.03, .03))); }
  return g;
}
function lily(seed) { const rnd = RNG(seed * 3), g = new G(), n = 26, R = rnd.range(.16, .32), c = g.vert(0, .012, 0, .2, .1, .1), a0 = rnd() * TAU; const r1 = [], r2 = []; for (let i = 0; i <= n; i++) { const t = i / n, a = a0 + t * (TAU - .34) + .17, w = 1 + .05 * Math.sin(a * 5 + seed), x = Math.cos(a), z = Math.sin(a); r1.push(g.vert(x * R * .62 * w, .014, z * R * .62 * w, .15, .2, .2)); r2.push(g.vert(x * R * w, .012 + .018 * (rnd() * .6 + .4), z * R * w, .35, .35, .45)); } for (let i = 0; i < n; i++) { g.tri(c, r1[i + 1], r1[i]); g.quad(r1[i], r1[i + 1], r2[i + 1], r2[i]); } const t = rnd.range(.42, .62); return g.tint(t, t, t * .9).normals(); }
// --- props ---------------------------------------------------------------------------------
function jar(s, seed) { const rnd = RNG(seed * 41 + 3), k = rnd.range(.85, 1.2), nk = rnd.range(.36, .5); const p = [[.10, 0], [.17, .01, .4], [.20, .05], [.30 * k, .22], [.345 * k, .38], [.33 * k, .52], [.24 * k, .66], [nk * .42, .74], [nk * .38, .82], [nk * .46, .87, .6], [nk * .56, .90, 1], [nk * .55, .925, 1], [nk * .44, .92, .5], [nk * .34, .84], [.01, .70]];
  const g = lathe(p.map(q => [q[0] * s, q[1] * s, q[2] || 0]), 30, { rough: .018 * s, seed }); if (rnd() < .7) for (const a of [0, Math.PI]) { const h = tube(curve([V3(.17 * s, .85 * s, 0), V3(.30 * s, .84 * s, 0), V3(.33 * k * s, .72 * s, 0), V3(.29 * k * s, .59 * s, 0)], 10), .024 * s, 7); g.add(h.rot(0, a, 0)); } const t = rnd.range(.42, .58); return g.tint(t, t * rnd.range(.95, 1.04), t); }
function boat(L = 3.2) {                                              // plank hull, high curved stem
  const g = new G(), n = 26, m = 9, W = .52, H = .46, shell = (off) => { const s = new G(); for (let i = 0; i <= n; i++) { const t = i / n * 2 - 1, w = W * Math.pow(1 - Math.pow(Math.abs(t), 2.6), .62) - off, sheer = .30 * Math.pow(Math.abs(t), 2.6) + (t > .8 ? (t - .8) * 1.5 : 0); for (let j = 0; j <= m; j++) { const a = j / m * Math.PI - Math.PI / 2, sx = Math.sin(a), step = .008 * (j % 2); s.vert(t * L / 2 * (1 + .05 * Math.abs(sx)), -H * Math.pow(Math.cos(a), .75) * (1 - .45 * Math.pow(Math.abs(t), 3)) + sheer + off * .5, sx * Math.max(.01, w) + Math.sign(sx) * step, (j === 0 || j === m) ? 1 : (j % 2) * .3); } } for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j; off ? s.quad(a, a + m + 1, a + m + 2, a + 1) : s.quad(a, a + 1, a + m + 2, a + m + 1); } return s.normals(); };
  g.add(shell(0)); g.add(shell(.035)); const hull = g.clone(); for (const s of [-1, 1]) { const pts = []; for (let i = 0; i <= 16; i++) { const t = i / 16 * 2 - 1, w = W * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(t), 2.6)), .62); pts.push(V3(t * L / 2 * 1.05, .30 * Math.pow(Math.abs(t), 2.6) + (t > .8 ? (t - .8) * 1.5 : 0) + .01, s * w)); } g.add(tube(pts, .028, 6, { edge: () => .7 })); }
  for (const x of [-.7, .1, .85]) g.add(block(.2, .035, .92, { b: .01, cell: .3 }).move(x, -.04, 0)); return g; }
const rope = (a, b, sag, r = .016) => { const pts = []; for (let i = 0; i <= 22; i++) { const t = i / 22; pts.push(a.clone().lerp(b, t).add(V3(0, -sag * 4 * t * (1 - t), 0))); } return tube(pts, (t, an) => r * (1 + .16 * Math.sin(an * 3 + t * 220)), 6); };
// Cloth grid between corner points; aCol.a = freedom to move in the wind
function cloth(fn, nu, nv, tear, seed, col) { const g = new G(), keep = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, r = fn(u, v); const id = g.vert(r[0], r[1], r[2], r[3], u * (r[4] || 1), v * (r[5] || 1)); g.c[id * 4] = col[0]; g.c[id * 4 + 1] = col[1]; g.c[id * 4 + 2] = col[2]; keep.push(!tear(u, v)); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i; if (keep[a] && keep[a + 1] && keep[a + nu + 1] && keep[a + nu + 2]) g.quad(a, a + nu + 1, a + nu + 2, a + 1); } return g.normals(); }
// Robed bearer with a worn, faceless disc for a head, holding an empty lamp bowl (an echo of the hero). Faces +x.
function statue(seed) { const g = new G(); g.add(block(1.1, .5, 1.1, { b: .03, chips: 3, cell: .25 }).move(0, .25, 0)); g.add(block(.92, .14, .92, { b: .03, cell: .3 }).move(0, .57, 0));
  g.add(lathe([[.36, .63, .5], [.375, .68, .8], [.33, .84], [.285, 1.05], [.245, 1.28], [.225, 1.42], [.01, 1.44]], 60, { flute: .085, flutes: 15, rough: .02, seed }).map((x, y, z) => [x * .92, y, z * 1.06]).normals());
  g.add(lathe([[.285, 1.10, .9], [.292, 1.13, 1], [.285, 1.26, .1], [.262, 1.42, .1], [.20, 1.56, .3], [.11, 1.64, .4], [.085, 1.70], [.01, 1.71]], 44, { flute: .035, flutes: 9, rough: .025, seed: seed + 3 }).map((x, y, z) => [x * .92, y + .05 * Math.cos(Math.atan2(z, x)) * (y < 1.2 ? 1 : 0), z * 1.10]).normals());
  for (const s of [-1, 1]) g.add(tube(curve([V3(.10, 1.36, s * .24), V3(.24, 1.17, s * .24), V3(.37, 1.13, s * .10)], 12), t => .070 - .022 * t, 10, { edge: t => (t > .9 ? .8 : .1) }));
  g.add(lathe([[.01, 1.10], [.07, 1.10, .5], [.15, 1.15, .3], [.185, 1.215, 1], [.175, 1.225, 1], [.12, 1.18], [.01, 1.16]], 26).move(.40, 0, 0));
  g.add(lathe([[.01, -.055], [.225, -.055, .7], [.245, -.035, 1], [.245, .035, 1], [.225, .058, 1], [.185, .058, .8], [.172, .030, 0], [.06, .026, 0], [.05, .045, .8], [.01, .048, .6]], 44, { rough: .015, seed }).rot(0, 0, -Math.PI / 2 - .10).move(.03, 1.93, 0)); return g; }
// Carved doorway of a drowned house: stepped frame, engaged pilasters, half-crowstep crown. Faces +x, centred on z=0.
function houseFront(w, h, o = {}) { const g = new G(), P = (t, hh, d, y, z, x = 0, op = {}) => g.add(block(t, hh, d, { b: .03, cell: .4, chips: 1, ...op }).move(x, y + hh / 2, z));
  for (const s of [-1, 1]) { P(.30, h * .70, .42, 0, s * (w / 2 - .22), .06); P(.36, .16, .56, h * .70, s * (w / 2 - .22), .08); P(.36, .14, .54, 0, s * (w / 2 - .22), .08); P(.20, h * .56, .22, 0, s * .72, .06); }
  P(.24, .24, 1.9, h * .56, 0, .06); P(.34, .12, 2.2, h * .56 + .24, 0, .10); P(.40, .20, w + .22, h * .70 + .16, 0, .10, { chips: 3 }); P(.52, .11, w + .42, h * .70 + .36, 0, .14, { chips: 3 }); P(.34, .30, w + .02, h * .70 + .47, 0, .04);
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) P(.34, .235, (w * .5) * (1 - i * .24) - .06, h * .70 + .77 + i * .235, s * (w * .25 + (w * .5) * i * .12), .02, { chips: i === 3 ? 3 : 1 });
  g.add(archRing(.40, .10, .24, 9, { seed: 5 }).rot(0, Math.PI / 2, 0).move(.06, h * .56 + .36, 0)); return g; }

// --- THE GREAT GATE: at a glance a temple front, at a second glance a kneeling giant ----------
// Faces +z, centred on x = 0, base at y = 0. About 12 heroes tall.
function greatGate(fine = 1) {
  const g = new G(), glow = new G(), crack = new G(), S = (w, h, d, x, y, z, o = {}) => g.add(block(w, h, d, { b: fine < 1 ? .06 : .09, rough: .03, tint: .03, ...o, cell: (o.cell || 1) * fine, chips: (o.chips ?? 1) + (fine < 1 ? 1 : 0), crack: fine < 1 ? .4 : 0 }).move(x, y + h / 2, z));
  for (let i = 0; i < 6; i++) S(17 - i * 1.1, .32, 1.1, 0, i * .32, 4.4 - i * .62, { chips: 0 });                        // approach steps
  const B = 1.92; S(16.4, 11.0, 1.4, 0, B, -2.6, { chips: 0, tint: 0, cell: 1.6 });                                          // back wall
  for (const s of [-1, 1]) { S(2.5, 1.0, 2.5, s * 5.6, B, .2); S(2.0, 1.4, 2.1, s * 5.6, B + 1.0, .2);                     // fists planted as plinths
    for (let k = 0; k < 4; k++) S(.36, .62, .5, s * 5.6 + (k - 1.5) * .47, B + .12, 1.42, { b: .07, chips: 0 });
    S(1.7, 2.9, 1.8, s * 5.62, B + 2.4, 0); S(2.0, .5, 2.1, s * 5.62, B + 5.3, 0); S(1.85, 2.0, 1.95, s * 5.5, B + 5.8, -.1);  // forearm, elbow band, upper arm
    S(3.1, 1.7, 2.7, s * 5.2, B + 7.7, -.2, { chips: 3 }); S(2.5, .45, 2.3, s * 5.2, B + 9.4, -.3);                      // shoulder
    g.add(column(6.1, .42, { seed: 5 + s, base: true }).move(s * 3.15, B, -.6)); g.add(column(6.1, .42, { seed: 9 + s }).move(s * 7.7, B, -1.2));
    S(.55, 5.0, .7, s * 2.02, B, -1.5); S(.28, 4.7, .5, s * 1.62, B, -1.7);
    for (let i = 0; i < 5; i++) S(3.0 - i * .58, .52, 1.3, s * (6.5 - i * .29 + .0), B + 9.85 + i * .52, -1.5, { chips: 2 });     // crowstep half crowns
  }
  S(4.6, .55, .9, 0, B + 4.9, -1.35); S(5.3, .30, 1.15, 0, B + 5.45, -1.25);                                                // door lintel
  S(8.4, .62, 1.7, 0, B + 6.85, -.75); S(9.2, .34, 2.1, 0, B + 7.47, -.65);                                                // chest entablature
  for (let i = 0; i < 9; i++) S(.40, .34, .3, -3.6 + i * .9, B + 6.95, .2, { b: .05, chips: 0 });
  S(5.4, 1.9, 1.6, 0, B + 7.8, -1.0); S(4.2, .4, 2.0, 0, B + 9.7, -.9);                                                    // breast, collar
  g.add(lathe([[2.05, 0, .5], [2.1, .12, 1], [2.1, .75, 1], [1.95, .92, 1], [1.7, .92, .4], [1.62, .74, 0], [1.2, .74, 0], [1.12, .86, .8], [.8, .86, .8], [.72, .7, 0], [.01, .7, 0]], 44, { rough: .03 }).rot(Math.PI / 2, 0, 0).move(0, B + 11.7, -1.2)); // the bowed disc head
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; g.add(block(.22, .5, .3, { b: .05 }).move(0, 1.42, 0).rot(0, 0, a).move(0, B + 11.7, -.42)); }
  for (let i = 0; i < 4; i++) S(5.6 - i * 1.25, .5, 1.5, 0, B + 13.5 + i * .5, -1.9, { chips: 2 });
  S(1.5, 4.8, .35, -.80, B, -1.95, { chips: 0 }); S(1.5, 4.8, .35, .80, B, -1.95, { chips: 0 });                            // door leaves
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) S(1.05, .8, .16, s * .80, B + .35 + i * 1.1, -1.72, { b: .06, chips: 0 });
  const q = (T, x0, x1, y0, y1, z) => { const a = T.vert(x0, y0, z), b = T.vert(x1, y0, z), c = T.vert(x1, y1, z), d = T.vert(x0, y1, z); T.quad(a, b, c, d); };
  q(glow, -.24, .24, B + .02, B + 4.8, -1.74);
  for (const s of [-1, 1]) for (const [x, y] of [[4.4, 2.6], [4.4, 5.0]]) q(glow, s * x - .13, s * x + .13, B + y, B + y + .55, -1.86);
  return { g, glow };
}
