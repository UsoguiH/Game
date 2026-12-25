# shared by both fighters; executed inside hero.py / noon.py after SHAPE and materials exist
D2 = math.pi / 180
V, J, bi, TIP = body.build(**SHAPE); F, G = body.base()[1:]; WB = body.weights(); BN = list(body.BN); PAR = dict(body.PAR)
dom = np.array([BN[i] for i in WB.argmax(1)]); dom0 = np.array([d.split('.')[0] for d in dom]); side = np.array([d[-2:] if d[-2:] in ('.L', '.R') else '' for d in dom])
bodyF = [f for f, g in zip(F, G) if g == 'body']; tights = [f for f, g in zip(F, G) if g == 'helper-tights']; cen = lambda f: V[f].mean(0); isb = lambda f, *n: dom0[f[0]] in n
TORSO = ('hips', 'spine1', 'spine2', 'spine3', 'shoulder', 'neck')
# ---- body colliders
torsoO = grab(V, bodyF, lambda f: isb(f, *TORSO) and abs(cen(f)[0]) < .23, None, 'torsoO'); Bt = bvh(torsoO); fullO = grab(V, bodyF, lambda f: True, None, 'full'); col = grab(V, tights, lambda f: True, None, 'col'); inflate(col, -.004)
hide = [torsoO, fullO, col]
neck, headj, s3 = J['neck'], J['head'], J['spine3']; wy = 1.035; eye = np.mean(V[np.unique(np.concatenate([np.array(f) for f, g in zip(F, G) if g == 'helper-l-eye']))], 0); print('eye', eye.round(3))
kd = cKDTree(V[bi])
hw = lambda p: min(np.linalg.norm(p - J['hand.L']), np.linalg.norm(p - J['hand.R']))
ay = J['foot.L'][1]; ky = J['shin.L'][1]
def tuck(o, wf, gap):
    p = verts(o); B = bvh(col); w = wf(p); q = p.copy()
    for i in np.nonzero(w > 0)[0]:
        c, n, _, _ = B.find_nearest(Vec(p[i])); c = np.array(c); n = np.array(n); d = (p[i] - c) @ n
        if d > gap: q[i] = p[i] - n * (d - gap) * w[i]
    setv(o, q)
def cull(o, f):                 # drop faces that can never be seen under armour
    import bmesh; bad = f(verts(o)); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v, b in zip(bm.verts, bad) if b], context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
def folds(o, s, amp, seed, wf):
    p = verts(o); n = noise3(p * np.array(s), 1., seed); m = noise3(p * np.array(s) * 1.9, 1., seed + 1); inflate(o, (amp * (1 - np.abs(n) * 3.2).clip(-.4, 1) * .8 + amp * .5 * (1 - np.abs(m) * 3.2).clip(-.3, 1)) * wf(p))
def armt(p):
    r = np.zeros(len(p))
    for s in ('.L', '.R'): a, b = J['uparm' + s], J['foarm' + s]; ax = b - a; t = ((p - a) @ ax) / (ax @ ax); far = np.abs(p[:, 0]) > .22; r = np.maximum(r, np.clip((t - .44) / .1, 0, 1) * far * (np.sign(p[:, 0]) == np.sign(b[0])))
    return r
def gloves(sd, sx, CF, leather, leatherD, platem, rivm, W_=.84):
    H0, E0 = J['hand' + sd], J['foarm' + sd]
    # glove
    gl = grab(V, bodyF, lambda f: np.sign(cen(f)[0]) == sx and (dom0[f[0]] in ('hand', 'fotw') or dom0[f[0]] in body.FING) and np.dot(cen(f) - H0, norm(H0 - E0)) > -.055, leather, 'glove'); inflate(gl, .0032); mod(gl, 'SUBSURF', levels=1); inflate(gl, .0012 * noise3(verts(gl), 55)); mod(gl, 'DECIMATE', ratio=.42); part(gl, 'body', 2)
    cf = plate(lambda a, b: CF.at(a * 2 * np.pi, W_ + (1 - W_) * b, .0125 - .006 * b + .004 * (1 - b)), leatherD, 40, 6, thick=.003, lip=.0016, wrapa=True); part(cf, 'wrist' + sd, 2, 'cuff')
    # back-of-hand plate + knuckles
    kn = [J[f'f{i}a' + sd] for i in (2, 3, 4, 5)]; pal = norm(np.cross(kn[0] - kn[3], np.mean(kn, 0) - H0)); 
    if np.dot(pal, TIP['f1c' + sd] - kn[0]) > 0: pal = -pal
    Bg = bvh(gl); hv = []
    def onhand(p, off): h, n, _, _ = Bg.ray_cast(Vec(p + pal * .06), Vec(-pal), .12); return np.array(h) + pal * off if h is not None else p + pal * (.014 + off)
    X_ = np.linspace(.06, .94, 9); Y_ = np.linspace(.22, .90, 7); gridp = np.array([[onhand((1 - y) * H0 + y * (kn[0] * (1 - x) + kn[3] * x), .004) for x in X_] for y in Y_]); gridp = gaussian_filter(gridp, (1, 1.2, 0), mode='nearest')
    gfn = lambda a, b: np.stack([map_coordinates(gridp[..., i], [b * 6, a * 8], order=1) for i in range(3)], -1); plate.center = (H0 + np.mean(kn, 0)) / 2 - pal * .05; hp_ = plate(gfn, platem, 10, 7, thick=.0018, lip=.0014, lipw=.004); part([hp_] + surf_rivets(gfn, [(.1, .1), (.9, .1), (.12, .9), (.88, .9)], .003, rivm), 'hand' + sd, 1, 'handplate')
def boot(sd, sx, leatherD):
    ft = J['foot' + sd]; bo = grab(V, bodyF, lambda f: isb(f, 'foot', 'toe', 'shin') and np.sign(cen(f)[0]) == sx and cen(f)[1] < ay + .20, leatherD, 'boot'); inflate(bo, .010); act(bo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.fill_holes(sides=0); bpy.ops.object.mode_set(mode='OBJECT'); mod(bo, 'REMESH', mode='VOXEL', voxel_size=.007 if FAST else .0055); mod(bo, 'SMOOTH', iterations=30, factor=.5); inflate(bo, .007)
    p = verts(bo); cr = np.abs(np.sin(p[:, 1] * 95 + 6 * noise3(p, 9))) ** 3 * np.exp(-((p[:, 1] - ay - .035) / .05) ** 2) * (p[:, 2] < ft[2] + .10); inflate(bo, -.0045 * cr + .0012 * noise3(p, 40)); p = verts(bo); p[:, 1] = np.maximum(p[:, 1], .012); setv(bo, p); part(bo, 'body', 2, 'boot')
    q = p[p[:, 1] < .03]; zc = np.linspace(q[:, 2].min(), q[:, 2].max(), 26); lo = np.array([q[np.abs(q[:, 2] - z) < .010][:, 0].min() if (np.abs(q[:, 2] - z) < .010).any() else np.nan for z in zc]); hi_ = np.array([q[np.abs(q[:, 2] - z) < .010][:, 0].max() if (np.abs(q[:, 2] - z) < .010).any() else np.nan for z in zc]); ok = ~np.isnan(lo); zc, lo, hi_ = zc[ok], gaussian_filter1d(lo[ok], 1), gaussian_filter1d(hi_[ok], 1)
    out = np.concatenate([np.stack([hi_ + .004, zc], 1), np.stack([lo - .004, zc], 1)[::-1]]); out[:, 1] = (out[:, 1] - zc.mean()) * 1.03 + zc.mean(); K = len(out); lv = [(0., .985), (.003, 1.), (.019, 1.), (.022, .985)]; ce = out.mean(0); heel = lambda z: 0
    so = obj('sole', [((o_[0] - ce[0]) * s + ce[0], y, (o_[1] - ce[1]) * s + ce[1]) for y, s in lv for o_ in out], [(a * K + i, (a + 1) * K + i, (a + 1) * K + (i + 1) % K, a * K + (i + 1) % K) for a in range(3) for i in range(K)] + [tuple(range(K)), tuple(range(3 * K, 4 * K))[::-1]], leatherD, angle=.6); part(so, 'body', 2, 'sole')
    return bo, ft
