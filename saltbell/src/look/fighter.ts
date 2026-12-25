import * as THREE from 'three';
import { SUN } from '../render/arena';
import type { Uniforms } from './arena';
import { NOISE, PLATES, SHADOW } from './shaders';

export interface FighterTextures { color: THREE.Texture; orm: THREE.Texture; normal: THREE.Texture }

/**
 * One material for the whole figure. The mask on each vertex says what it is:
 * x = skin (1), eye (0.5) or lit glass (0.25); y = cloth; z = which armour plate it belongs to, if any.
 */
export function fighterMaterial(tex: FighterTextures, shared: Uniforms, own: { plates: THREE.IUniform; hot: THREE.IUniform }): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ map: tex.color, normalMap: tex.normal, roughnessMap: tex.orm, metalnessMap: tex.orm, aoMap: tex.orm, metalness: 1, roughness: 1, aoMapIntensity: 0.8, envMapIntensity: 1.9, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, own, { sunDir: { value: SUN } });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\n${PLATES}\nattribute vec3 _mask; varying vec3 vMask, vWorld;`)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = plateAt(transformed, _mask.z); vMask = _mask;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;');       // After skinning.
    const lights = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= sunVisible;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\n${NOISE}\n${SHADOW}\nuniform vec3 sunDir, sunColor, skyFill, lamp, lampColor; uniform float hot; varying vec3 vMask, vWorld;
        float grain(vec3 p) {
          vec3 i = floor(p), f = p - i; f *= f * (3.0 - 2.0 * f);
          return mix(mix(mix(hash1(i), hash1(i + vec3(1, 0, 0)), f.x), mix(hash1(i + vec3(0, 1, 0)), hash1(i + vec3(1, 1, 0)), f.x), f.y),
                     mix(mix(hash1(i + vec3(0, 0, 1)), hash1(i + vec3(1, 0, 1)), f.x), mix(hash1(i + vec3(0, 1, 1)), hash1(i + vec3(1, 1, 1)), f.x), f.y), f.z);
        }
        float pore(vec3 p) { float a = grain(p * 1500.0), b = grain(p * 640.0 + 9.0); return 0.6 * a * a + 0.4 * b; }
        float lobe(float a, float nh, float nv, float nl) { float a2 = a * a * a * a, d = nh * nh * (a2 - 1.0) + 1.0, k = a * a * 0.5; return a2 / (12.566 * d * d * mix(nv, 1.0, k) * mix(nl, 1.0, k) + 1e-5) * nl; }`)
      .replace('#include <normal_fragment_maps>', /* glsl */ `#include <normal_fragment_maps>
        // Weathered skin, not sunburn: the evening light is red enough already.
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(dot(diffuseColor.rgb, vec3(0.30, 0.59, 0.11))) * vec3(1.06, 1.0, 0.93), diffuseColor.rgb, 0.42), step(0.75, vMask.x));
        // Pores: too fine for the texture, so they are made here and fade once they would shimmer.
        float fine = step(0.75, vMask.x) * (1.0 - smoothstep(0.00022, 0.0009, length(fwidth(vWorld))));
        if (fine > 0.01) {
          vec3 q = vWorld; float h = 0.00025, o = pore(q);
          vec3 g = vec3(pore(q + vec3(h, 0, 0)), pore(q + vec3(0, h, 0)), pore(q + vec3(0, 0, h))) - o;
          normal = normalize(normal - (viewMatrix * vec4(g, 0.0)).xyz * fine * 0.85);
          roughnessFactor = clamp(roughnessFactor + (o - 0.4) * 0.30 * fine, 0.2, 1.0);
          diffuseColor.rgb *= 1.0 + (grain(q * 210.0) - 0.5) * 0.14 * fine + (grain(q * 55.0) - 0.5) * 0.12;
        }`)
      .replace('#include <lights_fragment_begin>', /* glsl */ `
        vec3 worldN = inverseTransformDirection(normal, viewMatrix), worldV = normalize(cameraPosition - vWorld);
        float turn = ign(gl_FragCoord.xy) * 6.2832, skin = step(0.75, vMask.x), cloth = vMask.y;
        float hull = arenaSunSoft(vWorld, turn, 0.0011);
        float own = fighterSunSoft(vWorld + worldN * 0.006, turn, 0.0005);
        float sunVisible = hull * own;
        ${lights}`)
      // The bake leaves the eyes black under the lids, so they get a fixed share of the sky.
      .replace('#include <aomap_fragment>', THREE.ShaderChunk.aomap_fragment.replace('( texture2D( aoMap, vAoMapUv ).r - 1.0 )', '( mix(texture2D( aoMap, vAoMapUv ).r, 0.62, step(0.4, vMask.x) * step(vMask.x, 0.6)) - 1.0 )'))
      .replace('#include <lights_fragment_end>', /* glsl */ `#include <lights_fragment_end>
        {
          float nl = dot(worldN, sunDir), nv = clamp(dot(worldN, worldV), 0.0, 1.0);
          vec3 albedo = diffuseColor.rgb;
          // Skin: light bleeds a little past the shadow line, red furthest, and oil gives a second, tighter highlight.
          vec3 wrapped = clamp((vec3(nl) + vec3(0.50, 0.24, 0.16)) / (1.0 + vec3(0.50, 0.24, 0.16)), 0.0, 1.0) - clamp(nl, 0.0, 1.0);
          float near = hull * max(own, fighterSunSoft(vWorld + worldN * 0.03 + sunDir * 0.02, turn, 0.0008));
          reflectedLight.directDiffuse += skin * wrapped * albedo * sunColor * near * 0.32;
          vec3 h = normalize(sunDir + worldV); float nh = clamp(dot(worldN, h), 0.0, 1.0);
          reflectedLight.directSpecular += skin * sunColor * sunVisible * 0.028 * lobe(0.52, nh, max(nv, 0.05), clamp(nl, 0.0, 1.0));
          // Canvas is thin: where one layer stands between us and the sun, some of it comes through.
          vec3 q = (fighterLight * vec4(vWorld, 1.0)).xyz * 0.5 + 0.5;
          float gap = max(0.0, q.z - texture(fighterDepth, q.xy).r) * fighterSize.y;
          reflectedLight.directDiffuse += cloth * clamp(-nl, 0.0, 1.0) * exp(-gap * 28.0) * hull * albedo * albedo * sunColor * 0.42;
          // Rim: grazing light from the low sun behind, gone wherever the hull's shadow falls.
          float edge = pow(1.0 - nv, 3.2) * smoothstep(-0.35, 0.45, nl) * smoothstep(0.0, 0.9, dot(-worldV, sunDir));
          reflectedLight.directDiffuse += edge * near * sunColor * (albedo * 0.55 + mix(0.05, 0.09, cloth)) * 1.7;
          // Open sky behind the camera: a fifth of the sun, high on the left, broad enough to model a face.
          vec3 skyDir = normalize(vec3(-0.42, 0.62, 0.66)), hs = normalize(skyDir + worldV); float ns = dot(worldN, skyDir), soft = clamp((ns + 0.25) / 1.25, 0.0, 1.0);
          float eye = step(0.4, vMask.x) * step(vMask.x, 0.6), open = mix(0.35, 1.0, max(eye, texture2D(aoMap, vAoMapUv).r));
          reflectedLight.directDiffuse += albedo * (1.0 - metalnessFactor) * skyFill * (soft * soft + skin * vec3(0.06, 0.03, 0.022) * (1.0 - soft)) * open;
          reflectedLight.directSpecular += mix(vec3(0.04), albedo, metalnessFactor) * skyFill * open * (1.0 + skin * 1.2) * lobe(mix(max(sqrt(roughnessFactor), 0.35), 0.24, eye), clamp(dot(worldN, hs), 0.0, 1.0), max(nv, 0.05), clamp(ns, 0.0, 1.0)) * 2.2;
          // The lantern at the hip.
          vec3 toLamp = lamp - vWorld; float d2 = dot(toLamp, toLamp);
          reflectedLight.directDiffuse += albedo * lampColor * (clamp(dot(worldN, toLamp) / sqrt(d2 + 1e-4), 0.0, 1.0) * 0.8 + 0.1) * 0.055 / (0.012 + d2) * (1.0 - metalnessFactor * 0.6);
          totalEmissiveRadiance += (step(0.2, vMask.x) - step(0.4, vMask.x)) * lampColor * 5.0 + vec3(1.0, 0.35, 0.05) * hot * pow(1.0 - nv, 2.0) * 1.5;
        }`);
  };
  m.customProgramCacheKey = () => 'saltbell-fighter';
  return m;
}

/** Hair and beard as strand cards: two shifted highlights along the strand, near-black at the root of the brows and silver at the crown. */
export function hairMaterial(shared: Uniforms, coverage: boolean): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { ...shared, sunDir: { value: SUN } },
    side: THREE.DoubleSide, alphaToCoverage: coverage,
    vertexShader: /* glsl */ `
      #include <common>
      #include <morphtarget_pars_vertex>
      #include <skinning_pars_vertex>
      attribute vec3 tint, along; varying vec3 vN, vT, vWorld, vC; varying vec2 vUv;
      void main() {
        #include <morphinstance_vertex>
        #include <begin_vertex>
        #include <morphtarget_vertex>
        #include <skinbase_vertex>
        #include <skinning_vertex>
        mat3 turn = mat3(1.0);
        #ifdef USE_SKINNING
          turn = mat3(bindMatrixInverse * (skinWeight.x * boneMatX + skinWeight.y * boneMatY + skinWeight.z * boneMatZ + skinWeight.w * boneMatW) * bindMatrix);
        #endif
        vN = normalize(mat3(modelMatrix) * turn * normal); vT = normalize(mat3(modelMatrix) * turn * along); vC = tint; vUv = uv;
        vWorld = (modelMatrix * vec4(transformed, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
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
        float small = smoothstep(0.35, 1.1, fwidth(s)); a = mix(a, 0.95 * (1.0 - smoothstep(0.62, 0.95, k)), small); r = mix(r, 0.5, small);
        ${coverage ? 'if (a < 0.08) discard;' : 'if (a < ign(gl_FragCoord.xy) * 0.8 + 0.1) discard;'}
        float white = smoothstep(0.26, 0.92, vC.x + (r - 0.5) * 0.75 + (vC.z - 0.5) * 0.18 * small);
        vec3 base = mix(mix(vec3(0.016, 0.013, 0.012), vec3(0.045, 0.036, 0.032), r), vec3(0.40, 0.385, 0.38), white) * mix(0.30, 1.0, smoothstep(0.0, 0.55, k));
        vec3 n = normalize(vN), t = normalize(vT + n * (r - 0.5) * 0.25), v = normalize(cameraPosition - vWorld), h = normalize(sunDir + v);
        float vis = arenaSunSoft(vWorld, 0.0, 0.0011) * fighterSunSoft(vWorld + n * 0.012 + sunDir * 0.016, ign(gl_FragCoord.xy) * 6.2832, 0.0010);
        float dif = clamp(dot(n, sunDir) * 0.6 + 0.4, 0.0, 1.0) * sqrt(max(0.0, 1.0 - pow(dot(t, sunDir), 2.0)));
        float through = pow(max(dot(-v, sunDir), 0.0), 4.0) * smoothstep(0.75, 0.15, dot(n, v));
        // The sky behind the camera is what models a face turned away from the sun, so the hair takes it too.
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
