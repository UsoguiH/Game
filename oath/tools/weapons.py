# Weapons are modelled at the origin (grip axis +Y to the tip, edge towards +Z) and live on their own bones.
def blade(L, w0, w1, th, curve, mat_, fuller=.45, fdepth=.35, single=True, tip=.12, nick=.00025, seed=3, n=46, ric=.05):
    V = []; F = []; ys = np.concatenate([np.linspace(0, L * (1 - tip), n), L * (1 - tip) + L * tip * np.sin(np.linspace(0, np.pi / 2, 14))[1:]]); r = np.random.default_rng(seed)
    for i, y in enumerate(ys):
        t = y / L; w = (w0 + (w1 - w0) * t); q = np.clip((y - L * (1 - tip)) / (L * tip), 0, 1); h = th * (1 - .45 * t); f = np.clip((y - ric) / .02, 0, 1) * np.clip((L * .78 - y) / .06, 0, 1); zc = -curve * t * t
        e = w / 2 - r.uniform(0, 1) ** 6 * nick * 4 * (t > .1); b = -w / 2
        if single: e2 = e * (1 - q ** 2.2) + b * q ** 2.2 * .9; b2 = b * (1 - .12 * q)
        else: e2 = e * np.sqrt(max(0, 1 - q ** 2.4)) + 1e-4; b2 = (b + r.uniform(0, 1) ** 6 * nick * 4) * np.sqrt(max(0, 1 - q ** 2.4)) - 1e-4
        s = (e2 - b2); H = h * (1 - .7 * q); fl = H * (1 - fdepth * f); zz = lambda k: zc + b2 + s * k
        prof = [(0, H * .80 if single else .0004), (.05 if single else .20, H if single else H * .92), (.12 if single else .32, H), (.20 if single else .38, fl), (fuller if single else .62, fl), (fuller + .08 if single else .68, H), (.70 if single else .80, H * .96 if single else H * .92), (.90, H * .34 if single else H * .36), (1., .0003)]
        ring_ = [(x / 2, zz(k)) for k, x in prof] + [(-x / 2, zz(k)) for k, x in prof[::-1]]; V += [(x, y, z) for x, z in ring_]
    K = 18
    for i in range(len(ys) - 1):
        for k in range(K): F.append((i * K + k, (i + 1) * K + k, (i + 1) * K + (k + 1) % K, i * K + (k + 1) % K))
    F.append(tuple(range((len(ys) - 1) * K, len(ys) * K))); o = obj('blade', V, F, mat_); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=.16); return o
def grip(y0, y1, r, mat_, matc, z=.78, turns=15):
    g = lathe([(r * .92, y0), (r * 1.0, y0 + .02), (r * 1.06, (y0 + y1) / 2), (r * .94, y1 - .02), (r * .98, y1)], mat_, 18); xf(g, Mat.Diagonal((z, 1, 1.12, 1))); n = turns * 12; a = np.linspace(0, turns * 2 * np.pi, n); yy = np.linspace(y0 + .006, y1 - .006, n)
    c = tube([(math.cos(q) * r * 1.03 * z, y, math.sin(q) * r * 1.03 * 1.12) for q, y in zip(a, yy)], .0017, matc, 5, 1); return [g, c]
bladeM = mat('blade', (.50, .49, .475), (.17, .30), 1., col2=(.36, .34, .32), n_scale=7, edge=(.66, .64, .61), edge_rough=.17, edge_w=.0011, dirt=(.18, .12, .08), dirt_amt=.35, cav_d=.004, scratch=.9, bump=.00006, bump_s=60, stretch=(1, .25, 1), vary=0)
def place(os_, bone, parent, at, mid, name):
    o = join(os_, name); xf(o, Mat.Translation(Vec(at)))
    if bone not in BN: BN.append(bone); PAR[bone] = parent; J[bone] = np.array(at, float)
    return part(o, bone, mid, name)
if WHO == 'hero':
    AT = (1.4, .6, 0); G0 = .115
    place([xf(blade(.80, .036, .029, .0066, .045, bladeM), Mat.Translation((0, G0, 0)))], 'sword', 'hand.R', AT, 5, 'swblade')
    gq = [tube([(0, G0 - .004, -.062), (0, G0 + .002, -.03), (0, G0 - .002, 0), (0, G0 - .002, .034), (0, G0 + .010, .070)], lambda t: .0062 + .0022 * abs(t * 2 - 1) ** 3, brass, 10, 6), lathe([(0, G0 - .012), (.019, G0 - .010), (.022, G0 - .003), (.019, G0 + .006), (.008, G0 + .010)], brass, 24, Mat.Diagonal((.75, 1, 1.1, 1)))]
    gq += [lathe([(0, -.128), (.009, -.127), (.0175, -.118), (.0185, -.108), (.014, -.099), (.0125, -.094)], brass, 20)]; place(gq, 'sword', 0, AT, 1, 'swguard'); place(grip(-.098, G0 - .009, .0135, leatherD, cord, turns=26), 'sword', 0, AT, 2, 'swgrip')
    # scabbard on the left hip
    q = HS.at(np.array([98 * D2]), th(.985), .045)[0]; d = norm(np.array([.10, -.62, -.70])); m = frame(q, d, (1, 0, .1)); pr = []; sb = []
    n = 26; V_ = []; F_ = []; K = 14
    for i, t in enumerate(np.linspace(0, 1, n)):
        w = .0225 - .004 * t; e = 1 if i < n - 1 else .5; zc = -.045 * t * t
        for k in range(K): a_ = 2 * math.pi * k / K; V_.append((.0078 * math.cos(a_) * e, -.02 + .82 * t, zc + w * math.sin(a_) * e))
    F_ = [(i * K + k, (i + 1) * K + k, (i + 1) * K + (k + 1) % K, i * K + (k + 1) % K) for i in range(n - 1) for k in range(K)] + [tuple(range((n - 1) * K, n * K)), tuple(range(K))[::-1]]
    sb.append(obj('scab', V_, F_, leatherD, angle=1.)); sb += [lathe([(1., y - h), (1.18, y - h * .8), (1.18, y + h * .8), (1., y + h)], brass, 24, Mat.Translation((0, 0, -.045 * ((y + .02) / .82) ** 2)) @ Mat.Diagonal((.0082, 1, .0232 - .004 * y, 1))) for y, h in ((0, .016), (.16, .008), (.77, .024))]
    sb.append(xf(join(grip(-.0, .0001, .001, cord, cord, turns=1)), Mat.Identity(4)))
    if 'scab' not in BN: BN.append('scab'); PAR['scab'] = 'hips'; J['scab'] = q
    o = join(sb[:-1]); bpy.data.objects.remove(sb[-1]); xf(o, m); part(o, 'scab', 2, 'scabbard')
    def strapU(y, hx, z, w, th):          # flat leather loop round the forearm
        P = spline([(-hx, y, -.003), (-hx * 1.02, y, z * .5), (-hx * .72, y, z * .93), (0, y, z), (hx * .72, y, z * .93), (hx * 1.02, y, z * .5), (hx, y, -.003)], 8); T = np.gradient(P, axis=0); N_ = norm(np.cross(T, (0, 1., 0))); L = len(P); Vv = np.concatenate([[p + np.array([0, s * w / 2, 0]) + n * t for s, t in ((-1, 0), (1, 0), (1, th), (-1, th))] for p, n in zip(P, N_)])
        return obj('loop', Vv, [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(L - 1) for k in range(4)], leather, angle=.6)
    # buckler: facing +Z, straps behind
    BA = (-1.4, 1.2, 0); R = .160; pr = [(.0, .056), (.018, .054), (.034, .044), (.043, .026), (.046, .017), (.056, .0145), (.09, .012), (.125, .006), (.140, .001), (.153, .0035), (R, .001), (R - .001, -.004), (.151, -.004), (.12, .001), (.05, .009), (0, .010)]
    disc = lathe([(r, y) for r, y in pr], steelB, 64); p = verts(disc); p[:, 1] += .0022 * noise3(p, 24, 2) * (p[:, 1] > .0) - .005 * np.exp(-((p[:, 0] - .07) ** 2 + (p[:, 2] + .05) ** 2) / .0004) - .004 * np.exp(-((p[:, 0] + .09) ** 2 + (p[:, 2] - .03) ** 2) / .0003); setv(disc, p); bk_ = [disc]
    for a_ in np.linspace(0, 2 * np.pi, 12, endpoint=False): bk_ += rivets_at([(.132 * math.cos(a_), .0045, .132 * math.sin(a_))], [(0, 1, 0)], .0052, brass, 10)
    for a_ in np.linspace(0, 2 * np.pi, 8, endpoint=False): bk_.append(xf(obj('ray', [(-.0045, .0126, .060), (.0045, .0126, .060), (0, .0166, .060), (0, .0086, .116)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], brass, smooth=False), Mat.Rotation(a_, 4, 'Y')))
    for o_ in bk_: xf(o_, Mat.Rotation(math.pi / 2, 4, 'X'))
    place(bk_, 'buckler', 'fotw.L', BA, 1, 'bucklerm'); place([box((.24, .10, .004), leather, .0015, Mat.Translation((0, 0, -.004))), strapU(-.055, .060, -.112, .030, .0045), tube([(-.062, .100, -.004), (-.060, .110, -.060), (-.050, .118, -.089), (0, .120, -.0915), (.050, .118, -.089), (.060, .110, -.060), (.062, .100, -.004)], .0115, leatherD, 12, 6)], 'buckler', 0, BA, 2, 'bucklerin')
else:
    AT = (1.6, .4, 0); G0 = .165
    place([xf(blade(1.02, .070, .054, .0092, 0, bladeM, single=False, fdepth=.42, tip=.085, nick=.0005, seed=5, n=52, ric=.10), Mat.Translation((0, G0, 0)))], 'sword', 'hand.R', AT, 5, 'swblade')
    gq = [box((.017, .022, .235), bronze, .005, Mat.Translation((0, G0 - .004, 0)), 3)] + [lathe([(0, -.012), (.012, -.010), (.0155, 0), (.012, .010), (0, .012)], bronze, 14, Mat.Translation((0, G0 - .004, s * .122))) for s in (1, -1)]
    gq += [xf(lathe([(0, .0115), (.012, .011), (.020, .0065), (.026, .0075), (.030, .003), (.031, 0)], bronze, 28), Mat.Translation((s * .006, G0 - .002, 0)) @ Mat.Rotation(-s * math.pi / 2, 4, 'Z')) for s in (1, -1)]
    gq += [lathe([(0, -.200), (.016, -.198), (.026, -.186), (.029, -.172), (.022, -.156), (.015, -.150)], bronze, 8, angle=.3)]; place(gq, 'sword', 0, AT, 1, 'swguard'); place(grip(-.152, G0 - .014, .0165, leatherD, cord, turns=30), 'sword', 0, AT, 2, 'swgrip')
