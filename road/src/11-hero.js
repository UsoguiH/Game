// =====================================================================
// 11. THE COURIER
//     Local space: +z is forward, feet at y = 0, about 1.2 m to the top of the lantern.
// =====================================================================
const HEAD = V3(0, .905, .02);
// Bones carry world transforms. Clay is one mesh bent by two bones per vertex, so joints stay closed and cost no extra draw calls.
const BN = { pel: 0, chest: 1, head: 2, ua: [3, 5], fa: [4, 6], th: [7, 10], sh: [8, 11], ft: [9, 12], bag: 13, blade: 14 }, NB = 15;     // [left, right]
const RIG = { hipY: .318, hipX: .064, waist: .42, shX: .112, shY: .622, leg: [.142, .140], arm: [.135, .122], ankle: .046, bag: V3(.146, .402, -.022), blade: V3(-.160, .345, .070) };
const BIND = (() => { const b = Array.from({ length: NB }, () => V3()); b[BN.pel].set(0, RIG.hipY, 0); b[BN.chest].set(0, RIG.waist, 0); for (const s of [0, 1]) { b[BN.fa[s]].set(0, -RIG.arm[0], 0); b[BN.sh[s]].set(0, -RIG.leg[0], 0); } b[BN.bag].copy(RIG.bag); b[BN.blade].copy(RIG.blade); return b; })();
function buildHero() {
  const root = new THREE.Group(), mkG = () => { const g = new G(); g.skin = []; return g; }, clay = mkG(), brass = mkG(), leather = mkG(), bronze = mkG(), headB = mkG();
  const put = (dst, g, fn) => { const f = typeof fn === 'number' ? () => [fn, fn, 0] : fn; for (let i = 0; i < g.p.length; i += 3) dst.skin.push(...f(g.p[i], g.p[i + 1], g.p[i + 2])); dst.add(g); };
  const spine = (x, y) => [BN.pel, BN.chest, sstep(.35, .55, y)];
  // --- body: hand-thrown clay, pear shaped, slightly uneven ---
  put(clay, lathe([[.01, .262], [.055, .264], [.098, .285, .3], [.123, .33], [.124, .40], [.108, .47], [.098, .54], [.104, .60], [.110, .645], [.095, .685, .2], [.056, .71, .4], [.044, .735], [.01, .735]], 30, { rough: .010, seed: 2 }).map((x, y, z) => [x * 1.06, y, z * .90 + .012 * Math.sin((y - .27) * 7)]).normals(), spine);
  // limbs are modelled straight, hanging from their first joint, with a soft swell over the muscle and a pinched joint
  const limb = (l1, l2, r0, r1, sd) => { const L = l1 + l2, pts = []; for (let i = 0; i <= 18; i++) pts.push(V3(0, .012 - (L + .012) * i / 18, 0)); return tube(pts, (t, a) => { const y = t * L; return lerp(r0, r1, t) * (1 + .13 * Math.sin(Math.PI * clamp(y / l1)) + .12 * Math.sin(Math.PI * clamp((y - l1) / l2)) - .10 * Math.exp(-(((y - l1) / .012) ** 2)) + .035 * noise3(t * 9, sd, Math.cos(a)) + .03 * Math.cos(a - .6)); }, 14, { edge: t => { const y = Math.abs(t * L - l1); return y > .008 && y < .02 ? .5 : t < .05 || t > .95 ? .5 : 0; } }); };
  const bend = (a, b, l1, w = .020) => (x, y) => [a, b, sstep(l1 - w, l1 + w, -y)];
  for (const s of [0, 1]) { const sg = s ? -1 : 1;
    put(clay, limb(RIG.leg[0], RIG.leg[1], .044, .031, 3 + s), bend(BN.th[s], BN.sh[s], RIG.leg[0]));
    put(clay, lathe([[.01, 0], [.050, 0, .3], [.060, .014, .5], [.058, .04], [.044, .070], [.030, .085], [.01, .09]], 22, { rough: .006, seed: 3 + s }).map((a, b, c) => [a * .84 + sg * .006 * sstep(0, .06, c), b * (c > 0 ? 1 - c * 2.2 : 1), c * 1.46 + (c > 0 ? .020 : 0)]).normals().move(0, -RIG.ankle, 0), BN.ft[s]);
    put(clay, limb(RIG.arm[0], RIG.arm[1], .035, .025, 7 + s), bend(BN.ua[s], BN.fa[s], RIG.arm[0]));
    put(clay, boulder(.037, 3 + s * 2, { det: 3, flat: 1.12 }).move(0, -RIG.arm[0] - RIG.arm[1] - .006, .004), BN.fa[s]);
    put(clay, tube(curve([V3(sg * .020, 0, .022), V3(sg * -.012, -.004, .040), V3(sg * -.022, -.020, .044)], 6), .0125, 8).move(0, -RIG.arm[0] - RIG.arm[1] - .002, 0), BN.fa[s]);     // thumb
  }
  // --- brass fittings ---
  put(brass, lathe([[.052, .705, .6], [.066, .712, 1], [.066, .730, 1], [.050, .742, .6]], 28), BN.chest); put(brass, lathe([[.118, .392, .2], [.130, .398, 1], [.128, .420, 1], [.115, .426, .2]], 34).map((x, y, z) => [x * 1.06, y, z * .93]).normals(), spine); put(brass, block(.05, .042, .014, { b: .006, cell: .1 }).move(0, .409, .126), spine);
  for (const s of [0, 1]) for (const e of [-1, 1]) put(brass, lathe([[.001, 0, .4], [.012, 0, .8], [.012, .004, 1], [.007, .008, 1], [.001, .009, .8]], 12).rot(0, 0, -e * Math.PI / 2).move(e * .037, 0, 0), [BN.th, BN.ua][0][s]);                             // pivot pins at the hips
  // --- head: round lantern. Shell is a sphere open to the front, with a heavy rim ---
  const R = .196, op = 1.18, sh = [], sh2 = []; for (let i = 0; i <= 18; i++) { const a = lerp(op, Math.PI - .001, i / 18); const ridge = (i === 7 || i === 12) ? .006 : 0; sh.push([Math.sin(a) * (R + ridge), Math.cos(a) * (R + ridge), ridge ? 1 : .12]); sh2.push([Math.sin(a) * (R - .012), Math.cos(a) * (R - .012), 0]); }
  const toFwd = g => g.rot(Math.PI / 2, 0, 0), H = g => put(headB, g, BN.head); H(toFwd(lathe(sh.reverse(), 44))); H(toFwd(lathe(sh2, 36)));
  const ry = Math.cos(op) * R, rr = Math.sin(op) * R; H(toFwd(lathe([[rr - .014, ry - .010, .5], [rr + .012, ry - .012, .8], [rr + .020, ry, 1], [rr + .014, ry + .016, 1], [rr - .004, ry + .020, 1], [rr - .018, ry + .010, .8], [rr - .014, ry - .010, .5]], 48)));
  for (let k = 0; k < 8; k++) { const a = k / 8 * TAU + .2; H(lathe([[.0075, 0, .8], [.0075, .006, 1], [.004, .010, 1], [.0005, .011, 1]], 8).rot(Math.PI / 2, 0, 0).move(Math.cos(a) * rr, Math.sin(a) * rr, ry + .016)); }
  H(lathe([[.092, .160, .3], [.098, .172, 1], [.082, .186, .8], [.050, .196, .2], [.046, .222, .2], [.066, .232, 1], [.070, .240, 1], [.040, .258, .7], [.014, .268, .8], [.012, .280, .6], [.001, .282]], 32));
  { const p = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * TAU; p.push(V3(Math.cos(a) * .038, .318 + Math.sin(a) * .038, 0)); } H(tube(p, .0068, 8, { edge: () => .9, cap: false }).rot(0, .5, 0)); }
  for (const s of [-1, 1]) H(lathe([[.001, 0, 0], [.034, 0, .6], [.038, .008, 1], [.032, .018, 1], [.014, .022, .5], [.012, .034, 1], [.001, .036, 1]], 20).rot(0, 0, -s * Math.PI / 2).move(s * (R - .006), .0, -.01));
  H(lathe([[.060, -.205, .6], [.078, -.190, 1], [.070, -.170, .6], [.040, -.160, 0]], 28)); H(lathe([[.001, -.150], [.042, -.150, .5], [.046, -.138, 1], [.018, -.128, .7], [.012, -.100, .7], [.001, -.098]], 20));                                // collar and burner
  const glass = []; for (let i = 0; i <= 14; i++) { const a = lerp(.001, op, i / 14); glass.push([Math.sin(a) * (R - .004), Math.cos(a) * (R - .004) * .93 + .004]); }
  const glassG = toFwd(lathe(glass.reverse(), 40)).build();
  // --- satchel, strap, blade ---
  { const s = block(.130, .105, .052, { b: .014, cell: .04, rough: .006 }); put(leather, s.clone().rot(.05, 1.28, .10).move(.148, .325, -.020), BN.bag); put(leather, block(.136, .060, .060, { b: .012, cell: .04, rough: .005 }).rot(.05, 1.28, .10).move(.151, .355, -.020), BN.bag); put(bronze, block(.018, .024, .010, { b: .003, cell: .1 }).rot(0, 1.28, .10).move(.184, .334, -.010), BN.bag);
    const st = curve([V3(.150, .375, -.030), V3(.130, .47, .062), V3(.060, .575, .098), V3(-.040, .668, .080), V3(-.082, .702, .010), V3(-.050, .66, -.082), V3(.050, .55, -.108), V3(.130, .42, -.075), V3(.150, .375, -.030)], 44); put(leather, tube(st, (t, a) => .0068 + .0075 * Math.abs(Math.cos(a)), 8, { cap: false }), (x, y) => y < .43 ? [BN.bag, BN.pel, sstep(.39, .43, y)] : [BN.pel, BN.chest, sstep(.43, .55, y)]); }
  { const b = new G(), L = .36, n = 9; for (let i = 0; i <= n; i++) { const t = i / n, w = .026 * (1 - .15 * t) * (t > .8 ? 1 - Math.pow((t - .8) / .2, 1.6) * .96 : 1), c = .010 * t * t * 2; for (const [x, z, e] of [[-w + c, 0, 1], [c * .8 - .002, .0062, .1], [w * .8 + c, .001, .1], [c * .8 - .002, -.0062, .1]]) b.vert(x, -t * L - .02, z, e); } for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { const a = i * 4 + k, d = i * 4 + (k + 1) % 4; b.quad(a, a + 4, d + 4, d); } b.normals();
    b.add(block(.074, .016, .020, { b: .005, cell: .05 }).move(0, -.018, 0)); b.add(lathe([[.001, -.012], [.010, -.012, .3], [.011, .05, .3], [.009, .07], [.014, .078, 1], [.012, .092, 1], [.001, .096]], 12)); put(bronze, b.rot(.95, .25, .10).move(-.166, .350, .060), BN.blade); }
  const uBones = { value: Array.from({ length: NB }, () => new THREE.Matrix4()) }, hx = { uBones, uWetLine: { value: new THREE.Vector2(-9, 0) } }, B = { bake: 'uni', extra: hx }, D = { BONES: NB };
  const M = { clay: makeMat('clay', { ...B, defines: D }), brass: makeMat('brass', { ...B, defines: D, side: THREE.DoubleSide }), leather: makeMat('leather', { ...B, defines: D }), cape: makeMat('cloth', { ...B, side: THREE.DoubleSide, defines: { CLOTH_STRIPE: '0.' } }) };
  const mk = (g, m) => { const b = g.build(); b.setAttribute('aSkin', new THREE.BufferAttribute(new Float32Array(g.skin), 3)); const o = new THREE.Mesh(b, m); o.frustumCulled = false; o.userData.cast = true; o.userData.near = true; root.add(o); return o; };
  mk(clay, M.clay); mk(brass, M.brass); mk(leather, M.leather); mk(bronze, M.brass); mk(headB, M.brass).userData.noLantern = true;
  const glassM = makeGlass(glassG); glassM.matrixAutoUpdate = false; glassM.matrixWorldAutoUpdate = false; glassM.frustumCulled = false;
  const cape = new Cape(M.cape); cape.mesh.userData.near = true; root.add(cape.mesh);
  return { root, glass: glassM, M, cape, bones: uBones.value, wetLine: hx.uWetLine.value, bakeV: [0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0], setBake(b, k = 1) { for (let i = 0; i < 11; i++) this.bakeV[i] += (b[i] - this.bakeV[i]) * k; for (const m in M) putLight(M[m].uniforms, this.bakeV); } };
}
// Verlet cape, pinned round the shoulders, colliding with the body
class Cape {
  constructor(mat) {
    const W = this.W = 15, H = this.H = 13; this.p = new Float32Array(W * H * 3); this.q = new Float32Array(W * H * 3); this.a = new Float32Array(W * H * 3); this.r = new Float32Array(W * H * 3); this.v = V3(); this.inv = new THREE.Matrix4(); this.first = true;
    const g = this.geo = new THREE.BufferGeometry(), col = new Float32Array(W * H * 4), uv = new Float32Array(W * H * 2), idx = [];
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = j * W + i, hem = j === H - 1 ? 1 : 0, r = hash3(i, j, 5) * .012; const c = hem ? [.20, .12, .16] : [.024 + r, .024 + r, .098 + r * 2]; col.set([...c, 0], k * 4); uv.set([i / (W - 1) * .9, j / (H - 1) * .62], k * 2); if (i < W - 1 && j < H - 1) { if (j === H - 2 && hash3(i, 3, 9) < .34) continue; idx.push(k, k + W, k + W + 1, k, k + W + 1, k + 1); } }
    g.setAttribute('position', new THREE.BufferAttribute(this.r, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(W * H * 3), 3)); g.setAttribute('aCol', new THREE.BufferAttribute(col, 4)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
    this.mesh = new THREE.Mesh(g, mat); this.mesh.frustumCulled = false; this.mesh.userData.cast = true;
    this.rest = (i, j, out) => { const a = lerp(-1.95, 1.95, i / (W - 1)), t = j / (H - 1), r = lerp(.105, .300, Math.pow(t, .85)); return out.set(Math.sin(a) * r * 1.08, .712 - t * .545 - .035 * Math.abs(Math.sin(a)) * (1 - t), -Math.cos(a) * r * lerp(.82, 1.0, t)); };
  }
  step(dt, m, time, caps = []) {
    const { W, H, p, q, v } = this, w = U.uWind.value; this.inv.copy(m).invert(); this.a.set(p);
    if (this.first) { for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { this.rest(i, j, v).applyMatrix4(m); const k = (j * W + i) * 3; p.set([v.x, v.y, v.z], k); q.set([v.x, v.y, v.z], k); } this.first = false; const a = V3(), b = V3(); this.dx = []; this.dy = []; for (let j = 0; j < H; j++) { this.rest(3, j, a); this.rest(4, j, b); this.dx.push(a.distanceTo(b)); if (j < H - 1) { this.rest(7, j, a); this.rest(7, j + 1, b); this.dy.push(a.distanceTo(b)); } } }
    for (let j = 1; j < H; j++) for (let i = 0; i < W; i++) { const k = (j * W + i) * 3, x = p[k], z = p[k + 2], s = x * w.x + z * w.y, g = (.55 + .3 * Math.sin(s * .32 - time * 1.05) + .22 * Math.sin(s * .11 - time * .47 + 1.7) + .3 * Math.sin(s * 5 - time * 5.2 + j * .5)) * w.z * (j / H); const ax = w.x * g * 4.2, az = w.y * g * 4.2, ay = -12.5 + g * .9; const f = .972; for (let e = 0; e < 3; e++) { const a = e === 0 ? ax : e === 1 ? ay : az, c = p[k + e]; p[k + e] = c + clamp(c - q[k + e], -.09, .09) * f + a * dt * dt; q[k + e] = c; } }
    for (let i = 0; i < W; i++) { this.rest(i, 0, v).applyMatrix4(m); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z; }
    const link = (a, b, L, k) => { const dx = p[b] - p[a], dy = p[b + 1] - p[a + 1], dz = p[b + 2] - p[a + 2], d = Math.hypot(dx, dy, dz) || 1e-6, wa = a < W * 3 ? 0 : 1, wb = b < W * 3 ? 0 : 1, s = (d - L) / d * k / Math.max(1, wa + wb); p[a] += dx * s * wa; p[a + 1] += dy * s * wa; p[a + 2] += dz * s * wa; p[b] -= dx * s * wb; p[b + 1] -= dy * s * wb; p[b + 2] -= dz * s * wb; };
    for (let it = 0; it < 6; it++) { for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = (j * W + i) * 3; if (j < H - 1) link(k, k + W * 3, this.dy[j], 1); if (i < W - 1) link(k, k + 3, this.dx[j], .8); if (i < W - 2) link(k, k + 6, this.dx[j] * 1.96, .25); if (j < H - 2) link(k, k + W * 6, this.dy[j] * 2, .3); }
      for (let j = 1; j < H; j++) for (let i = 0; i < W; i++) { const k = (j * W + i) * 3; v.set(p[k], p[k + 1], p[k + 2]).applyMatrix4(this.inv); const r = v.y > .28 ? .142 : .125, d = Math.hypot(v.x * .92, v.z); if (d < r && v.y < .72) { const s = r / Math.max(d, .001); v.x *= s; v.z *= s; } if (v.y < .02) v.y = .02; if (v.z > .05 && Math.abs(v.x) < .16) v.z = .05; v.applyMatrix4(m); p[k] = v.x; p[k + 1] = v.y; p[k + 2] = v.z; }
      // arms, legs and blade push the cloth outwards, away from the body's axis, so nothing pokes through
      const cx = m.elements[12] + m.elements[4] * .4, cz = m.elements[14] + m.elements[6] * .4; for (const c of caps) { const ux = c[3] - c[0], uy = c[4] - c[1], uz = c[5] - c[2], uu = ux * ux + uy * uy + uz * uz || 1, r = c[6]; for (let k = W * 3; k < p.length; k += 3) { const px = p[k] - c[0], py = p[k + 1] - c[1], pz = p[k + 2] - c[2], t = clamp((px * ux + py * uy + pz * uz) / uu); let dx = px - ux * t, dy = py - uy * t, dz = pz - uz * t; if (Math.abs(dx) > r || Math.abs(dy) > r || Math.abs(dz) > r) continue; const d = Math.hypot(dx, dy, dz); if (d >= r) continue; let ox = c[0] + ux * t - cx, oz = c[2] + uz * t - cz; const ol = Math.hypot(ox, oz) || 1; dx = dx / r + ox / ol * .9; dz = dz / r + oz / ol * .9; dy /= r; const l = Math.hypot(dx, dy, dz) || 1, s = (r - d) / l; p[k] += dx * s; p[k + 1] += dy * s; p[k + 2] += dz * s; } } }
    if (this.floor !== undefined) { const f = this.floor + .012; for (let k = W * 3 + 1; k < p.length; k += 3) if (p[k] < f) p[k] = f; }
    if (this.fresh !== false) { this.a.set(p); this.fresh = false; }
  }
  show(k) { const { a, p, r } = this; for (let i = 0; i < r.length; i++) r[i] = a[i] + (p[i] - a[i]) * k; this.geo.attributes.position.needsUpdate = true; this.geo.computeVertexNormals(); }
  hold() { this.a.set(this.p); }
  shift(x, y, z) { for (const b of [this.p, this.q, this.a]) for (let i = 0; i < b.length; i += 3) { b[i] += x; b[i + 1] += y; b[i + 2] += z; } }
}
