"""The 65-joint humanoid rig of the Universal Animation Library 2 (Quaternius, CC0) as the skeleton of both fighters.
rig(J, TIP) maps our joints onto it; run as a script it packs clips:  rig.py UAL2_Standard.glb UAL2_Standard_RM.glb OUTDIR"""
import json, struct, sys, os, gzip, numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
HERE = os.path.dirname(os.path.abspath(__file__)); CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
UP = {'hips': 'pelvis', 'spine1': 'spine_01', 'spine2': 'spine_02', 'spine3': 'spine_03', 'neck': 'neck_01', 'head': 'Head'}
for s, e in (('.L', '_l'), ('.R', '_r')):
    for a, b in (('shoulder', 'clavicle'), ('uparm', 'upperarm'), ('foarm', 'lowerarm'), ('hand', 'hand'), ('thigh', 'thigh'), ('shin', 'calf'), ('foot', 'foot'), ('toe', 'ball'), ('fotw', 'twist')): UP[a + s] = b + e
    for f, n in enumerate(('thumb', 'index', 'middle', 'ring', 'pinky')):
        for k, c in enumerate('abc'): UP[f'f{f + 1}{c}{s}'] = f'{n}_0{k + 1}{e}'
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def frame(d, s): d = unit(d); s = np.asarray(s, float); s = unit(s - d * (s @ d)); return np.stack([d, s, np.cross(d, s)], 1)
turn = lambda d0, s0, d1, s1: frame(d1, s1) @ frame(d0, s0).T
class Glb:
    def __init__(s, p):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.g = json.loads(b[20:20 + n]); s.b = b[28 + n:]; N = s.g['nodes']; s.J = s.g['skins'][0]['joints']; k = s.k = {n: i for i, n in enumerate(s.J)}; s.name = [N[i]['name'] for i in s.J]; s.par = [-1] * len(s.J)
        for i, n in enumerate(N):
            for c in n.get('children', []):
                if c in k and i in k: s.par[k[c]] = k[i]
        s.lt = np.array([N[i].get('translation', [0, 0, 0]) for i in s.J], float); s.lr = np.array([N[i].get('rotation', [0, 0, 0, 1]) for i in s.J], float); s.anim = {a['name']: a for a in s.g['animations']}
    def acc(s, i):
        a = s.g['accessors'][i]; v = s.g['bufferViews'][a['bufferView']]; T = CT[a['componentType']]; k = NC[a['type']]; assert not v.get('byteStride'); return np.frombuffer(s.b, T, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).astype(float)
    def dur(s, n): return max(s.acc(x['input']).max() for x in s.anim[n]['samplers'])
    def sample(s, n, ts):
        T = np.tile(s.lt, (len(ts), 1, 1)); Q = np.tile(s.lr, (len(ts), 1, 1)); a = s.anim[n]
        for c in a['channels']:
            j = s.k.get(c['target']['node']); m = a['samplers'][c['sampler']]; p = c['target']['path']
            if j is None or p == 'scale': continue
            t = s.acc(m['input'])[:, 0]; v = s.acc(m['output']); q = np.clip(ts, t[0], t[-1])
            if p == 'rotation': Q[:, j] = Slerp(t, R.from_quat(v))(q).as_quat() if len(t) > 1 else v[0]
            else: T[:, j] = np.stack([np.interp(q, t, v[:, i]) for i in range(3)], 1)
        return T, Q
    def fk(s, T, Q):
        P = np.zeros_like(T); G = []
        for j, p in enumerate(s.par):
            r = R.from_quat(Q[:, j]); G.append(r if p < 0 else G[p] * r); P[:, j] = T[:, j] if p < 0 else P[:, p] + G[p].apply(T[:, j])
        return P, G
def rig(J, TIP):
    """names, parents, joint positions on our body, and C: the fixed turn from our modelling pose to the rig's T-pose, joint by joint"""
    H = json.load(open(HERE + '/ual_rig.json')); N, par = H['names'], H['par']; G = R.from_quat(H['rest_q']).as_matrix(); P0 = np.array(H['rest_p']); I = {n: i for i, n in enumerate(N)}; P = np.zeros((65, 3))
    for a, b in UP.items():
        if b in I: P[I[b]] = J[a]
    A = [np.eye(3) for _ in N]
    for s, e, x in (('.L', '_l', 1), ('.R', '_r', -1)):
        for f, n in ((1, 'thumb'), (2, 'index'), (3, 'middle'), (4, 'ring'), (5, 'pinky')): P[I[f'{n}_04_leaf{e}']] = TIP[f'f{f}c{s}']
        P[I['ball_leaf' + e]] = J['toe' + s] + np.array([0, 0, .08]); g = lambda n, e=e: P[I[n + e]]; u = lambda n, e=e: P0[I[n + e]]
        up, fo = g('lowerarm') - g('upperarm'), g('hand') - g('lowerarm'); hinge = np.cross(up, fo); ax = np.array([x, 0, 0.]); hu = np.array([0, -x, 0.])
        A[I['upperarm' + e]] = turn(up, hinge, u('lowerarm') - u('upperarm'), hu); A[I['lowerarm' + e]] = turn(fo, hinge, u('hand') - u('lowerarm'), hu)
        def hand(q): kn = np.mean([q(f'{n}_01') for n in ('index', 'middle', 'ring', 'pinky')], 0); f = kn - q('hand'); k = q('index_01') - q('pinky_01'); return f, k, unit(np.cross(k, f)) * -x
        f0, k0, n0 = hand(g); f1, k1, n1 = hand(u); A[I['hand' + e]] = turn(f0, k0, f1, k1)
        for n in ('index', 'middle', 'ring', 'pinky', 'thumb'):
            for k in (1, 2, 3):
                nx = f'{n}_0{k + 1}' if k < 3 else n + '_04_leaf'; d0, d1 = g(nx) - g(f'{n}_0{k}'), u(nx) - u(f'{n}_0{k}'); s0, s1 = (k0, k1) if n != 'thumb' else (np.cross(d0, .8 * n0 - .25 * unit(f0) - .6 * unit(k0)), np.cross(d1, .8 * n1 - .25 * unit(f1) - .6 * unit(k1))); A[I[f'{n}_0{k}{e}']] = turn(d0, s0, d1, s1)
        z = np.array([0, 0, 1.]); A[I['thigh' + e]] = turn(g('calf') - g('thigh'), z, u('calf') - u('thigh'), z); A[I['calf' + e]] = turn(g('foot') - g('calf'), z, u('foot') - u('calf'), z)
    C = [R.from_matrix(G[i].T @ A[i]).as_quat() for i in range(65)]; return N, ['' if p < 0 else N[p] for p in par], P, C
CLIPS = ['Idle_Shield_Loop', 'Sword_Regular_A', 'Sword_Regular_A_Rec', 'Sword_Block']
if __name__ == '__main__':
    A, B = Glb(sys.argv[1]), Glb(sys.argv[2]); O = sys.argv[3]; assert A.name == B.name and A.par == B.par and len(A.name) == 65; P, G = A.fk(A.lt[None], A.lr[None]); I = {n: i for i, n in enumerate(A.name)}
    json.dump(dict(source='Universal Animation Library 2, Quaternius, CC0', names=A.name, par=A.par, rest_p=np.round(P[0], 5).tolist(), rest_q=[np.round(g.as_quat()[0], 6).tolist() for g in G]), open(HERE + '/ual_rig.json', 'w'))
    hd = dict(fps=60, names=A.name, par=A.par, rest=dict(pelvis=P[0, 1].round(5).tolist(), foot=P[0, I['foot_l']].round(5).tolist(), hip=round(float(P[0, I['thigh_l'], 1]), 5)), clips={}); blob = b''
    for n in CLIPS:
        d = A.dur(n); F = int(round(d * 60)) + 1; ts = np.linspace(0, d, F); T, Q = A.sample(n, ts); Pi, Gi = A.fk(T, Q); Pr, Gr = B.fk(*B.sample(n, ts)); shift = np.median(Pr[:, I['Head']] - Pi[:, I['Head']], 0)
        assert max(np.abs((a.inv() * b).magnitude()).max() for a, b in zip(Gi[1:], Gr[1:])) < .02, n          # both files hold the same motion
        # feet: find where the root-motion version really stands still, and pin it there
        ft = [Pr[:, I['foot' + s]].copy() for s in ('_l', '_r')]; con = []
        for k, s in enumerate(('_l', '_r')):
            b = Pr[:, I['ball' + s]]; v = np.linalg.norm(np.gradient(b, ts, axis=0), axis=1); c = (v < .55) & (b[:, 1] < .035); c = np.convolve(c, np.ones(3), 'same') >= 2; con.append(c); i = 0; x = ft[k]; raw = x.copy()
            while i < F:
                if not c[i]: i += 1; continue
                j = i
                while j + 1 < F and c[j + 1]: j += 1
                if j - i >= 4:
                    drift = b[i:j + 1][:, [0, 2]] - np.median(b[i:j + 1][:, [0, 2]], 0); x[i:j + 1, 0] -= drift[:, 0]; x[i:j + 1, 2] -= drift[:, 1]
                    for m in range(1, 5):          # ease in and out of the pin
                        w = 1 - m / 5
                        if i - m >= 0 and not c[i - m]: x[i - m] += (x[i] - raw[i]) * w
                        if j + m < F and not c[j + m]: x[j + m] += (x[j] - raw[j]) * w
                i = j + 1
            print(n, s, 'planted', round(c.mean(), 2), 'source drift while planted', round(float(np.ptp(raw[c][:, [0, 2]], 0).max()) if c.any() else 0, 3), 'm')
        rec = np.concatenate([Pr[:, 1], ft[0], ft[1], np.stack(con, 1).astype(float)], 1).astype('<f4'); q = R.from_quat(Q.reshape(-1, 4)).as_quat().reshape(F, 65, 4)
        for f in range(1, F): q[f][(q[f] * q[f - 1]).sum(1) < 0] *= -1
        hd['clips'][n] = dict(frames=F, dur=round(float(d), 4), off=len(blob), end=[round(float(x), 4) for x in (Pr[-1, I['foot_l']] - Pr[0, I['foot_l']])]); blob += rec.tobytes() + np.round(q * 32767).astype('<i2').tobytes()
        if len(blob) % 4: blob += b'\0' * (4 - len(blob) % 4)
    e = hd['clips']; open(O + '/moves.bin', 'wb').write(gzip.compress(blob, 9)); json.dump(hd, open(O + '/moves.json', 'w')); print({k: (v['frames'], v['end']) for k, v in e.items()}, os.path.getsize(O + '/moves.bin') // 1024, 'KB')
