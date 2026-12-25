import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import body; from ckit import *
FAST = 'fast' in sys.argv; WHO = 'hero'; EXTRA = {}
SHAPE = dict(muscle=.62, height=1.80)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wear.py')).read())
# ---- materials
steel = mat('steel', (.20, .195, .20), (.34, .58), 1., col2=(.11, .095, .085), edge=(.56, .54, .51), edge_rough=.24, edge_w=.0024, dirt=(.21, .13, .075), scratch=.8, bump=.0005, bump_s=38, vary=.16)
steelL = mat('steelL', (.185, .18, .185), (.34, .6), 1., col2=(.095, .08, .07), edge=(.50, .47, .44), edge_rough=.26, edge_w=.0011, edge_amt=.75, dirt=(.20, .12, .07), dirt_amt=.7, cav_d=.008, scratch=.7, bump=.0004, bump_s=45, vary=.28)
steelB = mat('steelB', (.33, .32, .315), (.28, .5), 1., col2=(.17, .15, .13), edge=(.66, .64, .60), edge_rough=.2, edge_w=.003, dirt=(.2, .125, .07), scratch=1., bump=.0007, bump_s=24)
brass = mat('brass', (.50, .33, .14), (.32, .52), 1., col2=(.26, .16, .07), edge=(.85, .64, .34), edge_rough=.22, dirt=(.14, .085, .045), scratch=.5)
leather = mat('leather', (.135, .068, .038), (.48, .7), col2=(.066, .034, .021), edge=(.30, .17, .095), edge_rough=.5, edge_w=.0035, dirt=(.27, .165, .095), tex='brown_leather', tscale=4, tbump=.0006, crease=.002)
leatherD = mat('leatherD', (.062, .040, .029), (.45, .68), col2=(.034, .023, .018), edge=(.19, .115, .07), edge_rough=.48, edge_w=.003, dirt=(.25, .155, .09), tex='fabric_leather_01', tscale=4, tbump=.0006, crease=.0025, hem=.5)
sand = mat('sand', (.52, .395, .255), (.85, .95), col2=(.39, .275, .165), n_scale=6, dirt=(.24, .135, .07), dirt_amt=.7, cav_d=.03, bump=.0006, bump_s=60, vary=.05, crease=.004)
linen = mat('linen', (.30, .225, .15), (.85, .95), col2=(.20, .145, .09), n_scale=5, dirt=(.15, .085, .045), dirt_amt=.7, cav_d=.03, bump=.0006, bump_s=60, vary=.05, crease=.006, hem=.5)
wool = mat('wool', (.075, .066, .060), (.85, .95), col2=(.045, .038, .035), n_scale=5, dirt=(.20, .12, .07), dirt_amt=.55, cav_d=.03, bump=.0006, bump_s=60, vary=.05, crease=.006, hem=.8)
wrapc = mat('wrapc', (.36, .265, .165), (.85, .95), col2=(.23, .16, .095), n_scale=8, dirt=(.17, .095, .05), dirt_amt=.8, cav_d=.02, bump=.0006, bump_s=60, vary=.1, crease=.005, hem=.7)
indigo = mat('indigo', (.045, .062, .115), (.85, .95), col2=(.028, .038, .07), n_scale=6, dirt=(.22, .14, .085), dirt_amt=.5, cav_d=.03, bump=.0006, bump_s=60, crease=.005)
cord = mat('cord', (.25, .115, .05), (.8, .92), col2=(.15, .07, .035), dirt=(.18, .10, .055), vary=.25)
mailm = mat('mail', (.17, .165, .165), (.4, .6), 1., col2=(.10, .085, .075), dirt=(.17, .10, .06), dirt_amt=.5, bump=.0003)
dark = mat('dark', (.012, .010, .009), (.9, .95), col2=(.008, .007, .006), dirt_amt=0)
MID = dict(metal=1, leather=2, cloth=3, mail=4, blade=5, dark=0)
# ================================================================== cloth underlayers
tr = grab(V, tights, lambda f: cen(f)[1] < wy + .06 and cen(f)[1] > ay + .10 and abs(cen(f)[0]) < .42 and isb(f, 'hips', 'thigh', 'shin', 'spine1', 'spine2'), wool, 'trousers'); inflate(tr, .016)
cloth(tr, [col], lambda p: 1 if p[1] > wy or p[1] < ay + .16 else 0, -.34, 34, 1 if FAST else 2, bend=.05); mod(tr, 'SMOOTH', iterations=1, factor=.3); tuck(tr, lambda p: np.clip((ky - .03 - p[:, 1]) / .05, 0, 1), .006); folds(tr, (13, 2.6, 13), .011, 2, lambda p: np.clip((p[:, 1] - ky + .02) / .1, 0, 1)); cull(tr, lambda p: p[:, 1] > 1.04); part(tr, 'body', 3, 'trousers')
sl = grab(V, tights, lambda f: cen(f)[1] > wy - .04 and isb(f, 'hips', 'spine1', 'spine2', 'spine3', 'shoulder', 'uparm', 'foarm', 'fotw', 'neck') and cen(f)[1] < neck[1] + .0 and hw(cen(f)) > .05, linen, 'shirt'); inflate(sl, .013)
cloth(sl, [col], lambda p: 1 if (abs(p[0]) < .24 and p[1] < 1.42) or hw(p) < .09 else 0, -.3, 34, 1 if FAST else 2, bend=.05); mod(sl, 'SMOOTH', iterations=1, factor=.3); tuck(sl, lambda p: np.maximum(armt(p), np.clip((1.40 - p[:, 1]) / .03, 0, 1) * (np.abs(p[:, 0]) < .23)), .007); cull(sl, lambda p: (p[:, 1] < 1.36) & (np.abs(p[:, 0]) < .19) & (p[:, 1] > 1.06)); part(sl, 'body', 3, 'shirt')
# ================================================================== lamellar cuirass
A0, A1 = np.array([0, .88, .022]), np.array([0, 1.50, .022]); tt = lambda y: (np.asarray(y) - A0[1]) / (A1[1] - A0[1])
TS = Cyl(A0, A1, bvh([torsoO]), far=.4, nt=96, nh=50, sm=(2.2, 2.6)); Bsl = bvh(sl)
base_off = .0235
def lam(P, Nn, Tn, Un, w, h, mat_=steel, seed=0):
    """one lamella: bulged plate with clipped corners, bevelled, tilted so its foot stands proud"""
    r = np.random.default_rng(seed); w = w * r.uniform(.96, 1.04); out = [(-.5, -.40), (-.36, -.5), (.36, -.5), (.5, -.40), (.5, .42), (.40, .5), (-.40, .5), (-.5, .42)]; Vv = []; K = 8; th = .0014
    for sc, z in ((1., -th), (1., 0.), (.88, .0012)):
        for x, y in out: Vv.append((x * w * sc, y * h * (1 - (1 - sc) * w / h), z + (0 if sc > .95 else 0)))
    Vv.append((0, 0, .0030)); Fv = []
    for a in range(2): Fv += [(a * K + i, a * K + (i + 1) % K, (a + 1) * K + (i + 1) % K, (a + 1) * K + i) for i in range(K)]
    Fv += [(2 * K + i, 2 * K + (i + 1) % K, 3 * K) for i in range(K)]; Vv = np.array(Vv); ta = .10 + r.uniform(-.05, .05); ro = r.uniform(-.035, .035)
    x, y, z = Vv.T; x, y = x * math.cos(ro) - y * math.sin(ro), x * math.sin(ro) + y * math.cos(ro); z = z - y * ta + r.uniform(0, .0008); z = z - (x / w) ** 2 * .0016
    return P + x[:, None] * Tn + y[:, None] * Un + z[:, None] * Nn, Fv
def lamset(rows, name, m=steelL, lace=cord, seed=0):
    """rows: list of lists of (P,N,T,U,w,h). returns objects (plates, lacing); every plate is rigid (weights sampled at its centre)"""
    VV = []; FF = []; cc = []; k = 0; LV = []; LF = []; lk = 0; lc = []
    for ri, row in enumerate(rows):
        for ci, (P, N_, T, U, w, h) in enumerate(row):
            v, f = lam(P, N_, T, U, w, h, seed=seed + ri * 100 + ci); VV.append(v); FF += [tuple(i + k for i in q) for q in f]; k += len(v); cc.append(np.tile(P, (len(v), 1)))
            for dx in (-.24, .24):          # lacing: two short raised cords per plate
                a = P + T * dx * w + U * h * .035 + N_ * .0016; q = []; 
                for t, z in ((-.5, .0002), (-.25, .0019), (.25, .0019), (.5, .0002)):
                    for s in (-1, 0, 1): q.append(a + U * t * .013 + T * s * .0013 + N_ * (z + (.0008 if s == 0 else 0)))
                LV += q; LF += [(lk + i * 3 + s, lk + i * 3 + s + 1, lk + i * 3 + s + 4, lk + i * 3 + s + 3) for i in range(3) for s in range(2)]; lk += 12; lc.append(np.tile(P, (12, 1)))
    o = obj(name, np.concatenate(VV), FF, m, angle=.5); l = obj(name + '_lace', np.array(LV), LF, lace); n = vnorm(l); return o, np.concatenate(cc), l, np.concatenate(lc)
def ringrow(S, y, th0, th1, w, h, pitch, off, y2t=tt, stag=0):
    t = float(y2t(y)); th = np.linspace(th0, th1, 400); p = S.at(th, t, off); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(1, int(round(L[-1] / pitch))); full = abs(th1 - th0) > 6.2
    q = (np.arange(n) + (.5 if not full else stag)) / n * L[-1]; ths = np.interp(q, L, th); P = S.at(ths, t, off); N_ = S.nor(ths, t, off); up = norm(S.at(ths, t + .02, off) - S.at(ths, t - .02, off)); T = norm(np.cross(up, N_)); U = norm(np.cross(N_, T)); return [(P[i] + N_[i] * (.0009 * (i % 2)), N_[i], T[i], U[i], w, h) for i in range(n)]
rows = []; pw, ph, pitch, ry = .031, .058, .0245, .0385
for i in range(8): rows.append(ringrow(TS, 1.055 + i * ry, 0, 2 * math.pi, pw, ph, pitch, base_off + .0015, stag=.5 * (i % 2)))
for i in range(8, 11):
    a = (56 - (i - 8) * 5) * D2; y = 1.055 + i * ry
    for c in (0, math.pi): rows.append(ringrow(TS, y, c - a, c + a, pw, ph, pitch, base_off + .0015))
cu, cc, la, lc = lamset(rows, 'cuirass'); part(cu, ('at', cc), 1); part(la, ('at', lc), 3)
# leather backing + bound edges
bk = plate(lambda a, b: TS.at(a * 2 * np.pi, tt(1.03 + b * .345), base_off - .003), leatherD, 72, 10, wrapa=True, name='backing', lip=.001); part(bk, 'body', 2)
def edge_tube(pts, r, m, closed=False, n=5): o = tube(pts, r, m, 8, n, closed=closed); part(o, 'body', 2); return o
Bcu = bvh([bk]); 
edge_tube(TS.at(np.linspace(0, 2 * np.pi, 40, endpoint=False), tt(1.028), base_off + .003), .0065, leather, True, 2)
for c in (0, math.pi):
    a = np.linspace(-52, 52, 14) * D2; top = TS.at(c + a, tt(1.452), base_off + .003); edge_tube(top, .0062, leather, n=3)
    for s in (-1, 1): edge_tube([TS.at(np.array(c + s * d * D2), tt(y), base_off + .004) for d, y in ((52, 1.455), (54, 1.42), (59, 1.385), (70, 1.360), (88, 1.352))], .0062, leather, n=5)
# shoulder straps of the cuirass
for s in (1, -1):
    o = strap([(s * .105, 1.43, .17), (s * .118, 1.49, .10), (s * .12, 1.51, .02), (s * .118, 1.49, -.06), (s * .10, 1.43, -.12)], .046, .005, leather, bvh([sl]), off=.012); part(o, 'body', 2)
# ================================================================== belts, sash, satchel, scroll case
Bw = bvh([cu, tr, sl]); ring = lambda y, r=.3, z=.02, n=12, tilt=0.: [(r * math.sin(a), y + tilt * math.sin(a), z + r * math.cos(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
HS = Cyl((0, .80, .02), (0, 1.12, .02), bvh([cu, tr, torsoO]), far=.4, nt=96, nh=30, sm=(1.5, 3)); th = lambda y: (y - .80) / .32
def sashfn(a, b): t = th(1.075 - b * .15) + .012 * np.sin(a * 2 * np.pi + 1); P = HS.at(a * 2 * np.pi, t, .003); return P, HS.nor(a * 2 * np.pi, t, .003)
sash = cwrap(sashfn, indigo, 110, 22, pleats(3, 7, .0055, .09), name='sash'); part(sash, 'body', 3)
Bs = bvh([sash, tr]); o = strap(ring(1.004), .044, .0045, leather, Bs, off=.002, closed=True); part([o] + buckle(1, .046, brass), 'body', 2)
o = strap(ring(.972, tilt=-.035), .026, .004, leatherD, Bs, off=.004, closed=True); part([o] + buckle(5, .027, steelB), 'body', 2)
o = strap([(.135, 1.46, .13), (.03, 1.36, .22), (-.08, 1.20, .24), (-.17, 1.05, .16), (-.20, 1.0, .02), (-.12, 1.06, -.16), (.0, 1.24, -.16), (.09, 1.40, -.14), (.13, 1.49, -.06), (.14, 1.51, .03)], .034, .0042, leather, bvh([cu, sl]), off=.0035, closed=True); part([o] + buckle(24, .036, brass), 'body', 2, 'baldric')
# courier's scroll case across the lower back, satchel on the right hip
m = frame((-.045, 1.070, -.160), (.80, .06, .02)); R = .029; sc = [lathe([(0, -.15), (R * .8, -.149), (R, -.143), (R, -.11), (R * .95, -.108), (R * .95, .108), (R, .11), (R, .143), (R * .8, .149), (0, .15)], leather, 28, m)]
for y in (-.127, -.06, .06, .127): sc.append(lathe([(R * .96, y - .006), (R * 1.09, y - .005), (R * 1.09, y + .005), (R * .96, y + .006)], brass if abs(y) > .1 else leatherD, 28, m))
part(sc, 'hips', 2, 'scrollcase')
q, n = HS.at(np.array([-100 * D2]), th(.95), .034)[0], HS.nor(np.array([-100 * D2]), th(.95))[0]; m = frame(q, (0, 1, 0), n)
part([box((.115, .10, .05), leather, .012, m), box((.121, .055, .056), leatherD, .010, m @ Mat.Translation((0, .028, .001))), box((.018, .05, .062), leather, .003, m @ Mat.Translation((0, -.004, .003)))] , 'hips', 2, 'satchel')
# ================================================================== hanging lamellar panels, each on its own bone
TAS = []
HP = Cyl((0, .62, .02), (0, 1.02, .02), bvh([tr]), far=.45, nt=96, nh=30, sm=(6, 8)); hp = lambda y: (y - .62) / .40; Rm = HP.R.copy()
for j in range(len(HP.R)): HP.R[j] = np.maximum(HP.R[j], HP.R[-6] * (1 + .10 * (1 - j / len(HP.R))))
HP.R = gaussian_filter(HP.R, (3, 4), mode=('nearest', 'wrap')); HP.pad()
for i, (c, wd) in enumerate(((24, 40), (-24, 40), (80, 52), (-80, 52), (140, 44), (-140, 44))):
    b = 'tas%d' % i; BN.append(b); PAR[b] = 'hips'; J[b] = HP.at(np.array([c * D2]), hp(.985), .022)[0]; TAS.append(b); rw = []
    for k in range(5): rw.append(ringrow(HP, .955 - k * .0385, (c - wd / 2) * D2, (c + wd / 2) * D2, pw * 1.03, ph, pitch, .024 + (4 - k) * .0012, y2t=hp))
    o, cc_, l, lc_ = lamset(rw, b, seed=1000 * i); part(o, b, 1); part(l, b, 3)
    pt = HP.at(np.linspace((c - wd / 2 - 1) * D2, (c + wd / 2 + 1) * D2, 8), hp(.955 - 4 * .0385 - .030), .026); part(tube(pt, .0052, leather, 8, 3), b, 2)
    bk = plate(lambda a, bb: HP.at((c + (a - .5) * wd) * D2, hp(.985 - bb * .215), .020), leatherD, 10, 8, lip=.0005, name='tasback'); part(bk, b, 2)
# ================================================================== arms: mail, vambraces, pauldrons, gloves
for sd, sx in (('.L', 1), ('.R', -1)):
    Bs_ = bvh(sl); U0, E0, H0 = J['uparm' + sd], J['foarm' + sd], J['hand' + sd]; arm = grab(V, tights, lambda f: isb(f, 'uparm', 'foarm', 'fotw', 'hand') and np.sign(cen(f)[0]) == sx, None, 'arm'); inflate(arm, .002); hide.append(arm); Ba = bvh(arm)
    fr = np.array([0, .6, 1.]); CF = Cyl(E0, H0, Ba, front=fr, far=.16, nt=48, nh=30, lo=-.05, hi=1.08, sm=(1.5, 2.)); CU = Cyl(U0, E0, Ba, front=(0, .3, 1), far=.18, nt=48, nh=30, lo=0, hi=1.05, sm=(2, 2.))
    ma = [plate(lambda a, b: CU.at(a * 2 * np.pi, .55 + b * .47, .0155 - .001 * b + .002 * np.sin(a * 25 + b * 5)), mailm, 48, 12, thick=.003, lip=0, bev=.001, wrapa=True), plate(lambda a, b: CF.at(a * 2 * np.pi, -.03 + b * .42, .015 - .003 * b + .002 * np.sin(a * 19 + b * 7)), mailm, 48, 12, thick=.003, lip=0, bev=.001, wrapa=True)]; part(ma, 'body', 4, 'mail')
    plate.center = (E0 + H0) / 2; vb = plate(lambda a, b: CF.at(a * 2 * np.pi, .30 + .63 * b, .0125 + .004 * (1 - b)), leatherD, 48, 10, thick=.003, lip=.0012, wrapa=True); part(vb, 'wrist' + sd, 2, 'vamb'); sp = []
    for k in range(6):
        c = -75 + k * 38; h = .0162; fn = (lambda c: lambda a, b: CF.at((c + (a - .5) * (29 - 6 * b)) * D2, .335 + .56 * b, h + .004 * (1 - b)))(c); sp.append(plate(fn, steel if k % 2 else steelB, 7, 12, thick=.002, lip=.0014, lipw=.004, crown=.0012)); sp += surf_rivets(fn, [(.5, .05), (.5, .95)], .0036, brass)
    part(sp, 'wrist' + sd, 1, 'splints'); Bv = bvh([vb] + [s for s in sp[:1]])
    for t in (.45, .80):
        pts = [CF.at(np.array([a]), t, .021)[0] for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)]; S_ = Bv
        P = spline(pts, 5, True); ax = norm(H0 - E0); cn = P.mean(0); Nn = norm(P - cn - ((P - cn) @ ax)[:, None] * ax); w = .009; Vv = np.concatenate([[p + ax * u + n * z for u, z in ((-w, -.004), (-w, .001), (-w * .7, .0022), (w * .7, .0022), (w, .001), (w, -.004))] for p, n in zip(P, Nn)]); L = len(P); o = obj('vs', Vv, [(i * 6 + k, i * 6 + k + 1, ((i + 1) % L) * 6 + k + 1, ((i + 1) % L) * 6 + k) for i in range(L) for k in range(5)], leather); strap.last = (P + Nn * .0022, Nn, norm(np.roll(P, -1, 0) - P), np.tile(ax, (L, 1))); part([o] + buckle(38, .018, brass), 'wrist' + sd, 2)
    # pauldron: analytic lames around the shoulder, following the arm axis
    d = norm(E0 - U0); u = norm(np.array([sx * abs(d[1]), abs(d[0]), 0])); wz = np.array([0, 0, 1.]); c0 = U0 + u * -.004 + wz * -.002; plate.center = c0
    prof_s = [-.115, -.09, -.05, 0, .05, .10, .16, .24]; ru = [.050, .068, .088, .100, .101, .098, .093, .090]; rw_ = [.048, .066, .084, .093, .093, .090, .086, .084]; L_ = []
    for k in range(6):
        s0 = -.100 + k * .043; s1 = s0 + .062; half = (92 + 6 * min(k, 3)) * D2; add = (5 - k) * .0030
        def fn(a, b, s0=s0, s1=s1, half=half, add=add, k=k):
            s = s0 + (s1 - s0) * b - .012 * np.cos((a - .5) * np.pi) * (k == 0); f = (a - .5) * 2 * half * (1 - .06 * b); e = add + .004 * b ** 3
            return c0 + d * s[..., None] + u * (np.cos(f) * (np.interp(s, prof_s, ru) + e))[..., None] + wz * (np.sin(f) * (np.interp(s, prof_s, rw_) + e))[..., None]
        L_.append(plate(fn, steelB if k == 0 else steel, 26, 6, thick=.0022, lip=.0024, lipw=.005, jitter=.0008)); wt = [.42, .52, .66, .8, .9, .95][k]; ws = {'uparm' + sd: wt, 'shoulder' + sd: 1 - wt}
        rv = surf_rivets(fn, [(.04, .5), (.96, .5), (.25, .82), (.75, .82), (.5, .82)], .0042, brass, .0008); part([L_[-1]] + rv, ws, 1, 'pauldron')
    gloves(sd, sx, CF, leather, leatherD, steel, brass)
del plate.center
# ================================================================== boots, shin wraps
for sd, sx in (('.L', 1), ('.R', -1)):
    bo, ft = boot(sd, sx, leatherD)
    CS = Cyl(J['shin' + sd], ft, bvh([tr, bo]), front=(0, 0, 1), far=.2, nt=56, nh=36, lo=.05, hi=1.0, sm=(2.5, 2.5)); W_ = []
    for k in range(9):          # overlapping spiral of cloth
        t0 = .84 - k * .070; W_.append(cwrap(lambda a, b, t0=t0, k=k: (lambda t: (CS.at(a * 2 * np.pi, t, .003 + .0016 * (k % 2)), CS.nor(a * 2 * np.pi, t)))(t0 + (b - .5) * .115 + .028 * (np.abs(((a + .1 * (k % 2)) % 1.) - .5) * 2 - .5) * (1 if k % 2 else -1)), wrapc, 56, 9, pleats(40 + k + 20 * (sx > 0), 2, .0024, .08, sharp=1.6), name='wr'))
    Bw_ = bvh(W_); part(W_, 'body', 3, 'shinwrap')
    for t, w in ((.30, .022), (.62, .020), (.86, .022)):
        c_ = CS.a0 + CS.ax * CS.L * t; o = strap([c_ + .10 * (math.cos(a) * CS.f + math.sin(a) * CS.l) + CS.ax * .012 * math.sin(a + 1) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)], w, .0038, leather, Bw_, off=.0015, closed=True); part([o] + buckle(17 if sx > 0 else 63, w, brass), 'body', 2, 'shinstrap')
# ================================================================== headwrap
hc = np.array([0, eye[1] + .028, .052]); hd = grab(V, bodyF, lambda f: isb(f, 'head', 'neck') and cen(f)[1] > neck[1] - .03, dark, 'headm'); mod(hd, 'DECIMATE', ratio=.35); part(hd, 'body', 0, 'headm'); LAY = [hd]
gt = grab(V, bodyF, lambda f: isb(f, 'neck', 'head', 'spine3', 'shoulder') and neck[1] - .06 < cen(f)[1] < neck[1] + .10 and abs(cen(f)[0]) < .1 and cen(f)[2] < .125, sand, 'gaiter'); inflate(gt, .014); mod(gt, 'SMOOTH', iterations=6, factor=.5); inflate(gt, .003 * noise3(verts(gt) * np.array([1, 4, 1]), 16)); part(gt, 'body', 3, 'gaiter')
def band(tilt, lat0, w, seed, amp=.0035, n=5, wob=.05, sm=(1.6, 3.), add=.0015, na=120, nb=20, m=sand, latf=None, drift=.1, dil=0, freq=2):
    n_ = norm(np.array([math.sin(tilt[0]), math.cos(tilt[0]) * math.cos(tilt[1]), math.sin(tilt[1])])); e1 = norm(np.array([0, 0, 1.]) - n_ * n_[2]); e2 = np.cross(n_, e1); B = bvh(LAY)
    def fn(a, b):
        A = a * 2 * np.pi; la = lat0 + (b - .5) * w * (1 + .13 * np.sin(A * 2 + seed)) + wob * np.sin(A + seed * 1.7) + (latf(A, b) if latf else 0); D = (np.cos(la) * np.cos(A))[..., None] * e1 + (np.cos(la) * np.sin(A))[..., None] * e2 + np.sin(la)[..., None] * n_
        r = ray_in(B, hc, D.reshape(-1, 3), .30).reshape(a.shape); r = np.where(np.isnan(r), np.nanmedian(r), r); raw = r; from scipy.ndimage import median_filter; r = median_filter(np.pad(r, ((0, 0), (4, 4)), mode='wrap'), (5, 5), mode='nearest')[:, 4:-4]
        if dil: from scipy.ndimage import maximum_filter; r = np.maximum(r, maximum_filter(raw, (dil, dil * 2 + 1), mode=('nearest', 'wrap')) - .003)
        rs = gaussian_filter(r, sm, mode=('nearest', 'wrap')); r = np.maximum(rs, r - .0015); r = gaussian_filter(r, (.8, 1.), mode=('nearest', 'wrap')); r = (np.maximum(r, gaussian_filter(raw, (1.4, 1.8), mode=('nearest', 'wrap')) + .0008) if dil else r) + add; return hc + D * r[..., None], D
    o = cwrap(fn, m, na, nb, pleats(seed, n, amp, drift, freq), name='band'); LAY.append(o); return o
R_ = math.radians; ff = lambda A: np.clip(np.cos(A), 0, 1); bk = lambda A: (lambda t: t * t * (3 - 2 * t))(np.clip((.50 - np.cos(A)) / .42, 0, 1))          # the eye slit closes beside the temples
UPF = lambda A, b: R_(4.5) * (1 - b) * ff(A)          # upper turns stop above the last one, so nothing hangs into the slit
lin = band((0, 0), R_(-15), R_(32), 18, .0004, 2, add=.0006, wob=.0, m=dark); part(lin, 'head', 2, 'liner')          # dark lining behind the slit: no daylight through the temples
bands = [band((0, 0), R_(66), R_(62), 1, .0045, 4, nb=18, drift=.2), band((R_(3), R_(-4)), R_(-66), R_(44), 11, .0045, 5, sm=(3, 5), add=.003),
    band((R_(-3), R_(4)), R_(-47), R_(47), 12, .0075, 6, sm=(4, 8), wob=.015, add=.004, dil=7, nb=30, freq=2, drift=.13, latf=lambda A, b: -R_(7) * (1 - b) * ff(A) + R_(3.5) * b * ff(A)), band((R_(13), R_(-14)), R_(17), R_(40), 13, .0045, 5, latf=UPF), band((R_(-15), R_(-12)), R_(19), R_(38), 14, .0048, 5, latf=UPF), band((R_(9), R_(-22)), R_(33), R_(30), 15, .0042, 4, latf=UPF),
    band((R_(-3), R_(-3)), R_(-3), R_(23), 16, .0036, 3, add=.0032, wob=.012, dil=3, latf=lambda A, b: -(R_(6) * ff(A) + R_(21) * bk(A)) * (1 - b))]
hb = bands[2].copy(); hb.data = hb.data.copy(); link(hb); hide.append(hb); part(bands, 'head', 3, 'headwrap')
# cowl: loose loops of the same cloth lying over the shoulders and tucked under the jaw
nn, nq = (100, 22) if FAST else (170, 34); BASE = [sl, cu, hd] + [p['o'] for p in PARTS if p['o'].name.startswith(('band', 'headwrap'))]
c1 = drape_ring([sl, cu], (.0, 1.55, .020), .070, .168, pleats(61, 7, .0125, .10, freq=3, sharp=1.5), sand, nn, nq, sx=1.13, sz=.92, front=.10, sm=(2, 3), lift=.009, tilt=.55, ragged=.12)
c2 = drape_ring([sl, cu, c1], (.004, 1.585, .024), .068, .150, pleats(62, 5, .016, .12, sharp=1.4), sand, nn, nq, sx=1.06, sz=.95, front=.22, sm=(2, 3), lift=.010, tilt=.55, ragged=.08)
c3 = drape_ring([sl, cu, c1, c2], (-.004, 1.630, .034), .064, .124, pleats(63, 4, .015, .14, sharp=1.3), sand, nn, nq, sx=1.0, sz=1.05, front=.14, sm=(2, 3), lift=.012, tilt=.55, ragged=.06)
for q in (c1, c2, c3): inflate(q, .0016 * noise3(verts(q), 38, 5))
part([c1, c2, c3], 'body', 3, 'cowl')
for h in hide: h.hide_render = True
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weapons.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slim.py')).read())
for q in sorted(PARTS, key=lambda q: -len(q['o'].data.polygons))[:14]: print(q['o'].name, sum(len(p.vertices) - 2 for p in q['o'].data.polygons), end=' | ')
print('tris', sum(sum(len(p.vertices) - 2 for p in q['o'].data.polygons) for q in PARTS), flush=True)
if __name__ == '__main__':
    O = sys.argv[-1] if sys.argv[-1].endswith('/') else './'
    if FAST:
        vs = dict(a=((0, .95, 0), 3.7, 28, 4, (520, 860)), b=((0, .95, 0), 3.7, 205, 8, (520, 860)), c=((0, 1.58, .03), 1.15, 25, 0, (640, 640)), d=((0, 1.66, .03), .75, -38, 0, (640, 640)), e=((0, 1.66, .03), .75, 38, 0, (640, 640)))
        for k in (os.environ.get('VIEWS') or 'abc'): t, d, az, el, r = vs[k]; studio(t, d, O + 'h_' + k + '.png', az, el, r, 16)
    else: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export.py')).read())
