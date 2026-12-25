import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { FullScreenQuad, Pass } from 'three/examples/jsm/postprocessing/Pass.js';
import { SMAAPass } from 'three/examples/jsm/postprocessing/SMAAPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { SUN } from '../render/arena';
import type { Uniforms } from './arena';
import { blueNoise, fogNoise, ribsLut } from './lut';
import { DEPTH, NOISE, QUAD, SHADOW } from './shaders';

export interface Quality { fogSteps: number; samples: number; aoTaps: number; blurTaps: number; dofTaps: number }
export interface LookSettings {
  fog: boolean; ao: boolean; motionBlur: boolean; dof: boolean; bloom: boolean; grade: boolean; grain: boolean;
  fogDensity: number; exposure: number;
}

const material = (fragmentShader: string, uniforms: Uniforms, defines = {}) => new THREE.ShaderMaterial({ vertexShader: QUAD, fragmentShader, uniforms, defines, depthTest: false, depthWrite: false, toneMapped: false });

/** Runs one full-screen shader into the next buffer. */
class Screen extends Pass {
  private readonly quad: FullScreenQuad;
  constructor(readonly shader: THREE.ShaderMaterial) { super(); this.quad = new FullScreenQuad(shader); }
  override render(gl: THREE.WebGLRenderer, write: THREE.WebGLRenderTarget, read: THREE.WebGLRenderTarget): void {
    if (this.shader.uniforms.picture) this.shader.uniforms.picture.value = read.texture;
    gl.setRenderTarget(this.renderToScreen ? null : write);
    this.quad.render(gl);
  }
  override dispose(): void { this.shader.dispose(); this.quad.dispose(); }
}

/** Draws the scene in linear HDR with depth, then ambient occlusion at half size and fog at quarter size. */
class ScenePass extends Pass {
  readonly main: THREE.WebGLRenderTarget;
  private readonly aoTarget = new THREE.WebGLRenderTarget(1, 1, { format: THREE.RGFormat, type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  private readonly fogTarget = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  private readonly aoQuad: FullScreenQuad;
  private readonly fogQuad: FullScreenQuad;
  private readonly joinQuad: FullScreenQuad;

  constructor(private readonly scene: THREE.Scene, private readonly camera: THREE.PerspectiveCamera, private readonly set: LookSettings, private readonly u: Uniforms, q: Quality) {
    super();
    this.needsSwap = true;
    this.main = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: q.samples });
    this.main.depthTexture = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType);
    u.depthMap.value = this.main.depthTexture;

    this.aoQuad = new FullScreenQuad(material(/* glsl */ `
      ${NOISE}${DEPTH}
      varying vec2 vUv; uniform vec2 texel; uniform float focal;
      void main() {
        float z = texture(depthMap, vUv).r, d = linearDepth(z);
        if (d > 60.0) { gl_FragColor = vec4(1.0, d, 0.0, 1.0); return; }
        vec3 p = worldAt(vUv, z);
        vec2 e = texel * 1.5;
        vec3 r = worldAt(vUv + vec2(e.x, 0.0), texture(depthMap, vUv + vec2(e.x, 0.0)).r) - p, l = p - worldAt(vUv - vec2(e.x, 0.0), texture(depthMap, vUv - vec2(e.x, 0.0)).r);
        vec3 t = worldAt(vUv + vec2(0.0, e.y), texture(depthMap, vUv + vec2(0.0, e.y)).r) - p, b = p - worldAt(vUv - vec2(0.0, e.y), texture(depthMap, vUv - vec2(0.0, e.y)).r);
        vec3 n = normalize(cross(dot(r, r) < dot(l, l) ? r : l, dot(t, t) < dot(b, b) ? t : b));
        // Two reaches: creases and rope at 6 cm, feet on the sand and arm against body at 35 cm.
        float phi = ign(gl_FragCoord.xy) * 6.2832, sum = 0.0;
        for (int i = 0; i < TAPS; i++) {
          float reach = i % 2 == 0 ? 0.35 : 0.06;
          vec2 o = vogel(i, TAPS, phi) * min(reach * focal / d, 0.16); o.x *= texel.x / texel.y;
          vec3 q = worldAt(vUv + o, texture(depthMap, vUv + o).r) - p; float len2 = dot(q, q);
          sum += max(0.0, dot(q, n) / sqrt(len2 + 1e-6) - 0.12) * clamp(1.0 - len2 / (reach * reach * 2.2), 0.0, 1.0);
        }
        gl_FragColor = vec4(clamp(1.0 - 2.1 * sum / float(TAPS), 0.0, 1.0), d, 0.0, 1.0);
      }`, { ...u }, { TAPS: q.aoTaps }));

    this.fogQuad = new FullScreenQuad(material(/* glsl */ `
      ${NOISE}${SHADOW}${DEPTH}
      varying vec2 vUv;
      uniform highp sampler3D drift; uniform sampler2D blue;
      uniform vec3 sunDir, sunColor, fogUp, fogLow, lamp, lampColor, embersAt[2], embers[2]; uniform float time, density;
      uniform vec4 stir[4];           // Things moving through the fog: position and radius.
      float phase(float c, float g) { float k = 1.0 + g * g - 2.0 * g * c; return (1.0 - g * g) / (k * sqrt(k)); }
      float thick(vec3 p) {
        vec3 w = vec3(-0.62, 0.05, -0.80) * time;
        float n = texture(drift, (p + w * 0.45) * vec3(0.085, 0.17, 0.085)).r * 0.68 + texture(drift, (p + w * 0.9) * vec3(0.31, 0.50, 0.31)).r * 0.32;
        float low = exp(-max(p.y, 0.0) * 1.35), broad = exp(-max(p.y, 0.0) * 0.16);
        float d = broad * mix(0.45, 1.55, n) * smoothstep(0.5, 9.0, length(p - eye)) + low * 2.1 * smoothstep(0.34, 0.66, n);
        for (int i = 0; i < 4; i++) { vec3 q = p - stir[i].xyz; d *= 1.0 - 0.75 * exp(-dot(q, q) / max(stir[i].w * stir[i].w, 1e-3)) * step(0.01, stir[i].w); }
        return d * density;
      }
      void main() {
        float z = texture(depthMap, vUv).r, dist;
        vec3 far = worldAt(vUv, max(z, 0.0001)), ray = far - eye; dist = length(ray); ray /= dist;
        float reach = min(dist, 44.0);
        float jitter = texture(blue, gl_FragCoord.xy / 32.0).r;
        float c = dot(ray, sunDir);
        vec3 sunPart = sunColor * (0.62 * phase(c, 0.74) + 0.38 * phase(c, 0.15)) * vec3(0.105, 0.088, 0.078);
        vec3 light = vec3(0.0); float through = 1.0, last = 0.0;
        for (int i = 0; i < STEPS; i++) {
          // Steps lengthen with distance, so the shafts around the fighters get most of them.
          float a = (float(i) + 1.0) / float(STEPS), t1 = reach * a * mix(a, 1.0, 0.45), dt = t1 - last, t = last + dt * jitter;
          vec3 p = eye + ray * t; float s = thick(p) * dt, cut = exp(-s);
          vec3 q = lamp - p; float halo = 1.0 / (0.05 + dot(q, q));
          vec3 glow = mix(fogLow, fogUp, clamp(p.y * 0.14, 0.0, 1.0)) + sunPart * arenaSun(p) * fighterSun(p) + lampColor * halo * 0.010;
          for (int e = 0; e < 2; e++) { vec3 w = embersAt[e] - p; glow += embers[e] * 0.0019 / (0.012 + dot(w, w)); }      // The air glows round each visor.
          light += through * (1.0 - cut) * glow; through *= cut; last = t1;
        }
        // Past the hull, one smooth integral toward the colour of the horizon.
        if (dist > 44.0) {
          float beyond = z >= 1.0 ? 260.0 : dist - 44.0, h = max(eye.y + ray.y * 44.0, 0.0);
          float od = density * 0.95 * exp(-h * 0.10) * (1.0 - exp(-max(ray.y, 0.0005) * 0.10 * beyond)) / (max(ray.y, 0.0005) * 0.10), cut = exp(-min(od, 9.0));
          light += through * (1.0 - cut) * (mix(fogLow * 1.55, fogUp * 1.25, clamp(ray.y * 3.0, 0.0, 1.0)) + sunPart * 0.55); through *= cut;
        }
        gl_FragColor = vec4(light, through);
      }`, { ...u, drift: { value: fogNoise() }, blue: { value: blueNoise() }, sunDir: { value: SUN } }, { STEPS: q.fogSteps }));

    this.joinQuad = new FullScreenQuad(material(/* glsl */ `
      ${DEPTH}
      varying vec2 vUv; uniform sampler2D picture, aoMap, fogMap; uniform vec2 aoSize, fogSize; uniform float useAo, useFog;
      void main() {
        vec3 c = texture(picture, vUv).rgb; float d = depthAt(vUv);
        if (useAo > 0.5 && d < 60.0) {
          float a = 0.0, w = 0.0; vec2 base = floor(vUv * aoSize - 0.5);
          for (int y = -1; y < 3; y++) for (int x = -1; x < 3; x++) {
            vec2 s = texelFetch(aoMap, clamp(ivec2(base) + ivec2(x, y), ivec2(0), ivec2(aoSize) - 1), 0).rg; float k = exp(-abs(s.y - d) / (0.02 * d) * 2.0) + 1e-4; a += s.x * k; w += k;
          }
          a /= w; c *= mix(vec3(a), vec3(1.0), clamp(c * 0.35, 0.0, 0.5));     // Bright, sunlit places lose less.
        }
        if (useFog > 0.5) {
          // Each quarter-size texel counts only as far as its depth agrees with this pixel's.
          vec4 f = vec4(0.0); float w = 0.0; vec2 p = vUv * fogSize - 0.5, base = floor(p);
          for (int y = -1; y < 3; y++) for (int x = -1; x < 3; x++) {
            vec2 q = base + vec2(x, y), uv = (q + 0.5) / fogSize; float z = depthAt(uv); vec2 o = (q - p) / 1.25;
            float k = exp(-dot(o, o)) * (exp(-abs(min(z, 90.0) - min(d, 90.0)) / (0.06 * min(d, 90.0) + 0.02)) + 1e-4); f += k * texelFetch(fogMap, clamp(ivec2(q), ivec2(0), ivec2(fogSize) - 1), 0); w += k;
          }
          f /= w; c = c * f.a + f.rgb;
        }
        gl_FragColor = vec4(min(c, vec3(64.0)), 1.0);
      }`, { ...u, picture: { value: this.main.texture }, aoMap: { value: this.aoTarget.texture }, fogMap: { value: this.fogTarget.texture }, aoSize: { value: new THREE.Vector2() }, fogSize: { value: new THREE.Vector2() }, useAo: { value: 1 }, useFog: { value: 1 } }));
  }

  override setSize(w: number, h: number): void {
    this.main.setSize(w, h);
    this.aoTarget.setSize(Math.ceil(w / 2), Math.ceil(h / 2));
    this.fogTarget.setSize(Math.ceil(w / 4), Math.ceil(h / 4));
    const j = (this.joinQuad.material as THREE.ShaderMaterial).uniforms;
    j.aoSize.value.set(this.aoTarget.width, this.aoTarget.height);
    j.fogSize.value.set(this.fogTarget.width, this.fogTarget.height);
  }

  override render(gl: THREE.WebGLRenderer, write: THREE.WebGLRenderTarget): void {
    gl.setRenderTarget(this.main);
    gl.clear();
    gl.render(this.scene, this.camera);
    if (this.set.ao) { gl.setRenderTarget(this.aoTarget); this.aoQuad.render(gl); }
    if (this.set.fog) { gl.setRenderTarget(this.fogTarget); this.fogQuad.render(gl); }
    const j = (this.joinQuad.material as THREE.ShaderMaterial).uniforms;
    j.useAo.value = Number(this.set.ao);
    j.useFog.value = Number(this.set.fog);
    this.u.density.value = 0.0135 * this.set.fogDensity;
    gl.setRenderTarget(write);
    this.joinQuad.render(gl);
  }

  override dispose(): void {
    this.main.depthTexture?.dispose();
    for (const t of [this.main, this.aoTarget, this.fogTarget]) t.dispose();
    for (const q of [this.aoQuad, this.fogQuad, this.joinQuad]) { (q.material as THREE.Material).dispose(); q.dispose(); }
  }
}

/** Scene, occlusion, fog, motion blur, focus, bloom, tone and grade, edges, grain: in that order, tone mapped once. */
export class LookPost {
  readonly composer: EffectComposer;
  private readonly scenePass: ScenePass;
  private readonly speed = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  private readonly blur: Screen;
  private readonly focus: Screen;
  private readonly bloom: UnrealBloomPass;
  private readonly grade: Screen;
  private readonly grain: Screen;
  private readonly before = new THREE.Matrix4();
  private readonly now = new THREE.Matrix4();
  private fresh = true;

  constructor(private readonly gl: THREE.WebGLRenderer, scene: THREE.Scene, private readonly camera: THREE.PerspectiveCamera, private readonly set: LookSettings, private readonly u: Uniforms, private readonly movers: THREE.Scene, q: Quality) {
    u.viewBefore.value = this.before;
    Object.assign(u, { depthMap: { value: null }, unproject: { value: new THREE.Matrix4() }, eye: { value: new THREE.Vector3() }, nearFar: { value: new THREE.Vector2() }, texel: { value: new THREE.Vector2() }, focal: { value: 1 }, density: { value: 0.03 } });
    this.composer = new EffectComposer(gl, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false }));
    this.scenePass = new ScenePass(scene, camera, set, u, q);

    // Two sources of movement: the camera, worked out from depth, and the fighters, from their own velocity buffer.
    this.blur = new Screen(material(/* glsl */ `
      ${NOISE}${DEPTH}
      varying vec2 vUv; uniform sampler2D picture; uniform highp sampler2D speedMap; uniform mat4 viewBefore; uniform float shutter, fighters, aspect;
      vec4 moved(vec2 uv) { vec4 s = texture(speedMap, uv); return s.a > 0.5 ? vec4(s.xy / s.a, s.z / s.a, 1.0) : vec4(0.0); }
      void main() {
        vec4 was = viewBefore * vec4(worldAt(vUv, texture(depthMap, vUv).r), 1.0);
        vec2 mine = vUv - (was.xy / was.w * 0.5 + 0.5); float j = ign(gl_FragCoord.xy), phi = j * 6.2832;
        vec4 own = moved(vUv); if (own.a > 0.5) mine = own.xy;
        // Something fast nearby smears over this pixel too, so look around for it.
        vec2 fast = mine; float most = dot(mine, mine);
        if (fighters > 0.5) for (int i = 0; i < 9; i++) { vec4 s = moved(vUv + vogel(i, 9, phi) * vec2(1.0 / aspect, 1.0) * 0.060); float l = dot(s.xy, s.xy); if (l > most) { most = l; fast = s.xy; } }
        vec2 v = fast * shutter; v *= min(1.0, 0.055 / max(length(v), 1e-5));
        if (length(v) * 1080.0 < 0.5) { gl_FragColor = vec4(texture(picture, vUv).rgb, 1.0); return; }
        vec3 c = vec3(0.0); float w = 0.0, reach = length(v), slow = length(mine * shutter);
        for (int i = 0; i < TAPS; i++) {
          float k = (float(i) + j) / float(TAPS) - 0.5; vec2 uv = vUv + v * k; vec4 s = moved(uv); float far = abs(k) * reach;
          // A sample counts if it is moving fast enough to have crossed this pixel, or if this pixel itself is.
          float theirs = smoothstep(far * 0.7, far + 1e-4, length((s.a > 0.5 ? s.xy : vec2(0.0)) * shutter)), ours = smoothstep(far * 0.7, far + 1e-4, slow), t = max(max(theirs, ours), 0.02);
          c += texture(picture, uv).rgb * t; w += t;
        }
        float cover = clamp(w / float(TAPS), 0.0, 1.0);
        gl_FragColor = vec4(mix(texture(picture, vUv).rgb, c / w, clamp(cover * 1.6, 0.0, 1.0)), 1.0);
      }`, { ...u, picture: { value: null }, speedMap: { value: this.speed.texture }, shutter: { value: 0.5 }, fighters: { value: 1 }, aspect: { value: 1.78 } }, { TAPS: q.blurTaps }));

    this.focus = new Screen(material(/* glsl */ `
      ${NOISE}${DEPTH}
      varying vec2 vUv; uniform sampler2D picture; uniform vec2 texel; uniform float focusAt, aperture;
      float coc(float d) { float c = aperture * abs(d - focusAt) / d; return min(max(c - 0.0005, 0.0), 0.018); }   // In screen heights.
      void main() {
        float d = depthAt(vUv), mine = coc(d); vec3 c = texture(picture, vUv).rgb; float w = 1.0;
        float phi = ign(gl_FragCoord.xy) * 6.2832, reach = max(mine, 0.0); vec2 sq = vec2(texel.x / texel.y, 1.0);
        // Look a little wider than this pixel's own blur, so out-of-focus things in front spread over sharp ones.
        reach = max(reach, coc(depthAt(vUv + vec2(0.0, 0.008))) * 0.9);
        if (reach < texel.y * 0.6) { gl_FragColor = vec4(c, 1.0); return; }
        for (int i = 0; i < TAPS; i++) {
          vec2 o = vogel(i, TAPS, phi) * reach, uv = vUv + o * sq; float z = depthAt(uv), k = coc(z);
          float covers = z < d ? k : min(k, mine), take = smoothstep(length(o) * 0.75, length(o) + texel.y, covers);
          vec3 s = min(texture(picture, uv).rgb, vec3(24.0)); take *= 1.0 + 0.35 * min(max(s.r, s.g), 4.0); c += s * take; w += take;
        }
        gl_FragColor = vec4(c / w, 1.0);
      }`, { ...u, picture: { value: null }, focusAt: { value: 5 }, aperture: { value: 0.003 } }, { TAPS: q.dofTaps }));

    this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.16, 0.72, 2.6);

    this.grade = new Screen(material(/* glsl */ `
      #include <common>
      #include <tonemapping_pars_fragment>
      varying vec2 vUv; uniform sampler2D picture; uniform highp sampler3D lut; uniform float useLut, drain;
      void main() {
        vec3 raw = max(texture(picture, vUv).rgb, vec3(0.0)), c = AgXToneMapping(raw);
        c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c));
        c = clamp(c, 0.0, 1.0);
        if (useLut > 0.5) c = texture(lut, c * (31.0 / 32.0) + 0.5 / 32.0).rgb;
        // While he is stunned the colour goes out of the world, except from what is burning.
        float grey = dot(c, vec3(0.30, 0.59, 0.11));
        c = mix(c, vec3(grey * 0.80 + 0.07) * vec3(0.98, 1.0, 1.03), drain * (1.0 - smoothstep(2.4, 5.0, max(raw.r, raw.b))));
        gl_FragColor = vec4(c, 1.0);
      }`, { drain: { value: 0 }, picture: { value: null }, lut: { value: ribsLut() }, useLut: { value: 1 }, toneMappingExposure: { value: 1 } }));

    this.grain = new Screen(material(/* glsl */ `
      ${NOISE}
      varying vec2 vUv; uniform sampler2D picture; uniform float time, amount, aspect;
      void main() {
        vec3 c = texture(picture, vUv).rgb; vec2 q = (vUv - 0.5) * vec2(min(aspect, 1.8) / 1.8, 1.0);
        float l = dot(c, vec3(0.3, 0.6, 0.1)), f = floor(time * 24.0);
        float g = hash1(vec3(floor(gl_FragCoord.xy), mod(f, 61.0))) + hash1(vec3(floor(gl_FragCoord.xy), mod(f, 61.0) + 71.0)) - 1.0;
        c *= 1.0 - amount * 0.30 * smoothstep(0.30, 0.86, length(q));
        c += g * amount * 0.030 * (1.0 - 0.6 * l);
        gl_FragColor = vec4(c, 1.0);
      }`, { ...u, picture: { value: null }, amount: { value: 1 }, aspect: { value: 1.8 } }));

    for (const p of [this.scenePass, this.blur, this.focus, this.bloom, this.grade, new SMAAPass(), this.grain]) this.composer.addPass(p);
  }

  resize(w: number, h: number, ratio: number): void {
    this.composer.setPixelRatio(ratio);
    this.composer.setSize(w, h);
    const pw = Math.floor(w * ratio), ph = Math.floor(h * ratio);
    this.speed.setSize(Math.ceil(pw / 2), Math.ceil(ph / 2));
    this.blur.shader.uniforms.aspect.value = w / h;
    this.u.texel.value.set(1 / pw, 1 / ph);
    this.grain.shader.uniforms.aspect.value = w / h;
    this.fresh = true;
  }

  /** 0 to 1: how much of the colour has gone. */
  set drain(v: number) { this.grade.shader.uniforms.drain.value = v; }

  /** A cut to another view must not smear. */
  cut(): void { this.fresh = true; }

  render(ms: number, focusAt: number, aperture: number, stop: number): void {
    const c = this.camera, u = this.u;
    c.updateMatrixWorld();
    this.now.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
    if (this.fresh) { this.before.copy(this.now); this.fresh = false; }
    u.unproject.value.copy(this.now).invert();
    u.eye.value.copy(c.position);
    u.nearFar.value.set(c.near, c.far);
    u.focal.value = 0.5 / Math.tan((c.fov * Math.PI) / 360);
    // Half the time between film frames, whatever the display rate.
    this.blur.shader.uniforms.shutter.value = Math.min(1, (1000 / 90) / Math.max(4, ms));
    this.blur.enabled = this.set.motionBlur;
    if (this.set.motionBlur) {
      const tone = this.gl.getClearAlpha();
      this.gl.setRenderTarget(this.speed);
      this.gl.setClearColor(0x000000, 0);
      this.gl.clear();
      this.gl.render(this.movers, c);
      this.gl.setClearColor(0x000000, tone);
    }
    this.focus.enabled = this.set.dof;
    this.focus.shader.uniforms.focusAt.value = focusAt;
    this.focus.shader.uniforms.aperture.value = aperture;
    this.bloom.enabled = this.set.bloom;
    this.grade.shader.uniforms.useLut.value = Number(this.set.grade);
    this.grade.shader.uniforms.toneMappingExposure.value = this.set.exposure * stop;
    this.grain.shader.uniforms.amount.value = Number(this.set.grain);
    this.composer.render(ms / 1000);
    this.gl.setRenderTarget(null);
    this.before.copy(this.now);
  }

  dispose(): void {
    for (const p of this.composer.passes) p.dispose();
    this.speed.dispose();
    this.composer.dispose();
  }
}
