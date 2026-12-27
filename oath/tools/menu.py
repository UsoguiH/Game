"""the pictures of the main menu: a large desert saif standing in the sand, its amulet, and the dunes (dunes.py gives their shape). Modelled and lit here, rendered in Cycles.
Every picture is rendered under two lights: A the light of the sky, B the low sun alone; the game mixes and colours them. Z tells how far away everything is.
Usage: menu.py WORKDIR FONT PART [samples]   PART: land | mask | charm | try   LAYERS=land,sword chooses what "land" renders"""
import bpy, sys, math, os, numpy as np; from mathutils import Vector as Vec, Matrix as Mat; from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, FONT, PART = sys.argv[1:4]; SM = int(sys.argv[4]) if len(sys.argv) > 4 else 96; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; rng = np.random.default_rng(7)
def link(o): s.collection.objects.link(o); return o
def mesh(name, V, F, m, uv=None, smooth=True, angle=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update(); o = link(bpy.data.objects.new(name, me)); me.materials.append(m)
    if uv is not None:
        l = me.uv_layers.new(name='uv'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, 'f4')[idx].ravel())
    if smooth: me.shade_smooth()
    if angle: bpy.context.view_layer.objects.active = o; [x.select_set(x == o) for x in s.objects]; bpy.ops.object.shade_smooth_by_angle(angle=angle)
    return o
def rings(P, close=True, cap=True):
    """a skin over rings of points: P[ring][k]"""
    n, k = len(P), len(P[0]); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if close else k - 1)]
    if cap and close: F += [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
    return [p for r in P for p in r], F
def tube(path, r, m, seg=12, name='tube', flat=1.):
    path = np.asarray(path, float); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (.3, .9, .2)); R = []; r = np.broadcast_to(r, len(path)) if np.ndim(r) < 1 or len(np.shape(r)) else r
    for p, t, q in zip(path, T, r):
        u = u - t * u.dot(t); u /= np.linalg.norm(u); v = np.cross(t, u); R.append([p + q * (math.cos(a) * u + math.sin(a) * v * flat) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
    V, F = rings(R); return mesh(name, V, F, m)
def spline(P, n=12):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])
def lathe(prof, m, M=Mat.Identity(4), seg=48, sq=(1, 1)):
    V, F = rings([[M @ Vec((r * math.cos(a) * sq[0], r * math.sin(a) * sq[1], z)) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)] for r, z in prof]); return mesh('lathe', V, F, m, angle=.6)
# ---- materials
def M(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    def nd(t, **k):
        n = N.new('ShaderNode' + t)
        for a, v in k.items():
            if a[0] == '_': n.inputs[a[1:].replace('_', ' ')].default_value = v
            else: setattr(n, a, v)
        return n
    build(nd, L, b); return m
def ramp(nd, L, x, pts):
    r = nd('ValToRGB'); e = r.color_ramp.elements
    while len(e) < len(pts): e.new(.5)
    for q, (p, c) in zip(e, pts): q.position = p; q.color = (*((c,) * 3 if np.isscalar(c) else c), 1)
    L.new(x, r.inputs[0]); return r.outputs[0]
def noise(nd, L, scale, detail=6, rough=.6, stretch=(1, 1, 1), dist=0.):
    tc = nd('TexCoord'); mp = nd('Mapping'); mp.inputs['Scale'].default_value = stretch; L.new(tc.outputs['Object'], mp.inputs[0]); n = nd('TexNoise', _Scale=scale, _Detail=detail, _Roughness=rough, _Distortion=dist); L.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
def mul(nd, L, a, b, op='MULTIPLY'):
    n = nd('Math', operation=op)
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def mix(nd, L, f, a, b):
    n = nd('Mix', data_type='RGBA')
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        elif isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
        else: L.new(v, n.inputs[i])
    return n.outputs[2]
def bump(nd, L, b, h, d, k=1.): n = nd('Bump', _Strength=k, _Distance=d); L.new(h, n.inputs['Height']); L.new(n.outputs[0], b.inputs['Normal']); return n
# ---- the picture on the blade: the name of the seventh wind, in gold, between two suns of seven rays, inside a thin frame
def etching(path):
    W, H = 256, 4096; im = Image.new('L', (H, W), 0); d = ImageDraw.Draw(im); y0, y1 = 70, 186; f = ImageFont.truetype(FONT, 118)
    def star(cx, cy, r): p = [(cx + (r if i % 2 == 0 else r * .42) * math.sin(math.pi * i / 7), cy - (r if i % 2 == 0 else r * .42) * math.cos(math.pi * i / 7)) for i in range(14)]; d.polygon(p, fill=255); d.ellipse((cx - r * .24, cy - r * .24, cx + r * .24, cy + r * .24), fill=0); d.ellipse((cx - r * 1.28, cy - r * 1.28, cx + r * 1.28, cy + r * 1.28), outline=255, width=4)
    x = 240; star(x, 128, 38); t = 'الريح السابعة'; w = d.textlength(t, font=f, direction='rtl'); d.text((x + 110, 116), t, font=f, fill=255, direction='rtl', anchor='lm'); e = x + 110 + w + 110; star(e, 128, 38)
    for y in (y0 - 14, y1 + 14): d.line([(150, y), (e + 230, y)], fill=255, width=5)
    d.line([(150, y0 - 14), (120, 128), (150, y1 + 14)], fill=255, width=5); d.line([(e + 230, y0 - 14), (e + 420, 128), (e + 230, y1 + 14)], fill=255, width=5); star(e + 210, 128, 20)
    for i in range(7): q = e + 520 + i * 74; d.ellipse((q - 7, 121, q + 7, 135), fill=255)
    field = Image.new('L', (H, W), 0); ImageDraw.Draw(field).polygon([(120, 128), (150, y0 - 14), (e + 230, y0 - 14), (e + 420, 128), (e + 230, y1 + 14), (150, y1 + 14)], fill=255); im = Image.merge('RGB', (im, field, Image.new('L', (H, W), 0)))
    im.rotate(90, expand=True).save(path)          # u across the blade, v from the hilt up
etching(OUT + '/etch.png'); ET = bpy.data.images.load(OUT + '/etch.png'); ET.colorspace_settings.name = 'Non-Color'; MASK = {'v': None}
def steel(nd, L, b):
    uv = nd('UVMap', uv_map='uv'); im = nd('TexImage'); im.image = ET; im.extension = 'CLIP'; L.new(uv.outputs[0], im.inputs[0]); sp = nd('SeparateColor'); L.new(im.outputs[0], sp.inputs[0]); g = sp.outputs[0]; fld = sp.outputs[1]
    w = noise(nd, L, 46, 9, .62, (1, 1, .30), 2.6); w2 = noise(nd, L, 5, 5, .6); f = noise(nd, L, 420, 2, .5, (1, 1, .05)); wat = ramp(nd, L, w, [(.36, .22), (.45, .80), (.50, .30), (.56, .86), (.64, .34)])
    c = mix(nd, L, .5, (.60, .60, .61), wat); st = ramp(nd, L, w2, [(.56, 0.), (.80, 1.)]); c = mix(nd, L, mul(nd, L, st, .42), c, (.20, .16, .13)); c = mix(nd, L, mul(nd, L, fld, .86), c, (.045, .040, .038)); c = mix(nd, L, g, c, (1., .66, .24)); L.new(c, b.inputs['Base Color']); b.inputs['Metallic'].default_value = 1
    r = mul(nd, L, mul(nd, L, wat, .16), mul(nd, L, st, .20), 'ADD'); r = mul(nd, L, r, mul(nd, L, f, .12), 'ADD'); r = mul(nd, L, r, .10, 'ADD'); r = mul(nd, L, r, mul(nd, L, fld, .16), 'ADD'); L.new(r, b.inputs['Roughness']); b.inputs['Anisotropic'].default_value = .35
    bump(nd, L, b, mul(nd, L, mul(nd, L, f, .10), mul(nd, L, g, .8), 'ADD'), .0004); e = nd('Emission'); cc = nd('CombineColor'); L.new(g, cc.inputs[0]); cc.inputs[1].default_value = 1; L.new(cc.outputs[0], e.inputs[0]); MASK['v'] = e
STEEL = M('steel', steel)
def metal(col, dark, r0, r1, sc=22, bp=.0008):
    def f(nd, L, b):
        n = noise(nd, L, sc, 7, .62); n2 = noise(nd, L, sc * 7, 4, .6); ao = nd('AmbientOcclusion', samples=12); ao.inputs['Distance'].default_value = .012; ed = nd('NewGeometry').outputs['Pointiness']; k = ramp(nd, L, ao.outputs['AO'], [(.35, 1.), (.85, 0.)]); c = mix(nd, L, ramp(nd, L, n, [(.40, 0.), (.70, .75)]), col, dark); c = mix(nd, L, k, c, tuple(q * .16 for q in dark)); c = mix(nd, L, ramp(nd, L, ed, [(.52, 0.), (.60, .7)]), c, tuple(min(1, q * 1.35) for q in col)); L.new(c, b.inputs['Base Color']); b.inputs['Metallic'].default_value = 1; L.new(ramp(nd, L, n2, [(.3, r0), (.7, r1)]), b.inputs['Roughness']); bump(nd, L, b, mul(nd, L, n, mul(nd, L, n2, .4), 'ADD'), bp)
    return f
SILVER = M('silver', metal((.52, .50, .465), (.17, .15, .135), .24, .50)); BRASS = M('brass', metal((.78, .52, .24), (.34, .20, .09), .24, .50)); IRON = M('iron', metal((.20, .19, .185), (.09, .075, .065), .35, .65))
def leather(nd, L, b): n = noise(nd, L, 60, 8, .7); v = nd('TexVoronoi', _Scale=170); tc = nd('TexCoord'); L.new(tc.outputs['Object'], v.inputs['Vector']); L.new(mix(nd, L, ramp(nd, L, n, [(.35, 0.), (.7, 1.)]), (.050, .018, .010), (.16, .062, .030)), b.inputs['Base Color']); L.new(ramp(nd, L, n, [(.3, .38), (.7, .66)]), b.inputs['Roughness']); bump(nd, L, b, mul(nd, L, v.outputs[0], n, 'ADD'), .0012)
LEATHER = M('leather', leather)
def cordm(nd, L, b): n = noise(nd, L, 300, 5, .7); L.new(mix(nd, L, n, (.10, .028, .018), (.42, .10, .06)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; bump(nd, L, b, n, .001)
CORD = M('cord', cordm)
def turq(nd, L, b): n = noise(nd, L, 40, 8, .7); L.new(mix(nd, L, ramp(nd, L, n, [(.55, 0.), (.62, 1.)]), (.05, .36, .36), (.05, .035, .025)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .28
TURQ = M('turq', turq)
def clothm(nd, L, b): n = noise(nd, L, 90, 6, .7); w = noise(nd, L, 700, 2, .5, (1, 1, .2)); L.new(mix(nd, L, n, (.085, .008, .007), (.24, .026, .020)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Sheen Weight'].default_value = .25; bump(nd, L, b, mul(nd, L, n, mul(nd, L, w, .35), 'ADD'), .0022)
CLOTH = M('cloth', clothm)
def sandm(nd, L, b):
    # quartz with a skin of iron: orange; the heavy dark grains gather in the hollows of the ripples
    n = noise(nd, L, .9, 5, .6); f = noise(nd, L, .06, 4, .6); g = noise(nd, L, 620, 4, .75); w = nd('Attribute'); w.attribute_name = 'rip'; c = mix(nd, L, n, (.50, .285, .130), (.66, .405, .205)); c = mix(nd, L, mul(nd, L, f, .5), c, (.70, .42, .20)); c = mix(nd, L, ramp(nd, L, w.outputs['Fac'], [(.0, .0), (.45, .28)]), c, (.80, .56, .33)); c = mix(nd, L, ramp(nd, L, g, [(.58, 0.), (.74, .50)]), c, (.20, .105, .055)); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .86; b.inputs['Diffuse Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .25; bump(nd, L, b, mul(nd, L, g, noise(nd, L, 150, 5, .7), 'ADD'), .0022)
SAND = M('sand', sandm)
# ---- the saif. Built upright at the origin, z from the point up to the hilt, edge towards +x, flat side towards -y; then put into the dune
def saif():
    n = 420; LEN = 1.62; K = [(0, 1), (.10, 1), (.17, .62), (.30, .60), (.38, 1.0), (.44, .97), (.70, .72), (.93, .22), (1, .012)]; P = []; UV = []; kk = np.array([k for k, _ in K]); hh = np.array([h for _, h in K]); fk = np.r_[np.linspace(0, .5, 19), np.linspace(.5, 1, 14)[1:]]
    for i in range(n):
        t = i / (n - 1); z = LEN * (1 - t); w = .108 - .020 * t + .022 * math.exp(-((t - .74) / .11) ** 2); tip = max(0, (t - .86) / .14); bow = .235 * t ** 2.35; back = bow - .0; edge = bow + w * math.sqrt(max(0, 1 - tip ** 2.1)) + 1e-4; back = back + (edge - back) * .10 * tip
        th = .0072 * (1 - .52 * t) * (1 - .6 * tip ** 3); full = min(1, max(0, (t - .035) / .02)) * min(1, max(0, (.70 - t) / .05)); nick = sum(d * math.exp(-((t - c) / e) ** 2) for c, d, e in ((.33, .0022, .0016), (.41, .0012, .001), (.57, .0030, .0022), (.585, .0015, .0012), (.69, .0014, .001), (.77, .0024, .0018))); edge -= nick
        h = np.interp(fk, kk, hh); h0 = np.interp(fk, [0, .10, .44, .70, .93, 1], [1, 1, 1, .74, .24, .012]); h = h0 + (h - h0) * full; h = h * (1 + .16 * np.sin(np.clip(fk / .7, 0, 1) * math.pi) * (1 - full * .4)); x = back + (edge - back) * fk; a = [(q, -g * th, z) for q, g in zip(x, h)]; b = [(q, g * th, z) for q, g in zip(x[::-1], h[::-1])]; P.append(a + b); UV += [((k - .10) / .56, (t - .052) / .80) for k in fk] + [(-1, -1)] * len(fk)
    V, F = rings(P); o = [mesh('blade', V, F, STEEL, UV, angle=.35)]; Z = LEN
    # guard: a broad cross with drooping arms that end in buds, and tongues over the blade
    for sg in (-1, 1):
        x0 = .050; path = spline([(x0 + sg * .02, 0, Z + .006), (x0 + sg * .07, 0, Z + .010), (x0 + sg * .125, 0, Z + .002), (x0 + sg * .165, 0, Z - .026)], 14); r = np.interp(np.linspace(0, 1, len(path)), [0, .5, .85, 1], [.0195, .0125, .0098, .0115]); o.append(tube(path, r, SILVER, 20, flat=.8)); o.append(lathe([(0, -.022), (.007, -.0195), (.0150, -.010), (.0168, 0), (.0135, .010), (.0115, .015)], SILVER, Mat.Translation((x0 + sg * .170, 0, Z - .036)) @ Mat.Rotation(-sg * .5, 4, 'Y'), 28))
        for q in (.35, .62): p = path[int(q * (len(path) - 1))]; o.append(lathe([(.0, -.0035), (.0162 - q * .004, -.0035), (.0178 - q * .004, 0), (.0162 - q * .004, .0035), (0, .0035)], BRASS, Mat.Translation(p) @ Mat.Rotation(math.pi / 2, 4, 'Y'), 32, (1, .84)))
    o.append(lathe([(0, -.016), (.020, -.016), (.031, -.008), (.034, .004), (.030, .015), (.022, .020), (0, .020)], SILVER, Mat.Translation((.052, 0, Z + .002)), 48, (1.1, .62)))
    for fy in (-1, 1):
        V = []; k = 26
        for i in range(k): t = i / (k - 1); w = .034 * (1 - t ** 2.2) + .0004; V.append([(.054 + w * u, fy * (.0098 + .0060 * (1 - u * u) * (1 - t * .4)), Z - .002 - .088 * t) for u in np.linspace(-1, 1, 13)][:: fy])
        v, f = rings(V, False, False); g = mesh('tongue', v, f, SILVER); m = g.modifiers.new('s', 'SOLIDIFY'); m.thickness = .004; o.append(g); o.append(lathe([(0, 0), (.0135, 0), (.0135, .004), (.0105, .0065), (0, .0085)], BRASS, Mat.Translation((.054, fy * .0150, Z - .020)) @ Mat.Rotation(fy * -math.pi / 2, 4, 'X'), 30)); o.append(lathe([(0, 0), (.0088, 0), (.0080, .0050), (.0045, .0078), (0, .0086)], TURQ, Mat.Translation((.054, fy * .0195, Z - .020)) @ Mat.Rotation(fy * -math.pi / 2, 4, 'X'), 24))
    # grip: leather under twisted silver wire, bending to the edge at the top, with a hooked cap
    c = spline([(.052, 0, Z + .012), (.050, 0, Z + .10), (.046, 0, Z + .19), (.052, 0, Z + .262), (.074, 0, Z + .306)], 16); T = np.linspace(0, 1, len(c)); w = np.interp(T, [0, .08, .45, .8, 1], [.0225, .0205, .0245, .0215, .0235]); d = w * .76; Tn = np.gradient(c, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
    def grip(t, a, k=1.): i = t * (len(c) - 1); f = int(min(i, len(c) - 2)); u = i - f; p = c[f] * (1 - u) + c[f + 1] * u; q = Tn[f] * (1 - u) + Tn[f + 1] * u; s_ = np.array([q[2], 0, -q[0]]); W = np.interp(t, T, w); D = np.interp(t, T, d); return p + s_ * math.cos(a) * W * k + np.array([0, 1, 0]) * math.sin(a) * D * k
    V, F = rings([[grip(t, a) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)] for t in T]); o.append(mesh('grip', V, F, LEATHER)); turns = 21; q = np.linspace(.05, .93, turns * 40)
    for off in (0, .010): o.append(tube([grip(t + off, 2 * math.pi * turns * t, 1.035) for t in q], .0017, SILVER, 6))
    for t0, t1 in ((0, .055), (.925, .985)): V, F = rings([[grip(t, a, k) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for t, k in ((t0, 1.0), (t0, 1.13), (t0 + (t1 - t0) * .25, 1.20), (t0 + (t1 - t0) * .5, 1.12), (t0 + (t1 - t0) * .75, 1.20), (t1, 1.13), (t1, 1.0))]); o.append(mesh('band', V, F, BRASS, angle=.7))
    h = spline([c[-1] - Tn[-1] * .004, (.088, 0, Z + .324), (.112, 0, Z + .336), (.137, 0, Z + .327), (.149, 0, Z + .306)], 14); r = np.interp(np.linspace(0, 1, len(h)), [0, .3, .62, .88, 1], [.0245, .0275, .0235, .0165, .0090]); o.append(tube(h, r, SILVER, 30, flat=.80)); o.append(lathe([(0, -.012), (.0085, -.010), (.0110, 0), (.0085, .010), (0, .012)], BRASS, Mat.Translation(h[-1]), 24)); p = h[int(len(h) * .42)]; o.append(lathe([(0, 0), (.0125, 0), (.0125, .003), (.009, .0065), (0, .0075)], BRASS, Mat.Translation((p[0], -.0195, p[2])) @ Mat.Rotation(math.pi / 2, 4, 'X'), 28)); o.append(lathe([(0, 0), (.0072, 0), (.006, .005), (0, .0068)], TURQ, Mat.Translation((p[0], -.0245, p[2])) @ Mat.Rotation(math.pi / 2, 4, 'X'), 20))
    # a strip of red cloth wound round the foot of the grip and tied; its loose ends are alive in the game
    for j, (t0, sl) in enumerate(((.075, .012), (.105, -.010), (.135, .014))): a = np.linspace(0, 2 * math.pi, 60); K = [[grip(t0 + sl * math.sin(b) + (k - .5) * .045, b, 1.16 + .10 * math.sin(math.pi * k) + .03 * math.sin(5 * b + j * 2 + 9 * k)) for k in np.linspace(0, 1, 7)] for b in a]; V, F = rings(K, False, False); g = mesh('wrap', V, F, CLOTH); m = g.modifiers.new('s', 'SOLIDIFY'); m.thickness = .0022; o.append(g)
    kn = grip(.105, -.9, 1.30); V = []; F = []; n1, n2 = 22, 30
    for i in range(n1):
        for k in range(n2): u, v = math.pi * i / (n1 - 1), 2 * math.pi * k / n2; q_ = 1 + .13 * math.sin(3 * v + 4 * u) + .08 * math.sin(7 * v - 5 * u); V.append((kn[0] + .0165 * q_ * math.sin(u) * math.cos(v), kn[1] + .0125 * q_ * math.sin(u) * math.sin(v), kn[2] + .0150 * q_ * math.cos(u)))
    F = [(i * n2 + k, (i + 1) * n2 + k, (i + 1) * n2 + (k + 1) % n2, i * n2 + (k + 1) % n2) for i in range(n1 - 1) for k in range(n2)]; o.append(mesh('knot', V, F, CLOTH))
    # a fine chain from the hook of the cap to the arm of the guard
    a, b = np.array([.149, 0, Z + .296]), np.array([.212, 0, Z - .020]); m = 21; u = np.linspace(0, 1, m); pts = np.stack([a[0] + (b[0] - a[0]) * u + .034 * np.sin(u * math.pi) * .4, 0 * u, a[2] + (b[2] - a[2]) * u - .012 * np.sin(u * math.pi)], 1)
    for i in range(m - 1):
        e = pts[i + 1] - pts[i]; l = np.linalg.norm(e); R = Vec(e).to_track_quat('X', 'Y').to_matrix().to_4x4(); al = np.linspace(0, 2 * math.pi, 20); ring = [tuple((Mat.Translation(Vec((pts[i] + pts[i + 1]) / 2)) @ R @ Mat.Rotation((i % 2) * math.pi / 2 + .25, 4, 'X')) @ Vec((math.cos(q) * l * .68, math.sin(q) * l * .36, 0))) for q in al]; o.append(tube(ring, .0016, SILVER, 6))
    return o
def charm():
    """an amulet: a disc with a sun of seven rays round a turquoise, on a twisted cord, three tassels under it. The upper end of the cord is the origin"""
    o = []; q = np.linspace(0, 1, 160)
    for ph in (0, math.pi): o.append(tube([(.0042 * math.cos(ph + 60 * t), .0042 * math.sin(ph + 60 * t), -.20 * t) for t in q], .0034, CORD, 8))
    o.append(lathe([(0, .012), (.008, .010), (.012, 0), (.008, -.010), (0, -.012)], BRASS, Mat.Translation((0, 0, -.115)), 28)); o.append(lathe([(0, .010), (.0075, .008), (.0095, 0), (.0075, -.008), (0, -.010)], TURQ, Mat.Translation((0, 0, -.143)), 24)); T = Mat.Translation((0, 0, -.285)) @ Mat.Rotation(math.pi / 2, 4, 'X')
    o.append(lathe([(0, -.006), (.086, -.006), (.0885, -.002), (.0885, .004), (.085, .0072), (.080, .0072), (.077, .0035), (.050, .0030), (.0475, .0070), (.044, .0076), (.041, .0045), (0, .0045)], SILVER, T, 96)); o.append(lathe([(0, .0045), (.019, .0045), (.0195, .010), (.017, .0165), (.010, .0205), (0, .022)], TURQ, T, 48)); o.append(lathe([(.0185, .004), (.0235, .004), (.0235, .010), (.021, .012), (.0185, .0115)], BRASS, T, 48))
    for i in range(7):
        a = 2 * math.pi * i / 7; R = T @ Mat.Rotation(a, 4, 'Z'); V = [R @ Vec(v) for v in ((.0095, .026, .004), (-.0095, .026, .004), (0, .028, .0135), (0, .074, .0045))]; o.append(mesh('ray', V, [(0, 2, 3), (2, 1, 3), (1, 0, 3), (0, 1, 2)], BRASS, smooth=False)); g = a + math.pi / 7; o.append(lathe([(0, .003), (.0052, .003), (.0048, .0062), (.0028, .0080), (0, .0086)], BRASS, T @ Mat.Translation((.063 * math.sin(g), .063 * math.cos(g), 0)), 18))
    for j in range(28): a = 2 * math.pi * j / 28; o.append(lathe([(0, .006), (.0025, .006), (.0020, .0086), (0, .0092)], SILVER, T @ Mat.Translation((.0825 * math.sin(a), .0825 * math.cos(a), 0)), 10))
    o.append(lathe([(.006, -.003), (.012, -.003), (.012, .003), (.006, .003)], SILVER, Mat.Translation((0, 0, -.190)) @ Mat.Rotation(math.pi / 2, 4, 'X'), 24))
    for i, x in enumerate((-.044, 0, .044)):
        z = -.285 - math.sqrt(.087 ** 2 - x * x); l = .150 if i == 1 else .120; o.append(lathe([(0, .012), (.004, .010), (.010, 0), (.0115, -.012), (.0095, -.017), (0, -.017)], BRASS, Mat.Translation((x, 0, z - .010)), 24))
        for k in range(110):
            a = rng.uniform(0, 6.283); r = .0095 * math.sqrt(rng.uniform()); e = l * rng.uniform(.82, 1.05); sw = rng.normal(0, .010, 2); wv = rng.uniform(0, 6.28); o.append(tube([(x + r * math.cos(a) * (1 + t * .5) + sw[0] * t * t + .0015 * math.sin(wv + 9 * t), r * math.sin(a) * (1 + t * .5) + sw[1] * t * t, z - .024 - e * t) for t in np.linspace(0, 1, 9)], .00085, CORD, 5))
    return o
# ---- camera, dune, lights. Picture of 16 by 9, x to the right, y into the picture, z up
CAM = Vec((0, -5.4, .98)); FOV = math.radians(34); cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = FOV; cam.location = CAM; cam.rotation_euler = (math.radians(90 + 2.2), 0, 0); s.camera = cam; cam.data.clip_end = 600
TIP = Vec((1.30, -.10, 0)); PLACE = Mat.Translation(TIP) @ Mat.Scale(1.40, 4) @ Mat.Rotation(math.radians(-19), 4, 'Y') @ Mat.Rotation(math.radians(9), 4, 'X') @ Mat.Rotation(math.radians(-20), 4, 'Z') @ Mat.Translation((-.20, 0, -.17))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import dunes
def dune():
    """the ground: a net that is as fine as the picture everywhere, from under the eye to the horizon"""
    k = float(os.environ.get('NET', '1')); nx = int(2500 * k); y = np.concatenate([-5.4 + .98 / np.tan(np.linspace(math.radians(32), math.radians(4.6), int(1300 * k)))[:-1], np.geomspace(6.78, 700, int(1150 * k))]); u = np.linspace(-1, 1, nx); U, Y = np.meshgrid(u, y); X = U * (Y + 5.4) * .3057 * 16 / 9 * 1.5; Z, R = dunes.land(X, Y, TIP); ny = len(y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); me = bpy.data.meshes.new('dune'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); F = np.stack([i, i + 1, i + nx + 1, i + nx], 1); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i4')); me.update(calc_edges=True); me.shade_smooth(); a = me.attributes.new('rip', 'FLOAT', 'POINT'); a.data.foreach_set('value', R.astype('f4').ravel()); me.materials.append(SAND); return link(bpy.data.objects.new('dune', me))
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; en = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); en.image = bpy.data.images.load(os.environ['OATH_SKY']); mp = w.node_tree.nodes.new('ShaderNodeMapping'); tc = w.node_tree.nodes.new('ShaderNodeTexCoord'); w.node_tree.links.new(tc.outputs['Generated'], mp.inputs[0]); w.node_tree.links.new(mp.outputs[0], en.inputs[0]); w.node_tree.links.new(en.outputs[0], bg.inputs[0]); mp.inputs['Rotation'].default_value = (0, 0, float(os.environ.get('TURN', '0')))
def area(p, at, size, e, col=(1, 1, 1)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new('l', l)); o.location = p; o.rotation_euler = (Vec(p) - Vec(at)).to_track_quat('Z', 'Y').to_euler(); return o
C0 = (.95, 0, 1.15); _m = PLACE @ Vec((.12, 0, .95)); _n = (PLACE.to_3x3() @ Vec((0, -1, 0))).normalized(); _v = (CAM - _m).normalized(); GLINT = _m + (2 * _n.dot(_v) * _n - _v) * 3.4          # where a light must stand to be seen in the flat of the blade
KEY = [area((-4.6, 4.2, 2.5), C0, 1.3, 760), area((3.4, 3.4, 2.7), C0, .9, 300), area(GLINT, _m, .55, 26), area(GLINT + Vec((1.3, 0, .9)), _m, .5, 16)]
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = SM; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.film_transparent = True; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Raw'; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.transmission_bounces = 2; s.cycles.sample_clamp_indirect = 4; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .035; s.cycles.adaptive_min_samples = 16; s.render.use_persistent_data = True
def shoot(name, box, H, light):
    """box: left, top, right, bottom in shares of the 16:9 picture (it may reach past its sides); H: height of the whole picture in pixels"""
    l, t, r, b = box; W = r - l; hh = b - t; s.render.resolution_y = round(H * hh); s.render.resolution_x = round(H * 16 / 9 * W); cam.data.angle_y = 2 * math.atan(math.tan(FOV / 2) * hh); m = max(s.render.resolution_x, s.render.resolution_y); f = s.render.resolution_y; cam.data.shift_x = ((l + r) / 2 - .5) * (H * 16 / 9) / f; cam.data.shift_y = (.5 - (t + b) / 2) * H / f
    bg.inputs[1].default_value = float(os.environ.get('SKYK', '1.')) if light == 'A' else 0.
    for k in KEY: k.hide_render = light != 'B' or name in ('land', 'try')
    SUN.hide_render = light != 'B'
    s.render.filepath = f'{OUT}/{name}_{light}.exr'; bpy.ops.render.render(write_still=True); print('shot', name, light, s.render.resolution_x, s.render.resolution_y, flush=True)
_l = bpy.data.lights.new('sun', 'SUN'); _l.energy = 5.2; _l.angle = math.radians(1.6); _l.color = (1, .76, .50); SUN = link(bpy.data.objects.new('sun', _l)); SUN.rotation_euler = Vec((-.838, .484, .235)).to_track_quat('Z', 'Y').to_euler()
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 5.35; cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', '5')); cam.data.sensor_height = 24
def depths():
    """how far away everything is: the game lets haze and blown sand live in the picture with it. 0 at 3 m, 1 at 400 m, in steps of equal ratio"""
    for m in bpy.data.materials:
        nt = m.node_tree; o = nt.nodes['Material Output']; e = nt.nodes.new('ShaderNodeEmission'); c = nt.nodes.new('ShaderNodeCameraData'); l = nt.nodes.new('ShaderNodeMath'); l.operation = 'LOGARITHM'; l.inputs[1].default_value = 400 / 3; d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = 3; nt.links.new(c.outputs['View Z Depth'], d.inputs[0]); nt.links.new(d.outputs[0], l.inputs[0]); nt.links.new(l.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    s.cycles.samples = 8; s.cycles.use_denoising = False; cam.data.dof.use_dof = False
if PART in ('land', 'try'):
    # the sword gives its light and shadow to the sand even where only the sand is seen
    HH = int(os.environ.get('HH', '1250')) if PART == 'land' else 540; sw = saif()
    for o in sw: o.matrix_world = PLACE @ o.matrix_world; o.visible_camera = PART == 'try'
    d = dune(); print('ground', flush=True); LBOX = (-.2, float(os.environ.get('UP', '.22')), 1.2, float(os.environ.get('DOWN', '1')))
    if PART == 'try': [shoot('try', (0, 0, 1, 1), HH, l) for l in 'AB']
    else:
        for n in os.environ.get('LAYERS', 'land,sword').split(','):
            d.is_holdout = n == 'sword'; d.visible_glossy = n != 'sword';          # steel that mirrors nothing but sand looks like wood
            cam.data.dof.use_dof = n != 'sword'
            for o in sw: o.visible_camera = n == 'sword'
            for l in 'AB': shoot(n, (.44, .04, .84, .92) if n == 'sword' else LBOX, 1600 if n == 'sword' else HH, l)
        if n != 'sword':
            for o in sw: o.visible_camera = False
            d.is_holdout = False; depths(); shoot(n, LBOX, HH * .5, 'Z')
    sys.exit()
SUN.hide_render = True; cam.data.dof.use_dof = False
if PART in ('sword', 'mask', 'test', 'foot'):
    S_ = saif()
    for o in S_: o.matrix_world = PLACE @ o.matrix_world
if PART == 'test' and SM < 20:
    dune(); shoot('close', (.44, .10, .80, .60), 1300, 'A'); shoot('close', (.44, .10, .80, .60), 1300, 'B')
elif PART == 'foot':
    SUN.hide_render = False; dune()
    for l in 'AB': SUN.hide_render = l == 'A'; shoot('foot', (.55, .62, .85, .95), 1300, l)
elif PART == 'test':
    dune(); shoot('test', (0, 0, 1, 1), 540, 'A'); shoot('test', (0, 0, 1, 1), 540, 'B')
if PART in ('sword', 'mask'):
    d = dune(); d.is_holdout = True; BOX = (.44, .04, .84, .92)
    for l in 'AB' if PART == 'sword' else '': shoot('sword', BOX, 1600, l)
    for m in bpy.data.materials:          # where the gold is: for the glow
        nt = m.node_tree; out = nt.nodes['Material Output'] if 'Material Output' in nt.nodes else None
        if not out or m.name == 'sand': continue
        e = MASK['v'] if m.name == 'steel' else nt.nodes.new('ShaderNodeEmission')
        if m.name != 'steel': e.inputs[0].default_value = (0, 0, 0, 1)
        nt.links.new(e.outputs[0], out.inputs[0])
    s.cycles.samples = 24; s.cycles.use_denoising = False; shoot('sword', BOX, 1600, 'M')
if PART == 'dune':
    for o in saif(): o.matrix_world = PLACE @ o.matrix_world; o.visible_camera = False
    dune()
    for l in 'AB': shoot('dune', (-.2, .60, 1.2, 1.0), 1100, l)
if PART == 'charm':
    G = Mat.Translation(PLACE @ Vec((-.062, -.016, 1.622)))
    for o in charm(): o.matrix_world = G @ Mat.Rotation(.35, 4, 'Z') @ Mat.Scale(1.25, 4) @ o.matrix_world
    p = G.translation; from bpy_extras.object_utils import world_to_camera_view as wc; s.render.resolution_x, s.render.resolution_y = 1600, 900; bpy.context.view_layer.update(); q = wc(s, cam, p); print('HANG', q.x, 1 - q.y)
    for l in 'AB': shoot('charm', (q.x - .055, 1 - q.y - .01, q.x + .055, 1 - q.y + .30), 1600, l)
