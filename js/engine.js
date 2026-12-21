// Renderer, shared atmosphere, material patching and the post-processing chain.
import * as THREE from 'three';

export const Q = { level: 1, dpr: 1.25, msaa: 4, shadow: 2048, refl: 1, ssao: 1, puffs: 1, far: 120 };
export function setQuality(l) {
  Q.level = l;
  Object.assign(Q, [
    { dpr: 0.75, msaa: 0, shadow: 1024, refl: 0, ssao: 0, puffs: .5, far: 85 },
    { dpr: 1.0, msaa: 2, shadow: 1536, refl: .4, ssao: 0, puffs: .8, far: 110 },
    { dpr: 1.5, msaa: 4, shadow: 2048, refl: .5, ssao: 1, puffs: 1, far: 150 },
  ][l]);
}

const noiseTex = (() => { // tiling value-noise, 4 octaves in 4 channels
  const n = 128, d = new Uint8Array(n * n * 4); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let c = 0; c < 4; c++) { const g = 8 << c, G = new Float32Array(g * g).map(r);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * g, v = y / n * g, i = u | 0, j = v | 0; let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
      const q = (p, o) => G[(o % g) * g + p % g]; d[(y * n + x) * 4 + c] = 255 * ((q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b); } }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
})();

// ---- uniforms shared by every material in the world
export const U = {
  uFogA: { value: new THREE.Color(.32, .22, .15) }, uFogB: { value: new THREE.Color(1.1, .8, .55) }, uFogD: { value: .018 }, uFogH: { value: .06 }, uFogP: { value: 3 },
  uSun: { value: new THREE.Vector3(0, .5, -1).normalize() }, uCam: { value: new THREE.Vector3() }, uTime: { value: 0 },
  uLamp: { value: null }, uLampR: { value: new THREE.Vector4(0, 0, 1, 1) }, uLampK: { value: 1 }, uNoise: { value: noiseTex }, uDust: { value: new THREE.Vector4(.42, .29, .18, .5) },
  uRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uReflK: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) },
};
const PARS = `
uniform vec3 uFogA,uFogB,uSun,uCam; uniform float uFogD,uFogH,uFogP,uTime,uLampK; uniform sampler2D uLamp,uNoise; uniform vec4 uLampR,uDust;
varying vec3 vWP;
vec3 fogMix(vec3 c,vec3 wp){ vec3 d=wp-uCam; float L=length(d); vec3 v=d/max(L,1e-3); float hy=max(.0,(uCam.y+wp.y)*.5);
  float f=1.-exp(-pow(L*uFogD,1.35)*exp(-hy*uFogH)); float s=pow(max(dot(v,uSun)*.5+.5,0.),uFogP); return mix(c,mix(uFogA,uFogB,s),clamp(f,0.,1.)); }
vec3 lampAt(vec3 wp,vec3 n){ vec2 u=(wp.xz-uLampR.xy)*uLampR.zw; if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) return vec3(0.); return texture2D(uLamp,u).rgb*(.6+.4*n.y)*uLampK*exp(-max(0.,wp.y-5.)*.13); }
`;
/** o: {env:1 world-tiled packed normal/rough, wet:1 puddles, desat, macro, dust, glow} */
export function patch(m, o = {}) {
  if (m.userData.pt) return m; m.userData.pt = 1; m.userData.o = o;
  const un = { uSat: { value: o.sat ?? 1 }, uMacro: { value: o.macro ?? 0 }, uDustK: { value: o.dust ?? 0 }, uWet: { value: o.wet ?? 0 }, uH: { value: o.h || null }, uRim: { value: o.rim ?? 0 }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) } };
  m.userData.un = un;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, un);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <fog_vertex>', `vec4 wq=vec4(transformed,1.);
#ifdef USE_INSTANCING
wq=instanceMatrix*wq;
#endif
vWP=(modelMatrix*wq).xyz;`);
    let f = s.fragmentShader;
    f = f.replace('#include <common>', '#include <common>\n' + PARS + 'uniform float uSat,uMacro,uDustK,uWet,uRim; uniform sampler2D uH,uRefl; uniform mat4 uReflM; uniform float uReflK; uniform vec2 uRes; uniform vec4 uFlash; float gPud=0.,gDamp=0.;');
    f = f.replace('#include <map_fragment>', `#include <map_fragment>
 diffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.3,.59,.11))),diffuseColor.rgb,uSat);
 ${o.macro ? `{ vec2 mq=vWP.xz*.031+vWP.y*.021; float mn=texture2D(uNoise,mq).r*.6+texture2D(uNoise,mq*3.7).g*.4; diffuseColor.rgb*=mix(1.,.45+1.1*mn,uMacro); float gr=exp(-max(vWP.y,0.)*1.6)*(.5+mn); diffuseColor.rgb*=1.-.45*uMacro*gr*${o.wet || o.ground ? '0.' : '1.'}; }` : ''}`);
    if (o.env) {
      f = f.replace('#include <roughnessmap_fragment>', 'vec3 pk=texture2D(normalMap,vNormalMapUv).xyz; float roughnessFactor=roughness*pk.z;')
        .replace('#include <normal_fragment_maps>', `vec3 mapN=vec3(pk.xy*2.-1.,0.); mapN.xy*=normalScale; mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy))); normal=normalize(tbn*mapN);`);
    }
    f = f.replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
 vec3 gN=inverseTransformDirection(normal,viewMatrix);`);
    f = f.replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
 ${o.dust ? `{ vec3 wn=normalize(cross(dFdx(vWP),dFdy(vWP))); float dn=texture2D(uNoise,vWP.xz*.23+vWP.y*.3).b; float dk=uDustK*uDust.w*clamp(smoothstep(.35,.95,wn.y+dn*.35-.2)*.9+exp(-max(vWP.y,0.)*3.)*.55*dn*1.6,0.,1.); diffuseColor.rgb=mix(diffuseColor.rgb,uDust.rgb*(.7+.6*dn),dk); roughnessFactor=mix(roughnessFactor,.95,dk); metalnessFactor*=1.-dk; }` : ''}
 ${o.wet ? `{ float h=texture2D(uH,vMapUv).r; vec2 pq=vWP.xz; float pn=texture2D(uNoise,pq*.018).r*.62+texture2D(uNoise,pq*.05+.3).g*.38; float pv=pn+(1.-h)*.10; gPud=smoothstep(.70-.17*uWet,.765-.17*uWet,pv); gDamp=max(gPud,smoothstep(.40,.72,pv+.02)*uWet);
   diffuseColor.rgb*=mix(1.,.42,gDamp*.9); roughnessFactor=mix(max(roughnessFactor,.55),.40,gDamp*.8); roughnessFactor=mix(roughnessFactor,.05,gPud*gPud); }` : ''}`);
    if (o.wet) f = f.replace('normal=normalize(tbn*mapN);', 'normal=normalize(tbn*mapN);\n{ vec2 rp=(texture2D(uNoise,vWP.xz*.21+uTime*.013).gb-.5)*.02; vec3 fl=normalize((viewMatrix*vec4(rp.x,1.,rp.y,0.)).xyz); normal=normalize(mix(normal,fl,gPud*.985)); }');
    // roughness is computed before normals in three's order, so the wet block sees it
    f = f.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 { vec3 wn=inverseTransformDirection(normal,viewMatrix); vec3 lp=lampAt(vWP,wn); reflectedLight.indirectDiffuse+=lp*diffuseColor.rgb*(1.-metalnessFactor*.75);
 ${o.rim ? `float fr=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.); vec3 vd=normalize(vWP-uCam); reflectedLight.directSpecular+=uRim*fr*max(0.,dot(vd,uSun)*.6+.4)*uFogB*(.3+.7*saturate(wn.y+.5)); reflectedLight.indirectSpecular+=lp*fr*.35;` : ''} }`);
    f = f.replace('#include <opaque_fragment>', `
 ${o.wet ? `{ vec4 rc=uReflM*vec4(vWP,1.); vec2 ru=rc.xy/rc.w; vec3 vn=inverseTransformDirection(normal,viewMatrix); ru+=vn.xz*vec2(.35,.5)*(.25+gPud*.5); float rr=mix(3.6,.4,gPud); vec3 rl=texture2D(uRefl,ru,rr).rgb; float c=saturate(dot(normal,normalize(vViewPosition))); float F=.03+.97*pow(1.-c,4.2); outgoingLight+= (rl*F*(gPud+.42*gDamp*(1.-gPud))-outgoingLight*F*gPud*.6)*uReflK; }` : ''}
 outgoingLight=mix(outgoingLight,uFlash.rgb,uFlash.a);
#include <opaque_fragment>`);
    f = f.replace('#include <fog_fragment>', 'gl_FragColor.rgb=fogMix(gl_FragColor.rgb,vWP);');
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => JSON.stringify([o.env, !!o.wet, !!o.macro, !!o.dust, !!o.rim, !!o.ground]);
  return m;
}
export const FOGGLSL = PARS;

// ---- fullscreen passes
const cam0 = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const quad = new THREE.Mesh(tri), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
const VS = 'varying vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
const pass = (fs, un) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;\n' + fs, uniforms: un, depthTest: false, depthWrite: false });

export class Engine {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.info.autoReset = false; r.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(46, 2, .12, 400);
    this.sun = new THREE.DirectionalLight(0xffffff, 3); this.sun.castShadow = true; this.scene.add(this.sun, this.sun.target);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x553311, .5); this.scene.add(this.hemi);
    this.pl = [0, 1, 2].map(() => { const p = new THREE.PointLight(0xffb26b, 0, 13, 1.7); this.scene.add(p); return p; });
    this.blur = 0; this.pain = 0; this.fade = 1; this.exposure = 1; this.pm = new THREE.PMREMGenerator(r);
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...U, up: { value: new THREE.Color() }, ck: { value: .5 } }, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z=gl_Position.w*.99999; }',
      fragmentShader: 'varying vec3 d; uniform vec3 uFogA,uFogB,uSun,up; uniform sampler2D uNoise; uniform float uTime,uFogP,ck; void main(){ vec3 n=normalize(d); float g=max(dot(n,uSun)*.5+.5,0.); vec3 h=mix(uFogA,uFogB,pow(g,uFogP)); float y=max(n.y,0.); vec2 q=n.xz/(n.y+.22); float c=texture2D(uNoise,q*.055+uTime*.0006).r*.55+texture2D(uNoise,q*.13+uTime*.001).g*.3+texture2D(uNoise,q*.31).b*.15; vec3 k=mix(h,up*(.55+.75*pow(g,2.)),smoothstep(.02,.55,y)); k=mix(k,k*.62+uFogB*.42*pow(g,2.),smoothstep(.42,.72,c)*ck*smoothstep(.02,.2,y)); k+=uFogB*(pow(g,90.)*1.1+pow(g,14.)*.22)*ck*2.; gl_FragColor=vec4(k,1.); }' })); this.sky.frustumCulled = false; this.sky.renderOrder = -5; this.scene.add(this.sky);
    this.rcam = new THREE.PerspectiveCamera(); this.scale = 1; this.wet = false;
    const t = () => ({ value: null });
    this.mDown = pass('uniform sampler2D t; uniform vec2 p; uniform float th; void main(){ vec3 c=texture2D(t,v).rgb*.5; c+=(texture2D(t,v+p*vec2(1,1)).rgb+texture2D(t,v+p*vec2(-1,1)).rgb+texture2D(t,v+p*vec2(1,-1)).rgb+texture2D(t,v+p*vec2(-1,-1)).rgb)*.125; if(th>0.){ c=min(c,vec3(14.)); float l=max(c.r,max(c.g,c.b)); c*=smoothstep(th,th*2.6,l);} gl_FragColor=vec4(c,1.); }', { t: t(), p: { value: new THREE.Vector2() }, th: { value: 0 } });
    this.mUp = pass('uniform sampler2D t; uniform vec2 p; uniform float k; void main(){ vec3 c=texture2D(t,v).rgb*4.; c+=(texture2D(t,v+p*vec2(1,0)).rgb+texture2D(t,v+p*vec2(-1,0)).rgb+texture2D(t,v+p*vec2(0,1)).rgb+texture2D(t,v+p*vec2(0,-1)).rgb)*2.; c+=texture2D(t,v+p).rgb+texture2D(t,v-p).rgb+texture2D(t,v+p*vec2(1,-1)).rgb+texture2D(t,v+p*vec2(-1,1)).rgb; gl_FragColor=vec4(c/16.*k,1.); }', { t: t(), p: { value: new THREE.Vector2() }, k: { value: 1 } }); this.mUp.blending = THREE.AdditiveBlending; this.mUp.transparent = true;
    this.mAO = pass(`uniform sampler2D d; uniform vec2 p; uniform vec4 pr; uniform float nr,fr; float Z(vec2 u){ float z=texture2D(d,u).r*2.-1.; return 2.*nr*fr/(fr+nr-z*(fr-nr)); } vec3 P(vec2 u){ float z=Z(u); return vec3((u*2.-1.)*pr.xy*z,-z); }
      void main(){ vec3 c=P(v); if(-c.z>60.){ gl_FragColor=vec4(1.); return; } vec3 dx=P(v+vec2(p.x,0.))-c,dx2=c-P(v-vec2(p.x,0.)),dy=P(v+vec2(0.,p.y))-c,dy2=c-P(v-vec2(0.,p.y)); if(abs(dx2.z)<abs(dx.z))dx=dx2; if(abs(dy2.z)<abs(dy.z))dy=dy2; vec3 n=normalize(cross(dx,dy));
      float a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831,o=0.; float R=.55; float s=min(R/(-c.z)/pr.y*.5,.12); for(int i=0;i<10;i++){ float q=(float(i)+.5)/10.; float t=a+float(i)*2.39996; vec2 u=v+vec2(cos(t)*pr.y/pr.x,sin(t))*s*q; vec3 e=P(u)-c; float l=dot(e,e); o+=max(0.,dot(e,n)-.02-.004*-c.z)/(l+.02)*step(l,R*R*3.); } gl_FragColor=vec4(vec3(clamp(1.-o*.085*1.6,0.,1.)),1.); }`, { d: t(), p: { value: new THREE.Vector2() }, pr: { value: new THREE.Vector4() }, nr: { value: .1 }, fr: { value: 400 } });
    this.mOut = pass(`uniform sampler2D t,b,ao,uNoise; uniform vec3 tint; uniform float blur,pain,fade,exp_,time,asp,aok,low; uniform vec2 p;
      vec3 tone(vec3 x){ x*=exp_; vec3 a=x*(2.43*x+.05),q=x*(2.2*x+.68)+.16; return clamp(a/q,0.,1.); }
      void main(){ vec2 c=v-vec2(.47,.5); float r2=dot(c*vec2(1.,.85),c*vec2(1.,.85)); vec3 col; float br=smoothstep(.05,.42,r2)*blur;
      if(br>.004){ float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); col=vec3(0.); for(int i=0;i<9;i++){ float k=(float(i)+j)/9.; col+=texture2D(t,v-c*k*br*.34).rgb; } col/=9.; } else col=texture2D(t,v).rgb;
      if(aok>0.){ float o=0.; for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++) o+=texture2D(ao,v+vec2(x,y)*p*1.6).r; o/=9.; float l=dot(col,vec3(.33)); col*=mix(o,1.,smoothstep(.4,2.4,l)); }
      col+=texture2D(b,v).rgb*.55; col=tone(col);
      float l=dot(col,vec3(.3,.59,.11)); col=mix(vec3(l),col,1.04)*tint; col=mix(col,col*vec3(1.035,.985,.955),.8); col=mix(vec3(.0125,.0088,.0068),vec3(.97,.935,.885),col);
      col=mix(col,smoothstep(0.,1.,col),.22); col*=1.-smoothstep(.12,.62,r2)*.42; col=mix(col,vec3(l*.5+.05,.02,.015),pain*smoothstep(.06,.5,r2));
      col=pow(max(col,0.),vec3(1./2.2)); float g=texture2D(uNoise,v*vec2(asp,1.)*3.7+fract(time*vec2(7.13,3.71))).a+fract(sin(dot(gl_FragCoord.xy+time*60.,vec2(12.9898,78.233)))*43758.5)-1.; col+=g*.018; gl_FragColor=vec4(col*fade,1.); }`,
      { t: t(), b: t(), ao: t(), uNoise: U.uNoise, blur: { value: 0 }, pain: { value: 0 }, tint: { value: new THREE.Vector3(1, 1, 1) }, fade: { value: 1 }, exp_: { value: 1 }, time: U.uTime, asp: { value: 2 }, aok: { value: 0 }, low: { value: 0 }, p: { value: new THREE.Vector2() } });
    addEventListener('resize', () => this.resize()); this.resize();
  }
  resize() {
    const w = innerWidth, h = innerHeight, cap = Math.min(devicePixelRatio || 1, Q.dpr) * this.scale; this.W = Math.max(2, Math.round(w * cap)); this.H = Math.max(2, Math.round(h * cap));
    this.r.setPixelRatio(1); this.r.setSize(this.W, this.H, false); this.r.domElement.style.width = '100%'; this.r.domElement.style.height = '100%';
    for (const k of ['rt', 'ao', 'rf']) this[k]?.dispose(); this.chain?.forEach(c => c.dispose());
    const HF = THREE.HalfFloatType, mk = (a, b, o = {}) => new THREE.WebGLRenderTarget(Math.max(2, a | 0), Math.max(2, b | 0), { type: HF, depthBuffer: false, ...o });
    const dt = new THREE.DepthTexture(this.W, this.H, THREE.UnsignedIntType); this.rt = mk(this.W, this.H, { depthBuffer: true, samples: Q.msaa, depthTexture: dt });
    this.chain = []; let a = this.W / 2, b = this.H / 2; for (let i = 0; i < 5; i++) { this.chain.push(mk(a, b)); a /= 2; b /= 2; }
    this.ao = mk(this.W / 2, this.H / 2, { type: THREE.UnsignedByteType });
    this.rf = mk(Q.refl ? this.W * Q.refl : 4, Q.refl ? this.H * Q.refl : 4, { depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); U.uRefl.value = this.rf.texture;
    const asp = w / h; this.cam.aspect = asp; this.baseFov = asp >= 1.2 ? 46 : 62; this.cam.fov = this.baseFov; this.cam.updateProjectionMatrix(); this.mOut.uniforms.asp.value = asp;
    if (this.sun.shadow.mapSize.x !== Q.shadow) { this.sun.shadow.mapSize.set(Q.shadow, Q.shadow); this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; }
  }
  /** atm: see world.js zones */
  setAtmosphere(a) {
    this.atm = a; this.mOut.uniforms.tint.value.set(...(a.tint || [1, 1, 1])); const c = (u, v) => u.value.setRGB(...v); c(U.uFogA, a.fogA); c(U.uFogB, a.fogB); U.uFogD.value = a.fogD; U.uFogH.value = a.fogH; U.uFogP.value = a.fogP ?? 3; U.uSun.value.set(...a.sun).normalize(); U.uDust.value.set(...a.dust);
    this.sun.color.setRGB(...a.sunC); this.sun.intensity = a.sunI; this.hemi.color.setRGB(...a.sky); this.hemi.groundColor.setRGB(...a.gnd); this.hemi.intensity = a.hemi; this.exposure = a.exp; this.sky.material.uniforms.up.value.setRGB(...(a.skyUp || a.envUp)); this.sky.material.uniforms.ck.value = a.cloud ?? .5; this.scene.background = null; this.scene.environmentIntensity = a.envI ?? 1;
    const S = this.sun.shadow, R = a.shR ?? 20; Object.assign(S.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 90 }); S.camera.updateProjectionMatrix(); S.bias = -.0004; S.normalBias = .035; S.radius = 2.2;
    // small emissive world for image-based light
    const s = new THREE.Scene(); const m = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { a: { value: U.uFogA.value }, b: { value: U.uFogB.value }, s: { value: U.uSun.value }, up: { value: new THREE.Color(...a.envUp) }, dn: { value: new THREE.Color(...a.envDn) } }, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: 'varying vec3 d; uniform vec3 a,b,s,up,dn; void main(){ vec3 n=normalize(d); float g=dot(n,s)*.5+.5; vec3 h=mix(a,b,pow(g,4.)); vec3 c=n.y>0.?mix(h,up,smoothstep(0.,.7,n.y)):mix(h*.6,dn,smoothstep(0.,.35,-n.y)); c+=b*pow(g,60.)*5.; gl_FragColor=vec4(c,1.); }' });
    s.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), m)); for (const q of a.envLamps || []) { const b = new THREE.Mesh(new THREE.BoxGeometry(q[3], q[4], q[5]), new THREE.MeshBasicMaterial({ color: new THREE.Color(...q[6]) })); b.position.set(q[0], q[1], q[2]); s.add(b); }
    this.env?.dispose(); this.env = this.pm.fromScene(s, .02, .1, 60); this.scene.environment = this.env.texture;
  }
  fs(m, rt, clear = true) { quad.material = m; this.r.setRenderTarget(rt); this.r.autoClear = clear; this.r.render(qs, cam0); this.r.autoClear = true; }
  follow(p) { // stable shadow frustum around the player
    const L = this.sun, d = U.uSun.value, R = L.shadow.camera.right, tx = 2 * R / Q.shadow; const f = this._f ||= new THREE.Vector3(); const cd = this.cam.getWorldDirection(f); cd.y = 0; cd.normalize();
    const c = p.clone().addScaledVector(cd, R * .52); const right = new THREE.Vector3(0, 1, 0).cross(d).normalize(), up = d.clone().cross(right); const a = Math.round(c.dot(right) / tx) * tx, b = Math.round(c.dot(up) / tx) * tx, e = c.dot(d); c.set(0, 0, 0).addScaledVector(right, a).addScaledVector(up, b).addScaledVector(d, e); L.target.position.copy(c); L.position.copy(c).addScaledVector(d, 45); L.target.updateMatrixWorld();
  }
  reflect(hide) {
    U.uReflK.value = 0; if (!this.wet || !Q.refl) return; const c = this.cam, r = this.rcam; c.updateMatrixWorld();
    // mirror about y=0: view' = view * S, and flip winding through a negative-determinant projection trick
    const S = new THREE.Matrix4().makeScale(1, -1, 1); r.matrixAutoUpdate = false; r.matrixWorldAutoUpdate = false; r.matrixWorld.multiplyMatrices(S, c.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); r.matrixWorldInverse.copy(r.matrixWorld).invert(); r.projectionMatrix.copy(c.projectionMatrix);
    // oblique near plane so nothing below the floor leaks in
    const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), -.02).applyMatrix4(r.matrixWorldInverse), q = new THREE.Vector4(), cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), e = r.projectionMatrix.elements;
    q.x = (Math.sign(cp.x) + e[8]) / e[0]; q.y = (Math.sign(cp.y) + e[9]) / e[5]; q.z = -1; q.w = (1 + e[10]) / e[14]; cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w; r.projectionMatrixInverse.copy(r.projectionMatrix).invert();
    U.uReflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(S).multiply(c.matrixWorldInverse); // floor point -> same texel as its mirror
    hide.forEach(o => { o.userData.v = o.visible; o.visible = false; }); const su = this.r.shadowMap.autoUpdate; this.r.shadowMap.autoUpdate = false; U.uRefl.value = null; this.r.setRenderTarget(this.rf); this.r.setClearColor(this.atm.clear, 1); this.r.clear(); this.r.render(this.scene, r); this.r.shadowMap.autoUpdate = su; hide.forEach(o => o.visible = o.userData.v); U.uRefl.value = this.rf.texture; U.uReflK.value = 1;
  }
  render(hide = []) {
    const r = this.r; r.info.reset(); U.uCam.value.copy(this.cam.position); this.sky.position.copy(this.cam.position); const cc = this.atm.clear ||= new THREE.Color(...this.atm.fogA); r.setClearColor(cc, 1);
    this.reflect(hide); r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, this.cam);
    const C = this.chain, D = this.mDown.uniforms; let src = this.rt; D.th.value = this.atm.bloomT ?? 1.2; for (const c of C) { D.t.value = src.texture; D.p.value.set(1 / c.width * .75, 1 / c.height * .75); this.fs(this.mDown, c); D.th.value = 0; src = c; }
    const P = this.mUp.uniforms; for (let i = C.length - 1; i > 0; i--) { P.t.value = C[i].texture; P.p.value.set(1 / C[i].width, 1 / C[i].height); P.k.value = .9; this.fs(this.mUp, C[i - 1], false); }
    const O = this.mOut.uniforms; if (Q.ssao) { const A = this.mAO.uniforms, t = Math.tan(this.cam.fov * Math.PI / 360); A.d.value = this.rt.depthTexture; A.p.value.set(1 / this.W, 1 / this.H); A.pr.value.set(t * this.cam.aspect, t, 0, 0); A.nr.value = this.cam.near; A.fr.value = this.cam.far; this.fs(this.mAO, this.ao); }
    O.t.value = this.rt.texture; O.b.value = C[0].texture; O.ao.value = this.ao.texture; O.aok.value = Q.ssao; O.p.value.set(1 / this.ao.width, 1 / this.ao.height); O.blur.value = this.blur; O.pain.value = this.pain; O.fade.value = this.fade; O.exp_.value = this.exposure; this.fs(this.mOut, null);
  }
}
