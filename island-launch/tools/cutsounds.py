#!/usr/bin/env python3
"""Cut the clicks and effects of the reference recording out of its separated effects stem.
python3 tools/cutsounds.py fx.wav dialog.wav sounds-video     (the two stems come from TIGER-DnR; times are seconds of the recording)
Nothing is generated: each file is a piece of the recording, with the voice and the music taken out."""
import os, sys, json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly, stft, istft
from scipy.ndimage import median_filter
fx, SR = sf.read(sys.argv[1]); di = sf.read(sys.argv[2])[0]; out = sys.argv[3]; os.makedirs(out + '/ready', exist_ok=True)
hp = lambda x, f: sosfiltfilt(butter(3, f, 'high', fs=SR, output='sos'), x)
F, B = hp(fx, 170), hp(fx + di, 170)
def rms(x, n=132): return np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same')).max()
def save(name, x): sf.write(f'{out}/ready/{name}.wav', np.repeat(resample_poly(x, 160, 147)[:, None], 2, 1), 48000, subtype='FLOAT')
def fade(x, a, b):
    a, b = int(a * SR), int(b * SR); x = x.copy(); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2; return x
# clicks: time, length after the peak (ms), stem. B = effects + voice stem, only where nobody is speaking
CL = [(4.270, 40, B), (49.496, 70, B), (15.441, 60, F), (15.780, 45, F), (15.878, 40, F), (15.944, 45, F), (16.016, 45, F), (16.147, 60, F), (16.237, 45, F), (16.327, 60, F), (16.435, 60, F), (16.614, 60, F),
      (19.699, 60, F), (19.977, 70, F), (20.102, 70, F), (20.990, 50, F), (21.493, 48, F), (21.753, 50, F), (21.838, 60, F), (21.928, 40, F), (39.426, 45, F),
      (17.059, 24, F), (17.137, 22, F), (17.267, 24, F), (17.331, 22, F), (17.638, 22, F), (17.804, 24, F)]
info = {}
for t, ms, S in CL:
    k = int(t * SR); w = S[k - 260:k + 440]; pk = k - 260 + int(abs(w).argmax()); a, b = pk - int(.009 * SR), pk + int(ms / 1000 * SR); x = S[a:b]
    low = 900 if 17 < t < 18 else 600 if t in (15.780, 15.878, 15.944, 16.016, 16.237, 16.327, 16.435) else 0   # a held note of their music sits under these
    if low: x = hp(S, low)[a:b]
    x = fade(x, .005, min(.025, ms / 2500)); g = min(.16 / rms(hp(x, 1000)), .4 / rms(x));   # equally loud on a phone speaker
    n = f'c{round(t * 1000):05d}'; save(n, x * g); info[n] = dict(t=round(pk / SR, 4), gain=round(20 * np.log10(g), 1))
def calm(x, lo=0):
    """Take their drum hits out of a swell: cap each frequency at 1.25 x its own running middle value."""
    f, t, Z = stft(x, SR, nperseg=1024, noverlap=768); m = abs(Z); c = 1.25 * median_filter(m, (1, 41)); g = np.where(f[:, None] >= lo, np.minimum(1, c / (m + 1e-9)), 1); return istft(Z * g, SR, nperseg=1024, noverlap=768)[1][:len(x)]
# effects: name, from, to, high-pass, drum hits out above (Hz, None = leave)
for n, a, b, h, c, fi, fo in [('logo', 3.27, 4.32, 170, None, .02, .12), ('swell-1', 10.55, 11.74, 170, 0, .3, .1), ('count-1', 17.03, 18.012, 170, None, .004, .02), ('open', 24.205, 24.56, 170, None, .004, .08),
                              ('air', 24.5, 27.58, 250, 0, .2, .25), ('ready', 28.18, 29.10, 700, None, .02, .06), ('burst', 29.06, 29.42, 170, None, .01, .12), ('swell-2', 34.55, 35.75, 170, 0, .1, .15), ('count-2', 42.72, 44.60, 170, 1200, .15, .02), ('tail', 44.56, 46.42, 500, None, .015, .4)]:
    i, j = int(a * SR), int(b * SR); x = hp(fx, h)[max(0, i - SR // 2):j + SR // 2]
    if c is not None: x = calm(x, c)
    x = fade(x[SR // 2:SR // 2 + j - i], fi, fo); save(n, x); info[n] = dict(t=a, rms=round(10 * np.log10((x ** 2).mean() + 1e-12), 1), peak=round(float(abs(x).max()), 3), voice=round(10 * np.log10((di[i:j] ** 2).mean() + 1e-12), 1))
json.dump(info, open(out + '/cuts.json', 'w'), indent=1)
for k, v in info.items(): print(k, v)
