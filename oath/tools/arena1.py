"""Arena 1, the Red Wadi: terrain, gorge walls, scanned rock, ruined tower, cart wheels, acacia, plus a ray-traced
bake (Embree) of sky light, one full bounce of coloured sunlight and long-range sun shadow. Output: arena1.bin/.json"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np, math, json, gzip, time, cv2
from mathutils import Matrix as Mat, Vector as Vec
from scipy.ndimage import gaussian_filter, map_coordinates
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
SRC = os.environ.get('OATH_SRC', '/tmp/claude-0/s/703836341892/scratchpad/src/'); OUT = os.environ.get('OUT', './'); T0 = time.time()
rng = np.random.default_rng(11); log = lambda *a: print(*a, round(time.time() - T0, 1), flush=True)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
# ------------------------------------------------------------------ gradient noise
PT = rng.permutation(256); PT = np.concatenate([PT, PT]); GR = nrm(rng.normal(size=(256, 3)))
def noise(p):
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; u = f * f * f * (f * (f * 6 - 15) + 10); i &= 255; r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = PT[PT[PT[(i[..., 0] + dx) & 255] + ((i[..., 1] + dy) & 255)] + ((i[..., 2] + dz) & 255)]; g = GR[h]; d = f - np.array([dx, dy, dz])
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2]); r = r + w * (g * d).sum(-1)
    return r * 1.7
def fbm(p, o=4, g=.5): a = 1; s = 0; p = np.asarray(p, float); return sum((g ** k) * noise(p * 2.03 ** k + 17.3 * k) for k in range(o))
v3 = lambda x, y, z: np.stack(np.broadcast_arrays(*map(lambda q: np.asarray(q, float), (x, y, z))), -1)
# ------------------------------------------------------------------ light set-up shared with the runtime
EL, AZ = math.radians(40), math.radians(38); SUN = np.array([-math.cos(EL) * math.sin(AZ), math.sin(EL), -math.cos(EL) * math.cos(AZ)]); SUNC = np.array([1.0, .735, .455]) * 5.2; SKYS = .40
hdr = cv2.imread(SRC + 'h/harties_cliff_view_4k.hdr', -1)[..., ::-1].astype(np.float32); hdr = cv2.resize(hdr, (1024, 512), interpolation=cv2.INTER_AREA)
# our sky: upper hemisphere of the photograph, sun removed, hills replaced by the clean band above them, sun moved to our azimuth / elevation
SW, SH = 512, 128; el = (np.arange(SH) + .5) / SH * np.pi / 2; az = (np.arange(SW) + .5) / SW * 2 * np.pi       # az: 0 = -Z, growing towards +X
saz = 216.2 / 360 * 2 * np.pi; sel = math.radians(43.4); E, A = np.meshgrid(el, az, indexing='ij'); es = E * sel / EL; es = np.where(es > np.pi / 2, np.pi / 2, es); es = np.maximum(es, math.radians(5.) + .35 * es)
asrc = saz + (A - (-AZ)); sm = np.stack([map_coordinates(np.pad(gaussian_filter(np.minimum(hdr[..., k], 14), (1, 1)), ((0, 0), (8, 8)), mode='wrap'), [(np.pi / 2 - es) / np.pi * 512 - .5, np.mod(asrc, 2 * np.pi) / (2 * np.pi) * 1024 - .5 + 8], order=1) for k in range(3)], -1)
hill = ss(math.radians(16), math.radians(5), E)[..., None]; ring = sm[(np.abs(el - math.radians(15))).argmin()]; ring = np.stack([gaussian_filter(ring[:, k], 26, mode='wrap') for k in range(3)], -1); sm = sm * (1 - hill) + ring[None] * hill * 1.12
sm *= np.array([1.0, .92, .84]) * SKYS; L_ = sm @ [.21, .72, .07]; warm = np.exp(-E / .16)[..., None]; sm = sm * (1 - .65 * warm) + .65 * warm * (np.array([1.0, .80, .60]) * L_[..., None] * 1.25)          # desert haze on the horizon
def sky(D):
    e = np.arcsin(np.clip(D[:, 1], 0, 1)); a = np.mod(np.arctan2(D[:, 0], -D[:, 2]), 2 * np.pi); return sm[np.minimum((e / (np.pi / 2) * SH).astype(int), SH - 1), np.minimum((a / (2 * np.pi) * SW).astype(int), SW - 1)]
# ------------------------------------------------------------------ terrain
def catmull(P, n): 
    P = np.array(P, float); P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); o = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + [P[-2:-1]])
RW = [(22, 46, 24), (21, 28, 27), (19, 13, 26), (18.5, 1, 24), (20.5, -11, 28), (18, -23, 25), (21, -36, 30), (15, -52, 26), (17, -72, 32), (13, -95, 30)]
LW = [(-16, 50, 22), (-24, 32, 25), (-25.5, 16, 22), (-23, 2, 19), (-24, -10, 13), (-21, -21, 11), (-18.5, -31, 13), (-13, -42, 21), (-14.5, -58, 27), (-6, -76, 24), (-9, -98, 28)]
rc, lc = catmull(RW, 24), catmull(LW, 24)
from scipy.spatial import cKDTree
kr, kl = cKDTree(rc[:, :2]), cKDTree(lc[:, :2])
def height(x, z):
    q = np.stack([x.ravel(), z.ravel()], -1); dr = kr.query(q)[0].reshape(x.shape); dl = kl.query(q)[0].reshape(x.shape); d = np.minimum(dr, dl); r = np.hypot(x, z)
    xr = rc[kr.query(q)[1], 0].reshape(x.shape); xl = lc[kl.query(q)[1], 0].reshape(x.shape); out = (x > xr) | (x < xl); d = np.where(out, -d, d)
    ramp = 2.5 * np.exp(-np.maximum(d, -3) / 3.6) * (1 + .5 * noise(v3(x * .07, 1.3, z * .07))); dune = .55 * noise(v3(x * .055, .2, z * .09)) + .20 * noise(v3(x * .16, 4.2, z * .22)); fl = ss(5.5, 13, r); far = ss(18, 90, -z) * 2.0
    lump = .045 * noise(v3(x * .55, 7.7, z * .55)) + .018 * noise(v3(x * 1.4, 2.7, z * 1.4)); return ramp * ss(5, 14, r) + dune * (.10 + .90 * fl) + lump * (1 + 1.2 * fl) + far
NG = 241; g = np.linspace(-1, 1, NG); w1 = lambda s: np.sign(s) * (9.0 * np.abs(s) + 62 * np.abs(s) ** 3.6); gx = w1(g); gz = w1(g) - 6 * 0; X, Z = np.meshgrid(gx, gz); Y = height(X, Z); Y0 = height(np.zeros((1, 1)), np.zeros((1, 1)))[0, 0]
hat = lambda x, z: height(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))) - Y0; Y -= Y0
gi = np.arange(NG * NG).reshape(NG, NG); q = np.stack([gi[:-1, :-1], gi[1:, :-1], gi[1:, 1:], gi[:-1, 1:]], -1).reshape(-1, 4); GT = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
MESH = []          # dict(name,mat,P,N,T,UV?,C(albedo tint),bakeA(mean albedo))
def vnormals(P, T): n = np.zeros_like(P); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); [np.add.at(n, T[:, i], f) for i in range(3)]; return nrm(n)
def add(name, mat, P, T, C, UV=None, N=None, far=False): MESH.append(dict(name=name, mat=mat, P=np.asarray(P, float), T=np.asarray(T, int), N=vnormals(P, T) if N is None else N, C=np.broadcast_to(np.asarray(C, float), (len(P), 3)).copy(), UV=UV, far=far))
SANDC = np.array([.56, .285, .135]); add('ground', 'ground', v3(X, Y, Z).reshape(-1, 3), GT, SANDC)
# ------------------------------------------------------------------ gorge walls
def cells(s, sp, seed):           # irregular buttresses along the wall: returns 0 at cracks .. 1 at the crest
    r = np.random.default_rng(seed); c = np.cumsum(r.uniform(.55, 1.5, 200) * sp) - sp * 3; j = np.searchsorted(c, s); a, b = c[j - 1], c[np.minimum(j, 199)]; t = (s - a) / (b - a); return 1 - (2 * t - 1) ** 2, j
def wall(curve, sgn, seed, name):
    P2 = curve[:, :2]; H = curve[:, 2]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P2, axis=0), axis=1))]); near = np.hypot(P2[:, 0], P2[:, 1]); dens = np.interp(near, [18, 30, 60, 110], [.30, .42, .95, 1.8]); s = [0.]
    while s[-1] < L[-1]: s.append(s[-1] + np.interp(s[-1], L, dens))
    s = np.array(s); x = np.interp(s, L, P2[:, 0]); z = np.interp(s, L, P2[:, 1]); h = np.interp(s, L, H); sx = gaussian_filter(x, 10); sz = gaussian_filter(z, 10); tx, tz = np.gradient(sx), np.gradient(sz); n = nrm(np.stack([-tz, tx], -1)); mid = -np.sign((n * np.stack([x, z], -1)).sum(-1)); n = n * np.where(np.abs(z) < 40, mid, sgn)[:, None]
    nv = 64; v = np.linspace(0, 1, nv) ** 1.18; h = h * (1 + .20 * noise(v3(s * .06, seed, .3)) + .10 * noise(v3(s * .22, seed, 3.3))); y = -1.5 + v[:, None] * (h[None] + 1.5); S = np.broadcast_to(s, y.shape); X0 = np.broadcast_to(x, y.shape); Z0 = np.broadcast_to(z, y.shape); wp = 1.5 * fbm(v3(S * .10, y * .10, seed), 3) + .35 * noise(v3(S * .5, y * .4, seed + 9))
    b1, id1 = cells(S + wp * 1.3 + .10 * y, 9.0, seed); b2, id2 = cells(S + wp + 40, 3.1, seed + 1); b3, _ = cells(S + wp * .7 + 80, 1.15, seed + 2); jag = np.random.default_rng(seed + 5).uniform(-1, 1, 400)
    yy = y + 1.3 * noise(v3(S * .045, .5, seed)) + .05 * S * .3 + .25 * noise(v3(S * .3, y * .3, 1.)); st = noise(v3(seed + .5, yy * .55, .3)) + .7 * noise(v3(seed + 4.5, yy * 1.5, .7)) + .35 * noise(v3(seed + 7.5, yy * 4.1, .2)); hard = ss(-.25, .25, st + .18 * noise(v3(S * .25, y * .25, 5)))
    top = ss(.80, 1., v)[:, None]; mask = (1 - top); d = 2.5 * np.sqrt(np.clip(b1, 0, 1)) * mask + .95 * np.sqrt(np.clip(b2, 0, 1)) + .22 * np.sqrt(np.clip(b3, 0, 1)) + .8 * jag[id1 % 400] + .28 * jag[(id2 * 7) % 400] + .62 * hard * (.45 + .55 * mask) + .55 * fbm(v3(X0 * .35 + n[:, 0] * 0, y * .30, Z0 * .35), 4) + .10 * fbm(v3(X0 * 1.5, y * 2.4, Z0 * 1.5), 3)
    d -= .095 * y + 7.5 * top ** 2.2 + .7 * np.exp(-((y - .8) / 1.0) ** 2) * ss(-.2, .3, noise(v3(S * .2, 3, seed))); tb = np.clip(noise(v3(S * .45, y * .55, seed + 2.)) - .32, 0, 1); d -= 1.5 * tb * ss(.35, .6, v)[:, None]                 # weathered hollows high up
    P = np.stack([X0 + n[None, :, 0] * d, y + .4 * top * noise(v3(S * .4, 2, 2)), Z0 + n[None, :, 1] * d], -1); ns = len(s); gi = np.arange(nv * ns).reshape(nv, ns); q = np.stack([gi[:-1, :-1], gi[:-1, 1:], gi[1:, 1:], gi[1:, :-1]], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); P = P.reshape(-1, 3); N = vnormals(P, T)
    fl = (N.reshape(nv, ns, 3)[nv // 3][:, [0, 2]] * n).sum(-1).mean() < 0
    if fl: T = T[:, ::-1]; N = -N
    pal = np.array([[.36, .150, .070], [.47, .215, .100], [.56, .290, .145], [.61, .375, .215], [.42, .185, .090]]); k = np.clip((noise(v3(seed, yy * .32, 8.)) * 1.3 + .5 * noise(v3(seed, yy * 1.3, 2.)) + .5) * 4, 0, 3.999).ravel(); i0 = k.astype(int); C = pal[i0] * (1 - (k - i0))[:, None] + pal[i0 + 1] * (k - i0)[:, None]
    var = ss(.02, .42, noise(v3(S * .55 + wp * .3, y * .055, seed + 3)) + .35 * noise(v3(S * 1.9, y * .10, seed + 6))).ravel() * ss(.15, .4, np.broadcast_to(v[:, None], y.shape).ravel()); C = C * (1 - .55 * var[:, None] * np.array([.80, .95, 1.])); C *= (1 + .16 * fbm(P * .8, 3))[:, None]
    dust = (ss(.42, .75, N[:, 1]) * .85)[:, None]; C = C * (1 - dust) + SANDC * .95 * dust; add(name, 'rock', P, T, C, N=N, far=True); log(name, len(P), 'verts')
wall(rc, -1, 3, 'wallR'); wall(lc, 1, 8, 'wallL')
# distant mesas closing the view
for i, (cx, cz, r, h) in enumerate(((-34, -165, 26, 38), (22, -190, 30, 52), (70, -150, 34, 44), (-80, -120, 30, 34), (5, -260, 60, 40), (-10, 130, 40, 40), (48, 110, 34, 46))):
    a = np.linspace(0, 2 * np.pi, 120, endpoint=False); v = np.linspace(0, 1, 34); A_, V_ = np.meshgrid(a, v); f = v3(np.cos(A_) * 2.4 + i * 7, V_ * .6, np.sin(A_) * 2.4); prf = np.interp(V_, [0, .30, .36, .93, 1.], [1.5, 1.12, .98, .90, .0]); R = r * prf * (1 + .22 * fbm(f, 3) + .10 * np.abs(noise(f * 3.1)) * (V_ > .3)) + .6 * noise(v3(i, V_ * h * .5, 0))
    P = v3(cx + R * np.cos(A_), V_ * h * (1 + .12 * noise(f * .8)) - 1, cz + R * np.sin(A_)); gi = np.arange(34 * 120).reshape(34, 120); q = np.stack([gi[:-1], np.roll(gi, -1, 1)[:-1], np.roll(gi, -1, 1)[1:], gi[1:]], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]); C = np.array([.50, .245, .125]) * (1 + .25 * noise(v3(i, V_ * h * .35, 1)).reshape(-1, 1)); add('mesa%d' % i, 'rock', P.reshape(-1, 3), T, C, far=True)
# ------------------------------------------------------------------ helpers for Blender meshes
def grabmesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.vertices); P = np.zeros(n * 3); me.vertices.foreach_get('co', P); T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); TL = np.zeros(len(T), int); me.loop_triangles.foreach_get('loops', TL)
    uv = np.zeros(len(me.loops) * 2); 
    if me.uv_layers: me.uv_layers[0].uv.foreach_get('vector', uv)
    no = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', no); P = P.reshape(-1, 3); uv = uv.reshape(-1, 2)[TL]; no = no.reshape(-1, 3)[TL]
    k, f, inv = np.unique(np.concatenate([T[:, None], np.round(uv * 4096), np.round(no * 30)], 1), axis=0, return_index=True, return_inverse=True); return P[T[f]], inv.ravel().reshape(-1, 3), no[f], uv[f]
SC = {}
def scan(m, tris):
    if m in SC: return SC[m]
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{SRC}m/{m}/{m}.gltf'); new = [o for o in bpy.data.objects if o not in b and o.type == 'MESH']; out = []
    for o in new:
        n = sum(len(p.vertices) - 2 for p in o.data.polygons); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris / n); P, T, N, UV = grabmesh(o); W = np.array(o.matrix_world); P = P @ W[:3, :3].T; N = nrm(N @ W[:3, :3].T); M = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); P = P @ M.T; N = N @ M.T; ctr = (P.max(0) + P.min(0)) / 2; P = P - np.array([ctr[0], P[:, 1].min(), ctr[2]]); out.append((P, T, N, UV, o.name))
    for o in new: bpy.data.objects.remove(o)
    SC[m] = out; log('scan', m, [len(x[1]) for x in out]); return out
R3 = lambda y, x=0., z=0.: np.array(Mat.Rotation(y, 3, 'Y') @ Mat.Rotation(x, 3, 'X') @ Mat.Rotation(z, 3, 'Z'))
def put(m, tris, pos, s=1., ry=0., rx=0., rz=0., sink=0., tint=(1, 1, 1), var=0, mat=None):
    P, T, N, UV, _ = scan(m, tris)[var]; s = np.array(s, float) * np.ones(3); R = R3(ry, rx, rz); p = (P * s) @ R.T; n = nrm((N / s) @ R.T); x, z = pos; p = p + np.array([x, float(hat(x, z)[0]) - sink, z]); add(m, mat or 'scan_' + m, p, T, tint, UV=UV, N=n)
# scanned cliff faces and boulders dressed against the gorge
RT = (1.0, .80, .66)
put('rock_face_01', 9000, (17.2, -5.0), 1.5, -1.45, sink=.8, tint=RT); put('rock_face_02', 9000, (18.0, 7.0), 1.8, -1.62, sink=.9, tint=RT); put('rock_face_01', 9000, (-21.0, -4), 1.7, 1.5, sink=1., tint=RT); put('rock_face_02', 9000, (-19.0, -14.5), 1.6, 1.15, sink=.9, tint=RT); put('rock_face_01', 9000, (15.6, -26), 1.9, -1.2, sink=1.1, tint=RT); put('rock_face_02', 9000, (-14.2, -34), 2.0, .8, sink=1.1, tint=RT)
B = 'namaqualand_boulder_'
for m, x, z, s, ry, sk, rx in ((B + '03', -9.6, -9.0, 1.9, .4, .35, .1), (B + '04', -12.2, -7.2, 2.6, 2.1, .5, 0), (B + '02', 10.6, -9.6, 1.7, 2.8, .25, 0), (B + '04', 12.6, -4.4, 2.2, 1.2, .4, .15), (B + '06', 11.4, 4.2, 1.7, .5, .3, 0), (B + '03', 9.6, 9.4, 1.6, 3.6, .3, -.1), (B + '02', -11.4, 7.6, 1.8, .9, .25, 0), (B + '06', -9.9, 10.8, 1.5, 4.0, .25, .2), (B + '05', -7.9, -6.4, 1.1, 1.2, .16, 0), (B + '05', 8.3, -7.2, 1.0, 4.1, .16, 0), (B + '06', 5.4, -17.5, 2.1, 2.2, .4, 0), (B + '04', -15.5, -26.0, 3.2, 5.2, .7, .1), (B + '03', 2.4, -30, 3.2, 1.0, .7, 0), (B + '02', 1.6, 13.6, 1.9, 1.4, .3, 0), (B + '05', 7.6, 5.9, .9, 2.4, .14, 0), (B + '05', -8.6, 2.9, .8, 5.6, .12, 0)):
    put(m, 6000 if m[-1] != '5' else 2600, (x, z), s, ry, rx, sink=sk, tint=(1.0, .82, .70))
put('dead_tree_trunk', 2500, (7.4, 1.6), 1.0, 2.0, sink=.10, tint=(1.05, .92, .80)); put('dry_branches_medium_01', 900, (-6.9, -4.2), 1.1, .6, sink=.03, tint=(1, .9, .8), var=0); put('dry_branches_medium_01', 700, (6.6, -8.4), 1.0, 3.6, sink=.03, tint=(1, .9, .8), var=1)
# ------------------------------------------------------------------ masonry: every block separate, chipped and displaced
def block(sz, M, seed, n=3):
    """rounded, chipped cuboid from a subdivided cube"""
    r = np.random.default_rng(seed); k = np.linspace(-1, 1, n + 2); F = []; V = []; m = len(k)
    for ax in range(3):
        for sg in (-1, 1):
            a, b = np.meshgrid(k, k); p = np.zeros((m, m, 3)); p[..., ax] = sg; p[..., (ax + 1) % 3] = a; p[..., (ax + 2) % 3] = b; o = len(V) * m * m; V.append(p.reshape(-1, 3)); g_ = np.arange(m * m).reshape(m, m) + o; q = np.stack([g_[:-1, :-1], g_[:-1, 1:], g_[1:, 1:], g_[1:, :-1]], -1).reshape(-1, 4); q = q if sg > 0 else q[:, ::-1]; F.append(q)
    V = np.concatenate(V); V, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); F = inv.ravel()[np.concatenate(F)]; h = np.array(sz) / 2; e = .10 * h.min() / h; q = np.clip(V, -1 + e, 1 - e); d = nrm(V - q + 1e-9) * (np.abs(V - q).max(-1, keepdims=True) > 1e-6); P = q * h + d * .10 * h.min()
    c = r.choice([-1, 1], 3); chip = np.exp(-((V - c) ** 2).sum(-1) / r.uniform(.15, .6)) * r.uniform(0, .5); P -= (c * h * .5) * chip[:, None]; P += .035 * h.min() * noise(P * 9 + seed)[:, None] * nrm(P) * 2; P = np.c_[P, np.ones(len(P))] @ np.array(M).T; return P[:, :3], np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
def bricks(L, name, base=(.52, .30, .165)):
    Ps = []; Ts = []; Cs = []; k = 0
    for i, (sz, M) in enumerate(L): P, T = block(sz, M, 100 + i); Ps.append(P); Ts.append(T + k); k += len(P); Cs.append(np.tile(np.array(base) * rng.uniform(.72, 1.18) * rng.uniform(.94, 1.06, 3), (len(P), 1)))
    P = np.concatenate(Ps); T = np.concatenate(Ts); N = vnormals(P, T); C = np.concatenate(Cs); d = (ss(.5, .85, N[:, 1]) * .8)[:, None]; add(name, 'rock', P, T, C * (1 - d) + SANDC * d, N=N); log(name, len(P))
L = []; tx, tz = -9.4, -15.6; ty = float(hat(tx, tz)[0]) - .5; Rt = 2.5
for c in range(23):                 # standing stump of the tower with a jagged broken rim
    for k in range(17):
        a = (k + .5 * (c % 2)) * 2 * np.pi / 17; lim = 13.5 + 8.0 * math.cos(a + 1.9) + 2.6 * noise(np.array([[a * 1.3, 1, 1]]))[0] + 1.2 * noise(np.array([[a * 4., 2, 1]]))[0]
        if c > lim or (c in (9, 10, 11) and k % 6 == 1) or (c < 4 and abs(((a - .9 + np.pi) % (2 * np.pi)) - np.pi) < .22): continue
        r = Rt - .030 * c + rng.uniform(-.03, .05); L.append(((rng.uniform(.84, .92), .335, rng.uniform(.50, .60)), Mat.Translation((tx + r * math.sin(a), ty + .17 + c * .345, tz + r * math.cos(a))) @ Mat.Rotation(a + rng.uniform(-.05, .05), 4, 'Y') @ Mat.Rotation(rng.uniform(-.03, .03), 4, 'Z')))
bricks(L, 'towerstump'); L = []
fd = np.array([.88, 0, .47]); fd /= np.linalg.norm(fd); side = np.array([-fd[2], 0, fd[0]])
for c in range(13):                 # the fallen shaft: lower half of the ring still in place, cradled by sand, broken open towards the end
    for k in range(17):
        a = (k + .5 * (c % 2)) * 2 * np.pi / 17; keep = -1. if math.cos(a) > .30 - .05 * c else 1.05 - .055 * c
        if rng.uniform() > keep + .15 * (math.cos(a) < -.2): continue
        r = 1.95; o = np.array([tx, 0, tz]) + fd * (4.0 + c * .37 + rng.uniform(-.02, .03) + .4 * (c > 4) * rng.uniform(0, .6)); p = o + side * r * math.sin(a) + np.array([0, r * math.cos(a), 0]); gy = float(hat(p[0], p[2])[0]); p[1] += gy + 1.05 - .05 * c
        if p[1] < gy - .3: continue
        up = side * math.sin(a) + np.array([0, math.cos(a), 0]); M = Mat((np.cross(fd, up), fd, up)).transposed().to_4x4(); M.translation = Vec(p); L.append(((.74, .335, .52), M @ Mat.Rotation(rng.uniform(-.06, .06), 4, 'X')))
for i in range(90):                 # scattered rubble, half buried
    t = rng.uniform(0, 1); p = np.array([tx, 0, tz]) + fd * (3.0 + 6.4 * t) + side * rng.normal(0, 1.7); 
    if np.hypot(p[0], p[2]) < 7.6: continue
    s = rng.uniform(.45, 1.); L.append(((.8 * s, .34 * s ** .5, .55 * s), Mat.Translation((p[0], float(hat(p[0], p[2])[0]) + rng.uniform(-.10, .10), p[2])) @ Mat.Rotation(rng.uniform(0, 6.3), 4, 'Y') @ Mat.Rotation(rng.normal(0, .35), 4, 'X') @ Mat.Rotation(rng.normal(0, .35), 4, 'Z')))
bricks(L, 'towerfall')
# ------------------------------------------------------------------ wood: cart wheels, axle, tent poles
WV = []; WT = []; WC = []; wk = 0; WU = []
def wood(P, T, c=(.34, .235, .155), uv=None):
    global wk; WV.append(P); WT.append(T + wk); WC.append(np.tile(np.array(c) * rng.uniform(.8, 1.15), (len(P), 1))); wk += len(P)
def beam(a, b, w, h, seed=0, n=8, taper=0., up=(0, 1, 0), bend=0.):
    a, b = np.array(a, float), np.array(b, float); t = nrm(b - a); x = nrm(np.cross(up, t)); y = np.cross(t, x); pr = np.array([(-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8)]) * .5; V = []
    for i, s in enumerate(np.linspace(0, 1, n)): k = 1 - taper * s; V.append(a + (b - a) * s + y * bend * math.sin(s * math.pi) + (x * (pr[:, :1] * w) + y * (pr[:, 1:] * h)) * k * (1 + .05 * noise(v3(s * 6 + seed, pr[:, 0], pr[:, 1]))[:, None]))
    V = np.concatenate(V); K = 8; F = []
    for i in range(n - 1): 
        for k in range(K): q = (i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    for e, o in ((0, 1), ((n - 1) * K, 0)): F += [(e, e + k + 1, e + k + 2)[::-1 if o else 1] for k in range(K - 2)]
    return V, np.array(F)
IV = []; IT = []; ik = 0
def wheel(pos, ry, tilt, R=.72, sink=.3, miss=()):
    global ik; M = np.array(Mat.Rotation(ry, 3, 'Y') @ Mat.Rotation(tilt, 3, 'X')); o = np.array([pos[0], float(hat(*pos)[0]) + R - sink, pos[1]]); tr = lambda p: (np.asarray(p) @ M.T) + o; nseg = 6
    for k in range(nseg):          # felloes: six curved rim segments with visible joints
        if k in miss: continue
        a = np.linspace(k, k + 1, 9)[:, None] * 2 * np.pi / nseg + np.linspace(.012, -.012, 9)[:, None]; pr = np.array([(R - .095, -.036), (R - .085, -.042), (R - .008, -.042), (R, -.036), (R, .036), (R - .008, .042), (R - .085, .042), (R - .095, .036)]); V = np.stack([np.cos(a) * pr[:, 0], np.sin(a) * pr[:, 0], np.broadcast_to(pr[:, 1], (9, 8))], -1).reshape(-1, 3); F = []
        for i in range(8):
            for j in range(8): q = (i * 8 + j, (i + 1) * 8 + j, (i + 1) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        F += [(0, i + 1, i + 2) for i in range(6)] + [(64, 64 + i + 2, 64 + i + 1) for i in range(6)]; V += .004 * noise(V * 14 + k)[:, None]; wood(tr(V), np.array(F))
    for k in range(12):
        if k // 2 in miss and k % 2: continue
        a = (k + .5) * 2 * np.pi / 12; e = R - .08 if k // 2 not in miss else R * .55; V, F = beam((math.cos(a) * .09, math.sin(a) * .09, 0), (math.cos(a) * e, math.sin(a) * e, 0), .052, .034, k, 6, .2, up=(0, 0, 1)); wood(tr(V), F)
    a = np.linspace(0, 2 * np.pi, 18, endpoint=False); pr = np.array([(.0, -.15), (.055, -.15), (.066, -.13), (.066, -.09), (.10, -.06), (.112, 0), (.10, .06), (.066, .09), (.066, .13), (.055, .15), (0., .15)]); V = np.stack([np.cos(a)[None] * pr[:, :1], np.sin(a)[None] * pr[:, :1], np.repeat(pr[:, 1:], 18, 1)], -1).reshape(-1, 3); F = []
    for i in range(10):
        for j in range(18): q = (i * 18 + j, i * 18 + (j + 1) % 18, (i + 1) * 18 + (j + 1) % 18, (i + 1) * 18 + j); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    wood(tr(V), np.array(F)); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); r_ = R + .002; pr = np.array([(r_, -.034), (r_ + .010, -.032), (r_ + .010, .032), (r_, .034)]); V = np.stack([np.cos(a)[None] * pr[:, :1], np.sin(a)[None] * pr[:, :1], np.repeat(pr[:, 1:], 48, 1)], -1).reshape(-1, 3); F = []
    for i in range(3):
        for j in range(48):
            if j * nseg // 48 in miss: continue
            q = (i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    IV.append(tr(V)); IT.append(np.array(F) + ik); ik += len(V)
wheel((4.3, -6.4), .75, .42, sink=.42, miss=(1,)); wheel((-5.9, -5.6), -.4, -1.05, sink=.46); wheel((9.0, 7.2), 2.2, .2, sink=.30, miss=(4,)); 
h0 = lambda x, z, d=0.: (x, float(hat(x, z)[0]) + d, z)
for (a, b, w, h) in ((h0(3.1, -8.1, -.1), h0(6.1, -7.3, .55), .13, .12), (h0(5.3, -8.8, .02), h0(6.8, -6.0, .10), .20, .05), (h0(4.8, -9.1, .0), h0(7.3, -7.7, .24), .22, .045), (h0(-7.0, -4.2, .0), h0(-5.6, -5.0, .22), .17, .045)): wood(*beam(a, b, w, h, rng.integers(99), 10))
POLES = dict(a=h0(5.5, -10.6, -.3), b=h0(9.0, -12.0, -.3), c=h0(7.9, -8.3, -.3)); tops = {'a': (4.95, 3.35, -10.95), 'b': (9.5, 2.75, -12.3), 'c': (8.15, 2.30, -8.0)}
tops = {k: (v[0], v[1] + float(hat(v[0], v[2])[0]), v[2]) for k, v in tops.items()}
for k in 'abc': wood(*beam(POLES[k], tops[k], .085, .08, ord(k), 14, .3, up=(0, 0, 1), bend=.05), c=(.40, .285, .19))
P = np.concatenate(WV); T = np.concatenate(WT); add('wood', 'wood', P, T, np.concatenate(WC)); add('iron', 'iron', np.concatenate(IV), np.concatenate(IT), (.12, .085, .065)); log('wood', len(P))
# ------------------------------------------------------------------ acacias: grown, not billboarded
LEAF = []
def acacia(base, H, seed, spread=1.):
    r = np.random.default_rng(seed); segs = []; tips = []
    def grow(p, d, L, rad, lvl):
        n = 6; pts = [p]; rr = [rad]
        for i in range(n): d = nrm(d + r.normal(0, .13, 3) + np.array([0, .10 if lvl < 2 else -.02, 0]) + (np.array([d[0], 0, d[2]]) * .18 if lvl else 0)); p = p + d * L / n; pts.append(p); rr.append(rad * (1 - .45 * (i + 1) / n))
        segs.append((np.array(pts), np.array(rr)))
        if lvl >= 4 or rad < .008: tips.append((p, d)); return
        k = r.integers(2, 4) if lvl else r.integers(3, 5); a0 = r.uniform(0, 6.3)
        for j in range(k): a = a0 + j * 2 * np.pi / k + r.normal(0, .3); o = np.array([math.cos(a), 0, math.sin(a)]); up = max(.12, .75 - .20 * lvl); grow(p, nrm(d * .55 + o * .75 * spread + np.array([0, up * .6, 0])), L * r.uniform(.62, .82), rr[-1] * r.uniform(.62, .8), lvl + 1)
        if lvl > 1: 
            for q in pts[3:]: 
                if r.uniform() < .55: tips.append((q, d))
    grow(np.array(base, float), nrm(np.array([r.normal(0, .15), 1, r.normal(0, .15)])), H * .42, H * .030, 0); Vs = []; Fs = []; k0 = 0
    for pts, rr in segs:
        K = 8 if rr[0] > .03 else 5; up = np.array([.3, .2, .9])
        for i, p in enumerate(pts): t = nrm(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); x = nrm(np.cross(t, up)); y = np.cross(t, x); a = np.arange(K) * 2 * np.pi / K; Vs.append(p + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * rr[i])
        for i in range(len(pts) - 1):
            for j in range(K): q = (k0 + i * K + j, k0 + (i + 1) * K + j, k0 + (i + 1) * K + (j + 1) % K, k0 + i * K + (j + 1) % K); Fs += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
        k0 += len(pts) * K
    for p, d in tips:
        for _ in range(9): LEAF.append(np.concatenate([p + r.normal(0, .17, 3) * np.array([1, .45, 1]), nrm(d * .5 + r.normal(0, .8, 3) + np.array([0, .35, 0])), [r.uniform(.10, .19), r.uniform(0, 1)]]))
    return np.concatenate(Vs), np.array(Fs)
ks = []; 
for i, (x, z, H, sd) in enumerate(((13.4, -14.5, 5.4, 4), (-15.0, -19.5, 4.6, 9), (12.0, 11.5, 5.0, 14), (-15.5, 9.0, 4.8, 21))): P, T = acacia(h0(x, z, -.15), H, sd); add('bark%d' % i, 'bark', P, T, (.23, .165, .115)); ks.append(len(LEAF)); log('acacia', len(P), ks[-1])
# ================================================================== light bake
P = np.concatenate([m['P'] for m in MESH]); N = np.concatenate([m['N'] for m in MESH]); of = np.cumsum([0] + [len(m['P']) for m in MESH]); T = np.concatenate([m['T'] + o for m, o in zip(MESH, of)]); ALB = np.concatenate([m['C'] if not m['mat'].startswith('scan') else np.tile(np.array([.42, .235, .13]), (len(m['P']), 1)) for m in MESH])
sc = rs.EmbreeScene(); TriangleMesh(sc, P[T].astype(np.float32)); log('scene', len(P), 'verts', len(T), 'tris'); FN = nrm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
def occ(o, d): return sc.run(o.astype(np.float32), d.astype(np.float32), query='OCCLUDED') >= 0
jit = nrm(SUN + rng.normal(0, .010, (12, 3))); SV = np.zeros(len(P)); front = (N @ SUN) > -.05
for d in jit: SV += ~occ(P + N * .03 + SUN * .02, np.tile(d, (len(P), 1)))
SV /= len(jit); log('sun visibility'); E0 = SUNC * (SV * np.maximum(N @ SUN, 0))[:, None]
def gather(O, Nn, n, Eprev):
    """cosine-weighted hemisphere: sky where the ray escapes, reflected light where it hits"""
    t = np.where(np.abs(Nn[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]]); X_ = nrm(np.cross(t, Nn)); Y_ = np.cross(Nn, X_); acc = np.zeros((len(O), 3)); rot = rng.uniform(0, 1, len(O))
    for i in range(n):
        u = (i + .5) / n; ph = 2 * np.pi * ((i * .61803399 + rot) % 1.); r = math.sqrt(u); D = X_ * (r * np.cos(ph))[:, None] + Y_ * (r * np.sin(ph))[:, None] + Nn * math.sqrt(1 - u); h = sc.run((O + Nn * OFS[:, None]).astype(np.float32), D.astype(np.float32), output=1); pid = h['primID']; miss = pid < 0; L = np.zeros((len(O), 3)); L[miss] = sky(D[miss]) * (D[miss][:, 1:2] > 0) + (D[miss][:, 1:2] <= 0) * SANDC * .8
        q = pid[~miss]; uu, vv = h['u'][~miss][:, None], h['v'][~miss][:, None]; tr = T[q]; back = (FN[q] * D[~miss]).sum(-1) > 0; e = (ALB[tr[:, 0]] * Eprev[tr[:, 0]] * (1 - uu - vv) + ALB[tr[:, 1]] * Eprev[tr[:, 1]] * uu + ALB[tr[:, 2]] * Eprev[tr[:, 2]] * vv) / np.pi; e[back] *= .15; L[~miss] = e; acc += L
    return acc * np.pi / n
OFS = np.concatenate([np.full(len(m['P']), .16 if m['name'].startswith('tower') else .02) for m in MESH]); fast = 'fast' in sys.argv; E1 = gather(P, N, 24, E0); log('bounce 1'); E2 = gather(P, N, 32 if fast else 96, E0 + E1); log('bounce 2')
i0 = 0; g2 = E2[:NG * NG].reshape(NG, NG, 3); E2[:NG * NG] = gaussian_filter(g2, (.8, .8, 0)).reshape(-1, 3)
for m, a, b in zip(MESH[1:], of[1:], of[2:]):                # smooth sampling noise along mesh edges
    e = E2[a:b]; t = m['T']
    for _ in range(2): s = e.copy(); w = np.ones(len(e)); [(np.add.at(s, t[:, i], e[t[:, j]]), np.add.at(w, t[:, i], 1)) for i, j in ((0, 1), (1, 2), (2, 0))]; e = s / w[:, None]
    E2[a:b] = e
# irradiance probes over the duelling ground (second-order spherical harmonics) and the long shadow map of the cliffs
PN = 9; pg = np.linspace(-8, 8, PN); PX, PZ = np.meshgrid(pg, pg); O = v3(PX, hat(PX.ravel(), PZ.ravel()).reshape(PN, PN) + 1.15, PZ).reshape(-1, 3); nd = 1024; i = np.arange(nd) + .5; ph = np.arccos(1 - 2 * i / nd); a = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(a) * np.sin(ph), np.cos(ph), np.sin(a) * np.sin(ph)], -1); x, y, z = D.T
Yb = np.stack([.282095 * np.ones(nd), .488603 * y, .488603 * z, .488603 * x, 1.092548 * x * y, 1.092548 * y * z, .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - y * y)], -1); SHc = np.zeros((PN * PN, 9, 3)); Et = E0 + E2
for k, o in enumerate(O):
    h = sc.run(np.tile(o, (nd, 1)).astype(np.float32), D.astype(np.float32), output=1); pid = h['primID']; L = np.where(pid[:, None] < 0, sky(D), 0.); q = pid >= 0; tr = T[pid[q]]; L[q] = (ALB[tr] * Et[tr]).mean(1) / np.pi; SHc[k] = (Yb[:, :, None] * L[:, None]).sum(0) * 4 * np.pi / nd
near = np.array([not m['far'] for m in MESH]); keep = np.concatenate([np.full(len(m['T']), m['far']) for m in MESH]); sc2 = rs.EmbreeScene(); TriangleMesh(sc2, P[T[keep]].astype(np.float32)); SM = 192; sg = np.linspace(-15, 15, SM); SX, SZ = np.meshgrid(sg, sg); o = v3(SX, np.zeros_like(SX), SZ).reshape(-1, 3); sv = np.zeros(len(o))
for d in nrm(SUN + rng.normal(0, .010, (48, 3))): sv += sc2.run((o).astype(np.float32), np.tile(d, (len(o), 1)).astype(np.float32), query='OCCLUDED') < 0
sv = gaussian_filter(sv.reshape(SM, SM) / 48, .7); log('probes; sunlit share of arena', round(float(sv[np.hypot(SX, SZ) < 7].mean()), 3))
# ================================================================== export
EM = 6.0; blob = b''; hd = dict(sun=SUN.tolist(), sunColor=SUNC.tolist(), EM=EM, meshes=[], probe=dict(n=PN, half=8, sh=np.round(SHc, 4).ravel().tolist()), poles=tops, ground=dict(n=NG, half=[float(gx[-1])]), sky=[SW, SH], shadow=[SM, 15])
def pack(a, pad=4):
    global blob; o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % pad); return o
for m, a, b in zip(MESH, of, of[1:]):
    p = m['P']; lo, hi = p.min(0), p.max(0); d = dict(name=m['name'], mat=m['mat'], nv=len(p), ni=m['T'].size, lo=lo.tolist(), hi=hi.tolist(), far=bool(m['far'])); big = m['name'] == 'ground'
    d['p'] = pack(p.astype('<f4')) if big else pack(np.c_[np.round((p - lo) / np.maximum(hi - lo, 1e-6) * 65535), np.zeros(len(p))].astype('<u2')); d['f'] = int(big); d['n'] = pack(np.c_[np.round(m['N'] * 127), np.zeros(len(p))].astype(np.int8)); d['c'] = pack(np.c_[np.round(np.sqrt(np.clip(m['C'], 0, 1)) * 255), np.full(len(p), 255)].astype(np.uint8)); d['e'] = pack(np.c_[np.round(np.sqrt(np.clip(E2[a:b] / EM, 0, 1)) * 255), np.round(SV[a:b] * 255)].astype(np.uint8))
    if m['UV'] is not None: uv = m['UV'].copy(); uv[:, 1] = 1 - uv[:, 1]; uv -= np.floor(uv.min(0)); d['uv'] = pack(uv.astype('<f4'))
    d['i'] = pack(m['T'].astype('<u4').ravel()); hd['meshes'].append(d)
hd['skyOff'] = pack(np.c_[sm.reshape(-1, 3), np.ones(SW * SH)].astype('<f2')); hd['shadowOff'] = pack(np.round(sv * 255).astype(np.uint8)); lf = np.array(LEAF, '<f4'); hd['leaf'] = [pack(lf), len(lf)]
# small stones for instancing: decimated scans in local space
hd['stones'] = []
for nm, tr in (('namaqualand_stones_01', 150), ('namaqualand_rocks_01', 260)):
    for P_, T_, N_, UV_, on in scan(nm, tr): P_ = (P_ - (P_.max(0) + P_.min(0)) / 2) / (P_.max(0) - P_.min(0)).max(); uv = np.c_[UV_[:, 0], 1 - UV_[:, 1]]; hd['stones'].append(dict(nv=len(P_), ni=T_.size, p=pack(P_.astype('<f4')), n=pack(np.c_[np.round(N_ * 127), np.zeros(len(P_))].astype(np.int8)), uv=pack(uv.astype('<f4')), i=pack(T_.astype('<u4').ravel()), tex=nm))
os.makedirs(OUT, exist_ok=True); gz = gzip.compress(blob, 9); open(OUT + '/arena1.bin', 'wb').write(gz); json.dump(hd, open(OUT + '/arena1.json', 'w')); log('written', len(gz) // 1024, 'KB', len(json.dumps(hd)) // 1024, 'KB json')
