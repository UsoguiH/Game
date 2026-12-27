// Fits the scenes to the beat of the music. The scenes keep their own frame numbers; each pair says which beat a
// moment lands on. Between pairs the clock runs smoothly, never far from normal speed. tools/score.py reads this file.
export const FIRST = 28, BEAT = 32.714;           // frame of beat 0 (the first tap) and frames per beat: 110 BPM at 60 fps
export const PAIRS = [[-0.8253, 1], [0, 28], [2.5, 107], [6.5, 240], [9, 319], [14, 481], [16, 541], [19, 625], [22, 721], [26, 841], [30, 958], [32, 1023], [34, 1085], [37, 1193], [38, 1221], [41, 1301], [48, 1513], [51, 1597], [56, 1747], [57.5, 1787], [58.5, 1817], [63, 1964]];
const X = PAIRS.map(p => FIRST + p[0] * BEAT), Y = PAIRS.map(p => p[1]), n = X.length, h = X.slice(1).map((x, i) => x - X[i]), d = h.map((v, i) => (Y[i + 1] - Y[i]) / v);
const m = X.map((_, i) => { if (!i) return d[0]; if (i === n - 1) return d[n - 2]; const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; return (a + b) / (a / d[i - 1] + b / d[i]); });
export const FRAMES = Math.round(X[n - 1]);
export function warp(x) { let i = 0; while (i < n - 2 && x >= X[i + 1]) i++; const s = Math.min(1, Math.max(0, (x - X[i]) / h[i])), u = 1 - s; return u * u * (1 + 2 * s) * Y[i] + u * u * s * h[i] * m[i] + s * s * (3 - 2 * s) * Y[i + 1] - s * s * u * h[i] * m[i + 1]; }
