import * as THREE from 'three';
import { SUN } from '../render/arena';
import type { Uniforms } from './arena';
import { NOISE, PLATES, SHADOW } from './shaders';

export interface FighterTextures { color: THREE.Texture; orm: THREE.Texture; normal: THREE.Texture }

/**
 * One material for the whole figure. The mask on each vertex says what it is:
 * x = burning glass (0.25); y = cloth; z = which armour plate it belongs to, if any.
 */
export function fighterMaterial(tex: FighterTextures, shared: Uniforms, own: { plates: THREE.IUniform; hot: THREE.IUniform; ember: THREE.IUniform; emberAt: THREE.IUniform; soaked: THREE.IUniform }): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ map: tex.color, normalMap: tex.normal, roughnessMap: tex.orm, metalnessMap: tex.orm, aoMap: tex.orm, metalness: 1, roughness: 1, aoMapIntensity: 0.8, envMapIntensity: 1.9, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, own, { sunDir: { value: SUN } });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\n${PLATES}\nattribute vec3 _mask; varying vec3 vMask, vWorld, vRest;`)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = plateAt(transformed, _mask.z); vMask = _mask; vRest = position;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;');       // After skinning.
    const lights = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= sunVisible;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\n${NOISE}\n${SHADOW}\nuniform vec3 sunDir, sunColor, skyFill, lamp, lampColor, ember, emberAt; uniform float hot, soaked, time; varying vec3 vMask, vWorld, vRest;
        float grain(vec3 p) {
          vec3 i = floor(p), f = p - i; f *= f * (3.0 - 2.0 * f);
          return mix(mix(mix(hash1(i), hash1(i + vec3(1, 0, 0)), f.x), mix(hash1(i + vec3(0, 1, 0)), hash1(i + vec3(1, 1, 0)), f.x), f.y),
                     mix(mix(hash1(i + vec3(0, 0, 1)), hash1(i + vec3(1, 0, 1)), f.x), mix(hash1(i + vec3(0, 1, 1)), hash1(i + vec3(1, 1, 1)), f.x), f.y), f.z);
        }
        // Seawater finds its way down the figure: narrow streams that wander, with beads running along them.
        float stream(vec3 p) {
          float bend = grain(vec3(p.x * 14.0, p.y * 7.0, p.z * 14.0)) * 1.1, ridge = 1.0 - abs(2.0 * grain(vec3(p.x * 62.0 + bend * 2.6, p.y * 2.2 + time * 0.12, p.z * 62.0 - bend * 2.6)) - 1.0);
          float bead = grain(vec3(p.x * 80.0, p.y * 26.0 + time * 7.0, p.z * 80.0));
          return smoothstep(0.80, 0.97, ridge) * (0.55 + 0.75 * bead);
        }
        float lobe(float a, float nh, float nv, float nl) { float a2 = a * a * a * a, d = nh * nh * (a2 - 1.0) + 1.0, k = a * a * 0.5; return a2 / (12.566 * d * d * mix(nv, 1.0, k) * mix(nl, 1.0, k) + 1e-5) * nl; }`)
      .replace('#include <normal_fragment_maps>', /* glsl */ `#include <normal_fragment_maps>
        // Finer than a pixel the streams only show as gloss, so their relief fades with distance.
        vec3 gn = inverseTransformDirection(normal, viewMatrix); float steep = 1.0 - gn.y * gn.y * 0.8, film = soaked * steep * (0.35 + 0.65 * smoothstep(0.30, 0.70, grain(vRest * vec3(7.0, 1.6, 7.0) + vec3(0.0, time * 0.10, 0.0))));
        float px = length(fwidth(vRest)), seen = 1.0 - smoothstep(0.0012, 0.0050, px), run = stream(vRest) * film;
        if (seen > 0.01) {
          vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1), hh = run * 0.0016;
          normal = normalize(abs(det) * normal - sign(det) * (dFdx(hh) * r1 + dFdy(hh) * r2) * seen);
        }
        float wetness = clamp(film * 0.45 + run * 0.9, 0.0, 1.0);
        roughnessFactor = mix(roughnessFactor, mix(0.34, 0.09, run), wetness * mix(0.80, 0.95, metalnessFactor));
        diffuseColor.rgb *= 1.0 - wetness * 0.38 * (1.0 - metalnessFactor);`)
      .replace('#include <lights_fragment_begin>', /* glsl */ `
        vec3 worldN = inverseTransformDirection(normal, viewMatrix), worldV = normalize(cameraPosition - vWorld);
        float turn = ign(gl_FragCoord.xy) * 6.2832, cloth = vMask.y;
        float hull = arenaSunSoft(vWorld, turn, 0.0011);
        float own = fighterSunSoft(vWorld + worldN * 0.006, turn, 0.0005);
        float sunVisible = hull * own;
        ${lights}`)
      .replace('#include <lights_fragment_end>', /* glsl */ `#include <lights_fragment_end>
        {
          float nl = dot(worldN, sunDir), nv = clamp(dot(worldN, worldV), 0.0, 1.0);
          vec3 albedo = diffuseColor.rgb;
          float near = hull * max(own, fighterSunSoft(vWorld + worldN * 0.03 + sunDir * 0.02, turn, 0.0008));
          // Canvas is thin: where one layer stands between us and the sun, some of it comes through.
          vec3 q = (fighterLight * vec4(vWorld, 1.0)).xyz * 0.5 + 0.5;
          float gap = max(0.0, q.z - texture(fighterDepth, q.xy).r) * fighterSize.y;
          reflectedLight.directDiffuse += cloth * clamp(-nl, 0.0, 1.0) * exp(-gap * 28.0) * hull * albedo * albedo * sunColor * 0.42;
          // Rim: grazing light from the low sun behind, gone wherever the hull's shadow falls.
          float edge = pow(1.0 - nv, 3.2) * smoothstep(-0.35, 0.45, nl) * smoothstep(0.0, 0.9, dot(-worldV, sunDir));
          reflectedLight.directDiffuse += edge * near * sunColor * (albedo * 0.55 + mix(0.05, 0.09, cloth)) * 1.7;
          // Open sky behind the camera: a fifth of the sun, high on the left, broad enough to model a helmet.
          vec3 skyDir = normalize(vec3(-0.42, 0.62, 0.66)), hs = normalize(skyDir + worldV); float ns = dot(worldN, skyDir), soft = clamp((ns + 0.25) / 1.25, 0.0, 1.0);
          float open = mix(0.35, 1.0, texture2D(aoMap, vAoMapUv).r);
          reflectedLight.directDiffuse += albedo * (1.0 - metalnessFactor) * skyFill * soft * soft * open;
          reflectedLight.directSpecular += mix(vec3(0.04), albedo, metalnessFactor) * skyFill * open * lobe(max(sqrt(roughnessFactor), 0.35), clamp(dot(worldN, hs), 0.0, 1.0), max(nv, 0.05), clamp(ns, 0.0, 1.0)) * 2.2;
          // The lantern at the hip.
          vec3 toLamp = lamp - vWorld; float d2 = dot(toLamp, toLamp);
          reflectedLight.directDiffuse += albedo * lampColor * (clamp(dot(worldN, toLamp) / sqrt(d2 + 1e-4), 0.0, 1.0) * 0.8 + 0.1) * 0.055 / (0.012 + d2) * (1.0 - metalnessFactor * 0.6);
          // What burns behind the visor also lights the metal and cloth around it.
          vec3 toEmber = emberAt - vWorld; float e2 = dot(toEmber, toEmber), facing = clamp(dot(worldN, toEmber) / sqrt(e2 + 1e-4), 0.0, 1.0);
          reflectedLight.directDiffuse += albedo * ember * facing * 0.020 / (0.010 + e2) * smoothstep(0.012, 0.045, e2);      // It is inside, so it does not light the shell it shines out of.
          totalEmissiveRadiance += step(0.2, vMask.x) * ember * (4.2 + 1.6 * grain(vRest * 46.0 + vec3(0.0, -time * 2.2, 0.0))) + vec3(1.0, 0.35, 0.05) * hot * pow(1.0 - nv, 2.0) * 1.5;
        }`);
  };
  m.customProgramCacheKey = () => 'saltbell-fighter';
  return m;
}

/** The mane, as strand cards with two shifted highlights along the strand. It is set in the helmet at one end and trails behind the head at the other: `drift` says how far. */
export function hairMaterial(shared: Uniforms, coverage: boolean, drift: THREE.IUniform): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { ...shared, sunDir: { value: SUN }, drift },
    side: THREE.DoubleSide, alphaToCoverage: coverage,
    vertexShader: /* glsl */ `
      #include <common>
      #include <skinning_pars_vertex>
      attribute vec3 tint, along; uniform vec3 drift; uniform float time; varying vec3 vN, vT, vWorld, vC; varying vec2 vUv;
      void main() {
        #include <begin_vertex>
        #include <skinbase_vertex>
        #include <skinning_vertex>
        mat3 turn = mat3(1.0);
        #ifdef USE_SKINNING
          turn = mat3(bindMatrixInverse * (skinWeight.x * boneMatX + skinWeight.y * boneMatY + skinWeight.z * boneMatZ + skinWeight.w * boneMatW) * bindMatrix);
        #endif
        vN = normalize(mat3(modelMatrix) * turn * normal); vT = normalize(mat3(modelMatrix) * turn * along); vC = tint; vUv = uv;
        vWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;
        float k2 = tint.y * tint.y, w = time * 2.3 + tint.z * 6.28; vec3 push = drift * (0.75 + 0.5 * tint.z) + vec3(-0.62, 0.10, -0.80) * (0.030 + 0.022 * sin(time * 1.3 + tint.z * 2.0)) + vec3(sin(w * 1.7), 0.4 * sin(w * 2.3), cos(w)) * 0.012;
        // Strands swing, they do not stretch: whatever they move sideways they lose in reach.
        vec3 t0 = vT; vWorld += (push - t0 * (dot(push, t0) * 0.6 + dot(push, push) * 0.9)) * k2; vT = normalize(t0 + push * tint.y * 3.0);
        gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
      }`,
    fragmentShader: /* glsl */ `
      ${NOISE}${SHADOW}
      uniform vec3 sunDir, sunColor, skyFill, ambientUp, ambientDown;
      varying vec3 vN, vT, vWorld, vC; varying vec2 vUv;
      float band(vec3 t, vec3 h, float e) { float d = dot(t, h); return pow(sqrt(max(0.0, 1.0 - d * d)), e) * smoothstep(-1.0, 0.0, d); }
      void main() {
        float s = vUv.x * 8.0 * 8.0, id = floor(s) + floor(vC.z * 91.0) * 9.0, r = hash1(vec3(id, 3.0, 7.0)), across = abs(fract(s) - 0.5) * 2.0;
        float len = 0.60 + 0.40 * r, k = vUv.y;
        float a = (1.0 - smoothstep(0.50, 1.0, across * (0.70 + 0.7 * k))) * (1.0 - smoothstep(len - 0.14, len, k));
        // Once strands are finer than a pixel they are averaged instead of sampled, or they would sparkle.
        float small = smoothstep(2.0, 5.0, fwidth(s)); a = mix(a, 0.95 * (1.0 - smoothstep(0.62, 0.95, k)), small); r = mix(r, 0.5, small);
        ${coverage ? 'if (a < 0.08) discard;' : 'if (a < ign(gl_FragCoord.xy) * 0.8 + 0.1) discard;'}
        float white = smoothstep(0.26, 0.92, vC.x + (r - 0.5) * 0.75 + (vC.z - 0.5) * 0.18 * small);
        vec3 base = mix(mix(vec3(0.016, 0.013, 0.012), vec3(0.045, 0.036, 0.032), r), vec3(0.56, 0.54, 0.52), white) * mix(0.45, 1.0, smoothstep(0.0, 0.45, k));
        vec3 n = normalize(vN), t = normalize(vT + n * (r - 0.5) * 0.25), v = normalize(cameraPosition - vWorld), h = normalize(sunDir + v);
        float vis = arenaSunSoft(vWorld, 0.0, 0.0011) * fighterSunSoft(vWorld + n * 0.012 + sunDir * 0.016, ign(gl_FragCoord.xy) * 6.2832, 0.0010) * 0.65 + 0.35 * arenaSunSoft(vWorld, 0.0, 0.0011);      // Strands let some light by.
        float dif = clamp(dot(n, sunDir) * 0.6 + 0.4, 0.0, 1.0) * sqrt(max(0.0, 1.0 - pow(dot(t, sunDir), 2.0)));
        float through = pow(max(dot(-v, sunDir), 0.0), 4.0) * smoothstep(0.75, 0.15, dot(n, v));
        // The sky behind the camera is what models a figure turned away from the sun, so the hair takes it too.
        vec3 skyDir = normalize(vec3(-0.42, 0.62, 0.66)), hs = normalize(skyDir + v); float sky = clamp(dot(n, skyDir) * 0.6 + 0.4, 0.0, 1.0);
        vec3 c = base * mix(ambientDown, ambientUp, n.y * 0.5 + 0.5) * mix(0.45, 1.0, k);
        c += skyFill * (base * sky * sky * 0.85 + mix(0.035, 0.10, white) * band(normalize(t + n * 0.10), hs, 60.0) * k);
        c += sunColor * vis * (base * dif * 0.30 + vec3(0.034) * band(normalize(t + n * 0.10), h, 90.0) + base * 0.30 * band(normalize(t - n * 0.12), h, 22.0) + (base + 0.02) * through * 1.25);
        gl_FragColor = vec4(c, a);
      }`,
  });
}

const SKINNED = /* glsl */ `
  #include <common>
  #include <skinning_pars_vertex>
`;

/** Depth from the sun, for every light-space map. */
export function depthMaterial(): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    vertexShader: 'void main() { gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }',
    fragmentShader: 'void main() { gl_FragColor = vec4(gl_FragCoord.z); }',
  });
}

/** The same for a fighter, whose plates and bones move. */
export function shadeMaterial(plates: THREE.IUniform): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { plates }, side: THREE.DoubleSide,
    vertexShader: `${SKINNED}${PLATES} attribute vec3 _mask;
      void main() { vec3 transformed = plateAt(position, _mask.z);
        #include <skinbase_vertex>
        #include <skinning_vertex>
        gl_Position = projectionMatrix * viewMatrix * vec4(transformed, 1.0); }`,
    fragmentShader: 'void main() { gl_FragColor = vec4(gl_FragCoord.z); }',
  });
}

/** How far each point of a fighter has moved on screen since the last frame, from this frame's bones and the last one's. */
export function speedMaterial(plates: THREE.IUniform, bonesBefore: THREE.Texture, shared: Uniforms): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { plates, bonesBefore: { value: bonesBefore }, viewBefore: shared.viewBefore }, side: THREE.DoubleSide,
    vertexShader: `${SKINNED}${PLATES} attribute vec3 _mask; uniform highp sampler2D bonesBefore; uniform mat4 viewBefore; varying vec4 now, was;
      mat4 before(float i) { int s = textureSize(bonesBefore, 0).x, j = int(i) * 4, x = j % s, y = j / s; return mat4(texelFetch(bonesBefore, ivec2(x, y), 0), texelFetch(bonesBefore, ivec2(x + 1, y), 0), texelFetch(bonesBefore, ivec2(x + 2, y), 0), texelFetch(bonesBefore, ivec2(x + 3, y), 0)); }
      void main() { vec3 transformed = plateAt(position, _mask.z); vec4 old = vec4(transformed, 1.0);
        #include <skinbase_vertex>
        #include <skinning_vertex>
        old = skinWeight.x * before(skinIndex.x) * old + skinWeight.y * before(skinIndex.y) * old + skinWeight.z * before(skinIndex.z) * old + skinWeight.w * before(skinIndex.w) * old;
        now = projectionMatrix * viewMatrix * vec4(transformed, 1.0); was = viewBefore * vec4(old.xyz, 1.0); gl_Position = now; }`,
    fragmentShader: 'varying vec4 now, was; void main() { gl_FragColor = vec4((now.xy / now.w - was.xy / was.w) * 0.5, gl_FragCoord.z, 1.0); }',
  });
}
