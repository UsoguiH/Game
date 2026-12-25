"""Arena 1, The Ribs. Usage: arena_ribs.py preview|final|side|env|sky|low  [samples] [width]"""
import sys, json, time
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(4); R = random.random
AZ = math.radians(36); AX = np.array([-math.sin(AZ), 0, -math.cos(AZ)]); RT = np.array([math.cos(AZ), 0, -math.sin(AZ)]); UPV = np.array([0, 1., 0])
def H(s, u, y): return AX * s + RT * u + UPV * y          # hull space: along, across, up

# ------------------------------------------------------------------ materials
def wood(name, val=1.0, tint=(1, .93, .86), salt=1.0, tex='rough_wood', wet=1.0):
    m = Mat(name); uv = m.coords('UV', 1.0); ob = m.coords('Object', 1.0); pos = m.geo('Position'); z = m.sep(pos)[2]
    c = m.mix(1.0, m.grade(m.img(tex, 'd', uv, 'sRGB'), .8, val), tint, 'MULTIPLY'); n = m.noise(ob, 1.7); fine = m.noise(ob, 14, 8, .7)
    c = m.mix(m.ramp(n, .45, .7, 0, .55), c, m.mix(1.0, c, (.42, .36, .36), 'MULTIPLY'))
    # Below the old water line: dark, wet and grown over. Above it: dry with salt.
    line = m.math('ADD', z, m.math('MULTIPLY', n, 1.6)); damp = m.ramp(line, 1.3, 3.0, wet, 0)
    c = m.mix(damp, c, m.mix(1.0, c, (.30, .27, .27), 'MULTIPLY'))
    weed = m.math('MULTIPLY', damp, m.ramp(m.noise(ob, 3.1), .52, .66)); c = m.mix(weed, c, (.035, .042, .022))
    up = m.ramp(m.sep(m.geo('Normal'))[2], .1, .9); crust = m.math('MULTIPLY', m.ramp(m.math('ADD', fine, m.math('MULTIPLY', up, .3)), .56, .74), .85 * salt)
    crust = m.math('MAXIMUM', crust, m.math('MULTIPLY', m.ramp(m.noise(ob, 2.3, 9, .72), .57, .66), .7 * salt))
    crust = m.math('MULTIPLY', crust, m.ramp(z, .5, 2.2, .35, 1))
    c = m.mix(crust, c, (.66, .61, .58))
    r = m.ramp(m.img(tex, 'r', uv), 0, 1, .45, 1.0); r = m.mix(damp, r, .22); r = m.mix(crust, r, .8)
    h = m.math('ADD', m.img(tex, 'h', uv), m.math('MULTIPLY', crust, .25))
    return m.set(Base_Color=c, Roughness=r, Normal=m.bump(h, .035, .9, m.bump(fine, .008, .6)))
FRAME = wood('frame', 1.0); PLANK = wood('plank', .95, (1, .9, .82), .8, 'weathered_planks'); DARK = wood('dark', .6, (1, .92, .88), .45)

def sand():
    m = Mat('sand'); w = m.geo('Position'); d = m.n('ShaderNodeMapping'); d.inputs['Scale'].default_value = (.34,) * 3; m.l(w, d.inputs[0]); q = d.outputs[0]
    d2 = m.n('ShaderNodeMapping'); d2.inputs['Scale'].default_value = (.21,) * 3; d2.inputs['Rotation'].default_value = (0, 0, .9); m.l(w, d2.inputs[0]); q2 = d2.outputs[0]
    big = m.noise(w, .33, 5); mid = m.noise(w, 1.6, 8, .62); fine = m.noise(w, 26, 6, .7)
    a = m.mix(m.ramp(big, .42, .6), m.img('coast_sand_01', 'd', q, 'sRGB'), m.img('damp_beach_sand_02', 'd', q2, 'sRGB'))
    c = m.mix(1.0, m.grade(a, .72, 1.25), (1.0, .92, .88), 'MULTIPLY')
    pud = m.n('ShaderNodeAttribute', attribute_name='puddle').outputs['Fac']
    water = m.ramp(m.math('ADD', pud, m.math('MULTIPLY', mid, .28)), .60, .635); damp = m.ramp(m.math('ADD', pud, m.math('MULTIPLY', mid, .3)), .30, .62)
    # Salt left where the water dried: a pale crust with broken edges.
    salt = m.math('MULTIPLY', m.ramp(m.math('ADD', m.noise(w, .75, 9, .68), m.math('MULTIPLY', fine, .12)), .55, .62), m.math('SUBTRACT', 1.0, damp))
    c = m.mix(m.math('MULTIPLY', salt, .82), c, (.72, .68, .66)); c = m.mix(m.math('MULTIPLY', damp, .8), c, m.mix(1.0, c, (.36, .33, .34), 'MULTIPLY'))
    r = m.mix(damp, m.ramp(fine, .3, .7, .72, .95), .3); r = m.mix(water, r, .035)
    # Tide ripples.
    wv = m.n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL'); wv.inputs['Scale'].default_value = 1.7; wv.inputs['Distortion'].default_value = 5.5; wv.inputs['Detail'].default_value = 3; wv.inputs['Detail Scale'].default_value = .7; m.l(w, wv.inputs[0])
    dry = m.math('SUBTRACT', 1.0, water)
    h = m.math('ADD', m.math('MULTIPLY', wv.outputs[1], .30), m.math('ADD', m.img('coast_sand_01', 'h', q), m.math('MULTIPLY', salt, .35)))
    return m.set(Base_Color=c, Roughness=r, Specular_IOR_Level=.5, Normal=m.bump(h, .05, m.math('MULTIPLY', dry, .95), m.bump(fine, .006, m.math('MULTIPLY', dry, .7))))
SAND = sand()

def growth():
    m = Mat('growth'); o = m.coords('Object', 1.0); c = m.mix(m.ramp(m.noise(o, 30, 5), .35, .65), (.42, .37, .33), (.16, .12, .12)); c = m.mix(m.ramp(m.sep(m.geo('Normal'))[2], .2, .9, 0, .6), c, (.7, .64, .6))
    return m.set(Base_Color=c, Roughness=.75, Normal=m.bump(m.noise(o, 60, 4), .006))
GROW = growth()
def iron():
    m = Mat('iron'); o = m.coords('Object', 1.0); q = m.coords('Object', .8); c = m.mix(1.0, m.img('rusty_metal_02', 'd', q, 'sRGB', True), (.62, .5, .46), 'MULTIPLY'); f = m.noise(o, 9, 8, .7)
    return m.set(Base_Color=m.mix(m.ramp(f, .55, .7, 0, .5), c, (.6, .55, .52)), Roughness=.7, Metallic=.25, Normal=m.bump(m.math('ADD', m.img('rusty_metal_02', 'h', q, 'Non-Color', True), f), .02))
IRON = iron()
def fabric(name, col):
    m = Mat(name); return m.set(Base_Color=col, Roughness=.95)
ROPE = fabric('rope', (.20, .155, .115))

# ------------------------------------------------------------------ hull
W0, BOW = 7.3, 23.5
def half(s):
    f = 1.0 if s < 8 else max(0.02, 1 - ((s - 8) / (BOW - 8)) ** 2.1)
    return W0 * f
def rib_u(s, y):
    k = .90 + .15 * math.sin(math.pi * min(1, (y + .9) / 6.4)); k -= max(0, y - 3.4) ** 2 * .024
    # Bow frames flare less and lean in.
    return half(s) * k
def rib_path(s, sd, top, lean=0, y0=-.9): return [H(s + lean * (max(0, y) / 7) ** 1.5, sd * rib_u(s, y), y) for y in np.linspace(y0, top, 26)]
STATIONS = [s for s in np.arange(-9.0, 22.6, 1.32)]
RIBS = []
for i, s in enumerate(STATIONS):
    for sd in (-1, 1):
        k = i * 2 + (sd > 0); r = random.Random(k * 13 + 5); top = 7.3 + r.uniform(-.5, .9)
        if s > 17: top += (s - 17) * .25
        broke = r.random()
        if 3 < s < 17 and broke < .30: top = r.uniform(3.0, 5.2)
        if (i, sd) in ((13, 1), (17, -1), (21, -1), (22, -1)): top = 1.7                      # Two gaps, one of them where the sun comes through.
        lean = r.uniform(-.35, .35); path = rib_path(s, sd, top, lean)
        timber(path, .27, .36, AX, FRAME, seed=k, splinter=(0, r.uniform(.4, 1.1) if top < 7 else .35), low_step=.8, taper=(1.12, .84)); RIBS.append((s, sd, top, lean))
        # Doubled frame, butt-jointed higher up.
        if top > 4: a = r.uniform(.2, 1.4); timber([H(p @ AX + .27, p @ RT, p[1]) for p in np.array(rib_path(s, sd, min(top, r.uniform(3.6, 6.2)), lean, a))], .24, .33, AX, FRAME, seed=k + 200, splinter=(.1, .3), low_step=.9)

def strake(y, sd, s0, s1, w, th, off, m, seed, broken=(.5, .5)):
    P = [H(s, sd * (rib_u(s, y) + off), y + .05 * math.sin(s * 1.3 + seed)) for s in np.linspace(s0, s1, max(3, int((s1 - s0) * 1.6)))]
    up = unit(H(0, sd * (rib_u(s0, y + .3) - rib_u(s0, y - .3)), .6)); return timber(P, w, th, up, m, seed=seed, step=.09, rough=.007, splinter=broken, low_step=1.3, uvs=.45)
# Outer planking: whole low down, torn away above, so light comes in bars.
for sd in (-1, 1):
    y = .0; row = 0
    while y < 7.2:
        r = random.Random(row * 31 + (sd > 0) * 7); s = -9.5 + r.uniform(0, 3)
        keep = .97 if y < 1.0 else (.66 if y < 2.2 else (.34 if y < 4.6 else .2))
        if sd > 0 and y > .7: keep *= .62                                  # The sunny side lost more.
        while s < 21.5:
            L = r.uniform(2.6, 6.5)
            if r.random() < keep: strake(y, sd, s, min(22.3, s + L), .285, .075, .24, PLANK, row * 50 + int(s * 3) + (sd > 0) * 999, (r.uniform(.1, .9), r.uniform(.1, .9)))
            s += L + .02
        y += .31; row += 1
    # Wales and an inner clamp: long, heavy, continuous lines that carry the eye to the bow.
    for y, w, off in ((2.55, .34, .30), (4.55, .32, .30), (3.9, .26, -.26)): strake(y, sd, -9, 9.5 if (y == 4.55 and sd > 0) else 21.8, w, .16, off, DARK, int(y * 100) + sd, (.4, 1.3))
# Stem post, keelson, breast hooks.
stem = [H(BOW - 1.6 + .05 * y * y * .55, .0, y) for y in np.linspace(-1, 9.4, 26)]; timber(stem, .42, .75, RT, FRAME, seed=900, splinter=(0, .5), low_step=.8)
timber([H(s, .1 * math.sin(s), .05 + 0 - max(0, s - 14) * .05) for s in np.linspace(9.2, BOW - 1.7, 24)], .46, .42, RT, DARK, seed=901, splinter=(.35, 0))
# Deck beams: some whole, one snapped, one fallen.
def beam(s, y, u0, u1, seed, sp=(.1, .1), droop=0): 
    P = [H(s, u, y + .28 * (1 - (u / 7) ** 2) - droop * max(0, (u - u0) / (u1 - u0)) ** 1.4) for u in np.linspace(u0, u1, 16)]; return timber(P, .30, .34, AX, FRAME, seed=seed, splinter=sp, low_step=1.0)
for s, y in ((3.0, 5.35), (13.6, 5.1), (18.8, 5.2)): beam(s, y, -rib_u(s, y), rib_u(s, y), int(s * 10))
beam(8.4, 5.2, -rib_u(8.4, 5), -1.7, 841, (.1, 1.3), .5); beam(8.4, 5.2, rib_u(8.4, 5) * 1, 4.4, 842, (.1, 1.0), .35)
beam(16.2, 5.1, rib_u(16.2, 5), 1.6, 843, (.1, 1.3), .6)
timber([H(10.2, -6.6, 3.9), H(11.4, -3.4, .15)], .32, .32, AX, FRAME, seed=850, splinter=(.9, .2)); timber([H(12.5, 4.6, .12), H(15.0, 2.7, .28)], .30, .30, UPV, DARK, seed=851, splinter=(.7, .5))
timber([H(6.9, 6.0, .10), H(9.0, 4.9, .14)], .26, .24, UPV, DARK, seed=852, splinter=(.6, .8)); timber([H(1.8, -6.75, .1), H(5.0, -5.95, .1)], .28, .26, UPV, DARK, seed=853, splinter=(.7, .3))
timber([H(12.0, .9, -.5), H(12.6, 1.05, 2.2)], .62, .62, RT, DARK, seed=854, splinter=(0, .9))      # Mast stump.
# A few loose planks lying in the sand.
for i in range(16):
    r = random.Random(i + 70); s, u = r.uniform(6.6, 19), r.uniform(-1, 1); u = u * half(s) * .8; a = r.uniform(0, 3.1); d = AX * math.cos(a) + RT * math.sin(a); L = r.uniform(.8, 2.6); c = H(s, u, .03)
    timber([c - d * L / 2, c + d * L / 2 + UPV * r.uniform(-.06, .22)], .26, .06, np.cross(d, UPV), PLANK, seed=300 + i, splinter=(.4, .5), step=.08)

# ------------------------------------------------------------------ seabed
def height(x, z):
    p = np.array([x, 0, z]); s, u = p @ AX, p @ RT; rad = math.hypot(x, z)
    calm = min(1, max(0, (rad - 5.8) / 3.2)); calm = calm * calm * (3 - 2 * calm)
    y = fbm((x, 0, z), .22, 3, 3) * .20 * calm + fbm((x, 0, z), .9, 8, 2) * (.012 + .03 * calm)
    if -11 < s < BOW:   # Sand banked against both sides of the hull.
        e = rib_u(min(s, 20), .1) - abs(u); y += .62 * math.exp(-((e - .1) / 1.15) ** 2) * (.75 + .5 * nz((s, 0, u), .6, 5)) * calm
    y += .5 * math.exp(-(((s - 12.2) ** 2 + (u - .9) ** 2) / 1.3)) * .5
    return y
def grid(rmax, n, name, fine=True):
    # Denser near the circle: rows spaced by a power curve.
    k = np.linspace(-1, 1, n); ax = np.sign(k) * np.abs(k) ** 2.0 * rmax; V = np.zeros((n, n, 3)); A = np.zeros((n, n))
    for i, x in enumerate(ax):
        for j, z in enumerate(ax):
            y = height(x, z); V[i, j] = (x, y, z); s, u = AX[0] * x + AX[2] * z, RT[0] * x + RT[2] * z
            basin = .5 + .5 * fbm((x, 0, z), .27, 21, 3); A[i, j] = min(1, max(0, basin * 1.05 - y * 1.6 - .06 + .14 * math.exp(-((s - 8.6) / 3.0) ** 2 - ((u + 1.2) / 3.2) ** 2)))
            rr = math.hypot(x, z); A[i, j] *= .30 + .70 * min(1, max(0, (rr - 5.0) / 3.5)); A[i, j] = max(A[i, j] - .03, 0)
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    return V, A, F
V, A, F = grid(420, 520, 'sea'); bed = mesh('seabed', V.reshape(-1, 3), F, SAND); at = bed.data.attributes.new('puddle', 'FLOAT', 'POINT'); at.data.foreach_set('value', A.ravel())
V, A, F = grid(420, 84, 'low'); LOW.add(V.reshape(-1, 3), F)

# Barnacles and coral on everything the water covered.
def cone(seed):
    r = random.Random(seed); n = 9; V = []; prof = [(1, 0), (.86, .35), (.62, .72), (.42, .8), (.34, .5)]
    for a, h in prof:
        for k in range(n): q = 2 * math.pi * k / n; f = a * (1 + .12 * math.sin(k * 3 + seed)); V.append((f * math.cos(q), h, f * math.sin(q)))
    return V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
def cluster(name, seed, count, spread):
    r = random.Random(seed); VV = []; FF = []; b = 0
    for i in range(count):
        V, F = cone(seed * 50 + i); a, d = r.uniform(0, 6.3), spread * r.random() ** .7; sc = r.uniform(.012, .045); VV += [(v[0] * sc + math.cos(a) * d, v[1] * sc * 1.25, v[2] * sc + math.sin(a) * d) for v in V]; FF += [tuple(q + b for q in f) for f in F]; b += len(V)
    o = mesh(name, VV, FF, GROW); bpy.context.scene.collection.objects.unlink(o); return o.data
CL = [cluster(f'cl{i}', i, 46, .17) for i in range(6)]
from mathutils import Matrix
def place(me, p, normal, scale, spin):
    o = link(bpy.data.objects.new('g', me)); q = Vec(G(normal)).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z'); o.matrix_world = Matrix.Translation(Vec(G(p))) @ q @ Matrix.Scale(scale, 4)
for i in range(1500):
    s, sd, top, lean = RIBS[int(R() * len(RIBS))]
    if s < 2: continue
    y = min(top, R() ** 1.8 * 3.0 + .05); f = int(R() * 3); u = sd * rib_u(s, y); n, d = ((-RT * sd, .17), (-AX, .125), (AX, .125))[f]; j = (R() - .5) * .2
    place(CL[i % 6], H(s, u, y) + n * d + (AX * j if f == 0 else RT * j) + AX * lean * (max(0, y) / 7) ** 1.5, n, .6 + R() * .9, R() * 6)

# Imported pieces, from Poly Haven (CC0).
def gltf(name, tag):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ASSETS}/m/{name}/{name}.gltf'); new = [o for o in bpy.data.objects if o not in before]
    e = link(bpy.data.objects.new(tag, None))
    for o in new:
        if o.parent is None: o.parent = e
    return e, [o for o in new if o.type == 'MESH']
def low_of(objs, ratio):
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); t = link(bpy.data.objects.new('tmp', me)); t.matrix_world = o.matrix_world
        md = t.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, max(ratio, 24 / max(1, len(me.polygons)))); dg2 = bpy.context.evaluated_depsgraph_get(); m2 = t.evaluated_get(dg2).to_mesh()
        W = t.matrix_world; V = [W @ v.co for v in m2.vertices]; LOW.add([(v.x, v.z, -v.y) for v in V], [tuple(p.vertices) for p in m2.polygons]); bpy.data.objects.remove(t)
def ship(name, s, u, yaw, roll, sink, ratio, pitch=0):
    e, ms = gltf(name, 'ship'); 
    for o in ms:
        for sl in o.material_slots:                                        # Bare, soaked wrecks: strip the clean finish.
            b = sl.material.node_tree.nodes.get('Principled BSDF') if sl.material else None
            if b and b.inputs['Base Color'].links:
                m = Mat.__new__(Mat); m.m = sl.material; m.t = m.m.node_tree; m.N = m.t.nodes; m.b = b; src = b.inputs['Base Color'].links[0].from_socket; m.l(m.mix(.75, m.grade(src, .3, .55), (.09, .075, .075)), b.inputs['Base Color'])
    e.matrix_world = Matrix.Translation(Vec(G(H(s, u, sink)))) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Rotation(pitch, 4, 'Y'); bpy.context.view_layer.update(); low_of(ms, ratio)
ship('dutch_ship_large_01', 74, -30, 2.2, .34, -1.6, .035); ship('dutch_ship_medium', 62, 26, .5, -.42, -1.2, .05, .06); ship('dutch_ship_large_01', 128, 34, 1.1, .22, -2.6, .02, -.05); ship('dutch_ship_medium', 118, -70, 2.9, -.3, -1.8, .03)
e, ms = gltf('wooden_barrels_01', 'barrels'); e.matrix_world = Matrix.Translation(Vec(G(H(7.6, -4.7, .12)))) @ Matrix.Rotation(.7, 4, 'Z') @ Matrix.Rotation(.14, 4, 'X'); bpy.context.view_layer.update(); low_of(ms, .04)
# The bell on the horizon, leaning.
prof = [(0, 1), (.25, .99), (.42, .93), (.5, .8), (.55, .55), (.64, .3), (.8, .12), (.98, .02), (1.0, -.05)]; n = 48
BV = [(r * math.cos(a), y * 1.55, r * math.sin(a)) for r, y in prof for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; BF = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
t = .3; BV = np.array(BV) * 15; BV = np.stack([BV[:, 0] * math.cos(t) - BV[:, 1] * math.sin(t), BV[:, 0] * math.sin(t) + BV[:, 1] * math.cos(t), BV[:, 2]], 1); BV = BV[:, :1] * RT + BV[:, 1:2] * UPV + BV[:, 2:] * AX + H(150, -13.5, -3.0); mesh('bell', BV, BF, IRON); LOW.add(BV, BF)
# Anchor chain across the foreground sand.
def torus(R0, r, n=18, m=8): return [((R0 + r * math.cos(b)) * math.cos(a) * 1.35, r * math.sin(b), (R0 + r * math.cos(b)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) for b in np.linspace(0, 2 * math.pi, m, endpoint=False)], [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]
TV, TF = torus(.085, .026); TV = np.array(TV); ch = catmull([H(6.6, 3.4, 0), H(6.3, 4.6, 0), H(7.6, 5.4, 0), H(8.3, 6.6, .3), H(8.1, 7.1, 1.5), H(8.3, 7.0, 3.1)], 20); C, _ = resample(ch, .165)
CV = []; CF = []
for i, p in enumerate(C):
    T = unit(C[min(i + 1, len(C) - 1)] - C[max(0, i - 1)]); U = unit(np.cross(T, [.3, 1, .1])); N = np.cross(U, T)
    if i % 2: U, N = N, -U
    base = p + UPV * (max(height(p[0], p[2]) + .035, p[1]) - p[1]); b = len(CV); CV += list(base + TV[:, :1] * T + TV[:, 1:2] * N + TV[:, 2:] * U); CF += [tuple(q + b for q in f) for f in TF]
mesh('chain', CV, CF, IRON); step = [C[i] + UPV * (max(height(C[i][0], C[i][2]) + .035, C[i][1]) - C[i][1]) for i in range(0, len(C), 3)]
for a, b in zip(step, step[1:]):
    T = unit(b - a); U = unit(np.cross(T, [.3, 1, .1])) * .07; N = np.cross(U, T); q = [a + U, a + N, a - U, a - N, b + U, b + N, b - U, b - N]; LOW.add(q, [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)])

# ------------------------------------------------------------------ nets and ropes: live in the game, so here they only cast shadows
NETS = []
def net(top, drop, swell, seed, cell=.17):
    """Hangs from a polyline. Saved for the game, and used here for shadows only."""
    top = np.array(top, float); L = np.linalg.norm(top[-1] - top[0]); nu = max(6, int(L / .28)); nv = max(5, int(drop / .28)); P, _ = resample(top, L / nu); nu = len(P); r = random.Random(seed); ph = r.uniform(0, 6)
    V = np.zeros((nu, nv + 1, 3)); face = unit(np.cross(top[-1] - top[0], UPV))
    for i in range(nu):
        q = i / (nu - 1); hang = drop * (.68 + .32 * abs(math.sin(q * 5 + ph)))
        for j in range(nv + 1):
            k = j / nv; sag = .22 * math.sin(math.pi * ((q * 3) % 1)) * (1 - k) ; V[i, j] = P[i] + UPV * (-hang * k - sag) + face * (swell * math.sin(math.pi * k * .8) + .10 * math.sin(q * 11 + k * 5 + ph)) + (top[-1] - top[0]) / L * .15 * math.sin(k * 4 + ph) * k
    UV = [[(i * L / nu / cell, j * drop / nv / cell) for j in range(nv + 1)] for i in range(nu)]
    F = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu - 1) for j in range(nv)]
    NETS.append(dict(kind='net', v=np.round(V.reshape(-1, 3), 3).ravel().tolist(), uv=np.round(np.array(UV).reshape(-1, 2), 3).ravel().tolist(), i=[int(x) for f in F for x in (f[0], f[1], f[2], f[0], f[2], f[3])], w=[round(j / nv, 2) for i in range(nu) for j in range(nv + 1)]))
    o = mesh('net', V.reshape(-1, 3), F, NETM, np.array(UV).reshape(-1, 2)); o.visible_camera = False; o.visible_glossy = False
def netmat():
    m = Mat('net'); uv = m.n('ShaderNodeTexCoord').outputs['UV']; s = m.sep(uv); lines = None
    for a in (m.math('ADD', s[0], s[1]), m.math('SUBTRACT', s[0], s[1])):
        d = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ABSOLUTE', a)), .5)); q = m.math('GREATER_THAN', d, .445); lines = q if lines is None else m.math('MAXIMUM', lines, q)
    return m.set(Base_Color=(.16, .12, .09), Roughness=.95, Alpha=lines)
NETM = netmat()
def rope(P, r=.022): P = catmull(P, 8); NETS.append(dict(kind='rope', p=np.round(P, 3).ravel().tolist(), r=r)); 
def bt(s, u, y): return H(s, u, y + .28 * (1 - (u / 7) ** 2) + .1)
net([H(6.6, -rib_u(6.6, 4.5) + .3, 4.6), H(8.3, -rib_u(8.3, 4.8) + .3, 4.9), H(8.4, -4.2, 5.0), H(8.4, -2.0, 4.75)], 3.2, .35, 1)
net([bt(13.6, -4.6, 5.0), bt(13.6, -.9, 5.0)], 2.7, .3, 2); net([bt(13.6, 2.4, 5.0), bt(13.6, 5.2, 5.0)], 3.3, -.3, 3); net([H(4.4, rib_u(4.4, 4.2) - .25, 4.3), H(7.3, rib_u(7.3, 4.3) - .25, 4.35)], 3.4, -.35, 4); net([bt(3.0, -4.8, 5.3), bt(3.0, -2.6, 5.3)], 1.5, .2, 5)
rope([bt(8.4, 5.4, 4.85), H(8.5, 3.4, 3.1), H(9.5, 1.9, 2.55), bt(13.6, .6, 5.0)]); rope([bt(13.6, -.6, 5.0), H(13.5, -.5, 3.4), H(13.6, -.4, 1.7)], .026); rope([bt(3.0, 1.0, 5.3), H(4.8, 1.8, 4.35), bt(8.4, 4.8, 5.0)], .02)
rope([H(5.7, -rib_u(5.7, 5) + .2, 5.0), H(5.9, -5.9, 3.0), H(5.7, -5.85, 1.0)], .024); rope([bt(18.8, -2, 5.1), H(17, -1.4, 3.9), bt(13.6, -1.8, 5.0)], .02)
for q in [q for q in NETS if q['kind'] == 'rope']:
    P = np.array(q['p']).reshape(-1, 3); cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = q['r']; sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1)
    for a, p in zip(sp.points, P): a.co = (*G(p), 1)
    o = link(bpy.data.objects.new('rope', cu)); cu.materials.append(ROPE); o.visible_camera = False; o.visible_glossy = False

# ------------------------------------------------------------------ light: sun and sky are rendered apart so the game can shadow the sun on its own
sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; N.clear()
out = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); env = N.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(f'{ASSETS}/h/qwantani_dusk_2_puresky.hdr')
px = np.zeros(env.image.size[0] * env.image.size[1] * 4, np.float32); env.image.pixels.foreach_get(px); px = px.reshape(env.image.size[1], env.image.size[0], 4)[..., :3]; lum = px.sum(2); j, i = np.unravel_index(lum.argmax(), lum.shape)
sun_az_img = (i + .5) / px.shape[1] * 2 * math.pi - math.pi         # Blender puts u=0.5 at -Y... measured below against our sun.
want = math.atan2(-SUN[2], SUN[0]); img_dir = math.atan2(-math.cos(sun_az_img + math.pi / 2), math.sin(sun_az_img + math.pi / 2)); mp.inputs['Rotation'].default_value = (0, 0, 0)
img_dir = math.pi - (i + .5) / px.shape[1] * 2 * math.pi; mp.inputs['Rotation'].default_value = (0, 0, -(want - img_dir)); print('sun pixel', i, j, 'peak', lum.max(), 'median', np.median(lum))
def col(x): return (*x, 1)
sep = N.new('ShaderNodeSeparateXYZ'); ramp = N.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements; el[0].position = .0; el[0].color = col((.62, .235, .165)); el[1].position = 1; el[1].color = col((.075, .07, .185))
for p, c in ((.10, (.56, .215, .175)), (.28, (.33, .15, .20)), (.55, (.15, .105, .22))): q = el.new(p); q.color = col(c)
mixn = N.new('ShaderNodeMix'); mixn.data_type = 'RGBA'; mixn.blend_type = 'MULTIPLY'; mixn.inputs[0].default_value = .8; hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .35; hs.inputs['Value'].default_value = 1.0
L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0]); L.new(env.outputs[0], hs.inputs['Color']); L.new(tc.outputs['Generated'], sep.inputs[0]); L.new(sep.outputs[2], ramp.inputs[0])
gain = N.new('ShaderNodeVectorMath'); gain.operation = 'SCALE'; gain.inputs['Scale'].default_value = float(1.5 / max(np.median(lum), 1e-3)); L.new(hs.outputs[0], gain.inputs[0]); clampn = N.new('ShaderNodeVectorMath'); clampn.operation = 'MINIMUM'; clampn.inputs[1].default_value = (3.2, 3.0, 2.9); L.new(gain.outputs[0], clampn.inputs[0])
L.new(ramp.outputs[0], mixn.inputs[6]); L.new(clampn.outputs[0], mixn.inputs[7]); L.new(mixn.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.25; L.new(bg.outputs[0], out.inputs[0])
sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = 9.0; sl.color = (1.0, .62, .38); sl.angle = math.radians(.9); so = link(bpy.data.objects.new('sun', sl)); so.rotation_euler = Vec(G(SUN)).to_track_quat('Z', 'Y').to_euler()
vl = sc.view_layers[0]
vl.use_pass_z = True

# ------------------------------------------------------------------ cameras and output
def camera(pos, look, vfov, aspect, width):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); o.location = G(pos); o.rotation_euler = (Vec(G(look)) - Vec(G(pos))).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle_y = vfov; c.clip_end = 2000; c.clip_start = .05
    sc.camera = o; sc.render.resolution_x = width; sc.render.resolution_y = int(round(width / aspect / 2) * 2); sc.render.resolution_percentage = 100; return o
def wide(v): return 2 * math.atan(math.tan(math.radians(v) / 2) * OVERSCAN)
mode = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 48; width = int(sys.argv[3]) if len(sys.argv) > 3 else 960
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 8; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.media_type = 'IMAGE' if mode == 'preview' else 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'PNG' if mode == 'preview' else 'OPEN_EXR_MULTILAYER'
if mode != 'preview': sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'ZIP'
f = unit(CAM_LOOK - CAM_POS); right = unit(np.cross(f, UPV))
VIEWS = {'main': (CAM_POS, CAM_LOOK), 'left': (CAM_POS - right * 1.15, CAM_LOOK - right * .9), 'right': (CAM_POS + right * 1.15, CAM_LOOK + right * .9)}
def passes(name):
    # Cycles only denoises the full image, so each light gets its own render rather than a light group.
    for which in ('sun', 'fill'):
        so.hide_render = which == 'fill'; bg.inputs[1].default_value = 1.25 if which == 'fill' else 0
        sc.render.filepath = f'{OUT}/{name}_{which}.exr'; bpy.ops.render.render(write_still=True); print('PASS', name, which, round(time.time() - t0), flush=True)
print('low triangles', sum(len(a) for a in [LOW.F]), 'objects', len(bpy.data.objects), flush=True); t0 = time.time()
if mode in ('preview', 'final', 'side'):
    for v in (['main'] if mode != 'side' else ['left', 'right']):
        camera(*VIEWS[v], wide(CAM_VFOV), GAME_ASPECT, width)
        if mode == 'preview': sc.render.filepath = f'{OUT}/ribs_{v}.png'; bpy.ops.render.render(write_still=True)
        else: passes(f'ribs_{v}')
        print('RENDERED', v, round(time.time() - t0), flush=True)
if mode == 'sky':      # Nothing but air, for the dome behind the wrecks.
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE'): o.hide_render = True
    cam = camera(np.array([0, 1.3, 0]), np.array([0, 1.3, -1]), 1, 2, 2048); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; so.hide_render = True; sc.render.filepath = f'{OUT}/ribs_sky.exr'; bpy.ops.render.render(write_still=True); print('RENDERED sky', round(time.time() - t0))
if mode == 'env':
    cam = camera(np.array([0, 1.3, 0]), np.array([0, 1.3, -1]), 1, 2, 1024); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; passes('ribs_env')
if mode in ('low', 'preview'):
    V, F = LOW.arrays(); V.astype('<f4').tofile(f'{OUT}/ribs_low_v.bin'); F.astype('<u4').tofile(f'{OUT}/ribs_low_i.bin')
    json.dump(dict(views={k: dict(pos=list(map(float, a)), look=list(map(float, b))) for k, (a, b) in VIEWS.items()}, vfov=math.degrees(wide(CAM_VFOV)), aspect=GAME_ASPECT, sun=SUN.tolist(), hang=NETS), open(f'{OUT}/ribs.json', 'w')); print('LOW', V.shape, F.shape)
