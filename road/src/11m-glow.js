// =====================================================================
// 11m. WHAT SHADOW AND FIRE LEAVE BEHIND: the dark door on the water with its gold hem, the ring that closes on the beat,
//      the ribbon of light behind the courier, and the embers that hang along the way
// =====================================================================
const DECAL = GLSL_COMMON + GLSL_SCREEN + `vec3 floorAt(float y){ vec2 uv=gl_FragCoord.xy/uRes; vec3 P=worldAt(uv); if(P.y>y+.30) discard; if(P.y<y){ vec3 d=normalize(P-uCam); P=uCam+d*((y-uCam.y)/d.y); } return P; }`;
const decalQuad = () => { const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); return g; };
// the shadow of a pillar, thrown by the courier's own light
function makeDoor() {
  const u = { uAt: { value: V3() }, uDir: { value: new THREE.Vector2(0, 1) }, uLen: { value: 0 }, uWid: { value: .5 }, uK: { value: 0 }, uHot: { value: 0 }, uRing: { value: new THREE.Vector4(0, 0, 9, 0) }, uSea: { value: 0 } };
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, ...S, ...u }, vertexShader: `uniform vec3 uAt; void main(){ vec3 p=vec3(uAt.x,uAt.y,uAt.z)+position*15.; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `uniform vec3 uAt; uniform vec2 uDir; uniform float uLen,uWid,uK,uHot,uSea; uniform vec4 uRing;` + DECAL + /* glsl */`void main(){ vec3 P=floorAt(uAt.y); vec2 q=P.xz-uAt.xz; float al=dot(q,uDir), cr=dot(q,vec2(-uDir.y,uDir.x));
      float n=texture(tNoise,P.xz*.35+uTime*.02).r-.5, w=uWid*(1.+al*.20)+n*.05, e=w-abs(cr), end=uLen-al+n*.25; float in_=smoothstep(-.03,.05,e)*smoothstep(-.05,.25,al)*smoothstep(-.05,.35,end)*uK;
      float hem=(exp(-abs(e)*16.)+.35*exp(-abs(e)*4.5))*smoothstep(-.1,.5,al)*smoothstep(-.3,.3,end)*uK; float tip=exp(-abs(end)*7.)*smoothstep(-.1,.25,e)*uK; float run=pow(.5+.5*sin(al*3.2-uTime*11.),6.)*smoothstep(.0,.3,e)*in_;
      vec3 g=vec3(1.,.55,.16); vec3 c=g*(hem*(.8+1.6*uHot)+tip*(1.1+2.*uHot)+run*.14*(.3+uHot));
      float r=length(P.xz-uRing.xy), ring=exp(-pow((r-uRing.z)*(13.-3.*min(uRing.z,2.)),2.))*uRing.w; c+=mix(g,vec3(1.,.86,.6),uHot)*ring*2.6; float a=in_*.93; gl_FragColor=vec4(c,sat(a)); }` });
  const o = new THREE.Mesh(decalQuad(), m); o.renderOrder = 2; o.frustumCulled = false; o.u = u; return o;
}
// rings that open where a leap begins
const RN = 6;
function makeRings() {
  const g = new THREE.InstancedBufferGeometry(), b = decalQuad(); g.setAttribute('position', b.attributes.position); g.setIndex(b.index); const a = new THREE.InstancedBufferAttribute(new Float32Array(RN * 4), 4), d = new THREE.InstancedBufferAttribute(new Float32Array(RN * 4), 4); a.setUsage(THREE.DynamicDrawUsage); d.setUsage(THREE.DynamicDrawUsage); g.setAttribute('iA', a); g.setAttribute('iB', d); g.instanceCount = RN;
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uSea: { value: 0 } }, vertexShader: `attribute vec4 iA,iB; varying vec4 vA,vB; void main(){ vA=iA; vB=iB; vec3 p=iA.xyz+position*iB.y*2.4; gl_Position=iB.x>=1.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `varying vec4 vA,vB; uniform float uSea;` + DECAL + `void main(){ vec3 P=floorAt(vA.y); float t=vB.x,r=length(P.xz-vA.xz),R=vB.y*(1.-pow(1.-t,3.)),n=texture(tNoise,P.xz*.3).r-.5; float w=mix(16.,5.,t); float c=exp(-pow((r-R+n*.25*t)*w,2.))+.25*exp(-pow((r-R*.72)*w*.8,2.)); gl_FragColor=vec4(mix(vec3(1.,.80,.5),vec3(1.,.42,.10),t)*c*pow(1.-t,1.6)*vB.z,1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 3; o.list = Array.from({ length: RN }, () => ({ t: 1, T: 1 })); o.k = 0;
  o.add_ = (x, y, z, r, k, T = .8) => { const i = o.k = (o.k + 1) % RN; o.list[i] = { t: 0, T }; a.setXYZW(i, x, y, z, 0); d.setXYZW(i, 0, r, k, 0); a.needsUpdate = true; };
  o.step = dt => { o.list.forEach((e, i) => { e.t = Math.min(1, e.t + dt / e.T); d.setX(i, e.t); }); d.needsUpdate = true; }; for (let i = 0; i < RN; i++) d.setX(i, 1); return o;
}
// the ribbon
const TN = 46;
function makeTrail() {
  const g = new THREE.BufferGeometry(), p = new Float32Array(TN * 6), q = new Float32Array(TN * 4), id = []; g.setAttribute('position', new THREE.BufferAttribute(p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aQ', new THREE.BufferAttribute(q, 2).setUsage(THREE.DynamicDrawUsage)); for (let i = 0; i < TN - 1; i++) { const a = i * 2; id.push(a, a + 1, a + 3, a, a + 3, a + 2); } g.setIndex(id);
  const m = new THREE.ShaderMaterial({ ...FXBASE, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uK: { value: 0 } }, vertexShader: `attribute vec2 aQ; varying vec2 q; varying vec3 vP; void main(){ q=aQ; vP=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 q; varying vec3 vP; uniform float uK;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float a=1.-q.x, v=1.-abs(q.y), n=texture(tNoise,vec2(q.x*.8-uTime*.35,q.y*.12)).r; float c=pow(v,3.)*pow(a,1.5)*(.45+1.2*n)+pow(v,16.)*a*1.7; gl_FragColor=vec4(mix(vec3(1.,.22,.04),vec3(1.,.74,.36),pow(v,5.)*a)*c*uK*softDepth(vP,.05),1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 5; o.pts = Array.from({ length: TN }, () => ({ v: V3(), w: 0 })); o.K = 0; const A = V3(), B = V3(), C = V3();
  o.push = (v, w) => { const l = o.pts.pop(); l.v.copy(v); l.w = w; o.pts.unshift(l); };
  o.show = (v, cam) => { o.pts[0].v.copy(v); const L = o.pts; for (let i = 0; i < TN; i++) { const c = L[i], n = L[Math.min(i + 1, TN - 1)], r = L[Math.max(i - 1, 0)]; A.copy(r.v).sub(n.v); B.copy(cam.position).sub(c.v); C.crossVectors(A, B); const l = C.length(); if (l > 1e-5) C.multiplyScalar(.21 * c.w * (1 - i / TN * .6) / l); else C.set(0, 0, 0); for (const s of [0, 1]) { const k = (i * 2 + s) * 3, e = s ? 1 : -1; p[k] = c.v.x + C.x * e; p[k + 1] = c.v.y + C.y * e; p[k + 2] = c.v.z + C.z * e; q[(i * 2 + s) * 2] = i / (TN - 1); q[(i * 2 + s) * 2 + 1] = e; } } g.attributes.position.needsUpdate = g.attributes.aQ.needsUpdate = true; m.uniforms.uK.value = o.K; o.visible = o.K > .01; }; return o;
}
// embers along the way: small lights that want to be taken
function makeEmbers(max) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('iA', a); g.instanceCount = 0;
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S }, vertexShader: `attribute vec4 iA; varying vec2 q; varying vec3 vP; varying float vK; void main(){ q=position.xy; vK=min(1.,iA.w); vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); vP=iA.xyz+(r*q.x+u*q.y)*.42*iA.w; gl_Position=iA.w<.01?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `varying vec2 q; varying vec3 vP; varying float vK;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float r=length(q); if(r>1.) discard; float c=exp(-r*r*70.)*7.+pow(1.-r,3.)*.75; float s=exp(-abs(q.x)*34.)*pow(1.-min(1.,abs(q.y)*1.3),3.)+exp(-abs(q.y)*34.)*pow(1.-min(1.,abs(q.x)*1.3),3.); gl_FragColor=vec4(mix(vec3(1.,.42,.10),vec3(1.,.82,.5),exp(-r*r*30.))*(c+s*.9)*vK*softDepth(vP,.05),1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 6; o.a = a; o.max = max; return o;
}
