// Renderer: flat "sticker" materials, a cyan blueprint of the same model, and a thin grey contour.
// One MRT pass draws colour + contour data. Screen-space rectangles (uRects) decide where a part is painted
// and where it is still blueprint, which is what the selection frames of the intro drive.
import * as THREE from 'three';

THREE.ColorManagement.enabled = false;
export const DIST = 7.4;          // camera distance in world units
export const VIEW_H = 4.66;       // world units that fit the card height

const shared = {
  uRects: { value: [0, 1, 2].map(() => new THREE.Vector4(-1, -1, -1, -1)) },   // x0,y0,x1,y1 in device px, y up
  uLight: { value: new THREE.Vector3(-.42, .62, .8).normalize() },
  uShadowM: { value: new THREE.Matrix4() }, uShadowT: { value: null }, uShadowOn: { value: 1 },
};
const RECT = `uniform vec4 uRects[3]; bool inRect(){ for(int i=0;i<3;i++){ vec4 r=uRects[i]; if(gl_FragCoord.x>r.x&&gl_FragCoord.x<r.z&&gl_FragCoord.y>r.y&&gl_FragCoord.y<r.w) return true; } return false; }`;

const VERT = `
varying vec2 vUv; varying vec3 vN; varying vec3 vWN; varying vec4 vS; uniform mat4 uShadowM;
void main(){ vUv=uv; vN=normalize(normalMatrix*normal); vWN=normalize(mat3(modelMatrix)*normal);
  vec4 w=modelMatrix*vec4(position,1.); vS=uShadowM*vec4(w.xyz+vWN*.012,1.); gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG = `
precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
varying vec2 vUv; varying vec3 vN; varying vec3 vWN; varying vec4 vS;
uniform vec3 uColor; uniform sampler2D uMap; uniform float uHasMap,uFade,uGrey,uReveal,uId,uKeep,uDark,uShadowOn; uniform vec3 uLight; uniform sampler2D uShadowT;
${RECT}
float lit(){ vec3 p=vS.xyz/vS.w*.5+.5; if(p.x<0.||p.x>1.||p.y<0.||p.y>1.||p.z>1.) return 1.; float s=0.; vec2 t=1./vec2(textureSize(uShadowT,0));
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++) s+=step(p.z-.0025,texture(uShadowT,p.xy+vec2(i,j)*t*.8).r); return s/9.; }
void main(){
  bool paint = uReveal>.5 || inRect(); vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n;
  if(!paint){ o0=vec4(1.); o1=vec4(.5,.5,0.,uKeep); return; }
  vec4 t = uHasMap>.5 ? texture(uMap,vUv) : vec4(uColor,1.); if(t.a<.5) discard;
  vec3 c = uHasMap>.5 ? t.rgb/max(t.a,.001) : t.rgb;
  float nl=dot(normalize(vWN)*(gl_FrontFacing?1.:-1.),uLight), away=1.-smoothstep(-.02,.10,nl);
  float cs=(1.-lit())*(1.-away)*uShadowOn;
  c*=mix(vec3(1.),vec3(.975,.945,.96),away); c*=mix(1.,.80,cs);
  float l=dot(c,vec3(.299,.587,.114));
  c=mix(c,vec3(l)*.52+.48,uGrey); c=mix(c,vec3(.23),uDark); c=mix(c,vec3(1.),uFade);
  o0=vec4(c,1.); o1=vec4(n.xy*.5+.5,uId,uKeep); }`;
const LVERT = `uniform float uPx; void main(){ vec4 p=modelViewMatrix*vec4(position,1.); p.z+=.012; gl_Position=projectionMatrix*p; }`;
const LFRAG = `precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 uColor; uniform float uReveal,uKeep,uWire; ${RECT}
void main(){ if(uReveal>.5||inRect()) discard; o0=vec4(mix(vec3(1.),uColor,uWire),1.); o1=vec4(.5,.5,0.,uKeep); }`;

const COMP = `
precision highp float; layout(location=0) out vec4 o; varying vec2 vUv; uniform sampler2D tC,tD; uniform vec2 uPx; uniform float uW,uVanish,uAlpha;
float ed(vec4 a,vec4 b){ float e=step(.07,abs(a.b-b.b)); e=max(e,smoothstep(.10,.32,length(a.rg-b.rg))*step(.05,a.b)*step(.05,b.b)); return e; }
void main(){
  vec4 c=texture(tC,vUv), d=texture(tD,vUv); vec2 p=uPx*uW;
  vec4 l=texture(tD,vUv-vec2(p.x,0.)),r=texture(tD,vUv+vec2(p.x,0.)),u=texture(tD,vUv+vec2(0.,p.y)),b=texture(tD,vUv-vec2(0.,p.y));
  float e=max(max(ed(d,l),ed(d,r)),max(ed(d,u),ed(d,b)))*.6+.4*max(ed(l,r),ed(u,b));
  float lum=dot(c.rgb,vec3(.333)); 
  vec3 rgb=c.rgb; float a=c.a;
  rgb=mix(rgb,rgb*vec3(.845,.835,.86),e*step(.001,a)); // contour on the model
  float o_=e*(1.-a)*.155; vec3 pre=rgb*1.; pre=pre+vec3(0.)*o_; a=a+o_*(1.-a);                                             // contour just outside it
  float k=d.a; float sweep=smoothstep(0.,.35,uVanish*1.7-(vUv.x*.55+(1.-vUv.y)*.45)*.9-.0); float v=mix(sweep,0.,step(.4,k)); if(uVanish<=0.)v=0.; if(uVanish>=1.&&k<.4)v=1.;
  o=vec4(pre,a)*(1.-v)*uAlpha; }`;

let ids = 0;
export class Part {
  constructor(name, parent) {
    this.name = name; this.group = new THREE.Group(); parent.add(this.group); this.meshes = []; this.scale = 1;
    this.u = { uFade: { value: 0 }, uGrey: { value: 0 }, uReveal: { value: 0 }, uKeep: { value: 0 }, uDark: { value: 0 }, uWire: { value: 0 } };
  }
  mat(o) {
    return new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, blending: THREE.NoBlending, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
      uniforms: { ...shared, ...this.u, uColor: { value: new THREE.Color(o.color ?? '#fff') }, uMap: { value: o.map || null }, uHasMap: { value: o.map ? 1 : 0 }, uId: { value: .2 + ((ids++ * .381966) % 1) * .8 } },
    });
  }
  add(geo, o = {}, parent = this.group) {
    const m = new THREE.Mesh(geo, this.mat(o)); m.userData.part = this; if (o.pick !== false) this.meshes.push(m); m.castShadow = o.cast !== false; if (o.p) m.position.set(...o.p); if (o.r) m.rotation.set(...o.r); parent.add(m);
    if (o.wire !== 0) { const l = new THREE.LineSegments(new THREE.EdgesGeometry(geo, o.angle ?? 14), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: LVERT, fragmentShader: LFRAG, blending: THREE.NoBlending, uniforms: { ...shared, ...this.u, uColor: { value: new THREE.Color(o.wire || '#a9dff0') } } })); l.userData.line = 1; m.add(l); }
    return m;
  }
}

export class Stage {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false, premultipliedAlpha: true, powerPreference: 'high-performance' });
    r.outputColorSpace = THREE.LinearSRGBColorSpace; r.setClearColor(0, 0); r.autoClear = false;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(35, 1, .5, 40);
    this.rt = new THREE.WebGLRenderTarget(4, 4, { count: 2, samples: 4, generateMipmaps: false });
    this.sh = new THREE.WebGLRenderTarget(1536, 1536, { depthTexture: new THREE.DepthTexture(1536, 1536, THREE.UnsignedIntType) }); this.sh.depthTexture.minFilter = this.sh.depthTexture.magFilter = THREE.NearestFilter;
    this.scam = new THREE.OrthographicCamera(-3.2, 3.2, 3.4, -3.4, .1, 24); shared.uShadowT.value = this.sh.depthTexture;
    this.smat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }); this.focus = new THREE.Vector3();
    this.cu = { tC: { value: this.rt.textures[0] }, tD: { value: this.rt.textures[1] }, uPx: { value: new THREE.Vector2() }, uW: { value: 1 }, uVanish: { value: 0 }, uAlpha: { value: 1 } };
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: this.cu, vertexShader: 'varying vec2 vUv; void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: COMP })); this.quad.frustumCulled = false;
    this.qs = new THREE.Scene(); this.qs.add(this.quad); this.ray = new THREE.Raycaster(); this.shared = shared;
  }
  size(w, h, unit, dpr) {           // unit = css px per world unit
    this.w = w; this.h = h; this.unit = unit; this.dpr = dpr; this.r.setPixelRatio(dpr); this.r.setSize(w, h, false); const W = Math.floor(w * dpr), H = Math.floor(h * dpr); this.rt.setSize(W, H); this.cu.uPx.value.set(1 / W, 1 / H); this.cu.uW.value = Math.max(1, unit * dpr / 165);
    this.cam.fov = 2 * Math.atan(h / unit / 2 / DIST) * 180 / Math.PI; this.cam.aspect = w / h; this.cam.position.set(0, 0, DIST); this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
  }
  world(x, y) { return [(x - this.w / 2) / this.unit, (this.h / 2 - y) / this.unit]; }     // css px on the card → world at z=0
  project(v) { const p = v.clone().project(this.cam); return [(p.x * .5 + .5) * this.w, (.5 - p.y * .5) * this.h]; }
  box(objs) {                        // screen bounding box of some objects, css px
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const v = new THREE.Vector3(); for (const o of objs) { o.updateWorldMatrix(true, false); const g = o.geometry; g.boundingBox || g.computeBoundingBox(); const b = g.boundingBox;
      for (let i = 0; i < 8; i++) { v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(o.matrixWorld); const p = this.project(v); x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); } } return [x0, y0, x1, y1];
  }
  rect(i, r) { const v = shared.uRects.value[i]; if (!r) return v.set(-1, -1, -1, -1); const d = this.dpr; v.set(r[0] * d, (this.h - r[3]) * d, r[2] * d, (this.h - r[1]) * d); }
  pick(x, y, parts) { this.ray.setFromCamera(new THREE.Vector2(x / this.w * 2 - 1, 1 - y / this.h * 2), this.cam); const h = this.ray.intersectObjects(parts.flatMap(p => p.meshes), false)[0]; return h ? { part: h.object.userData.part, obj: h.object, point: h.point } : null; }
  render(after) {
    const r = this.r, s = this.scene; s.updateMatrixWorld();
    const L = shared.uLight.value; this.scam.position.copy(this.focus).addScaledVector(L, 10); this.scam.lookAt(this.focus); this.scam.updateMatrixWorld(); shared.uShadowM.value.multiplyMatrices(this.scam.projectionMatrix, this.scam.matrixWorldInverse);
    const lines = this.lines ||= []; if (!lines.length) s.traverse(o => o.userData.line && lines.push(o)); if (!lines.length || this.dirty) { lines.length = 0; s.traverse(o => o.userData.line && lines.push(o)); this.dirty = 0; }
    const vis = lines.map(l => l.visible); lines.forEach(l => l.visible = false); s.overrideMaterial = this.smat; r.setRenderTarget(this.sh); r.clear(); shared.uShadowT.value = null; r.render(s, this.scam); s.overrideMaterial = null; shared.uShadowT.value = this.sh.depthTexture; lines.forEach((l, i) => l.visible = vis[i]);
    r.setRenderTarget(this.rt); r.clear(); r.render(s, this.cam); r.setRenderTarget(null); r.clear(); r.render(this.qs, this.cam); after && after(r);
  }
}
export { THREE };
