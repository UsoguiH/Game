"""the two skies of the Glass Sea, from three photographed ones (Poly Haven, CC0): a storm wall beside a burning gap, and the open morning after it.
Stored as (radiance / 12) ^ (1 / 2.4); u = turn to the right of the sun, v = (elevation / 90) ^ (1 / 1.7). Also works out the light they throw (nine numbers a colour). Usage: seasky.py OUTDIR"""
import os, sys, json, math, numpy as np, cv2; from scipy.ndimage import map_coordinates, gaussian_filter
SRC = os.environ.get('OATH_SKY', '/tmp/claude-0/s/703836341892/scratchpad/sk/'); W, H, MX, GA, EP = 4096, 768, 12., 2.4, 1.7; rad = math.radians
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lum = lambda c: c @ np.array([.21, .72, .07])
az = ((np.arange(W) + .5) / W - .5) * 2 * np.pi; el = ((np.arange(H) + .5) / H) ** EP * np.pi / 2; E, A = np.meshgrid(el, az, indexing='ij'); D = np.degrees
def load(n): return cv2.imread(SRC + n + '.4k.hdr', -1)[..., ::-1].astype(np.float32)
def sunat(h): i = np.unravel_index(gaussian_filter(np.minimum(h[:h.shape[0] // 2 + 20].sum(2), 60000), 3).argmax(), (h.shape[0] // 2 + 20, h.shape[1])); return (i[1] + .5) / h.shape[1] * 2 * np.pi, np.pi / 2 - (i[0] + .5) / h.shape[0] * np.pi
def take(h, sun, e, da=0., cap=30.): w = h.shape[1]; hh = np.minimum(h, cap); u = np.mod(sun + A + da, 2 * np.pi) / (2 * np.pi) * w - .5 + 8; v = (np.pi / 2 - e) / np.pi * h.shape[0] - .5; return np.stack([map_coordinates(np.pad(hh[..., k], ((0, 0), (8, 8)), mode='wrap'), [v, u], order=1, mode='nearest') for k in range(3)], -1)
def low(e, foot, upto): f, t = rad(foot), rad(upto); return np.where(e < t, f + (t - f) * (e / t) ** 1.25, e)          # trees and roofs on the horizon are left out: the sky above them reaches down instead
rng = np.random.default_rng(7)
def noise(n, m, wrap=True):
    g = rng.random((n + 1, m)); g = np.concatenate([g, g[:, :1]], 1); y = np.linspace(0, n - .001, H); x = np.linspace(0, m - .001, W); f = lambda t: t * t * (3 - 2 * t); yi, xi = y.astype(int), x.astype(int); fy, fx = f(y - yi)[:, None], f(x - xi)[None]; return (g[yi][:, xi] * (1 - fy) + g[yi + 1][:, xi] * fy) * (1 - fx) + (g[yi][:, xi + 1] * (1 - fy) + g[yi + 1][:, xi + 1] * fy) * fx
# ---- the storm
st = load('cedar_bridge_sunset_1'); fi = load('the_sky_is_on_fire'); a0, _ = sunat(st); a1 = (682 + .5) / 1024 * 2 * np.pi
s = take(st, a0, low(E, 9.6, 24), cap=9.); s /= np.median(lum(s)); f = take(fi, a1, np.maximum(E, rad(1.2)), cap=9.); f /= np.median(lum(f[:, np.abs(D(az)) < 60]))
aw = np.abs(D(A)); fire = ss(78, 34, aw + 9 * (noise(5, 24) - .5)) * ss(62, 26, D(E)); L = lum(f)[..., None]; f = f * np.array([1.18, .86, .52]) ** (.4 + .8 * ss(.6, 2.6, L)); f = f * (.62 + .55 * ss(.7, 2.2, L)) * 1.05
L = lum(s)[..., None]; far = ss(28, 105, aw)[..., None]; slate = L * np.array([.78, .98, 1.26]); s = s * (1 - .72 * far) + .72 * far * slate; s = np.where(s > 0, s, 0) ** 1.22; warm = np.array([1.35, .86, .50]); s = s * (1 - .8 * (1 - far)) + .8 * (1 - far) * lum(s)[..., None] * warm
right = np.maximum(ss(38, 88, D(A)), ss(-128, -160, D(A)))[..., None]; Ls = lum(s)[..., None]; s = s * (1 - right) + right * (np.minimum(Ls, .9 + (Ls - .9) * .35) * .62) * (np.array([.86, .97, 1.16]) + np.array([.34, .02, -.22]) * ss(1.15, 2.0, Ls))
side = ss(-14, -60, D(A)) * ss(-178, -128, D(A)); s *= (1 - .50 * side * ss(46, 12, D(E)))[..., None]
c = s * .80 * (1 - fire[..., None]) + f * fire[..., None]
# rain hanging under the storm: slanting curtains, softly torn
sl = D(A) + 9 * (E / rad(20)); k = np.zeros_like(E)
for fr, am in ((.30, .5), (.85, .3), (2.3, .2)): t = (sl * fr) % 360; k += am * np.interp(np.mod(t, 256), np.arange(257), np.r_[(q := gaussian_filter(rng.random(256), .8, mode='wrap')), q[0]])
k = (k - k.min()) / (k.max() - k.min()); rain = side * ss(20 + 0, 6, D(E) - 6 * (noise(1, 30) - .5)) * (.35 + .65 * ss(.25, .8, k)); base = np.array([.215, .285, .385]) * .80; c = c * (1 - .80 * rain[..., None]) + base * (.55 + .75 * k[..., None]) * .80 * rain[..., None]
# the shelf of the storm: a dark, torn lower edge
edge = 15 + 5 * (noise(1, 40) - .5) + 2.4 * (noise(1, 160) - .5) + 1.0 * (noise(1, 420) - .5); sh = side * np.exp(-((D(E) - edge) / np.where(D(E) > edge, 7., 1.7)) ** 2); c *= (1 - .42 * sh)[..., None]
# burning strip on the horizon, brightest under the sun
g = np.exp(-(D(E) / 3.4) ** 1.2) * np.exp(-(D(A) / 58) ** 2); c = c * (1 - .55 * g[..., None]) + np.array([4.8, 1.55, .38]) * (g * (.72 + .5 * noise(26, 30)))[..., None]; g2 = np.exp(-((D(E) - .4) ** 2 + (D(A) * .75) ** 2) / 42.); c += np.array([5.4, 2.1, .60])[None, None] * g2[..., None] * .9
hz = np.exp(-(D(E) / 2.2)); hc = np.stack([gaussian_filter(c[int(H * .16), :, j], 60, mode='wrap') for j in range(3)], -1); c = c * (1 - .55 * hz[..., None]) + .55 * hz[..., None] * hc[None]          # the air is thickest low down
# ---- the morning after
um = load('umhlanga_sunrise'); a2 = (614 + .5) / 1024 * 2 * np.pi; seaward = ss(70, 44, aw); m1 = take(um, a2, np.maximum(E, rad(.9)), cap=8.); m2 = take(um, a2, low(E, 10.5, 25), cap=8.); m = m1 * seaward[..., None] + m2 * (1 - seaward[..., None]); m /= np.median(lum(m)); m = m ** 1.12 * np.array([1.04, .97, .97]); g = np.exp(-(D(E) / 5.) ** 1.1) * np.exp(-(D(A) / 72) ** 2); m += np.array([3.0, 1.5, .75]) * g[..., None] * .8; hz2 = np.exp(-D(E) / 3.); hc = np.stack([gaussian_filter(m[int(H * .2), :, j], 90, mode='wrap') for j in range(3)], -1); m = m * (1 - .6 * hz2[..., None]) + .6 * hz2[..., None] * hc[None]
def light(c):          # irradiance of the sky and of its mirrored, darker image in the water
    dA = np.cos(E) * np.gradient(el)[:, None] * (2 * np.pi / W); out = np.zeros((9, 3)); x, y, z = np.sin(A) * np.cos(E), np.sin(E), np.cos(A) * np.cos(E); av = (c * dA[..., None]).sum((0, 1)) / (2 * np.pi)
    for sg in (1, -1):
        fr = .02 + .98 * (1 - np.abs(y)) ** 4; v = c if sg > 0 else c * (fr * .8)[..., None] + av * np.array([.36, .35, .33]) * (1 - fr)[..., None]; Y = y * sg
        for i, b in enumerate((.282095 + 0 * x, .488603 * Y, .488603 * z, .488603 * x, 1.092548 * x * Y, 1.092548 * Y * z, .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - Y * Y))): out[i] += (v * (b * dA)[..., None]).sum((0, 1))
    return out.tolist()
j = {}
for n, q, k in (('sea', c, .42), ('seb', m, .50)):
    q = np.maximum(q * k, 0); v = np.clip(q / MX, 0, 1) ** (1 / GA); cv2.imwrite(sys.argv[1] + f'/{n}.webp', (np.clip(v[..., ::-1] * 255 + rng.random((H, W, 1)) , 0, 255)).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 95]); j[n] = light(np.minimum(q, MX)); print(n, os.path.getsize(sys.argv[1] + f'/{n}.webp') // 1024, 'KB', q.max(), q.mean((0, 1)))
json.dump(j, open(sys.argv[1] + '/sea.json', 'w'))
