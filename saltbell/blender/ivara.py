"""Ivara Senn, standing still for the look test. Usage: ivara.py preview|bake [size]
Body: MakeHuman base mesh and targets (CC0). Garments, collar, rope, glaive and textures are made here."""
import sys, os, math, json, time, random
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import mh
from kit import *
from scipy.spatial import cKDTree
MODE = sys.argv[1]; SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
OUT = os.environ.get('SALTBELL_OUT', './raw')
A3 = lambda *v: np.array(v, float)
def unit(v): return np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)

# ------------------------------------------------------------------ body: lean, 41, weathered
P = 'macrodetails/'; E_ = 'expression/units/african/'
T = {P + 'african-female-young': .26, P + 'african-female-old': .12, P + 'caucasian-female-young': .24, P + 'caucasian-female-old': .12, P + 'asian-female-young': .2, P + 'asian-female-old': .06,
     P + 'universal-female-young-maxmuscle-minweight': .34, P + 'universal-female-young-averagemuscle-averageweight': .34, P + 'universal-female-old-averagemuscle-averageweight': .2, P + 'universal-female-old-maxmuscle-minweight': .12,
     'cheek/*-cheek-bones-incr': .55, 'cheek/*-cheek-volume-decr': .35, 'cheek/*-cheek-inner-decr': .2, 'chin/chin-width-decr': .15, 'chin/chin-prominent-incr': .15, 'nose/nose-hump-incr': .25, 'nose/nose-scale-depth-incr': .2,
     'eyes/*-eye-bag-incr': .5, 'mouth/mouth-laugh-lines-in': .8, 'mouth/mouth-angles-down': .15, 'head/head-age-incr': .32, 'neck/neck-scale-horiz-decr': .2, 'mouth/mouth-lowerlip-volume-incr': .35, 'mouth/mouth-upperlip-volume-incr': .3,
     E_ + 'eyebrows-@-down': .35, E_ + 'eye-@-slit': .12, E_ + 'mouth-compression': .25}
def ok(n):
    for s in ('l', 'r') if '*' in n else ('',):
        for d in ('left', 'right') if '@' in n else ('',):
            if not os.path.exists(mh.D + 'targets/' + n.replace('*', s).replace('@', d) + '.target'): return False
    return True
for n in list(T):
    if not ok(n): print('missing target', n); del T[n]
Bv, F, GR = mh.base(); V = mh.shape(T)
GRIP = {'.L': mh.curl(V, '.L', .45), '.R': mh.curl(V, '.R', 1)}; J = mh.joints(V); WB = mh.weights()
bodyF = [f for f, g in zip(F, GR) if g == 'body']; bi = np.unique(np.concatenate([np.array(f) for f in bodyF]))
SC = 1.74 / (V[bi][:, 1].max() - V[bi][:, 1].min()); off = A3(0, V[bi][:, 1].min(), 0)
V = (V - off) * SC; J = {b: (p - off) * SC for b, p in J.items()}
for g in GRIP.values(): g['pos'] = (g['pos'] - off) * SC

# ------------------------------------------------------------------ pose by linear blend skinning
def between(a, b): a, b = unit(a), unit(b); ax = np.cross(a, b); s = np.linalg.norm(ax); return np.eye(3) if s < 1e-6 else mh.rot(ax, math.atan2(s, a @ b))
def yrot(d): return mh.rot(A3(0, 1, 0), math.radians(d))
RO = {b: np.eye(3) for b in mh.BN}; JP = {}
hip = J['hips'] + A3(-.028, -.018, -.01)
RO['hips'] = mh.rot(A3(0, 0, 1), math.radians(2.5)) @ yrot(-6); SP = {'spine1': (0, 0, -1.5), 'spine2': (-2, -2, -2), 'spine3': (-3, -4, -1.0), 'neck': (6, 8, 1), 'head': (-2, 12, 2)}
JP['hips'] = hip
def child(b): p = mh.PAR[b]; return JP[p] + RO[p] @ (J[b] - J[p])
for b in ('spine1', 'spine2', 'spine3', 'neck', 'head'):
    x, y, z = SP[b]; JP[b] = child(b); RO[b] = RO[mh.PAR[b]] @ mh.rot(A3(1, 0, 0), math.radians(x)) @ yrot(y) @ mh.rot(A3(0, 0, 1), math.radians(z))
def ik(root, mid, end, target, pole):
    a = JP[root]; l1, l2 = np.linalg.norm(J[mid] - J[root]), np.linalg.norm(J[end] - J[mid]); d = target - a; D = min(np.linalg.norm(d), (l1 + l2) * .9985); d = unit(d); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0, l1 * l1 - x * x)); s = unit(pole - d * (pole @ d)); k = a + d * x + s * h; e = a + d * D
    RO[root] = between(J[mid] - J[root], k - a); RO[mid] = between(RO[root] @ (J[end] - J[mid]), e - k) @ RO[root]; JP[mid] = k; JP[end] = e
POLE_AT = A3(-.40, 0, .20); POLE_DIR = unit(A3(.035, 1, -.055))
for s, sx in (('.L', 1), ('.R', -1)):
    JP['shoulder' + s] = child('shoulder' + s); RO['shoulder' + s] = RO['spine3'] @ mh.rot(A3(0, 0, 1), math.radians((-5 if s == '.L' else -2) * 1)); JP['uparm' + s] = child('uparm' + s)
    JP['thigh' + s] = child('thigh' + s)
handL = A3(.335, .93, .10); gr = POLE_AT + POLE_DIR * 1.17
ik('uparm.L', 'foarm.L', 'hand.L', handL, A3(.35, -.1, -1))
RO['hand.L'] = between(RO['foarm.L'] @ (J['hand.L'] - J['foarm.L']), A3(-.12, -1, .22)) @ RO['foarm.L']
# Right hand closes on the shaft: solve the wrist so the fist sits on it.
RO['hand.R'] = np.eye(3); tgt = gr + A3(.03, -.02, -.09)
for _ in range(12):
    ik('uparm.R', 'foarm.R', 'hand.R', tgt, A3(-.55, -.9, -.35)); h0 = RO['foarm.R']; d = h0 @ GRIP['.R']['dir']; d = d if d @ POLE_DIR > 0 else -d; RO['hand.R'] = between(d, POLE_DIR) @ h0
    now = JP['hand.R'] + RO['hand.R'] @ (GRIP['.R']['pos'] - J['hand.R']); tgt = tgt + (gr - now) * .8
gripR = JP['hand.R'] + RO['hand.R'] @ (GRIP['.R']['pos'] - J['hand.R']); print('grip error', np.linalg.norm(gripR - gr))
for s, tx, tz, yaw in (('.L', .185, .15, 24), ('.R', -.125, -.075, -16)):
    ank = A3(tx, J['foot' + s][1], tz); ik('thigh' + s, 'shin' + s, 'foot' + s, ank, A3(math.sin(math.radians(yaw)), 0, 1)); RO['foot' + s] = yrot(yaw); JP['toe' + s] = JP['foot' + s] + RO['foot' + s] @ (J['toe' + s] - J['foot' + s]); RO['toe' + s] = RO['foot' + s]
    # Twist the leg with the foot so the knee and toe agree.
    for b in ('thigh' + s, 'shin' + s): ax = unit(JP['foot' + s] - JP['thigh' + s]); RO[b] = mh.rot(-ax, math.radians(yaw * .6)) @ RO[b]
Vp = np.zeros_like(V)
for i, b in enumerate(mh.BN):
    if b not in JP: JP[b] = child(b)
    Vp += WB[:, i:i + 1] * ((V - J[b]) @ RO[b].T + JP[b])
Vm = Vp; J0 = J; J = JP; Vm[:, 1] -= Vm[bi][:, 1].min()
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
SALT = (.60, .55, .50)
coatm = mat('coat', (.56, .175, .062), 'rough_linen', 5, .62, wear=(.64, .30, .15), wearr=(.525, .60), blot=(.26, .072, .032), dirt=(.05, .022, .014), dirta=.85, bump=.42, val=1.55, noise_s=6, attr=[('wet', (.13, .042, .024)), ('salt', SALT)])
under = mat('under', (.115, .125, .15), 'denim_fabric', 5, .92, blot=(.05, .052, .065), bump=.45, val=1.5, attr=[('salt', SALT)])
bootm = mat('boot', (.105, .072, .055), 'fabric_leather_02', 5, .66, wear=(.26, .17, .11), wearr=(.53, .61), blot=(.035, .025, .02), bump=.5, val=1.6, attr=[('salt', SALT)])
beltm = mat('belt', (.20, .115, .068), 'fabric_leather_01', 5, .5, wear=(.36, .23, .14), wearr=(.53, .6), blot=(.05, .03, .02), bump=.5, val=1.5)
brass = mat('brass', (.60, .36, .15), None, 4, .36, 1, wear=(.98, .68, .35), wearr=(.51, .575), blot=(.17, .19, .13), dirt=(.05, .10, .085), dirta=.96, bump=.3, rough2=.2, noise_s=9)
iron_ = mat('iron', (.30, .29, .29), 'rusty_metal_02', 3, .42, 1, wear=(.78, .77, .74), wearr=(.515, .57), blot=(.20, .10, .055), bump=.35, val=1.3, rough2=.2)
edge = mat('edge', (.66, .66, .65), None, 3, .22, 1, wear=(.95, .95, .92), wearr=(.51, .56), blot=(.40, .37, .34), bump=.12, noise_s=30)
lead = mat('lead', (.24, .245, .26), None, 3, .55, .8, wear=(.5, .5, .5), wearr=(.52, .58), blot=(.14, .145, .15), bump=.4, noise_s=20)
ropem = mat('rope', (.50, .385, .255), 'rough_linen', 9, .95, blot=(.27, .19, .115), dirt=(.09, .055, .032), dirta=.9, bump=.5, val=1.35)
ash = mat('ash', (.42, .30, .19), 'weathered_planks', 3, .6, wear=(.55, .42, .28), wearr=(.54, .62), blot=(.20, .13, .08), bump=.3, val=1.7, stretch=(3, .5, 3), noise_s=12)
skin = mat('skin', (.335, .175, .105), None, 1, .47, blot=(.27, .118, .068), dirt=(.13, .05, .032), dirta=.5, bump=.17, pores=1150, noise_s=17, attr=[('lip', (.265, .098, .072)), ('scar', (.47, .245, .185)), ('flush', (.36, .14, .088)), ('hairline', (.20, .085, .042))])
glass = mat('glass', (.98, .62, .22), None, 1, .12, 0, dirta=0, bump=0)
def attr(o, name, w): a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(w, 0, 1).astype(np.float32))
def ss(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)

# ------------------------------------------------------------------ head and hands
hd, u = grab(Vm, bodyF, lambda f: isb(f, 'head', 'neck', 'spine3', 'shoulder') and ce(f)[1] > nk[1] - .10, skin, 'head'); rest_u = Vm[u]; mod(hd, 'SUBSURF', levels=3)
Q = verts(hd); eyeL = Vm[np.unique(np.concatenate([np.array(f) for f, g in zip(F, GR) if g == 'helper-l-eye']))]; eyeR = Vm[np.unique(np.concatenate([np.array(f) for f, g in zip(F, GR) if g == 'helper-r-eye']))]
eL, eR = (eyeL.max(0) + eyeL.min(0)) / 2, (eyeR.max(0) + eyeR.min(0)) / 2; eRad = (eyeL.max(0) - eyeL.min(0)).max() / 2
Hx = unit(eL - eR); Hc = (eL + eR) / 2; Hz = unit(RO['head'] @ A3(0, 0, 1)); Hz = unit(Hz - Hx * (Hz @ Hx)); Hy = np.cross(Hz, Hx)      # Head frame: x to her left, y up, z out of the face.
def H(p): d = np.asarray(p) - Hc; return np.stack([d @ Hx, d @ Hy, d @ Hz], -1)
def HI(x, y, z): return Hc + Hx * x + Hy * y + Hz * z
lipt = [Vm[mh.target(n)[0]] for n in ('mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-height-incr') if ok(n)]; h = H(Q); LP = H(np.concatenate(lipt)); mouth = LP[np.abs(LP[:, 0]) < .01].mean(0); top = h[:, 1].max()
print('head: eyes to top', round(top, 3), 'mouth', mouth.round(3), 'eye radius', round(eRad, 4))
# Age lines: brow, crow's feet, folds beside the mouth.
def lines(coord, freq, mask): return -np.abs(np.sin(coord * freq)) ** .35 * mask
f = np.zeros(len(h)); front = ss(h[:, 2], -.03, .0)
f += .0010 * (lines(h[:, 1] + .006 * np.sin(h[:, 0] * 60), math.pi / .0125, ss(h[:, 1], .035, .045) * (1 - ss(h[:, 1], .068, .080)) * front * (1 - ss(np.abs(h[:, 0]), .03, .05))) + 0)
for sx in (1, -1):
    ex = h[:, 0] * sx - .052; ey = h[:, 1]; r = np.hypot(ex + .004, ey); a = np.arctan2(ey, ex + .004); f += .0008 * lines(a, 5.5, ss(r, .006, .012) * (1 - ss(r, .020, .030)) * (1 - ss(np.abs(a), .7, 1.0)) * front)
f += .00016 * noise3(Q, 95, 3) + .0005 * noise3(Q, 34, 6) + .0001 * noise3(Q, 240, 8)
jaw = np.exp(-(((h[:, 0] - .052) / .026) ** 2 + ((h[:, 1] - mouth[1] + .012) / .028) ** 2)) * ss(h[:, 0], .018, .034); jaw2 = np.clip(jaw * 1.5 + .35 * noise3(Q, 42, 11) * (jaw > .12), 0, 1); jaw2 = ss(jaw2, .28, .75)      # Burn scar, left jaw.
f += jaw2 * (.0016 * noise3(Q * A3(1, 1.6, 1), 80, 12) + .0008 * noise3(Q, 170, 14) - .0009); inflate(hd, f)
lp = np.exp(-(((h[:, 0]) / .0245) ** 4 + ((h[:, 1] - mouth[1]) / .0092) ** 2)) * ss(h[:, 2], mouth[2] - .02, mouth[2] - .006)
hairl = ss(h[:, 1] + 1.55 * np.clip(-h[:, 2] - .022, 0, .062) + .010 * noise3(Q, 40, 4) - .010 * np.abs(h[:, 0]) / .05, .066, .080)
hairl = np.maximum(hairl, ss(-h[:, 2], .075, .095) * ss(h[:, 1], -.075, -.050))
attr(hd, 'lip', lp * .8); attr(hd, 'scar', jaw2 * .95); attr(hd, 'hairline', hairl * .85)
attr(hd, 'flush', .7 * np.exp(-((np.abs(h[:, 0]) - .042) / .017) ** 2 - ((h[:, 1] + .032) / .016) ** 2) + .8 * np.exp(-(h[:, 0] / .014) ** 2 - ((h[:, 1] + .036) / .012) ** 2) * front)
hd['kind'] = 'skin'; part(hd, 'x', 17000, 2.3); PARTS[-1]['cage'] = .004; SCALP = (Q, h, hairl)
for s in ('.L', '.R'):
    ha, _ = grab(Vm, bodyF, lambda f, s=s: isb(f, 'hand', 'foarm') and sideof(f) == s and along(ce(f), 'foarm' + s) > .72, skin, 'hand'); mod(ha, 'SUBSURF', levels=2); q = verts(ha); inflate(ha, .00015 * noise3(q, 150, 2) + .0004 * noise3(q, 60, 5))
    for n in ('lip', 'scar', 'flush', 'hairline'): attr(ha, n, np.zeros(len(q)))
    ha['kind'] = 'skin'; part(ha, 'x', 3000, 1.35); PARTS[-1]['cage'] = .004

# ------------------------------------------------------------------ clothes
tr, _ = grab(Vm, tights, lambda f: isb(f, 'hips', 'thigh', 'shin', 'spine1') and ce(f)[1] < wy + .015 and (not isb(f, 'shin') or along(ce(f), 'shin' + sideof(f)) < .62), under, 'trousers'); inflate(tr, .012)
sb = J['shin.L'][1] - .10; cloth(tr, [col], lambda p: 1 if p[1] > wy - .03 or min(abs(along(p, 'shin.L') - .5) + (p[0] < 0), abs(along(p, 'shin.R') - .5) + (p[0] > 0)) < .09 else 0, -.14, 24, 1); mod(tr, 'SUBSURF', levels=1)
q = verts(tr); attr(tr, 'salt', (ss(-q[:, 1], -.62, -.36) * .3 + .10) * ss(noise3(q, 16, 3) + .6 * noise3(q, 60, 4), .05, .5) * ss(-q[:, 1], -.75, -.45)); part(tr, 'x', 5200)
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
setv(ja, q); mod(ja, 'SMOOTH', iterations=3, factor=.4); q = verts(ja); inflate(ja, .0014 * noise3(q, 30, 9)); attr(ja, 'wet', .45 * ss(noise3(q, 4.5, 2), .05, .4)); attr(ja, 'salt', .55 * ss(noise3(q, 13, 5) + .7 * noise3(q, 47, 6), .32, .75)); ja['kind'] = 'cloth'; part(ja, 'x', 9000, 1.05)

# The skirt of the coat: open at the front, vented behind, caught by the wind.
WIND = unit(A3(-.62, .06, -.80)); NU, NV = 100, 52; hem = .30
BC0 = bvh([ja]); SV = []; yt = wy + .022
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
CACHE = f'{OUT}/skirt.npy'      # Delete this file to simulate the skirt again.
if os.path.exists(CACHE) and len(np.load(CACHE)) == len(SV): setv(sk, np.load(CACHE)); tr.modifiers.clear()
else:
    t1 = time.time()
    bpy.ops.object.effector_add(type='WIND'); wf = bpy.context.object; wf.rotation_euler = Vec(WIND).to_track_quat('Z', 'Y').to_euler(); wf.field.strength = 520; wf.field.noise = 2.0; wf.field.flow = .4
    m = sk.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 5; c.mass = .42; c.tension_stiffness = c.compression_stiffness = 26; c.shear_stiffness = 14; c.bending_stiffness = 1.6; c.vertex_group_mass = 'pin'; c.air_damping = 1.2
    m.collision_settings.distance_min = .006; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .006; m.point_cache.frame_end = 64
    for fr in range(1, 65): s.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(sk.evaluated_get(dg)); sk.modifiers.clear(); sk.data = me; me.materials.clear(); me.materials.append(coatm); s.frame_set(1); bpy.data.objects.remove(wf); tr.modifiers.clear()
    np.save(CACHE, verts(sk)); print('skirt simulated', round(time.time() - t1), flush=True)
me = sk.data
q = verts(sk); assert np.isfinite(q).all(); print('skirt hem', q[:, 1].min().round(3), 'reach', q.min(0).round(2), q.max(0).round(2)); flat = np.array(SV); k = (yt - flat[:, 1]) / (yt - hem)
kd = cKDTree(verts(sk)); mod(sk, 'SMOOTH', iterations=2, factor=.4); mod(sk, 'SOLIDIFY', thickness=.0055, offset=0); mod(sk, 'SUBSURF', levels=1); q = verts(sk); kk = k[kd.query(q)[1]]
tide = .80 + .06 * noise3(q, 6, 3); attr(sk, 'wet', .85 * ss(kk, tide - .02, tide + .05) + .3 * ss(noise3(q, 4, 2), .1, .4)); attr(sk, 'salt', .95 * np.exp(-((kk - tide + .035) / .022) ** 2) * ss(noise3(q, 35, 4), -.25, .15) + .7 * np.exp(-((kk - tide + .12) / .012) ** 2) * ss(noise3(q, 30, 8), 0, .3) + .35 * ss(noise3(q, 14, 5) + .7 * noise3(q, 50, 6), .4, .8))
sk['kind'] = 'cloth'; sk['wind'] = 1; part(sk, 'x', 9000, 1.05); PARTS[-1]['cage'] = .006
BC = bvh([ja, tr, hd]); BA = bvh([ja]); BW = bvh([ja, sk])
def front(x, y, side=1, B=None):      # First cloth met when walking straight in from the front or the back.
    h_ = (B or bvh([ja])).ray_cast(Vec((x, y, s3[2] + .5 * side)), Vec((0, 0, -side)), .8); return A3(x, y, h_[0][2] + .004 * side) if h_[0] is not None else (print('no cloth at', x, y), None)[1]

# Storm collar turned up behind the brass, belt of lead weights, straps.
def ring(c, r, h, n=16, ax=(0, 1, 0)): m = frame(c, ax); return [np.array(m @ Vec((r * math.cos(a), 0, h * math.sin(a)))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
O = [strap([np.array(BW.ray_cast(Vec(p), Vec(unit(A3(hip[0], wy, hip[2]) - p)), .6)[0]) for p in ring((hip[0], wy, hip[2]), .34, .34, 22)], .062, .008, beltm, BW, closed=True, n=6, off=.010)]
for t in (.30, .88):
    for sd in ('.L', '.R'): O.append(strap(limb('shin' + sd, t + .28 if t < .5 else .60, .12), .022, .005, beltm, bvh([tr]), closed=True, n=5)) if t < .5 else None
BJ = bvh([ja]); zf = s3[2] + .4; yc = nk[1] - .195
CX = (hip[0] + s3[0]) / 2
def line(x, y0, y1, side):      # Points down the cloth, skipping any height where there is none.
    P_ = [front(x(i / 6), y0 + (y1 - y0) * i / 6, side, BJ) for i in range(7)]; return [p for p in P_ if p is not None]
O.append(strap(line(lambda t: CX + .012, wy + .03, yc, 1), .046, .006, coatm, BJ, n=6, off=.003))
for sx in (1, -1):
    O.append(strap(line(lambda t: CX + sx * .095, wy + .02, nk[1] - .165, 1), .030, .006, beltm, BJ, n=6, off=.003)); O.append(strap(line(lambda t: CX + sx * (.03 + .085 * t), wy + .02, nk[1] - .145, -1), .030, .006, beltm, BJ, n=6, off=.003))
part(join([o for o in O if o], 'belts'), 'x', 3200); BB = bvh([O[0]]); W = []
def onto(p, B=BB): c, n, _, _ = B.find_nearest(Vec(p)); return np.array(c), np.array(n)
for a in (58, 88, 118, 242, 272, 302):
    d = A3(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); c, n = onto(A3(hip[0], wy, hip[2]) + d * .32); n = unit(A3(n[0], 0, n[2])); n = n if n @ d > 0 else -n; W.append(box((0, 0, 0), (.062, .088, .030), lead, .009, frame(c + n * .014, (0, 1, 0), n)))
part(join(W, 'weights'), 'x', 900); W = []
c, n = onto(A3(hip[0], wy, hip[2] + .4)); W += [box((0, 0, 0), (.075, .066, .010), brass, .004, frame(c + n * .008, (0, 1, 0), n)), box((0, 0, 0), (.046, .040, .016), beltm, .003, frame(c + n * .009, (0, 1, 0), n))]

for y in np.linspace(wy + .06, yc - .03, 4):
    if front(CX + .012, y, 1, BJ) is None: continue
    c, n = onto(front(CX + .012, y, 1, BJ), BJ); W.append(tube([c + n * .013 + A3(sx * .020, .002 * sx, 0) for sx in (-1, 0, 1)], lambda t: .0062 * (1 - .5 * abs(2 * t - 1) ** 3), brass, 12, 4)); W.append(tube([c + n * .010 + A3(sx * .030, 0, -.002) for sx in (-1, 0, 1)], .0026, ropem, 8, 4))
for sx in (1, -1): c, n = onto(front(CX + sx * .095, wy + .11, 1, BJ), BJ); W += [box((0, 0, 0), (.040, .030, .008), brass, .003, frame(c + n * .010, (0, 1, 0), n)), box((0, 0, 0), (.026, .016, .011), beltm, .002, frame(c + n * .010, (0, 1, 0), n))]

# ------------------------------------------------------------------ diving collar
CN = nk + A3(0, -.012, .012); CA = unit(RO['spine3'] @ A3(0, 1, .13)); mC = frame(CN, CA); rows = []; na = 96
act(ja); IL = mC.inverted(); bm = __import__('bmesh').new(); bm.from_mesh(ja.data); __import__('bmesh').ops.delete(bm, geom=[f for f in bm.faces if (lambda L: math.hypot(L.x / 1.09, L.z / .88) < .192 and L.y > -.15)(IL @ f.calc_center_median())], context='FACES'); bm.to_mesh(ja.data); bm.free(); BC = bvh([ja, tr, hd])
prof = [(.092, .045), (.098, .050), (.100, .040), (.100, .012), (.106, .004), (.125, -.012), (.150, -.034), (.176, -.062), (.198, -.096), (.210, -.128), (.214, -.140), (.219, -.142), (.219, -.150), (.211, -.150)]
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
    q = verts(cl); ok_ = [(lambda L: math.hypot(L.x, L.z) > .182)(IL @ Vec(v)) for v in q]
    for i in range(len(q)):
        c, n, _, dist = BJ.find_nearest(Vec(q[i])); n = np.array(n); gap = (q[i] - np.array(c)) @ n
        if dist < .06 and gap < .011 and ok_[i]: q[i] += n * (.011 - gap)
    setv(cl, q)
    mod(cl, 'SMOOTH', iterations=(9, 7, 5, 2)[it], factor=.5)
q = verts(cl); L = np.array([mC.inverted() @ Vec(p) for p in q]); dd = np.zeros(len(q))
for a, j, rad, dep in dents: r, y = prof[min(j, 8)]; c = A3(r * 1.12 * math.cos(a), y + .02, r * .95 * math.sin(a)); dd -= dep * np.exp(-(np.linalg.norm(L - c, axis=1) / (rad * .62)) ** 2)
inflate(cl, dd + .0010 * noise3(q, 22, 3) + .0004 * noise3(q, 70, 5)); mod(cl, 'SOLIDIFY', thickness=.004, offset=-1); act(cl); bpy.ops.object.shade_smooth_by_angle(angle=.9); B2 = bvh([cl]); part(cl, 'x', 6500, 1.5); PARTS[-1]['cage'] = .005
for i in range(12):      # Studs and wing nuts around the flange.
    a = 2 * math.pi * (i + .5) / 12; r, y = prof[8]; p = np.array(mC @ Vec((r * 1.17 * math.cos(a), y + .04 * abs(math.cos(a)), r * .9 * math.sin(a)))); c, n = onto(p, B2); n = n if n @ (c - CN) > 0 else -n; fr = frame(c + n * .001, n)
    W += [lathe([(0, .017), (.0045, .016), (.0045, .008), (.0095, .008), (.0105, .005), (.0105, 0)], brass, 14, fr), box((0, .012, 0), (.026, .007, .004), brass, .0018, fr @ Mat.Rotation(i * 1.3, 4, 'Y'))]
part(join(W, 'studs'), 'x', 3000, 1.2)
# Quilted pad between brass and neck, and the shirt neck.
pad = [tube([p for p in ring(CN + CA * y, r, r * .98, 16, CA)] + [ring(CN + CA * y, r, r * .98, 16, CA)[0]], lambda t, i=i: .013 * (1 + .12 * math.sin(t * 60 + i)), under, 12, 5) for i, (y, r) in enumerate(((.040, .078), (.022, .084), (.004, .088)))]; pd = join(pad, 'pad'); attr(pd, 'salt', .3 * ss(noise3(verts(pd), 40, 2), .1, .5)); part(pd, 'x', 1500)

# ------------------------------------------------------------------ rope around the forearms, gloves are bare skin
def ropeobj(Pp, r, m, strands=3, twist=52, seg=15):
    Pp = np.array(Pp); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]; VV = []; FF = []; up = None; n = len(Pp)
    for i, p in enumerate(Pp):
        t = unit(Pp[min(i + 1, n - 1)] - Pp[max(i - 1, 0)]); up = np.cross(t, [.2, 1, .1]) if up is None else up; up = unit(up - t * (up @ t)); s_ = np.cross(t, up)
        for k in range(seg): a = 2 * math.pi * k / seg; rr = r * (.80 + .26 * abs(math.cos(strands * .5 * (a + L[i] * twist)))); VV.append(p + rr * (math.cos(a) * up + math.sin(a) * s_))
    for i in range(n - 1):
        for k in range(seg): FF.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    return obj('rope', VV, FF, m)
for sd in ('.L', '.R'):
    a0, c0 = J['foarm' + sd], J['hand' + sd]; ax = c0 - a0; fr = frame((0, 0, 0), ax); turns = 13; R_ = []; r = .0066; rr = random.Random(ord(sd[1]))
    for lay, (t0, t1, tn, off) in enumerate(((.30, .97, turns, .004), (.80, .40, 2.2, .015))):
        pts = []
        for i in range(int(tn * 34)):
            q_ = i / (tn * 34); an = 2 * math.pi * tn * q_ + lay; c = a0 + ax * (t0 + (t1 - t0) * q_ + .010 * math.sin(an * .9 + lay)); d = np.array(fr @ Vec((math.cos(an), 0, math.sin(an)))); hit = BC.ray_cast(Vec(c + d * .14), Vec(-d), .14)
            hb = bvh([PARTS[1 if sd == '.L' else 2]['hi']]) if i == 0 else hb; h2 = hb.ray_cast(Vec(c + d * .14), Vec(-d), .14); D = max([0.026] + [.14 - x[3] for x in (hit, h2) if x[0] is not None]); pts.append((c, d, D))
        Ds = np.array([x[2] for x in pts])
        for _ in range(10): Ds = np.convolve(np.pad(Ds, 3, mode='edge'), np.ones(7) / 7, 'valid')
        R_.append(ropeobj([c + d * (D_ + off) for (c, d, _), D_ in zip(pts, Ds)], r, ropem))
    part(join(R_, 'wrap'), 'x', 5200, 1.1); PARTS[-1]['cage'] = .004

# Boots: heavy, blunt, with a welted sole.
for sd in ('.L', '.R'):
    fr = RO['foot' + sd]; bo, _ = grab(Vm, bodyF, lambda f, sd=sd: isb(f, 'foot', 'toe', 'shin') and sideof(f) == sd and (not isb(f, 'shin') or along(ce(f), 'shin' + sd) > .50), bootm, 'boot'); inflate(bo, .013); act(bo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.fill_holes(sides=0); bpy.ops.object.mode_set(mode='OBJECT')
    mod(bo, 'REMESH', mode='VOXEL', voxel_size=.006); mod(bo, 'SMOOTH', iterations=24, factor=.5); inflate(bo, .009); q = verts(bo); loc = (q - J['foot' + sd]) @ fr; toe = ss(loc[:, 2], .06, .13); q[:, 1] += toe * .012 * ss(q[:, 1], .02, .05); q[:, 1] = np.maximum(q[:, 1], .012); setv(bo, q)
    an = ss(q[:, 1], .10, .16) * (1 - ss(q[:, 1], .24, .32)); inflate(bo, an * .0045 * np.sin(q[:, 1] * 150 + 2.2 * noise3(q, 12, 3)) + .0012 * noise3(q, 28, 6)); q = verts(bo); line = .105 + .018 * noise3(q, 13, 2)
    attr(bo, 'salt', .95 * np.exp(-((q[:, 1] - line) / .009) ** 2) * ss(noise3(q, 45, 3), -.3, .1) + .6 * np.exp(-((q[:, 1] - line - .035) / .006) ** 2) * ss(noise3(q, 40, 7), -.05, .25) + .35 * ss(noise3(q, 25, 9), .15, .5)); part(bo, 'x', 3600)
    low = q[q[:, 1] < .05]; loc = (low - J['foot' + sd]) @ fr; z0, z1 = loc[:, 2].min() - .005, loc[:, 2].max() + .006; SVv = []; n = 40
    for y in (0, .004, .021, .024):
        for i in range(n):
            a = 2 * math.pi * i / n; z = (z0 + z1) / 2 + (z1 - z0) / 2 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .8; near = loc[np.abs(loc[:, 2] - z) < .02]; x0, x1 = (near[:, 0].min(), near[:, 0].max()) if len(near) else (-.02, .02); e = (1 - abs(math.sin(a)) ** 5) ; x = (x0 + x1) / 2 + ((x1 - x0) / 2 + .005) * np.sign(math.cos(a)) * abs(math.cos(a)) ** .55 * (1 if y in (.004, .021) else .97); SVv.append(J['foot' + sd] * A3(1, 0, 1) + fr @ A3(x, 0, z) + A3(0, y, 0))
    so = obj('sole', SVv, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))], bootm); act(so); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=.7); attr(so, 'salt', np.full(len(SVv), .3)); part(so, 'x', 320)

# ------------------------------------------------------------------ boarding glaive, forged from an anchor fluke
Gm = frame(POLE_AT, POLE_DIR, unit(A3(-.83, 0, .55))); GL = 2.02      # Shaft runs along local y; the blade's flat faces local x.
sh = tube([(.0022 * math.sin(y * 5), y, .002 * math.sin(y * 3.1)) for y in np.linspace(.03, 1.62, 26)], lambda t: .0165 * (1 + .04 * math.sin(t * 37)), ash, 16, 3, 'shaft'); gl = [xf(sh, Gm)]; part(gl[0], 'x', 1100)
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
xf(bl, Gm); part(bl, 'x', 4200, 1.6); PARTS[-1]['cage'] = .003; g_ = join(hk, 'head'); xf(g_, Gm); part(g_, 'x', 1500, 1.6); PARTS[-1]['cage'] = .003
wr = []
for y0, y1, tn in ((1.40, 1.465, 7), (.98, 1.10, 13), (.52, .60, 9)): wr.append(ropeobj([(.0205 * math.cos(a), y0 + (y1 - y0) * i / (tn * 22), .0205 * math.sin(a)) for i in range(int(tn * 22)) for a in [2 * math.pi * i / 22]], .0048, ropem, twist=70, seg=10))
wr = join(wr, 'bind'); xf(wr, Gm); part(wr, 'x', 3000); PARTS[-1]['cage'] = .003

# ------------------------------------------------------------------ lantern at the hip: the one warm light she owns
c, n = onto(A3(hip[0] + .10, wy - .02, hip[2] + .4)); n = unit(A3(n[0], 0, n[2])); lp_ = c + n * .062 + A3(0, -.125, 0); fr = Mat.Translation(Vec(lp_)) @ Mat.Rotation(.10, 4, 'Z'); LN = [lathe([(0, -.052), (.036, -.052), (.040, -.047), (.040, -.036), (.034, -.030)], brass, 28, fr), lathe([(.034, .030), (.040, .034), (.038, .042), (.022, .056), (.012, .060), (.012, .068), (0, .070)], brass, 28, fr)]
for a in np.linspace(0, 2 * math.pi, 5, endpoint=False): LN.append(tube([np.array(fr @ Vec((.036 * math.cos(a), y, .036 * math.sin(a)))) for y in (-.034, 0, .034)], .0023, brass, 8, 3))
LN.append(tube([np.array(fr @ Vec(p)) for p in ((-.030, .045, 0), (-.028, .085, 0), (0, .104, 0), (.028, .085, 0), (.030, .045, 0))], .0022, brass, 8, 6)); part(join(LN, 'lantern'), 'x', 1500); gls = lathe([(.029, -.031), (.031, -.012), (.031, .014), (.027, .031)], glass, 24, fr); gls['kind'] = 'glow'; part(gls, 'x', 180); LAMP = lp_

# ------------------------------------------------------------------ eyes
eb = []; IR = eRad * .47
for c0 in (eL, eR):
    look = unit(Hz * 1 + Hx * .10 - Hy * .02); fr = frame(c0, look, Hy); o = lathe([(eRad * math.sin(a), eRad * math.cos(a)) for a in np.r_[0, np.linspace(.06, math.pi * .62, 26)]], None, 40, fr); eb.append(o)
def eyemat():
    m = bpy.data.materials.new('eye'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear(); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'ang'; r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.elements[0].position = 0; cr.elements[0].color = (.004, .003, .003, 1); cr.elements[1].position = 1; cr.elements[1].color = (.50, .36, .31, 1)
    for p, c in ((.17, (.004, .003, .003)), (.20, (.22, .115, .035)), (.36, (.145, .068, .022)), (.45, (.030, .016, .010)), (.50, (.46, .38, .34)), (.72, (.58, .50, .46))): e = cr.elements.new(p); e.color = (*c, 1)
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); em = N.new('ShaderNodeEmission'); em2 = N.new('ShaderNodeEmission'); L.new(at.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .1; L.new(r.outputs[0], em.inputs[0]); em2.inputs[0].default_value = (1, .08, 0, 1); L.new(bs.outputs[0], out.inputs[0]); m['io'] = [bs.name, em.name, em2.name, out.name]; return m
eo = join(eb, 'eyes'); eo.data.materials.clear(); eo.data.materials.append(eyemat()); q = verts(eo); look = unit(Hz * 1 + Hx * .10 - Hy * .02); half = len(q) // 2; ang = np.array([math.acos(np.clip(unit(p - (eL if np.linalg.norm(p - eL) < np.linalg.norm(p - eR) else eR)) @ look, -1, 1)) for p in q]) / 1.15; attr(eo, 'ang', ang); eo['kind'] = 'eye'; part(eo, 'x', 1500, 3.2)

# ------------------------------------------------------------------ hair: cropped cards, copper going white at the temples
def cards(points, normals, flow, L, W, lift, tone, seed, seg=3, curl=.25):
    VV = []; FF = []; UV = []; CO = []; NN = []; r = random.Random(seed)
    for p, n, d, l, w, li, t in zip(points, normals, flow, L, W, lift, tone):
        d = unit(d - n * (d @ n) + np.array([r.gauss(0, 1) for _ in range(3)]) * .16); s_ = unit(np.cross(d, n) + n * r.uniform(-.35, .35)); b = len(VV); tile = r.randrange(8); q_ = p - n * .0016
        for i in range(seg + 1):
            k = i / seg; w_ = w * (1 - .35 * k)
            for sg in (-1, 1): VV.append(q_ + s_ * sg * w_ / 2); UV.append(((tile + (sg + 1) / 2) / 8, k)); CO.append((t, k, r.random() if i == 0 and sg < 0 else 0)); NN.append(unit(n + d * .25))
            if i < seg: dir_ = unit(d * (1 - li * (1 - k)) + n * (li * (1 - k) - .10 * k) + A3(0, -1, 0) * curl * k); q_ = q_ + dir_ * l / seg
        rr_ = CO[b][2]
        for i in range(b, len(CO)): CO[i] = (CO[i][0], CO[i][1], rr_)
        for i in range(seg): a = b + i * 2; FF += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    return dict(v=np.array(VV), f=np.array(FF), uv=np.array(UV), c=np.array(CO), n=np.array(NN))
Qs, hs, hl = SCALP; Nn = np.zeros(len(hd.data.vertices) * 3); hd.data.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3); Qs = verts(hd); rg = np.random.default_rng(5); cand = np.where(hl > .30)[0]; ear = lambda h_: (np.abs(h_[:, 0]) > .066) & (h_[:, 1] < .022) & (h_[:, 1] > -.05) & (h_[:, 2] > -.115) & (h_[:, 2] < -.052)
cand = cand[~ear(hs[cand])]; pick = []; grid_ = {}
for i in rg.permutation(cand):          # Even spacing over the scalp.
    c_ = tuple((Qs[i] / .0032).astype(int))
    if c_ in grid_: continue
    grid_[c_] = 1; pick.append(i)
pick = np.array(pick); hp = hs[pick]; tmp_ = ss(np.abs(hp[:, 0]), .040, .058) * ss(-hp[:, 1], -.080, -.045) * ss(hp[:, 2], -.135, -.085); white = np.clip(tmp_ * .95 + .10 + .12 * rg.random(len(pick)), 0, 1)
crown = Hc + Hy * (top - .004) - Hz * .105 + Hx * .012; flow = (Qs[pick] - crown); flow = flow + Hz * .055 * ss(hp[:, 1], .04, .09)[:, None] - Hy * .05 * ss(np.abs(hp[:, 0]), .045, .07)[:, None] + Hx * .035; tl = ss(hp[:, 1], .035, .10)
length = (.009 + .022 * tl) * (.75 + .5 * rg.random(len(pick))) * (.45 + .55 * ss(hl[pick], .3, .8)); HAIR = [cards(Qs[pick], Nn[pick], flow, length, (.0042 + .0022 * rg.random(len(pick))), .08 + .15 * tl, white, 3)]; print('hair cards', len(pick))
# Loose strands for the outline, brows and lashes.
ls = rg.choice(np.where(tl > .3)[0], 260); HAIR.append(cards(Qs[pick][ls], Nn[pick][ls], flow[ls] + rg.normal(0, .06, (260, 3)), length[ls] * 1.3, np.full(260, .0022), np.full(260, .45), white[ls], 9, curl=.1))
bp_ = []; bd_ = []; kdh = cKDTree(Qs)
for sx in (1, -1):
    for i in range(330): u_ = rg.random(); v_ = rg.normal(0, .35); x = sx * (.013 + .043 * u_); y = .0215 + .0085 * math.sin(u_ * 2.3) - .004 * u_ + v_ * .0062 * (1 - .6 * u_); d_, ix = kdh.query(HI(x, y, .035 - .22 * abs(x)), k=1); bp_.append(ix); bd_.append(Hx * sx * (.5 + u_) + Hy * (.55 * (1 - u_) - .25 * u_ - v_ * .5))
bp_ = np.array(bp_); HAIR.append(cards(Qs[bp_], Nn[bp_], np.array(bd_), np.full(len(bp_), .0095), np.full(len(bp_), .0030), np.full(len(bp_), .08), .16 + .2 * rg.random(len(bp_)), 21, 3, 0))
for o_, t_ in ((HAIR[-1], .5),): pass

def hairmesh():
    m = bpy.data.materials.new('hairprev'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; at_ = m.node_tree.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'white'; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.20, .062, .022, 1); mx.inputs[7].default_value = (.62, .57, .52, 1); m.node_tree.links.new(at_.outputs['Fac'], mx.inputs[0]); m.node_tree.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45; os_ = []
    for k, h_ in enumerate(HAIR): os_.append(obj('hair', h_['v'], h_['f'], m)); attr(os_[-1], 'white', h_['c'][:, 0])
    return os_
s.frame_set(1)
if MODE == 'preview':
    full.hide_render = col.hide_render = True
    for p in PARTS: p['hi'].hide_render = False
    hairmesh(); sc = s; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .26, .27, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.view_settings.view_transform = 'AgX'
    def light(d, e, c_, an): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = c_; l.angle = an; o = link(bpy.data.objects.new('l', l)); o.rotation_euler = Vec(d).to_track_quat('Z', 'Y').to_euler()
    light(A3(.91, .19, -.42), 7, (1, .6, .38), .02); light(A3(-.2, .9, 1), .7, (.75, .7, 1), 1.5)
    gr_ = obj('ground', [(-6, 0, -6), (6, 0, -6), (6, 0, 6), (-6, 0, 6)], [(3, 2, 1, 0)], under)
    def shot(name, at, dist_, az, h_, fov, rx, ry):
        c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); a = math.radians(az); o.location = at + A3(math.sin(a) * dist_, h_, math.cos(a) * dist_); 
        z = unit(np.array(o.location) - at); x = unit(np.cross(A3(0, 1, 0), z)); y = np.cross(z, x); o.matrix_world = Mat(((x[0], y[0], z[0], o.location[0]), (x[1], y[1], z[1], o.location[1]), (x[2], y[2], z[2], o.location[2]), (0, 0, 0, 1))); c.angle = math.radians(fov); sc.camera = o; sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = f'{OUT}/ivara_{name}.png'; bpy.ops.render.render(write_still=True)
    want = sys.argv[3].split(',') if len(sys.argv) > 3 else ['full', 'face']
    if 'full' in want: shot('full', A3(0, .98, 0), 4.2, 40, .15, 32, 560, 860)
    if 'face' in want: shot('face', HI(0, -.03, -.05), 1.05, 34, .02, 24, 760, 760)
    if 'chest' in want: shot('chest', A3(-.05, 1.40, 0), 2.2, 38, .1, 20, 760, 760)
    if 'blade' in want: shot('blade', POLE_AT + POLE_DIR * 1.75, 2.2, 38, .1, 24, 760, 760)
    if 'back' in want: shot('back', A3(0, .98, 0), 4.2, 200, .15, 32, 560, 860)
    sys.exit()

# ------------------------------------------------------------------ bake high to low and export one GLB
t0 = time.time(); s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; los = []
for i, p in enumerate(PARTS):
    h = p['hi']; h.modifiers.clear(); lo = h.copy(); lo.data = h.data.copy(); link(lo); lo.name = f'lo{i}'; mod(lo, 'TRIANGULATE'); mod(lo, 'WELD', merge_threshold=1e-5); n = len(lo.data.polygons)
    if n > p['tris']: mod(lo, 'DECIMATE', ratio=p['tris'] / n)
    lo.data.materials.clear(); p['lo'] = lo; los.append(lo); lo.data.polygons.foreach_set('use_smooth', [True] * len(lo.data.polygons))
    try: act(lo); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception: pass
    for a in [a.name for a in lo.data.attributes if a.name in ('wet', 'salt', 'lip', 'scar', 'flush', 'hairline', 'ang')]: lo.data.attributes.remove(lo.data.attributes[a])
    while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
    lo.data.uv_layers.new(name='uv'); k = h.get('kind', ''); q = verts(lo); n = len(q); mk = np.zeros((n, 3)); mk[:, 0] = {'skin': 1.0, 'eye': .5, 'glow': .25}.get(k, 0); mk[:, 1] = 1.0 if k == 'cloth' else 0; mk[:, 2] = ss(wy - q[:, 1], .10, .70) if h.get('wind') else 0
    at = lo.data.attributes.new('_MASK', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', mk.ravel().astype(np.float32))
    setv(lo, verts(lo) * p['uvs'])
bpy.ops.object.select_all(action='DESELECT')
for l in los: l.select_set(True)
bpy.context.view_layer.objects.active = los[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=.0012, area_weight=.6); bpy.ops.object.mode_set(mode='OBJECT')
for p in PARTS: setv(p['lo'], verts(p['lo']) / p['uvs'])
print('tris', sum(len(l.data.polygons) for l in los), 'uv', round(time.time() - t0), flush=True)
bm_ = bpy.data.materials.new('bake'); bm_.use_nodes = True; tn = bm_.node_tree.nodes.new('ShaderNodeTexImage'); bm_.node_tree.nodes.active = tn
for l in los: l.data.materials.append(bm_)
I = {}; s.render.bake.use_selected_to_active = True; s.cycles.use_denoising = False
for k, ty, mo in (('c', 'EMIT', 1), ('o', 'EMIT', 2), ('n', 'NORMAL', 0)):
    im = bpy.data.images.new('iv' + k, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if k == 'c' else 'Non-Color'; im.generated_color = (.5, .5, 1, 1) if k == 'n' else (.1, .08, .06, 1); I[k] = im; tn.image = im; mode(mo); s.cycles.samples = 4 if k == 'n' else 2
    for p in PARTS:
        bpy.ops.object.select_all(action='DESELECT')
        for q_ in PARTS: q_['hi'].hide_render = q_ is not p
        p['hi'].select_set(True); p['lo'].select_set(True); bpy.context.view_layer.objects.active = p['lo']; cg = p.get('cage', .008); bpy.ops.object.bake(type=ty, use_clear=False, use_selected_to_active=True, cage_extrusion=cg, max_ray_distance=cg * 2.5, margin=8)
    print('baked', k, round(time.time() - t0), flush=True)
for p in PARTS: p['hi'].hide_render = True
low = join(los, 'ivara'); ao = bpy.data.images.new('ivao', SIZE // 2, SIZE // 2); ao.colorspace_settings.name = 'Non-Color'; tn.image = ao; s.cycles.samples = 24; act(low); s.world = s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance = .30; bpy.ops.object.bake(type='AO', use_selected_to_active=False, use_clear=True, margin=8); print('baked ao', round(time.time() - t0), flush=True)
from PIL import Image
def arr(im): a = np.zeros(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8)
orm = arr(I['o']); orm[:, :, 0] = np.array(Image.fromarray(arr(ao)).resize((SIZE, SIZE), 3))[:, :, 0]
for n_, a_ in (('color', arr(I['c'])), ('orm', orm), ('normal', arr(I['n']))): Image.fromarray(a_).save(f'{OUT}/ivara_{n_}.png')
low.data.materials.clear(); bpy.ops.object.select_all(action='DESELECT'); act(low); low.data.transform(Mat.Rotation(math.radians(90), 4, 'X'))      # Exporter expects z up.
bpy.ops.export_scene.gltf(filepath=f'{OUT}/ivara_body.glb', use_selection=True, export_attributes=True, export_materials='NONE', export_yup=True, export_apply=False, export_animations=False)
hv = np.concatenate([h_['v'] for h_ in HAIR]); hn = np.concatenate([h_['n'] for h_ in HAIR]); hu = np.concatenate([h_['uv'] for h_ in HAIR]); hc = np.concatenate([h_['c'] for h_ in HAIR]); b = 0; hf = []
for h_ in HAIR: hf.append(h_['f'] + b); b += len(h_['v'])
np.savez(f'{OUT}/ivara_hair.npz', v=hv.astype('f4'), n=hn.astype('f4'), uv=hu.astype('f4'), c=hc.astype('f4'), f=np.concatenate(hf).astype('u4')); json.dump(dict(lamp=LAMP.tolist(), eyes=[eL.tolist(), eR.tolist()], eyeRadius=float(eRad), look=look.tolist(), face=Hc.tolist(), faceOut=Hz.tolist(), waist=float(wy)), open(f'{OUT}/ivara.json', 'w')); print('DONE', round(time.time() - t0))
