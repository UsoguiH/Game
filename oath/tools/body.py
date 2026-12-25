"""CC0 MakeHuman base mesh -> scaled body, joints, skin weights for our own skeleton"""
import numpy as np, json, functools, os
D = os.environ.get('OATH_SRC', '/tmp/claude-0/s/703836341892/scratchpad/src/') + 'mh/'
@functools.lru_cache(None)
def base():
    V = []; F = []; G = []; g = ''
    for l in open(D + '3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '): F.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]]); G.append(g)
    return np.array(V), F, G
def target(n):
    ix = []; d = []
    for l in open(D + 'targets/macrodetails/' + n + '.target'):
        if l[0] == '#' or not l.strip(): continue
        p = l.split(); ix.append(int(p[0])); d.append([float(x) for x in p[1:4]])
    return np.array(ix, int), np.array(d, float).reshape(-1, 3)
def shape(T):
    V = base()[0].copy()
    for n, w in T.items(): i, d = target(n); V[i] += d * w
    return V
SK = json.load(open(D + 'rigs/default.mhskel')); W = json.load(open(D + 'rigs/default_weights.mhw'))['weights']
jpos = lambda V, n: V[SK['joints'][n]].mean(0)
head = lambda V, b: jpos(V, SK['bones'][b]['head']); tail = lambda V, b: jpos(V, SK['bones'][b]['tail'])
BN = ['hips', 'spine1', 'spine2', 'spine3', 'neck', 'head']; PAR = {'hips': None, 'spine1': 'hips', 'spine2': 'spine1', 'spine3': 'spine2', 'neck': 'spine3', 'head': 'neck'}
SRC = {'hips': 'root', 'spine1': 'spine04', 'spine2': 'spine03', 'spine3': 'spine02', 'neck': 'neck01', 'head': 'head'}
FING = [f'f{f}{s}' for f in range(1, 6) for s in 'abc']
for s in ('.L', '.R'):
    for n, p, src in (('shoulder', 'spine3', 'clavicle'), ('uparm', 'shoulder', 'upperarm01'), ('foarm', 'uparm', 'lowerarm01'), ('fotw', 'foarm', 'lowerarm02'), ('hand', 'foarm', 'wrist'), ('thigh', 'hips', 'upperleg01'), ('shin', 'thigh', 'lowerleg01'), ('foot', 'shin', 'foot'), ('toe', 'foot', 'toe2-1')):
        BN.append(n + s); PAR[n + s] = p + ('' if p in ('spine3', 'hips') else s); SRC[n + s] = src + s
    for f in FING: BN.append(f + s); k = 'abc'.index(f[2]); PAR[f + s] = ('hand' if k == 0 else f[:2] + 'abc'[k - 1]) + s; SRC[f + s] = f'finger{f[1]}-{k + 1}' + s
def gb(b):
    s = b[-2:] if b[-2:] in ('.L', '.R') else ''; n = b[:-2] if s else b
    if n in ('root', 'pelvis', 'spine05'): return 'hips'
    if n == 'spine04': return 'spine1'
    if n == 'spine03': return 'spine2'
    if n in ('spine02', 'spine01', 'breast'): return 'spine3'
    if n.startswith('neck'): return 'neck'
    if n in ('clavicle', 'shoulder01'): return 'shoulder' + s
    if n.startswith('upperarm'): return 'uparm' + s
    if n == 'lowerarm01': return 'foarm' + s
    if n == 'lowerarm02': return 'fotw' + s
    if n.startswith('finger'): return 'f' + n[6] + 'abc'[int(n[8]) - 1] + s
    if n.startswith(('wrist', 'metacarpal')): return 'hand' + s
    if n.startswith('upperleg'): return 'thigh' + s
    if n.startswith('lowerleg'): return 'shin' + s
    if n == 'foot': return 'foot' + s
    if n.startswith('toe'): return 'toe' + s
    return 'head'
@functools.lru_cache(None)
def weights():
    M = np.zeros((len(base()[0]), len(BN)))
    for b, l in W.items():
        k = BN.index(gb(b))
        for i, w in l: M[i, k] += w
    s = M.sum(1, keepdims=True); M = np.where(s > 0, M / np.maximum(s, 1e-9), 0); M[s[:, 0] == 0, 0] = 1; return M
def joints(V): return {b: head(V, SRC[b]) for b in BN}
def build(muscle=.6, heavy=0., ideal=.6, height=1.80, wide=1.):
    P = {'caucasian-male-young': 1, 'universal-male-young-averagemuscle-averageweight': 1 - muscle - heavy, 'universal-male-young-maxmuscle-averageweight': muscle, 'universal-male-young-maxmuscle-maxweight': heavy, 'proportions/male-young-averagemuscle-averageweight-idealproportions': ideal}
    V = shape(P); F, G = base()[1:]; bi = np.unique(np.concatenate([np.array(f) for f, g in zip(F, G) if g == 'body'])); lo = V[bi, 1].min(); s = height / (V[bi, 1].max() - lo); J = joints(V)
    t = lambda p: (p - np.array([0, lo, 0])) * s * np.array([wide, 1, 1]); return t(V), {k: t(v) for k, v in J.items()}, bi, {b + e: t(tail(V, f'finger{b[1]}-3' + e)) for b in FING if b[2] == 'c' for e in ('.L', '.R')}
