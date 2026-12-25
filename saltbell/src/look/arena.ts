import * as THREE from 'three';
import { SUN } from '../render/arena';
import { DECODE, NOISE, RANGE, SHADOW, WIND } from './shaders';

export interface ArenaData {
  views: Record<'main' | 'left' | 'right', { pos: number[]; look: number[] }>;
  vfov: number;
  aspect: number;
  hang: ({ kind: 'net'; v: number[]; uv: number[]; i: number[]; w: number[] } | { kind: 'rope'; p: number[]; r: number })[];
}
export interface ArenaTextures { sun: THREE.Texture[]; fill: THREE.Texture[]; sky: THREE.Texture }
export type Uniforms = Record<string, THREE.IUniform>;

const ORDER = ['main', 'left', 'right'] as const;

/** The Ribs: simplified geometry wearing its own Cycles renders, projected back from the cameras that made them. */
export class ProjectedArena {
  readonly group = new THREE.Group();
  /** Geometry that casts the arena's shadows into the fog and onto the fighters. */
  readonly casters = new THREE.Scene();
  private readonly projectors: THREE.PerspectiveCamera[];
  private readonly depths: THREE.WebGLRenderTarget[];
  private readonly garbage: { dispose(): void }[] = [];

  constructor(geometry: THREE.BufferGeometry, data: ArenaData, tex: ArenaTextures, shared: Uniforms, coverage: boolean) {
    this.projectors = ORDER.map((k) => {
      const c = new THREE.PerspectiveCamera(data.vfov, data.aspect, 0.3, 1500);
      c.position.fromArray(data.views[k].pos);
      c.lookAt(new THREE.Vector3().fromArray(data.views[k].look));
      c.updateMatrixWorld();
      return c;
    });
    this.depths = ORDER.map((_, i) => {
      const w = i ? 1024 : 2048, h = Math.round(w / data.aspect);
      const t = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
      t.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
      return t;
    });
    const matrices = this.projectors.map((c) => new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse));

    const skin = new THREE.ShaderMaterial({
      uniforms: {
        ...shared, projectors: { value: matrices },
        sun0: { value: tex.sun[0] }, sun1: { value: tex.sun[1] }, sun2: { value: tex.sun[2] },
        fill0: { value: tex.fill[0] }, fill1: { value: tex.fill[1] }, fill2: { value: tex.fill[2] },
        seen0: { value: this.depths[0].depthTexture }, seen1: { value: this.depths[1].depthTexture }, seen2: { value: this.depths[2].depthTexture },
      },
      side: THREE.DoubleSide,
      vertexShader: 'varying vec3 vWorld; void main() { vWorld = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0); }',
      fragmentShader: /* glsl */ `
        ${NOISE}${SHADOW}${DECODE}
        varying vec3 vWorld;
        uniform mat4 projectors[3];
        uniform sampler2D sun0, sun1, sun2, fill0, fill1, fill2;
        uniform highp sampler2D seen0, seen1, seen2;
        uniform vec3 lamp, lampColor; uniform vec4 flash;
        // Distance in front of a projector, and whether that projector could see this point.
        vec4 onto(mat4 m, vec3 p) { vec4 c = m * vec4(p, 1.0); return vec4(c.xy / c.w * 0.5 + 0.5, c.w, step(0.0, c.w)); }
        float visible(vec4 c, highp sampler2D seen) {
          if (c.w < 0.5 || any(lessThan(c.xy, vec2(0.001))) || any(greaterThan(c.xy, vec2(0.999)))) return 0.0;
          float d = texture(seen, c.xy).r, z = 0.3 * 1500.0 / (1500.0 - d * (1500.0 - 0.3));
          return 1.0 - smoothstep(z * 1.012 + 0.10, z * 1.03 + 0.30, c.z);
        }
        void main() {
          vec4 a = onto(projectors[0], vWorld), b = onto(projectors[1], vWorld), c = onto(projectors[2], vWorld);
          vec2 ax = dFdx(a.xy), ay = dFdy(a.xy), bx = dFdx(b.xy), by = dFdy(b.xy), cx = dFdx(c.xy), cy = dFdy(c.xy);
          float va = visible(a, seen0), vb = visible(b, seen1) * (1.0 - va), vc = visible(c, seen2) * (1.0 - va) * (1.0 - vb), total = va + vb + vc;
          vec3 sun = vec3(0.0), fill = vec3(0.0);
          if (total < 0.02) {
            // No render saw this. Borrow a blurred patch from the main one: only ever a sliver at the edge of a timber.
            sun = undo(textureLod(sun0, a.xy, 4.0).rgb, ${RANGE.sun}.0); fill = undo(textureLod(fill0, a.xy, 4.0).rgb, ${RANGE.fill}.0); total = 1.0;
          } else {
            if (va > 0.0) { sun += va * undo(textureGrad(sun0, a.xy, ax, ay).rgb, ${RANGE.sun}.0); fill += va * undo(textureGrad(fill0, a.xy, ax, ay).rgb, ${RANGE.fill}.0); }
            if (vb > 0.0) { sun += vb * undo(textureGrad(sun1, b.xy, bx, by).rgb, ${RANGE.sun}.0); fill += vb * undo(textureGrad(fill1, b.xy, bx, by).rgb, ${RANGE.fill}.0); }
            if (vc > 0.0) { sun += vc * undo(textureGrad(sun2, c.xy, cx, cy).rgb, ${RANGE.sun}.0); fill += vc * undo(textureGrad(fill2, c.xy, cx, cy).rgb, ${RANGE.fill}.0); }
          }
          sun /= total; fill /= total;
          // The render already holds the arena's own shadows, so a fighter only ever takes sunlight away.
          float s = fighterSunSoft(vWorld, ign(gl_FragCoord.xy) * 6.2832, 0.0006);
          vec3 toLamp = lamp - vWorld; float d2 = dot(toLamp, toLamp);
          vec3 col = fill * (1.0 + lampColor * 0.9 / (0.25 + d2)) + sun * mix(0.10, 1.0, s);
          // Steel on steel lights the hull for a moment.
          vec3 toFlash = flash.xyz - vWorld; col += min(fill * 2.6, vec3(0.7)) * vec3(1.0, 0.62, 0.34) * flash.w * 0.16 / (0.35 + dot(toFlash, toFlash));
          gl_FragColor = vec4(col, 1.0);
        }`,
    });
    const hull = new THREE.Mesh(geometry, skin);
    hull.frustumCulled = false;
    this.group.add(hull);
    this.casters.add(new THREE.Mesh(geometry, skin));

    const dome = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({
      uniforms: { sky: { value: tex.sky }, sunDir: { value: SUN } },
      side: THREE.BackSide, depthWrite: false,
      vertexShader: 'varying vec3 d; void main() { d = position; gl_Position = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.0); }',
      fragmentShader: /* glsl */ `
        ${DECODE}
        varying vec3 d; uniform sampler2D sky; uniform vec3 sunDir;
        void main() {
          vec3 v = normalize(d);
          vec2 uv = vec2(atan(v.z, v.x) / 6.2831853 + 0.5, asin(clamp(v.y, -1.0, 1.0)) / 3.14159265 + 0.5);
          vec3 c = undo(textureLod(sky, uv, 0.0).rgb, ${RANGE.fill}.0);
          float g = max(dot(v, sunDir), 0.0);
          c += vec3(1.0, 0.52, 0.27) * (pow(g, 24.0) * 0.35 + pow(g, 260.0) * 1.1) + vec3(1.0, 0.70, 0.46) * 42.0 * smoothstep(0.99985, 0.99994, g);
          gl_FragColor = vec4(c, 1.0);
        }`,
    }));
    dome.renderOrder = 5;
    dome.frustumCulled = false;
    this.group.add(dome);
    this.garbage.push(geometry, skin, dome.geometry, dome.material);
    this.hang(data, shared, coverage);
  }

  /** Nets and ropes are real geometry, so they can move. The render holds only their shadows. */
  private hang(data: ArenaData, shared: Uniforms, coverage: boolean): void {
    const pos: number[] = [], uv: number[] = [], sway: number[] = [], net: number[] = [], index: number[] = [];
    for (const h of data.hang) {
      const base = pos.length / 3;
      if (h.kind === 'net') {
        pos.push(...h.v); uv.push(...h.uv); sway.push(...h.w); net.push(...h.w.map(() => 1));
        index.push(...h.i.map((i) => i + base));
        continue;
      }
      const pts = Array.from({ length: h.p.length / 3 }, (_, i) => new THREE.Vector3().fromArray(h.p, i * 3));
      const tube = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), pts.length * 2, h.r, 6), p = tube.attributes.position, t = tube.attributes.uv;
      for (let i = 0; i < p.count; i++) {
        pos.push(p.getX(i), p.getY(i), p.getZ(i)); uv.push(t.getX(i) * pts.length * 4, t.getY(i));
        sway.push(Math.sin(Math.PI * t.getX(i)) * 0.6); net.push(0);
      }
      index.push(...Array.from(tube.index!.array, (i) => i + base));
      tube.dispose();
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('sway', new THREE.Float32BufferAttribute(sway, 1));
    g.setAttribute('net', new THREE.Float32BufferAttribute(net, 1));
    g.setIndex(index);
    g.computeVertexNormals();
    const m = new THREE.ShaderMaterial({
      uniforms: { ...shared, sunDir: { value: SUN } },
      side: THREE.DoubleSide, alphaToCoverage: coverage,
      vertexShader: `${WIND} attribute float sway, net; varying vec3 vWorld, vN; varying vec2 vUv; varying float vNet;
        void main() { vWorld = position + windAt(position, sway * 0.07); vN = normal; vUv = uv; vNet = net; gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0); }`,
      fragmentShader: /* glsl */ `
        ${NOISE}${SHADOW}
        uniform vec3 sunDir, sunColor, ambientUp, ambientDown;
        varying vec3 vWorld, vN; varying vec2 vUv; varying float vNet;
        float cord(float x, float w) { float d = abs(fract(x) - 0.5), a = fwidth(x); return clamp((0.5 - d < 0.0 ? 1.0 : (w - (0.5 - d)) / max(a, 1e-4) + 0.5), 0.0, 1.0) * min(1.0, 2.0 * w / max(a, 1e-4) + 0.25); }
        void main() {
          float a = 1.0;
          if (vNet > 0.5) { a = max(cord(vUv.x + vUv.y, 0.058), cord(vUv.x - vUv.y, 0.058)); }
          ${coverage ? 'if (a < 0.04) discard;' : 'if (a < ign(gl_FragCoord.xy) * 0.9 + 0.05) discard;'}
          vec3 n = normalize(gl_FrontFacing ? vN : -vN), v = normalize(cameraPosition - vWorld);
          float strand = 0.75 + 0.25 * sin((vUv.x + vUv.y) * 60.0);
          vec3 base = mix(vec3(0.20, 0.155, 0.115), vec3(0.15, 0.115, 0.09), vNet) * strand;
          float s = arenaSun(vWorld + sunDir * 0.35);
          vec3 c = base * (mix(ambientDown, ambientUp, n.y * 0.5 + 0.5) + sunColor * s * (0.35 * abs(dot(n, sunDir)) + 0.9 * pow(max(dot(-v, sunDir), 0.0), 5.0)));
          gl_FragColor = vec4(c, a);
        }`,
    });
    const mesh = new THREE.Mesh(g, m);
    mesh.frustumCulled = false;
    this.group.add(mesh);
    this.garbage.push(g, m);
  }

  /** What each render camera could see, measured once from the same simplified geometry. */
  prepare(gl: THREE.WebGLRenderer, depthOnly: THREE.Material): void {
    this.casters.overrideMaterial = depthOnly;
    this.projectors.forEach((c, i) => { gl.setRenderTarget(this.depths[i]); gl.clear(); gl.render(this.casters, c); });
    this.casters.overrideMaterial = null;
    gl.setRenderTarget(null);
  }

  dispose(): void {
    for (const g of this.garbage) g.dispose();
    for (const d of this.depths) { d.depthTexture?.dispose(); d.dispose(); }
  }
}
