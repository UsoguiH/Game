#!/usr/bin/env python3
"""python3 tools/check.py <frames folder> <mix folder> <score.wav>   Finds visual glitches and clicks that would not be heard."""
import json, os, sys
import cv2, numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor; from scipy.signal import butter, sosfiltfilt
D, M, W = sys.argv[1:4]; F = sorted(f for f in os.listdir(D) if f.endswith('.jpg'))
with ThreadPoolExecutor(4) as ex: A = list(ex.map(lambda f: cv2.resize(cv2.imread(f'{D}/{f}', cv2.IMREAD_REDUCED_GRAYSCALE_4), (192, 108), interpolation=cv2.INTER_AREA).astype(np.float32), F))
n = len(A); d = [0.] + [float(np.abs(A[i] - A[i - 1]).mean()) for i in range(1, n)]; num = lambda i: int(F[i][:-4])
print('jumps (each should be a cut you planned):', [num(i) for i in range(2, n - 1) if d[i] > 4 and d[i] > 2.5 * max(d[i - 1], d[i + 1])])
print('single odd frames (should be none):', [num(i) for i in range(2, n - 1) if d[i] > 6 and d[i + 1] > 6 and np.abs(A[i + 1] - A[i - 1]).mean() < .35 * min(d[i], d[i + 1])])
print('blank frames:', [num(i) for i in range(n) if A[i].std() < 1]); still = 0; runs = []
for i in range(1, n + 1):
    if i < n and d[i] < .015: still += 1
    else:
        if still > 45: runs.append((num(i - still), num(i - 1)))
        still = 0
print('nothing moves (longer than 0.75 s):', runs)
m = json.load(open(M + '/mix.json')); SR = 48000; rd = lambda k: sf.read(f'{M}/stem-{k}.wav')[0].mean(1); E = [e for e in m['events'] if e['track'] == 'click']
ph = butter(4, (600, 9000), 'band', fs=SR, output='sos'); c, u = sosfiltfilt(ph, rd('click')), sosfiltfilt(ph, rd('music')) if 'music' in m['tracks'] else None
if u is not None:
    lv = lambda x, t: 20 * np.log10(np.sqrt((x[int(t * SR):int((t + .06) * SR)] ** 2).mean()) + 1e-9); r = sorted((round(float(lv(c, e['at']) - lv(u, e['at'])), 1), round(e['at'], 2), e['label']) for e in E if e['at'] + .06 < m['dur'])
    print(f'clicks: {len(E)}; above the music on a phone speaker: median {np.median([x[0] for x in r]):.0f} dB (approved film: 18), weakest', r[:3])
at = sorted(e['at'] for e in E); print('longest stretches without a click:', sorted(((round(b - a, 1), round(a, 1)) for a, b in zip([0] + at, at + [m['dur']])), reverse=True)[:4]); print('peak', round(float(np.abs(sf.read(W)[0]).max()), 2))
