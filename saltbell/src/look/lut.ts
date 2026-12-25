import * as THREE from 'three';

/**
 * The grade for The Ribs, as a 32-step 3D table over display values: lifted indigo blacks, coral highlights,
 * a gentle shoulder and slightly restrained saturation. Written as code so it can be tuned with the arena.
 */
export function ribsLut(): THREE.Data3DTexture {
  const n = 32, data = new Uint8Array(n * n * n * 4);
  const mix = (a: number, b: number, t: number) => a + (b - a) * t;
  const step = (x: number, a: number, b: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  let o = 0;
  for (let b = 0; b < n; b++) for (let g = 0; g < n; g++) for (let r = 0; r < n; r++) {
    const c = [r / (n - 1), g / (n - 1), b / (n - 1)];
    const l = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722;
    const shadow = 1 - step(l, 0, 0.42), high = step(l, 0.45, 0.95);
    const lift = [0.115, 0.097, 0.132], cool = [0.95, 0.965, 1.08], warm = [1.035, 1.0, 0.945];
    for (let i = 0; i < 3; i++) {
      let v = mix(l, c[i], 1.16);
      v *= mix(1, cool[i], shadow) * mix(1, warm[i], high);
      v = v + (v * v * (3 - 2 * v) - v) * 0.45;         // A little contrast in the middle...
      v = lift[i] + v * (0.985 - lift[i]);               // ...and none of it spent on black.
      data[o++] = Math.round(Math.min(1, Math.max(0, v)) * 255);
    }
    data[o++] = 255;
  }
  const t = new THREE.Data3DTexture(data, n, n, n);
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping;
  t.needsUpdate = true;
  return t;
}

/** 32-cubed tiling value noise with three octaves, for the drift in the fog. */
export function fogNoise(): THREE.Data3DTexture {
  const n = 32, out = new Float32Array(n * n * n);
  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (const [cells, weight] of [[4, 0.55], [8, 0.3], [16, 0.15]]) {
    const grid = Float32Array.from({ length: cells ** 3 }, rnd);
    const at = (x: number, y: number, z: number) => grid[(x % cells) + (y % cells) * cells + (z % cells) * cells * cells];
    for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const p = [x, y, z].map((v) => (v / n) * cells), i = p.map(Math.floor), f = p.map((v, k) => { const t = v - i[k]; return t * t * (3 - 2 * t); });
      let v = 0;
      for (let k = 0; k < 8; k++) {
        const a = k & 1, b = (k >> 1) & 1, c = k >> 2;
        v += at(i[0] + a, i[1] + b, i[2] + c) * (a ? f[0] : 1 - f[0]) * (b ? f[1] : 1 - f[1]) * (c ? f[2] : 1 - f[2]);
      }
      out[x + y * n + z * n * n] += v * weight;
    }
  }
  const t = new THREE.Data3DTexture(Uint8Array.from(out, (v) => Math.round(v * 255)), n, n, n);
  t.format = THREE.RedFormat;
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

/** Small blue-noise tile by void-and-cluster style relaxation, so ray offsets spread evenly. */
export function blueNoise(n = 32): THREE.DataTexture {
  const count = n * n, energy = new Float32Array(count), rank = new Uint8Array(count), done = new Uint8Array(count);
  const kernel = new Float32Array(count);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const dx = Math.min(x, n - x), dy = Math.min(y, n - y);
    kernel[x + y * n] = Math.exp(-(dx * dx + dy * dy) / 4.2);
  }
  let seed = 5;
  for (let i = 0; i < count; i++) energy[i] = (seed = (seed * 16807) % 2147483647) / 2147483647 * 1e-3;
  for (let k = 0; k < count; k++) {
    let best = -1;
    for (let i = 0; i < count; i++) if (!done[i] && (best < 0 || energy[i] < energy[best])) best = i;
    done[best] = 1;
    rank[best] = Math.floor((k / count) * 256);
    const bx = best % n, by = (best / n) | 0;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) energy[x + y * n] += kernel[((x - bx + n) % n) + ((y - by + n) % n) * n];
  }
  const t = new THREE.DataTexture(rank, n, n, THREE.RedFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}
