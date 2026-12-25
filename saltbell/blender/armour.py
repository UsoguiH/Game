"""Plate for both fighters, fitted to whatever they are wearing: every plate starts as a ray cast at the cloth from outside.
Returns dicts for ivara.py: o (object), w (bone or weighting rule), tris, uv, and plate (1 to 3) for the three that can be torn off."""
import math, numpy as np
import bpy
from kit import *
from helms import A3, unit, ss, sheet, bead, blade, dome, curve, barnacle, link_, blur

class Round:
    """The space round an axis: t runs along it, q turns about it from `front`."""
    def __init__(s, B, a, c, front, far=.42):
        s.B, s.a, s.ax = B, np.asarray(a, float), np.asarray(c, float) - a; s.u = unit(s.ax); s.f = unit(front - s.u * (np.asarray(front) @ s.u)); s.r = np.cross(s.u, s.f); s.far = far
    def way(s, q): q = np.asarray(q)[..., None]; return s.f * np.cos(q) + s.r * np.sin(q)
    def skin(s, T, Q, smooth, floor=.03):
        """How far out the cloth is, relaxed so a plate bridges the folds."""
        c = s.a + s.ax * T[..., None]; d = s.way(Q); R = np.full(T.shape, np.nan)
        for i in np.ndindex(T.shape):
            h = s.B.ray_cast(Vec(c[i] + d[i] * s.far), Vec(-d[i]), s.far)
            if h[0] is not None: R[i] = s.far - h[3]
        m = np.isfinite(R); R = np.where(m, R, np.nanmedian(R) if m.any() else floor); big = np.maximum(blur(R, smooth, mode='nearest'), floor); return np.maximum(big, blur(R, smooth * .4, mode='nearest') * .6 + big * .4)
    def at(s, T, Q, R): return s.a + s.ax * T[..., None] + s.way(Q) * R[..., None]
def grid(t0, t1, q0, q1, nv, nu): return np.meshgrid(np.linspace(t0, t1, nv), np.linspace(q0, q1, nu), indexing='ij')

def lames(R, cuts, qm, qh, m, rim, off=.012, flare=.010, swell=0., keel=0., step=.0035, over=.035, nu=90, nv=26, laps=0, taper=.0, thick=.0028, smooth=7, cage=.006, rimr=.0026):
    """A row of overlapping plates down an axis. `cuts` are the joints, `qm` the middle and `qh` half the wrap. Returns one object per plate, each with its rolled edge."""
    out = []; n = len(cuts) - 1; T, Q = grid(cuts[0], cuts[-1] + over, qm - qh, qm + qh, 60, nu); base = R.skin(T, Q, smooth)
    for i in range(n):
        T1, Q1 = grid(cuts[i], cuts[i + 1] + over, qm - qh, qm + qh, nv, nu); v = np.linspace(0, 1, nv)[:, None]; k = (Q1 - qm) / qh; row = (T1[:, 0] - cuts[0]) / (T[-1, 0] - cuts[0]) * 59; j = np.clip(row.astype(int), 0, 58); f = (row - j)[:, None]; r = base[j] * (1 - f) + base[j + 1] * f
        r = r + off + step * (n - 1 - i if step > 0 else i) * abs(step) / max(abs(step), 1e-9) + flare * v ** 2.2 + swell * (1 - k ** 2) * np.sin(math.pi * np.clip((T1 - cuts[0]) / (cuts[-1] - cuts[0]), 0, 1) * .8 + .5) + keel * np.exp(-np.abs(k) / .16) + .0014 * np.exp(-((v - .78) / .05) ** 2) - .008 * np.abs(k) ** 6
        if laps: g = (v * laps) % 1; r = r + .0065 * (g if False else g ** 1.0)
        cut_ = (T1[-1, 0] - T1[0, 0]) * taper * np.abs(k) ** 2.2 * v; P = R.at(T1 - cut_, Q1, r); o = sheet(P, m, 'lame', False, thick, -1, 0, .75); parts = [o]
        if rim is not None: E = R.at((T1 - cut_)[-1], Q1[-1], r[-1] + .0004); parts.append(bead(E, rimr, rim, 8))
        out.append((parts, P))
    return out
def rough(o, a=.0011, s=22, seed=3): q = verts(o); inflate(o, a * noise3(q, s, seed) + a * .35 * noise3(q, s * 4, seed + 1))
def studs(P, rows, cols, r, m, up=.0016):
    """Rivets on a finished plate, by fractions of its grid."""
    out = []; nv, nu = P.shape[:2]
    for a in rows:
        for b in cols: i, j = int(np.clip(a * (nv - 1), 1, nv - 2)), int(np.clip(b * (nu - 1), 1, nu - 2)); n = unit(np.cross(P[i, j + 1] - P[i, j - 1], P[i + 1, j] - P[i - 1, j])); out.append((P[i, j], n))
    c = P.reshape(-1, 3).mean(0); s = np.sign(np.mean([n @ (p - c) for p, n in out])) or 1; return [dome(p + n * s * up, n * s, r, m, .7) for p, n in out]

def ivara(J, M, B, extra):
    steel, gold = M['steel'], M['gold']; out = []; add = lambda o, w, tris, uv=1.5, **k: out.append(dict(o=o, w=w, tris=tris, uv=uv, **k))
    for s, sx in (('.L', 1), ('.R', -1)):
        a, c = J['uparm' + s], J['foarm' + s]; d = unit(c - a); up = unit(A3(sx * .55, 1, .10)); big = 1.10 if sx > 0 else 1.0
        R = Round(B['coat'], a - d * .062, a + d * .20 * big, up); L = lames(R, [0, .30, .52, .72, .92], 0, 1.62, steel, gold, .014, .010, .013 * big, .010, .0042, .11, 120, 30, taper=.30)
        for i, (ps, P) in enumerate(L):
            st = studs(P, (.62,), (.10, .90), .0042, gold); o = join(ps + st, 'pauldron'); add(o, 'uparm' + s, 1900 if i == 0 else 1100, 1.6)
        # A crescent plate stands up off the shoulder to turn a blade from the neck.
        P = L[0][1]; k = np.linspace(-1, 1, 50); row = P[int(len(P) * .34)]; C = np.array([row[int((x * .80 + 1) / 2 * (len(row) - 1))] for x in k]); hgt = (.060 if sx > 0 else .042) * np.cos(k * math.pi / 2) ** .8; n = unit(A3(sx * .20, 1, 0)); v = np.linspace(0, 1, 14)[:, None, None]; G = C[None] + (n + A3(-sx * .30, 0, 0) * v) * (hgt[None, :, None] * v) - n * .006; g = sheet(G, steel, 'guard', False, .003, 0, 1); add(join([g, bead(G[-1], .0028, gold, 8)], 'guard'), 'uparm' + s, 900, 1.6)
        # Vambrace above the rope, with a winged elbow.
        a, c = J['foarm' + s], J['hand' + s]; back = unit(A3(sx * 1.0, .35, -.35)); R = Round(B['coat'], a, c, back)
        for ps, P in lames(R, [.02, .20, .38], 0, 1.75, steel, gold, .006, .006, 0, .005, .003, .05, 90, 20, taper=.15): add(join(ps, 'vambrace'), 'foarm' + s, 900, 1.5)
        e = unit(A3(sx * .55, .10, -.85)); p = a + e * .062; k = np.linspace(-1, 1, 36); ax = unit(c - a); C = p + ax * (.052 * k)[:, None] - e * (.022 * k ** 2)[:, None]; add(blade(C, [(.030 * (1 - abs(x) ** 2.2) + .0004,) * 2 for x in k], .0075 * (1 - k ** 2) + .0006, e, gold, 'elbow'), 'foarm' + s, 600, 1.6)
        # Knee and shin.
        a, c = J['shin' + s], J['foot' + s]; fw = unit(A3(sx * .16, 0, 1)); R = Round(B['leg'], a, c, fw); L = lames(R, [.03, .82], 0, 1.35, steel, gold, .008, .004, 0, .009, 0, 0, 90, 70, taper=0, cage=.008); add(join(L[0][0] + studs(L[0][1], (.12, .5, .88), (.07, .93), .0036, gold), 'greave'), 'shin' + s, 1500, 1.3)
        k = np.linspace(-1, 1, 44); p = a + fw * (.090) + A3(0, .012, 0); C = p + A3(0, 1, 0) * (.070 * k)[:, None] - fw * (.026 * k ** 2)[:, None]; add(blade(C, [(.058 * (1 - abs(x) ** 2.4) + .0006,) * 2 for x in k], .0190 * (1 - k ** 2) + .0008, fw, steel, 'knee'), 'shin' + s, 700, 1.4); add(bead(C + fw * (.0192 * (1 - k ** 2) + .0006)[:, None], lambda x: .0030 * math.sin(math.pi * x) ** .5 + .0003, gold, 8), 'shin' + s, 260, 1.4)
        # Two lames at the hip, over the coat.
        h = extra['waist']; R = Round(B['skirt'], h + A3(0, -.010, 0), h + A3(0, -.225, 0), A3(sx, 0, .10)); L = lames(R, [.0, .36, .70], 0, .62, steel, gold, .015, .012, .004, .008, -.0005, .10, 80, 24, taper=.45, smooth=9)
        for ps, P in L: add(join(ps + studs(P, (.2,), (.12, .5, .88), .0040, gold), 'tasset'), 'hips', 1000, 1.4)
    return out

def warden(J, M, B, extra):
    steel, gold, coral, shell = M['steel'], M['gold'], M['coral'], M['shell']; out = []; add = lambda o, w, tris, uv=1.4, **k: out.append(dict(o=o, w=w, tris=tris, uv=uv, **k)); rg = np.random.default_rng(9)
    def crust(P, n, r0, r1, lo=0., hi=1.):
        nv, nu = P.shape[:2]; cl = [(rg.uniform(.1, .9), rg.uniform(.05, .95)) for _ in range(4)]; b = []
        for i in range(n): a_, b_ = cl[rg.integers(4)]; i_, j_ = int(np.clip(a_ + rg.normal(0, .10), .04, .93) * (nv - 1)), int(np.clip(b_ + rg.normal(0, .07), .03, .96) * (nu - 1)); i_, j_ = max(1, min(nv - 2, i_)), max(1, min(nu - 2, j_)); nn = unit(np.cross(P[i_, j_ + 1] - P[i_, j_ - 1], P[i_ + 1, j_] - P[i_ - 1, j_])); nn = nn if nn @ (P[i_, j_] - P.reshape(-1, 3).mean(0)) > 0 else -nn; b.append(barnacle(P[i_, j_], nn, rg.uniform(r0, r1), shell, rg))
        return b
    for s, sx, pid in (('.L', 1, 1), ('.R', -1, 2)):
        a, c = J['uparm' + s], J['foarm' + s]; d = unit(c - a); up = unit(A3(sx * .6, 1, -.05)); R = Round(B['coat'], a - d * .070, a + d * .23, up); L = lames(R, [0, .34, .58, .80], 0, 1.55, steel, gold, .020, .016, .020, .012, .0050, .12, 110, 36, taper=.34, laps=2, rimr=.0032, thick=.004); ob = []
        for i, (ps, P) in enumerate(L): rough(ps[0]); ob += ps + studs(P, (.22, .72), np.linspace(.08, .92, 7), .0046, gold, .002) + crust(P, 11 - 3 * i, .005, .012)
        # Thorns of coral along the ridge of the shoulder.
        P = L[0][1]
        for q_, L_, w_ in ((.30, .095, .0085), (.44, .150, .0110), (.58, .115, .0095), (.70, .070, .0075)):
            p = P[int(len(P) * .42), int(q_ * (P.shape[1] - 1))]; k = np.linspace(0, 1, 16); di = unit(A3(sx * (.45 + .5 * abs(q_ - .5)), 1, (q_ - .5) * -sx * 1.6)); C = p + di * (L_ * k)[:, None] + A3(-sx * .02, 0, -.025) * (k ** 2)[:, None] + rg.normal(0, .0022, (16, 3)); t_ = bead(C, lambda x, w_=w_: w_ * (1 - x) ** .8 + .0009, coral, 9); at = t_.data.attributes.new('tip', 'FLOAT', 'POINT'); at.data.foreach_set('value', ss(np.repeat(k, 9), .60, 1.).astype(np.float32) * .55); ob.append(t_)
        add(join(ob, 'pauldron'), 'uparm' + s, 5600, 1.5, plate=pid)
        a, c = J['foarm' + s], J['hand' + s]; R = Round(B['coat'], a, c, unit(A3(sx, .3, -.2)))
        for i, (ps, P) in enumerate(lames(R, [.04, .24, .44, .64, .84], 0, 2.5, steel, gold if True else None, .005, .008, 0, .003, .0022, .05, 80, 18, smooth=5)): rough(ps[0], .0008); add(join(ps + studs(P, (.6,), (.2, .4, .6, .8), .0034, gold) + (crust(P, 5, .004, .008) if i in (0, 2) else []), 'vambrace'), 'foarm' + s, 1000, 1.4)
        a, c = J['shin' + s], J['foot' + s]; fw = unit(A3(sx * .16, 0, 1)); R = Round(B['leg'], a, c, fw); L = lames(R, [-.03, .20, .43, .66, .86], 0, 1.45, steel, gold, .008, .008, 0, .008, .002, .05, 80, 22, smooth=6)
        for i, (ps, P) in enumerate(L): rough(ps[0], .0009); add(join(ps + studs(P, (.6,), (.08, .92), .0038, gold) + (crust(P, 6, .005, .010) if i > 1 else []), 'greave'), 'shin' + s, 900, 1.3)
    # The breast: strakes of a boat closed over the ribs, with her stem down the middle.
    lo, hi = extra['waist'] + A3(0, .045, 0), extra['neck'] + A3(0, -.050, -.02); R = Round(B['trunk'], hi, lo, A3(0, 0, 1)); L = lames(R, [0, .93], 0, 1.22, steel, None, .012, 0, .012, .026, 0, 0, 170, 150, laps=7, taper=0, smooth=11, thick=.004); ps, P = L[0]; rough(ps[0], .0016, 14); ob = ps + studs(P, [(i + .80) / 7 for i in range(7)], np.linspace(.06, .94, 13), .0040, gold, .002) + crust(P, 26, .005, .013)
    for row in (P[1], P[-2]): ob.append(bead(row, .0050, gold, 10))
    ob.append(bead(P[:, P.shape[1] // 2] + A3(0, 0, .002), .0065, gold, 10)); add(join(ob, 'breast'), 'spine3', 6200, 1.5, plate=3)
    # What the breastplate was holding in: the same light as behind the face, through a rent in the coat.
    k = np.linspace(-1, 1, 40); T, Q = np.broadcast_arrays((.40 + .27 * k)[:, None], (np.linspace(-1, 1, 5)[None, :] * (.085 * (1 - np.abs(k)[:, None] ** 1.6)) + .10 * np.sin(k * 5)[:, None] * .5)); r = R.skin(T, Q, 1.) + .0035; add(sheet(R.at(T, Q, r), M['glow'], 'heart'), 'spine3', 320, .7, kind='glow')
    # Chain wound twice about him and hung with hooks.
    lk = []; a0 = extra['neck'] + A3(0, -.06, 0); a1 = extra['waist'] + A3(0, .07, 0)
    pts = curve([R.at(np.array(t), np.array(q), R.skin(np.array([[t]]), np.array([[q]]), .1)[0, 0] + .054) for t, q in ((.05, -1.15), (.28, -.55), (.52, .05), (.78, .65), (.95, 1.2))], 12); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; n = int(seg[-1] / .026)
    for i in range(n):
        s_ = (i + .5) * seg[-1] / n; p = np.array([np.interp(s_, seg, pts[:, j]) for j in range(3)]); q_ = np.array([np.interp(s_ + .004, seg, pts[:, j]) for j in range(3)]); fr = frame(p, unit(q_ - p), A3(0, 0, 1)) @ Mat.Rotation(math.pi / 2 * (i % 2) + .4, 4, 'Y'); lk.append(xf(link_(A3(0, 0, 0), 0, .0175, .0036, steel), fr))
    add(join(lk, 'chain'), 'spine3', 3200, 1.0, plate=3)
    return out

def cape(J, extra, cloth_m, rope_m, lead_m, cols=9, rows=7):
    """The net he hauls: rotten sailcloth under a trawl net, from the shoulders to the sand and half a metre along it."""
    NU, NV = 96, 150; neck = extra['neck']; LEN = 2.02; g = np.zeros((NV + 1, NU + 1, 3))
    for i in range(NU + 1):
        q = (i / NU * 2 - 1); a = q * 1.32; top = A3(.235 * math.sin(a), neck[1] - .012 - .060 * abs(math.sin(a)) ** 1.5, neck[2] - .035 - .115 * math.cos(a)); L = LEN * (1 - .10 * abs(q) ** 2); p = top.copy(); h = L / NV; lay = 0.
        for j in range(NV + 1):
            s = j * h; g[j, i] = p + A3(.0, 0, .030 * math.sin(q * 13 + .6) * ss(s, .10, .9) + .012 * math.sin(q * 29) * ss(s, .3, 1.2)); d = unit(A3(math.sin(a) * (.30 + .10 * s), -1, -.17 - .10 * math.cos(a) * (s < .3)))
            if p[1] + d[1] * h < .045: d = unit(A3(math.sin(a) * .35, 0, -1)); p = np.array([p[0], .045, p[2]])
            p = p + d * h
    U, V_ = np.meshgrid(np.linspace(0, 1, NU + 1), np.linspace(0, 1, NV + 1)); P = g.reshape(-1, 3); nz = noise3(np.c_[U.ravel() * 5, V_.ravel() * 2.2, 0 * U.ravel()], 1.0, 4) + .5 * noise3(np.c_[U.ravel() * 16, V_.ravel() * 5, 0 * U.ravel()], 1.0, 5); gone = (nz + 1.05 * V_.ravel() ** 1.6 + .35 * np.abs(U.ravel() * 2 - 1) ** 3 > .62).reshape(U.shape)
    F = [(j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i) for j in range(NV) for i in range(NU) if not gone[j, i]]; o = obj('sail', P, F, cloth_m); bm = __import__('bmesh').new(); bm.from_mesh(o.data); __import__('bmesh').ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); mod(o, 'SMOOTH', iterations=2, factor=.5); q = verts(o); inflate(o, .0022 * noise3(q, 26, 3) + .0010 * noise3(q, 80, 4)); q = verts(o); tide = ss(-q[:, 1], -1.0, -.25)
    for nm, w in (('wet', .30 + .6 * tide), ('salt', .5 * ss(noise3(q, 20, 6) + .5 * noise3(q, 70, 7), .3, .8) * (1 - .5 * tide))): at = o.data.attributes.new(nm, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(w, 0, 1).astype(np.float32))
    sail = dict(o=o, w='cape', tris=7000, uv=.9, kind='cloth', cage=.006, exact=True)
    from scipy.ndimage import map_coordinates
    nrm = np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0)); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True) + 1e-9; nrm = nrm if nrm[20, NU // 2, 2] < 0 else -nrm; Gn = g + nrm * .016; at_ = lambda u, v: np.stack([map_coordinates(Gn[..., k], [np.asarray(v) * NV, np.asarray(u) * NU], order=1, mode='nearest') for k in range(3)], -1)
    cords = []; cell = 1 / 15.; asp = LEN / 1.05; rr = np.random.default_rng(3)
    for sg in (1, -1):
        for c0 in np.arange(-asp if sg > 0 else 0, 1.0 if sg > 0 else 1 + asp, cell):
            v = np.linspace(0, 1, 150); u = c0 + sg * asp * v; m_ = (u >= 0) & (u <= 1)
            if m_.sum() < 5: continue
            idx = np.where(m_)[0]; cutoff = rr.uniform(.80, 1.0); idx = idx[(v[idx] < cutoff)]
            runs = [idx]
            if rr.random() < .35 and len(idx) > 30: k = rr.integers(8, len(idx) - 8); runs = [idx[:k], idx[k + rr.integers(2, 6):]]
            for ix in runs:
                if len(ix) < 5: continue
                uu, vv = u[ix], v[ix]; Pc = at_(uu, vv); knot = np.abs(((vv * asp * 2 / cell) + .5) % 1 - .5); Pc = Pc + rr.normal(0, .0012, Pc.shape); cords.append(bead(Pc[::3] if len(Pc) > 12 else Pc, .0031, rope_m, 3, 'cord'))
    hd = at_(np.linspace(.0, 1, 90), np.zeros(90)); cords.append(bead(hd + A3(0, .006, 0), .0125, rope_m, 8, 'headrope')); net = join(cords, 'net'); n_ = len(net.data.polygons) * 2; W = []
    for u in np.linspace(.04, .96, 13): v = rr.uniform(.80, .97); p = at_([u], [v])[0]; W.append(lathe([(0, .021), (.008, .019), (.0125, .010), (.0125, -.010), (.008, -.019), (0, -.021)], lead_m, 12, frame(p, rr.normal(0, 1, 3)), 'sinker'))
    return [sail, dict(o=net, w='cape', tris=n_, uv=.5, cage=.002, exact=True, thin=True), dict(o=join(W, 'sinkers'), w='cape', tris=1500, uv=.9, exact=True)], dict(rest=g, cols=cols, rows=rows, NU=NU, NV=NV)
