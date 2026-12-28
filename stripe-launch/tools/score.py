#!/usr/bin/env python3
"""Soundtrack for the film: one music track cut on its own bar lines, and a click on everything that moves on screen.
Music: "Minimal Tech" by Elijah Studio. Sounds: "SaaS SFX Pack" by MahdiEdits (ko-fi.com/s/4cfe36987f) and one Mixkit hit.
None of the source files are stored in this repository.
Usage: python3 tools/score.py out.wav <folder of the SFX pack> <music file> [cache folder]   (needs numpy, scipy, soundfile, curl, ffmpeg)
Set MIXER=<folder> to also write every sample, stem and clip position for the mixer view."""
import json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy.interpolate import PchipInterpolator
OUT, PACK, MUSIC = sys.argv[1:4]; SR = 48000; CACHE = sys.argv[4] if len(sys.argv) > 4 else os.path.join(tempfile.gettempdir(), 'stripe-launch-audio'); os.makedirs(CACHE, exist_ok=True)
js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'timing.js')).read()
FIRST, BEAT = map(float, re.search(r'FIRST = ([\d.]+), BEAT = ([\d.]+)', js).groups()); PAIRS = json.loads(re.search(r'PAIRS = (\[\[.*?\]\]);', js)[1])
xs = np.array([FIRST + p[0] * BEAT for p in PAIRS]); FR = round(xs[-1]); N = SR * FR // 60; grid = np.arange(1, FR + 1, .05); film = PchipInterpolator(xs, [p[1] for p in PAIRS])(grid)
fn = lambda f: (np.interp(f, film, grid) - 1) / 60   # a scene's frame number -> seconds in the finished film
bt = lambda b: (FIRST - 1 + b * BEAT) / 60            # beat of the music -> seconds
A, C, K = 318, 742, 1084                              # frames before: the opening, the claims, the checkout
fr = lambda f: fn(f + (C if f > 770 else A))          # scenes that keep their own numbering

TRACKS = {'music': ('Music', 'Minimal Tech - Elijah Studio', 0), 'click': ('Click', '5. Click.mp3', 0), 'type': ('Typing & counting', '6..mp3', 0), 'chime': ('Soft chime', '2..mp3', 0), 'chirp': ('Digital sparkle', '3..mp3', 0), 'gear': ('Clock gears', '7. Gears.mp3', 0), 'hit': ('Deep hit', 'Deep impact - Mixkit', 0)}
def load(path, a=0, d=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).T.astype(float).copy()
def clip(path, a=0, d=None):
    x = load(path, a, d); i, j = int(.002 * SR), int(.02 * SR); x[:, :i] *= np.linspace(0, 1, i); x[:, -j:] *= np.linspace(1, 0, j); return x / np.abs(x).max()
def shape(x, gain): X = np.fft.rfft(x); f = np.fft.rfftfreq(x.shape[1], 1 / SR) + 1e-9; x = np.fft.irfft(X * gain(f), x.shape[1]); return x / np.abs(x).max()
def env(x): return np.sqrt((x[:, :x.shape[1] // 48 * 48].reshape(2, -1, 48) ** 2).mean((0, 2)))
P = lambda n: os.path.join(PACK, n); hit = os.path.join(CACHE, 'sfx-1143.mp3')
if not os.path.exists(hit): subprocess.run(['curl', '-fsS', '-A', 'Mozilla/5.0', '-o', hit, 'https://assets.mixkit.co/active_storage/sfx/1143/1143-preview.mp3'], check=True)
def make_click():                                     # the pack's click without the bass under it, brighter, plus its own snap from file 6
    x = shape(clip(P('5. Click.mp3')), lambda f: 1 / np.sqrt(1 + (450 / f) ** 6) * (1 + 2.2 / (1 + (2200 / f) ** 4))); s = clip(P('6..mp3'), .605, .075); on = lambda y: int(np.argmax(np.abs(y).max(0) > .3 * np.abs(y).max())); a, b = on(x), on(s)
    x = x[:, max(0, a - 96):]; s = s[:, max(0, b - 96):]; x = x[:, :int(.13 * SR)].copy(); x[:, -2400:] *= np.linspace(1, 0, 2400); x[:, :s.shape[1]] += .55 * s[:, :x.shape[1]]; return x / np.abs(x).max()
def even(x): e = np.convolve(np.abs(x).max(0), np.ones(1200) / 1200, 'same'); x = x / (e + .02) ** .75; return x / np.abs(x).max()
SMP = {'click': make_click(), 'type': clip(P('6..mp3'), .1, .62), 'chime': clip(P('2..mp3')), 'chirp': clip(P('3..mp3')), 'gear': clip(P('7. Gears.mp3'), 159.14, .17), 'hit': clip(hit, .5, 2.2)}
SMP['letters'] = even(SMP['type'])
MARK = {k: int(np.argmax(env(x) > env(x).max() * .2)) / 1000 for k, x in SMP.items()}
EVENTS, STEM = [], {k: np.zeros((2, N)) for k in TRACKS}
def put(track, at, db, label, smp=None, pan=0.):
    smp = smp or track; x = SMP[smp]; t = at - MARK[smp]; i = int(t * SR); x = x[:, max(0, -i):]; i = max(0, i); x = x[:, :N - i]; g = 10 ** (db / 20); p = (pan + 1) * np.pi / 4
    STEM[track][0, i:i + x.shape[1]] += x[0] * g * np.cos(p) * 1.414; STEM[track][1, i:i + x.shape[1]] += x[1] * g * np.sin(p) * 1.414
    EVENTS.append(dict(track=track, smp=smp, t=round(float(t), 4), at=round(float(at), 4), dur=round(SMP[smp].shape[1] / SR, 3), db=db, pan=pan, label=label))

# ---- clicks: the hand's taps are loudest, then cuts and landings, then every word and card
BIG = [(fn(27), 'Tap "Pay $1"'), (fr(640), 'Click search'), (fr(705), 'Click the Pay tile'), (fn(K + 109), 'Tap "Pay $249"'), (fr(1045), 'Tap "Start now"')]
CUT = [(fn(107), '$1.9 trillion lands'), (fn(319), 'Cut: "One platform"'), (fr(163), 'Cut: people'), (fr(307), 'Cut: clock'), (fr(403), 'Cut: picture ring'), (fr(523), 'Cut: dashboard'), (fr(566), 'Search bar opens'), (fr(669), 'Results open'), (fn(K + 1), 'Cut: checkout'), (fn(K + 84), 'Pay button drops in'), (fn(K + 137), 'Paid'), (fn(K + 217), 'Cut: first sale'), (fn(K + 323), 'First ten thousand'), (fn(K + 429), 'First million'), (fr(855), 'Cut: features'), (fr(1005), 'Cut: "Start now"'), (fr(1075), 'Cut: badge'), (fr(1103), 'Stripe logo')]
def head(f): q = lambda a, b: min(1, max(0, (f - a) / (b - a))); return .035 + .22 * (1 - (1 - q(208, 325)) ** 3) + .505 * q(208, 429) ** 1.9 if f < 429 else .76 + .085 * (1 - (1 - q(429, 513)) ** 3)
SALES = [f for f in (next((f for f in np.arange(208, 487, .25) if head(f) >= x), None) for x in (.15, .215, .285, .35, .41, .47, .53, .59, .65, .71, .77, .805)) if f]
WORD = [(fn(f), l) for f, l in ((114, '"on"'), (118, '"Stripe."'), (124, '"In"'), (128, '"one"'), (132, '"year."'), (187, '"195"'), (192, '"countries."'), (240, '"135+"'), (245, '"currencies."'))]
WORD += [(fr(f), l) for f, l in ((45, '"Every"'), (49, '"payment"'), (53, '"you\'ll"'), (57, '"ever"'), (61, '"need"'), (97, 'Picture flash'), (105, 'Stripe Payments'), (223, 'List row 1'), (227, 'List row 2'), (231, 'List row 3'), (235, 'List row 4'), (351, '"on the"'), (355, '"fly"'), (681, 'Result card'), (687, 'Result card'), (861, 'Feature words'), (871, 'Feature words'), (881, 'Feature words'), (909, 'Highlight moves'), (935, 'Highlight moves'), (959, 'Highlight moves'), (1055, 'Card shrinks'), (1111, 'Tagline word'), (1119, 'Tagline word'))]
WORD += [(fn(K + f), 'Checkout part lands') for f in (10, 18, 26, 34, 42)] + [(fn(K + f), 'New sale card') for f in SALES] + [(fn(K + 434), '"million."')]
KEYS = [(fr(f), 'Type "payment link"') for f in (596, 602, 608, 612, 617.5, 623.5)] + [(fn(K + f), 'Type the card details') for f in (53, 58, 63, 68, 73, 78, 90, 96)]
for L, db in ((BIG, 0), (CUT, -2), (WORD, -3.5), (KEYS, -4.5)):
    for i, (t, l) in enumerate(L):
        if any(e['track'] == 'click' and abs(e['at'] - t) < .055 for e in EVENTS): continue      # never two clicks on top of each other
        put('click', t, db, l, pan=0. if db > -3 else (-.2, .2)[i % 2])
# ---- the rest stays small
put('type', fn(107) - 1.07, -15, 'Counter starts running'); put('type', fn(107) - .55, -12, 'Counter races to $1.9T')
put('type', fr(596), -19, 'Type "payment link"', 'letters'); put('type', fn(K + 53), -19, 'Type the card number', 'letters')
for t, db, l in [(fn(187), -9, '"195 countries."'), (fn(240), -9, '"135+ currencies."'), (fn(K + 137), -7, 'Paid!'), (fn(K + 429), -8, 'First million!'), (fr(1103), -10, 'Stripe logo')]: put('chime', t, db, l)
for t, db, l in [(fn(196), -17, 'Payments fly between cities'), (fn(1322), -19, 'Sales start coming in')]: put('chirp', t, db, l)
for k in range(6): put('gear', bt(19 + k / 2), -9 if k % 2 == 0 else -12, 'Clock tick', pan=(-.15, .15)[k % 2])
for t, db, l in [(fn(28), -11, 'The tap explodes'), (fn(107), -8, '$1,900,000,000,000 lands'), (fn(K + 429), -7, '$1,000,000 lands')]: put('hit', t, db, l)

# ---- the music at its own speed (110 BPM). Bars of the film -> bars of the track, counted from its first note
src = load(MUSIC); ZERO, BARS = 1.036, 4 * BEAT / 60; X = int(.012 * SR); mus = np.zeros((2, N)); LEAD = .02
#       light groove; the beat drops at bar 2; quiet again while the checkout builds; second drop on the million; soft ending
PLAN = [(-1, 8, 5), (8, 14, 4), (14, 15, 22), (15, 17, 3)]
for a, b, s in PLAN:
    i0, i1 = int((bt(4 * a) - LEAD) * SR), int((bt(4 * b) - LEAD) * SR) + X; j = int((ZERO + s * BARS - LEAD) * SR); x = src[:, j:j + i1 - i0].copy(); n = x.shape[1]; w = np.ones(n); w[:X] = np.linspace(0, 1, X); w[-X:] *= np.linspace(1, 0, X); x *= w
    if i0 < 0: x = x[:, -i0:]; i0 = 0
    x = x[:, :N - i0]; mus[:, i0:i0 + x.shape[1]] += x
mus *= .072 / np.sqrt((mus ** 2).mean())
for e in EVENTS:                                      # the music steps back for a moment under every click
    if e['track'] == 'click': i = max(0, int((e['at'] - .008) * SR)); m = min(N - i, int(.13 * SR)); mus[:, i:i + m] *= 1 - (.65 if e['db'] == 0 else .5) * np.interp(np.arange(m) / m, [0, .06, .5, 1], [0, 1, 1, 0])
n = int(1.6 * SR); fade = np.linspace(1, 0, n) ** 1.3; mus[:, -n:] *= fade
STEM['music'] = mus; mix = sum(STEM.values()); n = int(.3 * SR); mix[:, -n:] *= np.linspace(1, 0, n)
tmp = os.path.join(CACHE, 'mix.wav'); sf.write(tmp, mix.T, SR, subtype='FLOAT')
def lufs(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(o.rsplit('I:', 1)[1].split()[0])
LOUD = -15; g = LOUD - lufs(tmp)
for _ in range(2):                                    # same loudness and head-room as other online video
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=.84:attack=1:release=40:level=0,aresample={SR}', '-c:a', 'pcm_s16le', OUT], check=True); g += LOUD - lufs(OUT)
print(f'{N / SR:.2f} s, {lufs(OUT):.1f} LUFS, {sum(e["track"] == "click" for e in EVENTS)} clicks, {len(EVENTS)} sounds, gain {g:.1f} dB')
if os.environ.get('MIXER'):
    D = os.environ['MIXER']; os.makedirs(D, exist_ok=True); [sf.write(f'{D}/smp-{k}.wav', x.T, SR) for k, x in SMP.items()]; [sf.write(f'{D}/stem-{k}.wav', x.T, SR, subtype='FLOAT') for k, x in STEM.items()]
    json.dump(dict(gain=g, tracks=TRACKS, events=sorted(EVENTS, key=lambda e: e['t']), dur=N / SR), open(f'{D}/mix.json', 'w'), indent=1)
