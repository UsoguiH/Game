#!/usr/bin/env python3
"""Soundtrack for the film: a licensed track cut to the picture, plus one small set of recorded UI sounds.
Music: "Tech House vibes" by Alejandro Magana (A. M.), Mixkit Stock Music Free License.
Sounds: Mixkit Sound Effects Free License. Files are fetched on first use and never stored in this repository.
Usage: python3 tools/score.py out.wav [cache folder]   (needs numpy, soundfile, curl and ffmpeg with rubberband)"""
import os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
SR, FR = 48000, 1964; N = SR * FR // 60; BAR = 1.768
CACHE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(tempfile.gettempdir(), 'stripe-launch-audio'); os.makedirs(CACHE, exist_ok=True)
rng = np.random.default_rng(7)
A, C, K = 318, 742, 1084                          # frames before: the opening, the claims, the checkout
fn = lambda f: (f - 1) / 60                       # film frame -> seconds
fr = lambda f: fn(f + (C if f > 770 else A))      # the same for scenes that keep their own numbering

def fetch(url, name, af='anull'):
    src, wav = os.path.join(CACHE, name + '.mp3'), os.path.join(CACHE, name + '.wav')
    if not os.path.exists(src): subprocess.run(['curl', '-fsS', '-A', 'Mozilla/5.0', '-o', src, url], check=True)
    if not os.path.exists(wav): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af', af, '-ar', str(SR), '-ac', '2', wav], check=True)
    return sf.read(wav)[0].T

# ---- the sounds: name -> (Mixkit id, moment in the file that lands on the picture: None = first attack, 'peak' = loudest point)
KIT = {'click': (1117, None), 'key': (2541, None), 'key2': (2542, None), 'pop': (2358, None), 'tick': (1124, None), 'whoosh': (1490, 'peak'), 'sweep': (166, 'peak'), 'rush': (1492, 'peak'), 'impact': (1143, 'peak'), 'success': (2870, None)}
SND = {}
for n, (i, mark) in KIT.items():
    x = fetch(f'https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3', f'sfx-{i}'); e = np.sqrt((x[:, :x.shape[1] // 48 * 48].reshape(2, -1, 48) ** 2).mean((0, 2)))
    if mark == 'peak': e = np.convolve(e, np.ones(20) / 20, 'same'); at = int(e.argmax())
    else: at = int(np.argmax(e > e.max() * .2))
    SND[n] = (x / np.abs(x).max(), at * 48)
fx = np.zeros((2, N))
def put(name, at, g, pan=0., rate=1.):
    x, a = SND[name]
    if rate != 1: q = np.arange(0, x.shape[1] - 1, rate); x = np.stack([np.interp(q, np.arange(x.shape[1]), c) for c in x]); a = int(a / rate)
    i = int(at * SR) - a
    if i < 0: x = x[:, -i:]; i = 0
    x = x[:, :max(0, N - i)]; p = (pan + 1) * np.pi / 4; fx[0, i:i + x.shape[1]] += x[0] * g * np.cos(p) * 1.414; fx[1, i:i + x.shape[1]] += x[1] * g * np.sin(p) * 1.414
def typing(frames, g=.5):
    for j, t in enumerate(frames): put(('key', 'key2')[j % 3 == 1], fn(t), g * rng.uniform(.78, 1), rng.uniform(-.12, .12), rng.uniform(.95, 1.06))
click = lambda t, g=.95: put('click', t, g)
def pops(frames, g=.3): [put('pop', t, g, (-.3, .3)[j % 2], 1 + .035 * (j % 5)) for j, t in enumerate(frames)]

# ---- picture-locked sound design
click(fn(27)); put('impact', fn(29), .62); put('rush', fn(30), .22)                                            # the first tap
for i in range(26): put('tick', fn(33 + 70 * (i / 26) ** 1.1), .16 + .006 * i, (-1) ** i * .25, 1 + .012 * i)     # the counter
put('impact', fn(107), .70); pops([fn(f) for f in (114, 118, 124, 128, 132)], .30)
put('rush', fn(163), .50); pops([fn(f) for f in (187, 192, 240, 245)], .30)
put('whoosh', fn(318), .46); put('impact', fn(320), .34)
pops([fr(f) for f in (45, 49, 53, 57, 61)], .26); pops([fr(f) for f in (97, 101, 105, 109, 115)], .22)          # opening words
for f in (163, 223, 307, 403, 523): put('whoosh', fr(f), .30)                                                  # cuts
for f in (351,): put('sweep', fr(f), .34)
pops([fr(f) for f in (223, 227, 231, 235)], .22)
for k in range(6): put('tick', fr(309) + k * .221, .30, 0, .8 if k % 2 else 1.)                                   # clock
pops([fr(566)], .30); typing([A + f for f in (596, 599, 602, 605, 608, 611, 612, 614.5, 617.5, 620.5, 623.5, 626.5)], .62)
click(fr(640)); put('sweep', fr(666), .26); pops([fr(681), fr(687)], .24); click(fr(705)); put('sweep', fr(748), .26)
put('sweep', fn(K + 8), .32); put('sweep', fn(K + 26), .26, .3); pops([fn(K + f) for f in (24, 34, 44)], .18)     # the checkout assembles
typing([K + 53.4 + 1.8 * i for i in range(16)] + [K + 90, K + 93, K + 96], .52); pops([fn(1168)], .40)
click(fn(K + 109)); put('success', fn(K + 137), .50); put('whoosh', fn(K + 216), .46); put('impact', fn(K + 217), .30)
pops([fn(K + f) for f in (217, 223, 232, 256, 284, 310, 331, 348, 363, 378, 392, 404, 417)], .20)               # sales on the line
put('rush', fn(K + 428), .30); put('impact', fn(K + 429), .85); put('success', fn(K + 431), .22)              # first million
put('whoosh', fr(855), .42); put('whoosh', fr(1005), .42); click(fr(1045)); put('sweep', fr(1053), .32); pops([fr(f) for f in (1075, 1103, 1115, 1119)], .26)

# ---- the track: 122 BPM pulled to the film's 135.7, then cut on its own bar lines
src = fetch('https://assets.mixkit.co/music/130/130.mp3', 'music', 'rubberband=tempo=1.112676:transients=crisp:detector=percussive:channels=together:pitchq=quality')
low = lambda x, fc: np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (np.fft.rfftfreq(x.shape[-1], 1 / SR) / fc) ** 8), x.shape[-1])
e = np.sqrt((low(src.mean(0), 140)[:src.shape[1] // 48 * 48].reshape(-1, 48) ** 2).mean(1)); d = np.maximum(0, np.diff(e)); t = np.arange(len(d)) / 1000
beat = BAR / 4; fold = np.zeros(442); q = (t > 8 * BAR) & (t < 40 * BAR) & ((t / beat).astype(int) % 4 == 0); np.add.at(fold, (t[q] % beat * 1000).astype(int), d[q]); PH = fold[:220].argmax() / 1000 - .026      # the attack comes 26 ms before the steepest rise
#      film bars -> bars of the track: groove, drop at bar 2, quiet break under the checkout, second drop on the million, its own last hit
PLAN = [(-1, 10, 5), (10, 14, 44), (14, 17, 8), (17, 19, 48)]
mus = np.zeros((2, N)); X = int(.012 * SR); T = lambda b: .45 + b * BAR - .02
for a, b, s in PLAN:
    i0, i1 = int(T(a) * SR), int(T(b) * SR) + X; j = int((s * BAR + PH - .02) * SR); n = i1 - i0; x = src[:, j:j + n].copy(); n = x.shape[1]
    w = np.ones(n); w[:X] = np.linspace(0, 1, X) if a > -1 else 1; w[-X:] *= np.linspace(1, 0, X); x *= w
    if i0 < 0: x = x[:, -i0:]; i0 = 0
    x = x[:, :N - i0]; mus[:, i0:i0 + x.shape[1]] += x
k = int(fn(28) * SR); soft = np.stack([low(c, 260) for c in mus[:, :k + 4800]]); r = np.clip((np.arange(k + 4800) - k) / 900, 0, 1); mus[:, :k + 4800] = soft * .8 * (1 - r) + mus[:, :k + 4800] * r    # muffled until the tap
for f, depth, rel in ((28, .35, .30), (107, .45, .35), (K + 137, .30, .35), (K + 429, .30, .25)): i = int(fn(f) * SR); m = min(N - i, SR); mus[:, i:i + m] *= 1 - depth * np.exp(-np.arange(m) / SR / rel)

mix = mus * .62 + fx * .80; n = int(.35 * SR); mix[:, -n:] *= np.linspace(1, 0, n) ** 1.5
tmp = os.path.join(CACHE, 'mix.wav'); sf.write(tmp, mix.T, SR, subtype='FLOAT')
def lufs(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(o.rsplit('I:', 1)[1].split()[0])
g = -14 - lufs(tmp)
for _ in range(2):                                # same loudness and head-room as other online video
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=.82:attack=4:release=60:level=0,aresample={SR}', '-c:a', 'pcm_s16le', sys.argv[1]], check=True); g += -14 - lufs(sys.argv[1])
print(f'track phase {PH * 1000:.0f} ms, {lufs(sys.argv[1]):.1f} LUFS')
np.savez(os.path.join(CACHE, 'stems.npz'), mus=mus.astype('f4'), fx=fx.astype('f4')) if os.environ.get('STEMS') else None
