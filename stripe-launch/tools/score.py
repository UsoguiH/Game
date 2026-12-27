#!/usr/bin/env python3
"""Soundtrack for the film: a licensed track cut to the picture, plus one small set of recorded UI sounds.
Music: "Tech House vibes" by Alejandro Magana (A. M.), Mixkit Stock Music Free License.
Sounds: the "SaaS SFX Pack" by MahdiEdits (ko-fi.com/s/4cfe36987f), plus one deep hit from Mixkit. Neither is stored in this repository.
Usage: python3 tools/score.py out.wav <folder of the SFX pack> [cache folder]   (needs numpy, soundfile, curl, ffmpeg with rubberband)
Set MIXER=<folder> to also write every sample, stem and clip position for the mixer view."""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
SR, FR = 48000, 1964; N = SR * FR // 60; BAR = 1.768
PACK, GEAR = sys.argv[2], 159.17                 # GEAR: a clean single tick inside the long gears recording
CACHE = sys.argv[3] if len(sys.argv) > 3 else os.path.join(tempfile.gettempdir(), 'stripe-launch-audio'); os.makedirs(CACHE, exist_ok=True)
A, C, K = 318, 742, 1084                          # frames before: the opening, the claims, the checkout
fn = lambda f: (f - 1) / 60                       # film frame -> seconds
fr = lambda f: fn(f + (C if f > 770 else A))      # the same for scenes that keep their own numbering

def fetch(url, name, af='anull'):
    src, wav = os.path.join(CACHE, name + '.mp3'), os.path.join(CACHE, name + '.wav')
    if not os.path.exists(src): subprocess.run(['curl', '-fsS', '-A', 'Mozilla/5.0', '-o', src, url], check=True)
    if not os.path.exists(wav): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af', af, '-ar', str(SR), '-ac', '2', wav], check=True)
    return sf.read(wav)[0].T

# ---- the sounds. Tracks of the mixer: key -> (name, source file, level in dB)
TRACKS = {'music': ('Music', 'Tech House vibes - Alejandro Magana', 0), 'click': ('Click', '5. Click.mp3', 0), 'type': ('Typing & counting', '6..mp3', 0), 'riser': ('Riser whoosh', '1. Riser.mp3', 0),
          'swell': ('Long swell', '4..mp3', 0), 'chirp': ('Digital sparkle', '3..mp3', 0), 'chime': ('Soft chime', '2..mp3', 0), 'bleep': ('Bleep bloop', '8. Bleep Bloop.wav', 0), 'gear': ('Clock gears', '7. Gears.mp3', 0), 'hit': ('Deep hit', 'Cinematic whoosh deep impact - Mixkit', 0)}
def clip(path, a=0, d=None):                      # decode a piece of a file, trim nothing else, 4 ms / 20 ms edges
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(o, 'f4').reshape(-1, 2).T.astype(float).copy(); i, j = int(.004 * SR), int(.02 * SR); x[:, :i] *= np.linspace(0, 1, i); x[:, -j:] *= np.linspace(1, 0, j); return x / np.abs(x).max()
def env(x): return np.sqrt((x[:, :x.shape[1] // 48 * 48].reshape(2, -1, 48) ** 2).mean((0, 2)))
first = lambda x: int(np.argmax(env(x) > env(x).max() * .2)) / 1000
peak = lambda x: int(np.convolve(env(x), np.ones(40) / 40, 'same').argmax()) / 1000
P = lambda n: os.path.join(PACK, n)
fetch('https://assets.mixkit.co/active_storage/sfx/1143/1143-preview.mp3', 'sfx-1143')
SMP = {'click': clip(P('5. Click.mp3')), 'type': clip(P('6..mp3'), .1, .62), 'tick': clip(P('6..mp3'), .605, .075), 'riser': clip(P('1. Riser.mp3')), 'swell': clip(P('4..mp3')), 'chirp': clip(P('3..mp3')), 'chime': clip(P('2..mp3')),
       'bleep': clip(P('8. Bleep Bloop.wav')), 'gear': clip(P('7. Gears.mp3'), GEAR - .03, .17), 'hit': clip(os.path.join(CACHE, 'sfx-1143.wav'), .2, 2.6)}
def cut(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(x.shape[1], 1 / SR) + 1e-9; x = np.fft.irfft(X / np.sqrt(1 + (fc / f) ** 6), x.shape[1]); return x / np.abs(x).max()
SMP['click'] = cut(SMP['click'], 450)             # drop the leftover bass under the click so its snap comes through
def even(x): e = np.convolve(np.abs(x).max(0), np.ones(1200) / 1200, 'same'); x = x / (e + .02) ** .75; return x / np.abs(x).max()
SMP['letters'] = even(SMP['type'])                # the same ticks at one level, for typing
MARK = {k: (peak if k in ('riser', 'swell', 'hit') else first)(x) for k, x in SMP.items()}                       # the moment that lands on the picture
EVENTS, STEM = [], {k: np.zeros((2, N)) for k in TRACKS}
def put(track, at, db, label, smp=None, pan=0.):
    smp = smp or track; x = SMP[smp]; t = at - MARK[smp]; i = int(t * SR); x = x[:, max(0, -i):]; i = max(0, i); x = x[:, :N - i]; g = 10 ** (db / 20); p = (pan + 1) * np.pi / 4
    STEM[track][0, i:i + x.shape[1]] += x[0] * g * np.cos(p) * 1.414; STEM[track][1, i:i + x.shape[1]] += x[1] * g * np.sin(p) * 1.414
    EVENTS.append(dict(track=track, smp=smp, t=round(t, 4), at=round(at, 4), dur=round(SMP[smp].shape[1] / SR, 3), db=db, pan=pan, label=label))

# clicks: one per tap of the hand
CLICKS = [(fn(27), 'Tap "Pay $1"'), (fr(640), 'Click search'), (fr(705), 'Click the Pay tile'), (fn(K + 109), 'Tap "Pay $249"'), (fr(1045), 'Tap "Start now"')]
for t, l in CLICKS: put('click', t, 1, l)
# typing and counting
put('type', fn(107) - .49 - .52, -7, 'Counter starts running'); put('type', fn(107) - .49, -5, 'Counter races to $1.9T')
put('type', fr(596), -5, 'Type "payment link"', 'letters'); put('type', fn(K + 53), -6, 'Type the card number', 'letters'); put('type', fn(K + 80), -9, 'Type date and code', 'letters')
for i, (f, l) in enumerate([(fn(114), '"on"'), (fn(118), '"Stripe."'), (fn(124), '"In"'), (fn(128), '"one"'), (fn(132), '"year."'), (fr(45), '"One"'), (fr(49), '"platform"'), (fr(223), 'List row 1'), (fr(227), 'List row 2'), (fr(231), 'List row 3'), (fr(235), 'List row 4')]): put('type', f, -10, l + ' appears', 'tick', (-.25, .25)[i % 2])
for i, f in enumerate((256, 284, 310, 348, 378, 404)): put('type', fn(K + f), -11, 'New sale card', 'tick', (-.3, .3)[i % 2])
# movement
for t, db, l in [(fn(107), -7, 'Into the $1.9 trillion hit'), (fn(163), -4, 'Fly through the zero'), (fn(319), -5, 'Dive out of the globe'), (fr(223), -12, 'Cut to the list'), (fr(403), -9, 'Cut to the picture ring'), (fr(523), -10, 'Cut to the dashboard'), (fn(1301), -6, 'Purple fills the screen'), (fn(1513), -4, 'Into the first million'), (fr(1005), -7, 'Cut to "Start now"')]: put('riser', t, db, l)
for t, db, l in [(fn(232), -11, 'Globe turns'), (fn(K + 26), -11, 'Checkout builds itself'), (fr(1085), -11, 'Logo comes together')]: put('swell', t, db, l)
for t, db, l in [(fn(192), -9, 'Payments fly between cities'), (fr(411), -13, 'Pictures circle around'), (fn(1322), -10, 'Sales start coming in'), (fr(862), -13, 'Feature words light up')]: put('chirp', t, db, l)
for t, db, l in [(fn(187), -2, '"195 countries."'), (fn(240), -2, '"135+ currencies."'), (fr(163), -5, 'Cut to the people'), (fr(566), -3, 'Search bar opens'), (fn(1168), -3, 'Pay button drops in'), (fn(1407), -3, 'First ten thousand'), (fr(1103), -2, 'Stripe logo')]: put('chime', t, db, l)
put('bleep', fr(652), -11, 'Results found'); put('bleep', fn(K + 137), -6, 'Paid!'); put('bleep', fn(1519), -9, 'First million!')
for k in range(7): put('gear', fr(309) + k * BAR / 8, -4 if k % 2 == 0 else -7, 'Clock tick', pan=(-.15, .15)[k % 2])
for t, db, l in [(fn(29), -6, 'The tap explodes'), (fn(107), -4, '$1,900,000,000,000 lands'), (fn(1513), -3, '$1,000,000 lands')]: put('hit', t, db, l)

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

for t, _ in CLICKS: i = int((t - .01) * SR); m = int(.18 * SR); mus[:, i:i + m] *= 1 - .6 * np.interp(np.arange(m) / m, [0, .06, .55, 1], [0, 1, 1, 0])    # the music makes room for each click
STEM['music'] = mus * .62; mix = sum(STEM.values()); n = int(.35 * SR); mix[:, -n:] *= np.linspace(1, 0, n) ** 1.5
tmp = os.path.join(CACHE, 'mix.wav'); sf.write(tmp, mix.T, SR, subtype='FLOAT')
def lufs(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(o.rsplit('I:', 1)[1].split()[0])
g = -14 - lufs(tmp)
for _ in range(2):                                # same loudness and head-room as other online video
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=.82:attack=4:release=60:level=0,aresample={SR}', '-c:a', 'pcm_s16le', sys.argv[1]], check=True); g += -14 - lufs(sys.argv[1])
print(f'track phase {PH * 1000:.0f} ms, {lufs(sys.argv[1]):.1f} LUFS')
if os.environ.get('MIXER'):
    D = os.environ['MIXER']; os.makedirs(D, exist_ok=True); [sf.write(f'{D}/smp-{k}.wav', x.T, SR) for k, x in SMP.items()]; [sf.write(f'{D}/stem-{k}.wav', x.T, SR, subtype='FLOAT') for k, x in STEM.items()]
    json.dump(dict(gain=g, tracks=TRACKS, events=sorted(EVENTS, key=lambda e: e['t']), dur=N / SR), open(f'{D}/mix.json', 'w'), indent=1)
