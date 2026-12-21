// Static level geometry: boxes, tubes and ribbons with metre-scaled UVs, merged per material; instanced props; colliders; lamps.
import * as THREE from 'three';
import { mergeGeometries } from '../vendor/utils/BufferGeometryUtils.js';
import { patch, U, FOGGLSL } from './engine.js';
import { TEX, PROPS } from './assets.js';

// tex, tile size (m), tint, extra
const M = {
  floorHall: ['hangar_concrete_floor', 4, [1.75, 1.5, 1.28], { wet: .95, macro: .5, sat: .7, ns: .7 }],
  floorDam: ['concrete_floor_damaged_01', 4.5, [1.25, 1.13, 1.0], { wet: 1.0, macro: .5, sat: .6, ns: .9 }],
  ground: ['damp_sand', 4.2, [.72, .62, .57], { ground: 1, macro: .8, sat: .55, ns: .55 }],
  mud: ['brown_mud', 3.4, [1.25, 1.02, .84], { wet: .62, macro: .6, sat: .8, ns: 1.1 }],
  sand: ['damp_sand', 3, [1.12, .98, 1.0], { ground: 1, macro: .4, sat: .62, ns: .55 }],
  conc: ['concrete_wall_006', 4, [1.15, 1.03, .9], { macro: .8, dust: .6, sat: .8 }],
  cast: ['hangar_concrete_floor', 3.2, [3.5, 3.0, 2.5], { macro: .7, dust: .5, sat: .6, ns: .6 }],
  block: ['concrete_wall_004', 2.6, [.78, .68, .56], { macro: .8, dust: .6, sat: .7 }],
  plaster: ['plastered_wall_04', 3.5, [1.7, 1.46, 1.18], { macro: .9, dust: .7 }],
  corr: ['worn_corrugated_iron', 2, [1.15, .98, .82], { macro: .8, dust: .5, sat: .5, metal: .35 }],
  corrRed: ['rusty_painted_metal', 2.2, [1.2, 1.0, .85], { macro: .7, dust: .5, sat: .85, metal: .2 }],
  corrGreen: ['factory_wall', 2.2, [1.05, .95, .82], { macro: .8, dust: .5, sat: .45, metal: .2 }],
  rust: ['rusty_metal_02', 2.2, [.40, .32, .30], { macro: .7, dust: .4, sat: .75, metal: .3 }],
  sheet: ['rusty_metal_sheet', 2.4, [.62, .56, .5], { macro: .7, dust: .5, sat: .75, metal: .4 }],
  plate: ['metal_plate', 1.4, [1.5, 1.25, 1.1], { macro: .6, dust: .5, sat: .35, metal: .6 }],
  steel: ['green_metal_rust', 1.6, [.95, .82, .72], { macro: .5, dust: .4, sat: .25, metal: .55 }],
  yellow: ['green_metal_rust', 1.6, [3.9, 2.15, .55], { macro: .7, dust: .5, sat: 0, metal: .2 }],
  redp: ['green_metal_rust', 1.6, [2.2, .55, .32], { macro: .7, dust: .5, sat: 0, metal: .15 }],
  plank: ['weathered_planks', 2, [1.25, 1.0, .8], { macro: .7, dust: .6, sat: .8 }],
  plank2: ['old_planks_02', 2, [1.35, 1.1, .86], { macro: .7, dust: .6, sat: .8 }],
  cloth: ['hessian_230', 1.1, [1.5, 1.4, 1.35], { macro: .5, dust: .15, sat: .3, side: 2 }],
  rubble: ['rubble', 2, [.62, .5, .4], { macro: .8, dust: .7 }],
};
const cache = {};
export function mat(n) {
  if (cache[n]) return cache[n]; const [t, tile, c, o] = M[n], T = TEX[t], clone = x => { const q = x.clone(); q.repeat.set(1 / tile, 1 / tile); q.needsUpdate = true; return q; };
  const m = new THREE.MeshStandardMaterial({ map: clone(T.d), normalMap: clone(T.n), color: new THREE.Color(...c), roughness: 1, metalness: o.metal || 0, vertexColors: true, side: o.side ? THREE.DoubleSide : THREE.FrontSide }); m.normalScale.setScalar(o.ns || 1);
  return cache[n] = patch(m, { env: 1, h: T.h, ...o });
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3();
export class Kit {
  constructor(scene) { this.scene = scene; this.g = new THREE.Group(); scene.add(this.g); this.by = {}; this.inst = {}; this.col = []; this.lamps = []; this.glows = []; this.shafts = []; this.signs = []; this.CH = 34; }
  put(m, g, x, y, z, ry = 0, rx = 0, rz = 0, c, noShadow) {
    const n = g.attributes.position.count, C = new Float32Array(n * 3); c = c || [1, 1, 1]; for (let i = 0; i < n; i++) C.set(c, i * 3); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); if (!g.index) g.setIndex([...Array(n).keys()]);
    g.applyMatrix4(_m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz, 'YXZ')), _s.set(1, 1, 1))); const k = m + '|' + Math.floor(-z / this.CH) + (noShadow ? '|n' : ''); (this.by[k] ||= []).push(g); return g;
  }
  box(m, w, h, d, x, y, z, ry, o = {}) { const g = new THREE.BoxGeometry(w, h, d), u = g.attributes.uv, D = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]], ox = (x * 1.37 + z * .73) % 1 * 5; for (let i = 0; i < 24; i++) { const f = i / 4 | 0; let a = u.getX(i) * D[f][0], b = u.getY(i) * D[f][1]; if (o.rot) [a, b] = [b, a]; u.setXY(i, a + ox, b + ox * .5); } return this.put(m, g, x, y + (o.c ? 0 : h / 2), z, ry, o.rx, o.rz, o.col, o.ns); }
  cyl(m, r0, r1, h, x, y, z, o = {}) { const g = new THREE.CylinderGeometry(r1, r0, h, o.seg || 14, 1, !!o.open, o.a0 || 0, o.a1 || Math.PI * 2), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * Math.PI * 2 * Math.max(r0, r1), u.getY(i) * h); return this.put(m, g, x, y + (o.c ? 0 : h / 2), z, o.ry, o.rx, o.rz, o.col, o.ns); }
  torus(m, R, r, x, y, z, o = {}) { const g = new THREE.TorusGeometry(R, r, o.rs || 8, o.seg || 28, o.arc || Math.PI * 2), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 6.28 * R, u.getY(i) * 6.28 * r); return this.put(m, g, x, y, z, o.ry, o.rx, o.rz, o.col, o.ns); }
  pipe(m, pts, r, o = {}) { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), !!o.closed, 'catmullrom', o.t ?? .2), L = c.getLength(), g = new THREE.TubeGeometry(c, o.n || Math.max(4, pts.length * 6), r, o.seg || 10, !!o.closed), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * L, u.getY(i) * 6.28 * r); return this.put(m, g, 0, 0, 0, 0, 0, 0, o.col, o.ns); }
  cable(a, b, sag = 1, r = .014) { const p = []; for (let i = 0; i <= 8; i++) { const t = i / 8; p.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]); } this.pipe('steel', p, r, { n: 10, seg: 3, col: [.12, .1, .09], ns: 1 }); return p; }
  /** quad grid following fn(u,v)->[x,y,z] */
  sheet(m, fn, nu, nv, uw, vh, o = {}) { const g = new THREE.PlaneGeometry(1, 1, nu, nv), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { const a = u.getX(i), b = 1 - u.getY(i); p.setXYZ(i, ...fn(a, b)); u.setXY(i, a * uw, b * vh); } if (o.flip) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; } } g.computeVertexNormals(); return this.put(m, g, 0, 0, 0, 0, 0, 0, o.col, o.ns); }
  prop(n, x, y, z, ry = 0, s = 1, o = {}) { const S = Array.isArray(s) ? s : [s, s, s]; (this.inst[n] ||= []).push({ m: new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(o.rx || 0, ry, o.rz || 0, 'YXZ')), new THREE.Vector3(...S)), x, z, c: o.col }); if (o.r !== 0 && y < 1) { const z_ = PROPS[n].size; o.r ? this.circ(x, z, o.r) : this.obb(x, z, z_.x * S[0] / 2, z_.z * S[2] / 2, ry); } }
  circ(x, z, r) { this.col.push({ x, z, r }); }
  obb(x, z, hx, hz, ry = 0) { this.col.push({ x, z, hx, hz, c: Math.cos(ry), s: Math.sin(ry), r: 0 }); }
  lamp(x, y, z, c = [1, .72, .42], I = 1, R = 6, gl = 1) { this.lamps.push({ x, y, z, c, I, R }); if (gl) this.glows.push([x, y, z, c, gl]); }
  bulb(x, y, z, r, c) { const g = new THREE.SphereGeometry(r, 10, 8); this.emis(g, x, y, z, c); }
  emis(g, x, y, z, c, ry = 0) { const n = g.attributes.position.count, C = new Float32Array(n * 3); for (let i = 0; i < n; i++) C.set(c, i * 3); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.applyMatrix4(_m.makeRotationY(ry).setPosition(x, y, z)); (this.em ||= []).push(g); }
  /** lit window: hot panel with muntins, faces +normal at ry */
  window(x, y, z, w, h, ry, c = [5.2, 3.3, 1.55], fr = 'rust', nx = 3, ny = 3) { const g = new THREE.PlaneGeometry(w, h, 1, 4), p = g.attributes.position; g.deleteAttribute('normal'); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(p.count * 3), 3)); this.emis(g, x, y, z, c, ry); const s = Math.sin(ry), k = Math.cos(ry), f = (a, b, ww, hh, d = .07) => this.box(fr, ww, hh, d, x + k * a + s * .03, y + b, z - s * a + k * .03, ry, { c: 1, ns: 1 }); for (let i = 0; i <= nx; i++) f(-w / 2 + w * i / nx, 0, i % nx ? .045 : .13, h); for (let i = 0; i <= ny; i++) f(0, -h / 2 + h * i / ny, w + .12, i % ny ? .045 : .13); }
  sign(text, x, y, z, w, h, ry, bg = '#6e1f18', fg = '#e6cfa6', o = {}) { this.signs.push({ text, x, y, z, w, h, ry, bg, fg, ...o }); }
  build(far) {
    for (const k in this.by) { const [m, , n] = k.split('|'); const g = mergeGeometries(this.by[k].map(a => { for (const t of Object.keys(a.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(t)) a.deleteAttribute(t); return a; })); const me = new THREE.Mesh(g, mat(m)); me.castShadow = !n && !/floor|ground|mud|sand/.test(m); me.receiveShadow = true; me.matrixAutoUpdate = false; this.g.add(me); }
    if (this.em) { const me = new THREE.Mesh(mergeGeometries(this.em), patch(new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }))); this.g.add(me); }
    this.im = []; for (const n in this.inst) { const L = this.inst[n]; for (const p of PROPS[n].parts) { const im = new THREE.InstancedMesh(p.g, p.m, L.length); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; if (L.some(l => l.c)) L.forEach((l, i) => im.setColorAt(i, new THREE.Color(...(l.c || [1, 1, 1])))); this.g.add(im); this.im.push({ im, L }); } }
    this.lampMap(); this.fxGlow(); this.fxShafts(); this.fxSigns(); this.cull(new THREE.Vector3(), new THREE.Vector3(0, 0, -1), far, true);
  }
  cull(p, d, far = 70) { for (const { im, L } of this.im) { let k = 0; for (const l of L) { const x = l.x - p.x, z = l.z - p.z, q = x * x + z * z; if (q < 196 || (q < far * far && (x * d.x + z * d.z) > Math.sqrt(q) * .35)) { im.setMatrixAt(k, l.m); if (im.instanceColor) im.setColorAt(k, _c.setRGB(...(l.c || [1, 1, 1]))); k++; } } im.count = k; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; } }
  lampMap() {
    const L = this.lamps; let x0 = -20, x1 = 20, z0 = -10, z1 = 10; for (const l of L) { x0 = Math.min(x0, l.x - l.R); x1 = Math.max(x1, l.x + l.R); z0 = Math.min(z0, l.z - l.R); z1 = Math.max(z1, l.z + l.R); } const st = .75, w = Math.ceil((x1 - x0) / st), h = Math.ceil((z1 - z0) / st), D = new Uint16Array(w * h * 4), A = new Float32Array(w * h * 3);
    for (const l of L) { const a = Math.max(0, (l.x - l.R - x0) / st | 0), b = Math.min(w - 1, (l.x + l.R - x0) / st | 0), c = Math.max(0, (l.z - l.R - z0) / st | 0), d = Math.min(h - 1, (l.z + l.R - z0) / st | 0); for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) { const dx = x0 + (i + .5) * st - l.x, dz = z0 + (j + .5) * st - l.z, r = Math.hypot(dx, dz) / l.R; if (r > 1) continue; const f = l.I * (1 - r * r) ** 2 / (1 + r * r * 5); for (let k = 0; k < 3; k++) A[(j * w + i) * 3 + k] += l.c[k] * f; } }
    for (let i = 0; i < w * h; i++) { for (let k = 0; k < 3; k++) D[i * 4 + k] = THREE.DataUtils.toHalfFloat(A[i * 3 + k]); D[i * 4 + 3] = 15360; } U.uLamp.value?.dispose(); const t = new THREE.DataTexture(D, w, h, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uLamp.value = t; U.uLampR.value.set(x0, z0, 1 / (w * st), 1 / (h * st));
  }
  fxGlow() {
    if (!this.glows.length) return; const n = this.glows.length, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.glows.flatMap(l => l.slice(0, 3)), 3)); g.setAttribute('c', new THREE.Float32BufferAttribute(this.glows.flatMap(l => l[3]), 3)); g.setAttribute('s', new THREE.Float32BufferAttribute(this.glows.map(l => l[4]), 1));
    const m = new THREE.ShaderMaterial({ uniforms: { ...U }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec3 c; attribute float s; varying vec3 vc; uniform vec2 uRes; uniform float uFogD; void main(){ vec4 p=modelViewMatrix*vec4(position,1.); float d=-p.z; vc=c*exp(-d*uFogD*.55); p.xyz+=normalize(-p.xyz)*.45; gl_Position=projectionMatrix*p; gl_PointSize=min(uRes.y*1.1*s*projectionMatrix[1][1]/max(d,1.),uRes.y*.8); }', fragmentShader: 'varying vec3 vc; void main(){ float r=length(gl_PointCoord-.5)*2.; if(r>1.) discard; float a=pow(1.-r,2.6)*.42+pow(max(0.,1.-r*5.),2.)*3.; gl_FragColor=vec4(vc*a,1.); }' }); const p = new THREE.Points(g, m); p.frustumCulled = false; this.g.add(p); this.glowMesh = p;
  }
  /** soft light beams: [x,y,z topcentre, dir xyz, w, len, color] */
  fxShafts() {
    if (!this.shafts.length) return; const P = [], A = [], C = [], ix = []; for (const [x, y, z, dx, dy, dz, w, L, c] of this.shafts) { const d = new THREE.Vector3(dx, dy, dz).normalize(); for (let k = 0; k < 2; k++) { const s = new THREE.Vector3(k ? 0 : 1, 0, k ? 1 : .2).cross(d).cross(d).normalize(); if (s.lengthSq() < .1) s.set(1, 0, 0); const b = P.length / 3; for (const [u, v] of [[-.5, 0], [.5, 0], [-.75, 1], [.75, 1]]) { P.push(x + s.x * u * w + d.x * v * L, y + s.y * u * w + d.y * v * L, z + s.z * u * w + d.z * v * L); A.push(Math.sign(u), v); C.push(...c); } ix.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(A, 2)); g.setAttribute('c', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(ix);
    const m = new THREE.ShaderMaterial({ uniforms: { ...U }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec3 c; varying vec3 vc,w; varying vec2 u; void main(){ u=uv; vc=c; w=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 vc,w; varying vec2 u; uniform sampler2D uNoise; uniform float uTime; uniform vec3 uCam; void main(){ float e=1.-u.x*u.x; float n=texture2D(uNoise,w.xz*.045+vec2(uTime*.008,w.y*.05)).r; float d=length(w-uCam); float a=e*e*smoothstep(0.,.08,u.y)*pow(1.-u.y,1.2)*(.35+1.1*n)*smoothstep(1.5,7.,d); gl_FragColor=vec4(vc*a,1.); }' }); const me = new THREE.Mesh(g, m); me.frustumCulled = false; this.g.add(me); this.shaftMesh = me;
  }
  fxSigns() {
    if (!this.signs.length) return; const S = this.signs, cols = 4, rows = Math.ceil(S.length / cols), cw = 256, ch = 128, c = document.createElement('canvas'); c.width = cw * cols; c.height = ch * rows; const x = c.getContext('2d'); const gs = []; let sd = 3; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647;
    S.forEach((s, i) => { const a = i % cols * cw, b = (i / cols | 0) * ch; x.save(); x.beginPath(); x.rect(a, b, cw, ch); x.clip(); x.fillStyle = s.bg; x.fillRect(a, b, cw, ch); x.strokeStyle = s.fg; x.globalAlpha = .7; x.lineWidth = 4; x.strokeRect(a + 9, b + 9, cw - 18, ch - 18); x.globalAlpha = 1; x.fillStyle = s.fg; x.textAlign = 'center'; x.textBaseline = 'middle';
      { let f = 88; do x.font = `800 ${f -= 2}px "Big Shoulders"`; while (x.measureText(s.text).width > cw - 44); x.fillText(s.text, a + cw / 2, b + ch / 2 + 5); }
      x.setTransform(1, 0, 0, 1, 0, 0); for (let k = 0; k < 90; k++) { x.globalAlpha = rnd() * .45; x.fillStyle = rnd() < .6 ? '#2a1610' : '#8a5a35'; x.beginPath(); x.ellipse(a + rnd() * cw, b + (rnd() < .5 ? rnd() * 20 : rnd() * ch), rnd() * 12 + 1, rnd() * 5 + 1, rnd() * 3, 0, 7); x.fill(); } for (let k = 0; k < 14; k++) { x.globalAlpha = .25; x.fillStyle = '#23120c'; x.fillRect(a + rnd() * cw, b, 1 + rnd() * 3, ch * rnd()); } x.restore();
      for (const f of [0, 1]) { const g = s.vert ? new THREE.PlaneGeometry(s.h, s.w).rotateZ(f ? -Math.PI / 2 : Math.PI / 2) : new THREE.PlaneGeometry(s.w, s.h), u = g.attributes.uv; for (let q = 0; q < 4; q++) u.setXY(q, (a + u.getX(q) * cw) / c.width, 1 - (b + (1 - u.getY(q)) * ch) / c.height); g.applyMatrix4(_m.makeRotationY(s.ry + f * Math.PI).setPosition(s.x + Math.sin(s.ry + f * Math.PI) * .045, s.y, s.z + Math.cos(s.ry + f * Math.PI) * .045)); gs.push(g); } });
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const me = new THREE.Mesh(mergeGeometries(gs), patch(new THREE.MeshStandardMaterial({ map: t, roughness: .8, emissiveMap: t, emissive: new THREE.Color(.16, .13, .1) }), { dust: .3, macro: .3 })); me.castShadow = true; me.receiveShadow = true; this.g.add(me);
  }
  dispose() { this.scene.remove(this.g); this.g.traverse(o => { if (o.isInstancedMesh) o.dispose(); else if (o.geometry && !o.userData.keep) o.geometry.dispose(); }); }
}
const _c = new THREE.Color();
/** push a circle out of the colliders */
export function collide(cols, p, r) { for (const c of cols) { const dx = p.x - c.x, dz = p.z - c.z; if (c.r) { const R = c.r + r, d2 = dx * dx + dz * dz; if (d2 < R * R && d2 > 1e-6) { const d = Math.sqrt(d2), f = (R - d) / d; p.x += dx * f; p.z += dz * f; } } else { const R = c.hx + c.hz + r; if (Math.abs(dx) > R || Math.abs(dz) > R) continue; const u = dx * c.c - dz * c.s, v = dx * c.s + dz * c.c, a = Math.max(-c.hx, Math.min(c.hx, u)), b = Math.max(-c.hz, Math.min(c.hz, v)); let ex = u - a, ez = v - b, d = Math.hypot(ex, ez); if (d >= r) continue; if (d < 1e-5) { if (c.hx - Math.abs(u) < c.hz - Math.abs(v)) { ex = Math.sign(u) * (c.hx - Math.abs(u) + r); ez = 0; } else { ez = Math.sign(v) * (c.hz - Math.abs(v) + r); ex = 0; } } else { const f = (r - d) / d; ex *= f; ez *= f; } p.x += ex * c.c + ez * c.s; p.z += -ex * c.s + ez * c.c; } } }
