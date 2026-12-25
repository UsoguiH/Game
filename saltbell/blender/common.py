"""Shared by the arena and character builds. Game space is x right, y up, z toward the player's side;
Blender space is z up. Everything below is written in game space and converted by G()."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector as Vec, noise

ASSETS = os.environ.get('SALTBELL_SRC', './sources')
OUT = os.environ.get('SALTBELL_OUT', './raw')
os.makedirs(OUT, exist_ok=True)

SUN = np.array([-0.42, math.tan(math.radians(11)), -0.91]); SUN /= np.linalg.norm(SUN)
# The duel camera, exactly as in src/render/camera.ts.
CAM_POS, CAM_LOOK, CAM_VFOV = np.array([3.2, 1.32, 3.85]), np.array([-0.1, 1.08, -0.1]), 40.0
GAME_ASPECT, OVERSCAN = 2.17, 1.15

def G(p): return (float(p[0]), -float(p[2]), float(p[1]))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def mesh(name, V, F, mat=None, uv=None, smooth=True):
    """V in game space. uv is per vertex."""
    V = np.asarray(V, float)
    me = bpy.data.meshes.new(name)
    me.from_pydata([G(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    if uv is not None:
        li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        me.uv_layers.new(name='uv').uv.foreach_set('vector', np.asarray(uv, float)[li].ravel())
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me))

def nz(p, s=1.0, seed=0.0): return noise.noise(Vec((p[0] * s + seed * 7.1, p[1] * s + seed * 3.3, p[2] * s + seed * 1.7)))
def fbm(p, s=1.0, seed=0.0, o=4): return sum(nz(p, s * 2 ** i, seed + i) / 2 ** i for i in range(o))
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)

def resample(P, step):
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(round(L[-1] / step)) + 1); t = np.linspace(0, L[-1], n)
    return np.stack([np.interp(t, L, P[:, i]) for i in range(3)], 1), t

def catmull(P, n=10):
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; O = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            O.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(O + [P[-2]])

class Low:
    """Collects the simplified geometry the render is projected onto."""
    def __init__(s): s.V = []; s.F = []; s.n = 0
    def add(s, V, F):
        V = np.asarray(V, float)
        for f in F:
            for k in range(1, len(f) - 1): s.F.append((f[0] + s.n, f[k] + s.n, f[k + 1] + s.n))
        s.V.append(V); s.n += len(V)
    def arrays(s): return np.concatenate(s.V), np.array(s.F, int)
LOW = Low()

def timber(path, w, d, side, mat, seed=0, step=.06, rough=.012, splinter=(0, 0), low=True, uvs=.5, taper=(1, 1), low_step=.7):
    """A squared, worn beam along `path`. `side` is the direction of its width."""
    P, t = resample(path, step); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    ring = []; e = .16
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for k in (e / 2, .25, .5, .75, 1 - e / 2): ring.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    K = len(ring); V = np.zeros((n, K, 3)); UV = np.zeros((n, K, 2)); L = t[-1]
    side = np.asarray(side, float)
    for i in range(n):
        S = unit(side - T[i] * side.dot(T[i])); N = np.cross(T[i], S); q = t[i] / L
        s0 = taper[0] + (taper[1] - taper[0]) * q
        wear = 1 - .05 * abs(nz((t[i], seed, 0), 1.3))
        for k, (a, b) in enumerate(ring):
            pull = 0
            for end, dist in ((splinter[0], t[i]), (splinter[1], L - t[i])):
                if end and dist < end:   # A broken end: long shards at different depths.
                    pull = max(pull, (1 - dist / end) ** 1.5 * (.35 + .65 * abs(math.sin(k * 2.7 + seed * 5))))
            f = s0 * wear * (1 - .85 * pull); r = P[i] + S * a * w / 2 * f + N * b * d / 2 * f
            g = fbm((r[0] * 1.0, r[1] * 1.0, r[2] * 1.0), 2.2, seed, 3) * rough * 1.6 + nz((k * 1.7 + seed, t[i] * .9, seed), 2.1) * rough
            c = 1.0 if (abs(a) > .9 and abs(b) > .9) else .4
            V[i, k] = r + (S * a + N * b) * (g - c * rough * abs(nz(r, 5, seed)))
            UV[i, k] = ((t[i] + seed * .37) * uvs, (k / K * 2 * (w + d) + seed * .61) * uvs)
    F = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n - 1) for k in range(K)]
    F += [tuple(range(K))[::-1], tuple(range((n - 1) * K, n * K))]
    o = mesh('timber', V.reshape(-1, 3), F, mat, UV.reshape(-1, 2))
    if low:
        idx = np.unique(np.linspace(0, n - 1, max(2, int(L / low_step) + 1)).astype(int)); C = [0, 4, 5, 9, 10, 14, 15, 19]
        LV = V[idx][:, C].reshape(-1, 3); M = len(C); m = len(idx)
        LOW.add(LV, [(i * M + k, i * M + (k + 1) % M, (i + 1) * M + (k + 1) % M, (i + 1) * M + k) for i in range(m - 1) for k in range(M)]
                + [tuple(range(M))[::-1], tuple(range((m - 1) * M, m * M))])
    return o

# ------------------------------------------------------------------ materials
class Mat:
    """Small helper around one Principled material."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.N = s.t.nodes; s.b = s.N['Principled BSDF']
    def n(s, kind, **k):
        o = s.N.new(kind)
        for a, b in k.items(): setattr(o, a, b)
        return o
    def l(s, a, b): s.t.links.new(a, b); return b
    def img(s, tex, sfx, vec, cs='Non-Color', box=False):
        i = s.n('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{ASSETS}/t/{tex}_{sfx}.jpg', check_existing=True); i.image.colorspace_settings.name = cs
        if box: i.projection = 'BOX'; i.projection_blend = .3
        s.l(vec, i.inputs[0]); return i.outputs[0]
    def coords(s, kind, scale):
        c = s.n('ShaderNodeTexCoord'); m = s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value = scale if isinstance(scale, tuple) else (scale,) * 3
        s.l(c.outputs[kind], m.inputs[0]); return m.outputs[0]
    def noise(s, vec, scale, detail=6, rough=.6):
        n = s.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        s.l(vec, n.inputs['Vector']); return n.outputs[0]
    def ramp(s, v, a, b, lo=0.0, hi=1.0):
        r = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, x in enumerate((v, a, b, lo, hi)):
            if isinstance(x, (int, float)): r.inputs[i].default_value = x
            else: s.l(x, r.inputs[i])
        return r.outputs[0]
    def math(s, op, a, b=0.0):
        m = s.n('ShaderNodeMath', operation=op)
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): m.inputs[i].default_value = x
            else: s.l(x, m.inputs[i])
        return m.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        m = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, (int, float)): m.inputs[i].default_value = x if i == 0 else (x, x, x, 1)
            elif isinstance(x, tuple): m.inputs[i].default_value = (*x, 1)
            else: s.l(x, m.inputs[i])
        return m.outputs[2]
    def grade(s, c, sat, val, hue=.5):
        h = s.n('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = hue; h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val
        s.l(c, h.inputs['Color']); return h.outputs[0]
    def bump(s, h, dist, strength=1.0, normal=None):
        b = s.n('ShaderNodeBump'); b.inputs['Distance'].default_value = dist
        if isinstance(strength, (int, float)): b.inputs['Strength'].default_value = strength
        else: s.l(strength, b.inputs['Strength'])
        s.l(h, b.inputs['Height'])
        if normal is not None: s.l(normal, b.inputs['Normal'])
        return b.outputs[0]
    def geo(s, what): return s.n('ShaderNodeNewGeometry').outputs[what]
    def sep(s, v): x = s.n('ShaderNodeSeparateXYZ'); s.l(v, x.inputs[0]); return x.outputs
    def set(s, **k):
        for a, v in k.items():
            i = s.b.inputs[a.replace('_', ' ')]
            if isinstance(v, (int, float)): i.default_value = v
            elif isinstance(v, tuple): i.default_value = (*v, 1)[:len(i.default_value)]
            else: s.l(v, i)
        return s.m
