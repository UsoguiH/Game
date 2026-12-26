# Seventh Wind, the hero's former master: the hero's own armour, decades older and mended with whatever was at hand; a hood over the wrap; a spear in two halves
import os; HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/hero.py').read()
def swap(a, b, n=1):
    global src; assert src.count(a) >= 1, a[:60]; src = src.replace(a, b, n)
swap("WHO = 'hero'; EXTRA = {}", "WHO = 'master'; EXTRA = {}"); swap("SHAPE = dict(muscle=.62, height=1.80)", "SHAPE = dict(muscle=.52, height=1.83)")
# ---- everything has been outside for thirty years
swap("steel = mat('steel', (.20, .195, .20), (.34, .58)", "steel = mat('steel', (.155, .148, .150), (.42, .68)"); swap("edge=(.56, .54, .51), edge_rough=.24, edge_w=.0024, dirt=(.21, .13, .075)", "edge=(.50, .47, .43), edge_rough=.28, edge_w=.0034, dirt=(.24, .20, .17)")
swap("steelL = mat('steelL', (.185, .18, .185), (.34, .6)", "steelL = mat('steelL', (.135, .128, .128), (.42, .7)"); swap("brass = mat('brass', (.50, .33, .14), (.32, .52)", "brass = mat('brass', (.36, .25, .13), (.42, .62)")
swap("sand = mat('sand', (.52, .395, .255), (.85, .95), col2=(.39, .275, .165)", "sand = mat('sand', (.40, .385, .355), (.85, .95), col2=(.27, .255, .235)"); swap("linen = mat('linen', (.30, .225, .15)", "linen = mat('linen', (.20, .19, .175)"); swap("wrapc = mat('wrapc', (.36, .265, .165)", "wrapc = mat('wrapc', (.29, .275, .25)")
swap("indigo = mat('indigo', (.045, .062, .115), (.85, .95), col2=(.028, .038, .07)", "indigo = mat('indigo', (.165, .034, .028), (.85, .95), col2=(.10, .022, .02)"); swap("cord = mat('cord', (.25, .115, .05)", "cord = mat('cord', (.14, .12, .105)")
swap("MID = dict(", """bronzeL = mat('bronzeL', (.34, .235, .125), (.40, .62), 1., col2=(.18, .125, .075), n_scale=7, edge=(.66, .52, .33), edge_rough=.26, edge_w=.0014, dirt=(.20, .15, .11), dirt_amt=.8, cav_d=.008, scratch=.8, bump=.0005, bump_s=40, vary=.2)
paleL = mat('paleL', (.36, .35, .34), (.30, .5), 1., col2=(.22, .20, .185), edge=(.66, .64, .60), edge_rough=.22, edge_w=.0014, dirt=(.20, .16, .13), dirt_amt=.6, cav_d=.008, scratch=1., bump=.0004, bump_s=45, vary=.15)
wood = mat('wood', (.105, .062, .038), (.42, .62), col2=(.055, .032, .021), n_scale=16, edge=(.21, .135, .085), edge_rough=.4, edge_w=.003, dirt=(.16, .12, .09), dirt_amt=.4, bump=.0005, bump_s=60, stretch=(1, .06, 1), vary=.1)
raw = mat('raw', (.46, .335, .205), (.7, .9), col2=(.30, .205, .12), n_scale=30, stretch=(1, .05, 1), vary=.1, bump=.0006, bump_s=80)
hoodm = mat('hoodm', (.355, .345, .325), (.88, .96), col2=(.24, .23, .215), n_scale=5, dirt=(.13, .115, .10), dirt_amt=.7, cav_d=.03, bump=.0006, bump_s=60, vary=.06, crease=.005, hem=.6)
MID = dict(""")
def mend(o, n, seed, drop=.035):          # single plates replaced by bronze or by bare iron, in small groups as if after one bad day; a few never replaced
    import bmesh; r = np.random.default_rng(seed); P = verts(o); K = 25; c = P.reshape(-1, K, 3).mean(1); m = np.zeros(len(c), int)
    for k in range(n): d = np.linalg.norm(c - c[r.integers(len(c))], axis=1); m[(d < r.uniform(.02, .062)) & (r.random(len(c)) < .85)] = 1 + (r.random() < .45)
    for x in (bronzeL, paleL): o.data.materials.append(x)
    v0 = np.zeros(len(o.data.polygons), int); v0[:] = [p.vertices[0] for p in o.data.polygons]; o.data.polygons.foreach_set('material_index', m[v0 // K].astype(np.int32)); gone = (r.random(len(c)) < drop) & (m == 0); p = P.reshape(-1, K, 3).copy(); p[gone] = c[gone][:, None] + (p[gone] - c[gone][:, None]) * .02 - .012 * norm((c[gone] - np.array([0, 1.2, .02])) * [1, 0, 1])[:, None]; setv(o, p.reshape(-1, 3)); return o
swap("cu, cc, la, lc = lamset(rows, 'cuirass')", "cu, cc, la, lc = lamset(rows, 'cuirass'); mend(cu, 15, 3)"); swap("o, cc_, l, lc_ = lamset(rw, b, seed=1000 * i)", "o, cc_, l, lc_ = lamset(rw, b, seed=1000 * i); mend(o, 3, 40 + i, .06)")
swap("steelB if k == 0 else steel, 26", "(steelB if k == 0 else steel) if sx > 0 else (bronzeL if k in (1, 4) else paleL if k == 2 else steel), 26")
swap("# courier's scroll case", "'''"); swap("# ================================================================== hanging lamellar", "'''\n# ================================================================== hanging lamellar")          # he carries nothing any more
# ---- hood: a deep sleeve of old cloth from the brow to the nape, open in front
swap("for h in hide: h.hide_render = True", """def hoodw(p):          # the crown turns with the head, the hem lies on the shoulders
    M = np.zeros((len(p), len(BN))); k = np.clip((p[:, 1] - 1.54) / .14, 0, 1); k = k * k * (3 - 2 * k); M[:, BN.index('head')] = k; M[:, BN.index('neck')] = 0; s_ = (1 - k) * np.clip((np.abs(p[:, 0]) - .10) / .10, 0, .35)
    for sd, sx in (('.L', 1), ('.R', -1)): M[:, BN.index('shoulder' + sd)] = s_ * (p[:, 0] * sx > 0)
    M[:, BN.index('spine3')] = 1 - M.sum(1); return M
NA, NB = (70, 44) if FAST else (110, 68)
def hoodfn(a, b):
    s = (a - .5) * 2; f = np.abs(s); w = np.interp(b, [0, .10, .30, .6, .85, 1], [.112, .134, .146, .144, .128, .120]); top = np.interp(b, [0, .10, .30, .6, .85, 1], [1.853, 1.876, 1.884, 1.850, 1.745, 1.600]); zt = np.interp(b, [0, .30, .6, .85, 1], [.190, .060, -.055, -.128, -.168]); an = np.clip(f / .52, 0, 1) * np.pi / 2; ym = np.interp(b, [0, .3, .6, 1], [1.735, 1.745, 1.70, 1.545]); k = np.clip((f - .52) / .48, 0, 1)
    fl = np.interp(b, [0, .2, .5, 1], [.018, .085, .085, .035]); x = np.where(f < .52, np.sin(an) * w, w + fl * k ** 1.6 - .020 * np.sin(k * np.pi) * (1 - b)); y = np.where(f < .52, ym + (top - ym) * np.cos(an) ** .9, ym + (1.50 - ym) * k); z = zt - np.clip(f, 0, 1) ** 1.3 * np.interp(b, [0, .3, 1], [.075, .02, .03]); return np.stack([np.sign(s) * x, y, z + .006], -1)
A_, B_ = np.meshgrid(np.linspace(0, 1, NA), np.linspace(0, 1, NB)); P_ = hoodfn(A_, B_); FH = [(j * NA + i, j * NA + i + 1, (j + 1) * NA + i + 1, (j + 1) * NA + i) for j in range(NB - 1) for i in range(NA - 1)]; hd_ = obj('hood', P_.reshape(-1, 3), FH, hoodm); inflate(hd_, .004 * noise3(verts(hd_), 14, 9))
shc = [p['o'] for p in PARTS if p['o'].name.startswith(('headwrap', 'cowl', 'pauldron', 'cuirass', 'gaiter')) and 'lace' not in p['o'].name]; cs = join([(lambda c: (setattr(c, 'data', o.data.copy()), link(c))[1])(o.copy()) for o in shc], 'hoodcol'); hide.append(cs)
cloth(hd_, [cs], lambda p: 1 if p[1] > 1.872 and abs(p[0]) < .03 else 0, .0, 40, 1, bend=.10, grav=1.); mod(hd_, 'SMOOTH', iterations=1, factor=.35); inflate(hd_, .0012 * noise3(verts(hd_), 40, 5)); p_ = verts(hd_)
FH = [list(q.vertices) for q in hd_.data.polygons]; cH = np.array([p_[f].mean(0) for f in FH]); n_ = vnorm(hd_); sg = np.sign(((p_ - np.array([0, 1.68, 0])) * n_).sum()); hem_ = np.arange(NA) if len(p_) == NA * NB else None
for c0, r_, m_ in ():          # patches sewn on (left out: at this size the cloth pushes through them)
    q0 = p_[np.argmin(((p_ - np.array(c0)) ** 2).sum(1))]; pf = [f for f, c in zip(FH, cH) if np.abs(c - q0).max() < r_]; pa = grab(p_, pf, lambda f: True, m_, 'patch'); inflate(pa, .0022 * np.sign(((verts(pa) - np.array([0, 1.70, 0])) * vnorm(pa)).sum())); part(pa, hoodw, 3, 'patch')
import bmesh          # what the hood hides is taken away, so that nothing can show through it
from mathutils.bvhtree import BVHTree
bv = BVHTree.FromPolygons([tuple(v) for v in verts(hd_)], [list(f.vertices) for f in hd_.data.polygons])
for q in PARTS:
    o = q['o']
    if not o.name.startswith(('headwrap', 'cowl', 'band')): continue
    P = verts(o); C = np.array([0, 1.71, .02]); cov = np.zeros(len(P), bool)
    for i, v in enumerate(P):
        if v[1] < 1.585 or v[2] > .035: continue
        d = v - np.array([0, min(v[1], 1.76), .02]); L = np.linalg.norm(d); cov[i] = L > 1e-4 and bv.ray_cast(tuple(v - d / L * .01), tuple(d / L), .10)[0] is not None
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); dl = [f for f in bm.faces if all(cov[v.index] for v in f.verts)]; print('hidden', o.name, len(dl), 'of', len(bm.faces))
    if dl and len(dl) < len(bm.faces): bmesh.ops.delete(bm, geom=dl, context='FACES_ONLY'); bm.to_mesh(o.data)
    bm.free()
inflate(hd_, 0.); mod(hd_, 'SOLIDIFY', thickness=.0065, offset=0.); part(hd_, hoodw, 3, 'hood'); print('hood z', verts(hd_).min(0), verts(hd_).max(0))
for h in hide: h.hide_render = True""")
swap("exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weapons.py')).read())", "exec(open(HERE + '/weapons.py').read().split(\"if WHO == 'hero':\")[0]); exec(SPEAR)")
SPEAR = """
AT = (1.6, .4, 0); AH = (-1.6, .4, 0); G0 = .86; R_S = .0152; JO = .150          # right fist at 0, blade from G0, joint of the two halves at JO
place([xf(blade(.50, .056, .046, .0100, 0, bladeM, single=False, fdepth=.5, tip=.30, nick=.0009, seed=9, n=40, ric=.05), Mat.Translation((0, G0 + .03, 0)))], 'sword', 'hand.R', AT, 5, 'swblade')
gq = [lathe([(R_S * 1.02, G0 - .13), (R_S * 1.22, G0 - .128), (R_S * 1.18, G0 - .03), (R_S * 1.45, G0 - .02), (R_S * 1.30, G0 + .004), (.0125, G0 + .03), (.009, G0 + .062), (0, G0 + .065)], brass, 28, Mat.Diagonal((.9, 1, 1.05, 1)))]
gq += [tube([(0, G0 + .004, s * .012), (0, G0 + .000, s * .038), (0, G0 + .014, s * .064), (0, G0 + .036, s * .070)], lambda t: .0060 - .0030 * t, brass, 10, 6) for s in (1, -1)] + [lathe([(R_S * 1.0, y - .012), (R_S * 1.18, y - .010), (R_S * 1.18, y + .010), (R_S * 1.0, y + .012)], steelB, 24) for y in (.555, .285)]
gq += [lathe([(R_S * 1.03, JO - .032), (R_S * 1.30, JO - .030), (R_S * 1.22, JO - .012), (R_S * 1.22, JO + .030), (R_S * 1.34, JO + .038), (R_S * 1.05, JO + .043)], brass, 26)]; place(gq, 'sword', 0, AT, 1, 'swguard')
sh = lathe([(R_S, y) for y in np.linspace(JO + .01, G0 - .12, 24)], wood, 16, angle=1.2); p = verts(sh); p[:, 0] += .0016 * np.sin(p[:, 1] * 6 + 1); p[:, 2] += .0014 * np.sin(p[:, 1] * 5); setv(sh, p); wr = grip(.335, .505, R_S * 1.0, leatherD, cord, z=.96, turns=28); wr2 = grip(.60, .69, R_S * .99, leatherD, cord, z=.98, turns=16)
def splint(y0, d, n, r0, seed):          # torn fibres
    r = np.random.default_rng(seed); o = []
    for k in range(n): a = 2 * math.pi * (k + r.uniform(-.3, .3)) / n; q = r0 * r.uniform(.25, .8); L = r.uniform(.4, 1.) * d; o.append(tube([(math.cos(a) * q, y0 - np.sign(d) * .012, math.sin(a) * q), (math.cos(a) * q * 1.05, y0 + L * .5, math.sin(a) * q * 1.05), (math.cos(a) * q * 1.3, y0 + L, math.sin(a) * q * 1.2)], lambda t: r0 * .42 * (1 - t) ** .8 + .0004, raw, 6, 3))
    return o
place([sh] + wr + wr2 + splint(JO + .008, -.030, 9, R_S * .8, 5), 'sword', 0, AT, 2, 'swshaft')
# the rear half has its own fist at 0 and runs the other way; its foot is shod with iron
Lh = .35; ht = lathe([(R_S, y) for y in np.linspace(-.10, Lh, 20)], wood, 16, angle=1.2); hw_ = grip(-.075, .262, R_S * 1.0, leatherD, cord, z=.96, turns=46) 
place([ht] + hw_ + splint(-.10, -.062, 11, R_S * .95, 8), 'half', 'hand.L', AH, 2, 'halfshaft')
place([lathe([(R_S * 1.0, Lh - .055), (R_S * 1.22, Lh - .053), (R_S * 1.18, Lh - .02), (R_S * 1.55, Lh - .012), (R_S * 1.55, Lh + .012), (R_S * 1.1, Lh + .022), (R_S * .7, Lh + .055), (0, Lh + .085)], steelB, 24)], 'half', 0, AH, 1, 'halfiron')
"""
__file__ = HERE + '/hero.py'
swap("for h in hide: h.hide_render = True\nexec", "for h in hide: h.hide_render = True\nTHIN = dict(headwrap=.26, cowl=.30, hood=.20, boot=.42, shinwrap=.6, trousers=.30, shirt=.25)\nexec")
swap("e=((0, 1.66, .03), .75, 38, 0, (640, 640))", "e=((1.6, .7, 0), 3.6, 70, 0, (420, 1100)), f=((1.6, 1.5, 0), 1.3, 60, 10, (640, 640)), g=((1.6, .25, 0), .62, 60, 10, (640, 640)), i=((-1.6, .32, 0), .62, -60, 10, (640, 640))")
import tempfile; gen = os.path.join(tempfile.gettempdir(), 'oath_master_gen.py'); open(gen, 'w').write(src); exec(compile(src, gen, 'exec'))          # as a file, because the cloth cache reads its own source
