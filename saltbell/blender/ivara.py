"""Ivara Senn: an old bell-diver with a full beard. Usage: ivara.py head|preview|bake [size] [views]
Built in a neutral pose with a skeleton, so animate.py can move him.
Body: MakeHuman base mesh, targets and skin photographs (CC0). Garments, collar, rope, glaive, hair and wounds are made here."""
import sys, os, math, json, time, random
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import mh
from kit import *
from scipy.spatial import cKDTree
MODE = sys.argv[1]; WHO = os.environ.get('SALTBELL_WHO', 'ivara'); FOE = WHO == 'warden'          # The placeholder warden shares the body and skeleton.
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
OUT = os.environ.get('SALTBELL_OUT', './raw')
A3 = lambda *v: np.array(v, float)
def unit(v): return np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)

# ------------------------------------------------------------------ body: old, broad, hard
P = 'macrodetails/'; E_ = 'expression/units/caucasian/'
T = {P + 'caucasian-male-old': .52, P + 'caucasian-male-young': .22, P + 'african-male-old': .10, P + 'african-male-young': .04, P + 'asian-male-old': .08, P + 'asian-male-young': .04,
     P + 'universal-male-old-maxmuscle-averageweight': .42, P + 'universal-male-old-averagemuscle-averageweight': .20, P + 'universal-male-young-maxmuscle-averageweight': .20, P + 'universal-male-young-maxmuscle-minweight': .18,
     'cheek/*-cheek-bones-incr': .75, 'cheek/*-cheek-volume-decr': .55, 'cheek/*-cheek-inner-decr': .35, 'chin/chin-width-incr': .30, 'chin/chin-prominent-incr': .35, 'chin/chin-bones-incr': .35, 'nose/nose-hump-incr': .45, 'nose/nose-scale-depth-incr': .30, 'nose/nose-scale-vert-incr': .15,
     'head/head-rectangular': .35, 'eyebrows/eyebrows-trans-down': .62, 'eyebrows/eyebrows-trans-forward': .55, 'eyebrows/eyebrows-angle-down': .85, 'eyes/*-eye-bag-incr': .75, 'eyes/*-eye-eyefold-down': .25, 'eyes/*-eye-height2-incr': .35, 'eyes/*-eye-push1-in': .10,
     'mouth/mouth-laugh-lines-in': 1.0, 'mouth/mouth-angles-down': .30, 'mouth/mouth-scale-horiz-incr': .20, 'head/head-age-incr': .55,
     E_ + 'eyebrows-@-down': .40, E_ + 'eye-@-slit': .06, E_ + 'mouth-compression': .20}
# Faces he can pull, as shapes added to the resting one.
FACES = dict(effort={E_ + 'eyebrows-@-down': .55, E_ + 'eye-@-slit': .30, E_ + 'mouth-compression': .9, E_ + 'nose-compression': .7}, pain={E_ + 'eyebrows-@-inner-up': .5, E_ + 'eye-@-closure': .72, E_ + 'mouth-open': .35, E_ + 'nose-compression': .8, E_ + 'mouth-parling': .4}, blink={E_ + 'eye-@-closure': 1.0})
def ok(n):
    for s in ('l', 'r') if '*' in n else ('',):
        for d in ('left', 'right') if '@' in n else ('',):
            if not os.path.exists(mh.D + 'targets/' + n.replace('*', s).replace('@', d) + '.target'): return False
    return True
for t_ in (T, *FACES.values()):
    for n in list(t_):
        if not ok(n): print('missing target', n); del t_[n]
Bv, F, GR = mh.base(); V = mh.shape(T)
VT = []; FT = []          # Texture coordinates of the base mesh, face by face.
for l_ in open(mh.D + '3dobjs/base.obj'):
    if l_.startswith('vt '): VT.append([float(x) for x in l_.split()[1:3]])
    elif l_.startswith('f '): FT.append([int(x.split('/')[1]) - 1 for x in l_.split()[1:]])
VT = np.array(VT); FMAP = {tuple(f): t for f, t in zip(F, FT)}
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
def posed(Vx):
    out = np.zeros_like(Vx)
    for i, b in enumerate(mh.BN): out += WB[:, i:i + 1] * ((Vx - J0[b]) @ RO[b].T + JP[b])
    return out
Vm = Vp; J0 = J; J = JP; drop = Vm[bi][:, 1].min(); Vm[:, 1] -= drop; J = JP = {b: p - A3(0, drop, 0) for b, p in JP.items()}
DELTA = {}
for k_, t_ in FACES.items():          # How far each point of the face travels for each expression.
    Vf = V.copy()
    for n, w in t_.items():
        for m in ([n.replace('@', d) for d in ('left', 'right')] if '@' in n else [n]): i_, d_ = mh.target(m); Vf[i_] += d_ * w * SC
    DELTA[k_] = posed(Vf) - posed(V)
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
coatm = mat('coat', (.052, .0165, .0150), 'rough_linen', 5, .58, wear=(.27, .095, .050), wearr=(.535, .625), blot=(.022, .010, .010), dirt=(.05, .022, .014), dirta=.85, bump=.42, val=1.55, noise_s=6, attr=[('wet', (.030, .010, .009)), ('salt', SALT)])
under = mat('under', (.052, .055, .066), 'denim_fabric', 5, .92, blot=(.05, .052, .065), bump=.45, val=1.5, attr=[('salt', SALT)])
bootm = mat('boot', (.050, .037, .031), 'fabric_leather_02', 5, .66, wear=(.26, .17, .11), wearr=(.53, .61), blot=(.035, .025, .02), bump=.5, val=1.6, attr=[('salt', SALT)])
beltm = mat('belt', (.070, .042, .028), 'fabric_leather_01', 5, .5, wear=(.20, .125, .075), wearr=(.53, .6), blot=(.05, .03, .02), bump=.5, val=1.5)
brass = mat('brass', (.120, .072, .040), None, 4, .46, 1, wear=(.62, .38, .18), wearr=(.535, .62), blot=(.070, .085, .062), dirt=(.030, .070, .058), dirta=.96, bump=.3, rough2=.2, noise_s=9)
iron_ = mat('iron', (.30, .29, .29), 'rusty_metal_02', 3, .42, 1, wear=(.78, .77, .74), wearr=(.515, .57), blot=(.20, .10, .055), bump=.35, val=1.3, rough2=.2)
edge = mat('edge', (.66, .66, .65), None, 3, .22, 1, wear=(.95, .95, .92), wearr=(.51, .56), blot=(.40, .37, .34), bump=.12, noise_s=30)
lead = mat('lead', (.13, .133, .142), None, 3, .55, .8, wear=(.5, .5, .5), wearr=(.52, .58), blot=(.14, .145, .15), bump=.4, noise_s=20)
ropem = mat('rope', (.27, .205, .135), 'rough_linen', 9, .95, blot=(.15, .105, .066), dirt=(.045, .028, .018), dirta=.9, bump=.5, val=1.35)
ash = mat('ash', (.42, .30, .19), 'weathered_planks', 3, .6, wear=(.55, .42, .28), wearr=(.54, .62), blot=(.20, .13, .08), bump=.3, val=1.7, stretch=(3, .5, 3), noise_s=12)
# Skin comes from photographs of older men, laid out on the same coordinates as the body mesh.
from PIL import Image
SKINS = os.environ.get('SALTBELL_SKINS', './sources/skins')
def photo(n): return np.asarray(Image.open(f'{SKINS}/{n}.png').convert('RGB')).astype(np.float32) / 255
from scipy.ndimage import gaussian_filter as blur
LUM = A3(.30, .59, .11).astype(np.float32); old_, dark_, stub_ = photo('old_eurasian'), photo('old_african'), photo('old_slavic')
lo_, ls_ = old_ @ LUM, stub_ @ LUM; BEARD = np.clip((.80 - blur(ls_, 7) / (blur(lo_, 7) + .02)) / .26, 0, 1); BEARD[:, :1300] = 0
HAIRY = np.clip((.62 - blur(lo_, 6)) / .20, 0, 1); HAIRY[:, :1290] = 0
tone = (old_ ** 2.2) ** .60 * (np.maximum(dark_, .01) ** 2.2) ** .40; tone *= (1 - .55 * BEARD * np.clip(1.15 - ls_ / (blur(ls_, 9) + .02), 0, 1))[..., None] * (1 - .30 * BEARD)[..., None]
gray_ = (tone @ LUM)[..., None]; tone = gray_ + (tone - gray_) * .86; tone = np.clip(((tone @ LUM)[..., None] * .8 + tone * .2) * A3(.72, .92, .84) if FOE else tone * A3(1.02, .96, .93), 0, 1) ** (1 / 2.2)
fine_ = np.clip(.5 + 2.6 * (blur(lo_, .7) - blur(lo_, 5)) + 1.5 * (blur(lo_, 2.5) - blur(lo_, 16)), 0, 1)
os.makedirs(f'{OUT}/skin', exist_ok=True)
Image.fromarray((tone * 255 + .5).astype(np.uint8)).resize((4096, 4096), 3).save(f'{OUT}/skin/tone.png'); Image.fromarray((fine_ * 255 + .5).astype(np.uint8)).resize((4096, 4096), 3).save(f'{OUT}/skin/fine.png')
def look(img, uv): h_, w_ = img.shape; return img[np.clip(((1 - uv[:, 1]) * h_).astype(int), 0, h_ - 1), np.clip((uv[:, 0] * w_).astype(int), 0, w_ - 1)]
def skinmat():
    m = bpy.data.materials.new('skin'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); em = N.new('ShaderNodeEmission'); em2 = N.new('ShaderNodeEmission')
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'mh'
    def img(f, cs): i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{OUT}/skin/{f}.png'); i.image.colorspace_settings.name = cs; i.interpolation = 'Cubic'; L.new(uv.outputs[0], i.inputs[0]); return i.outputs[0]
    c = img('tone', 'sRGB'); f = img('fine', 'Non-Color'); tc = N.new('ShaderNodeTexCoord')
    c = mix(nt, 1.0, c, ramp(nt, f, .30, .62, (.70, .62, .58, 1), (1.08, 1.05, 1.04, 1)), 'MULTIPLY')      # Dirt and blood sit in the lines.
    for an, col in (('lip', (.150, .050, .040)), ('flush', (.30, .085, .055)), ('hairline', (.052, .042, .038)), ('scar', (.40, .19, .145)), ('cut', (.17, .035, .028)), ('sock', (.115, .046, .036))): at = N.new('ShaderNodeAttribute'); at.attribute_name = an; c = mix(nt, at.outputs['Fac'], c, col)
    g = N.new('ShaderNodeNewGeometry'); c = mix(nt, ramp(nt, g.outputs['Pointiness'], .42, .495, (.62, .62, .62, 1), (0, 0, 0, 1)), c, (.075, .028, .020))
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n.inputs[0]); ro = ramp(nt, n.outputs[0], .3, .7, (.36, .36, .36, 1), (.55, .55, .55, 1)); ro = mix(nt, .35, ro, ramp(nt, f, .3, .7, (.62, .62, .62, 1), (.34, .34, .34, 1)))
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1050; L.new(tc.outputs['Object'], v.inputs[0]); b0 = N.new('ShaderNodeBump'); b0.inputs['Strength'].default_value = .16; b0.inputs['Distance'].default_value = .002; L.new(v.outputs[0], b0.inputs['Height'])
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .50; b.inputs['Distance'].default_value = .0028; L.new(f, b.inputs['Height']); L.new(b0.outputs[0], b.inputs['Normal']); L.new(b.outputs[0], bs.inputs['Normal'])
    L.new(c, bs.inputs['Base Color']); L.new(ro, bs.inputs['Roughness']); bs.inputs['Subsurface Weight'].default_value = .12; bs.inputs['Subsurface Radius'].default_value = (.012, .004, .002); L.new(c, em.inputs[0]); cb = N.new('ShaderNodeCombineColor'); cb.inputs[0].default_value = 1; s2 = N.new('ShaderNodeSeparateColor'); L.new(ro, s2.inputs[0]); L.new(s2.outputs[0], cb.inputs[1]); cb.inputs[2].default_value = 0; L.new(cb.outputs[0], em2.inputs[0]); L.new(bs.outputs[0], out.inputs[0]); m['io'] = [bs.name, em.name, em2.name, out.name]; return m
skin = skinmat()
def mhuv(o, faces):      # Give a piece of the body the photograph's coordinates. Faces keep their order.
    u = o.data.uv_layers.new(name='mh'); u.data.foreach_set('uv', np.concatenate([VT[FMAP[tuple(f)]] for f in faces]).ravel())
def vuv(o): a = np.zeros(len(o.data.loops) * 2); o.data.uv_layers['mh'].data.foreach_get('uv', a); li = np.zeros(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li); out = np.zeros((len(o.data.vertices), 2)); out[li] = a.reshape(-1, 2); return out
if FOE:
    coatm = mat('drowned', (.060, .072, .066), 'rough_linen', 5, .42, wear=(.17, .19, .17), wearr=(.535, .62), blot=(.022, .034, .030), dirt=(.01, .02, .018), dirta=.85, bump=.5, val=1.5, noise_s=6, attr=[('wet', (.018, .026, .024)), ('salt', (.26, .29, .27))])
    plate = mat('plate', (.20, .115, .070), 'rusty_metal_02', 3, .55, 1, wear=(.48, .44, .38), wearr=(.53, .60), blot=(.055, .080, .066), bump=.5, val=1.4, rough2=.3)
glass = mat('glass', (.98, .62, .22), None, 1, .12, 0, dirta=0, bump=0)
def attr(o, name, w): a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(w, 0, 1).astype(np.float32))
def ss(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)

# ------------------------------------------------------------------ head and hands
hsel = lambda f: isb(f, 'head', 'neck', 'spine3', 'shoulder') and ce(f)[1] > nk[1] - .10
hd, u = grab(Vm, bodyF, hsel, skin, 'head'); mhuv(hd, [f for f in bodyF if hsel(f)]); mod(hd, 'SUBSURF', levels=3)
Q = verts(hd); eyeL = Vm[np.unique(np.concatenate([np.array(f) for f, g in zip(F, GR) if g == 'helper-l-eye']))]; eyeR = Vm[np.unique(np.concatenate([np.array(f) for f, g in zip(F, GR) if g == 'helper-r-eye']))]
eL, eR = (eyeL.max(0) + eyeL.min(0)) / 2, (eyeR.max(0) + eyeR.min(0)) / 2; eRad = (eyeL.max(0) - eyeL.min(0)).max() / 2
Hx = unit(eL - eR); Hc = (eL + eR) / 2; Hz = unit(RO['head'] @ A3(0, 0, 1)); Hz = unit(Hz - Hx * (Hz @ Hx)); Hy = np.cross(Hz, Hx)      # Head frame: x to her left, y up, z out of the face.
def H(p): d = np.asarray(p) - Hc; return np.stack([d @ Hx, d @ Hy, d @ Hz], -1)
def HI(x, y, z): return Hc + Hx * x + Hy * y + Hz * z
lipt = [Vm[mh.target(n)[0]] for n in ('mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-height-incr') if ok(n)]; h = H(Q); LP = H(np.concatenate(lipt)); mouth = LP[np.abs(LP[:, 0]) < .01].mean(0); top = h[:, 1].max()
print('head: eyes to top', round(top, 3), 'mouth', mouth.round(3), 'eye radius', round(eRad, 4))
# Age: brow lines, frown, crow's feet, folds beside the nose, hollows under the cheekbones.
def groove(d, w): return -np.exp(-(d / w) ** 2)
HU = vuv(hd); x, y, z = h.T; ax_ = np.abs(x); front = ss(z, -.045, -.012); wob = .0030 * noise3(Q, 26, 21) + .0012 * noise3(Q, 70, 22); f = np.zeros(len(h))
for i, (y0, amp, wide) in enumerate(((.030, .55, .034), (.0385, 1.0, .050), (.0475, 1.1, .056), (.0570, .9, .052), (.0665, .55, .040))):
    d = y - (y0 + wob * 1.4 - 1.6 * ax_ ** 2 + .0022 * math.sin(i * 2.1)); br_ = .65 + .35 * np.sin(x * (70 + 13 * i) + i * 1.7); f += .00125 * amp * br_ * (groove(d, .0016) + .40 * np.exp(-((ax_ * 0 + d) / .0045) ** 2)) * (1 - ss(ax_, wide * .62, wide)) * front
for x0, amp in ((-.0085, 1.0), (.0070, 1.25), (.0135, .4)): f += .00150 * amp * groove(x - x0 - .10 * (y - .016) * np.sign(x0) - wob * .5, .0017) * ss(y, .002, .012) * (1 - ss(y, .024, .036)) * front
f += .0011 * groove(y - .0035 - wob * .3, .0016) * (1 - ss(ax_, .006, .011)) * front
for sx in (1, -1):
    ex = x * sx - .047; r_ = np.hypot(ex, y); a = np.arctan2(y, ex)
    for a0, am in ((.62, .7), (.30, 1), (.02, 1.1), (-.26, 1), (-.55, .75)): f += .00095 * am * groove((a - a0 - .16 * np.sin(r_ * 150 + a0 * 5)) * r_, .0011) * ss(r_, .008, .015) * (1 - ss(r_, .024 + .006 * am, .036)) * front * (ex > -.004)
    for k_, am in ((0, 1.2), (1, .8), (2, .45)): e_ = np.hypot((x * sx - .031) / 1.35, (y + .004) / 1.0); f += .00090 * am * groove(e_ - (.0165 + .0050 * k_) - wob * .35, .0013) * ss(-y, .003, .010) * (1 - ss(ax_, .048, .058)) * front
    t_ = np.clip((mouth[1] + .030 - y) / .050, -.2, 1.2); fold = x * sx - (.0165 + .0215 * np.clip(t_, 0, 1) ** .75 + wob * .5); f += .0021 * groove(fold, .0027) * ss(t_, -.02, .14) * (1 - ss(t_, .70, 1.05)) * front
    f -= .0016 * np.exp(-((x * sx - .050) / .014) ** 2 - ((y + .052) / .020) ** 2) * front
f += .00030 * noise3(Q, 95, 3) + .00060 * noise3(Q, 34, 6) + .00012 * noise3(Q, 240, 8)
# Wounds of his own: a blade from above the right brow, over the bridge of the nose and down the left cheek; an old burn at the left temple and jaw.
A_, B_ = np.array([-.036, .043]), np.array([.047, -.041]); ab = B_ - A_; tt = ((x - A_[0]) * ab[0] + (y - A_[1]) * ab[1]) / (ab @ ab); perp = ((x - A_[0]) * ab[1] - (y - A_[1]) * ab[0]) / np.linalg.norm(ab) + .0025 * np.sin(tt * 7) + wob * .5
clear = 1 - np.exp(-((ax_ - .031) / .017) ** 4 - ((y - .001) / .0105) ** 4); live = (0 if FOE else 1) * ss(tt, 0, .10) * (1 - ss(tt, .86, 1.0)) * front * clear; wd = .0017 * (.7 + .6 * np.sin(np.clip(tt, 0, 1) * math.pi)); cutv = np.exp(-(perp / wd) ** 2) * live; lipv = np.exp(-((np.abs(perp) - wd * 2.0) / (wd * .9)) ** 2) * live
f += -.0021 * cutv + .0010 * lipv
burn = (0 if FOE else 1) * np.exp(-(((z + .035) / .026) ** 2 + ((y + .005) / .036) ** 2) ** 1.5) * ss(x, .035, .055); burn = ss(np.clip(burn * 1.3 + .45 * noise3(Q, 40, 11) * (burn > .1), 0, 1), .30, .75); f += burn * (.0015 * noise3(Q * A3(1, 1.7, 1), 85, 12) + .0008 * noise3(Q, 170, 14) - .0008); inflate(hd, f)
lp = np.exp(-(((x) / .0255) ** 4 + ((y - mouth[1]) / .0078) ** 2)) * ss(z, mouth[2] - .02, mouth[2] - .006)
my = y - mouth[1]
BM = np.clip(look(BEARD, HU) * 1.1, 0, 1) * ss(-y, .022, .040)
BM = np.maximum(BM, ss(my, .0045, .0080) * (1 - ss(my + .28 * ax_, .0185, .0225)) * (1 - ss(ax_, .036, .042)) * front)      # Moustache.
BM = np.maximum(BM, ss(-my, .0090, .0125) * (1 - ss(-my, .05, .06)) * (1 - ss(ax_, .034, .044)) * front * (1 - .85 * np.exp(-((ax_ - .016) / .006) ** 2 - ((my + .013) / .006) ** 2)))      # Under the lip.
hairl = np.maximum(look(HAIRY, HU) * ss(y + 1.1 * np.clip(-z - .030, 0, .08), .047, .061) * (y > -.045), ss(-z, .085, .11) * ss(y, -.085, -.055))
attr(hd, 'lip', lp * .62); attr(hd, 'scar', np.maximum(burn * .62, lipv * .55)); attr(hd, 'cut', cutv * .92); attr(hd, 'hairline', np.maximum(hairl * .80, BM * .42 * (1 - lp)))
attr(hd, 'sock', .42 * np.exp(-((ax_ - .031) / .017) ** 2 - ((y + .009) / .0095) ** 2) * front + .30 * np.exp(-((ax_ - .018) / .008) ** 2 - ((y - .004) / .010) ** 2) * front)
attr(hd, 'flush', .34 * np.exp(-(x / .016) ** 2 - ((y + .036) / .013) ** 2) * front + .20 * np.exp(-((ax_ - .042) / .017) ** 2 - ((y + .032) / .016) ** 2))
hd['kind'] = 'skin'; part(hd, 'head', 19000, 2.5); PARTS[-1]['cage'] = .004
for s in ('.L', '.R'):
    fsel = lambda f, s=s: isb(f, 'hand', 'foarm') and sideof(f) == s and along(ce(f), 'foarm' + s) > .72
    ha, _ = grab(Vm, bodyF, fsel, skin, 'hand'); mhuv(ha, [f for f in bodyF if fsel(f)]); mod(ha, 'SUBSURF', levels=2); q = verts(ha); inflate(ha, .00015 * noise3(q, 150, 2) + .0004 * noise3(q, 60, 5))
    for n in ('lip', 'scar', 'flush', 'hairline', 'cut', 'sock'): attr(ha, n, np.zeros(len(q)))
    ha['kind'] = 'skin'; part(ha, 'hand' + s, 3400, 1.35); PARTS[-1]['cage'] = .004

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
kd = cKDTree(verts(sk)); mod(sk, 'SMOOTH', iterations=2, factor=.4); mod(sk, 'SOLIDIFY', thickness=.0055, offset=0); mod(sk, 'SUBSURF', levels=1); q = verts(sk); kk = k[kd.query(q)[1]]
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
act(ja); IL = mC.inverted(); bm = __import__('bmesh').new(); bm.from_mesh(ja.data); __import__('bmesh').ops.delete(bm, geom=[f for f in bm.faces if (lambda L: math.hypot(L.x / 1.09, L.z / .88) < .150 and L.y > -.12)(IL @ f.calc_center_median())], context='FACES'); bm.to_mesh(ja.data); bm.free(); BC = bvh([ja, tr, hd])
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
part(join(W, 'studs'), 'fittings', 3000, 1.2)
# The coat's own collar, turned up behind the brass.
CV2 = []; nu, nv = 56, 9
for j in range(nv + 1):
    k = j / nv
    for i in range(nu + 1):
        a = math.radians(-142) + math.radians(284) * i / nu; open_ = abs(i / nu * 2 - 1); r_ = .122 + .050 * k ** 1.4 + .020 * open_ ** 3 * k; hgt = -.030 + (.150 - .050 * open_ ** 4) * k; CV2.append(np.array(mC @ Vec((r_ * 1.10 * math.sin(a), hgt + .004 * math.sin(a * 5) * k, -r_ * .98 * math.cos(a)))))
sc_ = obj('storm', CV2, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], coatm); mod(sc_, 'SOLIDIFY', thickness=.008, offset=0); mod(sc_, 'SUBSURF', levels=2); q = verts(sc_); inflate(sc_, .0016 * noise3(q, 30, 4) + .0008 * noise3(q, 80, 5)); attr(sc_, 'wet', np.zeros(len(q))); attr(sc_, 'salt', .30 * ss(noise3(q, 22, 5) + .8 * noise3(q, 75, 6), .35, .9)); sc_['kind'] = 'cloth'
if FOE: bpy.data.objects.remove(sc_)
else: part(sc_, 'spine3', 2200)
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
    part(join(R_, 'wrap'), 'foarm' + sd, 5200, 1.1); PARTS[-1]['cage'] = .004

# Boots: heavy, blunt, with a welted sole.
for sd in ('.L', '.R'):
    fr = RO['foot' + sd]; bo, _ = grab(Vm, bodyF, lambda f, sd=sd: isb(f, 'foot', 'toe', 'shin') and sideof(f) == sd and (not isb(f, 'shin') or along(ce(f), 'shin' + sd) > .50), bootm, 'boot'); inflate(bo, .013); act(bo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.fill_holes(sides=0); bpy.ops.object.mode_set(mode='OBJECT')
    mod(bo, 'REMESH', mode='VOXEL', voxel_size=.006); mod(bo, 'SMOOTH', iterations=24, factor=.5); inflate(bo, .009); q = verts(bo); loc = (q - J['foot' + sd]) @ fr; toe = ss(loc[:, 2], .06, .13); q[:, 1] += toe * .012 * ss(q[:, 1], .02, .05); q[:, 1] = np.maximum(q[:, 1], .012); setv(bo, q)
    an = ss(q[:, 1], .10, .16) * (1 - ss(q[:, 1], .24, .32)); inflate(bo, an * .0045 * np.sin(q[:, 1] * 150 + 2.2 * noise3(q, 12, 3)) + .0012 * noise3(q, 28, 6)); q = verts(bo); line = .105 + .018 * noise3(q, 13, 2)
    attr(bo, 'salt', .95 * np.exp(-((q[:, 1] - line) / .009) ** 2) * ss(noise3(q, 45, 3), -.3, .1) + .6 * np.exp(-((q[:, 1] - line - .035) / .006) ** 2) * ss(noise3(q, 40, 7), -.05, .25) + .35 * ss(noise3(q, 25, 9), .15, .5)); part(bo, 'body', 3600)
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

# ------------------------------------------------------------------ the placeholder warden's hood and his three loose plates
if FOE:
    def piece(src, sel, push, thick, m, smooth, name):
        P_ = verts(src); keep = [list(f.vertices) for f in src.data.polygons if sel(P_[list(f.vertices)].mean(0))]; u_ = sorted({i for f in keep for i in f}); rm_ = {v: i for i, v in enumerate(u_)}; o = obj(name, P_[u_], [[rm_[i] for i in f] for f in keep], m); inflate(o, push); mod(o, 'SMOOTH', iterations=smooth, factor=.5); mod(o, 'SOLIDIFY', thickness=thick, offset=1); return o
    ho = piece(hd, lambda c: (lambda q_: q_[1] > -.13 and (q_[2] < -.030 + .35 * max(0, q_[1] - .045) or q_[1] > .070))(H(c)), .024, .006, coatm, 26, 'hood'); q = verts(ho); inflate(ho, .004 * noise3(q, 18, 3)); attr(ho, 'wet', ss(noise3(q, 6, 2), 0, .4)); attr(ho, 'salt', .3 * ss(noise3(q, 30, 5), .2, .6)); ho['kind'] = 'cloth'; part(ho, 'head', 2600)
    for i_, (nm, c0, rx, ry) in enumerate((('left', JP['uparm.L'] + A3(.045, .02, 0), .115, .11), ('right', JP['uparm.R'] + A3(-.045, .02, 0), .115, .11), ('chest', s3 + A3(0, -.02, .16), .150, .150))):
        pl = piece(ja, lambda c, c0=c0, nm=nm: (abs(c[0] - c0[0]) < rx and abs(c[1] - c0[1]) < ry and (c[2] > s3[2] + .06 if nm == 'chest' else c[1] > c0[1] - .075)), .026, .007, plate, 14, 'plate_' + nm); mod(pl, 'SUBSURF', levels=1); q = verts(pl); inflate(pl, .0030 * noise3(q, 14, 7) + .0010 * noise3(q, 60, 8)); act(pl); bpy.ops.object.shade_smooth_by_angle(angle=.8); pl['plate'] = i_ + 1; part(pl, 'spine3' if nm == 'chest' else 'uparm' + ('.L' if nm == 'left' else '.R'), 1100); PARTS[-1]['cage'] = .006

# ------------------------------------------------------------------ eyes
GAZE = unit(Hz)
def eyemat():
    m = bpy.data.materials.new('eye'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear(); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'tone'; at.attribute_type = 'GEOMETRY'
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); em = N.new('ShaderNodeEmission'); em2 = N.new('ShaderNodeEmission'); L.new(at.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .08; L.new(at.outputs['Color'], em.inputs[0]); em2.inputs[0].default_value = (1, .07, 0, 1); L.new(bs.outputs[0], out.inputs[0]); m['io'] = [bs.name, em.name, em2.name, out.name]; return m
def eyeball(c0, sd):
    """Pale irises with dark rims, fibres and veins, painted per point on a dense ball. The cornea bulges."""
    A = np.r_[0, np.linspace(.02, .62, 74), np.linspace(.65, math.pi * .62, 26)]; K = 200; Pv = []; C = []; fr = np.array(frame(c0, GAZE, Hy).to_3x3()); g_ = np.random.default_rng(sd); fib = g_.normal(0, 1, K); fib2 = np.convolve(np.r_[fib, fib, fib], np.ones(3) / 3, 'same')[K:2 * K]; coarse = np.interp(np.arange(K), np.arange(0, K, 8), g_.normal(0, 1, len(range(0, K, 8))), period=K); iris = .485; pup = .165
    for a in A:
        bul = 1 + .055 * max(0, 1 - (a / .52) ** 2) ** 1.0
        for k in range(K):
            q = 2 * math.pi * k / K; Pv.append(c0 + fr @ (eRad * bul * A3(math.sin(a) * math.cos(q), math.cos(a), math.sin(a) * math.sin(q))))
            t = (a - pup) / (iris - pup); fbr = .5 + .22 * fib2[k] + .16 * coarse[k]
            if t < 0: c = A3(.003, .003, .003)
            elif t < 1:
                c = A3(.215, .250, .215) * (.55 + .9 * fbr * (1 - .35 * t)); c = c * (1 - .35 * math.exp(-(t / .10) ** 2)) + A3(.24, .150, .050) * math.exp(-((t - .16) / .15) ** 2) * (.4 + .6 * fbr); c = c * (1 - .86 * float(ss(t, .72, 1.0)))
            else: w_ = float(ss(a, iris, iris + .09)); vein = max(0, math.sin(q * 9 + 3 * math.sin(a * 6) + coarse[k])) ** 18; c = A3(.030, .032, .030) * (1 - w_) + w_ * (A3(.46, .39, .355) * (1 - .30 * float(ss(a, .7, 1.25)))) ; c = c * (1 - A3(.15, .55, .55) * vein * .55 * float(ss(a, .60, 1.0)))
            C.append(c)
    o = obj('eye', Pv, [(j * K + k, (j + 1) * K + k, (j + 1) * K + (k + 1) % K, j * K + (k + 1) % K) for j in range(len(A) - 1) for k in range(K)], EYE); at_ = o.data.attributes.new('tone', 'FLOAT_COLOR', 'POINT'); at_.data.foreach_set('color', np.c_[np.array(C), np.ones(len(C))].astype(np.float32).ravel()); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); return o
EYE = eyemat(); eo = join([eyeball(eL, 1), eyeball(eR, 2)], 'eyes'); eo['kind'] = 'eye'; part(eo, 'head', 2600, 4.2); PARTS[-1]['cage'] = .002

# ------------------------------------------------------------------ hair and beard: strand cards combed over the head
BHEAD = bvh([hd]); Qs = verts(hd); hs = H(Qs); Nn = np.zeros(len(Qs) * 3); hd.data.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3); rg = np.random.default_rng(5); HAIR = []
def scatter(mask, gap, least):
    pick = []; seen = {}
    for i in rg.permutation(np.where(mask > least)[0]):
        c_ = tuple(np.floor(Qs[i] / gap).astype(int))
        if c_ in seen: continue
        seen[c_] = 1; pick.append(i)
    return np.array(pick)
def comb(roots, normals, flow, L, W, lift, tone, seg, hug, drop=.0, wave=.0, clump=.012, stray=.08, taper=.45, under=.0015):
    """Grow each card step by step: along the comb direction, kept clear of the skin, pulled down by its weight."""
    VV = []; FF = []; UV = []; CO = []; NN = []; cl_ = {}; drop = np.broadcast_to(drop, len(roots))
    for p, n, d, l, w, li, t, hg, dr in zip(roots, normals, flow, L, W, lift, tone, hug, drop):
        key = tuple(np.floor(p / clump).astype(int)); ph, bend_, kx = cl_.setdefault(key, (rg.random() * 6.28, rg.normal(0, 1, 3), rg.normal(0, .12)))
        d = unit(d - n * (d @ n) + rg.normal(0, stray, 3) + bend_ * stray * .8); q = p - n * under; v = unit(d * (1 - li) + n * li); b = len(VV); tile = rg.integers(8); rnd = rg.random(); step_ = l / seg; Pp = [q]; Dd = [v]; Uu = [n]
        for i in range(seg):
            k = (i + 1) / seg; c, nn, _, dist = BHEAD.find_nearest(Vec(q)); nn = np.array(nn); side = np.cross(v, nn); want = d - nn * (d @ nn)
            v = unit(v * .62 + unit(want + 1e-6) * .38 * (1 - .4 * k) + A3(0, -1, 0) * dr * k + side * wave * math.sin(ph + k * 7.5) + nn * kx * .25); q = q + v * step_
            c, nn, _, dist = BHEAD.find_nearest(Vec(q)); nn = np.array(nn); gap_ = (q - np.array(c)) @ nn; need = hg * math.sin(math.pi * min(1, .18 + .72 * k)) + .0008
            if gap_ < need: q = q + nn * (need - gap_)
            elif gap_ > need * 1.6 + .004: q = q - nn * (gap_ - need * 1.6 - .004) * .45
            v = unit(q - Pp[-1]); Pp.append(q); Dd.append(v); Uu.append(nn)
        roll = rg.normal(0, .30)
        for i in range(seg + 1):
            k = i / seg; s_ = unit(np.cross(Dd[i], Uu[i])); s_ = unit(s_ + Uu[i] * roll); w_ = w * (1 - taper * k)
            for sg in (-1, 1): VV.append(Pp[i] + s_ * sg * w_ / 2); UV.append(((tile + (sg + 1) / 2) / 8, k)); CO.append((t, k, rnd)); NN.append(unit(Uu[i] + Dd[i] * .15 + s_ * sg * .45))
            if i < seg: a = b + i * 2; FF += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    HAIR.append(dict(v=np.array(VV), f=np.array(FF), uv=np.array(UV), c=np.array(CO), n=np.array(NN)))
def few(n): return max(1, int(n))
# Scalp: long on top and thrown back, shorter and flatter over the ears, down to the collar behind.
def scalp(gap, least, scale, lift0, hug0, width, seg, n_max, stray, wh):
    pk = scatter(hairl, gap, least); ear = (np.abs(hs[pk, 0]) > .062) & (hs[pk, 1] < .020) & (hs[pk, 1] > -.055) & (hs[pk, 2] > -.115) & (hs[pk, 2] < -.050); pk = pk[~ear]
    pk = pk[:n_max] if len(pk) > n_max else pk; hp = hs[pk]; tl = ss(hp[:, 1], .045, .095); bk = ss(-hp[:, 2], .09, .15); sdx = np.sign(hp[:, 0]); fr_ = ss(hp[:, 2], -.075, -.030)
    fl = -Hz * 1.0 + Hy * (.75 * fr_ * tl - .55 * (1 - tl) - .75 * bk)[:, None] + Hx * (sdx * .34 * (1 - bk) + .22 * tl * np.where(hp[:, 0] > -.018, 1, -1))[:, None]
    L_ = (.060 + .085 * tl - .012 * bk * (1 - tl)) * scale * (.78 + .44 * rg.random(len(pk))); wt = np.clip(wh + .22 * ss(np.abs(hp[:, 0]), .045, .065) + .18 * fr_ + rg.normal(0, .16, len(pk)), 0, 1)
    comb(Qs[pk], Nn[pk], fl, L_, width * (.8 + .5 * rg.random(len(pk))), lift0 * (.35 + .65 * tl) * (.6 + .6 * fr_), wt, seg, hug0 * (.40 + .95 * tl), .10 + .10 * (1 - tl), .10, stray=stray); return len(pk)
hc_ = [scalp(.0050, .35, .80, .30, .009, .0115, 6, 860, .06, .34), scalp(.0052, .30, 1.0, .52, .019, .0105, 7, 780, .09, .60), scalp(.0085, .30, 1.12, .66, .026, .0052, 7, 300, .20, .74)]
# Beard: dark under the lip, white down the chin, thin where the burn runs.
bm_ = BM * (1 - burn * .85) * (1 - .9 * lp); bk_ = scatter(bm_, .0039, .30); hb = hs[bk_]; chin = np.exp(-(hb[:, 0] / .026) ** 2) * ss(-(hb[:, 1] - mouth[1]), .010, .030); lipu = (hb[:, 1] > mouth[1] + .002) & (np.abs(hb[:, 0]) < .036); side_ = np.sign(hb[:, 0] + 1e-6)
fb = -Hy * 1.0 + Hx * (side_ * np.where(lipu, .95, .10 + .15 * (1 - chin)))[:, None] + Hz * np.where(lipu, .05, .15 + .35 * chin)[:, None] - Hz * (.45 * ss(np.abs(hb[:, 0]), .040, .060))[:, None]
Lb = np.where(lipu, .017, .011 + .010 * ss(-(hb[:, 1] - mouth[1]), .0, .03) + .016 * chin) * (.7 + .6 * rg.random(len(bk_))); wb = np.clip(.40 + .38 * chin - .22 * lipu + .16 * ss(np.abs(hb[:, 0]), .045, .062) + rg.normal(0, .20, len(bk_)), 0, 1)
comb(Qs[bk_], Nn[bk_], fb, Lb, np.full(len(bk_), .0058) * (.8 + .5 * rg.random(len(bk_))), .34 + .16 * chin, wb, 3, np.where(lipu, .0030, .0040 + .0070 * chin), .10, .30, clump=.007, stray=.22, taper=.60)
st_ = rg.choice(len(bk_), 420); comb(Qs[bk_][st_], Nn[bk_][st_], fb[st_], Lb[st_] * 1.35, np.full(420, .0030), np.full(420, .55), np.clip(wb[st_] + .15, 0, 1), 3, np.full(420, .0075), .05, .45, clump=.004, stray=.42, taper=.5)
# Brows: heavy, nearly black, broken by the scar.
bp_ = []; bd_ = []; kdh = cKDTree(np.c_[hs[:, :2], hs[:, 2] * .15])
for sx in (1, -1):
    for i in range(430):
        u_ = rg.random() ** .9; v_ = np.clip(rg.normal(0, .5), -1.1, 1.1); X = sx * (.0105 + .046 * u_); Y = .0092 + .0150 * u_ ** .8 - .0095 * max(0, u_ - .62) ** 1.2 * 2.2 + v_ * .0043 * (1 - .60 * u_); ix = kdh.query([X, Y, .0], k=1)[1]
        if cutv[ix] > .25: continue
        bp_.append(ix); bd_.append(Hx * sx * (.35 + u_) + Hy * (.95 * (1 - u_) ** 1.5 - .40 * u_ - v_ * .45))
nb = len(bp_); bp_ = np.array(bp_); comb(Qs[bp_], Nn[bp_], np.array(bd_), .0120 * (.7 + .6 * rg.random(nb)), np.full(nb, .0040), np.full(nb, .30), np.clip(.05 + rg.normal(0, .10, nb), 0, .4), 2, np.full(nb, .0026), .02, .12, clump=.004, stray=.16, taper=.5)
# Lashes.
lx = []; ld = []; ln = []
for c0 in (eL, eR):
    ring_ = Qs[(np.linalg.norm(Qs - c0, axis=1) < eRad * 1.22) & (hs[:, 2] > H(c0)[2] + eRad * .35)]; hr_ = H(ring_) - H(c0)
    for a in np.linspace(.35, math.pi - .35, 46):
        w_ = hr_[:, :2] @ A3(math.cos(a), math.sin(a), 0)[:2]; near_ = np.abs(np.arctan2(hr_[:, 1], hr_[:, 0]) - a) < .10
        if near_.any(): j_ = np.where(near_)[0][np.argmin(np.hypot(hr_[near_, 0], hr_[near_, 1]))]; lx.append(ring_[j_]); ln.append(Hy * .8 + Hz * .6); ld.append(Hz * 1.0 + Hy * .35 + Hx * math.cos(a) * .55)
if lx: comb(np.array(lx), np.array([unit(a) for a in ln]), np.array(ld), np.full(len(lx), .0075), np.full(len(lx), .0022), np.full(len(lx), .15), np.full(len(lx), .0), 2, np.full(len(lx), .0), -.10, 0, stray=.05, under=.0003)
if FOE: HAIR = HAIR[3:5]          # Beard only; the hood covers the rest.
print('hair cards', hc_, 'beard', len(bk_), 'brows', nb, 'lashes', len(lx), 'triangles', sum(len(h_['f']) for h_ in HAIR), flush=True)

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
    hairmesh(); sc = s; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .26, .27, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.view_settings.view_transform = 'AgX'
    def light(d, e, c_, an): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = c_; l.angle = an; o = link(bpy.data.objects.new('l', l)); o.rotation_euler = Vec(d).to_track_quat('Z', 'Y').to_euler()
    light(A3(.91, .19, -.42), 7, (1, .6, .38), .02); light(A3(-.2, .9, 1), .7, (.75, .7, 1), 1.5)
    gr_ = obj('ground', [(-6, 0, -6), (6, 0, -6), (6, 0, 6), (-6, 0, 6)], [(3, 2, 1, 0)], under)
    def shot(name, at, dist_, az, h_, fov, rx, ry):
        c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); a = math.radians(az); o.location = at + A3(math.sin(a) * dist_, h_, math.cos(a) * dist_); 
        z = unit(np.array(o.location) - at); x = unit(np.cross(A3(0, 1, 0), z)); y = np.cross(z, x); o.matrix_world = Mat(((x[0], y[0], z[0], o.location[0]), (x[1], y[1], z[1], o.location[1]), (x[2], y[2], z[2], o.location[2]), (0, 0, 0, 1))); c.angle = math.radians(fov); sc.camera = o; sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = f'{OUT}/ivara_{name}.png'; bpy.ops.render.render(write_still=True)
    want = sys.argv[3].split(',') if len(sys.argv) > 3 else ['full', 'face']
    if 'full' in want: shot('full', A3(0, .98, 0), 4.2, 32, .15, 32, 760, 1000)
    if 'face' in want: shot('face', HI(0, -.005, -.05), 1.05, 30, .02, 20, 900, 1000)
    if 'side' in want: shot('side', HI(0, -.005, -.07), 1.05, 95, .02, 21, 800, 900)
    if 'front' in want: shot('front', HI(0, -.005, -.05), 1.05, 0, .0, 20, 800, 900)
    if 'chest' in want: shot('chest', A3(-.05, 1.40, 0), 2.2, 38, .1, 20, 760, 760)
    if 'blade' in want: shot('blade', POLE_AT + POLE_DIR * 1.75, 2.2, 38, .1, 24, 760, 760)
    if 'back' in want: shot('back', A3(0, .98, 0), 4.2, 212, .15, 32, 760, 1000)
    sys.exit()

# ------------------------------------------------------------------ bake high to low and export one GLB
t0 = time.time(); s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; los = []; THIN = .50 if FOE else .72
for p in PARTS: p['tris'] = int(p['tris'] * (THIN if p['w'] != 'head' else (.45 if FOE else .84)))
for i, p in enumerate(PARTS):
    h = p['hi']; h.modifiers.clear(); lo = h.copy(); lo.data = h.data.copy(); link(lo); lo.name = f'lo{i}'; mod(lo, 'TRIANGULATE'); mod(lo, 'WELD', merge_threshold=1e-5); n = len(lo.data.polygons)
    if n > p['tris']: mod(lo, 'DECIMATE', ratio=p['tris'] / n)
    lo.data.materials.clear(); p['lo'] = lo; los.append(lo); lo.data.polygons.foreach_set('use_smooth', [True] * len(lo.data.polygons))
    try: act(lo); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception: pass
    for a in [a.name for a in lo.data.attributes if a.name in ('wet', 'salt', 'lip', 'scar', 'cut', 'sock', 'flush', 'hairline', 'tone')]: lo.data.attributes.remove(lo.data.attributes[a])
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
for i, p in enumerate(PARTS): p['n'] = len(p['lo'].data.vertices)
pid = np.concatenate([np.full(p['n'], i) for i, p in enumerate(PARTS)]); low = join(los, WHO); ao = bpy.data.images.new('ivao', SIZE // 2, SIZE // 2); ao.colorspace_settings.name = 'Non-Color'; tn.image = ao; s.cycles.samples = 24; act(low); s.world = s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance = .30; bpy.ops.object.bake(type='AO', use_selected_to_active=False, use_clear=True, margin=8); print('baked ao', round(time.time() - t0), flush=True)
from PIL import Image
def arr(im): a = np.zeros(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8)
orm = arr(I['o']); orm[:, :, 0] = np.array(Image.fromarray(arr(ao)).resize((SIZE, SIZE), 3))[:, :, 0]
for n_, a_ in (('color', arr(I['c'])), ('orm', orm), ('normal', arr(I['n']))): Image.fromarray(a_).save(f'{OUT}/{WHO}_{n_}.png')

# ------------------------------------------------------------------ skeleton, weights, expressions, export
COLS, ROWS = 10, 4; BONES = list(mh.BN) + ['weapon'] + [f'skirt{c}_{k}' for c in range(COLS) for k in range(ROWS)]; PARENT = [mh.PAR[b] for b in mh.BN] + [None] + [f'skirt{c}_{k - 1}' if k else 'hips' for c in range(COLS) for k in range(ROWS)]
rest_sk = kd.data.reshape(NV + 1, NU + 1, 3) if len(kd.data) == (NV + 1) * (NU + 1) else None; assert rest_sk is not None
HEAD_ = {b: J[b] for b in mh.BN}; HEAD_['weapon'] = POLE_AT; TIPS = []
for c in range(COLS):
    i_ = round(c * NU / (COLS - 1))
    for k in range(ROWS): HEAD_[f'skirt{c}_{k}'] = rest_sk[round(k * NV / ROWS), i_]
    TIPS.append(rest_sk[NV, i_].tolist())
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
    if w == 'skirt':
        g_ = kd.query(q)[1]; col = (g_ % (NU + 1)) / NU * (COLS - 1); t = (g_ // (NU + 1)) / NV * ROWS; c0 = np.minimum(col.astype(int), COLS - 2); fc = col - c0; b_ = np.clip(t - .5, 0, ROWS - 1 - 1e-6); r0 = b_.astype(int); fr_ = b_ - r0; hp_ = 1 - ss(t, .05, .55)
        for dc, wc_ in ((0, 1 - fc), (1, fc)):
            for dr, wr__ in ((0, 1 - fr_), (1, fr_)): np.add.at(out_, (np.arange(len(q)), len(mh.BN) + 1 + (c0 + dc) * ROWS + np.minimum(r0 + dr, ROWS - 1)), wc_ * wr__ * (1 - hp_))
        out_[:, IX['hips']] += hp_; return out_
    out_[:, IX[w]] = 1; return out_
def four(W_): ix_ = np.argsort(-W_, 1)[:, :4]; w_ = np.take_along_axis(W_, ix_, 1); return ix_.astype(np.uint16), (w_ / w_.sum(1, keepdims=True)).astype(np.float32)
q = verts(low); Wm = np.zeros((len(q), NB)); PL = np.zeros(len(q))
for i, p in enumerate(PARTS): m_ = pid == i; Wm[m_] = carried(p['w'], q[m_]); PL[m_] = p['hi'].get('plate', 0)
def faces_at(q):      # Expressions, carried over from the body mesh. Only the face moves.
    d, i_ = B_.query(q, k=6); w_ = 1 / (d + .0015) ** 2; w_ /= w_.sum(1, keepdims=True); near__ = ss(H(q)[:, 2], -.075, -.035)[:, None] * (np.linalg.norm(H(q), axis=1) < .16)[:, None]; return {k_: ((D_[bi][i_] * w_[..., None]).sum(1) * near__).astype(np.float32) for k_, D_ in DELTA.items()}
FM = faces_at(q); headp = np.isin(pid, [i for i, p in enumerate(PARTS) if p['w'] == 'head' and p['hi'].get('kind') == 'skin'])
for k_ in FM: FM[k_][~headp] = 0
me = low.data; me.calc_loop_triangles(); Tt = me.loop_triangles; tri = np.zeros(len(Tt) * 3, int); Tt.foreach_get('loops', tri); nl = len(me.loops); lv = np.zeros(nl, int); me.loops.foreach_get('vertex_index', lv); uv_ = np.zeros(nl * 2); me.uv_layers[0].uv.foreach_get('vector', uv_); uv_ = uv_.reshape(-1, 2); no = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); mk = np.zeros(len(q) * 3, np.float32); me.attributes['_MASK'].data.foreach_get('vector', mk); mk = mk.reshape(-1, 3); mk[:, 2] = PL
key = np.concatenate([lv[tri][:, None], np.round(uv_[tri] * 16384), np.round(no[tri] * 80)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); Lp = tri[first]; vi = lv[Lp]; jx, jw = four(Wm[vi]); f4 = lambda a: np.asarray(a, np.float32)
body = dict(v=f4(q[vi]), n=f4(no[Lp]), uv=f4(np.c_[uv_[Lp][:, 0], 1 - uv_[Lp][:, 1]]), mask=f4(mk[vi]), j=jx, w=jw, f=inv.ravel().astype(np.uint32), **{'m_' + k_: a[vi] for k_, a in FM.items()})
# A light stand-in for shadows and speed, with a cap in place of the strands.
sh = low.copy(); sh.data = low.data.copy(); link(sh); mod(sh, 'DECIMATE', ratio=min(1, 13500 / len(sh.data.polygons))); mod(sh, 'TRIANGULATE'); caps = [sh]
for mask_, push_ in ((hairl, .020), (BM, .007)):
    if FOE and mask_ is hairl: continue
    P_ = verts(hd); fs = [list(f.vertices) for f in hd.data.polygons if mask_[list(f.vertices)].mean() > .35]; u_ = sorted({i for f in fs for i in f}); rm_ = {v: i for i, v in enumerate(u_)}; o = obj('cap', (P_ + Nn * push_)[u_], [[rm_[i] for i in f] for f in fs], None); mod(o, 'DECIMATE', ratio=900 / max(900, len(fs))); mod(o, 'TRIANGULATE'); caps.append(o)
qs_ = [verts(o) for o in caps]; ks = cKDTree(q); sj = [four(Wm[ks.query(qs_[0])[1]])] + [four(near_body(a, ('head',))) for a in qs_[1:]]; off_ = np.cumsum([0] + [len(a) for a in qs_]); sf = np.concatenate([np.array([[v + off_[i] for v in f.vertices] for f in o.data.polygons]) for i, o in enumerate(caps)]); pls = np.concatenate([PL[ks.query(qs_[0])[1]]] + [np.zeros(len(a)) for a in qs_[1:]])
shade = dict(v=f4(np.concatenate(qs_)), j=np.concatenate([a[0] for a in sj]), w=np.concatenate([a[1] for a in sj]), f=sf.ravel().astype(np.uint32), mask=f4(np.c_[pls * 0, pls * 0, pls]))
b = 0; hf = []
for h_ in HAIR: hf.append(h_['f'] + b); b += len(h_['v'])
hv = np.concatenate([h_['v'] for h_ in HAIR]); hf = np.concatenate(hf); T_ = np.zeros_like(hv)
for a_, b_ in ((hf[0::2, 1], hf[0::2, 2]), (hf[1::2, 0], hf[1::2, 2])): T_[a_] += hv[b_] - hv[a_]; T_[b_] += hv[b_] - hv[a_]
T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; hj, hw = four(near_body(hv, ('head',))); FH = faces_at(hv)
hair = dict(v=f4(hv), n=f4(np.concatenate([h_['n'] for h_ in HAIR])), uv=f4(np.concatenate([h_['uv'] for h_ in HAIR])), tint=f4(np.concatenate([h_['c'] for h_ in HAIR])), along=f4(T_), j=hj, w=hw, f=hf.ravel().astype(np.uint32), **{'m_' + k_: a for k_, a in FH.items()})
np.savez(f'{OUT}/{WHO}.npz', **{f'{m_}__{k_}': a for m_, d_ in (('body', body), ('shade', shade), ('hair', hair)) for k_, a in d_.items()})
json.dump(dict(bones=BONES, parent=PARENT, head=[np.asarray(HEAD_[b_]).tolist() for b_ in BONES], tips=TIPS, columns=COLS, rows=ROWS, faces=list(FACES), grips={g_[1]: dict(pos=(RO['hand' + g_] @ np.array(GRIPS[g_]['pos'])).tolist(), dir=(RO['hand' + g_] @ np.array(GRIPS[g_]['dir'])).tolist(), palm=(RO['hand' + g_] @ np.array(GRIPS[g_]['palm'])).tolist()) for g_ in GRIPS}, lamp=LAMP.tolist(), eyes=[eL.tolist(), eR.tolist()], eyeRadius=float(eRad), face=Hc.tolist(), waist=float(wy), tall=TALL), open(f'{OUT}/{WHO}_rig.json', 'w'))
print('EXPORT', WHO, 'body', len(body['f']) // 3, 'hair', len(hf), 'shade', len(sf), 'DONE', round(time.time() - t0))
