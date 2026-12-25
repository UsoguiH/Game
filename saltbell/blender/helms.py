"""The two helmets, modelled in the head's own frame: x to the wearer's left, y up, z out of the face, zero between the eyes.
Everything here is our own design. Each part is returned as (object, triangles, texture scale, extras) for ivara.py to bake.
Alone it renders a quick look: helms.py ivara|warden <out.png> [azimuth ...]"""
import sys, os, math, random
import bpy, numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter as blur
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, os.environ.get('SALTBELL_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from kit import *
A3 = lambda *v: np.array(v, float)
def unit(v): return np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
def ss(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)

# ------------------------------------------------------------------ metals
def metals(who):
    if who == 'ivara': return dict(
        steel=mat('blacksteel', (.062, .064, .074), None, 3, .36, 1, wear=(.50, .49, .50), wearr=(.545, .62), blot=(.030, .032, .040), dirt=(.020, .014, .012), dirta=.9, bump=.10, rough2=.24, noise_s=16),
        gold=mat('oldbronze', (.52, .285, .105), None, 4, .34, 1, wear=(1.0, .72, .38), wearr=(.53, .60), blot=(.30, .165, .070), dirt=(.035, .040, .032), dirta=.97, bump=.12, rough2=.18, noise_s=14),
        dark=mat('lining', (.016, .013, .013), None, 3, .9, 0, bump=.2), glow=glowing((1.0, .46, .12), 7))
    return dict(
        steel=mat('hull', (.052, .060, .064), 'rusty_metal_02', 3, .42, 1, wear=(.42, .45, .45), wearr=(.535, .61), blot=(.080, .040, .022), dirt=(.012, .020, .018), dirta=.92, bump=.42, val=1.5, rough2=.26),
        gold=mat('verdigris', (.16, .135, .080), None, 4, .48, 1, wear=(.66, .50, .28), wearr=(.535, .61), blot=(.060, .135, .110), dirt=(.020, .060, .050), dirta=.95, bump=.25, rough2=.24, noise_s=14),
        coral=mat('blackcoral', (.040, .034, .036), 'coral_ground_02', 7, .62, .15, wear=(.60, .50, .40), wearr=(.525, .62), blot=(.018, .024, .026), dirt=(.008, .010, .011), dirta=.9, bump=.55, val=1.5, attr=[('tip', (.62, .47, .33)), ('salt', (.42, .40, .36))]),
        shell=mat('barnacle', (.40, .37, .31), None, 5, .8, 0, wear=(.62, .59, .52), wearr=(.53, .60), blot=(.22, .22, .18), dirt=(.02, .026, .024), dirta=.95, bump=.5, noise_s=40),
        dark=mat('lining', (.010, .014, .014), None, 3, .9, 0, bump=.2), glow=glowing((.30, 1.0, .78), 7))
def glowing(c, k):
    m = mat('glow', c, None, 1, .5, 0, dirta=0, bump=0); b = m.node_tree.nodes[m['io'][0]]; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = k; return m

# ------------------------------------------------------------------ surfaces
def sheet(P, m, name, closed=False, thick=0., off=0., levels=0, sharp=.9):
    """A grid of points, rows by columns, as one plate."""
    nv, nu = P.shape[:2]; nn = nu if closed else nu - 1
    F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nn)]
    o = obj(name, P.reshape(-1, 3), F, m); mod(o, 'WELD', merge_threshold=2e-5); fix(o)
    if thick: mod(o, 'SOLIDIFY', thickness=thick, offset=off, use_even_offset=False)
    if levels: mod(o, 'SUBSURF', levels=levels)
    act(o); bpy.ops.object.shade_smooth_by_angle(angle=sharp); return o
def fix(o): act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
def bead(P, r, m, seg=10, name='bead', flat=1.0):
    """A rolled edge along a dense line of points. `r` may vary along it."""
    P = np.asarray(P, float); n = len(P); R = np.array([r(i / (n - 1)) for i in range(n)]) if callable(r) else np.full(n, r); V = []; up = None
    for i in range(n):
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); up = np.cross(t, [.13, 1, .21]) if up is None else up; up = unit(up - t * (up @ t)); s = np.cross(t, up)
        for k in range(seg): q = 2 * math.pi * k / seg; V.append(P[i] + R[i] * (math.cos(q) * up + math.sin(q) * s * flat))
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    o = obj(name, V, F, m); return o
def dome(p, n, r, m, h=.55): return lathe([(0, r * h), (r * .5, r * h * .86), (r * .87, r * h * .45), (r, 0), (r, -r * .3)], m, 12, frame(p, n), 'rivet')
def blade(C, W, T, N, m, name='blade', lift=None):
    """A leaf of metal with a ridge down the middle and ground edges. C: line, W: half widths, T: half thickness, N: direction the flat faces."""
    C = np.asarray(C, float); n = len(C); V = []; sec = [(-1, 0), (-.90, .10), (-.62, .30), (-.10, .92), (0, 1.0), (.10, .92), (.62, .30), (.90, .10), (1, 0), (.90, -.10), (.62, -.30), (.10, -.92), (0, -1.0), (-.10, -.92), (-.62, -.30), (-.90, -.10)]; K = len(sec)
    for i in range(n):
        t = unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]); nn = N[i] if np.ndim(N) > 1 else N; nn = unit(nn - t * (nn @ t)); s = np.cross(t, nn); w = W[i] if np.ndim(W[i]) else (W[i], W[i])
        for a, b in sec: V.append(C[i] + s * a * (w[0] if a < 0 else w[1]) + nn * b * T[i])
    F = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n - 1) for k in range(K)] + [tuple(range(K))[::-1], tuple(range((n - 1) * K, n * K))]
    o = obj(name, V, F, m); fix(o); mod(o, 'SUBSURF', subdivision_type='SIMPLE', levels=2); act(o); bpy.ops.object.shade_smooth_by_angle(angle=.30); return o
def curve(P, n=16): return np.array(spline([A3(*p) for p in P], n))
def press(o, f):
    """Push a finished plate in and out along its normals by a function of position."""
    inflate(o, f(verts(o)))

class Form:
    """A closed helmet shape: sections stacked up a profile, each with its own keel in front and behind."""
    def __init__(s, rows, ef, eb):
        R = np.array(rows, float); s.t = np.arange(len(R)); s.f = [PchipInterpolator(s.t, R[:, k]) for k in range(5)]; s.top = len(R) - 1; s.ef, s.eb = ef, eb; tt = np.linspace(0, s.top, 2000); s.yy, s.tt = s.f[0](tt), tt
    def at(s, y): return np.interp(y, s.yy, s.tt)
    def __call__(s, a, t, off=0.):
        """a: heading, 0 in front, positive to the wearer's left; t: up the profile."""
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); a = (a + math.pi) % (2 * math.pi) - math.pi; y, X, Zf, Zb, z0 = [g(t) for g in s.f]; sn = np.sin(a); fr = np.abs(a) < math.pi / 2
        z = np.where(fr, Zf * np.sqrt(np.clip(1 - np.abs(sn) ** s.ef, 0, 1)), -Zb * np.sqrt(np.clip(1 - np.abs(sn) ** s.eb, 0, 1))); p = np.stack([X * sn, y, z0 + z], -1)
        if np.ndim(off) or off: p = p + s.normal(a, t) * np.asarray(off, float)[..., None]
        return p
    def normal(s, a, t):
        h = 2e-3; d1 = s(a + h, t) - s(a - h, t); t0, t1 = np.clip(t - .02, 0, s.top), np.clip(t + .02, 0, s.top); d2 = s(a, t1) - s(a, t0); n = np.cross(d1, d2); l = np.linalg.norm(n, axis=-1, keepdims=True); c = np.stack([np.sin(a), np.zeros_like(a), np.cos(a)], -1); n = np.where(l > 1e-9, n / (l + 1e-12), A3(0, 1, 0)); up = np.array(t) > s.top - .6
        flip = np.where(up, n[..., 1] < 0, (n * c).sum(-1) < 0); return np.where(flip[..., None], -n, n)

# ------------------------------------------------------------------ the old diver's helm: a prow, a burning slit, and a moon forged from anchor flukes
def ivara(M):
    steel, gold, dark, glow = M['steel'], M['gold'], M['dark'], M['glow']; out = []; add = lambda o, tris, uv=2.2, **k: out.append((o, tris, uv, k))
    f = Form([(-.172, .050, .112, .070, -.056), (-.125, .074, .140, .100, -.060), (-.062, .094, .152, .118, -.064), (.000, .100, .140, .134, -.070), (.050, .096, .116, .136, -.082), (.092, .078, .082, .118, -.100), (.122, .050, .050, .084, -.118), (.136, .022, .022, .040, -.132), (.139, 0, 0, 0, -.138)], 1.22, 1.62)
    mid = lambda a: -.016 + .050 * (np.abs(a) / 1.25) ** 1.05; gap = lambda a: .0056 * np.sqrt(np.clip(1 - (np.abs(a) / 1.22) ** 3.2, 0, 1)) * (.62 + .38 * ss(np.abs(a), .02, .35))
    N = 420
    # Skull: from the brow back over the crown and down to the nape, fluted like a shell.
    a = np.linspace(-math.pi, math.pi, N, endpoint=False); A_ = np.abs(a); ylo = np.where(A_ < 1.3, mid(a) + gap(a) + .0015, 0); yb = mid(np.array(1.3)) + .0015; ylo = np.where(A_ >= 1.3, yb + (-.052 - yb) * ss(A_, 1.3, 2.3), ylo); t0 = f.at(ylo); v = np.linspace(0, 1, 170)[:, None]; T = t0 + (f.top - t0) * (1 - (1 - v) ** 1.25); AA = np.broadcast_to(a, T.shape)
    flute = np.abs(np.sin((AA * 5.5) + .9 * (T - 4) * np.sign(AA))) ** .55; band = ss(T, 3.7, 4.4) * (1 - ss(T, 6.6, 7.6)); brow = np.exp(-((T - t0) / .30) ** 2) * (1 - ss(np.abs(AA), 1.0, 1.5)); O = .004 + .0052 * flute * band + .0105 * brow
    sk = sheet(f(AA, T, O), steel, 'skull', True, .0035, -1); add(sk, 7000)
    edge = lambda off, ya, aa: f(aa, f.at(ya), off)
    ab = np.linspace(-1.33, 1.33, 240); add(bead(edge(.0125, mid(ab) + gap(ab) + .0030, ab), lambda k: .0040 * (.45 + .55 * math.sin(math.pi * k) ** .5), gold, 10), 1500)
    # A second line over the brows, sharp as a frown.
    ab = np.linspace(-1.42, 1.42, 240); q = np.abs(ab) / 1.42; add(bead(edge(.0068, .020 + .050 * q ** 1.4, ab), lambda k: .0024 * (.3 + .7 * math.sin(math.pi * k) ** .5), gold, 8), 1100)
    # Visor: one plate drawn to a prow, with a pressed line and six gills a side.
    a = np.linspace(-1.80, 1.80, 460); A_ = np.abs(a); yt = np.where(A_ < 1.25, mid(a) - gap(a) - .0010, mid(np.array(1.25)) - .001 - .030 * ss(A_, 1.25, 1.8)); bot = -.170 + .088 * (A_ / 1.8) ** 1.25 - .0 * A_; v = np.linspace(0, 1, 230)[:, None]; Y = bot + (yt - bot) * v; AA = np.broadcast_to(a, Y.shape); XA = np.abs(AA); O = np.full(Y.shape, .0015)
    O = O + .0050 * ss(Y - (-.050 + .030 * XA), -.0022, .0022) * (1 - ss(XA, 1.35, 1.6)) + .0030 * np.exp(-((Y - bot) / .012) ** 2) + .0016 * np.exp(-((Y - (-.112 + .046 * XA)) / .0022) ** 2)
    hole = np.zeros(Y.shape)
    for i in range(6):          # The gills lean back, longest in the middle.
        c = .26 + .150 * i; L = (.020, .026, .029, .027, .022, .015)[i]; yc = -.083 + .030 * c + .003 * i; d = XA - (c + (Y - yc) * 5.0); hole = np.maximum(hole, (1 - ss(np.abs(d), .020, .036)) * (1 - ss(np.abs(Y - yc), L * .84, L)))
        O = O + .0022 * np.exp(-((d + .052) / .018) ** 2) * (1 - ss(np.abs(Y - yc), L * .8, L * 1.15))
    vs = sheet(f(AA, f.at(Y), O - .0105 * hole), steel, 'visor', False, .0030, -1); add(vs, 7500)
    add(bead(edge(.0052, bot, a), .0030, gold, 8), 1300)
    ys = np.linspace(-.170, -.020, 60); add(bead(f(np.zeros(60), f.at(ys), .0045), lambda k: .0026 + .0022 * math.sin(math.pi * k), gold, 8), 500)     # The cutwater down the middle.
    # What burns behind the slit, and the dark it burns in.
    a = np.linspace(-1.24, 1.24, 90); v = np.linspace(-1, 1, 5)[:, None]; add(sheet(f(np.broadcast_to(a, (5, 90)), f.at(mid(a) + v * (gap(a) + .004)), -.0055), glow, 'fire'), 500, .6, kind='glow')
    a = np.linspace(-math.pi, math.pi, 60, endpoint=False); T = np.linspace(.15, 7.9, 30)[:, None]; add(sheet(f(np.broadcast_to(a, (30, 60)), np.broadcast_to(T, (30, 60)), -.0125), dark, 'lining', True), 700, .6)
    # Nape: four lames, each tucked under the one above and flared over the collar.
    for i in range(4):
        a = np.linspace(1.05, 2 * math.pi - 1.05, 180); b = np.abs(a - math.pi) / (math.pi - 1.05); y1 = -.040 - .030 * i + .020 * b; y0 = y1 - .040 - .010 * (1 - b); v = np.linspace(0, 1, 22)[:, None]; Y = y1 + (y0 - y1) * v; AA = np.broadcast_to(a, Y.shape); O = (.0035 + .006 * i * (.4 + .6 * (1 - b)) + (.010 + .003 * i) * v ** 2) * (1 - ss(b, .62, .80)) - .0030 * ss(b, .62, .80) + .0016 * np.exp(-((v - .80) / .05) ** 2)
        add(sheet(f(AA, f.at(np.maximum(Y, -.171)), O) + np.stack([0 * Y, np.minimum(Y + .171, 0), 0 * Y], -1), steel, 'lame', False, .0026, -1), 900, 1.7); e = f(a, f.at(np.maximum(y0, -.171)), O[-1]) + np.stack([0 * a, np.minimum(y0 + .171, 0), 0 * a], -1); add(bead(e, .0024, gold, 8), 500, 1.7)
    # Temple ports: the round window of a diving helmet, here the pivot of the visor.
    for sx in (1, -1):
        p = f(np.array(sx * 1.46), f.at(np.array(.010)), .006); n = unit(f.normal(np.array(sx * 1.46), f.at(np.array(.010)))); fr = frame(p, n); add(lathe([(0, .013), (.007, .0125), (.0085, .010), (.0135, .0095), (.0150, .0130), (.0185, .0130), (.0205, .0100), (.0235, .0085), (.0245, .003), (.0245, -.010)], gold, 44, fr, 'port'), 1100, 2)
        add(join([dome(np.array(fr @ Vec((.0218 * math.cos(q), .0092, .0218 * math.sin(q)))), n, .0022, steel) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 'bolts'), 420, 2)
        # Gill fins swept back from the port: the shadow of a lionfish.
        for i, (el, L, w) in enumerate(((33, .190, .0120), (20, .235, .0135), (7, .215, .0125), (-7, .150, .0105))):
            e = math.radians(el); d = unit(A3(sx * (.10 - .015 * i), math.sin(e), -math.cos(e))); side = unit(np.cross(d, A3(sx, 0, 0))); b = np.array(p) + n * (.004 - .0012 * i); k = np.linspace(0, 1, 34); C = b + d * (k * L)[:, None] + A3(sx, 0, 0) * (.040 * k ** 2 - .010 * k)[:, None] + side * (-.030 * k ** 2 * (1 if el > 0 else -.4))[:, None]
            W = [(w * (.55 + .75 * math.sin(math.pi * min(1, x * .92 + .08)) ** .8) * (1 - x ** 5) + .0002) for x in k]; add(blade(C, W, .0040 * (1 - .75 * k) + .0003, A3(sx, 0, .30), steel, 'fin'), 800, 1.8); add(bead(C + A3(sx, 0, .25) * (.0040 * (1 - .75 * k) + .0004)[:, None], lambda x: .0019 * (1 - .8 * x), gold, 6), 260, 1.6)
    # The moon: two anchor flukes forged into one crescent, standing on the brow and leaning back.
    k = np.linspace(-1, 1, 241); th = k * math.radians(142); R = .138; cy = .040 + R; C = np.stack([R * np.sin(th) * (1 + .10 * np.abs(k) ** 3), cy - R * np.cos(th) * (1 + .10 * np.abs(k) ** 3), np.zeros_like(k)], -1); C[:, 2] = .066 - .42 * (C[:, 1] - .040) - .05 * np.abs(k) ** 2; full_ = np.cos(k * math.pi / 2) ** .72; barb = np.clip(1 - (.845 - np.abs(k)) / .115, 0, 1) ** 1.5 * (np.abs(k) < .845) + .35 * np.clip(1 - (.62 - np.abs(k)) / .06, 0, 1) ** 1.5 * (np.abs(k) < .62)
    W = [(.0260 * a_ + .0004 + .030 * b_, .0165 * a_ + .0004) for a_, b_ in zip(full_, barb)]; nrm = unit(A3(0, .42, 1)); mo = blade(C[::-1], W, .0052 * full_ ** .5 + .0005, nrm, gold, 'moon'); q = verts(mo); L = np.hypot(q[:, 0], q[:, 1] - cy); ang = np.arctan2(q[:, 0], cy - q[:, 1]); tide = np.exp(-((L - R * (1 + .02)) / .0016) ** 2) + (np.abs(((ang * 11) % 1) - .5) < .055) * (L < R * 1.0) * (L > R * .87); inflate(mo, -.0011 * tide * (np.abs(ang) < 2.0)); add(mo, 5200, 2.0)
    p = C[120] + nrm * .003; add(lathe([(0, .0165), (.005, .0155), (.0085, .0125), (.0095, .009)], glow, 24, frame(p + A3(0, .004, 0), nrm), 'ember'), 160, 1, kind='glow'); add(lathe([(.0095, .006), (.0105, .0125), (.0135, .0125), (.0145, .0095), (.0175, .0095), (.0185, .006), (.0185, -.012)], steel, 40, frame(p + A3(0, .004, 0), nrm), 'boss'), 700, 2); add(bead(curve([p + A3(0, .004, 0) + nrm * .0045 + A3(.0150 * math.cos(q), .0150 * math.sin(q) * .92, -.0150 * math.sin(q) * .39) for q in np.linspace(0, 2 * math.pi, 14)], 4), .0021, gold, 8), 300, 1.6)
    # The shank rises between the flukes, and with it the crescent is an anchor: ring, stock and all.
    k = np.linspace(0, 1, 60); C = np.stack([0 * k, .046 + .262 * k, .069 - .42 * (.006 + .262 * k)], -1); add(blade(C, [((.0098 + .0100 * math.exp(-((x - .60) / .13) ** 2)) * (1 - x ** 7) * min(1, .55 + 3 * x) + .0003,) * 2 for x in k], .0062 * (1 - .8 * k ** 2) + .0004, nrm, steel, 'shank'), 1300, 2)
    add(bead(C[4:56] + nrm * (.0066 * (1 - .8 * k[4:56] ** 2))[:, None], lambda x: .0019 * (1 - .7 * x), gold, 8), 300, 1.6); x_ = np.linspace(-1, 1, 41); S0 = C[43]; add(blade(np.stack([.056 * x_, S0[1] + .010 * np.abs(x_) ** 2, S0[2] - .004 * np.abs(x_) ** 2], -1), [(.0052 * (1 - abs(v) ** 6) + .0003 + .0045 * math.exp(-((abs(v) - .90) / .05) ** 2),) * 2 for v in x_], .0046 * (1 - .5 * np.abs(x_)), nrm, gold, 'stock'), 800, 2)
    S1 = C[33]; add(bead([S1 + A3(.0245 * math.cos(q), .0245 * math.sin(q) * .92, -.0245 * math.sin(q) * .39) + nrm * .001 for q in np.linspace(0, 2 * math.pi, 41)], .0034, gold, 9, 'ring'), 640, 1.8)
    # The comb the mane is set in.
    t = np.linspace(5.0, 7.6, 30); cr = np.r_[f(np.zeros(30), t, .004), f(np.full(30, math.pi), t[::-1], .004), f(np.full(24, math.pi), np.linspace(4.9, 3.2, 24), .004)]; cr = curve(cr[::7], 10); add(bead(cr, lambda x: .0085 * math.sin(math.pi * min(1, .08 + x * .9)) ** .4, gold, 12), 1000, 1.6)
    return out, dict(comb=cr, form=f)

# ------------------------------------------------------------------ the Netwarden's: a hull stapled shut over something that still shines
def warden(M):
    steel, gold, coral, shell, dark, glow = (M[k] for k in ('steel', 'gold', 'coral', 'shell', 'dark', 'glow')); out = []; add = lambda o, tris, uv=2.2, **k: out.append((o, tris, uv, k)); rg = np.random.default_rng(5)
    f = Form([(-.235, .010, .112, .046, -.030), (-.185, .034, .128, .082, -.044), (-.115, .063, .138, .106, -.056), (-.035, .086, .134, .120, -.066), (.045, .096, .112, .126, -.080), (.110, .084, .078, .118, -.102), (.165, .057, .044, .092, -.128), (.205, .025, .018, .048, -.156), (.222, 0, 0, 0, -.172)], 1.42, 1.55)
    # Two half hulls that do not quite meet. The split is widest where eyes would be.
    half = lambda y: .0050 * np.exp(-((y - .012) / .072) ** 2) + .0012 + .0022 * np.exp(-((y + .105) / .035) ** 2); ylo, yhi = -.226, .2165; n = 460; ys = np.linspace(ylo, yhi, n); wig = .0030 * np.sin(ys * 31) + .0016 * np.sin(ys * 77 + 1)
    CRACKS = ((-.004, .052, .86, .0064), (-.070, -.052, .42, .0030))          # Two where eyes would be, two like the corners of a mouth: height at the split, at the end, how far round, half width.
    for sx in (1, -1):
        u = (np.linspace(0, 1, 330) ** 1.25)[None, :]; t = f.at(ys)[:, None]; X = f.f[1](t); a0 = np.arcsin(np.clip((half(ys)[:, None]) / np.maximum(X, .012), 0, .9)); a = a0 + (math.pi - a0) * u; Y = ys[:, None] * np.ones_like(u); AA = a * sx
        # Clinker built: each strake laps the one below, following the sheer of a boat.
        sheer = Y + .034 * np.cos(a) - .012; s_ = (sheer + .26) / .043; fr_ = s_ - np.floor(s_); idx = np.floor(s_); lap = .0085 * (1 - fr_) ** 1.0; lip = .0070 * np.exp(-((a - a0) / .055) ** 2); gone = 0
        O = .002 + lap + lip + .0012 * np.sin(idx * 7.7 + a * 3)
        for (y0_, y1_, a1_, w_) in CRACKS: k_ = a / a1_; d_ = Y - (y0_ + (y1_ - y0_) * k_ ** .85 + .0035 * np.sin(a * 23 + y0_ * 90)); w__ = w_ * np.sqrt(np.clip(1 - k_ ** 2, 0, 1)); O = np.where((k_ < 1), O + .0050 * np.exp(-((np.abs(d_) - w__ - .004) / .0030) ** 2) - .015 * (1 - ss(np.abs(d_), w__, w__ + .0022)), O)
        P = f(AA, np.broadcast_to(t, AA.shape), O); P[..., 0] += (wig * np.exp(-(ys - .0) ** 2 / .03))[:, None] * np.exp(-((a - a0) / .35) ** 2); h = sheet(P, steel, 'half' + str(sx), False, .0035, -1, 0, .7); q = verts(h); inflate(h, .0012 * noise3(q, 24, 3) + .0004 * noise3(q, 90, 4)); add(h, 8000)
        rv = []
        for i in range(2, 12):
            for a_ in np.arange(.34, 3.0, .26):
                y = i * .043 - .26 + .012 - .034 * math.cos(a_) + .0062
                if ylo + .012 < y < yhi - .02: a__ = np.array(a_ * sx); t_ = f.at(np.array(y)); rv.append(dome(f(a__, t_, .0098), f.normal(a__, t_), .0030, gold, .7)) if min(abs(y - (c_[0] + (c_[1] - c_[0]) * min(1, a_ / c_[2]) ** .85)) if a_ < c_[2] + .1 else 1 for c_ in CRACKS) > .012 else None
        add(join(rv, 'rivets'), 2000, 1.8)
        e = f(a0[:, 0] * sx, t[:, 0], .0105); e[:, 0] += wig * np.exp(-ys ** 2 / .03); add(bead(e, lambda k: .0030 + .0012 * math.sin(k * 60 + sx), gold, 8), 1000)
    # Iron staples hold the split shut.
    st = []
    for y, tl in ((.150, .1), (.092, -.12), (.050, .1), (-.050, -.10), (-.098, .14), (-.150, -.05)):
        w = .30 + .06 * math.sin(y * 90); P_ = [f(np.array(sg * w * k), f.at(np.array(y + tl * .05 * sg * k)), o_) for sg, k, o_ in ((-1, 1, -.004), (-1, 1, .017), (-1, .55, .0235), (0, 0, .0215), (1, .55, .0235), (1, 1, .017), (1, 1, -.004))]; st.append(bead(curve(P_, 7), lambda k: .0040, steel, 8, 'staple', .8))
    add(join(st, 'staples'), 1500, 2)
    a = np.linspace(-.42, .42, 14); Y = np.linspace(-.175, .175, 70)[:, None]; add(sheet(f(np.broadcast_to(a, (70, 14)) * (.25 + .45 * np.exp(-(Y / .11) ** 2)), np.broadcast_to(f.at(Y), (70, 14)), -.0085), glow, 'shine'), 600, .6, kind='glow')
    a = np.linspace(-math.pi, math.pi, 50, endpoint=False); T = np.linspace(.4, 7.9, 30)[:, None]; add(sheet(f(np.broadcast_to(a, (30, 50)), np.broadcast_to(T, (30, 50)), -.0150), dark, 'lining', True), 600, .6)
    for sx in (1, -1):
        for (y0_, y1_, a1_, w_) in CRACKS: k_ = np.linspace(.02, .99, 60); a_ = k_ * a1_; yc = y0_ + (y1_ - y0_) * k_ ** .85 + .0035 * np.sin(a_ * 23 + y0_ * 90); w__ = w_ * np.sqrt(1 - k_ ** 2) + .0015; vv = np.linspace(-1, 1, 3)[:, None]; add(sheet(f(np.broadcast_to(a_ * sx, (3, 60)), f.at(yc + vv * w__), .0005), glow, 'crack'), 300, .6, kind='glow')
        # A gunwale for a brow: heavy timber-thick bronze that drops to the split and climbs to the roots of the coral.
        k_ = np.linspace(0, 1, 60); a_ = .035 + 1.62 * k_; C = f(a_ * sx, f.at(.030 + .078 * k_ ** .9), .0165 - .006 * k_); W = [(.0125 * (1 - .45 * x) * min(1, .55 + 3 * x), .0100 * (1 - .4 * x) * min(1, .55 + 3 * x)) for x in k_]; add(blade(C, W, np.full(60, .0070) * (1 - .4 * k_), f.normal(a_ * sx, f.at(.030 + .078 * k_ ** .9)) + A3(0, -.35, 0), gold, 'gunwale'), 1100, 2)
    # The stem of the boat: a keel over the crown and down the back.
    t = np.linspace(6.1, 7.7, 24); cr = np.r_[f(np.zeros(24), t, .003), f(np.full(24, math.pi), t[::-1], .003), f(np.full(60, math.pi), np.linspace(6.0, .4, 60), .009)]; cr = curve(cr[::6], 8); add(bead(cr, lambda x: .0095 * (.6 + .4 * math.sin(math.pi * min(1, .1 + x))), steel, 10, 'keel', .75), 900, 1.8)
    # Black coral has rooted in the temples and grown up into antlers.
    tips = []
    def grow(P0, d, L, r, depth, R_, segs, lean):
        n = max(5, int(L / .012)); P = [np.array(P0)]; d = unit(d)
        for i in range(n):
            k = i / n; d = unit(d + lean * .055 + R_.normal(0, .085, 3) + A3(0, .050 * (1 - k), 0)); P.append(P[-1] + d * L / n)
            if depth and i in (int(n * .30), int(n * .52), int(n * .74)): s_ = unit(np.cross(d, R_.normal(0, 1, 3))); out_ = unit(d * .75 + unit(s_ * .55 + A3(np.sign(P0[0]) * .55, .35, -.10)) * .95); grow(P[-1], out_, L * (.62 - .16 * k) * R_.uniform(.8, 1.15), r * (1 - .52 * k) * .74, depth - 1, R_, segs, lean * .4 + A3(0, .5, 0))
        P = np.array(P); segs.append((P, r)); tips.append(P[-1])
    segs = []; roots = []
    for sx, seed, L in ((1, 11, .44), (-1, 23, .40)):
        R_ = np.random.default_rng(seed); a_ = np.array(sx * 1.55); p = f(a_, f.at(np.array(.085)), -.004); n_ = f.normal(a_, f.at(np.array(.085))); roots.append(p); grow(p, unit(n_ * 1.0 + A3(0, .30, -.15)), L, .0205, 2, R_, segs, A3(sx * .42, .62, -.36)); p = f(a_, f.at(np.array(.040)), -.004); grow(p, unit(n_ + A3(0, .10, -.45)), L * .48, .0120, 1, R_, segs, A3(sx * .8, .30, -.5)); a_ = np.array(sx * 2.5); p = f(a_, f.at(np.array(.130)), -.004); grow(p, unit(f.normal(a_, f.at(np.array(.130))) + A3(0, .8, 0)), L * .62, .0125, 1, R_, segs, A3(sx * .22, .8, -.45))
    os_ = [bead(P, (lambda k, r=r: r * (1 - k) ** .72 + .0016), None, 8) for P, r in segs]; co = join(os_, 'coral'); co.data.materials.clear(); co.data.materials.append(coral); mod(co, 'REMESH', mode='VOXEL', voxel_size=.0024); mod(co, 'SMOOTH', iterations=4, factor=.5); q = verts(co); inflate(co, .0016 * noise3(q, 60, 3) + .0011 * noise3(q, 160, 5)); q = verts(co); T_ = np.array(tips); dt = np.min(np.linalg.norm(q[:, None, :] - T_[None], axis=2), axis=1) if len(q) < 40000 else np.concatenate([np.min(np.linalg.norm(c[:, None, :] - T_[None], axis=2), axis=1) for c in np.array_split(q, len(q) // 20000 + 1)])
    for nm, w in (('tip', .95 * (1 - ss(dt, .004, .050)) ** 1.4), ('salt', .3 * ss(noise3(q, 30, 8), .25, .6) * (1 - ss(q[:, 1], .10, .30)))): at_ = co.data.attributes.new(nm, 'FLOAT', 'POINT'); at_.data.foreach_set('value', w.astype(np.float32))
    act(co); bpy.ops.object.shade_smooth(); add(co, 13000, 1.05)
    # Barnacles crowd the roots of the coral and the shaded side of the seams.
    ba = []
    for i in range(120):
        sx = rg.choice([-1, 1]); a_ = sx * np.clip(rg.normal(1.55, .42), .5, 2.8); y = np.clip(rg.normal(.055, .050), -.14, .17)
        if i > 84: a_ = sx * rg.uniform(.45, 1.5); y = rg.normal(-.135, .022)
        t_ = f.at(np.array(y)); r = rg.uniform(.0035, .0095); ba.append(barnacle(f(np.array(a_), t_, .006), f.normal(np.array(a_), t_), r, shell, rg))
    add(join(ba, 'barnacles'), 4200, 1.5)
    # Chains hang from the rim like a wet beard.
    links = []
    for i, a_ in enumerate(np.linspace(-1.25, 1.25, 11)):
        p = f(np.array(a_), f.at(np.array(-.160 + .045 * abs(a_))), .006); L = int(5 + 5 * math.cos(a_) + rg.integers(0, 3))
        for j in range(L): links.append(link_(p + A3(0, -.0150 * j - .006, 0) + unit(A3(p[0], 0, .10)) * (.0025 * j), j % 2 * math.pi / 2 + a_, .0105, .0021, steel))
    add(join(links, 'chains'), 5200, 1.1, hang=True)
    return out, dict(form=f)
def barnacle(p, n, r, m, rg):
    h = r * rg.uniform(.8, 1.3); K = 14; V = []; ph = rg.uniform(0, 6); fr = frame(p, unit(np.asarray(n) + rg.normal(0, .18, 3)))
    for rr, y in ((1, -.2), (.96, .08), (.74, .62), (.52, 1.0), (.42, 1.0), (.30, .55), (0.02, .40)):
        for i in range(K): q = 2 * math.pi * i / K; w = r * rr * (1 + .11 * math.sin(q * 6 + ph)); V.append(np.array(fr @ Vec((w * math.cos(q), h * y, w * math.sin(q)))))
    return obj('barnacle', V, [(j * K + i, j * K + (i + 1) % K, (j + 1) * K + (i + 1) % K, (j + 1) * K + i) for j in range(6) for i in range(K)], m)
def link_(p, turn, L, r, m):
    q = np.linspace(0, 2 * math.pi, 14); c, s = math.cos(turn), math.sin(turn); P = np.array([[.0062 * math.cos(a) * c, L * math.sin(a), .0062 * math.cos(a) * s] for a in q]) + p; return bead(np.r_[P, P[1:2]], r, m, 6, 'link')

if __name__ == '__main__':
    who, path = sys.argv[1:3]; az = [float(x) for x in sys.argv[3:]] or [30.]; parts, _ = dict(ivara=ivara, warden=warden)[who](metals(who)); print('parts', len(parts), 'points', sum(len(p[0].data.vertices) for p in parts), flush=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .26, .27, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; s.view_settings.view_transform = 'AgX'
    def light(d, e, c_, an): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = c_; l.angle = an; o = link(bpy.data.objects.new('l', l)); o.rotation_euler = Vec(d).to_track_quat('Z', 'Y').to_euler()
    light(A3(.91, .19, -.42), 7, (1, .6, .38), .02); light(A3(-.3, .8, 1), 2.2, (.75, .7, 1), 1.0)
    at = A3(0, .07 if who == 'ivara' else .12, -.07); dist_ = 1.5 if who == 'ivara' else 2.0
    for i, a_ in enumerate(az):
        c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); a = math.radians(a_); o.location = Vec(at + A3(math.sin(a) * dist_, .10, math.cos(a) * dist_)); z = unit(np.array(o.location) - at); x = unit(np.cross(A3(0, 1, 0), z)); y = np.cross(z, x); o.matrix_world = Mat(((x[0], y[0], z[0], o.location[0]), (x[1], y[1], z[1], o.location[1]), (x[2], y[2], z[2], o.location[2]), (0, 0, 0, 1))); c.angle = math.radians(24); s.camera = o; s.render.resolution_x = s.render.resolution_y = 620; s.render.filepath = f'{path}_{i}.png'; bpy.ops.render.render(write_still=True)
