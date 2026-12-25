import * as THREE from 'three';
import { SUN } from '../render/arena';
import type { Uniforms } from './arena';
import { NOISE, SHADOW, WIND } from './shaders';

export interface FighterTextures { color: THREE.Texture; orm: THREE.Texture; normal: THREE.Texture }

/**
 * One material for the whole figure. The mask on each vertex says what it is:
 * x = skin (1), eye (0.5) or lit glass (0.25); y = cloth; z = how far the wind may move it.
 */
export function fighterMaterial(tex: FighterTextures, shared: Uniforms): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ map: tex.color, normalMap: tex.normal, roughnessMap: tex.orm, metalnessMap: tex.orm, aoMap: tex.orm, metalness: 1, roughness: 1, aoMapIntensity: 0.8, envMapIntensity: 1.9, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, { sunDir: { value: SUN } });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\n${WIND}\nattribute vec3 _mask; varying vec3 vMask, vWorld;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        transformed += windAt(position, _mask.z * _mask.z * 0.035);
        transformed.y += sin(time * 1.5) * 0.0022 * smoothstep(0.95, 1.25, position.y);   // Breathing.
        vMask = _mask; vWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;`);
    const lights = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= sunVisible;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\n${NOISE}\n${SHADOW}\nuniform vec3 sunDir, sunColor, skyFill, lamp, lampColor; varying vec3 vMask, vWorld;
        float grain(vec3 p) {
          vec3 i = floor(p), f = p - i; f *= f * (3.0 - 2.0 * f);
          return mix(mix(mix(hash1(i), hash1(i + vec3(1, 0, 0)), f.x), mix(hash1(i + vec3(0, 1, 0)), hash1(i + vec3(1, 1, 0)), f.x), f.y),
                     mix(mix(hash1(i + vec3(0, 0, 1)), hash1(i + vec3(1, 0, 1)), f.x), mix(hash1(i + vec3(0, 1, 1)), hash1(i + vec3(1, 1, 1)), f.x), f.y), f.z);
        }
        float pore(vec3 p) { float a = grain(p * 1500.0), b = grain(p * 640.0 + 9.0); return 0.6 * a * a + 0.4 * b; }
        float lobe(float a, float nh, float nv, float nl) { float a2 = a * a * a * a, d = nh * nh * (a2 - 1.0) + 1.0, k = a * a * 0.5; return a2 / (12.566 * d * d * mix(nv, 1.0, k) * mix(nl, 1.0, k) + 1e-5) * nl; }`)
      .replace('#include <normal_fragment_maps>', /* glsl */ `#include <normal_fragment_maps>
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
          reflectedLight.directDiffuse += albedo * (1.0 - metalnessFactor) * skyFill * (soft * soft + skin * vec3(0.10, 0.03, 0.02) * (1.0 - soft)) * open;
          reflectedLight.directSpecular += mix(vec3(0.04), albedo, metalnessFactor) * skyFill * open * (1.0 + skin * 1.2) * lobe(mix(max(sqrt(roughnessFactor), 0.35), 0.24, eye), clamp(dot(worldN, hs), 0.0, 1.0), max(nv, 0.05), clamp(ns, 0.0, 1.0)) * 2.2;
          // The lantern at the hip.
          vec3 toLamp = lamp - vWorld; float d2 = dot(toLamp, toLamp);
          reflectedLight.directDiffuse += albedo * lampColor * (clamp(dot(worldN, toLamp) / sqrt(d2 + 1e-4), 0.0, 1.0) * 0.8 + 0.1) * 0.055 / (0.012 + d2) * (1.0 - metalnessFactor * 0.6);
          totalEmissiveRadiance += (step(0.2, vMask.x) - step(0.4, vMask.x)) * lampColor * 5.0;
        }`);
  };
  m.customProgramCacheKey = () => 'saltbell-fighter';
  return m;
}

/** Cropped hair as strand cards: two shifted highlights along the strand, copper going white at the temples. */
export function hairMaterial(shared: Uniforms, coverage: boolean): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { ...shared, sunDir: { value: SUN } },
    side: THREE.DoubleSide, alphaToCoverage: coverage,
    vertexShader: /* glsl */ `
      ${WIND}
      attribute vec3 color, along; varying vec3 vN, vT, vWorld, vC; varying vec2 vUv;
      void main() {
        vec3 p = position + windAt(position, color.y * color.y * 0.002); p.y += sin(time * 1.5) * 0.0022;
        vN = normalize(mat3(modelMatrix) * normal); vT = mat3(modelMatrix) * along; vC = color; vUv = uv;
        vWorld = (modelMatrix * vec4(p, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
      }`,
    fragmentShader: /* glsl */ `
      ${NOISE}${SHADOW}
      uniform vec3 sunDir, sunColor, ambientUp, ambientDown;
      varying vec3 vN, vT, vWorld, vC; varying vec2 vUv;
      float band(vec3 t, vec3 h, float e) { float d = dot(t, h); return pow(sqrt(max(0.0, 1.0 - d * d)), e) * smoothstep(-1.0, 0.0, d); }
      void main() {
        float s = vUv.x * 8.0 * 6.0, id = floor(s) + floor(vC.z * 91.0) * 7.0, r = hash1(vec3(id, 3.0, 7.0)), across = abs(fract(s) - 0.5) * 2.0;
        float len = 0.62 + 0.38 * r, k = vUv.y;
        float a = (1.0 - smoothstep(0.55, 1.0, across * (0.75 + 0.6 * k))) * (1.0 - smoothstep(len - 0.12, len, k));
        ${coverage ? 'if (a < 0.08) discard;' : 'if (a < ign(gl_FragCoord.xy) * 0.8 + 0.1) discard;'}
        float white = smoothstep(0.30, 0.75, vC.x + (r - 0.5) * 0.55);
        vec3 base = mix(mix(vec3(0.115, 0.034, 0.012), vec3(0.27, 0.088, 0.030), r), vec3(0.50, 0.46, 0.42), white) * mix(0.45, 1.0, k);
        vec3 n = normalize(vN), t = normalize(vT + n * (r - 0.5) * 0.25), v = normalize(cameraPosition - vWorld), h = normalize(sunDir + v);
        float vis = arenaSunSoft(vWorld, 0.0, 0.0011) * fighterSunSoft(vWorld + n * 0.012 + sunDir * 0.012, ign(gl_FragCoord.xy) * 6.2832, 0.0010);
        float dif = clamp(dot(n, sunDir) * 0.6 + 0.4, 0.0, 1.0) * sqrt(max(0.0, 1.0 - pow(dot(t, sunDir), 2.0)));
        float through = pow(max(dot(-v, sunDir), 0.0), 4.0) * smoothstep(0.75, 0.15, dot(n, v));
        vec3 c = base * mix(ambientDown, ambientUp, n.y * 0.5 + 0.5) * mix(0.55, 1.0, k);
        c += sunColor * vis * (base * dif * 0.32 + vec3(0.030) * band(normalize(t + n * 0.10), h, 90.0) + base * 0.35 * band(normalize(t - n * 0.12), h, 22.0) + base * through * 1.5);
        gl_FragColor = vec4(c, a);
      }`,
  });
}

/** Position only, moved by the same wind, for every light-space map. */
export function depthMaterial(shared: Uniforms): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { time: shared.time }, side: THREE.DoubleSide,
    vertexShader: `${WIND} attribute vec3 _mask; void main() { vec3 p = position + windAt(position, _mask.z * _mask.z * 0.035); gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(p, 1.0); }`,
    fragmentShader: 'void main() { gl_FragColor = vec4(gl_FragCoord.z); }',
  });
}
