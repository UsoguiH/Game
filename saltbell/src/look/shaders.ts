/** GLSL shared by the look: noise, light-space shadows, encoded render lookups and the wind. */

export const NOISE = /* glsl */ `
  float hash1(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
  vec2 vogel(int i, int n, float phi) { float r = sqrt((float(i) + 0.5) / float(n)), a = float(i) * 2.39996323 + phi; return r * vec2(cos(a), sin(a)); }
`;

/**
 * Two maps from the sun: the arena once (wide, never changes) and the fighters every frame (fitted to the circle).
 * They are kept apart because the arena's own shadows are already in its render.
 */
export const SHADOW = /* glsl */ `
  uniform highp sampler2DShadow arenaMap;
  uniform highp sampler2DShadow fighterMap;
  uniform highp sampler2D fighterDepth;
  uniform mat4 arenaLight, fighterLight;
  uniform vec2 fighterSize;       // Width of the fighter map in metres, and its depth range.
  float inside(vec3 s) { return step(0.0, s.x) * step(s.x, 1.0) * step(0.0, s.y) * step(s.y, 1.0) * step(s.z, 1.0); }
  float arenaSun(vec3 p) {
    vec3 s = (arenaLight * vec4(p, 1.0)).xyz * 0.5 + 0.5;
    return mix(1.0, texture(arenaMap, vec3(s.xy, s.z - 0.0012)), inside(s));
  }
  float arenaSunSoft(vec3 p, float phi, float radius) {
    vec3 s = (arenaLight * vec4(p, 1.0)).xyz * 0.5 + 0.5; float v = 0.0;
    for (int i = 0; i < 8; i++) v += texture(arenaMap, vec3(s.xy + vogel(i, 8, phi) * radius, s.z - 0.0014));
    return mix(1.0, v / 8.0, inside(s));
  }
  float fighterSun(vec3 p) {
    vec3 s = (fighterLight * vec4(p, 1.0)).xyz * 0.5 + 0.5;
    return mix(1.0, texture(fighterMap, vec3(s.xy, s.z - 0.0004)), inside(s));
  }
  // Soft shadow that widens with the distance between the caster and the surface.
  float fighterSunSoft(vec3 p, float phi, float bias) {
    vec3 s = (fighterLight * vec4(p, 1.0)).xyz * 0.5 + 0.5;
    if (inside(s) < 0.5) return 1.0;
    float gap = 0.0, n = 0.0;
    for (int i = 0; i < 8; i++) {
      float d = texture(fighterDepth, s.xy + vogel(i, 8, phi) * 0.09 / fighterSize.x).r;
      if (d < s.z - bias) { gap += s.z - d; n += 1.0; }
    }
    if (n < 0.5) return 1.0;
    float r = clamp(gap / n * fighterSize.y * 0.018, 0.004, 0.16) / fighterSize.x, v = 0.0;
    for (int i = 0; i < 16; i++) v += texture(fighterMap, vec3(s.xy + vogel(i, 16, phi) * r, s.z - bias));
    return v / 16.0;
  }
`;

/** The renders are stored as WebP in a perceptual curve; these undo it. Keep in step with blender/pack.py. */
export const DECODE = /* glsl */ `
  vec3 undo(vec3 c, float range) { return pow(c, vec3(2.6)) * range; }
`;
export const RANGE = { sun: 8, fill: 3, env: 6 };

export const WIND = /* glsl */ `
  uniform float time;
  vec3 windAt(vec3 p, float amount) {
    float gust = 0.6 + 0.4 * sin(time * 0.7 + p.x * 0.4);
    vec3 w = vec3(-0.62, 0.0, -0.80) * (sin(time * 2.1 + p.y * 5.0 + p.x * 4.0) * 0.6 + sin(time * 3.7 + p.z * 7.0 + p.y * 3.0) * 0.4);
    return w * gust * amount + vec3(0.8, 0.0, -0.6) * sin(time * 1.6 + p.y * 6.0 + p.z * 5.0) * gust * amount * 0.5;
  }
`;

export const QUAD = /* glsl */ `varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }`;

/** World position from the depth buffer. */
export const DEPTH = /* glsl */ `
  uniform highp sampler2D depthMap;
  uniform mat4 unproject;
  uniform vec3 eye;
  uniform vec2 nearFar;
  float linearDepth(float d) { return nearFar.x * nearFar.y / (nearFar.y - d * (nearFar.y - nearFar.x)); }
  float depthAt(vec2 uv) { return linearDepth(texture(depthMap, uv).r); }
  vec3 worldAt(vec2 uv, float d) { vec4 p = unproject * vec4(vec3(uv, d) * 2.0 - 1.0, 1.0); return p.xyz / p.w; }
`;

/** Shared by everything that draws a fighter: loose plates hang off, torn ones are gone. The plate a point belongs to is in mask.z. */
export const PLATES = /* glsl */ `
  uniform vec4 plates[3];
  vec3 plateAt(vec3 p, float which) { if (which < 0.5) return p; vec4 q = plates[int(which + 0.5) - 1]; return q.w < 0.5 ? vec3(0.0) : p + q.xyz; }
`;
