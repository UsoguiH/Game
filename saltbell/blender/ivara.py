"""Both fighters. Ivara Senn, the old bell-diver, and (SALTBELL_WHO=warden) the Netwarden. Usage: ivara.py preview|bake [size] [views]
Built in a neutral pose with a skeleton, so animate.py can move him.
Body: MakeHuman base mesh, targets (CC0). Garments, collar, rope, weapons and hair are made here, the helmets in helms.py, the plate in armour.py."""
import sys, os, math, json, time, random
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'tools')]
import mh
from kit import *
from scipy.spatial import cKDTree
MODE = sys.argv[1]; WHO = os.environ.get('SALTBELL_WHO', 'ivara'); FOE = WHO == 'warden'          # Both share one skeleton, so one set of clips fits both.
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
OUT = os.environ.get('SALTBELL_OUT', './raw')
A3 = lambda *v: np.array(v, float)
def unit(v): return np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)

# ------------------------------------------------------------------ body: old, broad, hard
P = 'macrodetails/'; E_ = 'expression/units/caucasian/'
T = {P + 'caucasian-male-old': .52, P + 'caucasian-male-young': .22, P + 'african-male-old': .10, P + 'african-male-young': .04, P + 'asian-male-old': .08, P + 'asian-male-young': .04,
     P + 'universal-male-old-maxmuscle-averageweight': .42, P + 'universal-male-old-averagemuscle-averageweight': .20, P + 'universal-male-young-maxmuscle-averageweight': .20, P + 'universal-male-young-maxmuscle-minweight': .18,
     }
def ok(n):
    for s in ('l', 'r') if '*' in n else ('',):
        for d in ('left', 'right') if '@' in n else ('',):
            if not os.path.exists(mh.D + 'targets/' + n.replace('*', s).replace('@', d) + '.target'): return False
    return True
for n in list(T):
    if not ok(n): print('missing target', n); del T[n]
Bv, F, GR = mh.base(); V = mh.shape(T)
GRIP = {'.L': mh.curl(V, '.L', 1), '.R': mh.curl(V, '.R', 1)}; J = mh.joints(V); WB = mh.weights()
bodyF = [f for f, g in zip(F, GR) if g == 'body']; bi = np.unique(np.concatenate([np.array(f) for f in bodyF]))
TALL = 1.85; SC = TALL / (V[bi][:, 1].max() - V[bi][:, 1].min()); off = A3(0, V[bi][:, 1].min(), 0)
V = (V - off) * SC; J = {b: (p - off) * SC for b, p in J.items()}
for g in GRIP.values(): g['pos'] = (g['pos'] - off) * SC

# ------------------------------------------------------------------ pose by linear blend skinning
def between(a, b): a, b = unit(a), unit(b); ax = np.cross(a, b); s = np.linalg.norm(ax); return np.eye(3) if s < 1e-6 else mh.rot(ax, math.atan2(s, a @ b))
def yrot(d): return mh.rot(A3(0, 1, 0), math.radians(d))
RO = {b: np.eye(3) for b in mh.BN}; JP = {}
hip = J['hips'] + A3(0, -.004, 0)
SP = {'spine1': (0, 0, 0), 'spine2': (0, 0, 0), 'spine3': (0, 0, 0), 'neck': (2, 0, 0), 'head': (-2, 0, 0)}
JP['hips'] = hip
def child(b): p = mh.PAR[b]; return JP[p] + RO[p] @ (J[b] - J[p])
for b in ('spine1', 'spine2', 'spine3', 'neck', 'head'):
    x, y, z = SP[b]; JP[b] = child(b); RO[b] = RO[mh.PAR[b]] @ mh.rot(A3(1, 0, 0), math.radians(x)) @ yrot(y) @ mh.rot(A3(0, 0, 1), math.radians(z))
def ik(root, mid, end, target, pole):
    a = JP[root]; l1, l2 = np.linalg.norm(J[mid] - J[root]), np.linalg.norm(J[end] - J[mid]); d = target - a; D = min(np.linalg.norm(d), (l1 + l2) * .9985); d = unit(d); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0, l1 * l1 - x * x)); s = unit(pole - d * (pole @ d)); k = a + d * x + s * h; e = a + d * D
    RO[root] = between(J[mid] - J[root], k - a); RO[mid] = between(RO[root] @ (J[end] - J[mid]), e - k) @ RO[root]; JP[mid] = k; JP[end] = e
POLE_AT = A3(1.4, 0, 0); POLE_DIR = A3(0, 1, 0)      # The glaive is modelled upright beside him and moved by its own bone.
for s, sx in (('.L', 1), ('.R', -1)):
    JP['shoulder' + s] = child('shoulder' + s); RO['shoulder' + s] = RO['spine3'] @ mh.rot(A3(0, 0, 1), math.radians(-4 * sx)); JP['uparm' + s] = child('uparm' + s)
    JP['thigh' + s] = child('thigh' + s)
for s, sx in (('.L', 1), ('.R', -1)):
    arm = np.linalg.norm(J['foarm' + s] - J['uparm' + s]) + np.linalg.norm(J['hand' + s] - J['foarm' + s]); a = math.radians(38)
    ik('uparm' + s, 'foarm' + s, 'hand' + s, JP['uparm' + s] + A3(sx * math.sin(a), -math.cos(a), .10) * arm * .985, A3(sx * .15, 0, -1))
    RO['hand' + s] = between(RO['foarm' + s] @ (J['hand' + s] - J['foarm' + s]), JP['hand' + s] - JP['foarm' + s]) @ RO['foarm' + s]
for s, tx, tz, yaw in (('.L', .125, -.01, 9), ('.R', -.125, -.01, -9)):
    ank = A3(tx, J['foot' + s][1], tz); ik('thigh' + s, 'shin' + s, 'foot' + s, ank, A3(math.sin(math.radians(yaw)), 0, 1)); RO['foot' + s] = yrot(yaw); JP['toe' + s] = JP['foot' + s] + RO['foot' + s] @ (J['toe' + s] - J['foot' + s]); RO['toe' + s] = RO['foot' + s]
    # Twist the leg with the foot so the knee and toe agree.
    for b in ('thigh' + s, 'shin' + s): ax = unit(JP['foot' + s] - JP['thigh' + s]); RO[b] = mh.rot(-ax, math.radians(yaw * .6)) @ RO[b]
Vp = np.zeros_like(V)
for i, b in enumerate(mh.BN):
    if b not in JP: JP[b] = child(b)
    Vp += WB[:, i:i + 1] * ((V - J[b]) @ RO[b].T + JP[b])
Vm = Vp; J0 = J; J = JP; drop = Vm[bi][:, 1].min(); Vm[:, 1] -= drop; J = JP = {b: p - A3(0, drop, 0) for b, p in JP.items()}
if FOE:          # Starved: every part of him drawn in toward its bone, but the bones where they were.
    CH = [('hips', 'spine1'), ('spine1', 'spine2'), ('spine2', 'spine3'), ('spine3', 'neck'), ('neck', 'head')] + [(a_ + s_, b_ + s_) for s_ in ('.L', '.R') for a_, b_ in (('shoulder', 'uparm'), ('uparm', 'foarm'), ('foarm', 'hand'), ('thigh', 'shin'), ('shin', 'foot'))]; near = np.full(len(Vm), 9.); core = Vm.copy()
    for a_, b_ in CH: d_ = J[b_] - J[a_]; u_ = np.clip((Vm - J[a_]) @ d_ / (d_ @ d_), 0, 1)[:, None]; p_ = J[a_] + d_ * u_; l_ = np.linalg.norm(Vm - p_, axis=1); m_ = l_ < near; near[m_] = l_[m_]; core[m_] = p_[m_]
    KEEP = np.array([dict(hand=0., foot=0., toe=0., head=0., neck=.6, hips=.6, spine1=.9, spine2=.8, spine3=.55, shoulder=.5).get(b.split('.')[0], 1.) for b in mh.BN]); Vm = Vm + (core - Vm) * (.27 * (WB @ KEEP))[:, None]
GRIPS = {g_: dict(pos=(RO['hand' + g_].T @ ((JP['hand' + g_] + RO['hand' + g_] @ (GRIP[g_]['pos'] - J0['hand' + g_])) - JP['hand' + g_])).tolist(), dir=GRIP[g_]['dir'].tolist(), palm=GRIP[g_]['palm'].tolist()) for g_ in GRIP}
dom = WB.argmax(1); BI = {b: i for i, b in enumerate(mh.BN)}
def isb(f, *names): return mh.BN[dom[f[0]]].split('.')[0] in names
def sideof(f): return mh.BN[dom[f[0]]][-2:]
def ce(f): return Vm[f].mean(0)
tights = [f for f, g in zip(F, GR) if g == 'helper-tights']
full, _ = grab(Vm, bodyF, lambda f: True, None, 'fullbody'); full.hide_render = True
col, _ = grab(Vm, tights, lambda f: True, None, 'collider'); inflate(col, -.003); col.hide_render = True
nk, hj, s3 = J['neck'], J['head'], J['spine3']; wy = J['spine1'][1] + .035; rest = V    # `rest` keeps the unposed positions, for selecting by region.
def limb(b, t, r=.11, n=12):
    a = J[b]; c = J[{'uparm': 'foarm', 'foarm': 'hand', 'thigh': 'shin', 'shin': 'foot'}[b[:-2]] + b[-2:]]; ax = c - a; m = frame(a + ax * t, ax); return [np.array(m @ Vec((r * math.cos(q), 0, r * math.sin(q)))) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def along(p, b): a = J[b]; c = J[{'uparm': 'foarm', 'foarm': 'hand', 'thigh': 'shin', 'shin': 'foot'}[b[:-2]] + b[-2:]]; ax = c - a; return (p - a) @ ax / (ax @ ax)

# ------------------------------------------------------------------ materials
SALT = (.36, .33, .305)
coatm = mat('coat', (.165, .054, .019), 'rough_linen', 5, .56, wear=(.44, .185, .075), wearr=(.535, .625), blot=(.026, .010, .009), dirt=(.05, .022, .014), dirta=.85, bump=.42, val=1.55, noise_s=6, attr=[('wet', (.030, .010, .009)), ('salt', SALT)])
under = mat('under', (.052, .055, .066), 'denim_fabric', 5, .92, blot=(.05, .052, .065), bump=.45, val=1.5, attr=[('salt', SALT)])
bootm = mat('boot', (.050, .037, .031), 'fabric_leather_02', 5, .66, wear=(.26, .17, .11), wearr=(.53, .61), blot=(.035, .025, .02), bump=.5, val=1.6, attr=[('salt', SALT)])
beltm = mat('belt', (.070, .042, .028), 'fabric_leather_01', 5, .5, wear=(.20, .125, .075), wearr=(.53, .6), blot=(.05, .03, .02), bump=.5, val=1.5)
brass = mat('brass', (.120, .072, .040), None, 4, .46, 1, wear=(.62, .38, .18), wearr=(.535, .62), blot=(.070, .085, .062), dirt=(.030, .070, .058), dirta=.96, bump=.3, rough2=.2, noise_s=9)
iron_ = mat('iron', (.30, .29, .29), 'rusty_metal_02', 3, .42, 1, wear=(.78, .77, .74), wearr=(.515, .57), blot=(.20, .10, .055), bump=.35, val=1.3, rough2=.2)
edge = mat('edge', (.66, .66, .65), None, 3, .22, 1, wear=(.95, .95, .92), wearr=(.51, .56), blot=(.40, .37, .34), bump=.12, noise_s=30)
lead = mat('lead', (.13, .133, .142), None, 3, .55, .8, wear=(.5, .5, .5), wearr=(.52, .58), blot=(.14, .145, .15), bump=.4, noise_s=20)
ropem = mat('rope', (.27, .205, .135), 'rough_linen', 9, .95, blot=(.15, .105, .066), dirt=(.045, .028, .018), dirta=.9, bump=.5, val=1.35)
ash = mat('ash', (.42, .30, .19), 'weathered_planks', 3, .6, wear=(.55, .42, .28), wearr=(.54, .62), blot=(.20, .13, .08), bump=.3, val=1.7, stretch=(3, .5, 3), noise_s=12)
if FOE:
    bootm = mat('boot', (.022, .024, .024), 'fabric_leather_02', 5, .42, wear=(.12, .11, .09), wearr=(.53, .61), blot=(.016, .022, .019), bump=.5, val=1.6, attr=[('salt', (.20, .21, .19))]); lead = mat('lead', (.050, .054, .055), None, 3, .5, .9, wear=(.30, .31, .31), wearr=(.52, .58), blot=(.060, .075, .066), bump=.4, noise_s=20)
    coatm = mat('drowned', (.060, .072, .066), 'rough_linen', 5, .42, wear=(.17, .19, .17), wearr=(.535, .62), blot=(.022, .034, .030), dirt=(.01, .02, .018), dirta=.85, bump=.5, val=1.5, noise_s=6, attr=[('wet', (.018, .026, .024)), ('salt', (.26, .29, .27))])
    brass = mat('oldgold', (.15, .125, .075), None, 4, .48, 1, wear=(.62, .47, .26), wearr=(.535, .61), blot=(.060, .130, .105), dirt=(.020, .060, .050), dirta=.95, bump=.25, rough2=.24, noise_s=14)
    ropem = mat('tarred', (.075, .080, .062), 'rough_linen', 9, .72, blot=(.035, .050, .040), dirt=(.012, .016, .013), dirta=.9, bump=.5, val=1.35)
    sailm = mat('sail', (.105, .115, .098), 'rough_linen', 4, .60, blot=(.040, .056, .046), dirt=(.012, .018, .015), dirta=.8, bump=.45, val=1.5, attr=[('wet', (.026, .036, .032)), ('salt', (.30, .31, .28))])
    plate = mat('plate', (.20, .115, .070), 'rusty_metal_02', 3, .55, 1, wear=(.48, .44, .38), wearr=(.53, .60), blot=(.055, .080, .066), bump=.5, val=1.4, rough2=.3)
glass = mat('glass', (.98, .62, .22), None, 1, .12, 0, dirta=0, bump=0)
def attr(o, name, w): a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(w, 0, 1).astype(np.float32))
def ss(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)

# ------------------------------------------------------------------ head frame, helmet and gloves
import helms, armour
eyes_ = {s_: Vm[np.unique(np.concatenate([np.array(f) for f, g in zip(F, GR) if g == f'helper-{s_}-eye']))] for s_ in 'lr'}; eL, eR = ((e.max(0) + e.min(0)) / 2 for e in (eyes_['l'], eyes_['r']))
Hx = unit(eL - eR); Hc = (eL + eR) / 2; Hz = unit(RO['head'] @ A3(0, 0, 1)); Hz = unit(Hz - Hx * (Hz @ Hx)); Hy = np.cross(Hz, Hx)      # Head frame: x to her left, y up, z out of the face.
def HI(x, y, z): return Hc + Hx * x + Hy * y + Hz * z
hd, _ = grab(Vm, bodyF, lambda f: isb(f, 'head', 'neck', 'spine3', 'shoulder') and ce(f)[1] > nk[1] - .10, under, 'head'); hd.hide_render = True          # Nobody sees it. The collar and the coat are fitted round it.
METAL = helms.metals(WHO); HM = Mat(np.r_[np.c_[Hx, Hy, Hz, Hc], [[0, 0, 0, 1]]].tolist()); helm_, HINFO = getattr(helms, WHO)(METAL)
if FOE: HM = HM @ Mat.Translation(Vec((0, .035, -.010))) @ Mat.Scale(1.04, 4)
else: HM = HM @ Mat.Translation(Vec((0, .012, -.004))) @ Mat.Scale(1.08, 4)
for o_, tris_, uv_, ex_ in helm_:
    xf(o_, HM); part(o_, 'hang' if ex_.get('hang') else 'head', tris_, uv_); PARTS[-1]['cage'] = .003; PARTS[-1]['exact'] = True
    if ex_.get('kind'): o_['kind'] = ex_['kind']
GLOVES = {}
for s in ('.L', '.R'):
    ha, _ = grab(Vm, bodyF, lambda f, s=s: isb(f, 'hand', 'foarm') and sideof(f) == s and along(ce(f), 'foarm' + s) > .72, bootm if not FOE else beltm, 'glove'); inflate(ha, .0022); mod(ha, 'SUBSURF', levels=2); q = verts(ha); inflate(ha, .0009 * noise3(q, 55, 2) + .0004 * noise3(q, 160, 5)); attr(ha, 'salt', .35 * ss(noise3(q, 40, 5), .15, .5)); GLOVES[s] = ha; part(ha, 'hand' + s, 3400, 1.3); PARTS[-1]['cage'] = .004

# ------------------------------------------------------------------ clothes
tr, _ = grab(Vm, tights, lambda f: isb(f, 'hips', 'thigh', 'shin', 'spine1') and ce(f)[1] < wy + .015 and (not isb(f, 'shin') or along(ce(f), 'shin' + sideof(f)) < .62), under, 'trousers'); inflate(tr, .012)
sb = J['shin.L'][1] - .10; cloth(tr, [col], lambda p: 1 if p[1] > wy - .03 or min(abs(along(p, 'shin.L') - .5) + (p[0] < 0), abs(along(p, 'shin.R') - .5) + (p[0] > 0)) < .09 else 0, -.14, 24, 1); mod(tr, 'SUBSURF', levels=1)
q = verts(tr); attr(tr, 'salt', (ss(-q[:, 1], -.62, -.36) * .3 + .10) * ss(noise3(q, 16, 3) + .6 * noise3(q, 60, 4), .05, .5) * ss(-q[:, 1], -.75, -.45)); part(tr, 'body', 5200)
def wrist(p): return max(along(p, 'foarm.L') if p[0] > 0 else -9, along(p, 'foarm.R') if p[0] < 0 else -9)
ja, _ = grab(Vm, tights, lambda f: not isb(f, 'shin', 'foot', 'toe', 'hand', 'head') and ce(f)[1] > wy - .075 and (not isb(f, 'foarm') or along(ce(f), 'foarm' + sideof(f)) < .93), coatm, 'coat'); inflate(ja, .022)
cloth(ja, [col], lambda p: 1 if (abs(p[0]) < .24 and abs(p[1] - wy) < .035) or (.80 < wrist(p) and np.linalg.norm(p - s3) > .3) or p[1] > nk[1] - .03 else 0, -.17, 30, 1, stiff=15, bend=1.1); mod(ja, 'SUBSURF', levels=1)
# Canvas bridges hollows, so relax the chest and lift it clear of the body again.
g = ja.vertex_groups.new(name='chest'); q = verts(ja); w = ss(q[:, 2], s3[2] - .02, s3[2] + .05) * ss(q[:, 1], wy + .05, wy + .14) * (1 - ss(q[:, 1], nk[1] - .06, nk[1])) * (1 - ss(np.abs(q[:, 0]), .13, .19))
for i in np.where(w > .01)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
mod(ja, 'SMOOTH', iterations=60, factor=.5, vertex_group='chest'); q = verts(ja); BCO = bvh([col])
for i in range(len(q)):
    c, n, _, _ = BCO.find_nearest(Vec(q[i])); gap = (q[i] - np.array(c)) @ np.array(n)
    if gap < .014: q[i] += np.array(n) * (.014 - gap)
setv(ja, q); mod(ja, 'SMOOTH', iterations=3, factor=.4); q = verts(ja); inflate(ja, .0014 * noise3(q, 30, 9)); attr(ja, 'wet', .45 * ss(noise3(q, 4.5, 2), .05, .4)); attr(ja, 'salt', .34 * ss(noise3(q, 17, 5) + .9 * noise3(q, 75, 6), .40, .95)); ja['kind'] = 'cloth'; part(ja, 'coat', 9000, 1.05)

# The skirt of the coat: open at the front, vented behind, caught by the wind.
WIND = unit(A3(-.62, .06, -.80)); NU, NV = 100, 52; hem = .30
def trunk(o):      # The jacket without its sleeves: things worn at the waist must not catch on an arm.
    P_ = verts(o); return BVHTree.FromPolygons([Vec(p) for p in P_], [list(f.vertices) for f in o.data.polygons if (lambda c: abs(c[0] - hip[0]) < .235 or c[1] > nk[1] - .25)(P_[list(f.vertices)].mean(0))])
BC0 = trunk(ja); SV = []; yt = wy + .022; BH = [None]
for j in range(NV + 1):
    k = j / NV; y = yt - k * (yt - hem)
    for i in range(NU + 1):
        a = math.radians(24) + (2 * math.pi - math.radians(48)) * i / NU; d = A3(math.sin(a), 0, math.cos(a)); c = A3(hip[0], y, hip[2] - .005)
        rx, rz = .185 + .165 * k ** .9, .135 + .185 * k ** .9; r = 1 / math.sqrt((d[0] / rx) ** 2 + (d[2] / rz) ** 2); r += (.012 + .035 * k) * math.sin(a * 9 + 1) * k ** .5
        t = BC0.ray_cast(Vec(c + d * .5), Vec(-d), .5)      # Start on the jacket itself, then flare.
        if t[0] is not None and k < .2: near = .5 - t[3] + .010; r = near + (max(r, near) - near) * ss(k, .02, .2)
        SV.append(c + d * r)
SF = [(j * (NU + 1) + i, (j + 1) * (NU + 1) + i, (j + 1) * (NU + 1) + i + 1, j * (NU + 1) + i + 1) for j in range(NV) for i in range(NU) if not (j > NV * .42 and i == NU // 2)]
sk = obj('skirt', SV, SF, coatm); g = sk.vertex_groups.new(name='pin'); g.add([i for i in range((NU + 1) * 2)], 1, 'REPLACE')
if 'COLLISION' not in [m.type for m in tr.modifiers]: tr.modifiers.new('col', 'COLLISION'); tr.collision.thickness_outer = .006; tr.collision.cloth_friction = 12
s = bpy.context.scene; s.gravity = (0, -9.8, 0); s.frame_start = 1; s.frame_end = 64
CACHE = f'{OUT}/skirt_rest.npy'      # Delete this file to simulate the skirt again.
if os.path.exists(CACHE) and len(np.load(CACHE)) == len(SV): setv(sk, np.load(CACHE)); tr.modifiers.clear()
else:
    t1 = time.time()
    bpy.ops.object.effector_add(type='WIND'); wf = bpy.context.object; wf.rotation_euler = Vec(WIND).to_track_quat('Z', 'Y').to_euler(); wf.field.strength = 60; wf.field.noise = 1.0; wf.field.flow = .4
    m = sk.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 5; c.mass = .42; c.tension_stiffness = c.compression_stiffness = 26; c.shear_stiffness = 14; c.bending_stiffness = 1.6; c.vertex_group_mass = 'pin'; c.air_damping = 1.2
    m.collision_settings.distance_min = .006; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .006; m.point_cache.frame_end = 64
    for fr in range(1, 65): s.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(sk.evaluated_get(dg)); sk.modifiers.clear(); sk.data = me; me.materials.clear(); me.materials.append(coatm); s.frame_set(1); bpy.data.objects.remove(wf); tr.modifiers.clear()
    np.save(CACHE, verts(sk)); print('skirt simulated', round(time.time() - t1), flush=True)
me = sk.data
q = verts(sk); assert np.isfinite(q).all(); print('skirt hem', q[:, 1].min().round(3), 'reach', q.min(0).round(2), q.max(0).round(2)); flat = np.array(SV); k = (yt - flat[:, 1]) / (yt - hem)
kd = cKDTree(verts(sk))
if FOE:          # Rotted into rags from the knee down.
    bm = __import__('bmesh').new(); bm.from_mesh(sk.data); bm.faces.ensure_lookup_table(); __import__('bmesh').ops.delete(bm, geom=[bm.faces[n_] for n_, f_ in enumerate(SF) if (lambda j, i: j / NV > .60 + .30 * math.sin(i * .9) * math.sin(i * .37 + 1) + .12 * math.sin(i * 2.3))(*divmod(f_[0], NU + 1))], context='FACES'); bm.to_mesh(sk.data); bm.free()
mod(sk, 'SMOOTH', iterations=2, factor=.4); mod(sk, 'SOLIDIFY', thickness=.0055, offset=0); mod(sk, 'SUBSURF', levels=1); q = verts(sk); kk = k[kd.query(q)[1]]
tide = .80 + .06 * noise3(q, 6, 3); attr(sk, 'wet', .85 * ss(kk, tide - .02, tide + .05) + .3 * ss(noise3(q, 4, 2), .1, .4)); attr(sk, 'salt', .95 * np.exp(-((kk - tide + .035) / .022) ** 2) * ss(noise3(q, 35, 4), -.25, .15) + .7 * np.exp(-((kk - tide + .12) / .012) ** 2) * ss(noise3(q, 30, 8), 0, .3) + .20 * ss(noise3(q, 17, 5) + .9 * noise3(q, 75, 6), .45, .95))
sk['kind'] = 'cloth'; sk['wind'] = 1; part(sk, 'skirt', 9000, 1.05); PARTS[-1]['cage'] = .006
BC = bvh([ja, tr, hd]); BA = bvh([ja]); JT = trunk(ja)
class Two:      # Nearest of the jacket and the skirt.
    def __init__(s, *b): s.b = b
    def find_nearest(s, p): return min((b.find_nearest(p) for b in s.b), key=lambda h: h[3])
    def ray_cast(s, *a): h = [x for x in (b.ray_cast(*a) for b in s.b) if x[0] is not None]; return min(h, key=lambda x: x[3]) if h else (None,) * 4
BW = Two(JT, bvh([sk]))
def front(x, y, side=1, B=None):      # First cloth met when walking straight in from the front or the back.
    h_ = (B or bvh([ja])).ray_cast(Vec((x, y, s3[2] + .5 * side)), Vec((0, 0, -side)), .8); return A3(x, y, h_[0][2] + .004 * side) if h_[0] is not None else (print('no cloth at', x, y), None)[1]

# Storm collar turned up behind the brass, belt of lead weights, straps.
def ring(c, r, h, n=16, ax=(0, 1, 0)): m = frame(c, ax); return [np.array(m @ Vec((r * math.cos(a), 0, h * math.sin(a)))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
wc = A3(hip[0], wy, hip[2]); wa = np.linspace(0, 2 * math.pi, 72, endpoint=False); wd_ = [A3(math.sin(a), 0, math.cos(a)) for a in wa]
wr_ = np.max([[(lambda h: .6 - h[3] if h[0] is not None else 0)(BW.ray_cast(Vec(wc + d * .6 + A3(0, dy, 0)), Vec(-d), .6)) for d in wd_] for dy in (-.025, 0, .025)], axis=0)
for _ in range(14): wr_ = np.maximum(wr_ * .5 + .25 * (np.roll(wr_, 1) + np.roll(wr_, -1)), wr_ - .0015)
WF = BVHTree.FromPolygons([Vec(wc + d * r_ + A3(0, dy, 0)) for dy in (-.06, .06) for d, r_ in zip(wd_, wr_)], [(i, (i + 1) % 72, 72 + (i + 1) % 72, 72 + i) for i in range(72)])
O = [strap([wc + wd_[i] * wr_[i] for i in range(0, 72, 4)], .062, .008, beltm, WF, closed=True, n=5, off=.004)]
for t in (.30, .88):
    for sd in ('.L', '.R'): O.append(strap(limb('shin' + sd, t + .28 if t < .5 else .60, .12), .022, .005, beltm, bvh([tr]), closed=True, n=5)) if t < .5 else None
BJ = JT; zf = s3[2] + .4; yc = nk[1] - .150
CX = (hip[0] + s3[0]) / 2
def line(x, y0, y1, side):      # Points down the cloth, skipping any height where there is none.
    P_ = [front(x(i / 6), y0 + (y1 - y0) * i / 6, side, BJ) for i in range(7)]; return [p for p in P_ if p is not None]
O.append(strap(line(lambda t: CX + .012, wy + .03, yc, 1), .046, .006, coatm, BJ, n=6, off=.003))
for sx in (1, -1):
    O.append(strap(line(lambda t: CX + sx * .095, wy + .02, nk[1] - .125, 1), .030, .006, beltm, BJ, n=6, off=.003)); O.append(strap(line(lambda t: CX + sx * (.03 + .085 * t), wy + .02, nk[1] - .110, -1), .030, .006, beltm, BJ, n=6, off=.003))
part(join([o for o in O if o], 'belts'), 'body', 3200); BB = bvh([O[0]]); W = []
def onto(p, B=BB): c, n, _, _ = B.find_nearest(Vec(p)); return np.array(c), np.array(n)
for a in (58, 88, 118, 242, 272, 302):
    d = A3(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); c, n = onto(A3(hip[0], wy, hip[2]) + d * .32); n = unit(A3(n[0], 0, n[2])); n = n if n @ d > 0 else -n; W.append(box((0, 0, 0), (.062, .088, .030), lead, .009, frame(c + n * .014, (0, 1, 0), n)))
part(join(W, 'weights'), 'hips', 900); W = []
c, n = onto(A3(hip[0], wy, hip[2] + .4)); W += [box((0, 0, 0), (.075, .066, .010), brass, .004, frame(c + n * .008, (0, 1, 0), n)), box((0, 0, 0), (.046, .040, .016), beltm, .003, frame(c + n * .009, (0, 1, 0), n))]

for y in np.linspace(wy + .06, yc - .03, 4):
    if front(CX + .012, y, 1, BJ) is None: continue
    c, n = onto(front(CX + .012, y, 1, BJ), BJ); W.append(tube([c + n * .013 + A3(sx * .020, .002 * sx, 0) for sx in (-1, 0, 1)], lambda t: .0062 * (1 - .5 * abs(2 * t - 1) ** 3), brass, 12, 4)); W.append(tube([c + n * .010 + A3(sx * .030, 0, -.002) for sx in (-1, 0, 1)], .0026, ropem, 8, 4))
for sx in (1, -1): c, n = onto(front(CX + sx * .095, wy + .11, 1, BJ), BJ); W += [box((0, 0, 0), (.040, .030, .008), brass, .003, frame(c + n * .010, (0, 1, 0), n)), box((0, 0, 0), (.026, .016, .011), beltm, .002, frame(c + n * .010, (0, 1, 0), n))]

# ------------------------------------------------------------------ diving collar
CN = nk + A3(0, -.012, .012); CA = unit(RO['spine3'] @ A3(0, 1, .13)); mC = frame(CN, CA); rows = []; na = 96
IL = mC.inverted()
if not FOE:
  act(ja); bm = __import__('bmesh').new(); bm.from_mesh(ja.data); __import__('bmesh').ops.delete(bm, geom=[f for f in bm.faces if (lambda L: math.hypot(L.x / 1.09, L.z / .88) < .150 and L.y > -.12)(IL @ f.calc_center_median())], context='FACES'); bm.to_mesh(ja.data); bm.free(); BC = bvh([ja, tr, hd])
if not FOE:
  prof = [(.092, .045), (.098, .050), (.100, .040), (.100, .012), (.106, .004), (.125, -.012), (.150, -.034), (.176, -.062), (.198, -.096), (.210, -.128), (.214, -.140), (.219, -.142), (.219, -.150), (.211, -.150)]; prof = [(r if r <= .106 else .106 + (r - .106) * .66, y if y > 0 else y * .84) for r, y in prof]
  CV = []; dents = [(1.2, 9, .055, .012), (2.5, 6, .05, .009), (4.4, 8, .06, .013), (5.4, 6, .04, .008), (.3, 8, .05, .008)]
  for j, (r, y) in enumerate(prof):
      w = np.clip((r - .10) / .11, 0, 1)
      for i in range(na):
          a = 2 * math.pi * i / na; ca, sa = math.cos(a), math.sin(a); rx = r * (1 + .11 * w); rz = r * (1 - .13 * w); yy = y + w * (.052 * abs(ca) ** 1.6) - w * .035 * max(0, sa) ** 2 * (1 if j > 5 else 0); p = np.array(mC @ Vec((rx * ca, yy, rz * sa)))
          if 7 < j < 12:
              c, nn, _, _ = BC.find_nearest(Vec(p)); gap = (p - np.array(c)) @ np.array(nn)
              if gap < .010: p = p + np.array(nn) * (.010 - gap)
          CV.append(p)
  CF = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(len(prof) - 1) for i in range(na)]
  cl = obj('collar', CV, CF, brass); act(cl); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); mod(cl, 'SUBSURF', levels=2); BJ = bvh([ja])
  for it in range(4):
      q = verts(cl); ok_ = [(lambda L: math.hypot(L.x, L.z) > .150)(IL @ Vec(v)) for v in q]
      for i in range(len(q)):
          c, n, _, dist = BJ.find_nearest(Vec(q[i])); n = np.array(n); gap = (q[i] - np.array(c)) @ n
          if dist < .06 and gap < .011 and ok_[i]: q[i] += n * (.011 - gap)
      setv(cl, q)
      mod(cl, 'SMOOTH', iterations=(9, 7, 6, 6)[it], factor=.5)
  q = verts(cl); L = np.array([mC.inverted() @ Vec(p) for p in q]); dd = np.zeros(len(q))
  for a, j, rad, dep in dents: r, y = prof[min(j, 8)]; c = A3(r * 1.12 * math.cos(a), y + .02, r * .95 * math.sin(a)); dd -= dep * np.exp(-(np.linalg.norm(L - c, axis=1) / (rad * .62)) ** 2)
  inflate(cl, dd + .0010 * noise3(q, 22, 3) + .0004 * noise3(q, 70, 5)); mod(cl, 'SOLIDIFY', thickness=.004, offset=-1); act(cl); bpy.ops.object.shade_smooth_by_angle(angle=.9); B2 = bvh([cl]); part(cl, 'spine3', 6500, 1.5); PARTS[-1]['cage'] = .005
  for i in range(12):      # Studs and wing nuts around the flange.
      a = 2 * math.pi * (i + .5) / 12; r, y = prof[8]; p = np.array(mC @ Vec((r * 1.17 * math.cos(a), y + .04 * abs(math.cos(a)), r * .9 * math.sin(a)))); c, n = onto(p, B2); n = n if n @ (c - CN) > 0 else -n; fr = frame(c + n * .001, n)
      W += [lathe([(0, .017), (.0045, .016), (.0045, .008), (.0095, .008), (.0105, .005), (.0105, 0)], brass, 14, fr), box((0, .012, 0), (.026, .007, .004), brass, .0018, fr @ Mat.Rotation(i * 1.3, 4, 'Y'))]
  part(join(W, 'studs'), 'fittings', 3000, 1.2); W = []
  # The coat's own collar, turned up behind the brass.
  CV2 = []; nu, nv = 56, 9
  for j in range(nv + 1):
      k = j / nv
      for i in range(nu + 1):
          a = math.radians(-142) + math.radians(284) * i / nu; open_ = abs(i / nu * 2 - 1); r_ = .122 + .050 * k ** 1.4 + .020 * open_ ** 3 * k; hgt = -.030 + (.150 - .050 * open_ ** 4) * k; CV2.append(np.array(mC @ Vec((r_ * 1.10 * math.sin(a), hgt + .004 * math.sin(a * 5) * k, -r_ * .98 * math.cos(a)))))
  sc_ = obj('storm', CV2, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], coatm); mod(sc_, 'SOLIDIFY', thickness=.008, offset=0); mod(sc_, 'SUBSURF', levels=2); q = verts(sc_); inflate(sc_, .0016 * noise3(q, 30, 4) + .0008 * noise3(q, 80, 5)); attr(sc_, 'wet', np.zeros(len(q))); attr(sc_, 'salt', .30 * ss(noise3(q, 22, 5) + .8 * noise3(q, 75, 6), .35, .9)); sc_['kind'] = 'cloth'
  part(sc_, 'spine3', 2200)
if FOE: part(join(W, 'studs'), 'fittings', 1500, 1.2); W = []
# Quilted pad between brass and neck, and the shirt neck.
pad = [tube([p for p in ring(CN + CA * y, r, r * .98, 16, CA)] + [ring(CN + CA * y, r, r * .98, 16, CA)[0]], lambda t, i=i: .013 * (1 + .12 * math.sin(t * 60 + i)), under, 12, 5) for i, (y, r) in enumerate(((.040, .078), (.022, .084), (.004, .088)))]; pd = join(pad, 'pad'); attr(pd, 'salt', .3 * ss(noise3(verts(pd), 40, 2), .1, .5)); part(pd, 'spine3', 1500)

# ------------------------------------------------------------------ rope around the forearms, gloves are bare skin
def ropeobj(Pp, r, m, strands=3, twist=52, seg=15):
    Pp = np.array(Pp); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]; VV = []; FF = []; up = None; n = len(Pp)
    for i, p in enumerate(Pp):
        t = unit(Pp[min(i + 1, n - 1)] - Pp[max(i - 1, 0)]); up = np.cross(t, [.2, 1, .1]) if up is None else up; up = unit(up - t * (up @ t)); s_ = np.cross(t, up)
        for k in range(seg): a = 2 * math.pi * k / seg; rr = r * (.80 + .26 * abs(math.cos(strands * .5 * (a + L[i] * twist)))); VV.append(p + rr * (math.cos(a) * up + math.sin(a) * s_))
    for i in range(n - 1):
        for k in range(seg): FF.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    return obj('rope', VV, FF, m)
for sd in () if FOE else ('.L', '.R'):
    a0, c0 = J['foarm' + sd], J['hand' + sd]; ax = c0 - a0; fr = frame((0, 0, 0), ax); turns = 13; R_ = []; r = .0066; rr = random.Random(ord(sd[1]))
    for lay, (t0, t1, tn, off) in enumerate(((.30, .97, turns, .004), (.80, .40, 2.2, .015))):
        pts = []
        for i in range(int(tn * 34)):
            q_ = i / (tn * 34); an = 2 * math.pi * tn * q_ + lay; c = a0 + ax * (t0 + (t1 - t0) * q_ + .010 * math.sin(an * .9 + lay)); d = np.array(fr @ Vec((math.cos(an), 0, math.sin(an)))); hit = BC.ray_cast(Vec(c + d * .14), Vec(-d), .14)
            hb = bvh([GLOVES[sd]]) if i == 0 else hb; h2 = hb.ray_cast(Vec(c + d * .14), Vec(-d), .14); D = max([0.026] + [.14 - x[3] for x in (hit, h2) if x[0] is not None]); pts.append((c, d, D))
        Ds = np.array([x[2] for x in pts])
        for _ in range(10): Ds = np.convolve(np.pad(Ds, 3, mode='edge'), np.ones(7) / 7, 'valid')
        R_.append(ropeobj([c + d * (D_ + off) for (c, d, _), D_ in zip(pts, Ds)], r, ropem))
    part(join(R_, 'wrap'), 'foarm' + sd, 5200, 1.1); PARTS[-1]['cage'] = .004

# Boots: heavy, blunt, with a welted sole.
for sd in ('.L', '.R'):
    fr = RO['foot' + sd]; bo, _ = grab(Vm, bodyF, lambda f, sd=sd: isb(f, 'foot', 'toe', 'shin') and sideof(f) == sd and (not isb(f, 'shin') or along(ce(f), 'shin' + sd) > .50), bootm, 'boot'); inflate(bo, .013); act(bo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.fill_holes(sides=0); bpy.ops.object.mode_set(mode='OBJECT')
    mod(bo, 'REMESH', mode='VOXEL', voxel_size=.006); mod(bo, 'SMOOTH', iterations=24, factor=.5); inflate(bo, .009); q = verts(bo); loc = (q - J['foot' + sd]) @ fr; toe = ss(loc[:, 2], .06, .13); q[:, 1] += toe * .012 * ss(q[:, 1], .02, .05); q[:, 1] = np.maximum(q[:, 1], .012); setv(bo, q)
    an = ss(q[:, 1], .10, .16) * (1 - ss(q[:, 1], .24, .32)); inflate(bo, an * .0045 * np.sin(q[:, 1] * 150 + 2.2 * noise3(q, 12, 3)) + .0012 * noise3(q, 28, 6)); q = verts(bo); line = .105 + .018 * noise3(q, 13, 2)
    attr(bo, 'salt', .62 * np.exp(-((q[:, 1] - line) / .009) ** 2) * ss(noise3(q, 45, 3), -.3, .1) + .6 * np.exp(-((q[:, 1] - line - .035) / .006) ** 2) * ss(noise3(q, 40, 7), -.05, .25) + .35 * ss(noise3(q, 25, 9), .15, .5)); part(bo, 'body', 3600)
    low = q[q[:, 1] < .05]; loc = (low - J['foot' + sd]) @ fr; z0, z1 = loc[:, 2].min() - .005, loc[:, 2].max() + .006; SVv = []; n = 40
    for y in (0, .004, .021, .024):
        for i in range(n):
            a = 2 * math.pi * i / n; z = (z0 + z1) / 2 + (z1 - z0) / 2 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .8; near = loc[np.abs(loc[:, 2] - z) < .02]; x0, x1 = (near[:, 0].min(), near[:, 0].max()) if len(near) else (-.02, .02); e = (1 - abs(math.sin(a)) ** 5) ; x = (x0 + x1) / 2 + ((x1 - x0) / 2 + .005) * np.sign(math.cos(a)) * abs(math.cos(a)) ** .55 * (1 if y in (.004, .021) else .97); SVv.append(J['foot' + sd] * A3(1, 0, 1) + fr @ A3(x, 0, z) + A3(0, y, 0))
    so = obj('sole', SVv, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))], bootm); act(so); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=.7); attr(so, 'salt', np.full(len(SVv), .12)); part(so, 'body', 320)

# ------------------------------------------------------------------ boarding glaive, forged from an anchor fluke
Gm = frame(POLE_AT, POLE_DIR, A3(0, 0, 1)); GL = 2.02      # Shaft runs along local y; the blade's flat faces local x.
sh = tube([(.0022 * math.sin(y * 5), y, .002 * math.sin(y * 3.1)) for y in np.linspace(.03, 1.62, 26)], lambda t: .0165 * (1 + .04 * math.sin(t * 37)), ash, 16, 3, 'shaft'); gl = [xf(sh, Gm)]; part(gl[0], 'weapon', 1100)
def blade():
    """Cross-sections along a curve: thick back, ground edge, a barbed hook behind."""
    spine = catm([(-.012, 1.50), (-.016, 1.62), (-.020, 1.76), (-.012, 1.90), (.020, 2.03), (.085, 2.14)]); edgec = catm([(.020, 1.50), (.060, 1.57), (.098, 1.68), (.112, 1.80), (.108, 1.94), (.0865, 2.142)]); VV = []; n = len(spine)
    for i in range(n):
        b, e = spine[i], edgec[i]; t = i / (n - 1); th = .0085 * (1 - .75 * t ** 1.5); d = e - b
        for u_, w in ((0, .62), (.06, 1), (.45, .92), (.70, .55), (1, .02), (.70, -.55), (.45, -.92), (.06, -1), (0, -.62)): p = b + d * u_; VV.append((th * w, p[1], p[0]))
    K = 9; return VV, [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n - 1) for k in range(K)] + [tuple(range(K))[::-1], tuple(range((n - 1) * K, n * K))]
def catm(P_): return np.array([p[:2] for p in spline([A3(*p, 0) for p in P_], 9)])
BVv, BFf = blade(); bl = obj('blade', BVv, BFf, iron_); bl.data.materials.append(edge); bl.data.polygons.foreach_set('material_index', [1 if len(f) == 4 and min(f) % 9 in (3, 4) else 0 for f in BFf]); act(bl); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); mod(bl, 'SUBSURF', subdivision_type='SIMPLE', levels=3); q = verts(bl); q[:, 0] += (.0010 * noise3(q, 38, 3) + .0006 * noise3(q, 110, 5)) * np.sign(q[:, 0]) * ss(np.abs(q[:, 0]), .0008, .004); setv(bl, q); bpy.ops.object.shade_smooth_by_angle(angle=.35)
hk = [tube([(0, 1.60, -.012), (0, 1.665, -.050), (0, 1.655, -.105), (0, 1.590, -.135), (0, 1.535, -.128)], lambda t: .0115 * (1 - t) ** .6 + .0012, iron_, 12, 8), lathe([(.0175, 1.46), (.0225, 1.465), (.0225, 1.50), (.0195, 1.51), (.0195, 1.565), (.0225, 1.575), (.0225, 1.60), (.015, 1.61)], iron_, 24), lathe([(0, 0), (.006, .004), (.0165, .05), (.0205, .06), (.0205, .12), (.0175, .125)], iron_, 24)]
if FOE:          # A gaff: long pole, spike and a wide hook.
    bpy.data.objects.remove(bl); bl = lathe([(0, 2.16), (.006, 2.08), (.013, 1.86), (.016, 1.70), (.017, 1.58), (0, 1.58)], iron_, 20); hk[0] = tube([(0, 1.60, -.012), (0, 1.74, -.075), (0, 1.80, -.165), (0, 1.72, -.235), (0, 1.60, -.232)], lambda t: .0125 * (1 - t) ** .6 + .0014, iron_, 12, 8)
xf(bl, Gm); part(bl, 'weapon', 4200, 1.6); PARTS[-1]['cage'] = .003; g_ = join(hk, 'head'); xf(g_, Gm); part(g_, 'weapon', 1500, 1.6); PARTS[-1]['cage'] = .003
wr = []
for y0, y1, tn in ((1.40, 1.465, 7), (.98, 1.10, 13), (.52, .60, 9)): wr.append(ropeobj([(.0205 * math.cos(a), y0 + (y1 - y0) * i / (tn * 22), .0205 * math.sin(a)) for i in range(int(tn * 22)) for a in [2 * math.pi * i / 22]], .0048, ropem, twist=70, seg=10))
wr = join(wr, 'bind'); xf(wr, Gm); part(wr, 'weapon', 3000); PARTS[-1]['cage'] = .003

# ------------------------------------------------------------------ lantern at the hip: the one warm light she owns
c, n = onto(A3(hip[0] + .10, wy - .02, hip[2] + .4)); n = unit(A3(n[0], 0, n[2])); lp_ = c + n * .062 + A3(0, -.125, 0); fr = Mat.Translation(Vec(lp_)) @ Mat.Rotation(.10, 4, 'Z'); LN = [lathe([(0, -.052), (.036, -.052), (.040, -.047), (.040, -.036), (.034, -.030)], brass, 28, fr), lathe([(.034, .030), (.040, .034), (.038, .042), (.022, .056), (.012, .060), (.012, .068), (0, .070)], brass, 28, fr)]
for a in np.linspace(0, 2 * math.pi, 5, endpoint=False): LN.append(tube([np.array(fr @ Vec((.036 * math.cos(a), y, .036 * math.sin(a)))) for y in (-.034, 0, .034)], .0023, brass, 8, 3))
LN.append(tube([np.array(fr @ Vec(p)) for p in ((-.030, .045, 0), (-.028, .085, 0), (0, .104, 0), (.028, .085, 0), (.030, .045, 0))], .0022, brass, 8, 6)); LN = join(LN, 'lantern'); gls = lathe([(.029, -.031), (.031, -.012), (.031, .014), (.027, .031)], glass, 24, fr); gls['kind'] = 'glow'; LAMP = lp_
if FOE: bpy.data.objects.remove(LN); bpy.data.objects.remove(gls)
else: part(LN, 'hips', 1500); part(gls, 'hips', 180)

# ------------------------------------------------------------------ plate, and what each of them drags behind
WAIST = A3(hip[0], wy, hip[2]); BTS = dict(coat=bvh([ja]), leg=bvh([tr] + [p['hi'] for p in PARTS if p['hi'].name.startswith('boot')]), skirt=Two(JT, bvh([sk])), trunk=JT); EXTRA = dict(waist=WAIST, neck=nk); CAPE = None
def fit(d):
    o = d['o']; part(o, d['w'], d['tris'], d['uv']); PARTS[-1]['cage'] = d.get('cage', .005); PARTS[-1]['exact'] = True
    for k in ('kind', 'plate', 'thin'):
        if d.get(k): o[k] = d[k]
for d in getattr(armour, WHO)(J, METAL, BTS, EXTRA): fit(d)
if FOE:
    # Three turns of tarred hawser where another man would wear a collar, with a hook or two still in it.
    BT = bvh([PARTS[[p['hi'].name for p in PARTS].index('breast')]['hi'], ja]); R_ = []
    for i, (y, rx, rz, tilt, r) in enumerate(((-.052, .180, .145, .05, .0200), (-.018, .148, .122, -.04, .0190), (.014, .118, .104, .06, .0175))):
        a = np.linspace(0, 2 * math.pi, 150); P_ = np.stack([nk[0] + rx * np.sin(a), nk[1] + y + .05 * np.abs(np.cos(a)) ** 1.0 * (i < 1) * -.4 + tilt * .25 * np.sin(a + i), nk[2] - .012 + rz * np.cos(a)], -1)
        for j in range(150):
            c_, n_, _, d_ = BT.find_nearest(Vec(P_[j])); n_ = np.array(n_); gap = (P_[j] - np.array(c_)) @ n_
            if gap < r + .002 and d_ < .08: P_[j] += n_ * (r + .002 - gap)
        for _ in range(4): P_[1:-1] = P_[1:-1] * .5 + .25 * (P_[:-2] + P_[2:])
        P_[-1] = P_[0]; R_.append(ropeobj(P_, r, ropem, 3, 26, 21))
    part(join(R_, 'hawser'), 'spine3', 4200, 1.1); PARTS[-1]['cage'] = .005; PARTS[-1]['exact'] = True
    parts_, CAPE = armour.cape(J, EXTRA, sailm, ropem, lead)
    for d in parts_: fit(d)

# ------------------------------------------------------------------ the mane: long white strands set in the comb of the helm
HAIR = []; rg = np.random.default_rng(7)
def lock(p0, d0, n0, L, w, white, seg=9, stray=.10):
    """One card. It leaves the comb the way it was set, then bends to its own weight and to the wind."""
    b = 0; tile = rg.integers(0, 8); rnd = rg.random(); d = unit(d0 + rg.normal(0, stray, 3)); P_ = [np.array(p0, float)]; D_ = [d]; side0 = unit(np.cross(d, n0))
    for i in range(seg):
        k = (i + 1) / seg; d = unit(d + A3(0, -1, 0) * (.20 + .34 * k) + WIND * .10 + rg.normal(0, stray * .22, 3)); q = P_[-1] + d * L / seg
        h = BM_.find_nearest(Vec(q)); nn = np.array(h[1]); gap = (q - np.array(h[0])) @ nn; need = .012 + .020 * k
        if h[3] < .10 and gap < need: q = q + nn * (need - gap); d = unit(q - P_[-1])
        P_.append(q); D_.append(d)
    V_, U_, C_, N_, F_ = [], [], [], [], []; roll = rg.normal(0, .5)
    for i in range(seg + 1):
        k = i / seg; up = unit(np.cross(side0, D_[i])); sd_ = unit(np.cross(D_[i], up)); sd_ = unit(sd_ + up * roll); w_ = w * (.55 + .6 * math.sin(math.pi * min(1, .15 + k * .75))) * (1 - .55 * k ** 3)
        for sg in (-1, 1): V_.append(P_[i] + sd_ * sg * w_ / 2); U_.append(((tile + (sg + 1) / 2) / 8, k)); C_.append((white, k, rnd)); N_.append(unit(-up * np.sign(-up @ (P_[i] - HI(0, .02, -.08)) or 1) * -1 + sd_ * sg * .4))
        if i < seg: a = b + i * 2; F_ += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    return dict(v=np.array(V_), f=np.array(F_), uv=np.array(U_), c=np.array(C_), n=np.array(N_))
if FOE: MANE = 0
else:
    BM_ = bvh([p['hi'] for p in PARTS if p['hi'].name.split('.')[0] in ('skull', 'lame', 'storm', 'collar', 'coat') and (p['w'] != 'spine3' or True)][:14]); comb_ = np.array([np.array(HM @ Vec(p)) for p in HINFO['comb']]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(comb_, axis=0), axis=1))]; L_ /= L_[-1]; MANE = 900; got = []
    for i in range(MANE):
        k = .16 + .82 * rg.random(); p = np.array([np.interp(k, L_, comb_[:, j]) for j in range(3)]); t = unit(np.array([np.interp(min(1, k + .02), L_, comb_[:, j]) - np.interp(max(0, k - .02), L_, comb_[:, j]) for j in range(3)])); n_ = unit(np.cross(Hx, t)); n_ = n_ if n_ @ (p - HI(0, .0, -.09)) > 0 else -n_; s_ = rg.normal(0, 1); d_ = unit(t * (.75 + .3 * k) + n_ * (.80 - .45 * k) * rg.uniform(.4, 1.1) + Hx * .085 * s_)
        got.append(lock(p + Hx * .004 * s_, d_, n_, rg.uniform(.30, .56) * (1 - .25 * k), rg.uniform(.007, .015), np.clip(.80 + rg.normal(0, .16) - .25 * (rg.random() < .12), 0, 1), stray=.045 if i % 9 else .13))
    n0 = np.cumsum([0] + [len(g['v']) for g in got]); HAIR = [dict(v=np.concatenate([g['v'] for g in got]), f=np.concatenate([g['f'] + n0[i] for i, g in enumerate(got)]), uv=np.concatenate([g['uv'] for g in got]), c=np.concatenate([g['c'] for g in got]), n=np.concatenate([g['n'] for g in got]))]
print('mane', MANE, 'parts', len(PARTS), 'triangles asked', sum(p['tris'] for p in PARTS), flush=True)

def hairmesh():
    m = bpy.data.materials.new('hairprev'); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; b = N_['Principled BSDF']; at_ = N_.new('ShaderNodeAttribute'); at_.attribute_name = 'white'; mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.020, .017, .016, 1); mx.inputs[7].default_value = (.46, .45, .44, 1); nt.links.new(at_.outputs['Fac'], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; os_ = []
    uv = N_.new('ShaderNodeUVMap'); uv.uv_map = 'card'; sp = N_.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sp.inputs[0]); mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 72; nt.links.new(sp.outputs[0], mu.inputs[0]); fr = N_.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = .5; nt.links.new(mu.outputs[0], fr.inputs[0]); gt = N_.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .20; nt.links.new(fr.outputs[0], gt.inputs[0]); nt.links.new(gt.outputs[0], b.inputs['Alpha'])
    for h_ in HAIR:
        o = obj('hair', h_['v'], h_['f'], m); os_.append(o); attr(o, 'white', h_['c'][:, 0]); u = o.data.uv_layers.new(name='card'); u.data.foreach_set('uv', h_['uv'][h_['f'].ravel()].ravel())
    return os_
s = bpy.context.scene; s.frame_set(1)
if MODE == 'preview':
    full.hide_render = col.hide_render = True
    for p in PARTS: p['hi'].hide_render = False
    [hairmesh() for _ in [0] if HAIR]; sc = s; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .26, .27, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.view_settings.view_transform = 'AgX'
    def light(d, e, c_, an): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = c_; l.angle = an; o = link(bpy.data.objects.new('l', l)); o.rotation_euler = Vec(d).to_track_quat('Z', 'Y').to_euler()
    light(A3(.91, .19, -.42), 7, (1, .6, .38), .02); light(A3(-.2, .9, 1), .7, (.75, .7, 1), 1.5)
    gr_ = obj('ground', [(-6, 0, -6), (6, 0, -6), (6, 0, 6), (-6, 0, 6)], [(3, 2, 1, 0)], under)
    def shot(name, at, dist_, az, h_, fov, rx, ry):
        c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); a = math.radians(az); o.location = at + A3(math.sin(a) * dist_, h_, math.cos(a) * dist_); 
        z = unit(np.array(o.location) - at); x = unit(np.cross(A3(0, 1, 0), z)); y = np.cross(z, x); o.matrix_world = Mat(((x[0], y[0], z[0], o.location[0]), (x[1], y[1], z[1], o.location[1]), (x[2], y[2], z[2], o.location[2]), (0, 0, 0, 1))); c.angle = math.radians(fov); sc.camera = o; sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = f'{OUT}/ivara_{name}.png'; bpy.ops.render.render(write_still=True)
    want = sys.argv[3].split(',') if len(sys.argv) > 3 else ['full', 'face']
    if 'full' in want: shot('full', A3(0, 1.10, 0), 4.6, 32, .15, 32, 760, 1000)
    if 'face' in want: shot('face', HI(0, -.005, -.05), 1.05, 30, .02, 20, 900, 1000)
    if 'side' in want: shot('side', HI(0, -.005, -.07), 1.05, 95, .02, 21, 800, 900)
    if 'front' in want: shot('front', HI(0, -.005, -.05), 1.05, 0, .0, 20, 800, 900)
    if 'chest' in want: shot('chest', A3(-.05, 1.40, 0), 2.2, 38, .1, 20, 760, 760)
    if 'blade' in want: shot('blade', POLE_AT + POLE_DIR * 1.75, 2.2, 38, .1, 24, 760, 760)
    if 'back' in want: shot('back', A3(0, 1.10, 0), 4.6, 212, .15, 32, 760, 1000)
    sys.exit()

# ------------------------------------------------------------------ bake high to low and export one GLB
t0 = time.time(); s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; los = []; THIN = .50 if FOE else .72
for p in PARTS: p['tris'] = p['tris'] if p['hi'].get('thin') else int(p['tris'] * (.76 if p.get('exact') else THIN))
for i, p in enumerate(PARTS):
    h = p['hi']; h.modifiers.clear(); lo = h.copy(); lo.data = h.data.copy(); link(lo); lo.name = f'lo{i}'; mod(lo, 'TRIANGULATE'); mod(lo, 'WELD', merge_threshold=1e-5); n = len(lo.data.polygons)
    if n > p['tris']: mod(lo, 'DECIMATE', ratio=p['tris'] / n)
    lo.data.materials.clear(); p['lo'] = lo; los.append(lo); lo.data.polygons.foreach_set('use_smooth', [True] * len(lo.data.polygons))
    try: act(lo); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception: pass
    for a in [a.name for a in lo.data.attributes if a.name in ('wet', 'salt', 'tip')]: lo.data.attributes.remove(lo.data.attributes[a])
    while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
    lo.data.uv_layers.new(name='uv'); k = h.get('kind', ''); q = verts(lo); n = len(q); mk = np.zeros((n, 3)); mk[:, 0] = .25 if k == 'glow' else 0; mk[:, 1] = 1.0 if k == 'cloth' else 0; mk[:, 2] = ss(wy - q[:, 1], .10, .70) if h.get('wind') else 0
    at = lo.data.attributes.new('_MASK', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', mk.ravel().astype(np.float32))
    setv(lo, verts(lo) * p['uvs'])
bpy.ops.object.select_all(action='DESELECT')
for l in los: l.select_set(True)
bpy.context.view_layer.objects.active = los[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=.0012, area_weight=.6); bpy.ops.object.mode_set(mode='OBJECT')
for p in PARTS: setv(p['lo'], verts(p['lo']) / p['uvs'])
print('tris', sum(len(l.data.polygons) for l in los), 'uv', round(time.time() - t0), flush=True)
bm_ = bpy.data.materials.new('bake'); bm_.use_nodes = True; tn = bm_.node_tree.nodes.new('ShaderNodeTexImage'); bm_.node_tree.nodes.active = tn
for l in los: l.data.materials.append(bm_)
# Parts that keep clear of each other share a bake: no ray from one can reach the other.
near_ = [verts(p['hi'])[::max(1, len(p['hi'].data.vertices) // 6000)] for p in PARTS]; tree_ = [cKDTree(a) for a in near_]; box_ = [(a.min(0), a.max(0)) for a in near_]; GROUPS = []
def clash(i, j): g_ = .030; return not (np.any(box_[i][0] - g_ > box_[j][1]) or np.any(box_[j][0] - g_ > box_[i][1])) and tree_[i].query(near_[j], distance_upper_bound=g_)[0].min() < g_
for i in sorted(range(len(PARTS)), key=lambda i: -len(near_[i])):
    for g in GROUPS:
        if PARTS[g[0]].get('cage', .008) == PARTS[i].get('cage', .008) and not any(clash(i, j) for j in g): g.append(i); break
    else: GROUPS.append([i])
print('bakes', len(GROUPS), 'for', len(PARTS), 'parts', flush=True); ONE = []
def merged(objs, name):
    cp = []
    for h in objs: o = h.copy(); o.data = o.data.copy(); link(o); cp.append(o)
    o = join(cp, name) if len(cp) > 1 else cp[0]; o.hide_render = True; return o
for g in GROUPS: ONE.append((merged([PARTS[i]['hi'] for i in g], 'bakehigh'), merged([PARTS[i]['lo'] for i in g], 'bakelow')))
for p in PARTS: p['hi'].hide_render = True; p['lo'].hide_render = True
I = {}; s.render.bake.use_selected_to_active = True; s.cycles.use_denoising = False
for k, ty, mo in (('c', 'EMIT', 1), ('o', 'EMIT', 2), ('n', 'NORMAL', 0)):
    im = bpy.data.images.new('iv' + k, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if k == 'c' else 'Non-Color'; im.generated_color = (.5, .5, 1, 1) if k == 'n' else (.1, .08, .06, 1); I[k] = im; tn.image = im; mode(mo); s.cycles.samples = 4 if k == 'n' else 2
    for g, (hi_, one_) in zip(GROUPS, ONE):
        bpy.ops.object.select_all(action='DESELECT'); hi_.hide_render = one_.hide_render = False; hi_.select_set(True); one_.select_set(True); bpy.context.view_layer.objects.active = one_; cg = PARTS[g[0]].get('cage', .008); bpy.ops.object.bake(type=ty, use_clear=False, use_selected_to_active=True, cage_extrusion=cg, max_ray_distance=cg * 2.5, margin=8); hi_.hide_render = one_.hide_render = True
    print('baked', k, round(time.time() - t0), flush=True)
for o in ONE: bpy.data.objects.remove(o[0]); bpy.data.objects.remove(o[1])
for p in PARTS: p['lo'].hide_render = False
for p in PARTS: p['hi'].hide_render = True
for i, p in enumerate(PARTS): p['n'] = len(p['lo'].data.vertices)
pid = np.concatenate([np.full(p['n'], i) for i, p in enumerate(PARTS)]); low = join(los, WHO); ao = bpy.data.images.new('ivao', SIZE // 2, SIZE // 2); ao.colorspace_settings.name = 'Non-Color'; tn.image = ao; s.cycles.samples = 24; act(low); s.world = s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance = .30; bpy.ops.object.bake(type='AO', use_selected_to_active=False, use_clear=True, margin=8); print('baked ao', round(time.time() - t0), flush=True)
from PIL import Image
def arr(im): a = np.zeros(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8)
orm = arr(I['o']); orm[:, :, 0] = np.array(Image.fromarray(arr(ao)).resize((SIZE, SIZE), 3))[:, :, 0]
for n_, a_ in (('color', arr(I['c'])), ('orm', orm), ('normal', arr(I['n']))): Image.fromarray(a_).save(f'{OUT}/{WHO}_{n_}.png')

# ------------------------------------------------------------------ skeleton, weights, expressions, export
COLS, ROWS = 10, 4; C2, R2 = (CAPE['cols'], CAPE['rows']) if FOE else (0, 0); BONES = list(mh.BN) + ['weapon'] + [f'skirt{c}_{k}' for c in range(COLS) for k in range(ROWS)] + [f'cape{c}_{k}' for c in range(C2) for k in range(R2)]; PARENT = [mh.PAR[b] for b in mh.BN] + [None] + [f'skirt{c}_{k - 1}' if k else 'hips' for c in range(COLS) for k in range(ROWS)] + [f'cape{c}_{k - 1}' if k else 'spine3' for c in range(C2) for k in range(R2)]
rest_sk = kd.data.reshape(NV + 1, NU + 1, 3) if len(kd.data) == (NV + 1) * (NU + 1) else None; assert rest_sk is not None
HEAD_ = {b: J[b] for b in mh.BN}; HEAD_['weapon'] = POLE_AT; TIPS = []
for c in range(COLS):
    i_ = round(c * NU / (COLS - 1))
    for k in range(ROWS): HEAD_[f'skirt{c}_{k}'] = rest_sk[round(k * NV / ROWS), i_]
    TIPS.append(rest_sk[NV, i_].tolist())
TIPS2 = []
for c in range(C2):
    i_ = round(c * CAPE['NU'] / (C2 - 1))
    for k in range(R2): HEAD_[f'cape{c}_{k}'] = CAPE['rest'][round(k * CAPE['NV'] / R2), i_]
    TIPS2.append(CAPE['rest'][CAPE['NV'], i_].tolist())
B_ = cKDTree(Vm[bi]); BW_ = WB[bi]; NB = len(BONES); IX = {b: i for i, b in enumerate(BONES)}
def near_body(q, allow=None, k=8):
    d, i_ = B_.query(q, k=k); w_ = 1 / (d + .004) ** 2; w_ /= w_.sum(1, keepdims=True); W_ = (BW_[i_] * w_[..., None]).sum(1)
    if allow: m_ = np.array([b.split('.')[0] in allow for b in mh.BN]); W_ = W_ * m_ + 1e-9 * m_
    out_ = np.zeros((len(q), NB)); out_[:, :len(mh.BN)] = W_ / W_.sum(1, keepdims=True); return out_
def carried(w, q):
    out_ = np.zeros((len(q), NB))
    if w == 'body': return near_body(q)
    if w == 'coat': return near_body(q, ('hips', 'spine1', 'spine2', 'spine3', 'neck', 'shoulder', 'uparm', 'foarm'), 12)
    if w == 'head': return near_body(q, ('spine3', 'neck', 'head'))
    if w == 'fittings': up_ = (q[:, 1] > nk[1] - .16)[:, None]; out_[:, IX['spine3']] = 1; return np.where(up_, out_, near_body(q, ('hips', 'spine1', 'spine2', 'spine3')))
    if w == 'hang': k_ = ss(HI(0, -.16, 0)[1] - q[:, 1], .0, .16) * .65; out_[:, IX['head']] = 1 - k_; out_[:, IX['spine3']] = k_; return out_
    if w == 'cape': return chains(q, cKDTree(CAPE['rest'].reshape(-1, 3)), CAPE['NU'], CAPE['NV'], C2, R2, len(mh.BN) + 1 + COLS * ROWS, 'spine3', .25)
    if w == 'skirt': return chains(q, kd, NU, NV, COLS, ROWS, len(mh.BN) + 1, 'hips', .55)
    out_[:, IX[w]] = 1; return out_
def chains(q, tree, nu_, nv_, cols, rows, first, root, hold):
        out_ = np.zeros((len(q), NB)); g_ = tree.query(q)[1]; col = (g_ % (nu_ + 1)) / nu_ * (cols - 1); t = (g_ // (nu_ + 1)) / nv_ * rows; c0 = np.minimum(col.astype(int), cols - 2); fc = col - c0; b_ = np.clip(t - .5, 0, rows - 1 - 1e-6); r0 = b_.astype(int); fr_ = b_ - r0; hp_ = 1 - ss(t, .05, hold)
        for dc, wc_ in ((0, 1 - fc), (1, fc)):
            for dr, wr__ in ((0, 1 - fr_), (1, fr_)): np.add.at(out_, (np.arange(len(q)), first + (c0 + dc) * rows + np.minimum(r0 + dr, rows - 1)), wc_ * wr__ * (1 - hp_))
        out_[:, IX[root]] += hp_; return out_
def four(W_): ix_ = np.argsort(-W_, 1)[:, :4]; w_ = np.take_along_axis(W_, ix_, 1); return ix_.astype(np.uint16), (w_ / w_.sum(1, keepdims=True)).astype(np.float32)
q = verts(low); Wm = np.zeros((len(q), NB)); PL = np.zeros(len(q))
for i, p in enumerate(PARTS): m_ = pid == i; Wm[m_] = carried(p['w'], q[m_]); PL[m_] = p['hi'].get('plate', 0)
me = low.data; me.calc_loop_triangles(); Tt = me.loop_triangles; tri = np.zeros(len(Tt) * 3, int); Tt.foreach_get('loops', tri); nl = len(me.loops); lv = np.zeros(nl, int); me.loops.foreach_get('vertex_index', lv); uv_ = np.zeros(nl * 2); me.uv_layers[0].uv.foreach_get('vector', uv_); uv_ = uv_.reshape(-1, 2); no = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); mk = np.zeros(len(q) * 3, np.float32); me.attributes['_MASK'].data.foreach_get('vector', mk); mk = mk.reshape(-1, 3); mk[:, 2] = PL
key = np.concatenate([lv[tri][:, None], np.round(uv_[tri] * 16384), np.round(no[tri] * 80)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); Lp = tri[first]; vi = lv[Lp]; jx, jw = four(Wm[vi]); f4 = lambda a: np.asarray(a, np.float32)
body = dict(v=f4(q[vi]), n=f4(no[Lp]), uv=f4(np.c_[uv_[Lp][:, 0], 1 - uv_[Lp][:, 1]]), mask=f4(mk[vi]), j=jx, w=jw, f=inv.ravel().astype(np.uint32))
# A light stand-in for shadows and speed, without the net, and with a cap in place of the strands.
sh = low.copy(); sh.data = low.data.copy(); link(sh); thin_ = np.isin(pid, [i for i, p in enumerate(PARTS) if p['hi'].get('thin')]); bm = __import__('bmesh').new(); bm.from_mesh(sh.data); bm.verts.ensure_lookup_table(); __import__('bmesh').ops.delete(bm, geom=[bm.verts[int(i)] for i in np.where(thin_)[0]], context='VERTS'); bm.to_mesh(sh.data); bm.free(); mod(sh, 'DECIMATE', ratio=min(1, 11000 / len(sh.data.polygons))); mod(sh, 'TRIANGULATE'); caps = [sh]
if HAIR:      # The strands as a few hundred of their own cards.
    h_ = HAIR[0]; some = np.concatenate([np.arange(i, i + 18) for i in range(0, len(h_['f']), 18 * 8)]); fs = h_['f'][some[some < len(h_['f'])]]; u_, inv_ = np.unique(fs, return_inverse=True); mid_ = h_['v'][u_]; caps.append(obj('cap', mid_, inv_.reshape(-1, 3), None))
qs_ = [verts(o) for o in caps]; ks = cKDTree(q); head_ = lambda a: (np.tile(np.array([IX['head'], 0, 0, 0], np.uint16), (len(a), 1)), np.tile(np.array([1, 0, 0, 0], np.float32), (len(a), 1))); sj = [four(Wm[ks.query(qs_[0])[1]])] + [head_(a) for a in qs_[1:]]; off_ = np.cumsum([0] + [len(a) for a in qs_]); sf = np.concatenate([np.array([[v + off_[i] for v in f.vertices] for f in o.data.polygons]) for i, o in enumerate(caps)]); pls = np.concatenate([PL[ks.query(qs_[0])[1]]] + [np.zeros(len(a)) for a in qs_[1:]])
shade = dict(v=f4(np.concatenate(qs_)), j=np.concatenate([a[0] for a in sj]), w=np.concatenate([a[1] for a in sj]), f=sf.ravel().astype(np.uint32), mask=f4(np.c_[pls * 0, pls * 0, pls])); OUTS = [('body', body), ('shade', shade)]
if HAIR:
    hv, hf = HAIR[0]['v'], HAIR[0]['f']; T_ = np.zeros_like(hv)
    for a_, b_ in ((hf[0::2, 1], hf[0::2, 2]), (hf[1::2, 0], hf[1::2, 2])): T_[a_] += hv[b_] - hv[a_]; T_[b_] += hv[b_] - hv[a_]
    T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; hj, hw = head_(hv); OUTS.append(('hair', dict(v=f4(hv), n=f4(HAIR[0]['n']), uv=f4(HAIR[0]['uv']), tint=f4(HAIR[0]['c']), along=f4(T_), j=hj, w=hw, f=hf.ravel().astype(np.uint32))))
np.savez(f'{OUT}/{WHO}.npz', **{f'{m_}__{k_}': a for m_, d_ in OUTS for k_, a in d_.items()})
json.dump(dict(bones=BONES, parent=PARENT, head=[np.asarray(HEAD_[b_]).tolist() for b_ in BONES], tips=TIPS, columns=COLS, rows=ROWS, faces=[], cape=dict(columns=C2, rows=R2, tips=TIPS2) if FOE else None, grips={g_[1]: dict(pos=(RO['hand' + g_] @ np.array(GRIPS[g_]['pos'])).tolist(), dir=(RO['hand' + g_] @ np.array(GRIPS[g_]['dir'])).tolist(), palm=(RO['hand' + g_] @ np.array(GRIPS[g_]['palm'])).tolist()) for g_ in GRIPS}, lamp=LAMP.tolist(), face=np.array(HM @ Vec((0, .0, .075))).tolist(), waist=float(wy), tall=TALL), open(f'{OUT}/{WHO}_rig.json', 'w'))
print('EXPORT', WHO, {m_: len(d_['f']) // 3 for m_, d_ in OUTS}, 'DONE', round(time.time() - t0))
