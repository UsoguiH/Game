import * as THREE from 'three';

/** What comes off each helmet and out of each suit of plate: sparks from the player's visor, cold vapour and running seawater from the Netwarden. */
const EMBERS = 34, VAPOUR = 26, DROPS = 44, COUNT = EMBERS + VAPOUR + DROPS;
type Kind = 0 | 1 | 2;
interface Mote { kind: Kind; at: THREE.Vector3; v: THREE.Vector3; age: number; life: number; size: number }
const GUST = new THREE.Vector3(-0.62, 0, -0.80);

export class Aura {
  readonly points: THREE.Points;
  private readonly motes: Mote[] = [];
  private readonly pos = new Float32Array(COUNT * 3);
  private readonly info = new Float32Array(COUNT * 4);
  private readonly before = [new THREE.Vector3(), new THREE.Vector3()];
  private seed = 11;

  constructor(embers: THREE.IUniform[], sun: THREE.IUniform) {
    for (let i = 0; i < COUNT; i++) this.motes.push({ kind: i < EMBERS ? 0 : i < EMBERS + VAPOUR ? 1 : 2, at: new THREE.Vector3(0, -9, 0), v: new THREE.Vector3(), age: 1, life: 1, size: 0 });
    // Spread the first births out, or they would all come at once.
    for (const m of this.motes) { m.life = 0.4 + this.rnd(); m.age = this.rnd() * m.life; }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('info', new THREE.BufferAttribute(this.info, 4).setUsage(THREE.DynamicDrawUsage));
    const m = new THREE.ShaderMaterial({
      uniforms: { warm: embers[0], cold: embers[1], sunColor: sun, height: { value: 1080 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: /* glsl */ `
        attribute vec4 info; uniform float height; varying vec4 vI;
        void main() { vI = info; vec4 v = viewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * v;
          float size = info.y * projectionMatrix[1][1] * height * 0.5 / max(0.3, -v.z); vI.w = min(1.0, size / 1.5); gl_PointSize = max(size, 1.5); }`,
      fragmentShader: /* glsl */ `
        uniform vec3 warm, cold, sunColor; varying vec4 vI;
        void main() {
          vec2 p = gl_PointCoord - 0.5; float d = length(p), a = vI.z * vI.w; vec3 c;
          if (vI.x < 0.5) c = warm * 5.0 * smoothstep(0.5, 0.05, d) * a;
          else if (vI.x < 1.5) { float s = max(0.0, 1.0 - d * 2.0); c = cold * 0.05 * s * s * a; }
          else c = (sunColor * 0.09 + vec3(0.07, 0.09, 0.10)) * smoothstep(0.07, 0.015, abs(p.x)) * smoothstep(0.5, 0.2, abs(p.y)) * a;
          gl_FragColor = vec4(c, 1.0);
        }`,
    });
    this.points = new THREE.Points(g, m);
    this.points.frustumCulled = false;
    this.points.renderOrder = 7;
    this.points.onBeforeRender = (gl) => { m.uniforms.height.value = gl.getRenderTarget()?.height ?? 1080; };
  }

  private rnd(): number { return (this.seed = (this.seed * 16807) % 2147483647) / 2147483647; }

  /** `faces`: the two helmets; `heat`: how hard each is burning, 0 to 2; `joints`: where water leaves the Netwarden. */
  update(dt: number, faces: readonly THREE.Vector3[], heat: readonly number[], joints: readonly THREE.Vector3[], on: readonly boolean[], time: number): void {
    if (dt <= 0) return;
    const r = () => this.rnd() - 0.5, step = Math.min(dt, 0.05);
    this.motes.forEach((m, i) => {
      const who = m.kind ? 1 : 0;
      m.age += step;
      if (m.age >= m.life || (m.kind === 2 && m.at.y < 0.02)) {
        m.age = 0;
        if (m.kind === 2) {
          m.at.copy(joints[Math.floor(this.rnd() * joints.length)]); m.at.x += r() * 0.10; m.at.z += r() * 0.10; m.at.y += r() * 0.06;
          m.v.set(r() * 0.2, -this.rnd() * 0.3, r() * 0.2); m.life = 0.9; m.size = 0.016 + this.rnd() * 0.022;
        } else {
          // Born along the path the helmet took this frame, so a fast head leaves a streak and not a row of dots.
          m.at.lerpVectors(this.before[who], faces[who], this.rnd());
          m.at.x += r() * 0.14; m.at.y += r() * (m.kind ? 0.22 : 0.04); m.at.z += r() * 0.14;
          if (m.kind) { m.v.set(r() * 0.10, -0.10 - this.rnd() * 0.12, r() * 0.10); m.life = 1.1 + this.rnd() * 1.2; m.size = 0.16 + this.rnd() * 0.20; }
          else { m.v.set(r() * 0.35, 0.22 + this.rnd() * 0.5, r() * 0.35); m.life = 0.35 + this.rnd() * 0.9; m.size = 0.0045 + this.rnd() * 0.0065; }
        }
      }
      const k = m.age / m.life;
      if (m.kind === 2) m.v.y -= 9.8 * step;
      else {
        m.v.addScaledVector(GUST, step * (m.kind ? 0.25 : 0.9));
        if (!m.kind) { m.v.x += Math.sin(time * 9 + i * 2.1) * step * 2.2; m.v.z += Math.cos(time * 8 + i * 1.3) * step * 2.2; }
      }
      m.at.addScaledVector(m.v, step);
      m.at.toArray(this.pos, i * 3);
      const fade = m.kind === 2 ? 0.8 : m.kind ? Math.sin(Math.PI * Math.sqrt(k)) : (1 - k) * (0.6 + 0.4 * Math.sin(time * 30 + i * 5));
      this.info[i * 4] = m.kind; this.info[i * 4 + 1] = m.size * (m.kind === 1 ? 0.6 + k : 1); this.info[i * 4 + 2] = on[who] ? fade * (m.kind === 2 ? 1 : 0.35 + 0.65 * heat[who]) : 0;
    });
    this.before.forEach((b, i) => b.copy(faces[i]));
    this.points.geometry.attributes.position.needsUpdate = true;
    this.points.geometry.attributes.info.needsUpdate = true;
  }

  reset(faces: readonly THREE.Vector3[]): void { this.before.forEach((b, i) => b.copy(faces[i])); for (const m of this.motes) if (m.kind < 2) m.age = m.life * this.rnd(); }
}
