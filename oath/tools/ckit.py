"""Character modelling kit: runs inside Blender's python module (bpy).
Coordinates: metres, +Y up, +Z front, +X = the character's left."""
import bpy, numpy as np, math, os, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Vec, Matrix as Mat, noise as mnoise
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
SRC = os.environ.get('OATH_SRC', '/tmp/claude-0/s/703836341892/scratchpad/src/')
TEX = SRC + 't/'
PARTS = []          # dict(o=object, w=weights spec, mid=detail material id)
rng = np.random.default_rng(7)
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ------------------------------------------------------------------ mesh basics
def link(o): bpy.context.scene.collection.objects.link(o); return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def obj(name, V, F, mat, smooth=True, angle=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, float).tolist(), [], [list(map(int, f)) for f in F]); me.update()
    o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if angle: act(o); bpy.ops.object.shade_smooth_by_angle(angle=angle)
    return o
def mod(o, t, **k):
    m = o.modifiers.new(t, t)
    for a, b in k.items(): setattr(m, a, b)
    act(o); bpy.ops.object.modifier_apply(modifier=m.name); return o
def verts(o):
    a = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setv(o, a): o.data.vertices.foreach_set('co', np.asarray(a).ravel()); o.data.update()
def vnorm(o):
    n = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', n); return n.reshape(-1, 3)
def inflate(o, d): setv(o, verts(o) + vnorm(o) * (d if np.isscalar(d) else np.asarray(d)[:, None])); return o
def join(os_, name=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
    if len(os_) > 1: bpy.ops.object.join()
    if name: os_[0].name = name
    return os_[0]
def xf(o, m): o.data.transform(m); o.data.update(); return o
def part(o, w, mid=0, name=None):
    if isinstance(o, list): o = join(o)
    if name: o.name = name
    PARTS.append(dict(o=o, w=w, mid=mid)); return o
def frame(pos, y, z=(0, 0, 1)):
    y = Vec(y).normalized(); z = Vec(z); x = y.cross(z)
    if x.length < 1e-4: x = y.cross(Vec((1, 0, 0)))
    x.normalize(); z = x.cross(y); m = Mat((x, y, z)).transposed().to_4x4(); m.translation = Vec(pos); return m
def noise3(p, s, seed=0):
    o = Vec((seed * 7.1, seed * 3.3, seed * 1.7)); return np.array([mnoise.noise(Vec(q) * s + o) for q in np.asarray(p, float)])
def spline(P, n=8, closed=False):
    P = [np.array(p, float) for p in P]
    P = [P[-1]] + P + [P[0], P[1]] if closed else [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    O = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = P[i - 1:i + 3]; O.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(O if closed else O + [P[-2]])
def bvh(os_):
    V = []; P = []
    for o in (os_ if isinstance(os_, (list, tuple)) else [os_]):
        k = len(V); V += [v.co.copy() for v in o.data.vertices]; P += [[i + k for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, P)
def lathe(prof, mat, seg=32, m=None, name='lathe', angle=.6):
    V = []; F = []
    for r, y in prof:
        for i in range(seg): a = 2 * math.pi * i / seg; V.append((r * math.cos(a), y, r * math.sin(a)))
    for j in range(len(prof) - 1):
        for i in range(seg): k = (i + 1) % seg; F.append((j * seg + i, (j + 1) * seg + i, (j + 1) * seg + k, j * seg + k))
    o = obj(name, V, F, mat); mod(o, 'WELD', merge_threshold=1e-5); act(o); bpy.ops.object.shade_smooth_by_angle(angle=angle)
    return xf(o, m) if m is not None else o
def tube(P, r, mat, seg=10, n=6, name='tube', closed=False):
    P = spline(P, n, closed) if n > 1 else np.array(P, float); R = r if callable(r) else (lambda t: r); V = []; F = []; up = None; L = len(P)
    for i, p in enumerate(P):
        t = norm(P[(i + 1) % L] - P[i - 1]) if closed else norm(P[min(i + 1, L - 1)] - P[max(i - 1, 0)])
        if up is None: up = np.cross(t, [0, 1, 0]) if abs(t[1]) < .9 else np.cross(t, [1, 0, 0])
        up = norm(up - t * np.dot(up, t)); s = np.cross(t, up); rr = R(i / max(L - 1, 1))
        for k in range(seg): a = 2 * math.pi * k / seg; V.append(p + rr * (math.cos(a) * up + math.sin(a) * s))
    for i in range(L if closed else L - 1):
        j = (i + 1) % L
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, j * seg + (k + 1) % seg, j * seg + k))
    if not closed: F.append(tuple(range(seg))[::-1]); F.append(tuple(range(len(V) - seg, len(V))))
    return obj(name, V, F, mat)
def box(s, mat, bev=.003, m=None, seg=2):
    x, y, z = [q / 2 for q in s]; V = [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    o = obj('box', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    mod(o, 'BEVEL', width=bev, segments=seg, limit_method='NONE'); act(o); bpy.ops.object.shade_smooth_by_angle(angle=.8)
    return xf(o, m) if m is not None else o
def grab(V, F, sel, mat, name):
    f = [a for a in F if sel(a)]; u = sorted({i for a in f for i in a}); r = {v: i for i, v in enumerate(u)}
    return obj(name, V[u], [[r[i] for i in a] for a in f], mat)

# ------------------------------------------------------------------ surfaces around a limb / torso / head
def ray_in(B, c, D, far):
    out = np.full(len(D), np.nan)
    for i, d in enumerate(D):
        cc = c[i] if np.ndim(c) == 2 else c
        h, _, _, dist = B.ray_cast(Vec(cc + d * far), Vec(-d), far)
        if h is not None: out[i] = far - dist
    return out
class Cyl:
    """radius field R(theta, t) around the axis a0->a1. theta 0 = front, +90 = character's left"""
    def __init__(s, a0, a1, B, front=(0, 0, 1), far=.42, nt=72, nh=40, lo=0., hi=1., sm=(1.2, 1.5), sx=1.):
        s.a0 = np.array(a0, float); s.a1 = np.array(a1, float); ax = s.a1 - s.a0; s.L = np.linalg.norm(ax); s.ax = ax / s.L
        f = np.array(front, float); s.f = norm(f - s.ax * f.dot(s.ax)); l = np.cross(s.f, s.ax); s.l = l if l[0] * sx > 0 or abs(l[0]) < 1e-6 else -l
        s.lo, s.hi, s.nt, s.nh = lo, hi, nt, nh; T = np.linspace(lo, hi, nh); R = np.zeros((nh, nt)); th = np.arange(nt) * 2 * np.pi / nt
        for j, t in enumerate(T): R[j] = ray_in(B, s.a0 + ax * t, np.cos(th)[:, None] * s.f + np.sin(th)[:, None] * s.l, far)
        for j in range(nh):
            b = np.isnan(R[j])
            if b.all(): R[j] = R[j - 1] if j else .1
            elif b.any(): R[j][b] = np.interp(th[b], np.concatenate([th[~b] - 2 * np.pi, th[~b], th[~b] + 2 * np.pi]), np.tile(R[j][~b], 3))
        s.R = gaussian_filter(R, sm, mode=('nearest', 'wrap')); s.pad()
    def pad(s): s.Rp = np.concatenate([s.R[:, -4:], s.R, s.R[:, :5]], 1)
    def r(s, th, t):
        if np.ndim(th) == 0: return s.r(np.array([th]), np.array([t]).ravel())[0]
        i = (np.mod(th, 2 * np.pi) / (2 * np.pi)) * s.nt + 4; j = (np.asarray(t) - s.lo) / (s.hi - s.lo) * (s.nh - 1)
        return map_coordinates(s.Rp, [np.broadcast_to(j, np.shape(i)), i], order=3, mode='nearest')
    def at(s, th, t, off=0.):
        th = np.asarray(th, float); t = np.broadcast_to(np.asarray(t, float), th.shape); r = s.r(th, t) + off
        return s.a0 + s.ax * (t * s.L)[..., None] + (np.cos(th) * r)[..., None] * s.f + (np.sin(th) * r)[..., None] * s.l
    def nor(s, th, t, off=0., e=.03):
        d1 = s.at(np.asarray(th) + e, t, off) - s.at(np.asarray(th) - e, t, off); d2 = s.at(th, np.asarray(t) + e, off) - s.at(th, np.asarray(t) - e, off)
        n = norm(np.cross(d1, d2)); c = s.a0 + s.ax * (np.broadcast_to(np.asarray(t, float), np.shape(th)) * s.L)[..., None]; q = s.at(th, t, off) - c
        return np.where((n * q).sum(-1, keepdims=True) < 0, -n, n)
def lines(n, e=(0, .018, .05)):
    """grid lines with extra resolution at both borders so rims and bevels are sharp"""
    m = np.linspace(e[-1], 1 - e[-1], n); return np.concatenate([e[:-1], m, 1 - np.array(e[:-1])[::-1]])
def plate(fn, mat, na=16, nb=8, thick=.0022, lip=.0026, lipw=.006, bev=.0011, jitter=0., wrapa=False, ea=None, eb=None, name='plate', crown=0.):
    """solid curved plate. fn(a,b)->points for a,b in 0..1. rolled rim + bevelled border + thickness"""
    A = np.linspace(0, 1, na, endpoint=False) if wrapa else lines(na, ea or (0, .012, .03, .055)); Bq = lines(nb, eb or (0, .02, .05, .1)); NA, NB = len(A), len(Bq)
    a, b = np.meshgrid(A, Bq); P = fn(a, b); da = np.roll(P, -1, 1) - np.roll(P, 1, 1) if wrapa else np.gradient(P, axis=1); db = np.gradient(P, axis=0)
    N = norm(np.cross(da, db)); c = P.mean((0, 1))
    if wrapa: s = np.sign((N * (P - P.mean(1, keepdims=True))).sum(-1).mean())
    else: s = np.sign((N * (P - getattr(plate, 'center', c - N.mean((0, 1)) * 0.2))).sum(-1).mean())
    N = N * (s or 1)
    la = np.concatenate([np.zeros((NB, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1); lb = np.concatenate([np.zeros((1, NA)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)], 0)
    d = np.minimum(lb, lb[-1:] - lb)
    if not wrapa: d = np.minimum(d, np.minimum(la, la[:, -1:] - la))
    h = lip * np.exp(-((d - lipw) / (lipw * .55)) ** 2) - bev * np.clip(1 - d / (bev * 2.2), 0, 1) ** 2 + crown * (1 - np.exp(-d / .012))
    O = P + N * h[..., None]; I = P - N * (thick - bev * np.clip(1 - d / (bev * 2), 0, 1))[..., None]
    if jitter: O += N * (noise3(O.reshape(-1, 3), 22, 3).reshape(NB, NA, 1) * jitter)
    V = np.concatenate([O.reshape(-1, 3), I.reshape(-1, 3)]); k = NA * NB; F = []; ra = NA if wrapa else NA - 1; ix = lambda j, i: j * NA + i % NA
    for j in range(NB - 1):
        for i in range(ra):
            q = (ix(j, i), ix(j, i + 1), ix(j + 1, i + 1), ix(j + 1, i)); q = q if s > 0 else q[::-1]; F.append(q); F.append(tuple(x + k for x in q[::-1]))
    def rim(e):
        for x, y in e: q = (x, x + k, y + k, y); F.append(q)
    for j, sg in ((0, 1), (NB - 1, -1)):
        E_ = [(ix(j, i), ix(j, i + 1)) for i in range(ra)]; rim(E_ if sg * s > 0 else [(y, x) for x, y in E_])
    if not wrapa:
        for i, sg in ((0, -1), (NA - 1, 1)):
            E_ = [(ix(j, i), ix(j + 1, i)) for j in range(NB - 1)]; rim(E_ if sg * s > 0 else [(y, x) for x, y in E_])
    o = obj(name, V, F, mat, angle=.75); bf = np.zeros(len(F), np.float32); bf[1:2 * (NB - 1) * ra:2] = 1; o.data.attributes.new('back', 'FLOAT', 'FACE').data.foreach_set('value', bf)
    plate.last = (O, N); return o
def rivets_at(pts, nrm, r, mat, seg=8):
    pr = [(0, r * .62), (r * .55, r * .5), (r * .92, r * .18), (r, -r * .5)]; o = []
    return [lathe(pr, mat, seg, frame(p, n)) for p, n in zip(pts, nrm)]
def surf_rivets(fn, ab, r, mat, lift=.0005):
    ab = np.array(ab, float); e = 1e-3; f = lambda a, b: fn(np.array(a), np.array(b))
    P = f(ab[:, 0], ab[:, 1]); da = f(ab[:, 0] + e, ab[:, 1]) - f(ab[:, 0] - e, ab[:, 1]); db = f(ab[:, 0], ab[:, 1] + e) - f(ab[:, 0], ab[:, 1] - e); N = norm(np.cross(da, db))
    c = getattr(plate, 'center', P.mean(0) - .2 * N.mean(0)); N = N * np.sign((N * (P - c)).sum(-1, keepdims=True)); return rivets_at(P + N * lift, N, r, mat)

# ------------------------------------------------------------------ straps, buckles, wrapped cloth
def strap(P, width, thick, mat, B, off=.0015, n=8, closed=False, name='strap', stitch=True, sm=4, reach=None):
    P = spline(P, n, closed); S = []; N = []
    for q in P:
        c, nn, _, _ = B.find_nearest(Vec(q)); d = q - np.array(c); nn = np.array(nn)
        if np.dot(d, nn) < 0 and np.linalg.norm(d) > .03: nn = -nn
        S.append(np.array(c)); N.append(nn)
    S = np.array(S); N = np.array(N); md = 'wrap' if closed else 'nearest'
    N = norm(gaussian_filter1d(N, 1.6, axis=0, mode=md)); S2 = gaussian_filter1d(S, sm * .5, axis=0, mode=md); lift = np.maximum(0, ((S - S2) * N).sum(1)); lift = gaussian_filter1d(lift, 1.5, mode=md); S = S2 + N * lift[:, None]
    L = len(S); T = norm(np.roll(S, -1, 0) - np.roll(S, 1, 0)) if closed else norm(np.gradient(S, axis=0)); X = norm(np.cross(T, N))
    w = width / 2; sec = [(-w, 0), (-w, .7), (-w + .0018, 1.), (-w * .72, 1.08), (0, 1.0), (w * .72, 1.08), (w - .0018, 1.), (w, .7), (w, 0)]; K = len(sec)
    V = np.concatenate([[S[i] + X[i] * u + N[i] * (off + h * thick) for u, h in sec] for i in range(L)]); F = []
    for i in range(L if closed else L - 1):
        j = (i + 1) % L
        for k in range(K): F.append((i * K + k, j * K + k, j * K + (k + 1) % K, i * K + (k + 1) % K))
    if not closed: F += [tuple(range(K)), tuple(range((L - 1) * K, L * K))[::-1]]
    o = obj(name, V, F, mat); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=.7)
    strap.last = (S + N * (off + thick), N, T, X); return o
def buckle(i, width, mat, matin=None):
    """open rectangular buckle with a tongue, sitting on the last strap at sample i"""
    S, N, T, X = strap.last; i = min(i, len(S) - 1); p, n, t, x = S[i], N[i], T[i], X[i]; w = width * .66; l = width * .5; r = width * .075
    f = lambda a, b, h=0.: p + x * a + t * b + n * (r * .6 + h)
    o = [tube([f(-w, -l), f(0, -l * 1.08), f(w, -l), f(w * 1.05, 0), f(w, l), f(0, l * 1.08), f(-w, l), f(-w * 1.05, 0)], r, mat, 8, 4, closed=True)]
    o.append(tube([f(0, -l, r * .5), f(0, 0, r * 1.7), f(0, l * 1.1, r * 1.1)], r * .7, mat, 6, 3)); return o
def cwrap(fn, mat, na, nb, H, wrapa=True, name='wrap', edge=.0016, thick=.0012):
    """soft cloth strip: fn(a,b)->(point, outward normal), H(a,b)->height of the folds. edges curl down onto what lies below"""
    A = np.linspace(0, 1, na, endpoint=not wrapa); Bq = np.linspace(0, 1, nb); a, b = np.meshgrid(A, Bq); P, N = fn(a, b); h = H(a, b)
    e = np.minimum(b, 1 - b); h = h * np.clip(e / .1, 0, 1) ** .5 + thick + edge * np.exp(-((e - .05) / .04) ** 2) - (e < 1e-6) * (thick * 2.2)
    V = (P + N * h[..., None]).reshape(-1, 3); F = []
    for j in range(nb - 1):
        for i in range(na if wrapa else na - 1): F.append((j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i))
    o = obj(name, V, F, mat); n = vnorm(o); 
    if (n * N.reshape(-1, 3)).sum() < 0: o.data.flip_normals()
    return o
def drape_ring(coll, c, r0, r1, H, mat, na, nb, sx=1.15, sz=1., lift=.004, front=0., top=2.0, sm=(1.5, 3), name='cowl', tilt=0., ragged=0.):
    """loose ring of cloth lying on the shoulders: follows whatever is below when looked at from above"""
    B = bvh(coll)
    def fn(a, b):
        A = a * 2 * np.pi; r = r0 + (r1 - r0) * b; r = r * (1 + front * np.clip(np.cos(A), 0, 1) ** 2); r = r * (1 + ragged * b * (np.sin(A * 3 + c[1] * 90) * .5 + np.sin(A * 7 + 2) * .3 + np.sin(A * 13 + 5) * .2)); x = c[0] + r * sx * np.sin(A); z = c[2] + r * sz * np.cos(A); y = np.zeros(a.shape)
        for i in np.ndindex(a.shape): h = B.ray_cast(Vec((x[i], top, z[i])), Vec((0, -1, 0)), 1.5)[0]; y[i] = h[1] if h is not None else np.nan
        y = np.where(np.isnan(y), np.nanmin(y), y); y = np.minimum(y, c[1] - (r - r0) * tilt); ys = gaussian_filter(y, sm, mode=('nearest', 'wrap')); y = np.maximum(ys, y - .004) + lift; P = np.stack([x, y, z], -1)
        da = np.roll(P, -1, 1) - np.roll(P, 1, 1); db = np.gradient(P, axis=0); N = norm(np.cross(da, db)); N = N * np.sign((N * np.array([0, 1., 0]) + .3 * N * norm(P - np.array(c)) ).sum(-1, keepdims=True)); N = norm(np.stack([gaussian_filter(N[..., k], (1, 2), mode=('nearest', 'wrap')) for k in range(3)], -1)); return P, N
    return cwrap(fn, mat, na, nb, H, name=name, edge=.004, thick=.003)
def pleats(seed, n=5, amp=.0035, drift=.10, freq=2, sharp=2.2):
    """folds running along a wrapped strip: crests wander, merge and fade"""
    r = np.random.default_rng(seed); c = (np.arange(n) + .5) / n + r.uniform(-.06, .06, n); ph = r.uniform(0, 6.28, (n, 4)); am = r.uniform(.5, 1.15, n)
    def H(a, b):
        h = 0; A = a * 2 * np.pi
        for k in range(n):
            ck = c[k] + drift * (np.sin(A * freq + ph[k, 0]) * .6 + np.sin(A * (freq + 1) + ph[k, 1]) * .4); m = am[k] * (.62 + .38 * np.sin(A * (freq - 1 or 1) + ph[k, 2])); x = (b - ck) * n
            x = np.where(x > 0, x * 1.9, x * .85); h = np.maximum(h, amp * m * np.exp(-np.abs(x) ** 1.35 * sharp))
        return h + amp * .12 * np.sin(A * 9 + b * 22 + ph[0, 3])
    return H
def cloth(o, col, pins, shrink=-.12, frames=28, sub=1, smooth=2, quality=6, stiff=8, bend=.3, grav=.6, selfc=False, mass=.35, fr=20, damp=3):
    if sub: mod(o, 'SUBSURF', levels=sub)
    import hashlib, inspect, tempfile
    key = hashlib.md5(verts(o).round(5).tobytes() + b''.join(verts(c).round(4).tobytes() for c in col) + repr((shrink, frames, smooth, quality, stiff, bend, grav, selfc, mass, fr, damp, inspect.getsource(pins), pins.__closure__ and [str(c.cell_contents)[:40] for c in pins.__closure__])).encode()).hexdigest()[:16]; cf = os.path.join(tempfile.gettempdir(), 'oath_cloth_' + key + '.npy')
    if os.path.exists(cf): setv(o, np.load(cf)); return o
    g = o.vertex_groups.new(name='pin'); P = verts(o)
    for i, p in enumerate(P):
        w = pins(p)
        if w > 0: g.add([i], w, 'REPLACE')
    for c in col:
        if 'COLLISION' not in [m.type for m in c.modifiers]: c.modifiers.new('col', 'COLLISION'); c.collision.thickness_outer = .004; c.collision.cloth_friction = fr
    s = bpy.context.scene; s.gravity = (0, -9.8 * grav, 0); s.frame_start = 1; s.frame_end = frames
    m = o.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = quality; c.mass = mass; c.tension_stiffness = c.compression_stiffness = stiff; c.shear_stiffness = stiff * .6; c.bending_stiffness = bend; c.shrink_min = shrink; c.vertex_group_mass = 'pin'; c.air_damping = damp
    m.collision_settings.distance_min = .004; m.collision_settings.use_self_collision = selfc; m.collision_settings.self_distance_min = .006; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): s.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); mt = list(o.data.materials); o.modifiers.clear(); o.data = me
    s.frame_set(1); P2 = verts(o); d = np.linalg.norm(P2 - P, axis=1); print('cloth', o.name, len(P), 'move', d.mean().round(4), d.max().round(3), 'bad', (~np.isfinite(P2)).sum(), flush=True)
    if smooth: mod(o, 'SMOOTH', iterations=smooth, factor=.4)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); np.save(cf, verts(o)); return o

# ------------------------------------------------------------------ bake materials (dirty by construction)
def mat(name, col, rough=(.5, .7), metal=0., col2=None, n_scale=9, edge=None, edge_rough=None, edge_w=.0028, edge_amt=1., dirt=(.23, .13, .07), dirt_amt=.75, cav_d=.02, bump=.0008, bump_s=22, stretch=(1, 1, 1), vary=.12, tex=None, tscale=3., tbump=0., scratch=0., crease=0., hem=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    def nd(t, **k):
        n = N.new('ShaderNode' + t)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def math_(op, a, b=0., c=None, clamp=False):
        n = nd('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, b, mode='MIX'):
        n = nd('Mix', data_type='RGBA', blend_type=mode)
        for s, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): n.inputs[s].default_value = v if s == 0 else (v, v, v, 1)
            elif isinstance(v, tuple): n.inputs[s].default_value = (*v, 1)[:4]
            else: L.new(v, n.inputs[s])
        return n.outputs[2]
    def step(x, a, b):
        n = nd('MapRange', interpolation_type='SMOOTHSTEP'); L.new(x, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    g = nd('NewGeometry'); rnd = g.outputs['Random Per Island']; tc = nd('TexCoord').outputs['Object']; mp = nd('Mapping'); L.new(tc, mp.inputs[0]); mp.inputs['Scale'].default_value = stretch
    cx = nd('CombineXYZ'); L.new(math_('MULTIPLY', rnd, 13.7), cx.inputs[0]); L.new(math_('MULTIPLY', rnd, 5.1), cx.inputs[1]); L.new(cx.outputs[0], mp.inputs['Location']); co = mp.outputs[0]
    def noise(s, det=6, r=.6, v=co): n = nd('TexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = r; L.new(v, n.inputs['Vector']); return n.outputs[0]
    n1 = noise(n_scale); n2 = noise(n_scale * 4.3); c = mix(step(n1, .38, .64), tuple(col), tuple(col2 or [q * .6 for q in col]))
    if tex:
        i = nd('TexImage', projection='BOX', projection_blend=.3); i.image = bpy.data.images.load(TEX + tex + '_d.jpg', check_existing=True); i.image.colorspace_settings.name = 'sRGB'
        m2 = nd('Mapping'); m2.inputs['Scale'].default_value = (tscale,) * 3; L.new(co, m2.inputs[0]); L.new(m2.outputs[0], i.inputs[0]); bw = nd('RGBToBW'); L.new(i.outputs[0], bw.inputs[0])
        a = np.zeros(i.image.size[0] * i.image.size[1] * 4, np.float32); i.image.pixels.foreach_get(a); q = a.reshape(-1, 4)[::97, :3]; q = np.where(q < .04, q / 12.92, ((q + .055) / 1.055) ** 2.4); mean = float((q @ [.21, .72, .07]).mean())
        tv = math_('DIVIDE', bw.outputs[0], mean); c = mix(1., c, mix(.85, 1., _c3(nd, L, tv)), 'MULTIPLY')
    c = mix(1., c, _c3(nd, L, math_('MULTIPLY_ADD', rnd, 2 * vary, 1 - vary)), 'MULTIPLY')
    ro = math_('MULTIPLY_ADD', step(n2, .3, .7), rough[1] - rough[0], rough[0]); me = metal
    ao = nd('AmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = cav_d; cav = math_('SUBTRACT', 1., ao.outputs['AO'])
    ai = nd('AmbientOcclusion', samples=8, inside=True); ai.inputs['Distance'].default_value = edge_w; ed = math_('SUBTRACT', 1., ai.outputs['AO'])
    df = math_('MULTIPLY', step(math_('ADD', cav, math_('MULTIPLY', math_('SUBTRACT', n2, .5), .5)), .30, .72), dirt_amt)
    ef = None
    if edge:
        ef = math_('MULTIPLY', step(math_('ADD', ed, math_('MULTIPLY', math_('SUBTRACT', n2, .5), 1.1)), .52, .74), edge_amt); c = mix(ef, c, tuple(edge))
        if edge_rough is not None: ro = _m1(nd, L, ef, ro, edge_rough)
    if scratch:
        ms = nd('Mapping'); ms.inputs['Scale'].default_value = (60, 420, 60); ms.inputs['Rotation'].default_value = (.5, .2, .9); L.new(co, ms.inputs[0]); sc = step(noise(1., 2, .5, ms.outputs[0]), .66, .72); sc = math_('MULTIPLY', math_('MULTIPLY', sc, step(n1, .45, .6)), scratch); c = mix(sc, c, tuple(edge or (.6, .6, .6))); ro = _m1(nd, L, sc, ro, .3)
    c = mix(df, c, tuple(dirt)); ro = _m1(nd, L, df, ro, .92)
    if metal: me = math_('MULTIPLY', metal, math_('SUBTRACT', 1., math_('MULTIPLY', df, .85)))
    if hem:   # dust climbs from the ground
        sx = nd('SeparateXYZ'); L.new(tc, sx.inputs[0]); hf = math_('MULTIPLY', step(math_('ADD', math_('MULTIPLY', sx.outputs[1], -1.), math_('MULTIPLY', n1, .5)), -.55, .22), hem); c = mix(hf, c, (.42, .25, .14))
    bp = nd('Bump'); bp.inputs['Strength'].default_value = 1.; bp.inputs['Distance'].default_value = 1.; h = math_('MULTIPLY', noise(bump_s, 4, .5), bump)
    if tex and tbump: h = math_('ADD', h, math_('MULTIPLY', tv, tbump))
    if crease:
        mc = nd('Mapping'); mc.inputs['Scale'].default_value = (30, 11, 30); L.new(tc, mc.inputs[0]); w = noise(1., 3, .55, mc.outputs[0]); h = math_('ADD', h, math_('MULTIPLY', math_('ABSOLUTE', math_('SUBTRACT', w, .5)), -crease))
    L.new(h, bp.inputs['Height'])
    out = nd('OutputMaterial'); bs = nd('BsdfPrincipled'); em = nd('Emission'); em2 = nd('Emission'); L.new(bp.outputs[0], bs.inputs['Normal']); L.new(c, bs.inputs['Base Color']); L.new(ro, bs.inputs['Roughness'])
    cb = nd('CombineColor'); L.new(ro, cb.inputs[1])
    if isinstance(me, (int, float)): bs.inputs['Metallic'].default_value = me; cb.inputs[2].default_value = me
    else: L.new(me, bs.inputs['Metallic']); L.new(me, cb.inputs[2])
    L.new(c, em.inputs[0]); L.new(cb.outputs[0], em2.inputs[0]); L.new(bs.outputs[0], out.inputs[0]); m['io'] = [bs.name, em.name, em2.name, out.name]; return m
def _c3(nd, L, v): n = nd('CombineColor'); [L.new(v, n.inputs[i]) for i in range(3)]; return n.outputs[0]
def _m1(nd, L, f, a, b):
    n = nd('Mix', data_type='FLOAT')
    for s, v in ((0, f), (2, a), (3, b)):
        if isinstance(v, (int, float)): n.inputs[s].default_value = v
        else: L.new(v, n.inputs[s])
    return n.outputs[0]
def mode(k):
    for m in bpy.data.materials:
        if 'io' in m: io = m['io']; m.node_tree.links.new(m.node_tree.nodes[io[k]].outputs[0], m.node_tree.nodes[io[3]].inputs[0])

# ------------------------------------------------------------------ preview render (sun + sky, matches arena 1)
def studio(target, dist, out, az=28, el=6, res=(520, 860), samples=24, fov=34):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True
    if not s.world: s.world = bpy.data.worlds.new('w')
    if 'sun' not in bpy.data.objects:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5; l.angle = .01; l.color = (1, .85, .66); o = link(bpy.data.objects.new('sun', l)); o.matrix_world = frame((0, 0, 0), (0, 1, 0)) @ Mat.Identity(4)
        d = Vec((.75, .68, -.35)).normalized(); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        w = s.world; w.use_nodes = True; n = w.node_tree.nodes; bg = n['Background'] if 'Background' in n else n.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.62, .55, .5, 1); bg.inputs[1].default_value = .75
        gm = bpy.data.materials.new('gnd'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .27, .14, 1); obj('ground', [(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)], [(0, 3, 2, 1)], gm)
        s.view_settings.view_transform = 'AgX'
    cam = bpy.data.objects.get('cam') or link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); cam.data.angle = math.radians(fov); a, e = math.radians(az), math.radians(el)
    p = Vec(target) + Vec((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))) * dist; z = (p - Vec(target)).normalized(); x = Vec((0, 1, 0)).cross(z).normalized(); y = z.cross(x); m = Mat((x, y, z)).transposed().to_4x4(); m.translation = p; cam.matrix_world = m
    s.camera = cam; s.render.resolution_x, s.render.resolution_y = res; s.render.filepath = os.path.abspath(out); s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
