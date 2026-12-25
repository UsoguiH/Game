"""Turns the raw renders and bakes into what the game loads. Usage: pack.py arena|ivara"""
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
if 'ivara' in sys.argv:
    for n, q in (('color', 90), ('orm', 86), ('normal', 92)): save(np.asarray(Image.open(f'{S}/ivara_{n}.png').convert('RGB')), f'ivara_{n}', q, True)
    h = np.load(f'{S}/ivara_hair.npz'); v, n, uv, c, f = (h[k] for k in ('v', 'n', 'uv', 'c', 'f')); T = np.zeros_like(v); E = np.concatenate([f[:, [0, 2]], ]); a, b = f[0::2, 1], f[0::2, 2]; T[a] += v[b] - v[a]; T[b] += v[b] - v[a]; a, b = f[1::2, 0], f[1::2, 2]; T[a] += v[b] - v[a]; T[b] += v[b] - v[a]; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    glb(f'{S}/hair_raw.glb', dict(POSITION=v, NORMAL=n, TEXCOORD_0=uv, _TINT=c, _ALONG=T), f); print('hair triangles', len(f)); json.dump(json.load(open(f'{S}/ivara.json')), open(f'{D}/ivara.json', 'w'))
