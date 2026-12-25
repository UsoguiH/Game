import * as THREE from 'three';

/** Direction toward the sun: behind the enemy, 11 degrees up. Everything is lit from here. */
export const SUN = new THREE.Vector3(-0.42, Math.tan(11 * THREE.MathUtils.DEG2RAD), -0.91).normalize();
const HAZE = 0xb9756a;

/** Grey-box circle with three depth layers. Stage 2 replaces it with a projected Blender arena. */
export function buildArena(scene: THREE.Scene): { sun: THREE.DirectionalLight } {
  scene.fog = new THREE.FogExp2(HAZE, 0.034);

  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(180, 32, 16),
    new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: { sun: { value: SUN } },
      vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `
        varying vec3 d; uniform vec3 sun;
        void main() {
          vec3 v = normalize(d);
          float h = clamp(v.y, 0.0, 1.0);
          vec3 haze = vec3(0.485, 0.178, 0.144), high = vec3(0.075, 0.062, 0.16);
          vec3 c = mix(haze, high, smoothstep(0.0, 0.55, h));
          float g = max(dot(v, sun), 0.0);
          c += vec3(1.0, 0.45, 0.22) * (pow(g, 6.0) * 0.3 + pow(g, 90.0) * 0.8 + pow(g, 1800.0) * 6.0);
          gl_FragColor = vec4(c, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    }),
  );
  scene.add(sky);

  const ground = new THREE.Mesh(
    new THREE.CircleGeometry(90, 64).rotateX(-Math.PI / 2),
    new THREE.MeshStandardMaterial({ color: 0xa79c98, roughness: 0.92, map: saltTexture() }),
  );
  ground.receiveShadow = true;
  scene.add(ground);

  const line = new THREE.MeshBasicMaterial({ color: 0x4a3c50, transparent: true, opacity: 0.4, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 });
  for (const [r, w] of [[6, 0.05], [2, 0.02]]) {
    const ring = new THREE.Mesh(new THREE.RingGeometry(r - w, r + w, 96).rotateX(-Math.PI / 2), line);
    ring.position.y = 0.004;
    scene.add(ring);
  }

  // Hull ribs: the landmark silhouette. Grey-box curves, one draw call.
  const grey = new THREE.MeshStandardMaterial({ color: 0x5f565c, roughness: 0.95 });
  const ribs = new THREE.InstancedMesh(ribGeometry(), grey, 22);
  const m = new THREE.Object3D();
  for (let i = 0; i < 22; i++) {
    const side = i % 2 ? 1 : -1, row = Math.floor(i / 2);
    m.position.set(side * (9 + Math.sin(row * 1.7) * 0.5), -0.3, 3 - row * 4.6);
    m.rotation.set(Math.sin(row * 2.3) * 0.05, side < 0 ? Math.PI : 0, 0);
    m.scale.setScalar(1 + Math.sin(row * 3.1 + side) * 0.13);
    m.updateMatrix();
    ribs.setMatrixAt(i, m.matrix);
  }
  scene.add(ribs);

  // Foreground and scattered debris, clear of the fighting circle.
  const debris = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), grey, 26);
  for (let i = 0; i < 26; i++) {
    const a = i * 2.399, r = 7.4 + (i % 7) * 1.5;
    m.position.set(Math.cos(a) * r, 0.05, Math.sin(a) * r);
    m.rotation.set(Math.sin(i * 5) * 0.4, i * 1.3, Math.cos(i * 3) * 0.3);
    m.scale.set(0.2 + (i % 3) * 0.25, 0.12 + (i % 4) * 0.12, 0.9 + (i % 5) * 0.4);
    // Keep the camera's side open.
    if (m.position.z > 1 && m.position.x > -4) m.position.x -= 12;
    m.updateMatrix();
    debris.setMatrixAt(i, m.matrix);
  }
  debris.castShadow = debris.receiveShadow = true;
  scene.add(debris);

  const sun = new THREE.DirectionalLight(0xffb48a, 7.5);
  sun.position.copy(SUN).multiplyScalar(24);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const c = sun.shadow.camera;
  c.left = -6.5; c.right = 6.5; c.top = 4.2; c.bottom = -2.2; c.near = 8; c.far = 40;
  sun.shadow.bias = -0.0006;
  sun.shadow.normalBias = 0.02;
  sun.shadow.radius = 2.5;
  scene.add(sun);
  scene.add(new THREE.HemisphereLight(0x8e7fb8, 0x7a5a58, 1.9));
  return { sun };
}

function ribGeometry(): THREE.BufferGeometry {
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-3.4, 0, 0), new THREE.Vector3(-0.6, 1.2, 0), new THREE.Vector3(0.7, 3.8, 0),
    new THREE.Vector3(0.3, 6.6, 0), new THREE.Vector3(-1.2, 8.8, 0),
  ]);
  const g = new THREE.TubeGeometry(curve, 24, 0.26, 7);
  const pos = g.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const ring = Math.floor(i / 8);
    const at = curve.getPointAt(ring / 24);
    const s = 1.25 - (ring / 24) * 0.8;
    pos.setXYZ(i, at.x + (pos.getX(i) - at.x) * s, at.y + (pos.getY(i) - at.y) * s, pos.getZ(i) * s);
  }
  g.computeVertexNormals();
  return g;
}

function saltTexture(): THREE.Texture {
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#d8d2cf';
  g.fillRect(0, 0, 512, 512);
  let s = 5;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 2600; i++) {
    g.fillStyle = `rgba(${r() > 0.5 ? '255,250,246' : '96,84,96'},${r() * 0.1})`;
    g.beginPath();
    g.ellipse(r() * 512, r() * 512, 2 + r() * 16, 1 + r() * 7, r() * 3, 0, 7);
    g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(26, 26);
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
