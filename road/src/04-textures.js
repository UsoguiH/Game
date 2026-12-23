// =====================================================================
// 4. PROCEDURAL TEXTURES (rendered once on the GPU at load, all tileable)
// =====================================================================
const FSQ_VERT = /* glsl */`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
const FSQ = (() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
  const mesh = new THREE.Mesh(g); mesh.frustumCulled = false;
  const scene = new THREE.Scene(); scene.add(mesh);
  const cam = new THREE.Camera();
  return (renderer, mat, target) => { mesh.material = mat; renderer.setRenderTarget(target); renderer.render(scene, cam); };
})();
const fsMat = (frag, uniforms = {}, defines = {}) => new THREE.ShaderMaterial({ vertexShader: FSQ_VERT, fragmentShader: frag, uniforms, defines, depthTest: false, depthWrite: false, toneMapped: false });

const GLSL_TILE = /* glsl */`
varying vec2 vUv;
vec2 h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float gn(vec2 p,float per){ vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
  #define G(o) dot(normalize(h2(mod(i+o,per)+.5+per)*2.-1.+1e-4),f-o)
  return mix(mix(G(vec2(0,0)),G(vec2(1,0)),u.x),mix(G(vec2(0,1)),G(vec2(1,1)),u.x),u.y); }
float fb(vec2 p,float per,int o){ float a=.5,s=0.; for(int i=0;i<o;i++){ s+=a*gn(p*per+float(i)*per*3.,per); per*=2.; a*=.53; } return s; }
float rid(vec2 p,float per,int o){ float a=.5,s=0.; for(int i=0;i<o;i++){ s+=a*(1.-abs(gn(p*per,per))*2.4); per*=2.; a*=.5; } return s; }
vec3 vor(vec2 p,float per){ vec2 i=floor(p*per),f=fract(p*per); float a=8.,b=8.,id=0.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y),h=h2(mod(i+g,per)+per*2.1),r=g+.1+.8*h-f; float d=dot(r,r); if(d<a){ b=a; a=d; id=h.x; } else if(d<b) b=d; } return vec3(sqrt(a),sqrt(b),id); }
`;
const ANISO = +(new URLSearchParams(location.search).get('aniso') || 1);      // the lens always looks down at the stone, so stretched texture samples buy nothing and cost a great deal
function buildTextures(renderer) {
  const rt = (n) => new THREE.WebGLRenderTarget(n, n, { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: ANISO });
  // R large soft shapes, G erosion pits, B cracks (1 = crack), A grain
  const heights = /* glsl */`
    vec4 H(vec2 u){
      vec2 w=vec2(fb(u+.13,4.,3),fb(u+.71,4.,3))*.09;
      float r=fb(u+w,3.,6)*.9+.5;
      float pits=vor(u+w*.6,14.).x, g=rid(u+w,5.,4)*.62; g=g*.75+.25*smoothstep(.05,.55,pits);
      vec3 v=vor(u+w*1.6+fb(u,16.,2)*.012,5.); float c=(1.-smoothstep(.0,.045,v.y-v.x))*smoothstep(-.12,.2,fb(u+.4,3.,3));
      vec3 v2=vor(u-w*1.1+fb(u,24.,2)*.01,11.); c=max(c,(1.-smoothstep(.0,.05,v2.y-v2.x))*.6*smoothstep(.05,.3,fb(u+.9,4.,3)));
      float a=fb(u,48.,3)*.8+.5;
      return vec4(r,g,c,a);
    }`;
  const N = rt(1024), G = rt(1024), C = rt(512), W = rt(512);
  FSQ(renderer, fsMat(GLSL_TILE + heights + `void main(){ gl_FragColor=sat4(H(vUv)); }`.replace('sat4', 'clamp').replace('H(vUv)', 'H(vUv),0.,1.')), N);
  FSQ(renderer, fsMat(GLSL_TILE + heights + /* glsl */`
    float hm(vec2 u){ vec4 h=H(u); return h.g*1.0+h.r*.8-h.b*.10; } float hf(vec2 u){ vec4 h=H(u); return h.a+h.g*.35; }
    void main(){ float e=1./1024.; vec2 m=vec2(hm(vUv+vec2(e,0))-hm(vUv-vec2(e,0)),hm(vUv+vec2(0,e))-hm(vUv-vec2(0,e)));
      vec2 f=vec2(hf(vUv+vec2(e,0))-hf(vUv-vec2(e,0)),hf(vUv+vec2(0,e))-hf(vUv-vec2(0,e)));
      gl_FragColor=vec4(clamp(m*5.,-1.,1.)*.5+.5,clamp(f*3.,-1.,1.)*.5+.5); }`), G);
  FSQ(renderer, fsMat(GLSL_TILE + /* glsl */`
    void main(){ vec2 w=vec2(fb(vUv,6.,3),fb(vUv+.5,6.,3))*.055; vec3 v=vor(vUv+w,7.); float d=v.y-v.x;
      float c=exp(-d*9.)*.85+exp(-d*2.6)*.35; c*=.75+.9*fb(vUv+.2,5.,3); gl_FragColor=vec4(clamp(c,0.,1.),0,0,1); }`), C);
  // calm water: rounded swell normals (rg) and fine wind ripples (ba), no stone detail in them
  FSQ(renderer, fsMat(GLSL_TILE + /* glsl */`
    float a(vec2 u){ vec2 w=vec2(fb(u,3.,2),fb(u+.5,3.,2))*.10; return fb(u+w,5.,3); } float b(vec2 u){ vec2 w=vec2(fb(u+.2,5.,2),fb(u+.7,5.,2))*.06; float r=fb((u+w),13.,3); return r-abs(r)*.35; }
    void main(){ float e=1./512.; gl_FragColor=vec4(clamp(vec4(a(vUv+vec2(e,0))-a(vUv-vec2(e,0)),a(vUv+vec2(0,e))-a(vUv-vec2(0,e)),b(vUv+vec2(e,0))-b(vUv-vec2(e,0)),b(vUv+vec2(0,e))-b(vUv-vec2(0,e)))*vec4(14.,14.,6.,6.),-1.,1.)*.5+.5); }`), W);
  U.tWave.value = W.texture; U.tNoise.value = N.texture; U.tNoiseN.value = G.texture; U.tCaustic.value = C.texture;
}

// Procedural dusk sky -> PMREM. Metal, water and glass reflect this.
const GLSL_SKY = /* glsl */`
vec3 skyDome(vec3 d,vec3 s){
  float az=dot(normalize(d.xz+1e-5),normalize(s.xz))*.5+.5, h=d.y; az=clamp(az,0.,1.);   // rounding can push this below 0, and pow() of a negative is NaN on real GPUs
  vec3 zen=mix(vec3(.065,.105,.21),vec3(.075,.21,.29),az), hor=mix(vec3(.17,.20,.31),vec3(1.65,.72,.30),pow(az,2.2));
  vec3 mid=mix(vec3(.12,.17,.29),vec3(.62,.38,.33),pow(az,1.6));
  vec3 c=mix(hor,mid,smoothstep(.0,.22,h)); c=mix(c,zen,smoothstep(.12,.75,h));
  float sd=max(dot(d,s),0.); c+=vec3(1.6,.75,.3)*pow(sd,10.)*.55+vec3(3.,1.7,.8)*pow(sd,90.);
  vec3 g=mix(vec3(.10,.085,.09),vec3(.40,.20,.115),az);
  return mix(c,g,smoothstep(.02,-.10,h));
}`;
function buildSky(renderer) {
  const s = new THREE.Scene();
  const m = new THREE.Mesh(new THREE.SphereGeometry(50, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, toneMapped: false, uniforms: { s: { value: U.uSunDir.value } },
    vertexShader: `varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 d; uniform vec3 s;` + GLSL_SKY + `void main(){ gl_FragColor=vec4(skyDome(normalize(d),s),1.); }` }));
  s.add(m);
  const p = new THREE.PMREMGenerator(renderer), r = p.fromScene(s, 0, 0.1, 100);
  U.tEnv.value = r.texture;
  const h = r.height, mip = Math.log2(h) - 2;
  ENV_DEFINES.CUBEUV_TEXEL_WIDTH = (1 / (3 * Math.max(2 ** mip, 112))).toFixed(9);
  ENV_DEFINES.CUBEUV_TEXEL_HEIGHT = (1 / h).toFixed(9);
  ENV_DEFINES.CUBEUV_MAX_MIP = mip.toFixed(1);
  p.dispose();
}
const ENV_DEFINES = {};
