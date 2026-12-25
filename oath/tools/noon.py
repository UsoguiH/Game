import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import body; from ckit import *
HERE = os.path.dirname(os.path.abspath(__file__)); FAST = 'fast' in sys.argv; WHO = 'noon'; EXTRA = {}; SHAPE = dict(muscle=.62, heavy=.38, ideal=.5, height=1.90, wide=1.06)
exec(open(HERE + '/wear.py').read())
# ---- materials: everything has stood in the sun for years
bronze = mat('bronze', (.36, .245, .13), (.38, .62), 1., col2=(.18, .125, .075), n_scale=7, edge=(.72, .57, .37), edge_rough=.24, edge_w=.0032, dirt=(.27, .17, .10), dirt_amt=.85, cav_d=.025, scratch=.8, bump=.0009, bump_s=26, vary=.10)
bronzeD = mat('bronzeD', (.27, .18, .095), (.42, .66), 1., col2=(.13, .095, .062), n_scale=8, edge=(.66, .49, .29), edge_rough=.28, edge_w=.0028, dirt=(.26, .165, .095), dirt_amt=.85, scratch=.7, bump=.0009, bump_s=30, vary=.14)
brass = bronze
steelB = mat('steelB', (.33, .32, .315), (.28, .5), 1., col2=(.17, .15, .13), edge=(.66, .64, .60), edge_rough=.2, edge_w=.003, dirt=(.2, .125, .07), scratch=1.)
leather = mat('leather', (.215, .125, .072), (.55, .78), col2=(.115, .064, .037), edge=(.40, .275, .175), edge_rough=.6, edge_w=.004, dirt=(.29, .18, .105), tex='fabric_leather_02', tscale=4, tbump=.0007, crease=.003)
leatherD = mat('leatherD', (.095, .056, .036), (.5, .74), col2=(.05, .031, .022), edge=(.25, .155, .095), edge_rough=.52, edge_w=.003, dirt=(.27, .17, .10), tex='fabric_leather_01', tscale=4, tbump=.0006, crease=.003, hem=.5)
bleach = mat('bleach', (.56, .485, .375), (.88, .96), col2=(.42, .34, .24), n_scale=5, dirt=(.27, .165, .095), dirt_amt=.75, cav_d=.03, bump=.0006, bump_s=60, vary=.05, crease=.006, hem=.4)
ochre = mat('ochre', (.255, .115, .050), (.86, .95), col2=(.155, .070, .034), n_scale=5, dirt=(.25, .15, .085), dirt_amt=.6, cav_d=.03, bump=.0006, bump_s=60, vary=.05, crease=.007, hem=.6)
cord = mat('cord', (.13, .075, .045), (.8, .92), col2=(.08, .045, .03), dirt=(.2, .12, .07)); mailm = mat('mail', (.20, .175, .145), (.42, .62), 1., col2=(.12, .10, .08), dirt=(.2, .125, .075), dirt_amt=.5)
dark = mat('dark', (.010, .008, .007), (.9, .95), col2=(.006, .005, .004), dirt_amt=0)
wy = J['spine1'][1]; H_ = 1.90 / 1.80
# ================================================================== cloth underlayers
tr = grab(V, tights, lambda f: cen(f)[1] < wy + .06 and cen(f)[1] > ay + .08 and abs(cen(f)[0]) < .46 and isb(f, 'hips', 'thigh', 'shin', 'spine1', 'spine2'), ochre, 'trousers'); inflate(tr, .013)
cloth(tr, [col], lambda p: 1 if p[1] > 1.1 or p[1] < .25 else 0, -.27, 34, 1 if FAST else 2, bend=.05); tuck(tr, lambda p: np.clip((ky - .01 - p[:, 1]) / .05, 0, 1), .006); folds(tr, (12, 2.6, 12), .013, 2, lambda p: np.clip((p[:, 1] - ky + .02) / .1, 0, 1)); cull(tr, lambda p: p[:, 1] > 1.075); part(tr, 'body', 3, 'trousers')
sl = grab(V, tights, lambda f: cen(f)[1] > wy - .04 and isb(f, 'hips', 'spine1', 'spine2', 'spine3', 'shoulder', 'uparm', 'foarm', 'fotw', 'neck') and cen(f)[1] < neck[1] and hw(cen(f)) > .05, ochre, 'shirt'); inflate(sl, .015)
cloth(sl, [col], lambda p: 1 if (abs(p[0]) < .26 and p[1] < 1.52) or hw(p) < .10 else 0, -.3, 34, 1 if FAST else 2, bend=.05)
def farm(p):
    r = np.zeros(len(p))
    for s in ('.L', '.R'): a, b = J['foarm' + s], J['hand' + s]; ax = b - a; t = ((p - a) @ ax) / (ax @ ax); r = np.maximum(r, np.clip((t - .12) / .1, 0, 1) * (np.linalg.norm(p - a - np.outer(t, ax), axis=1) < .14) * (np.sign(p[:, 0]) == np.sign(b[0])))
    return r
tuck(sl, lambda p: np.maximum(farm(p), np.clip((1.50 - p[:, 1]) / .03, 0, 1) * (np.abs(p[:, 0]) < .25)), .007); cull(sl, lambda p: (p[:, 1] < 1.40) & (np.abs(p[:, 0]) < .20) & (p[:, 1] > 1.09)); part(sl, 'body', 3, 'shirt')
# ================================================================== banded cuirass
A0, A1 = np.array([0, .93, .022]), np.array([0, 1.60, .022]); tt = lambda y: (np.asarray(y) - A0[1]) / (A1[1] - A0[1]); TS = Cyl(A0, A1, bvh([torsoO]), far=.42, nt=96, nh=50, sm=(2.6, 4)); base = .024
bk = plate(lambda a, b: TS.at(a * 2 * np.pi, tt(1.06 + b * .37), base - .010), leatherD, 72, 10, wrapa=True, name='backing', lip=.001); part(bk, 'body', 2); BA_ = []
for i in range(6):               # belly bands: front and back halves joined under side straps
    y0 = 1.060 + i * .044
    for c in (0, 180):
        fn = lambda a, b, y0=y0, c=c, i=i: TS.at((c + (a - .5) * 172) * D2, tt(y0 + b * .060 - .004 * np.cos((a - .5) * np.pi) * (c == 0)), base + .0075 * (1 - b) + .001)
        BA_.append(plate(fn, bronze if i % 2 else bronzeD, 44, 5, thick=.0024, lip=.0030, lipw=.006, jitter=.0014)); BA_ += surf_rivets(fn, [(.03, .5), (.97, .5)] + ([(.33, .30), (.67, .30)] if c == 0 else []), .0050, bronze, .0012)
part(BA_, 'body', 1, 'bands')
def chest(a, b):                 # breast plate with a shallow keel, scooped neck and arm holes
    f = (a - .5) * 2; half = (76 - 22 * np.clip((b - .35) / .4, 0, 1) ** 1.2 + 4 * np.clip((b - .85) / .15, 0, 1)); y = 1.300 + b * (.235 - .055 * np.exp(-(f / .5) ** 2) * 1.0) - .012 * np.cos(f * np.pi / 2) * (1 - b); return TS.at(f * half * D2, tt(y), base + .0125 + .0085 * np.exp(-(f / .13) ** 2) * (1 - b * .5) + .003 * np.sin(b * np.pi))
def backp(a, b):
    f = (a - .5) * 2; half = (76 - 20 * np.clip((b - .35) / .4, 0, 1) ** 1.2); y = 1.300 + b * (.235 - .035 * np.exp(-(f / .5) ** 2)); return TS.at(np.pi + f * half * D2, tt(y), base + .0125 - .004 * np.exp(-(f / .1) ** 2))
o = [plate(chest, bronze, 44, 22, thick=.003, lip=.0045, lipw=.0075, jitter=.0016), plate(backp, bronze, 40, 20, thick=.003, lip=.0042, lipw=.0075, jitter=.0016)]
o += surf_rivets(chest, [(a, .055) for a in np.linspace(.08, .92, 9)] + [(.06, .5), (.94, .5), (.12, .93), (.88, .93)], .0055, bronze, .0008) + surf_rivets(backp, [(a, .055) for a in np.linspace(.08, .92, 7)], .0055, bronze, .0008)
part(o, 'body', 1, 'breast')
for s in (1, -1):                # shoulder straps and side buckles
    st = strap([(s * .12, 1.50, .19), (s * .135, 1.575, .10), (s * .138, 1.60, .02), (s * .135, 1.575, -.07), (s * .12, 1.50, -.14)], .055, .006, leather, bvh([sl, o[0]]), off=.012); part(st, 'body', 2)
    for y in (1.10, 1.19, 1.28): P_ = [TS.at(np.array([s * (90 + d) * D2]), tt(y), base + .02)[0] for d in (-26, -12, 0, 12, 26)]; st = strap(P_, .024, .004, leather, bvh([bk, *PARTS[-3 if s > 0 else -3 - 1]['o'].users_collection[0].objects]) if False else bvh([bk]), off=.022); part([st] + buckle(12, .024, bronze), 'body', 2)
# ================================================================== belt, waist wrap, leather strips
HS = Cyl((0, .84, .02), (0, 1.18, .02), bvh([tr, torsoO, bk]), far=.42, nt=96, nh=30, sm=(2, 4)); th = lambda y: (y - .84) / .34; ring = lambda y, r=.32, z=.02, n=12, tilt=0.: [(r * math.sin(a), y + tilt * math.sin(a), z + r * math.cos(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def sashfn(a, b): t = th(1.115 - b * .13) + .014 * np.sin(a * 2 * np.pi + 1); return HS.at(a * 2 * np.pi, t, .010), HS.nor(a * 2 * np.pi, t, .003)
sash = cwrap(sashfn, bleach, 110, 22, pleats(23, 6, .0075, .10), name='sash'); part(sash, 'body', 3); Bs = bvh([sash, tr])
form = plate(lambda a, b: HS.at(a * 2 * np.pi, th(1.10 - b * .13), .024), leather, 96, 12, thick=.002, lip=0, wrapa=True); Bf = bvh(form); hide.append(form)          # the belt lies on a smooth form over the sash
o = strap(ring(1.045), .072, .0055, leather, Bf, off=.003, closed=True); S_, N_, T_, X_ = strap.last; o = [o]
for k in range(0, len(S_), 6):
    m = frame(S_[k], N_[k], (0, 1, 0)); o.append(lathe([(0, .0045), (.010, .0042), (.0135, .0028), (.0145, .0035), (.0165, .001), (.017, -.002)], bronze, 16, m))
mid = frame(HS.at(np.array([0.]), th(1.045), .034)[0], (0, 0, 1), (0, 1, 0)); o.append(lathe([(0, .012), (.014, .0115), (.020, .008), (.024, .0055), (.044, .004), (.049, .0055), (.053, .003), (.054, -.004)], bronze, 40, mid)); o += [xf(obj('ray', [(-.0035, .0048, .026), (.0035, .0048, .026), (0, .0075, .026), (0, .0042, .043)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], bronze, smooth=False), mid @ Mat.Rotation(a_, 4, 'Y')) for a_ in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
part(o, 'body', 2, 'belt')
o = strap(ring(.995, tilt=.03), .030, .0045, leatherD, Bs, off=.005, closed=True); part([o] + buckle(9, .030, bronze), 'body', 2)
HP = Cyl((0, .66, .02), (0, 1.06, .02), bvh([tr]), far=.45, nt=96, nh=30, sm=(6, 8)); hp = lambda y: (y - .66) / .40
for j in range(len(HP.R)): HP.R[j] = np.maximum(HP.R[j], HP.R[-6] * (1 + .12 * (1 - j / len(HP.R))))
HP.R = gaussian_filter(HP.R, (3, 4), mode=('nearest', 'wrap')); HP.pad(); NS = 16
for i in range(NS):              # hanging leather strips, bronze shod, one bone each
    c = (i + .5) * 360 / NS; c = c - 360 if c > 180 else c; b = 'str%d' % i; BN.append(b); PAR[b] = 'hips'; J[b] = HP.at(np.array([c * D2]), hp(1.03), .03)[0]; wd = 21.; ln = .300 + .012 * (i % 3); of = .026 + .005 * (i % 2)
    fn = lambda a, bb, c=c, ln=ln, of=of: HP.at((c + (a - .5) * wd * (1 - .08 * bb)) * D2, hp(1.03 - bb * ln), of); o = [plate(fn, leather if i % 2 else leatherD, 7, 12, thick=.004, lip=.0016, lipw=.005, jitter=.002)]
    fc = lambda a, bb, c=c, ln=ln, of=of: HP.at((c + (a - .5) * (wd + .9) * .925) * D2, hp(1.03 - ln + .062 - bb * .066 - .014 * (1 - np.abs(a - .5) * 2) * bb), of + .0032); o.append(plate(fc, bronzeD, 7, 5, thick=.0022, lip=.0018, lipw=.004)); o += surf_rivets(fc, [(.5, .30)], .0050, bronze)
    for v in (.22, .48): o += surf_rivets(fn, [(.5, v)], .0080, bronze, .0002)
    part(o, b, 2, 'strip')
# ================================================================== arms
for sd, sx in (('.L', 1), ('.R', -1)):
    U0, E0, H0 = J['uparm' + sd], J['foarm' + sd], J['hand' + sd]; arm = grab(V, tights, lambda f: isb(f, 'uparm', 'foarm', 'fotw', 'hand') and np.sign(cen(f)[0]) == sx, None, 'arm'); inflate(arm, .002); hide.append(arm); Ba = bvh(arm)
    CF = Cyl(E0, H0, Ba, front=(0, .6, 1.), far=.18, nt=48, nh=30, lo=-.05, hi=1.08, sm=(1.5, 2.)); plate.center = (E0 + H0) / 2; o = []
    vb = plate(lambda a, b: CF.at(a * 2 * np.pi, .20 + .74 * b, .0115 + .003 * (1 - b)), leatherD, 48, 10, thick=.003, lip=.0012, wrapa=True); part(vb, 'wrist' + sd, 2, 'vamb')
    f1 = lambda a, b: CF.at((10 + (a - .5) * (225 - 30 * b)) * D2, .17 + .73 * b - .06 * (1 - b) * np.cos((a - .5) * np.pi), .0165 + .010 * (1 - b) ** 2); o.append(plate(f1, bronze, 30, 14, thick=.0026, lip=.0040, lipw=.006, jitter=.0014)); f2 = lambda a, b: CF.at((10 + (a - .5) * (150 - 30 * b)) * D2, .30 + .52 * b, .0205 + .008 * (1 - b) ** 2); o.append(plate(f2, bronzeD, 18, 8, thick=.002, lip=.0026, lipw=.005, crown=.002))
    o += surf_rivets(f1, [(.05, .15), (.05, .5), (.05, .85), (.95, .15), (.95, .5), (.95, .85)], .0050, bronze) + surf_rivets(f2, [(.5, .1), (.1, .1), (.9, .1), (.5, .9), (.15, .9), (.85, .9)], .0045, bronze, .0008); part(o, 'wrist' + sd, 1, 'bracer')
    for t in (.36, .74):
        P = spline([CF.at(np.array([a]), t, .0225 + .002 * (1 - t))[0] for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)], 5, True); ax = norm(H0 - E0); cn = P.mean(0); Nn = norm(P - cn - ((P - cn) @ ax)[:, None] * ax); w = .010; L = len(P); Vv = np.concatenate([[p + ax * u_ + n * z for u_, z in ((-w, -.004), (-w, .002), (-w * .7, .0036), (w * .7, .0036), (w, .002), (w, -.004))] for p, n in zip(P, Nn)])
        ob = obj('vs', Vv, [(i * 6 + k, i * 6 + k + 1, ((i + 1) % L) * 6 + k + 1, ((i + 1) % L) * 6 + k) for i in range(L) for k in range(5)], leather); strap.last = (P + Nn * .0036, Nn, norm(np.roll(P, -1, 0) - P), np.tile(ax, (L, 1))); part([ob] + buckle(40, .020, bronze), 'wrist' + sd, 2)
    # great pauldrons: bronze over leather, flared like tiles
    d = norm(E0 - U0); u = norm(np.array([sx * abs(d[1]), abs(d[0]), 0])); wz = np.array([0, 0, 1.]); c0 = U0 + u * .0 - wz * .002; plate.center = c0; big = 1.10 if sx < 0 else 1.0
    prof_s = [-.14, -.115, -.07, 0, .06, .12, .19, .30]; ru = [.052, .078, .106, .124, .126, .122, .114, .108]; rw_ = [.052, .076, .102, .116, .116, .111, .104, .098]
    for k in range(5):
        s0 = -.122 + k * .060; s1 = s0 + .086; half = (96 + 6 * min(k, 2)) * D2; add = (4 - k) * .0046
        for ly, (mm, of, sh) in enumerate(((leatherD, -.0045, .010), (bronze if k % 2 == 0 else bronzeD, 0, 0))):
            def fn(a, b, s0=s0, s1=s1, half=half, add=add, k=k, of=of, sh=sh):
                s = s0 + (s1 + sh - s0) * b - .016 * np.cos((a - .5) * np.pi) * (k == 0) + .012 * np.cos((a - .5) * np.pi) * b; f = (a - .5) * 2 * half * (1 - .07 * b); e = add + .010 * b ** 2.5 + of
                return c0 + d * s[..., None] + u * (np.cos(f) * (np.interp(s, prof_s, ru) * big + e))[..., None] + wz * (np.sin(f) * (np.interp(s, prof_s, rw_) * big + e))[..., None]
            pl = [plate(fn, mm, 28, 7, thick=.0028, lip=.0044 if ly else .001, lipw=.0065, jitter=.0014)]
            if ly: pl += surf_rivets(fn, [(.04, .5), (.96, .5)] + [(x, .80) for x in (.2, .35, .5, .65, .8)], .0052, bronze, .0008)
            wt = [.40, .52, .68, .84, .94][k]; part(pl, {'uparm' + sd: wt, 'shoulder' + sd: 1 - wt}, 1 if ly else 2, 'pauldron')
    ma = [plate(lambda a, b: CF.at(a * 2 * np.pi, -.04 + b * .30, .014 + .002 * np.sin(a * 19 + b * 7)), mailm, 48, 8, thick=.003, lip=0, bev=.001, wrapa=True)]; part(ma, 'body', 4, 'mail')
    gloves(sd, sx, CF, leather, leatherD, bronzeD, bronze)
if hasattr(plate, 'center'): del plate.center
# ================================================================== legs
for sd, sx in (('.L', 1), ('.R', -1)):
    bo, ft = boot(sd, sx, leatherD); CS = Cyl(J['shin' + sd], ft, bvh([tr, bo]), front=(0, 0, 1), far=.2, nt=56, nh=36, lo=.02, hi=1.0, sm=(2.5, 2.5)); wr = []
    for k in range(5):
        t0 = .80 - k * .13; wr.append(cwrap(lambda a, b, t0=t0, k=k: (lambda t: (CS.at(a * 2 * np.pi, t, .003 + .0016 * (k % 2)), CS.nor(a * 2 * np.pi, t)))(t0 + (b - .5) * .19 + .03 * np.sin(a * 2 * np.pi + k)), bleach, 56, 11, pleats(140 + k + 20 * (sx > 0), 3, .003, .08), name='wr'))
    part(wr, 'body', 3, 'shinwrap'); plate.center = (J['shin' + sd] + ft) / 2
    g1 = lambda a, b: CS.at((a - .5) * (205 - 60 * np.abs(b - .45) ** 1.2) * D2, .07 + .80 * b + .05 * np.cos((a - .5) * np.pi) * (b - .6), .0125 + .016 * np.exp(-(np.abs(a - .5) / .075) ** 1.4) * (1 - .45 * b) + .006 * (1 - b) ** 3); o = [plate(g1, bronze, 30, 18, thick=.0028, lip=.0040, lipw=.0065, jitter=.0014)] + surf_rivets(g1, [(.06, .2), (.94, .2), (.06, .75), (.94, .75)], .005, bronze); e = lambda x, t, h: g1(np.asarray(x), np.asarray(t)) + CS.nor((np.asarray(x) - .5) * 3.4, .07 + .8 * np.asarray(t)) * h
    xs = np.linspace(.03, .97, 26); rib = [tube(e(xs, np.full(26, t), .0016), r, bronzeD, 8, 1) for t, r in ((.055, .0052), (.115, .0030), (.90, .0046), (.84, .0028))]          # rolled bands at the knee and the ankle
    for t in (.30, .44, .58): x = np.linspace(.20, .80, 25); rib.append(tube(e(x, t + .13 * (1 - np.abs(x - .5) / .3), .0012), lambda u: .0034 * (1 - .75 * abs(u * 2 - 1) ** 3), bronzeD, 8, 1))          # raised chevrons
    o += rib + surf_rivets(g1, [(x, .085) for x in (.2, .35, .65, .8)] + [(x, .87) for x in (.25, .4, .6, .75)], .0042, bronze); part(o, 'body', 1, 'greave')
    # sabaton: overlapping lames down the foot
    Bb = bvh(bo); tz, tx = J['toe' + sd][2], J['toe' + sd][0]
    for k in range(6):
        z0 = ft[2] + .052 + k * .0255; tw = np.clip((z0 - tz + .012) / .03, 0, 1); hw_ = .050 + .004 * min(k, 3) - .006 * max(0, k - 4)
        def fs(a, b, z0=z0, hw_=hw_, k=k):
            z = z0 + b * .038 - .012 * (np.abs(a - .5) * 2) ** 2 * (1 - .4 * b); th_ = (a - .5) * 2.5; q = np.zeros(a.shape + (3,)); cx = ft[0] + (tx - ft[0]) * np.clip((z - ft[2]) / (tz - ft[2]), 0, 1.3)
            for i_ in np.ndindex(a.shape):
                d_ = Vec((math.sin(th_[i_]), math.cos(th_[i_]), 0)); c_ = Vec((cx[i_], .030, z[i_])); h_, n_, _, _ = Bb.ray_cast(c_ + d_ * .16, -d_, .16); q[i_] = np.array(h_ if h_ is not None else c_ + d_ * hw_) + np.array(d_) * (.0055 + .0022 * (5 - k) * .5 + .0035 * b[i_])
            q = gaussian_filter(q, (0, 1.2, 0), mode='nearest') if q.ndim == 3 else q; return q
        plate.center = np.array([ft[0], 0, z0]); part([plate(fs, bronzeD if k % 2 else bronze, 13, 4, thick=.0022, lip=.0026, lipw=.005, jitter=.0008)], {'toe' + sd: float(tw), 'foot' + sd: float(1 - tw)}, 1, 'sabaton')
    plate.center = (J['shin' + sd] + ft) / 2
    kc = J['shin' + sd] + np.array([0, .034, .052]); h_ = bvh(tr).ray_cast(Vec(kc + np.array([0, 0, .3])), Vec((0, 0, -1)), .4)[0]; kc[2] = max(kc[2], (h_[2] if h_ is not None else 0) - .028); k1 = lambda a, b: kc + np.stack([np.sin((a - .5) * 2.5) * .070 * np.sin(.5 + b * 2.2), (.5 - b) * .125, np.cos((a - .5) * 2.5) * .038 * np.sin(.35 + b * 2.45) ** .8 + .014 * np.exp(-((a - .5) / .12) ** 2)], -1); plate.center = kc - np.array([0, 0, .1]); part([plate(k1, bronzeD, 16, 10, thick=.0026, lip=.0034, lipw=.006)] + surf_rivets(k1, [(.12, .5), (.88, .5)], .005, bronze) + [tube(kc + np.stack([np.sin(np.linspace(-1.15, 1.15, 20)) * .066 * .97, np.full(20, y), np.cos(np.linspace(-1.15, 1.15, 20)) * .038 * f + .0035 + .014 * np.exp(-(np.linspace(-.46, .46, 20) / .12) ** 2)], 1), .0032, bronze, 8, 1) for y, f in ((.022, .95), (-.022, .97))], {'shin' + sd: .55, 'thigh' + sd: .45}, 1, 'knee')
    Bg = bvh(o[0]); 
    for t in (.24, .62): c_ = CS.a0 + CS.ax * CS.L * t; st = strap([CS.at(np.array([a]), t, .016 + .004 * max(0, math.cos(a)))[0] for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)], .022, .004, leather, bvh([q_['o'] for q_ in PARTS if q_['o'].name.split('.')[0] in ('greave', 'shinwrap')]), off=.002, closed=True); part([st] + buckle(48 if sx > 0 else 40, .022, bronze), 'body', 2, 'shinstrap')
del plate.center
# ================================================================== helmet
hc = np.array([0, eye[1] + .015, .045]); hd = grab(V, bodyF, lambda f: isb(f, 'head', 'neck') and cen(f)[1] > neck[1] - .02, dark, 'headm'); mod(hd, 'DECIMATE', ratio=.3); p = verts(hd); k_ = p[:, 1] > neck[1] + .02; p[k_] = hc + (p[k_] - hc) * np.array([.92, .97, .74]); setv(hd, p); part(hd, 'body', 0, 'headm')
gt = grab(V, bodyF, lambda f: isb(f, 'neck', 'head', 'spine3', 'shoulder') and neck[1] - .06 < cen(f)[1] < neck[1] + .09 and abs(cen(f)[0]) < .11 and cen(f)[2] < .085, ochre, 'gaiter'); inflate(gt, .016); mod(gt, 'SMOOTH', iterations=6, factor=.5); part(gt, 'body', 3, 'gaiter')
prof = [(-.150, .1300), (-.125, .1240), (-.09, .1190), (-.05, .1175), (0, .1180), (.04, .1160), (.075, .1070), (.105, .0890), (.128, .0620), (.142, .0330), (.1485, .0040)]; py, pr_ = np.array(prof).T
def hs(A, y, off=0.):             # bell-shaped shell: narrower at the sides, keeled at the front
    r = np.interp(y, py, pr_) if False else np.interp(y, *(lambda q: (q, np.interp(q, py, pr_)))(np.linspace(-.15, .1485, 60))); r = r + off; keel = .011 * np.exp(-(((A + np.pi) % (2 * np.pi) - np.pi) / .16) ** 2) * np.clip(1 - (y - .02) / .12, 0, 1) * np.clip((y + .15) / .1, .3, 1); return hc + np.stack([np.sin(A) * r * .90, y + 0 * r, np.cos(A) * (r * 1.08 + keel)], -1)
plate.center = hc; o = []; yt, yb = .012, -.0035     # the slit
o.append(plate(lambda a, b: hs(a * 2 * np.pi, yt + (.1484 - yt) * np.sin(b * np.pi / 2) ** .9), bronze, 64, 18, thick=.003, lip=.0008, lipw=.004, wrapa=True, jitter=.0012, name='skull'))
f_low = lambda a, b: hs((a - .5) * 218 * D2, yb - (.128 + .020 * np.cos((a - .5) * 2 * np.pi)) * b + .004 * np.cos((a - .5) * np.pi * 2) * 0, .001 + .007 * b ** 3); o.append(plate(f_low, bronze, 60, 18, thick=.003, lip=.0034, lipw=.006, jitter=.0012))
f_back = lambda a, b: hs(np.pi + (a - .5) * 150 * D2, .016 - .120 * b, -.0015 + .012 * b ** 2.2); o.append(plate(f_back, bronzeD, 30, 10, thick=.003, lip=.003, lipw=.006)); f_b2 = lambda a, b: hs(np.pi + (a - .5) * 166 * D2, -.085 - .060 * b, .010 + .020 * b ** 1.5); o.append(plate(f_b2, bronzeD, 30, 7, thick=.003, lip=.0034, lipw=.006))
f_brow = lambda a, b: hs((a - .5) * 212 * D2, yt - .002 + .030 * b + .016 * np.exp(-((a - .5) / .045) ** 2) * b, .0045); o.append(plate(f_brow, bronzeD, 60, 5, thick=.003, lip=.0026, lipw=.005)); f_chk = lambda a, b: hs((a - .5) * 206 * D2, yb + .001 - .022 * b, .0042); o.append(plate(f_chk, bronzeD, 60, 5, thick=.003, lip=.0022, lipw=.0045))
f_comb = lambda a, b: hs(np.where(b < .5, 0., np.pi) + (a - .5) * .16 * np.sign(.5 - b), np.where(b < .5, .03 + .1175 * np.sin(b * np.pi), .03 + .1175 * np.sin(b * np.pi)), .0050); 
cb = []; ang = np.linspace(-.35, np.pi - .5, 40)
for t in ang:                     # low ridge from the brow over the crown
    y_ = .148 * np.clip(np.sin(t + .35) if t < np.pi / 2 - .35 else 1, 0, 1) if False else None
pts = [hs(np.array(0.), np.array(y), .006) for y in (.045, .08, .108, .130, .144)] + [hc + np.array([0, .1555, 0])] + [hs(np.array(np.pi), np.array(y), .006) for y in (.144, .130, .108, .08, .045, .02)]; o.append(xf(tube(pts, lambda t: .0065 * (1 - .35 * abs(t * 2 - 1) ** 2), bronzeD, 10, 6), Mat.Identity(4)))
o += surf_rivets(f_brow, [(x, .5) for x in np.linspace(.04, .96, 13) if abs(x - .5) > .06], .0046, bronze, .0006) + surf_rivets(f_back, [(x, .9) for x in np.linspace(.1, .9, 6)], .0045, bronze) + surf_rivets(f_low, [(.03, .3), (.03, .7), (.97, .3), (.97, .7)], .006, bronze)
for sg in (1, -1):                # breathing holes: small dark studs set into the cheek plate
    for i, (a, b) in enumerate([(.5 + sg * (.10 + .035 * i + .018 * (j % 2)), .36 + .10 * j) for i in range(4) for j in range(4)]): e = 1e-3; f = lambda a, b: f_low(np.array([a]), np.array([b]))[0]; p = f(a, b); n = norm(np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))); n = n * np.sign(n @ (p - hc)); o.append(lathe([(0, .0004), (.0028, .0004), (.0034, .0013), (.0044, .0009), (.0046, -.001)], dark, 10, frame(p + n * .0002, n)))
part(o, 'head', 1, 'helmet')
liner = plate(lambda a, b: hs(a * 2 * np.pi, .03 - .06 * b, -.006), dark, 40, 4, thick=.001, lip=0, wrapa=True); part(liner, 'head', 0, 'liner')
del plate.center
# gorget: leather collar and two bronze collars
for k, (r0, r1, y0, y1, mm) in enumerate(((.108, .098, 1.585, 1.660, leatherD), (.150, .112, 1.545, 1.605, bronzeD), (.120, .105, 1.592, 1.640, bronze))):
    plate.center = np.array([0, 1.6, .03]); part(plate(lambda a, b: np.array([0, 0, .030 - .014 * (k == 1)]) + np.stack([np.sin(a * 2 * np.pi) * (r0 + (r1 - r0) * b) * (1.12 if k == 1 else 1.), y0 + (y1 - y0) * b - .028 * np.cos(a * 2 * np.pi) * (1 - b * .5), np.cos(a * 2 * np.pi) * (r0 + (r1 - r0) * b)], -1), mm, 56, 7, thick=.0026, lip=.0032 if k else .001, lipw=.0055, wrapa=True), {'spine3': .5, 'neck': .5} if k != 1 else {'spine3': .9, 'neck': .1}, 2 if k == 0 else 1, 'gorget')
del plate.center
nn, nq = (100, 20) if FAST else (150, 30); COL = [q['o'] for q in PARTS if q['o'].name.split('.')[0] in ('shirt', 'breast', 'backing', 'gorget', 'strap')]
c1 = drape_ring(COL, (0, 1.655, .022), .098, .172, pleats(71, 5, .013, .10, freq=3, sharp=1.4), bleach, nn, nq, sx=1.12, sz=.98, front=.14, sm=(2, 3), lift=.009, tilt=.62, ragged=.10); c2 = drape_ring(COL + [c1], (.003, 1.680, .026), .100, .146, pleats(72, 4, .013, .13, sharp=1.3), bleach, nn, nq, sx=1.04, sz=1.02, front=.10, sm=(2, 3), lift=.010, tilt=.55, ragged=.06); part([c1, c2], 'body', 3, 'cowl')
for h in hide: h.hide_render = True
exec(open(HERE + '/weapons.py').read()); exec(open(HERE + '/slim.py').read())
for q in sorted(PARTS, key=lambda q: -len(q['o'].data.polygons))[:14]: print(q['o'].name, sum(len(p.vertices) - 2 for p in q['o'].data.polygons), end=' | ')
print('tris', sum(sum(len(p.vertices) - 2 for p in q['o'].data.polygons) for q in PARTS), flush=True)
if __name__ == '__main__':
    O = sys.argv[-1] if sys.argv[-1].endswith('/') else './'
    if FAST:
        vs = dict(a=((0, 1.0, 0), 3.9, 28, 4, (560, 860)), b=((0, 1.0, 0), 3.9, 205, 8, (560, 860)), c=((0, 1.62, .03), 1.45, 25, 0, (640, 640)), d=((0, .32, .05), 1.9, 20, 8, (640, 640)), e=((0, 1.05, .05), 1.3, 20, 4, (640, 640)))
        for k in (os.environ.get('VIEWS') or 'abc'): t, d, az, el, r = vs[k]; studio(t, d, O + 'n_' + k + '.png', az, el, r, 16)
    else: exec(open(HERE + '/export.py').read())
