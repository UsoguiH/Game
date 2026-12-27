#!/usr/bin/env python3
"""Original score + sound design for the film, synthesised from scratch (no samples).
Tempo and hits follow the picture: 135.7 BPM, one bar = 1.768 s, first downbeat at 0.45 s.
Usage: python3 tools/score.py out.wav"""
import sys, wave
import numpy as np
SR, DUR = 48000, 1752 / 60
N = int(SR * DUR); BAR = 1.768; E8 = BAR / 8; T0 = .45
rng = np.random.default_rng(7)
HOOK, MID = 318, 212                              # frames added before the opening / by the checkout
fn = lambda f: (f - 1) / 60                       # film frame -> seconds
fr = lambda f: fn(f + HOOK + (MID if f > 770 else 0))   # the same for scenes that keep their own numbering
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(SR * d)) / SR

def filt(x, lo=None, hi=None, order=2):           # zero-phase band limiting in the frequency domain
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    if lo: X *= 1 / np.sqrt(1 + (lo / f) ** (2 * order))
    if hi: X *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    return np.fft.irfft(X, len(x))
def add(bus, x, at, g=1., pan=0.):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; a = (pan + 1) * np.pi / 4
    bus[0, i:i + len(x)] += x * g * np.cos(a) * 1.414; bus[1, i:i + len(x)] += x * g * np.sin(a) * 1.414
bus = lambda: np.zeros((2, N))

# ---- instruments
def kick(d=.42):
    t = tt(d); ph = 2 * np.pi * np.cumsum(46 + 135 * np.exp(-t * 38)) / SR
    return np.tanh(1.7 * np.sin(ph) * np.exp(-t * 8)) + .35 * filt(rng.normal(size=len(t)), 2500) * np.exp(-t * 260)
def sub(m, d):
    t = tt(d); f = hz(m) * (1 + .35 * np.exp(-t * 45)); e = np.minimum(t / .006, 1) * np.exp(-t * 1.15) * np.clip((d - t) / .06, 0, 1)
    return np.tanh(2.1 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * e
def snare():
    t = tt(.34); n = filt(rng.normal(size=len(t)), 1300, 11000)
    body = np.sin(2 * np.pi * np.cumsum(185 + 90 * np.exp(-t * 60)) / SR) * np.exp(-t * 30)
    clap = sum(np.where(t > o, np.exp(-(t - o) * 70), 0) for o in (0, .011, .021)) * .5
    return .55 * body + n * (.55 * np.exp(-t * 17) + .4 * clap)
def hat(d=.05, open_=False):
    t = tt(.24 if open_ else d); sq = sum(np.sign(np.sin(2 * np.pi * f * t + i)) for i, f in enumerate((3170, 4310, 5230, 6740, 7990, 9420)))
    return filt(sq * .12 + rng.normal(size=len(t)) * .5, 7500) * np.exp(-t * (16 if open_ else 85))
def pluck(m, d=.7, b=1.):                         # glassy FM bell: the "UI" voice
    t = tt(d); f = hz(m)
    return np.sin(2 * np.pi * f * t + 1.5 * b * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 16)) * np.exp(-t * 6.5) * np.minimum(t / .002, 1)
def pad(ms, d):
    t = tt(d); L = np.zeros((2, len(t)))
    for m in ms:
        for k, c in enumerate((-.09, -.03, .04, .1)):
            f = hz(m + c); s = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.3)) / h ** 1.55 for h in range(1, 9))
            L[k % 2] += s
    e = np.minimum(t / .35, 1) * np.clip((d - t) / .5, 0, 1)
    return L * e * (.86 + .14 * np.sin(2 * np.pi * .3 * t)) / (4 * len(ms))
def whoosh(d, peak=.6, lo=300, hi=7000):
    t = tt(d); x = t / d; n = rng.normal(size=len(t)); out = np.zeros(len(t))
    e = np.where(x < peak, (x / peak) ** 2.2, ((1 - x) / (1 - peak)) ** 1.6); K = 7
    for k in range(K):                            # sweeping bands
        c = lo * (hi / lo) ** (k / (K - 1)); w = np.exp(-((e * (K - 1) - k) ** 2) / 1.6); out += filt(n, c * .7, c * 1.5) * w
    return out * e
def tick(f=2600, d=.03): t = tt(d); return (np.sin(2 * np.pi * f * t) * .6 + filt(rng.normal(size=len(t)), 3000) * .6) * np.exp(-t * 190)
def keyc():
    t = tt(.05); f = rng.uniform(1500, 2300)
    return filt(rng.normal(size=len(t)), 1200, 8000) * np.exp(-t * 210) + .35 * np.sin(2 * np.pi * f * .22 * t) * np.exp(-t * 120)
def pop(f0=420, f1=980): t = tt(.11); return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.minimum(t / .05, 1)) / SR) * np.exp(-t * 34)
def click(): return np.concatenate([tick(1900, .02), np.zeros(int(.055 * SR)), .55 * tick(2700, .02)])
def boom(d=2.2): t = tt(d); return np.sin(2 * np.pi * np.cumsum(34 + 50 * np.exp(-t * 5)) / SR) * np.exp(-t * 2.4) + .25 * filt(rng.normal(size=len(t)), 60, 420) * np.exp(-t * 4)

drums, bass, mus, fx = bus(), bus(), bus(), bus()
bars = [T0 + i * BAR for i in range(16)]
# F minor: Fm9 | Dbmaj9 | Ab | Eb
CH = [([53, 60, 63, 67, 68], 29), ([49, 56, 60, 63, 65], 25), ([56, 60, 63, 67, 70], 32), ([51, 58, 62, 65, 67], 27)]
MEL = [[(0, 84), (1.5, 82), (3, 79), (5, 80), (6, 75)], [(0, 80), (1.5, 79), (3, 75), (6, 77), (7, 79)], [(0, 82), (1.5, 79), (3, 75), (4.5, 72), (6, 75)], [(0, 77), (1.5, 79), (3, 74), (5, 77), (6.5, 82)]]
kicks = []
for i, b in enumerate(bars):
    ch, root = CH[i % 4]; last = i == 15; full = i in (1, 2) or 4 <= i <= 13
    p = pad(ch, BAR + .5 if not last else DUR - b); s = int(b * SR); m = min(p.shape[1], N - s); mus[:, s:s + m] += p[:, :m] * (.9 if full else .75)
    if last: add(bass, sub(root + 0, 1.9), b, .62); add(drums, kick(), b, .8); kicks.append(b); break
    kicks += [b, b + .66] + ([b + 5 * E8 + E8 / 2] if i in (2, 5, 7, 9, 11, 13) else [])
    add(bass, sub(root, .64), b, .72); add(bass, sub(root, 1.0), b + .66, .66)
    add(drums, snare(), b + .90 + (0 if i else 0), .55)
    if i in (2, 6, 9, 11): add(drums, snare(), b + 7 * E8, .26)
    if i > 0:                                     # hats on 8ths with rolls
        roll = {1: (6,), 2: (3, 6, 7), 5: (5,), 7: (3, 6), 9: (5,), 10: (6,), 11: (3, 7), 12: (2, 6), 13: (4,)}.get(i, ())
        for k in range(8):
            for r in range(4 if k in roll else 1): add(drums, hat(), b + k * E8 + r * E8 / 4, (.17 if k % 2 == 0 else .11) * (.65 + .12 * r if k in roll else 1), .22 if k % 2 else -.12)
        add(drums, hat(open_=True), b + 3.5 * E8, .085, .3)
    for st, n in MEL[i % 4]:                      # lead with a dotted-8th echo
        g = .13 if full else .085
        for e in range(4): add(mus, pluck(n, .8, .9 if full else .5), b + st * E8 + e * E8 * 1.5, g * .45 ** e, (-1) ** e * .35 * (e > 0))
for k in range(10): add(drums, snare(), 15.68 + (HOOK + MID) / 60 + k * E8 / 4, .10 + .025 * k)   # fill into the button
for k in kicks: add(drums, kick(), k, .85)
# side-chain
duck = np.ones(N); t = tt(.3)
for k in kicks: i = int(k * SR); m = min(len(t), N - i); duck[i:i + m] = np.minimum(duck[i:i + m], (1 - .62 * np.exp(-t * 13))[:m])
mus *= duck; bass *= np.sqrt(duck)

# ---- sound design, frame-locked
# hook: tap, number, zero, globe
add(fx, whoosh(.42, .85, 500, 6000), .0, .16); add(fx, click(), fn(24), .5); add(fx, boom(2.0), fn(28), .52); add(fx, whoosh(.9, .12, 300, 9000), fn(28), .30)
for i in range(46): f = 32 + 72 * (i / 46) ** 1.15; add(fx, tick(1500 + 48 * i, .022), fn(f), .10 + .0022 * i, (-1) ** i * .4)      # digits
add(fx, whoosh(1.15, .95, 200, 8000), fn(107) - 1.09, .17); add(fx, boom(2.2), fn(107), .60)
for m in (60, 67, 72, 75, 79): add(fx, pluck(m + 12, 1.6), fn(107), .11, (m - 69) / 14)
for i, f in enumerate((114, 118, 124, 128, 132)): add(fx, tick(2100 + 120 * i), fn(f), .2)
add(fx, whoosh(1.0, .62, 160, 9000), fn(161) - .62, .42); add(fx, boom(1.6), fn(161), .42)
for i, f in enumerate((168, 176, 183, 190, 199, 206, 212, 221, 229, 238, 246, 254, 262, 271, 280)): add(fx, pluck((75, 79, 82, 84, 87, 91, 94)[i * 3 % 7], .5), fn(f), .05, (-1) ** i * .6)
for f in (187, 192, 240, 245): add(fx, pop(420, 1000), fn(f), .16)
add(fx, whoosh(.75, .93, 200, 9000), fn(319) - .70, .34); add(fx, boom(1.4), fn(319), .34)
# checkout builds, pays, takes off
K = 1084
for i, f in enumerate((1, 5, 9, 13, 16, 17, 20, 21, 24, 28, 31, 35, 39)): add(fx, whoosh(.22, .4, 700, 6000), fn(K + f), .07, (-1) ** i * .5); add(fx, pop(260 + 30 * i, 640 + 55 * i), fn(K + f + 9), .085, (-1) ** i * .4)
for i in range(16): add(fx, keyc(), fn(K + 53.4 + 1.5 * i), .16, rng.uniform(-.2, .2))
add(fx, click(), fn(K + 110), .5); add(fx, pluck(80, .4), fn(K + 113), .08)
for i, m in enumerate((77, 80, 84, 89)): add(fx, pluck(m, 1.3), fn(K + 137) + i * .045, .17, -.3 + .2 * i)
add(fx, boom(1.0), fn(K + 137), .3); add(fx, whoosh(.36, .85, 300, 8000), fn(K + 163) - .31, .30); add(fx, boom(1.3), fn(K + 163), .36)
for i, f in enumerate((163, 168, 216, 221)): add(fx, tick(2200 + 100 * i), fn(K + f), .2)
for i, f in enumerate((166, 172, 178, 187, 200, 213, 224, 235, 246, 256, 265, 274, 282)): add(fx, pluck((72, 75, 77, 79, 82, 84, 87)[i % 7], .5), fn(K + f), .085, -.3 + .05 * i)
add(fx, boom(1.8), fn(K + 243), .5); add(fx, whoosh(.7, .15, 300, 8000), fn(K + 243), .22)
for m in (72, 79, 84, 87): add(fx, pluck(m, 1.4), fn(K + 243), .11, (m - 79) / 12)
add(fx, click(), fr(1045), .5)                                                          # the last tap
for f in (45, 49, 53, 57, 61): add(fx, tick(2000 + 12 * f), fr(f), .20)                        # opening words
for i, f in enumerate((45, 49, 53, 57, 61, 97, 101, 105, 109, 115)): add(fx, pop(300 + 34 * i, 700 + 60 * i), fr(f), .085, (-.5, .4)[i % 2])
for f, d in ((163, .5), (223, .45), (307, .4), (351, .5), (403, .55), (523, .6), (855, .55), (1005, .6), (1053, .45), (1075, .4)): add(fx, whoosh(d, .72), fr(f) - d * .72, .27)
for i, f in enumerate((163, 351, 353, 355)): add(fx, tick(2000 + 220 * i), fr(f), .17, -.3 + .2 * i)
for i, f in enumerate((223, 227, 231, 235)): add(fx, pop(520 + 60 * i, 1100 + 90 * i), fr(f), .11, (-.4, .4)[i % 2])
for k in range(12): add(fx, tick(3200 if k % 2 else 2700, .022), fr(309) + k * .1105, .13)    # clock
add(fx, whoosh(1.9, .5, 180, 2600), fr(404), .13)                                         # ring turning
add(fx, pop(260, 620), fr(566), .16)                                                     # bar expands
for f in (596, 599, 602, 605, 608, 611, 612, 614.5, 617.5, 620.5, 623.5, 626.5): add(fx, keyc(), fr(f), .34, rng.uniform(-.2, .2))
add(fx, click(), fr(640), .36); add(fx, whoosh(.5, .4, 900, 9000), fr(640), .10); add(fx, pluck(89, .6), fr(652), .10); add(fx, whoosh(.4, .3, 700, 7000), fr(666), .12)
add(fx, pop(), fr(681), .13, -.3); add(fx, pop(500, 1200), fr(687), .11, .3); add(fx, click(), fr(705), .36)
add(fx, whoosh(.45, .5, 500, 5000), fr(745), .14, -.4); add(fx, pop(300, 520), fn(1168), .26); add(fx, boom(.6), fn(1168), .22)
for f in (855, 857, 859, 861, 871, 875, 881): add(fx, tick(2400), fr(f), .13)
for f in (879, 909, 935, 959): add(fx, tick(1500, .04), fr(f), .10)
add(fx, whoosh(1.0, .92, 200, 9000), fr(1005) - .92, .24)                               # riser
add(fx, boom(2.), fr(1005), .40); add(fx, pop(340, 800), fr(1005), .20)
add(fx, pop(380, 760), fr(1075), .20); add(fx, pluck(84, .9), fr(1075), .13)
for i, f in enumerate((1103, 1115, 1119)): add(fx, pluck((75, 79, 84)[i], 1.1), fr(f), .15, -.2 + .2 * i)
add(fx, whoosh(1.1, .75, 250, 6000), 18.35 + (HOOK + MID) / 60, .13)

# ---- shared stereo reverb, mix, gentle limiting
def reverb(x, d=1.9):
    n = int(SR * d); t = np.arange(n) / SR; M = 2 ** int(np.ceil(np.log2(N + n))); out = np.zeros((2, N)); src = np.fft.rfft(filt(x.mean(0), 250), M)
    for c in range(2): out[c] = np.fft.irfft(src * np.fft.rfft(filt(rng.normal(size=n), 200, 6500) * np.exp(-t * 3.4) * np.minimum(t / .012, 1), M), M)[:N]
    return out * .02
mix = drums * .9 + bass * .6 + mus * 1.3 + fx * 1.05 + reverb(mus * .8 + fx * .8 + drums * .08)
mix = np.stack([filt(c, 26) for c in mix])
g = np.ones(N); i = int((18.9 + (HOOK + MID) / 60) * SR); g[i:] = np.linspace(1, 0, N - i) ** 1.4; mix *= g
mix /= np.abs(mix).max() * .95; mix = np.tanh(mix); mix *= .84 / np.abs(mix).max()          # only the peaks are rounded
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T * 32767 + rng.uniform(-.5, .5, (N, 2))).astype('<i2').tobytes())
