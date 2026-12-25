"""Turns the raw renders and bakes into what the game loads. Usage: pack.py [arena] [ivara] [warden] [clips]"""
import os, sys, json, struct
import numpy as np
from PIL import Image
S = os.environ.get('SALTBELL_OUT', './raw')
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'look'); os.makedirs(D, exist_ok=True)
RANGE = dict(sun=8, fill=3, env=6)        # Keep in step with src/look/shaders.ts.
rng = np.random.default_rng(1)

def exr(name):
    import OpenEXR
    for p in OpenEXR.File(f'{S}/{name}.exr').parts:
        for k, v in p.channels.items():
            if k.endswith('Combined'): return np.nan_to_num(v.pixels[..., :3].astype(np.float32))
    raise SystemExit('no picture in ' + name)
def curve(x, r):
    y = np.clip(x / r, 0, 1) ** (1 / 2.6) * 255; return np.clip(y + rng.random(y.shape[:2])[..., None] - .5 + .5, 0, 255).astype(np.uint8)
def save(a, name, q, half=False):
    im = Image.fromarray(a); im.save(f'{D}/{name}.webp', quality=q, method=5)
    if half: im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f'{D}/{name}_2k.webp', quality=q, method=5)
    print(name, im.size, os.path.getsize(f'{D}/{name}.webp') // 1024, 'KB')

def glb(path, attrs, index):
    """The smallest glTF that holds one mesh."""
    blob = b''; views = []; acc = []; names = {}
    for k, a in attrs.items():
        a = np.ascontiguousarray(a, np.float32); names[k] = len(acc); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=34962)); acc.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(a), type=f'VEC{a.shape[1]}', **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if k == 'POSITION' else {}))); blob += a.tobytes()
    ix = np.ascontiguousarray(index, np.uint32).ravel(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=ix.nbytes, target=34963)); acc.append(dict(bufferView=len(views) - 1, componentType=5125, count=len(ix), type='SCALAR')); blob += ix.tobytes()
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0)], meshes=[dict(primitives=[dict(attributes=names, indices=len(acc) - 1)])], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)

if 'arena' in sys.argv:
    V = np.fromfile(f'{S}/ribs_low_v.bin', '<f4').reshape(-1, 3); F = np.fromfile(f'{S}/ribs_low_i.bin', '<u4').reshape(-1, 3)
    U, inv = np.unique(np.round(V, 4), axis=0, return_inverse=True); F = inv.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; used, F = np.unique(F, return_inverse=True); U = U[used]; F = F.reshape(-1, 3); glb(f'{S}/ribs_raw.glb', dict(POSITION=U), F); print('arena triangles', len(F), 'points', len(U))
    json.dump(json.load(open(f'{S}/ribs.json')), open(f'{D}/ribs.json', 'w'), separators=(',', ':'))
    for v in ('main', 'left', 'right'):
        for w in ('sun', 'fill'):
            if os.path.exists(f'{S}/ribs_{v}_{w}.exr'): save(curve(exr(f'ribs_{v}_{w}'), RANGE[w]), f'{v}_{w}', 90 if v == 'main' else 84, v == 'main')
    # Blender looks along the middle of a panorama, three.js along its first quarter.
    turn = lambda a: np.roll(a, -a.shape[1] // 4, axis=1)
    save(curve(turn(exr('ribs_env_sun') + exr('ribs_env_fill')), RANGE['env']), 'env', 92); save(curve(turn(exr('ribs_sky')), RANGE['fill']), 'sky', 95)

# ------------------------------------------------------------------ fighters: skin, expressions, strands, shadow stand-in; and the clips, on the same bones
class Gltf:
    F, H, U = 5126, 5122, 5125
    def __init__(s): s.blob = b''; s.j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], accessors=[], bufferViews=[])
    def put(s, a, kind, target=None, norm=False, bounds=False):
        a = np.ascontiguousarray(a); s.blob += b'\0' * (-len(s.blob) % 4); v = dict(buffer=0, byteOffset=len(s.blob), byteLength=a.nbytes); s.blob += a.tobytes(); s.j['bufferViews'].append({**v, **(dict(target=target) if target else {})})
        c = {np.dtype('f4'): 5126, np.dtype('i2'): 5122, np.dtype('u2'): 5123, np.dtype('u4'): 5125}[a.dtype]; s.j['accessors'].append(dict(bufferView=len(s.j['bufferViews']) - 1, componentType=c, count=len(a) if kind != 'SCALAR' else a.size, type=kind, **(dict(normalized=True) if norm else {}), **(dict(min=np.atleast_1d(a.min(0)).tolist(), max=np.atleast_1d(a.max(0)).tolist()) if bounds else {}))); return len(s.j['accessors']) - 1
    def save(s, path):
        s.blob += b'\0' * (-len(s.blob) % 4); s.j['buffers'] = [dict(byteLength=len(s.blob))]; j = json.dumps(s.j).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.blob), 0x004E4942) + s.blob)
plain = lambda b: b.replace('.', '')
def skeleton(g, rig):
    B, H = rig['bones'], np.array(rig['head']); ix = {b: i for i, b in enumerate(B)}; g.j['nodes'] = [dict(name=plain(b), translation=(H[i] - (H[ix[p]] if p else 0)).tolist()) for i, (b, p) in enumerate(zip(B, rig['parent']))] + [dict(name=n) for n in ('stepL', 'stepR')]
    for b, p in zip(B, rig['parent']):
        if p: g.j['nodes'][ix[p]].setdefault('children', []).append(ix[b])
    g.j['nodes'].append(dict(name='rig', children=[i for i, p in enumerate(rig['parent']) if not p] + [len(B), len(B) + 1])); g.j['scenes'][0]['nodes'].append(len(g.j['nodes']) - 1); return ix, H
def whole_plates(v, f, mark):
    """Each loose piece of the shadow stand-in belongs to one plate or to none, or a torn plate would drag triangles across the arena."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, same = np.unique(np.round(v, 5), axis=0, return_inverse=True); t = same.ravel()[f.reshape(-1, 3)]; e = np.r_[t[:, :2], t[:, 1:]]; n, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(same.max() + 1,) * 2), directed=False); c = c[same.ravel()]; votes = np.zeros((n, 4)); np.add.at(votes, (c, np.round(mark).astype(int)), 1); return votes.argmax(1)[c].astype('f4')
def fighter(who):
    for n, q in (('color', 90), ('orm', 84), ('normal', 90)): im = Image.open(f'{S}/{who}_{n}.png').convert('RGB'); save(np.asarray(im), f'{who}_{n}', q, True)
    d = np.load(f'{S}/{who}.npz'); rig = json.load(open(f'{S}/{who}_rig.json')); g = Gltf(); ix, H = skeleton(g, rig); ib = np.tile(np.eye(4, dtype='f4'), (len(H), 1, 1)); ib[:, 3, :3] = -H; g.j['skins'] = [dict(joints=list(range(len(H))), inverseBindMatrices=g.put(ib.reshape(-1, 16), 'MAT4'))]; g.j['meshes'] = []
    for m in ('body', 'hair', 'shade'):
        if m + '__v' not in d.files: continue
        a = {k[len(m) + 2:]: d[k] for k in d.files if k.startswith(m + '__')}
        if m == 'shade': z = whole_plates(a['v'], a['f'], a['mask'][:, 2]); print(who, 'shadow marks put right', int((z != a['mask'][:, 2]).sum())); a['mask'] = np.c_[a['mask'][:, :2], z].astype('f4')
        at = dict(POSITION=g.put(a['v'], 'VEC3', 34962, bounds=True), JOINTS_0=g.put(a['j'].astype('u2'), 'VEC4', 34962), WEIGHTS_0=g.put(a['w'], 'VEC4', 34962))
        for k, n in (('n', 'NORMAL'), ('uv', 'TEXCOORD_0'), ('mask', '_MASK'), ('tint', '_TINT'), ('along', '_ALONG')):
            if k in a: at[n] = g.put(a[k], f'VEC{a[k].shape[1]}', 34962)
        pr = dict(attributes=at, indices=g.put(a['f'], 'SCALAR', 34963)); faces = [f for f in rig['faces'] if 'm_' + f in a]
        if faces: pr['targets'] = [dict(POSITION=g.put(a['m_' + f], 'VEC3', 34962, bounds=True)) for f in faces]
        g.j['meshes'].append(dict(name=m, primitives=[pr], **(dict(weights=[0.] * len(faces), extras=dict(targetNames=faces)) if faces else {}))); g.j['nodes'].append(dict(name=m, mesh=len(g.j['meshes']) - 1, skin=0)); g.j['scenes'][0]['nodes'].append(len(g.j['nodes']) - 1); print(who, m, len(a['v']), 'points', len(a['f']) // 3, 'triangles')
    g.save(f'{S}/{who}_raw.glb'); json.dump({**{k: rig[k] for k in ('columns', 'rows', 'lamp', 'face', 'waist', 'cape')}, 'tips': np.round(rig['tips'], 4).tolist(), 'grips': rig['grips']}, open(f'{D}/{who}.json', 'w'))
def motion():
    d = np.load(f'{S}/clips.npz'); t = json.load(open(f'{S}/clips.json')); rig = json.load(open(f'{S}/ivara_rig.json')); g = Gltf(); ix, H = skeleton(g, rig); n_ = len(H); g.j['animations'] = []; times = {}
    for name, c in t['clips'].items():
        n = len(d[name + '__hips']); times[n] = times.get(n) or g.put(np.arange(n, dtype='f4')[:, None] / t['fps'], 'SCALAR', bounds=True); sm, ch = [], []
        def track(node, path, a, kind, norm=False): sm.append(dict(input=times[n], output=g.put(a, kind, norm=norm))); ch.append(dict(sampler=len(sm) - 1, target=dict(node=node, path=path)))
        q = lambda a: np.round(a * 32767).astype('i2')
        for i, b in enumerate(t['bones']): track(ix[b], 'rotation', q(d[name + '__rot'][:, i]), 'VEC4', True)
        track(ix['hips'], 'translation', d[name + '__hips'].astype('f4'), 'VEC3'); track(ix['weapon'], 'translation', d[name + '__wt'].astype('f4'), 'VEC3'); track(ix['weapon'], 'rotation', q(d[name + '__wq']), 'VEC4', True); st = d[name + '__step']
        for k in (0, 1): track(n_ + k, 'translation', st[:, k, :3].astype('f4'), 'VEC3'); a = st[:, k, 3] / 2; track(n_ + k, 'rotation', q(np.c_[a * 0, np.sin(a), a * 0, np.cos(a)]), 'VEC4', True)
        g.j['animations'].append(dict(name=name, samplers=sm, channels=ch))
    g.save(f'{S}/clips_raw.glb'); json.dump({k: {a: b for a, b in c.items() if a != 'source'} for k, c in t['clips'].items()}, open(f'{D}/clips.json', 'w'), separators=(',', ':'))
    json.dump(t['clips'], open(f'{S}/clip_table.json', 'w')); print(len(t['clips']), 'clips')
for who in ('ivara', 'warden'):
    if who in sys.argv: fighter(who)
if 'clips' in sys.argv: motion()
