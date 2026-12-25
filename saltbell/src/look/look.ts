import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { SUN } from '../render/arena';
import { ProjectedArena, type ArenaData, type Uniforms } from './arena';
import { depthMaterial, fighterMaterial, hairMaterial } from './fighter';
import { SunMap } from './light';
import { LookPost, type LookSettings, type Quality } from './post';
import { NOISE, RANGE, SHADOW } from './shaders';

export type LookView = 'duel' | 'close' | 'full';
const HIGH: Quality = { fogSteps: 24, samples: 4, aoTaps: 12, blurTaps: 8, dofTaps: 28 };
const LOW: Quality = { fogSteps: 12, samples: 0, aoTaps: 6, blurTaps: 4, dofTaps: 10 };
const SUN_COLOR = new THREE.Color(1.0, 0.60, 0.36), STAND = new THREE.Vector3(0, 0, -0.5);
const CAMERA = new THREE.Vector3(3.2, 1.32, 3.85);

/** Stage 2: one projected arena, one still fighter, sun, fog and the whole post chain. */
export class Look {
  readonly settings: LookSettings = { fog: true, ao: true, motionBlur: true, dof: true, bloom: true, grade: true, grain: true, fogDensity: 1, exposure: 1 };
  readonly camera = new THREE.PerspectiveCamera(40, 16 / 9, 0.1, 1200);
  view: LookView = 'duel';
  sway = true;
  /** Fixes the clock and the camera, for repeatable screenshots. */
  frozen: number | null = null;
  private readonly scene = new THREE.Scene();
  private readonly casters = new THREE.Scene();
  private readonly fighter = new THREE.Group();
  private readonly uniforms: Uniforms;
  private readonly quality: Quality;
  private readonly fighterSun = new SunMap(2048, 12, 6, new THREE.Vector3(0, 1.4, 0), 14);
  private arenaSun = new SunMap(2048, 40, 16, new THREE.Vector3(-2, 4, -4), 60);
  private depthOnly: THREE.ShaderMaterial;
  private arena!: ProjectedArena;
  private post!: LookPost;
  private readonly garbage: { dispose(): void }[] = [];
  private light!: ImageBitmap;
  private glow: THREE.WebGLRenderTarget | null = null;
  private lamp = new THREE.Vector3();
  private face = new THREE.Vector3(0, 1.62, 0);
  private time = 0;
  private readonly look = new THREE.Vector3();

  constructor(private readonly gl: THREE.WebGLRenderer, private readonly phone: boolean) {
    this.quality = phone ? LOW : HIGH;
    this.uniforms = {
      time: { value: 0 }, sunColor: { value: new THREE.Vector3().setFromColor(SUN_COLOR).multiplyScalar(9 / Math.PI) },
      skyFill: { value: new THREE.Vector3(0.60, 0.50, 0.58) },
      ambientUp: { value: new THREE.Vector3(0.36, 0.23, 0.33) }, ambientDown: { value: new THREE.Vector3(0.17, 0.115, 0.13) },
      fogUp: { value: new THREE.Vector3(0.23, 0.088, 0.105) }, fogLow: { value: new THREE.Vector3(0.34, 0.112, 0.078) },
      lamp: { value: this.lamp }, lampColor: { value: new THREE.Vector3(1.0, 0.50, 0.17) }, stir: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) },
      arenaMap: { value: this.arenaSun.target.depthTexture }, fighterMap: { value: this.fighterSun.target.depthTexture }, fighterDepth: { value: this.fighterSun.target.texture },
      arenaLight: { value: this.arenaSun.matrix }, fighterLight: { value: this.fighterSun.matrix }, fighterSize: { value: new THREE.Vector2(12, this.fighterSun.range) },
    };
    this.depthOnly = depthMaterial(this.uniforms);
  }

  async load(progress: (done: number) => void): Promise<void> {
    const size = this.phone ? '_2k' : '', base = './look/';
    let done = 0;
    const names = 15;
    const tick = <T>(p: Promise<T>) => p.then((v) => { progress(++done / names); return v; });
    const get = async (file: string) => { const r = await fetch(base + file); if (!r.ok) throw new Error(`${file}: ${r.status}`); return r; };
    const picture = async (file: string, srgb = false, mips = true) => {
      const bitmap = await createImageBitmap(await (await get(file)).blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
      const t = new THREE.Texture(bitmap);
      t.flipY = false;                                   // Already turned while decoding.
      t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      t.generateMipmaps = mips;
      t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
      t.anisotropy = mips ? 8 : 1;
      t.needsUpdate = true;
      this.garbage.push(t);
      return t;
    };
    const model = async (file: string) => {
      const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
      const gltf = await loader.parseAsync(await (await get(file)).arrayBuffer(), base);
      let mesh: THREE.Mesh | undefined;
      gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse((o) => { if ((o as THREE.Mesh).isMesh) mesh = o as THREE.Mesh; });
      return mesh!;
    };
    const [data, info, hull, body, hair, sun, sunL, sunR, fill, fillL, fillR, sky, env, color, rest] = await Promise.all([
      tick(get('ribs.json').then((r) => r.json() as Promise<ArenaData>)), tick(get('ivara.json').then((r) => r.json() as Promise<{ lamp: number[]; face: number[] }>)),
      tick(model('ribs.glb')), tick(model('ivara.glb')), tick(model('ivara_hair.glb')),
      tick(picture(`main_sun${size}.webp`)), tick(picture('left_sun.webp')), tick(picture('right_sun.webp')),
      tick(picture(`main_fill${size}.webp`)), tick(picture('left_fill.webp')), tick(picture('right_fill.webp')),
      tick(picture('sky.webp', false, false)), tick(picture('env.webp', false, false)),
      tick(picture(`ivara_color${size}.webp`, true)), tick(Promise.all([picture(`ivara_orm${size}.webp`), picture(`ivara_normal${size}.webp`)])),
    ] as const);

    this.arena = new ProjectedArena(bake(hull), data, { sun: [sun, sunL, sunR], fill: [fill, fillL, fillR], sky }, this.uniforms, this.quality.samples > 0);
    this.scene.add(this.arena.group);
    this.light = env.image as ImageBitmap;

    // glTF textures run top to bottom; ours were turned on load, so turn the coordinates to match.
    const skin = bake(body), uv = skin.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
    const mat = fighterMaterial({ color, orm: rest[0], normal: rest[1] }, this.uniforms), strands = hairMaterial(this.uniforms, this.quality.samples > 0);
    const hairGeometry = bake(hair);
    hairGeometry.setAttribute('along', hairGeometry.attributes._along);
    hairGeometry.setAttribute('color', hairGeometry.attributes._tint);
    for (const [g, m] of [[skin, mat], [hairGeometry, strands]] as const) {
      const mesh = new THREE.Mesh(g, m), shade = new THREE.Mesh(g, m);
      mesh.frustumCulled = shade.frustumCulled = false;
      this.fighter.add(mesh);
      shade.position.copy(STAND);
      this.casters.add(shade);
      this.garbage.push(g, m);
    }
    this.fighter.position.copy(STAND);
    this.scene.add(this.fighter);
    this.lamp.fromArray(info.lamp).add(STAND);
    this.face.fromArray(info.face).add(STAND);

    const light = new THREE.DirectionalLight(SUN_COLOR, 9);
    light.position.copy(SUN);
    this.scene.add(light, this.motes());
    this.post = new LookPost(this.gl, this.scene, this.camera, this.settings, this.uniforms, this.quality);
    this.restore();
    await this.gl.compileAsync(this.scene, this.camera);
  }

  /** Everything drawn once and kept: also run after a lost context. */
  restore(): void {
    this.glow?.dispose();
    this.glow = this.environment(this.light);
    this.scene.environment = this.glow.texture;
    this.arena.prepare(this.gl, this.depthOnly);
    this.arenaSun.render(this.gl, this.arena.casters, this.depthOnly);
  }

  private environment(image: ImageBitmap): THREE.WebGLRenderTarget {
    const c = document.createElement('canvas');
    c.width = image.width; c.height = image.height;
    const g = c.getContext('2d', { willReadFrequently: true })!;
    g.drawImage(image, 0, 0);
    const px = g.getImageData(0, 0, c.width, c.height).data, out = new Float32Array(px.length);
    for (let i = 0; i < px.length; i += 4) {
      for (let k = 0; k < 3; k++) out[i + k] = (px[i + k] / 255) ** 2.6 * RANGE.env;
      out[i + 3] = 1;
    }
    const t = new THREE.DataTexture(out, c.width, c.height, THREE.RGBAFormat, THREE.FloatType);
    t.mapping = THREE.EquirectangularReflectionMapping;
    t.needsUpdate = true;
    const pmrem = new THREE.PMREMGenerator(this.gl), target = pmrem.fromEquirectangular(t);
    t.dispose();
    pmrem.dispose();
    return target;
  }

  /** Salt dust hanging in the air. It only shows where the sun reaches it. */
  private motes(): THREE.Points {
    const n = this.phone ? 160 : 420, p = new Float32Array(n * 3), k = new Float32Array(n);
    let seed = 3;
    const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < n; i++) { p.set([-7 + r() * 13, r() * 3.6, -9 + r() * 12], i * 3); k[i] = r(); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    g.setAttribute('kind', new THREE.BufferAttribute(k, 1));
    const m = new THREE.ShaderMaterial({
      uniforms: { ...this.uniforms, height: { value: 1080 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: /* glsl */ `
        ${NOISE}${SHADOW}
        attribute float kind; uniform float time, height; varying float vLit;
        void main() {
          vec3 p = position + vec3(-0.62, 0.0, -0.80) * time * (0.05 + kind * 0.12) + vec3(sin(time * 0.5 + kind * 40.0), sin(time * 0.33 + kind * 90.0), cos(time * 0.41 + kind * 60.0)) * 0.12;
          p.x = mod(p.x + 7.0, 13.0) - 7.0; p.z = mod(p.z + 9.0, 12.0) - 9.0;
          vLit = arenaSun(p) * fighterSun(p) * (0.4 + 0.6 * sin(time * (1.0 + kind) + kind * 50.0));
          vec4 v = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * v;
          float size = (0.0022 + 0.0045 * kind * kind) * projectionMatrix[1][1] * height * 0.5 / max(0.3, -v.z);
          vLit *= min(1.0, size * size * 0.5) * smoothstep(0.5, 1.4, -v.z); gl_PointSize = max(size, 1.4);
        }`,
      fragmentShader: 'uniform vec3 sunColor; varying float vLit; void main() { float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(sunColor * max(vLit, 0.0) * 1.1 * smoothstep(0.5, 0.1, d), 1.0); }',
    });
    const pts = new THREE.Points(g, m);
    pts.frustumCulled = false;
    pts.renderOrder = 6;
    pts.onBeforeRender = (gl) => { m.uniforms.height.value = gl.getRenderTarget()?.height ?? 1080; };
    this.garbage.push(g, m);
    return pts;
  }

  resize(w: number, h: number, ratio: number): void {
    this.camera.aspect = w / h;
    this.post.resize(w, h, ratio);
  }

  setView(v: LookView): void { this.view = v; this.post.cut(); }

  frame(ms: number): void {
    this.time = this.frozen ?? this.time + ms / 1000;
    const t = this.time, u = this.uniforms, cam = this.camera;
    u.time.value = t;
    u.lampColor.value.set(1.0, 0.50, 0.17).multiplyScalar(1 + 0.07 * Math.sin(t * 9.1) + 0.05 * Math.sin(t * 14.7 + 1));
    // Slow eddies, standing in for bodies until the fight moves in.
    u.stir.value[0].set(-1.6 + Math.sin(t * 0.21) * 1.4, 0.4, -1.5 + Math.cos(t * 0.17), 0.9);
    u.stir.value[1].set(1.2 + Math.cos(t * 0.13) * 1.2, 0.3, -3.2 + Math.sin(t * 0.19) * 1.5, 1.1);

    // The duel camera and its long lens share one position, which is where the arena was rendered from.
    const drift = this.sway ? 1 : 0, side = Math.sin(t * 0.16) * 0.42 * drift;
    cam.position.set(CAMERA.x + side * 0.77, CAMERA.y + Math.sin(t * 0.23) * 0.03 * drift, CAMERA.z - side * 0.64);
    let fov = 40, aperture = 0.0045, stop = 1;
    if (this.view === 'duel') this.look.set(-0.1 + side * 0.25, 1.08, -0.1);
    else if (this.view === 'full') { this.look.set(STAND.x - 0.05, 1.08, STAND.z); fov = 28; aperture = 0.010; stop = 0.86; }
    else { this.look.copy(this.face).add(new THREE.Vector3(-0.06, -0.055, 0)); fov = 5.4; aperture = 0.05; stop = 0.78; }
    const least = (this.view === 'duel' ? 44 : fov * 1.05) * THREE.MathUtils.DEG2RAD;      // Tall screens keep the width.
    cam.fov = Math.max(fov, 2 * Math.atan(Math.tan(least / 2) / cam.aspect) * THREE.MathUtils.RAD2DEG);
    cam.lookAt(this.look);
    if (this.sway) { cam.rotateY((Math.sin(t * 0.53) + Math.sin(t * 1.13 + 1) * 0.5) * 0.0016); cam.rotateX((Math.sin(t * 0.41 + 2) + Math.sin(t * 0.97) * 0.5) * 0.0016); }
    cam.updateProjectionMatrix();

    this.gl.info.autoReset = false;
    this.gl.info.reset();
    this.fighterSun.render(this.gl, this.casters, this.depthOnly);
    this.post.render(ms, cam.position.distanceTo(this.view === 'close' ? this.face : STAND.clone().setY(1.2)), aperture, stop);
    this.gl.info.autoReset = true;
  }

  dispose(): void {
    for (const g of this.garbage) g.dispose();
    this.glow?.dispose();
    this.arena?.dispose();
    this.post?.dispose();
    this.fighterSun.dispose();
    this.arenaSun.dispose();
    this.depthOnly.dispose();
  }
}

/** Compressed models carry their scale on the node; put it back into the points so the shaders see metres. */
function bake(mesh: THREE.Mesh): THREE.BufferGeometry {
  const g = mesh.geometry as THREE.BufferGeometry;
  for (const k of Object.keys(g.attributes)) {
    const a = g.attributes[k] as THREE.BufferAttribute;
    if (a.array instanceof Float32Array && !(a as unknown as { isInterleavedBufferAttribute?: boolean }).isInterleavedBufferAttribute) continue;
    const out = new Float32Array(a.count * a.itemSize);
    for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) out[i * a.itemSize + c] = a.getComponent(i, c);
    g.setAttribute(k, new THREE.BufferAttribute(out, a.itemSize));
  }
  return g.applyMatrix4(mesh.matrixWorld);
}
