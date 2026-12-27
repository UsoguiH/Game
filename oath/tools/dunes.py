"""the shape of the desert behind the main menu. x to the right, y into the picture, z up, in metres; the wind blows to the right.
A dune is a sinuous crest line with a height; sand lies from it at the angle of repose on the sheltered side and much flatter, and hollow, on the side of the wind. Where dunes meet, the higher sand wins,
which gives the sharp crossing ridges of real ones. Wind ripples are grown from noise by a band filter that feeds itself, so they fork and end like real ripples"""
import os, math, tempfile, numpy as np
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ripples(n=2048, waves=92, seed=3, spread=.20, steps=60):
    """a tile of n x n that repeats; crests across x. Returns heights of -1 to 1"""
    q = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f, f); r = np.hypot(fx, fy); a = np.arctan2(fy, np.abs(fx) + 1e-9); G = np.exp(-((r - waves) / (waves * .16)) ** 2 - (a / spread) ** 2); u = q.normal(0, 1, (n, n))
    for i in range(steps): u = np.fft.ifft2(np.fft.fft2(u) * G).real; u /= u.std() + 1e-9; u = np.tanh(u * 1.15)
    u = np.fft.ifft2(np.fft.fft2(u) * np.exp(-(r / (waves * 2.6)) ** 2)).real; return (u / np.abs(u).max()).astype('f4')
def field(n, beta, seed, lo=2, hi=400):
    """soft noise that repeats, standard deviation 1"""
    q = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f, f); r = np.hypot(fx, fy); r[0, 0] = 1; A = r ** (-beta / 2) * (r >= lo) * np.exp(-(r / hi) ** 2); u = np.fft.ifft2(np.fft.fft2(q.normal(0, 1, (n, n))) * A).real; return (u / u.std()).astype('f4')
def take(T, u, v):
    """reads a tile, u and v in tiles, soft between its points"""
    n = T.shape[0]; x = (u % 1) * n; y = (v % 1) * n; i = np.floor(x).astype('i4'); j = np.floor(y).astype('i4'); fx = (x - i).astype('f4'); fy = (y - j).astype('f4'); fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); i %= n; j %= n; k = (i + 1) % n; l = (j + 1) % n; return (T[j, i] * (1 - fx) + T[j, k] * fx) * (1 - fy) + (T[l, i] * (1 - fx) + T[l, k] * fx) * fy
def crest(P, n=34):
    """a soft line through points (x, y, height)"""
    P = np.array(P, 'f8'); t = np.linspace(0, len(P) - 1, n); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; G = lambda k: P[np.clip(k, 0, len(P) - 1)]; a, b, c, d = G(i - 1), G(i), G(i + 1), G(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
def dune(X, Y, C, wind=.26, lee=.62, turn=0.):
    """height of the sand that hangs on the crest C, everywhere"""
    best = np.full(X.shape, -1e3, 'f4'); c, s = np.cos(turn), np.sin(turn)
    C = C.astype('f4')
    for (x0, y0, z0), (x1, y1, z1) in zip(C[:-1], C[1:]):
        ex = x1 - x0; ey = y1 - y0; t = np.clip(((X - x0) * ex + (Y - y0) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); x = x0 + ex * t; y = y0 + ey * t; z = z0 + (z1 - z0) * t
        dx = X - x; dy = Y - y; d = np.sqrt(dx * dx + dy * dy) + 1e-4; k = (dx * c + dy * s) / d; w = np.clip(.5 + 1.6 * k, 0, 1); w = w * w * (3 - 2 * w); q = np.maximum(z, .4); t = d * wind / (1.12 * q); f = 1 - np.minimum(t, 1); h = z - d * lee * w - (1 - w) * q * (1 - f ** 1.75 + 2 * np.maximum(t - 1, 0)); np.maximum(best, h, out=best)
    return best
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def kept(name, f):
    p = os.path.join(os.environ.get('OATH_TMP', tempfile.gettempdir()), f'oath_{name}.npy')
    if not os.path.exists(p): np.save(p, f())
    return np.load(p)
N1 = kept('n1', lambda: field(512, 3.6, 11, 2, 9)); N2 = kept('n2', lambda: field(512, 3.4, 12, 2, 11)); N3 = kept('n3', lambda: field(512, 3.4, 13, 2, 12)); RIP = kept('rip', ripples)
CRESTS = [
    # the great dune at the right: its crest comes down towards the eye in an S and dies out in the plain
    ([(50, 104, 14.5), (35, 86, 18.5), (23, 73, 16.0), (18.5, 62, 12.6), (9, 53, 10.2), (5.0, 45, 7.0), (-1.5, 38, 4.6), (-3.2, 31, 2.5), (-9.0, 25, 1.0), (-13, 20, -.5)], .25, .62, .05),
    ([(35, 86, 18.5), (45, 76, 13.5), (52, 63, 9), (66, 56, 5)], .30, .58, -1.2),
    # the one at the left, farther away, behind the list
    ([(-64, 190, 13), (-52, 158, 20), (-40, 140, 22), (-36, 118, 17), (-24, 100, 11.5), (-20, 84, 7), (-11, 72, 3.4), (-8, 60, .8)], .24, .62, .2),
    ([(-40, 140, 22), (-20, 146, 17), (2, 160, 14.5), (18, 156, 11), (34, 168, 10)], .30, .60, -1.35),
    ([(-58, 92, 3.5), (-44, 74, 5.8), (-35, 60, 4.6), (-26, 50, 2.6), (-20, 40, .6)], .22, .60, .1),
    # low ones on the plain
    ([(16, 40, .6), (18, 32, 1.7), (15, 25, 1.35), (16.5, 19, .5), (13.5, 14, -.6)], .20, .58, .25),
    ([(-33, 44, 1.0), (-25, 36, 2.4), (-22, 28, 1.8), (-15, 21, .6), (-14, 15, -.6)], .20, .58, .1),
    # the sea of dunes behind
    ([(60, 300, 20), (84, 262, 30), (104, 230, 27), (112, 196, 19), (132, 170, 12)], .25, .60, .1), ([(-10, 330, 18), (14, 290, 27), (30, 256, 24), (38, 226, 16), (52, 204, 9)], .25, .60, .1), ([(-150, 330, 22), (-126, 286, 33), (-104, 250, 30), (-96, 214, 20), (-80, 190, 11)], .25, .60, .1), ([(-60, 380, 20), (-38, 340, 30), (-30, 300, 25), (-14, 270, 15)], .25, .6, .1), ([(150, 420, 30), (176, 360, 42), (190, 310, 32), (214, 280, 20)], .25, .6, .1), ([(-260, 420, 28), (-226, 360, 44), (-200, 320, 36), (-190, 280, 22)], .25, .6, .1)]
def land(X, Y, tip, fine=True):
    """height, and how strongly the ripples stand (for the colour of the sand)"""
    X = X.astype('f4'); Y = Y.astype('f4'); d = np.hypot(X, Y + 5.4); far = smooth(Y, 9, 34)
    wx = X + far * (1.5 * take(N1, X / 95, Y / 95) + .28 * take(N2, X / 44, Y / 44)); wy = Y + far * 1.5 * take(N2, X / 90 + .3, Y / 90)
    base = -.95 * smooth(Y, 1.5, 15) + far * (.75 * take(N3, X / 210, Y / 210) + .0035 * Y); Z = base
    for C, w, l, t in CRESTS:
        C = crest(C); m = (Y > C[:, 1].min() - C[:, 2].max() * 5) ; H = np.full(X.shape, -1e3, 'f4'); H[m] = dune(wx[m], wy[m], C, w, l, t); Z = smax(H, Z, .10 + .010 * np.maximum(C[:, 2].max(), 0) + .0012 * d)
    r = np.random.default_rng(8)                      # hundreds of metres away: many ordinary dunes
    for i in range(34): x = r.uniform(-420, 420); y = r.uniform(300, 640); a = r.uniform(16, 38) * (.7 + y / 900); C = crest([(x - 40, y + 60, a * .45), (x - 14, y + 22, a), (x + 4, y, a * .9), (x + 12, y - 30, a * .5), (x + 30, y - 52, a * .1)], 9); m = Y > 180; Z[m] = np.maximum(Z[m], dune(wx[m], wy[m], C, .24, .6, .1))
    # the ground at the sword: a soft swell, and the sand the wind has piled against the blade
    n = 1 - smooth(Y, 4, 12); a = .045 * np.sin(X * .8 + .9 + .35 * Y) + .035 * (take(N1, X / 14, Y / 14) - float(take(N1, np.array(tip[0] / 14), np.array(tip[1] / 14)))) + .05 * np.exp(-((X - tip[0] - .2) ** 2 / 1.9 + (Y - tip[1]) ** 2 / 1.0)) + .02 - .045 * math.sin(tip[0] * .8 + .9); dx = X - tip[0] + .02; dy = Y - tip[1] + .035 + .035 * np.sin(4.2 * X + .6); r2 = (dx / np.where(dx < 0, .150, .34)) ** 2 + (dy / np.where(dx < 0, .13, .13 - .10 * np.clip(dx, 0, .6))) ** 2; pile = 1 / (1 + r2 * 1.15) ** 1.7; Z = Z + n * (a + .055 * pile)
    # ripples: three hands apart in front, bent by the ground, none where sand has just slid down or been piled up
    A = .42; ca, sa = np.cos(A), np.sin(A); u = X * ca - Y * sa; v = X * sa + Y * ca; u = u + .10 * take(N2, X / 9, Y / 9) + .025 * take(N3, X / 3.1, Y / 3.1); K = 9.8; h = take(RIP, u / K, v / K); h = take(RIP, (u + .016 * h) / K, v / K); s = np.clip(.72 + .30 * take(N3, X / 5.3 + .5, Y / 5.3), .30, 1.2) * (1 - .92 * np.clip(pile * 1.5, 0, 1)) * (1 - smooth(Y, 20, 46)); return Z + .0064 * s * h, h * s
