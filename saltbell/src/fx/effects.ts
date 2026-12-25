import * as THREE from 'three';

const SPARKS = 512, DUST = 256;
const tmp = new THREE.Object3D(), col = new THREE.Color(), v = new THREE.Vector3();
const rand = (a: number, b: number) => a + Math.random() * (b - a);

/** Everything here is allocated once. Nothing is created during a fight. */
export class Effects {
  readonly light = new THREE.PointLight(0xffa860, 0, 14, 1.6);
  reducedFlash = false;
  /** Sparks are drawn finer through the long lens, or they would hide the fighters. */
  fine = 1;
  private readonly sparks: THREE.InstancedMesh;
  private readonly dust: THREE.InstancedMesh;
  private readonly s = new Float32Array(SPARKS * 8); // position, velocity, age, life
  private readonly d = new Float32Array(DUST * 9); // position, velocity, age, life, size
  private nextS = 0;
  private nextD = 0;
  private flash = 0;
  private flashAge = 9;
  private readonly wave: THREE.Mesh<THREE.RingGeometry, THREE.MeshBasicMaterial>;
  private waveAge = 9;
  private readonly plates: { mesh: THREE.Mesh | null; v: THREE.Vector3; spin: THREE.Vector3 }[] = [];

  constructor(private readonly scene: THREE.Scene, private readonly glow = 1) {
    this.sparks = new THREE.InstancedMesh(
      new THREE.BoxGeometry(0.009, 0.009, 1),
      new THREE.MeshBasicMaterial({ toneMapped: false, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }), SPARKS);
    this.dust = new THREE.InstancedMesh(
      new THREE.IcosahedronGeometry(1, 0),
      new THREE.MeshStandardMaterial({ color: 0xe9ded8, roughness: 1, flatShading: true }), DUST);
    for (const m of [this.sparks, this.dust]) {
      m.frustumCulled = false;
      tmp.scale.setScalar(0);
      tmp.updateMatrix();
      for (let i = 0; i < m.count; i++) m.setMatrixAt(i, tmp.matrix);
      m.setColorAt(0, col.set(0xffffff));
      scene.add(m);
    }
    this.s.fill(9); this.d.fill(9);
    this.wave = new THREE.Mesh(
      new THREE.RingGeometry(0.93, 1, 96).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: 0xffd9a8, transparent: true, opacity: 0, depthWrite: false, fog: false }));
    this.wave.position.y = 0.03;
    scene.add(this.wave, this.light);
  }

  spark(at: THREE.Vector3, count: number, dx: number, dy: number, dz: number, speed: number): void {
    for (let n = 0; n < count; n++) {
      const i = (this.nextS++ % SPARKS) * 8, s = this.s;
      s[i] = at.x; s[i + 1] = at.y; s[i + 2] = at.z;
      const k = speed * rand(0.25, 1);
      s[i + 3] = (dx + rand(-0.8, 0.8)) * k; s[i + 4] = (dy + rand(-0.35, 1)) * k; s[i + 5] = (dz + rand(-0.8, 0.8)) * k;
      s[i + 6] = 0; s[i + 7] = rand(0.3, 1.1);
    }
  }

  /** Salt kicked up by feet, blades and falls. */
  salt(at: THREE.Vector3, count: number, speed: number, size = 0.02): void {
    for (let n = 0; n < count; n++) {
      const i = (this.nextD++ % DUST) * 9, d = this.d, a = Math.random() * 7;
      d[i] = at.x + rand(-0.06, 0.06); d[i + 1] = Math.max(0.02, at.y); d[i + 2] = at.z + rand(-0.06, 0.06);
      const k = speed * rand(0.3, 1);
      d[i + 3] = Math.cos(a) * k; d[i + 4] = rand(0.5, 1.5) * k; d[i + 5] = Math.sin(a) * k;
      d[i + 6] = 0; d[i + 7] = rand(0.35, 0.8); d[i + 8] = size * rand(0.4, 1.2);
    }
  }

  burst(at: THREE.Vector3, power: number): void {
    this.light.position.copy(at);
    this.flash = power * (this.reducedFlash ? 0.2 : 1);
    this.flashAge = 0;
  }

  shockwave(x: number, z: number): void {
    this.wave.position.set(x, 0.03, z);
    this.waveAge = 0;
  }

  /** Throws a torn plate. The mesh is a copy made at load. */
  addPlate(mesh: THREE.Mesh): number {
    const copy = new THREE.Mesh(mesh.geometry, mesh.material);
    copy.visible = false;
    copy.castShadow = true;
    this.scene.add(copy);
    return this.plates.push({ mesh: copy, v: new THREE.Vector3(), spin: new THREE.Vector3() }) - 1;
  }

  throwPlate(i: number, from: THREE.Mesh, toward: THREE.Vector3): void {
    const p = this.plates[i];
    from.updateWorldMatrix(true, false);
    from.matrixWorld.decompose(p.mesh!.position, p.mesh!.quaternion, p.mesh!.scale);
    p.mesh!.visible = true;
    p.v.subVectors(toward, p.mesh!.position).setY(0).normalize().multiplyScalar(3.2);
    p.v.x -= 1.5;
    p.v.y = 2.4;
    p.spin.set(rand(-9, 9), rand(-9, 9), rand(-9, 9));
  }

  reset(): void {
    for (const p of this.plates) p.mesh!.visible = false;
  }

  update(dt: number): void {
    // Flash: at its peak on the first frame, gone in 0.9 s.
    this.flashAge += dt;
    const f = Math.max(0, 1 - this.flashAge / 0.9);
    this.light.intensity = (this.flash * f * f * f) / this.glow;

    const s = this.s;
    for (let n = 0; n < SPARKS; n++) {
      const i = n * 8;
      if (s[i + 6] >= s[i + 7]) {
        if (s[i + 7] !== 0) { tmp.scale.setScalar(0); tmp.updateMatrix(); this.sparks.setMatrixAt(n, tmp.matrix); s[i + 7] = 0; }
        continue;
      }
      s[i + 6] += dt;
      s[i + 4] -= 9.8 * dt;
      const drag = Math.exp(-1.6 * dt);
      s[i + 3] *= drag; s[i + 5] *= drag;
      s[i] += s[i + 3] * dt; s[i + 1] += s[i + 4] * dt; s[i + 2] += s[i + 5] * dt;
      if (s[i + 1] < 0.02 && s[i + 4] < 0) { s[i + 1] = 0.02; s[i + 4] *= -0.35; s[i + 3] *= 0.6; s[i + 5] *= 0.6; }
      v.set(s[i + 3], s[i + 4], s[i + 5]);
      const sp = v.length();
      const left = 1 - s[i + 6] / s[i + 7];
      tmp.position.set(s[i], s[i + 1], s[i + 2]);
      tmp.lookAt(v.add(tmp.position));
      tmp.scale.set((0.5 + left) * this.fine, (0.5 + left) * this.fine, (0.012 + sp * 0.026) * this.fine);
      tmp.updateMatrix();
      this.sparks.setMatrixAt(n, tmp.matrix);
      // White to orange to dark.
      this.sparks.setColorAt(n, col.setRGB((4 * left + 0.1) * this.glow, 2.6 * left * left * this.glow, 1.8 * left ** 5 * this.glow));
    }
    this.sparks.instanceMatrix.needsUpdate = true;
    this.sparks.instanceColor!.needsUpdate = true;

    const d = this.d;
    for (let n = 0; n < DUST; n++) {
      const i = n * 9;
      if (d[i + 6] >= d[i + 7]) {
        if (d[i + 7] !== 0) { tmp.scale.setScalar(0); tmp.updateMatrix(); this.dust.setMatrixAt(n, tmp.matrix); d[i + 7] = 0; }
        continue;
      }
      d[i + 6] += dt;
      d[i + 4] -= 6 * dt;
      d[i] += d[i + 3] * dt; d[i + 1] = Math.max(0.01, d[i + 1] + d[i + 4] * dt); d[i + 2] += d[i + 5] * dt;
      tmp.position.set(d[i], d[i + 1], d[i + 2]);
      tmp.rotation.set(n, n * 2, 0);
      tmp.scale.setScalar(d[i + 8] * (1 - (d[i + 6] / d[i + 7]) ** 2));
      tmp.updateMatrix();
      this.dust.setMatrixAt(n, tmp.matrix);
    }
    this.dust.instanceMatrix.needsUpdate = true;

    this.waveAge += dt;
    const w = Math.min(1, this.waveAge / 0.8);
    this.wave.visible = w < 1;
    this.wave.scale.setScalar(0.4 + (1 - (1 - w) ** 2) * 7);
    this.wave.material.opacity = (1 - w) * 0.8;

    for (const p of this.plates) {
      const m = p.mesh!;
      if (!m.visible || m.position.y <= 0.04) continue;
      p.v.y -= 9.8 * dt;
      m.position.addScaledVector(p.v, dt);
      m.rotation.x += p.spin.x * dt; m.rotation.y += p.spin.y * dt; m.rotation.z += p.spin.z * dt;
      if (m.position.y <= 0.04) { m.position.y = 0.04; m.rotation.set(0.06, m.rotation.y, 0.05); this.salt(m.position, 10, 1.4); }
    }
  }
}

const POINTS = 24;

/** Thin ribbon through recent blade positions. Visible for 90 ms only. */
export class Trail {
  readonly mesh: THREE.Mesh;
  private readonly pos = new Float32Array(POINTS * 6);
  private readonly alpha = new Float32Array(POINTS * 2);
  private readonly hist = Array.from({ length: POINTS }, () => ({ a: new THREE.Vector3(), b: new THREE.Vector3(), t: -9, on: false }));
  private head = 0;

  constructor(colour: number, private readonly strength = 0.7) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('alpha', new THREE.BufferAttribute(this.alpha, 1).setUsage(THREE.DynamicDrawUsage));
    const index: number[] = [];
    for (let i = 0; i < POINTS - 1; i++) index.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    g.setIndex(index);
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide,
      uniforms: { c: { value: new THREE.Color(colour) } },
      vertexShader: 'attribute float alpha; varying float a; void main(){ a = alpha; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying float a; uniform vec3 c; void main(){ gl_FragColor = vec4(c, a); \n#include <colorspace_fragment>\n }',
    }));
    this.mesh.frustumCulled = false;
  }

  update(tip: THREE.Vector3, mid: THREE.Vector3, on: boolean, time: number): void {
    this.head = (this.head + 1) % POINTS;
    const h = this.hist[this.head];
    h.a.copy(tip); h.b.copy(mid); h.t = time; h.on = on;
    for (let i = 0; i < POINTS; i++) {
      const p = this.hist[(this.head - i + POINTS) % POINTS];
      const life = p.on ? Math.max(0, 1 - (time - p.t) / 0.09) : 0;
      p.a.toArray(this.pos, i * 6);
      p.b.toArray(this.pos, i * 6 + 3);
      this.alpha[i * 2] = life * this.strength;
      this.alpha[i * 2 + 1] = 0;
    }
    const g = this.mesh.geometry;
    g.attributes.position.needsUpdate = true;
    g.attributes.alpha.needsUpdate = true;
  }
}
