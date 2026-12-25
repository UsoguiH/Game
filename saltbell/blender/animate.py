"""Builds every fight clip on the shared skeleton. Usage: animate.py <out.npz>
Weapon-led: each clip says where the blade, chest and hips go and when; the solver finds the joints. Hips lead, then
shoulders, hands and blade. Standing sway and the stagger come from CMU motion capture (see ASSETS_NEEDED.md).
Fighter frame: R to their right, U up, F toward the opponent. The rig faces +z, so R is -x."""
import os, sys, json, math
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
OUT = os.environ.get('SALTBELL_OUT', './raw'); MOCAP = os.environ.get('SALTBELL_MOCAP', './sources/cmu-mocap/data'); FPS = 60
RIG = json.load(open(f'{OUT}/ivara_rig.json')); J = {b: np.array(h) for b, h in zip(RIG['bones'], RIG['head'])}; GR = {k: {a: np.array(b) for a, b in v.items()} for k, v in RIG['grips'].items()}
BN = [b for b in RIG['bones'] if not b.startswith('skirt') and b != 'weapon']; PAR = dict(zip(RIG['bones'], RIG['parent']))
FRONT, GAP = .78, .48          # Front hand from the butt of the shaft, and the distance back to the rear hand.
A3 = lambda *a: np.array(a, float)
unit = lambda v: v / (np.linalg.norm(v) + 1e-12)
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
lerp = lambda a, b, t: a + (b - a) * t
ss = lambda x: (lambda k: k * k * (3 - 2 * k))(clamp(x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3
rad = math.radians

# ------------------------------------------------------------------ the pose: named numbers in one vector
K = 'hipR hipU hipF pyaw ptilt lean side twist nod hyaw gripR gripU gripF dirR dirU dirF eR eU eF gap LR LF LU Ly RR RF RU Ry'.split(); IX = {k: i for i, k in enumerate(K)}
GROUP = dict(hip='hipR hipU hipF pyaw ptilt LR LF LU Ly RR RF RU Ry', chest='lean side twist', head='nod hyaw', grip='gripR gripU gripF gap', blade='dirR dirU dirF eR eU eF'); GI = {g: np.array([IX[k] for k in v.split()]) for g, v in GROUP.items()}
def P(base=None, **kw):
    v = np.zeros(len(K)) if base is None else base.copy()
    for k, x in kw.items(): v[IX[k]] = x
    return v
def add(v, **kw): return P(v, **{k: v[IX[k]] + x for k, x in kw.items()})
STANCE = dict(LR=-.13, LF=.36, Ly=-6, RR=.17, RF=-.43, Ry=52, gap=GAP)
GUARD = dict(ivara=P(**STANCE, hipR=.01, hipU=.812, hipF=-.04, pyaw=36, ptilt=3, lean=13, side=2, twist=26, nod=-2, hyaw=6, gripR=.25, gripU=1.02, gripF=.34, dirR=-.13, dirU=.14, dirF=.99, eR=-.15, eU=-1, eF=0),
             warden=P(**STANCE, hipR=.0, hipU=.83, hipF=-.05, pyaw=30, ptilt=2, lean=9, side=-2, twist=20, nod=9, hyaw=4, gripR=.27, gripU=1.13, gripF=.42, dirR=-.24, dirU=.82, dirF=.55, eR=0, eU=-.4, eF=1))
def mix(a, b, t):
    """Blend, taking the blade round the front of the body when the two directions oppose."""
    o = a + (b - a) * t; da, db = a[IX['dirR']:IX['dirF'] + 1], b[IX['dirR']:IX['dirF'] + 1]; dot = da @ db; arc = math.sin(math.pi * t) * (.35 - dot) * .9 if dot < .35 else 0; o[IX['dirF']] += arc; o[IX['gripF']] += arc * .05
    if a[IX['gripR']] * b[IX['gripR']] < -.004: up = math.sin(math.pi * t); o[IX['dirU']] += 1.1 * up; o[IX['gripF']] += .16 * up; o[IX['gripU']] += .04 * up      # Changing sides: the blade goes up and the shaft passes in front.
    return o

def arc(px, py, th, weight=1.):
    """The heart of the readability. `th` runs along the blade's path: negative is wound up, 0 is contact straight ahead, positive is follow-through."""
    k = clamp(th / 100, -1.3, 1.15); back, through, near = max(0, -k), max(0, k), max(0, 1 - abs(k)); s, c = math.sin(rad(th)), math.cos(rad(th)); v = abs(py)
    p = P(P(**STANCE), dirF=c, dirR=px * s, dirU=py * s + (.10 + back * .34) * (1 - v), eR=px * c, eU=py * c, eF=-s, gripR=.05 + px * k * .34 + v * .16, gripU=1.15 + py * k * (.52 if py < 0 else .32) * (.7 if k > 0 else 1), gripF=.34 + near * .25 - back * .16,
          twist=8 + px * k * 62 + v * k * 24, side=px * k * 11, pyaw=22 + px * k * 34 + v * k * 14, hipR=px * k * .06, hipF=-.15 * back * weight + .15 * near + .12 * through, hipU=.825 - .05 * near, lean=9 + 12 * near, ptilt=3 + 5 * near, hyaw=4, LF=.36 + .24 * near + .20 * through)
    if py < 0: p = add(p, hipU=.075 * back - .15 * through, lean=-24 * back * weight + 28 * through, ptilt=-6 * back + 9 * through, nod=-10 * back + 6 * through)      # Overhead: tall and open, then folded over the blade.
    elif py > 0: p = add(p, hipU=-.20 * back * min(1.15, weight) + .075 * through, lean=26 * back - 16 * through, ptilt=8 * back, nod=-16 * back)           # Rising: coiled low with the blade dragged behind, then tall.
    else: p = add(p, hipU=-.065 * back * weight, lean=5 * back)
    if v:       # The shaft runs past the right hip and slants in to the middle of the target.
        p = add(p, gripR=.05); a = rad(9) * near; p[IX['dirR']] -= math.sin(a) * abs(c)
    else:       # The shaft stays on the side the blade is going to. The body turns with it, so it never has to pass through him.
        tw = .58 * th if th < 0 else .92 * th; sd = lerp(.27, .02, clamp(-th / 100)); fw_ = .36 + .16 * near; q = rad(tw); p = P(p, twist=px * tw + 4, pyaw=18 + px * tw * .62, hyaw=-px * tw * .10, gripR=px * (sd * math.cos(q) + fw_ * math.sin(q)), gripF=fw_ * math.cos(q) - sd * math.sin(q)); t2 = rad(th - 11); p = P(p, dirR=px * math.sin(t2), dirF=math.cos(t2), eR=px * math.cos(t2), eF=-math.sin(t2))
    return add(p, Ry=-10 * through)

# ------------------------------------------------------------------ motion capture: how a real body stands, and how it loses its balance
def bvh(clip):
    L = open(f'{MOCAP}/{int(clip.split("_")[0]):03d}/{clip}.bvh').read().split('\n'); nm, pr, of, ch, st, i = [], [], [], [], [], 0
    while not L[i].startswith('MOTION'):
        w = L[i].split()
        if w and w[0] in ('ROOT', 'JOINT'): nm.append(w[1]); pr.append(st[-1] if st else -1); of.append(None); ch.append(None); cur = len(nm) - 1
        elif w and w[0] == 'End': cur = -9
        elif w and w[0] == '{': st.append(cur)
        elif w and w[0] == '}': st.pop()
        elif w and w[0] == 'OFFSET' and st[-1] != -9: of[st[-1]] = [float(x) for x in w[1:]]
        elif w and w[0] == 'CHANNELS': ch[st[-1]] = w[2:]
        i += 1
    D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()])[1:]; G, k, root = [], 0, None
    for j, c in enumerate(ch):
        d = D[:, k:k + len(c)]; k += len(c); ri = [q for q, x in enumerate(c) if 'rotation' in x]; r = Rot.from_euler(''.join(c[q][0] for q in ri).upper(), d[:, ri], degrees=True)
        if j == 0: root = d[:, :3]
        G.append(r if pr[j] < 0 else G[pr[j]] * r)
    leg = np.linalg.norm(of[nm.index('LeftLeg')]) + np.linalg.norm(of[nm.index('LeftFoot')]); return {a: G[j] for j, a in enumerate(nm)}, root * .91 / leg
def body_sway(clip, t0, dur, loop):
    """Small turns and shifts of hips, chest and head about their mean, in the fighter's frame. Closed into a loop if asked."""
    G, root = bvh(clip); have = len(root); n = int(min(dur, (have / 120 - t0 - (.85 if loop else .05))) * 120); a = int(t0 * 120); fade = int(.8 * 120) if loop else 0; sl = slice(a, a + n + fade); hd = G['Hips'][sl].mean().as_euler('YXZ')[0]; face = Rot.from_euler('Y', -hd); out = {}
    for name, b in (('hip', 'Hips'), ('chest', 'Spine1'), ('head', 'Head')): r = face * G[b][sl]; out[name] = (r * r.mean().inv()).as_rotvec(degrees=True)
    q = face.apply(root[sl]); out['move'] = q - q.mean(0); t = np.linspace(0, n, int(dur * FPS) + 1)
    for k_, v in out.items():
        if fade: w = np.linspace(0, 1, fade)[:, None]; w = w * w * (3 - 2 * w); v = np.r_[v[n:n + fade] * (1 - w) + v[:fade] * w, v[fade:n]]; v = np.r_[v, v[:1]]
        v = gaussian_filter1d(v, 5, axis=0, mode='wrap' if fade else 'nearest'); out[k_] = np.stack([np.interp(t, np.arange(len(v)), v[:, i]) for i in range(3)], 1)
    return out
def swayed(p, s, i, g):      # x tips forward, y turns left, z tips to the right.
    h, c, d, m = s['hip'][i] * g, s['chest'][i] * g, s['head'][i] * g, s['move'][i] * g
    return add(p, hipR=-m[0], hipU=m[1] * .8, hipF=m[2], pyaw=-h[1], ptilt=h[0], lean=c[0], twist=-c[1], side=c[2], nod=(d - c)[0] * .7, hyaw=-(d - c)[1] * .5, gripR=-m[0] * .6 + c[2] * -.001, gripU=m[1] * .6 - c[0] * .0020, gripF=m[2] * .5)

# ------------------------------------------------------------------ the clips
CLIPS = {}
def clip(name, dur, fn, marks=None, lag=None, loop=False, src='hand-keyed', grip=None):
    CLIPS[name] = dict(dur=dur, fn=fn, marks=marks or {}, lag=lag or {}, loop=loop, src=src)
def layered(c, t):
    if not c['lag']: return c['fn'](t)
    v = c['fn'](t).copy()
    for g, l in c['lag'].items(): v[GI[g]] = c['fn'](t + l)[GI[g]]
    return v
PATHS = dict(left=(-1, 0), right=(1, 0), up=(0, 1), down=(0, -1))        # The way the blade travels, seen by its owner.
SW = body_sway('139_02', .6, 8, True); ID = body_sway('140_06', .6, 8, True); DR = body_sway('137_15', 1, 2.4, False)
for who, sw in (('ivara', SW), ('warden', ID)):
    G = GUARD[who]; foe = who == 'warden'
    def guard(t, weak=0., sw=sw, G=G, foe=foe):
        i = int(round(t % 8 * FPS)); br = math.sin(t * math.pi * 2 / 4); p = swayed(G, sw, i, .55 + .5 * weak); shift = math.sin(t * math.pi * 2 / 8)
        p = add(p, gripU=br * .010, hipU=-.012 * abs(shift), lean=br * 1.0, dirU=.030 * math.sin(t * math.pi * 2 / 4 + 1.1) + .02 * shift, dirR=.035 * math.sin(t * math.pi / 4 + .5), gap=.012 * math.sin(t * math.pi * 2 / 8 * 2), gripF=.012 * shift)
        if weak: tr = math.sin(t * math.pi * 2 * 1.25); p = add(p, hipU=-.085 * weak, lean=13 * weak, gripU=-.11 * weak + .006 * tr, dirU=-(.30 if foe else .20) * weak, nod=5 * weak, side=4 * weak * math.sin(t * math.pi / 2), RF=-.05 * weak, hipR=.02 * weak * math.sin(t * math.pi / 2))
        return p
    clip(f'{who}_guard', 8, guard, loop=True, src='CMU 139_02 (standing sway) + hand-keyed' if not foe else 'CMU 140_06 (standing sway) + hand-keyed'); clip(f'{who}_weak', 8, lambda t, g=guard: g(t, 1.), loop=True, src='as guard')
    for dn, (px, py) in PATHS.items():
        for heavy in ((False, True) if foe else (False,)):
            W, C, Rr = ((.85, .13, 1.15) if heavy else (.55, .10, .80)) if foe else (.080, .070, .66); Tc = W + C; wt = 1.35 if heavy else 1.
            # The camera looks across the line, so a blade wound up on the far side would point straight away from it. Hold that one further forward.
            S0 = -84 if not foe else -138 if py < 0 else -86 if py == 0 and px < 0 else -124 if heavy else -112; coil = 14 if foe else 0; end = 62 if py < 0 else 106 if py > 0 else 80; sp = 1.6 * abs(S0 - coil) / C; rate = sp / (end * 1.06)
            def swing(t, px=px, py=py, W=W, C=C, Rr=Rr, Tc=Tc, S0=S0, coil=coil, end=end, rate=rate, wt=wt, G=G, foe=foe, heavy=heavy, guard=guard):
                if t < W:
                    u = clamp(t / W); th = S0 - coil * ss((u - .70) / .30); a = arc(px, py, th, wt); k = ss(u / (.62 if foe else .95)) if foe else eo(u * .75 + .25 * u * u); p = mix(G, a, k)
                    if foe: p = add(p, hipU=-.03 * ss((u - .70) / .3), LU=.05 * math.sin(math.pi * clamp((u - .62) / .5)) * (1.5 if heavy else 1))       # The front foot comes light just before it goes.
                    return p
                if t < Tc: return arc(px, py, (S0 - coil) * (1 - clamp((t - W) / C) ** 1.6), wt)
                d = t - Tc; th = end * 1.06 * (1 - math.exp(-rate * d)); th -= end * .06 * ss((d - .12) / .25); p = arc(px, py, th, wt); rest = ss((d - .16 - (.14 if heavy else 0)) / (Rr - (.32 if heavy else .18))); return mix(p, guard(0) if False else G, rest) if rest > 0 else p
            L = (.075, .042, .010) if foe else (.030, .018, .005)
            clip(f"{who}_{'heavy' if heavy else 'cut'}_{dn}", Tc + Rr, swing, dict(strike=W, contact=Tc, end=Tc + Rr), dict(hip=L[0], chest=L[1], grip=L[2], head=-.02))
        def recoil(t, px=px, py=py, G=G):        # The blade is thrown back the way it came and the chest opens.
            b = 1 - math.exp(-t * 13); a = arc(px, py, lerp(-6, -112, b), 1); a = add(a, lean=-26 * b, hipF=-.16 * b, LF=-.20 * b, nod=10 * b, side=-px * 8 * b); jolt = math.exp(-t * 9) * math.sin(t * 46); a = add(a, gripU=.03 * jolt, lean=3 * jolt); return mix(a, G, ss((t - .16) / .68))
        clip(f'{who}_recoil_{dn}', .86, recoil, dict(end=.86), dict(hip=-.030, chest=-.012, head=-.045))
        def parry(t, qx=px, qy=py, G=G):          # The shaft crosses the incoming path and drives it outward.
            k = eo(t / .085); b = add(G, lean=1, hipF=.09, hipU=-.03)
            if qy == 0: b = P(b, dirR=qx * .20, dirU=.92, dirF=.36, eR=qx, eU=0, eF=.2, gripU=1.03, gripF=.47, gripR=qx * lerp(-.10, .34, k)); b = add(b, twist=qx * 26 * k, side=qx * 7 * k, pyaw=qx * 13 * k)
            else: b = P(b, dirR=-.93, dirU=qy * .16, dirF=.34, eR=0, eU=qy, eF=.3, gripR=.24, gripF=.46, gripU=lerp(1.15, 1.60, k) if qy > 0 else lerp(1.12, .76, k), lean=3 if qy > 0 else 25, hipU=.86 if qy > 0 else .74, twist=6)
            hold = eo(t / .045); p = mix(G, b, hold); ring_ = math.exp(-t * 11) * math.sin(t * 60) * (t > .02); p = add(p, gripR=.012 * ring_, gripF=-.02 * ring_, side=1.5 * ring_); return mix(p, G, ss((t - .20) / .34))
        clip(f'{who}_parry_{dn}', .56, parry, dict(end=.56), dict(head=-.03, hip=-.012))
        def hit(t, qx=px, qy=py, G=G):            # A blow lands, travelling along (qx, qy): the body goes with it, the head follows late.
            a = 1 - math.exp(-t * 32); b = add(G, twist=qx * 34, side=qx * 17, lean=-19 if qy >= 0 else 24, nod=-12 if qy > 0 else 16 if qy < 0 else 4, hyaw=qx * 16, hipR=qx * .07, hipF=-.13, hipU=-.07 + qy * .02, pyaw=qx * 12, gripU=-.10 + qy * .10, gripR=qx * .10 + .05, gripF=-.04, dirU=.25, dirR=qx * .5); p = mix(G, b, a * (1 - ss((t - .13) / .42))); return p
        clip(f'{who}_hit_{dn}', .60, hit, dict(end=.60), dict(hip=-.018, head=-.035, grip=-.02, blade=-.035))
    def brace(t, G=G):
        br = math.sin(t * math.pi); return add(P(G, gripR=.21, gripU=1.25, gripF=.44, dirR=-.86, dirU=.46, dirF=.14, eR=.2, eU=.3, eF=1, lean=17, twist=12, pyaw=26, nod=4, hipU=.765, hipF=.05), gripU=br * .006, lean=br * .8, gripR=.002 * math.sin(t * 31.4159))
    clip(f'{who}_brace', 2, brace, loop=True)
    for sn, sd in (('left', -1), ('right', 1)):
        def step(t, sd=sd, G=G):
            k = math.sin(math.pi * clamp(t / .30) ** .72); land = math.exp(-((t - .27) / .06) ** 2); return add(G, side=sd * 21 * k, hipU=-.14 * k - .045 * land, lean=10 * k + 4 * land, twist=-sd * 26 * k, pyaw=-sd * 14 * k, hipR=sd * .07 * k, gripU=-.09 * k, dirU=-.22 * k, dirR=-sd * .25 * k, nod=-5 * k, hyaw=sd * 6 * k)
        clip(f'{who}_step_{sn}', .46, step, dict(end=.46), dict(hip=.018, grip=-.02, blade=-.035, head=-.02))
    def stagger(t, G=G):
        i = min(len(DR['hip']) - 1, int(t * FPS)); reel = math.exp(-t * 6.5); low = ss(t / .42); wake = ss((t - 1.78) / .42); b = P(G, hipU=.735, hipF=-.06, hipR=0, lean=36, side=0, twist=10, pyaw=26, nod=24, hyaw=-6, gripR=.20, gripU=.84, gripF=.46, dirR=-.10, dirU=.985, dirF=.10, eR=0, eU=0, eF=1, LR=-.19, RR=.23, RF=-.30)
        b = swayed(b, DR, i, 1.7); br = math.sin(t * 9.5); b = add(b, lean=2.4 * br, gripU=.010 * br, hipU=.008 * br); p = mix(G, b, low * (1 - wake)); return add(p, lean=-38 * reel * ss(t / .05), hipF=-.15 * reel * ss(t / .05), nod=-14 * reel, gripU=.16 * reel * ss(t / .05), side=9 * reel)
    clip(f'{who}_stagger', 2.2, stagger, dict(end=2.2), dict(head=-.05, grip=-.03, blade=-.06), src='CMU 137_15 (loss of balance) + hand-keyed')
    if foe:
        def rouse(t, G=G):          # He draws the pole up, drives the butt into the sand, and hauls himself upright on it.
            up = eo(t / .34); hit_ = ss((t - .36) / .13); rise = ss((t - .66) / .50); jar = math.exp(-max(0, t - .49) * 10) * math.sin(max(0, t - .49) * 52)
            hi = P(G, hipU=.868, hipF=-.05, lean=-9, twist=16, pyaw=24, nod=-12, gripR=.21, gripU=1.36, gripF=.42, dirR=-.10, dirU=.985, dirF=.08, eR=0, eU=0, eF=1, LF=.30); lo = P(hi, hipU=.735, hipF=.03, lean=27, nod=20, gripU=.83, gripF=.47, LF=.44)
            p = mix(mix(G, hi, up), lo, hit_); p = add(p, lean=2.2 * jar, gripU=.012 * jar, nod=5 * jar); return mix(p, G, rise)
        clip('warden_rouse', 1.2, rouse, dict(contact=.49, end=1.2), dict(hip=.02, head=-.05, grip=.01))
    def clash(t, v=0.):          # v: -1 being driven back, +1 driving.
        sh = math.sin(t * 2 * math.pi * 9) * .005; br = math.sin(t * math.pi); return P(**{**STANCE, 'LF': .40, 'RF': -.52, 'LR': -.14}, hipR=0, hipU=.775 - .02 * abs(v) - .035 * (v < 0), hipF=.06 + .13 * v, pyaw=24, ptilt=6 + 4 * v, lean=21 + 11 * v, side=2 * br, twist=14 + 5 * br, nod=-6 - 6 * v, hyaw=6, gripR=.13 + sh, gripU=1.17 + sh * 1.4 - .05 * (v < 0), gripF=.35 + .05 * v, dirR=-.30, dirU=.86, dirF=.40 + .12 * v, eR=0, eU=-.4, eF=1)
    clip(f'{who}_clash', 2, clash, loop=True); clip(f'{who}_clash_drive', 2, lambda t, f=clash: f(t, 1.), loop=True); clip(f'{who}_clash_yield', 2, lambda t, f=clash: f(t, -1.), loop=True)
    # One ending for each part of the circle. The winner:
    for fn_, (px, py, S0, end) in dict(centre=(0, -1, -128, 60), left=(-1, 0, -104, 82), right=(0, 1, -112, 100)).items():
        def finish(t, px=px, py=py, S0=S0, end=end, G=G):
            W, C = .20, .11; rate = 1.6 * abs(S0) / C / end
            if t < W: p = mix(G, arc(px, py, S0, 1.3), eo(t / W * .8 + .2 * t / W))
            elif t < W + C: p = arc(px, py, S0 * (1 - ((t - W) / C) ** 1.6), 1.3)
            else: p = arc(px, py, end * (1 - math.exp(-rate * (t - W - C))), 1.3)
            br = math.sin(t * 3.6); calm = P(G, hipU=.90, lean=5 + 2 * br, twist=12, pyaw=20, nod=6, gripU=1.10 + .008 * br, gripR=.15, gripF=.30, dirR=.10, dirU=.97, dirF=.16, eR=0, eU=0, eF=1, LF=.20, RF=-.20); return mix(p, calm, ss((t - .85) / .95))
        clip(f'{who}_finish_{fn_}', 2.6, finish, dict(contact=.31, end=2.6), dict(hip=.05, chest=.03, grip=.008, head=-.03))
    def fall(t, G=G):              # The loser: struck upright, holds a breath, then the knees go.
        a = 1 - math.exp(-t * 20); k = ss((t - .42) / .75); br = math.sin(t * 5); b = P(G, hipU=.80, hipF=-.12, lean=-20, twist=18, nod=-16, gripR=.30, gripU=.98, gripF=.30, dirR=.12, dirU=.45, dirF=.85); c = P(G, hipU=.40, hipF=-.06, lean=44, side=5, twist=8, pyaw=14, ptilt=12, nod=34, hyaw=-8, gripR=.40, gripU=.42, gripF=.34, dirR=.10, dirU=.0, dirF=.99, eU=-1, eF=0, LF=.20, RF=-.52, Ry=18, LR=-.16, RR=.13); p = mix(mix(G, b, a), c, k); return add(p, lean=1.6 * br * k, gripU=.004 * br * k, hipU=-.02 * math.exp(-((t - 1.17) / .07) ** 2))
    clip(f'{who}_fall', 2.6, fall, dict(end=2.6), dict(head=-.07, chest=-.02, grip=-.03, blade=-.05))
G = GUARD['ivara']
def ring(t):
    W, C = .20, .06; Tc = W + C; up = P(G, hipU=.93, lean=-7, twist=6, pyaw=16, nod=-6, gripR=.12, gripU=1.52, gripF=.38, dirR=0, dirU=.99, dirF=.10, eR=0, eU=0, eF=1, hipF=0, LF=.16, RF=-.20); dn = P(up, hipU=.71, lean=24, nod=2, gripU=.83, ptilt=8, LF=.30, RF=-.30)
    if t < W: return mix(G, up, eo(t / W))
    if t < Tc: return mix(up, dn, ((t - W) / C) ** 1.7)
    d = t - Tc; j = math.exp(-d * 9) * math.sin(d * 60); return mix(add(dn, gripU=.012 * j, lean=2 * j), G, ss((d - .20) / .42))
clip('ivara_ring', .92, ring, dict(strike=.20, contact=.26, end=.92), dict(hip=.02, chest=.012, head=-.02))
def leap(t):          # The end of a full combination: off the ground with the blade behind the head, and down with all his weight. The jump itself is in render/actor.ts.
    W, C = .22, .10; Tc = W + C; coil = P(arc(0, -1, -132, 1.3), hipU=.70, lean=-20, LF=.30, RF=-.36, LR=-.16, RR=.16)
    if t < W: return add(mix(G, coil, eo(t / W)), hipU=-.10 * math.sin(math.pi * clamp(t / .10)))
    if t < Tc: return P(arc(0, -1, -132 * (1 - ((t - W) / C) ** 1.6), 1.3), LF=lerp(.30, .58, (t - W) / C))
    d = t - Tc; j = math.exp(-d * 10) * math.sin(d * 55); a = add(P(arc(0, -1, 60 * (1 - math.exp(-34 * d)), 1.3), LF=.58, RF=-.44), hipU=-.13 * math.exp(-d * 5), lean=6 * math.exp(-d * 4) + 2 * j, gripU=.014 * j); return mix(a, G, ss((d - .30) / .40))
clip('ivara_leap', 1.06, leap, dict(strike=.22, contact=.32, end=1.06), dict(hip=.03, chest=.018, grip=.005, head=-.02))
def cast(t):          # The glaive is drawn up and back like a held breath, then thrust out flat.
    W, C = .24, .08; Tc = W + C; up = P(G, hipU=.86, hipF=-.12, lean=-12, twist=48, pyaw=40, nod=-6, gripR=.26, gripU=1.42, gripF=.16, dirR=-.10, dirU=.62, dirF=.78, eR=0, eU=-1, eF=0, LF=.24); out = P(G, hipU=.76, hipF=.16, lean=20, twist=-6, pyaw=10, nod=-8, gripR=.08, gripU=1.26, gripF=.66, dirR=-.03, dirU=.05, dirF=.998, eR=0, eU=-1, eF=0, LF=.60, RF=-.46)
    if t < W: return mix(G, up, eo(t / W))
    if t < Tc: return mix(up, out, ((t - W) / C) ** 1.5)
    d = t - Tc; j = math.exp(-d * 8) * math.sin(d * 48); return mix(add(out, gripU=.014 * j, lean=2.5 * j), G, ss((d - .34) / .38))
clip('ivara_cast', 1.04, cast, dict(strike=.24, contact=.32, end=1.04), dict(hip=.03, chest=.018, head=-.02))
for sn, sd in (('left', -1), ('right', 1)):
    def dodge(t, sd=sd):          # Thrown flat out to one side under the blade, one leg long, the glaive trailing; then up again.
        k = eo(t / .15) * (1 - ss((t - .40) / .30)); land = math.exp(-((t - .17) / .05) ** 2); far, near = (.44, -.02) if sd > 0 else (.16, -.40)
        low = P(G, hipU=.46, hipF=-.02, hipR=sd * .10, pyaw=36 - sd * 10, ptilt=16, lean=50, side=sd * 26, twist=20 - sd * 24, nod=-30, hyaw=-sd * 10, gripR=.24, gripU=.60, gripF=.42, dirR=-sd * .42, dirU=.10, dirF=.90, RR=far, LR=near, RF=-.30, LF=.26)
        return add(mix(G, low, k), hipU=-.03 * land, lean=4 * land)
    clip(f'ivara_dodge_{sn}', .74, dodge, dict(end=.74), dict(hip=.015, grip=-.02, blade=-.04, head=-.025))

# ------------------------------------------------------------------ the solver
def fr(d, n):      # A frame from a bone's direction and the way it bends.
    y = unit(d); x = unit(n - y * (n @ y)); return np.stack([x, y, np.cross(x, y)], 1)
def bend(a, b, l1, l2, hint):
    d = b - a; L = np.linalg.norm(d); m = (l1 + l2) * .9985
    if L > m: b = a + d * (m / L); d = b - a; L = m
    u = d / L; al = (l1 * l1 - l2 * l2 + L * L) / (2 * L); s = unit(hint - u * (hint @ u)); return a + u * al + s * math.sqrt(max(0, l1 * l1 - al * al)), b
def rest(a, b, c, hint): n = np.cross(J[b] - J[a], J[c] - J[b]); n = n if np.linalg.norm(n) > 1e-6 else np.cross(J[b] - J[a], hint); return unit(n)
ARM = {s: rest(f'uparm.{s}', f'foarm.{s}', f'hand.{s}', None) for s in 'LR'}; LEG = {s: rest(f'thigh.{s}', f'shin.{s}', f'foot.{s}', None) for s in 'LR'}
eul = lambda yaw, pitch, roll: Rot.from_euler('YXZ', [-yaw, pitch, roll], degrees=True).as_matrix()
def slerp(a, b, t): return a @ Rot.from_rotvec(Rot.from_matrix(a.T @ b).as_rotvec() * t).as_matrix()
def between(a, b): a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + k + k @ k / (1 + c + 1e-9)
W3 = lambda r, u, f: A3(-r, u, f)
ANKLE = J['foot.L'][1]
def solve(v, mem):
    g = lambda k: v[IX[k]]; Q = {}; Ps = {}; hip = W3(g('hipR'), g('hipU'), g('hipF')) + A3(0, 0, J['hips'][2] + .03); Q['hips'] = eul(g('pyaw'), g('ptilt'), g('side') * .30); Ps['hips'] = hip; Rc = eul(g('twist'), g('lean'), g('side'))
    kid = lambda b: Ps[PAR[b]] + Q[PAR[b]] @ (J[b] - J[PAR[b]])
    for b, k in (('spine1', .28), ('spine2', .64), ('spine3', 1.)): Ps[b] = kid(b); Q[b] = slerp(Q['hips'], Rc, k)
    look = eul(g('twist') * .18 + g('hyaw'), g('lean') * .22 + g('nod'), g('side') * .30); Ps['neck'] = kid('neck'); Q['neck'] = slerp(Rc, look, .45); Ps['head'] = kid('head'); Q['head'] = look
    for s, sg in (('L', 1), ('R', -1)):
        th, si, fo, to = (f'{n}.{s}' for n in ('thigh', 'shin', 'foot', 'toe')); Ps[th] = kid(th); foot = W3(g(s + 'R'), ANKLE + max(0, g(s + 'U')), g(s + 'F')); yaw = g(s + 'y'); l1, l2 = np.linalg.norm(J[si] - J[th]), np.linalg.norm(J[fo] - J[si]); toe_ = Rot.from_euler('Y', -yaw, degrees=True).as_matrix(); lift = 0
        far = np.linalg.norm(foot - Ps[th]) - (l1 + l2) * .985
        if far > 0: lift = min(rad(50), far * 5.5); ball = foot + toe_ @ (J[to] - J[fo]); foot = ball - toe_ @ Rot.from_rotvec([lift, 0, 0]).as_matrix() @ (J[to] - J[fo])
        kn, an_ = bend(Ps[th], foot, l1, l2, slerp(np.eye(3), toe_, .75) @ A3(sg * .12, 0, 1)); n = np.cross(kn - Ps[th], an_ - kn); n = n if np.linalg.norm(n) > 1e-4 else toe_ @ LEG[s]; n = n if n @ (toe_ @ LEG[s]) > 0 else -n; Q[th] = fr(kn - Ps[th], n) @ fr(J[si] - J[th], LEG[s]).T; Ps[si] = kn; Q[si] = fr(an_ - kn, n) @ fr(J[fo] - J[si], LEG[s]).T; Ps[fo] = an_; Q[fo] = toe_ @ Rot.from_rotvec([lift, 0, 0]).as_matrix(); Ps[to] = kid(to); Q[to] = toe_
    d = unit(W3(g('dirR'), g('dirU'), g('dirF'))); grip = W3(g('gripR') + g('hipR') * .7, g('gripU') + (g('hipU') - .86) * .5, g('gripF') + g('hipF') * .8); e = W3(g('eR'), g('eU'), g('eF')); e = e - d * (e @ d); e = unit(e) if np.linalg.norm(e) > .05 else mem.get('e', A3(0, 0, 1)); mem['e'] = e
    low = .06 - grip[1] - d[1] * 1.36
    if low > 0: grip = grip + A3(0, low * .6, 0); d = unit(d + A3(0, low * .4 / 1.36, 0)); e = unit(e - d * (e @ d))
    butt = grip[1] - d[1] * FRONT
    if butt < .03: grip[1] += .03 - butt
    # Hands slide along the shaft to where an arm can hold it; what is still out of reach comes nearer.
    slide = {}; pull = np.zeros(3)
    for s in 'LR':
        c = J[f'uparm.{s}'] + 0; sh = Ps['spine3'] + Rc @ (c - J['spine3']) + Rc @ A3(0, 0, .02); L_ = np.linalg.norm(J[f'foarm.{s}'] - J[f'uparm.{s}']) + np.linalg.norm(J[f'hand.{s}'] - J[f'foarm.{s}']); M = L_ + .055; o = 0. if s == 'L' else -g('gap'); q = grip + d * o - sh; h = q @ d; perp = np.linalg.norm(q - d * h); far = max(0, abs(h) - math.sqrt(max(0, M * M - min(perp, M) ** 2))); slide[s] = clamp(o - math.copysign(far, h), -.62, .16) if s == 'L' else clamp(o - math.copysign(far, h), -.75, -.20); q = grip + d * slide[s] - sh; over = np.linalg.norm(q) - M
        if over > 0: pull = pull - unit(q) * over * .85
    if slide['L'] - slide['R'] < .20: slide['R'] = slide['L'] - .20
    grip = grip + pull
    for _ in range(3):          # Never through the body: push the shaft out of the trunk, the head and the thighs.
        for c_, d_, rr in ((Ps['hips'], Ps['spine3'] + (Ps['neck'] - Ps['spine3']) * .7, .165), (Ps['neck'], Ps['head'] + (Ps['head'] - Ps['neck']) * 1.2, .125), (Ps['thigh.L'], Ps['shin.L'], .09), (Ps['thigh.R'], Ps['shin.R'], .09)):
            best = None
            for u in np.linspace(0, 1, 9): q = c_ + (d_ - c_) * u; w = grip + d * clamp((q - grip) @ d, -FRONT, .8); gap = np.linalg.norm(w - q); best = (gap, w - q) if best is None or gap < best[0] else best
            if best[0] < rr: out = best[1] * A3(1, .25, 1) + A3(-.012, 0, .02); grip = grip + unit(out) * (rr - best[0]) * .8
    low = .05 - (grip[1] + d[1] * 1.36)
    if low > 0: d = unit(d + A3(0, low / 1.36 * 1.15, 0)); e = unit(e - d * (e @ d))
    Rw = np.stack([np.cross(d, e), d, e], 1); wp = grip - d * FRONT
    for s, sg in (('L', 1), ('R', -1)):
        at = grip + d * slide[s]; sh, ua, fa, ha = (f'{n}.{s}' for n in ('shoulder', 'uparm', 'foarm', 'hand')); Ps[sh] = kid(sh); a0 = Rc @ (J[ua] - J[sh]); B = between(a0, at - Ps[sh]); rv = Rot.from_matrix(B).as_rotvec(); an = np.linalg.norm(rv); Q[sh] = Rot.from_rotvec(rv / (an + 1e-9) * min(an * .32, rad(24))).as_matrix() @ Rc; Ps[ua] = Ps[sh] + Q[sh] @ (J[ua] - J[sh])
        l1, l2 = np.linalg.norm(J[fa] - J[ua]), np.linalg.norm(J[ha] - J[fa]); hint = Rc @ A3(sg * .75, -1, -.35); R0 = between(GR[s]['dir'], d); f0 = unit(J[ha] - J[fa]); best = None; last = mem.get(s)
        for ph in (np.linspace(0, 2 * math.pi, 36, endpoint=False) if last is None else last + np.linspace(-.45, .45, 13)):
            Rh = Rot.from_rotvec(d * ph).as_matrix() @ R0; wr = at - Rh @ GR[s]['pos']; el, we = bend(Ps[ua], wr, l1, l2, hint); fd = unit(we - el); n = np.cross(el - Ps[ua], we - el); Rf = fr(fd, n if np.linalg.norm(n) > 1e-5 else hint) @ fr(J[ha] - J[fa], ARM[s]).T; tw = Rot.from_matrix(Rf.T @ Rh).as_rotvec(); roll = tw @ f0; wristbend = np.linalg.norm(tw - f0 * roll); cost = wristbend ** 2 + .35 * max(0, abs(roll) - .6) ** 2 + 60 * np.linalg.norm(we - wr) + (0 if last is None else .25 * (ph - last) ** 2)
            if best is None or cost < best[0]: best = (cost, ph, Rh, el, we, Rf, roll)
        _, mem[s], Rh, el, we, Rf, roll = best; n = np.cross(el - Ps[ua], we - el); Q[ua] = fr(el - Ps[ua], n if np.linalg.norm(n) > 1e-5 else hint) @ fr(J[fa] - J[ua], ARM[s]).T; Ps[fa] = el; Q[fa] = Rot.from_rotvec(unit(we - el) * roll * .5).as_matrix() @ Rf; Ps[ha] = we; Q[ha] = Rh; mem['reach' + s] = np.linalg.norm(we + Rh @ GR[s]['pos'] - at)
    return Q, Ps, wp, Rw
def build(name):
    c = CLIPS[name]; n = int(round(c['dur'] * FPS)) + 1; mem = {}; rot = np.zeros((n, len(BN), 4)); hips = np.zeros((n, 3)); wt = np.zeros((n, 3)); wq = np.zeros((n, 4)); st = np.zeros((n, 2, 4)); reach = 0; pos = np.zeros((n, len(BN), 3))
    for i in range(n):
        v = layered(c, i / FPS); Q, Ps, wp, Rw = solve(v, mem); reach = max(reach, mem['reachL'], mem['reachR'])
        for j, b in enumerate(BN): rot[i, j] = Rot.from_matrix(Q[b] if PAR[b] is None else Q[PAR[b]].T @ Q[b]).as_quat(); pos[i, j] = Ps[b]
        hips[i] = Ps['hips']; wt[i] = wp; wq[i] = Rot.from_matrix(Rw).as_quat()
        for k, s in enumerate('LR'): st[i, k] = [-v[IX[s + 'R']], max(0, v[IX[s + 'U']]), v[IX[s + 'F']], -rad(v[IX[s + 'y']])]
    for q in [rot[:, j] for j in range(len(BN))] + [wq]:
        for i in range(1, n):
            if q[i] @ q[i - 1] < 0: q[i] *= -1
    clear = 9.
    seg = lambda a, b, c, d: min(np.linalg.norm(a + (b - a) * u - (c + (d - c) * np.clip(((a + (b - a) * u - c) @ (d - c)) / ((d - c) @ (d - c)), 0, 1))) for u in np.linspace(0, 1, 13)); at = ''
    for i in range(0, n, 2):
        q = {b: pos[i, j] for j, b in enumerate(BN)}; w = Rot.from_quat(wq[i]).apply([0, 1.55, 0]); a_, b_ = wt[i], wt[i] + w
        for nm_, c_, d_, rr in (('trunk', q['hips'], q['spine3'] + (q['neck'] - q['spine3']) * .7, .15), ('head', q['neck'], q['head'] + (q['head'] - q['neck']) * 1.2, .11), ('thigh', q['thigh.L'], q['shin.L'], .075), ('thigh', q['thigh.R'], q['shin.R'], .075)):
            g_ = seg(c_, d_, a_, b_) - rr
            if g_ < clear: clear, at = g_, f'{nm_} at {i / FPS:.2f}'
    if clear < 0: print('shaft in body', name, at, round(clear, 3), flush=True)
    return name, reach, {f'{name}__{k_}': a.astype(np.float32) for k_, a in (('rot', rot), ('hips', hips), ('wt', wt), ('wq', wq), ('step', st), ('pos', pos))}
if __name__ == '__main__':
    from multiprocessing import Pool
    only = sys.argv[2] if len(sys.argv) > 2 else ''; data = {}; table = {}; worst = 0; names = [n for n in CLIPS if only in n]
    with Pool(int(os.environ.get('JOBS', 4))) as pool:
        for name, reach, d in pool.imap(build, names):
            c = CLIPS[name]; data.update(d); worst = max(worst, reach); table[name] = dict(length=round(c['dur'], 3), loop=c['loop'], source=c['src'], **{k_: round(x, 3) for k_, x in c['marks'].items()})
            if reach > .05: print('hand off the shaft', name, round(reach, 3))
    np.savez(sys.argv[1], **data); json.dump(dict(fps=FPS, bones=BN, clips=table), open(sys.argv[1].replace('.npz', '.json'), 'w'), indent=1); print(len(table), 'clips', round(sum(c['length'] for c in table.values()), 1), 's, worst hand gap', round(worst, 3), 'DONE')
