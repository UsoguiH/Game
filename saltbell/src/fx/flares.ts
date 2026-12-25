import * as THREE from 'three';

const KIND = { slash: 0, rays: 1, toll: 2, cold: 3 } as const;
type Kind = keyof typeof KIND;
const LIFE: Record<Kind, number> = { slash: 0.34, rays: 0.42, toll: 0.85, cold: 0.95 };
const right = new THREE.Vector3(), up = new THREE.Vector3(), turn = new THREE.Quaternion(), Z = new THREE.Vector3(0, 0, 1);
/** Ember for the player's glaive, sea light for a parry, pale brass for the toll, deep water for the spell. */
export const FIRE = new THREE.Color(1, 0.36, 0.07), SEA = new THREE.Color(0.40, 0.86, 1), BRASS = new THREE.Color(1, 0.72, 0.34), DEEP = new THREE.Color(0.16, 0.72, 0.86);

interface Flare { mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>; age: number; life: number; roll: number; flat: boolean }

/**
 * The light a blow leaves behind: the streak of a cut, the rays of a parry, the ring of the great blow, the cold of the spell.
 * Flat cards that face the lens, all in one shader, all made at load.
 */
export class Flares {
  reduced = false;
  private readonly pool: Flare[] = [];
  private next = 0;

  constructor(scene: THREE.Scene, private readonly glow = 1) {
    const g = new THREE.PlaneGeometry(1, 1), base = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false, fog: false,
      uniforms: { kind: { value: 0 }, k: { value: 0 }, seed: { value: 0 }, power: { value: 1 }, colour: { value: new THREE.Color() } },
      vertexShader: 'varying vec2 v; void main() { v = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: /* glsl */ `
        varying vec2 v; uniform float kind, k, seed, power; uniform vec3 colour;
        float h(float n) { return fract(sin(n * 127.1 + seed * 31.7) * 43758.5453); }
        float n1(float x) { float i = floor(x), f = fract(x); return mix(h(i), h(i + 1.0), f * f * (3.0 - 2.0 * f)); }
        float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = i.x + i.y * 57.0; return mix(mix(h(a), h(a + 1.0), f.x), mix(h(a + 57.0), h(a + 58.0), f.x), f.y); }
        void main() {
          vec3 c = vec3(0.0); float out_ = 1.0 - k;
          if (kind < 0.5) {
            // A cut: the edge races across, white where it is newest, and burns away into embers from the tail.
            float head = 1.0 - pow(1.0 - min(1.0, k / 0.30), 2.0), x = v.x * 0.5 + 0.5, behind = head - x;
            float bow = v.y - 0.42 * (1.0 - v.x * v.x) + 0.20, thin = 0.30 * pow(max(0.0, 1.0 - v.x * v.x), 0.8) * (1.0 - 0.75 * k);
            float on = smoothstep(0.0, 0.07, behind) * smoothstep(1.35, 0.0, behind + k * 0.9), torn = n2(vec2(x * 15.0, v.y * 5.0 + k * 9.0));
            float core = exp(-abs(bow) / (thin * 0.22 + 0.008)), halo = exp(-abs(bow) / (thin + 0.03)) * (0.35 + 0.9 * torn);
            float ember = smoothstep(0.80, 1.0, n2(vec2(x * 62.0, v.y * 26.0 - k * 14.0))) * exp(-abs(bow) * 3.2);
            float lead = exp(-behind * behind * 90.0) * exp(-abs(bow) * 9.0);
            c = (mix(colour, vec3(1.0, 0.93, 0.82), 0.7) * core * 1.5 + colour * (halo * 0.8 + ember * 3.0) + vec3(1.0, 0.8, 0.6) * lead * 0.8) * on * out_ * 2.6;
          } else if (kind < 1.5) {
            // Steel on steel: a few long uneven rays that shoot out from the point where the blades met.
            float r = length(v), a = atan(v.y, v.x) / 6.28318 * 9.0, i = floor(a), f = abs(fract(a) - 0.5 - (h(i) - 0.5) * 0.5), longest = (0.35 + 0.65 * h(i + 9.0)) * (0.45 + 0.55 * min(1.0, k / 0.25));
            float ray = smoothstep(0.045 / (r + 0.12) * 0.55, 0.0, f * r * 3.0) * smoothstep(longest, longest * 0.25, r) * step(0.28, h(i + 3.0)), star = exp(-r * r * 320.0) * 3.2 + exp(-r * 15.0) * 0.40;
            float ring = exp(-pow((r - 0.10 - 0.55 * sqrt(k)) * 26.0, 2.0)) * 0.7;
            c = (mix(colour, vec3(1.0), 0.30) * ray * 1.1 + mix(colour, vec3(1.0), 0.6) * star + colour * ring * 0.6) * out_ * out_;
          } else if (kind < 2.5) {
            // The great blow rings: a bell mouth of light, struck again and again as it opens.
            float r = length(v), wave = 0.0;
            for (int i = 0; i < 4; i++) { float s = float(i) * 0.11, q = clamp((k - s) / (1.0 - s), 0.0, 1.0), at = 0.96 * (1.0 - pow(1.0 - q, 2.6)); wave += exp(-pow((r - at) * (34.0 - 14.0 * q), 2.0)) * (1.0 - q) * step(s, k) * (1.0 - 0.18 * float(i)); }
            float a = atan(v.y, v.x), shine = pow(n1(a * 7.0 + 40.0), 3.0) * exp(-r * 2.2) * (1.0 - smoothstep(0.75, 1.0, r)), flash = exp(-r * r * (60.0 + 200.0 * k)) * pow(out_, 4.0) * 1.6;
            float veil = (1.0 - smoothstep(0.0, 0.96 * (1.0 - pow(out_, 2.6)) + 0.001, r)) * 0.16 * out_;
            c = colour * (wave * 0.85 + shine * 0.55 * out_ + veil * 0.5) + vec3(1.0, 0.95, 0.86) * flash;
          } else {
            // Cold from the deep: it wells up from below and stands for a moment as a column of splintered light.
            float rise = 1.0 - pow(1.0 - min(1.0, k / 0.28), 3.0), y = v.y * 0.5 + 0.5, wide = 0.10 + 0.34 * pow(1.0 - y, 1.6) + 0.10 * y;
            float splinter = abs(fract(v.x * 4.0 + n1(y * 5.0 + 7.0) * 1.4) - 0.5) * 2.0, col = smoothstep(wide * 1.25, wide * 0.2, abs(v.x + (n1(y * 6.0 - k * 3.0) - 0.5) * 0.14)) * smoothstep(rise + 0.02, rise - 0.10, y);
            float edge = pow(splinter, 7.0), foam = smoothstep(0.62, 0.95, n2(vec2(v.x * 16.0, v.y * 9.0 - k * 12.0))), top = exp(-pow((y - rise) * 16.0, 2.0)) * exp(-abs(v.x) * 4.0);
            float splash = exp(-pow((length(v * vec2(1.0, 3.4) - vec2(0.0, -2.9)) - 1.15 * sqrt(k)) * 9.0, 2.0)) * 0.9;
            c = (colour * col * (0.55 + 1.6 * foam) + vec3(0.80, 0.98, 1.0) * (col * edge * 2.4 + top * 2.6) + colour * splash) * pow(out_, 1.4) * 0.55;
          }
          // No card may show its own edge.
          float edge_ = kind < 0.5 ? smoothstep(1.0, 0.90, abs(v.y)) : smoothstep(1.0, 0.92, max(abs(v.x), abs(v.y)));
          gl_FragColor = vec4(c * power * edge_, 1.0);
        }`,
    });
    for (let i = 0; i < 9; i++) {
      const m = base.clone(), mesh = new THREE.Mesh(g, m);
      mesh.visible = false; mesh.frustumCulled = false; mesh.renderOrder = 8;
      scene.add(mesh);
      this.pool.push({ mesh, age: 9, life: 1, roll: 0, flat: false });
    }
  }

  /** `x`, `y`: direction on the screen, for a cut. */
  add(kind: Kind, at: THREE.Vector3, wide: number, tall: number, colour: THREE.Color, power = 1, x = 1, y = 0): void {
    const f = this.pool[this.next++ % this.pool.length], u = f.mesh.material.uniforms;
    f.age = 0; f.life = LIFE[kind]; f.roll = kind === 'slash' ? Math.atan2(y, x) : 0;
    f.mesh.visible = true;
    f.mesh.position.copy(at);
    f.mesh.scale.set(wide, tall, 1);
    u.kind.value = KIND[kind]; u.k.value = 0; u.seed.value = Math.random() * 10; u.power.value = power * this.glow * (this.reduced && kind !== 'slash' ? 0.3 : 1); u.colour.value.copy(colour);
  }

  reset(): void { for (const f of this.pool) f.mesh.visible = false; }

  update(dt: number, camera: THREE.Camera): void {
    for (const f of this.pool) {
      if (!f.mesh.visible) continue;
      // Drawn at least once from the start, so the brightest moment is never skipped.
      const k = f.age / f.life;
      if (k >= 1) { f.mesh.visible = false; continue; }
      f.mesh.material.uniforms.k.value = k;
      f.mesh.quaternion.copy(camera.quaternion).multiply(turn.setFromAxisAngle(Z, f.roll));
      f.age += dt;
    }
  }

  /** Where a point sits a little nearer the lens, so a card is not cut by the body it is about. */
  static nearer(p: THREE.Vector3, camera: THREE.Camera, by: number): THREE.Vector3 { return p.addScaledVector(right.subVectors(camera.position, p).normalize(), by); }
  /** A direction on the ground plane and up, as it looks on the screen. */
  static onScreen(camera: THREE.Camera, world: THREE.Vector3, out: { x: number; y: number }): void { right.setFromMatrixColumn(camera.matrixWorld, 0); up.setFromMatrixColumn(camera.matrixWorld, 1); out.x = world.dot(right); out.y = world.dot(up); }
}
