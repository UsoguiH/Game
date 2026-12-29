#!/usr/bin/env python3
"""Check a recreation against its reference.   python3 compare.py <study folder> <our frames folder> <out folder> [--map map.json]
Frame n of ours is compared with frame n of the reference; map.json ([[ours, reference], ...]) lines them up when our film was retimed.
Writes side.mp4 (reference left, ours right), scenes.jpg, speed.jpg, and prints how well each scene's movement follows the reference."""
import argparse, json, os, subprocess
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
p = argparse.ArgumentParser(); p.add_argument('study'); p.add_argument('ours'); p.add_argument('out'); p.add_argument('--map'); q = p.parse_args(); os.makedirs(q.out, exist_ok=True)
rep = json.load(open(q.study + '/report.json')); O = sorted(f for f in os.listdir(q.ours) if f.endswith('.jpg')); R = sorted(os.listdir(q.study + '/frames')); n = len(O) if q.map else min(len(O), len(R)); ids = np.arange(1, n + 1)
ref = np.interp(ids, *np.array(json.load(open(q.map)), float).T) if q.map else ids.astype(float); ref = np.clip(ref.round().astype(int), 1, len(R)); w, h = rep['crop'][2:]; hh = round(192 * h / w)
rd = lambda path, s: cv2.resize(cv2.imread(path), s, interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(4) as ex: A = np.stack(list(ex.map(lambda i: rd(f'{q.ours}/{O[i - 1]}', (192, hh)), ids))).astype(np.float32).mean(3); B = np.stack(list(ex.map(lambda i: rd(f'{q.study}/frames/{R[i - 1]}', (192, hh)), ref))).astype(np.float32).mean(3)
da, db = (np.r_[0, np.abs(np.diff(x, axis=0)).mean((1, 2))] for x in (A, B)); sm = lambda v: np.convolve(np.pad(v, 2, 'edge'), np.ones(5) / 5, 'valid'); S = [(s['n'], np.where((ref >= s['first']) & (ref <= s['last']))[0]) for s in rep['scenes']]
print('scene  ours frames   move match  pace  picture difference'); tiles = []
for k, i in S:
    if len(i) < 6: continue
    j = i[2:]; x, y = sm(da[j]), sm(db[j]); r = np.corrcoef(x, y)[0, 1] if x.std() > .02 and y.std() > .02 else float('nan'); pace = x.mean() / max(y.mean(), 1e-3); df = np.abs(A[i] - B[i]).mean(); print(f"{k:4d}  {i[0] + 1:5d}-{i[-1] + 1:<5d}  {r:8.2f}  {pace:6.2f}  {df:8.1f}{'   <- look here' if r < .6 or not .6 < pace < 1.6 else ''}")
    tiles.append(np.hstack([np.vstack([rd(f'{q.study}/frames/{R[ref[m] - 1]}', (300, round(300 * h / w))), rd(f'{q.ours}/{O[m]}', (300, round(300 * h / w)))]) for m in np.linspace(i[1], i[-2], 6).astype(int)]))
cv2.imwrite(q.out + '/scenes.jpg', np.vstack(tiles)); jumps = lambda v: {int(i) + 1 for i in range(2, len(v) - 1) if v[i] > 9 and v[i] > 3 * max(v[i - 1], v[i + 1])}; ja, jb = jumps(da), {int(np.argmax(ref >= c['frame'])) + 1 for c in rep['cuts'][1:] if ref[-1] >= c['frame']}; far = lambda s, t: sorted(i for i in s if all(abs(i - k) > 2 for k in t)); print('cuts only in the reference (our frame numbers):', far(jb, ja)); print('cuts only in ours:', far(ja, jb))
P = np.full((300, 1600, 3), 255, np.uint8); xs = np.linspace(0, 1599, n).astype(int)
for v, c in ((db, (0, 150, 0)), (da, (200, 40, 160))): cv2.polylines(P, [np.stack([xs, (290 - np.clip(sm(v) / 10, 0, 1) * 270).astype(int)], 1).astype(np.int32)], False, c, 1)
cv2.imwrite(q.out + '/speed.jpg', P); W2 = 960 if w >= h else 540; H2 = round(W2 * h / w / 2) * 2
pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W2 * 2}x{H2}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '22', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', q.out + '/side.mp4'], stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for fr in ex.map(lambda m: np.hstack([rd(f'{q.study}/frames/{R[ref[m] - 1]}', (W2, H2)), rd(f'{q.ours}/{O[m]}', (W2, H2))]), range(0, n, 2)): pr.stdin.write(fr.tobytes())
pr.stdin.close(); pr.wait()
