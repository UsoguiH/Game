"""visible sky at full detail: the same mapping as arena1.py, 0..45 degrees of elevation, stored as sqrt(radiance / 4)"""
import os, re, sys, numpy as np, cv2, math; from scipy.ndimage import gaussian_filter, map_coordinates
SRC = os.environ.get('OATH_SRC', '/tmp/claude-0/s/703836341892/scratchpad/src/'); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hdr = cv2.imread(SRC + 'h/harties_cliff_view_4k.hdr', -1)[..., ::-1].astype(np.float32); W0 = hdr.shape[1]; H0 = W0 // 2; EL, AZ = math.radians(40), math.radians(38); SKYS = .40; SW, SH = 4096, 512; top = np.pi / 4
el = (np.arange(SH) + .5) / SH * top; az = (np.arange(SW) + .5) / SW * 2 * np.pi; saz = 216.2 / 360 * 2 * np.pi; sel = math.radians(43.4); E, A = np.meshgrid(el, az, indexing='ij'); es = E * sel / EL; es = np.maximum(es, math.radians(5.) + .35 * es); asrc = saz + A + AZ
sm = np.stack([map_coordinates(np.pad(np.minimum(hdr[..., k], 14), ((0, 0), (8, 8)), mode='wrap'), [(np.pi / 2 - es) / np.pi * H0 - .5, np.mod(asrc, 2 * np.pi) / (2 * np.pi) * W0 - .5 + 8], order=1) for k in range(3)], -1)
hill = ss(math.radians(16), math.radians(5), E)[..., None]; ring = sm[(np.abs(el - math.radians(15))).argmin()]; ring = np.stack([gaussian_filter(ring[:, k], 208, mode='wrap') for k in range(3)], -1); sm = sm * (1 - hill) + ring[None] * hill * 1.12
sm *= np.array([1.0, .92, .84]) * SKYS; L = sm @ [.21, .72, .07]; w = np.exp(-E / .16)[..., None]; sm = sm * (1 - .65 * w) + .65 * w * (np.array([1.0, .80, .60]) * L[..., None] * 1.25)
o = np.sqrt(np.clip(sm / 4, 0, 1)); cv2.imwrite(sys.argv[1], (o[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); print(os.path.getsize(sys.argv[1]) // 1024, 'KB', sm.max(), sm.mean((0, 1)))
