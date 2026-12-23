// =====================================================================
// 10. WATER, AIR EFFECTS, GLASS AND FLAME (drawn over the finished opaque image)
// =====================================================================
const S = {                                                    // screen-space inputs shared by every overlay
  tScene: { value: null }, tDepth: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uVP: { value: new THREE.Matrix4() }, uIVP: { value: new THREE.Matrix4() },
};
const GLSL_SCREEN = /* glsl */`
uniform sampler2D tScene; uniform highp sampler2D tDepth; uniform vec2 uRes; uniform mat4 uVP,uIVP;
vec3 worldAt(vec2 uv){ float d=textureLod(tDepth,uv,0.).r; vec4 c=uIVP*vec4(uv*2.-1.,d*2.-1.,1.); return c.xyz/c.w; }
`;
// Real shoreline map: look straight down from the water plane. Seeing a back face, or nothing,
// means we are inside something solid. Then a distance transform gives foam its true contour.
function buildShoreMap(renderer, meshes, r, wy = 0, W = 1024, H = 768) {
  const cam = new THREE.OrthographicCamera(-r.z / 2, r.z / 2, r.w / 2, -r.w / 2, 0, 12);
  cam.position.set(r.x + r.z / 2, wy + .012, r.y + r.w / 2); cam.up.set(0, 0, -1); cam.lookAt(cam.position.x, wy - 5, cam.position.z); cam.updateMatrixWorld();
  const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `void main(){ gl_FragColor=vec4(gl_FrontFacing?gl_FragCoord.z*12./8.:0.,gl_FrontFacing?1.:0.,0.,1.); }` });
  const rt = new THREE.WebGLRenderTarget(W, H), sc = new THREE.Scene(); for (const g of meshes) sc.add(new THREE.Mesh(g, mat));
  renderer.setRenderTarget(rt); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(sc, cam);
  const px = new Uint8Array(W * H * 4); renderer.readRenderTargetPixels(rt, 0, 0, W, H, px); rt.dispose();
  const INF = 1e9, f = new Float32Array(W * H); for (let i = 0; i < W * H; i++) f[i] = px[i * 4 + 1] > 127 ? INF : 0;
  edt2(f, W, H);
  const out = new Uint16Array(W * H * 4), hf = THREE.DataUtils.toHalfFloat, one = hf(1), m = r.z / W;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const s = (H - 1 - y) * W + x, d = y * W + x; out[d * 4] = hf(px[s * 4] / 255 * 8); out[d * 4 + 1] = hf(Math.min(8, Math.sqrt(Math.min(f[s], 1e6)) * m)/8); out[d * 4 + 2] = 0; out[d * 4 + 3] = one; }
  const t = new THREE.DataTexture(out, W, H, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; mat.dispose(); return t;
}
const WATER_U = { uShallow: { value: V3() }, uDeep: { value: V3() }, uW: { value: new THREE.Vector4(1, 1, 1, 1) }, uClar: { value: .6 }, uGlintDir: { value: V3() } };
function makeWater(x0, z0, w, h, y = 0) {
  const g = new THREE.PlaneGeometry(w, h, 1, 1); g.rotateX(-Math.PI / 2); g.translate(x0 + w / 2, y, z0 + h / 2);
  const m = new THREE.ShaderMaterial({ uniforms: { ...U, ...S, ...WATER_U }, defines: { ...ENV_DEFINES }, depthTest: false, depthWrite: false, transparent: false, toneMapped: false,
    vertexShader: `varying vec3 vP; void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `varying vec3 vP; uniform vec4 uWLamp[6]; uniform vec3 uShallow,uDeep,uGlintDir; uniform vec4 uW; uniform float uClar;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SKY + /* glsl */`
    vec2 waveG(vec2 p){
      vec2 a=texture(tWave,p*.052+uTime*vec2(.0055,-.0090)).rg-.5, b=texture(tWave,p*.121+uTime*vec2(-.0110,-.0075)+.3).ba-.5, c=texture(tWave,p*.31+uTime*vec2(.019,-.014)+.6).ba-.5;
      return a*.26+b*.20+c*.13;
    }
    void main(){
      vec2 uv=gl_FragCoord.xy/uRes; vec3 P=vP; float dv=textureLod(tDepth,uv,0.).r;
      if(dv<gl_FragCoord.z) discard;
      vec3 V=normalize(uCam-P);
      vec2 suv=(P.xz-uShoreRect.xy)/uShoreRect.zw; vec2 sh=texture(tShore,suv).rg; float shore=sh.g*8.;
      float gustA=smoothstep(.35,.7,texture(tNoise,P.xz*.017+uTime*vec2(-.006,-.003)).r);
      vec2 wg=waveG(P.xz)*uW.x*(.35+.9*gustA);
      wg*=mix(.45,1.,smoothstep(.0,1.2,shore));
      // the ripples the courier makes
      vec2 re=vec2(uRipRect.z/512.,uRipRect.w/256.); vec4 rp=rippleAt(P.xz); vec2 rg=vec2(rippleAt(P.xz+vec2(re.x,0.)).r-rippleAt(P.xz-vec2(re.x,0.)).r,rippleAt(P.xz+vec2(0.,re.y)).r-rippleAt(P.xz-vec2(0.,re.y)).r)/(2.*re); wg+=clamp(rg*2.3,-1.1,1.1); float ringH=rp.b;
      vec3 N=normalize(vec3(-wg.x,1.,-wg.y));
      // refraction
      vec3 B=worldAt(uv); float len=distance(P,B);
      vec2 off=(mat3(uVP)*vec3(N.x,0.,N.z)).xy*.05*sat(len*.55);
      vec2 ruv=uv+off*vec2(uRes.y/uRes.x,1.)*.9; vec3 B2=worldAt(ruv); if(B2.y>uWaterY+.03||textureLod(tDepth,ruv,0.).r<gl_FragCoord.z){ ruv=uv; B2=B; }
      vec3 bed=textureLod(tScene,ruv,0.).rgb; float L=distance(P,B2), depth=max(uWaterY-B2.y,0.);
      vec3 T=exp(-L*vec3(1.55,.34,.30)*uClar);
      float vis=sunShadow(P,vec3(0.,1.,0.),1.,ign(gl_FragCoord.xy))*cloudShade(P);
      vis-=dFdx(vis)*(mod(floor(gl_FragCoord.x),2.)-.5); vis-=dFdy(vis)*(mod(floor(gl_FragCoord.y),2.)-.5); vis=sat(vis);
      vec3 light=uSkyCol*.72+uSunCol*vis*uSunDir.y*.62+uSunCol*.05;
      vec3 scat=mix(uShallow,uDeep,smoothstep(.15,3.6,depth+L*.16)); scat*=light*mix(1.05,.62,smoothstep(1.,4.5,depth));
      if(uDeepGlow.w>1.5) scat+=uDeepGlow.rgb*(.16+1.1*caustic(vec3(P.x+wg.x,uWaterY,P.z+wg.y)*.8))*smoothstep(.2,2.6,depth);
      vec3 col=bed*T+scat*(1.-exp(-L*.95*uClar));
      // reflection: march the depth buffer, fall back to the sky
      float nv=sat(dot(N,V)); float Fr=.02+.98*pow(1.-nv,5.); Fr=sat(Fr*1.7+.045)*uW.y;
      vec3 R=reflect(-V,normalize(vec3(-wg.x*.55,1.,-wg.y*.55))); R.y=abs(R.y);
      vec3 sky=skyDome(normalize(R+vec3(0.,.04,0.)),uSunDir)*.95*uEnvK; vec3 refl=sky; float t=.12, j=ign(gl_FragCoord.xy+3.7); float hit=0.;
      if(Fr>.012) for(int i=0;i<26;i++){ if(float(i)>=uQ.y) break; float st=(.14+t*.13)*uQ.w; t+=st*(i==0?.35+j*.5:1.); vec3 q=P+R*t; vec4 c=uVP*vec4(q,1.); vec3 s=c.xyz/c.w*.5+.5; if(s.x<0.||s.x>1.||s.y<0.||s.y>1.) break;
        vec3 w=worldAt(s.xy); float dq=distance(q,uCam),dw=distance(w,uCam); if(dw<dq&&dq-dw<st*1.7+.15&&w.y>uWaterY+.02){ vec2 e=smoothstep(vec2(0.),vec2(.08),s.xy)*smoothstep(vec2(1.),vec2(.92),s.xy); hit=e.x*e.y; refl=mix(sky,textureLod(tScene,s.xy,0.).rgb,hit); break; } }
      col=mix(col,refl,Fr);
      // broken sun path. The key light is a back light, so its streak is laid where the eye expects it
      vec3 N2=normalize(vec3(-wg.x*1.35,1.,-wg.y*1.35)); vec3 H=normalize(V+uGlintDir); float nh=sat(dot(N2,H));
      float gl=pow(nh,1100.)*20.+pow(nh,190.)*.42; gl*=.35+1.3*smoothstep(.35,.75,texture(tNoise,P.xz*.6+wg*.6+uTime*.01).g);
      col+=uSunCol*gl*vis*uW.z;
      // ripple crests catch the sun and the sky as thin moving lines
      { float rs=dot(rg,normalize(uGlintDir.xz)); float cr=smoothstep(.03,.30,rs)+.35*smoothstep(.05,.36,-rs); col*=1.-.30*smoothstep(.02,.22,-rs); col+=(uSunCol*vis*.46+uSkyCol*.34+uLCol[0]*.05/(1.+dot(P-uLPos[0].xyz,P-uLPos[0].xyz)))*cr*uW.z; }
      // lamps reflect as wobbling streaks
      for(int i=0;i<${MAX_LIGHTS};i++){ vec3 Lp=uLPos[i].xyz; if(Lp.y<-90.) continue; vec3 Lm=vec3(Lp.x,2.*uWaterY-Lp.y,Lp.z); vec3 d=normalize(Lm-uCam); float tt=(uWaterY-uCam.y)/d.y; vec2 hp=(uCam+d*tt).xz; vec2 q=P.xz+wg*1.5-hp; vec2 ax=normalize(uCam.xz-hp); float al=dot(q,ax),cr=dot(q,vec2(-ax.y,ax.x)); float s=exp(-cr*cr*26.)*exp(-pow(max(abs(al)-.1,0.)*1.1,2.)); if(s<.002) continue; s*=.35+.9*smoothstep(.35,.7,texture(tNoise,P.xz*vec2(.7)+uTime*.02+wg).r); col+=uLCol[i]*s*.055; }
      for(int i=0;i<6;i++){ vec4 Lp=uWLamp[i]; if(Lp.w<=0.) continue; vec3 d=normalize(vec3(Lp.x,2.*uWaterY-Lp.y,Lp.z)-uCam); float tt=(uWaterY-uCam.y)/d.y; vec2 hp=(uCam+d*tt).xz, q=P.xz+wg*1.7-hp, ax=normalize(uCam.xz-hp); float al=dot(q,ax),cr=dot(q,vec2(-ax.y,ax.x)),wd=1./(1.+Lp.w*.5); float s=exp(-cr*cr*20.*wd)*exp(-pow(max(abs(al)-.15,0.)*.85*sqrt(wd),2.)); if(s<.002) continue; s*=.25+1.1*smoothstep(.35,.7,texture(tNoise,P.xz*vec2(.7)+uTime*.02+wg).r); col+=uLampCol*s*Lp.w*.16; }
      // foam follows the real contour, broken by noise, with a fainter echo behind it
      float n=texture(tNoise,P.xz*.31+wg*.35+uTime*vec2(.004,-.007)).r, n2=texture(tNoise,P.xz*1.15-uTime*vec2(.006,.004)).r, br=sin(uTime*.55+P.x*.5+P.z*.35)*.5+.5;
      float e1=.045+.045*br+(n-.5)*.16, w1=.022+.030*smoothstep(.4,.7,n2);
      float f1=smoothstep(w1,w1*.35,abs(shore-max(e1,.02)))*smoothstep(.38,.58,n2*.6+n*.45); f1=max(f1,smoothstep(.05,.0,shore)*.55*smoothstep(.35,.6,n2));
      float e2=.27+.09*br+(n-.5)*.34; float f2=smoothstep(.030,.006,abs(shore-e2))*smoothstep(.48,.66,n2*.55+n*.5)*.42;
      float ff=smoothstep(.04,.42,ringH)*smoothstep(.40,.62,n2*.6+texture(tNoise,P.xz*2.7+rg*.2).g*.45+ringH*.12); float foam=sat(f1+f2+ff*1.05)*uW.w*step(.0001,sh.g+.01);
      vec3 fc=vec3(.86,.80,.72)*(uSkyCol*.8+uSunCol*(vis*uSunDir.y*1.15+.05));
      col=mix(col,fc,foam*.85);
      gl_FragColor=vec4(applyFog(col,P),1.);
    }` });
  const o = new THREE.Mesh(g, m); o.renderOrder = 0; o.frustumCulled = false; return o;
}
const FXBASE = { depthTest: false, depthWrite: false, transparent: true, toneMapped: false };
const GLSL_SOFT = /* glsl */`float softDepth(vec3 P,float k){ vec2 uv=gl_FragCoord.xy/uRes; float a=distance(worldAt(uv),uCam),b=distance(P,uCam); return smoothstep(0.,k,a-b); }`;
const BILL = /* glsl */`varying vec2 q; varying vec3 vP; uniform vec3 uPos; uniform vec2 uSize; uniform float uToCam;
  void main(){ q=position.xy*2.; vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]),f=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]); u=normalize(mix(u,vec3(0.,1.,0.),BILLUP));
  vP=uPos+r*position.x*uSize.x+u*position.y*uSize.y+f*uToCam; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const FLAME = { uPos: { value: V3() }, uSize: { value: new THREE.Vector2(.30, .36) }, uToCam: { value: 0.0 }, uLife: { value: 1 }, uLean: { value: 0 }, uFlick: { value: 1 } };
function makeFlame() {
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, ...S, ...FLAME }, vertexShader: BILL.replace('BILLUP', '1.'),
    fragmentShader: `varying vec2 q; varying vec3 vP; uniform float uLife,uLean,uFlick;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + /* glsl */`
    void main(){ vec2 p=q; float h=p.y*.5+.5; float t=uTime;
      float n1=texture(tNoise,vec2(p.x*.10+.3,p.y*.09-t*.21)).r-.5,n2=texture(tNoise,vec2(p.x*.24,p.y*.2-t*.42)+.4).r-.5;
      p.x+=(n1*1.1+n2*.55)*h*h*1.2-uLean*h*h;
      float w=.50*pow(sat(h*1.35+.02),.42)*pow(sat(1.-h),.78)*1.32*mix(.74,1.,uLife); float d=w-abs(p.x);
      float body=smoothstep(0.,.13,d), core=smoothstep(.10,.34,d+.10*(1.-h))*smoothstep(1.,.25,h);
      vec3 hot=mix(vec3(.9,.10,.02),vec3(1.,.70,.30),uLife),edge=mix(vec3(.5,.02,.01),vec3(1.,.26,.045),uLife);
      vec3 c=mix(edge*4.5,hot*11.,smoothstep(.02,.24,d)); c=mix(c,mix(vec3(1.,.27,.07)*9.,vec3(1.,.84,.54)*18.,uLife),core); c=mix(c,vec3(.30,.34,.9)*1.6,smoothstep(.16,.0,h)*.45);
      float a=body*softDepth(vP,.01)*uFlick; gl_FragColor=vec4(c*a,a*.9); }` });
  const f = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); f.renderOrder = 5; f.frustumCulled = false; return f;
}
function makeHalo(pos, size, col, k) {
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uPos: { value: pos }, uSize: { value: new THREE.Vector2(size, size) }, uToCam: { value: .35 }, uCol: { value: col }, uK: { value: k } }, vertexShader: BILL.replace('BILLUP', '0.'),
    fragmentShader: `varying vec2 q; varying vec3 vP; uniform vec3 uCol; uniform float uK;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float r=length(q); if(r>1.) discard; float a=pow(1.-r,2.6)+.35*pow(1.-r,9.); gl_FragColor=vec4(uCol*a*uK*mix(.55,1.,softDepth(vP,.8)),1.); }` });
  const f = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); f.renderOrder = 7; f.frustumCulled = false; return f;
}
function makeGlint() {
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uPos: { value: V3() }, uSize: { value: new THREE.Vector2(1, 1) }, uToCam: { value: .35 }, uK: { value: 0 } }, vertexShader: BILL.replace('BILLUP', '0.'),
    fragmentShader: `varying vec2 q; varying vec3 vP; uniform float uK;` + `void main(){ float r=length(q); if(r>1.) discard; vec2 a=abs(q); float s=exp(-a.y*26.)*pow(1.-min(1.,a.x),3.)+exp(-a.x*30.)*pow(1.-min(1.,a.y*1.25),3.); vec2 d=abs(mat2(.7071,.7071,-.7071,.7071)*q); s+=.35*(exp(-d.y*40.)*pow(1.-min(1.,d.x*1.8),3.)+exp(-d.x*40.)*pow(1.-min(1.,d.y*1.8),3.)); float c=exp(-r*r*46.); vec3 col=vec3(1.,.05,.24)*(s*2.6+pow(1.-r,4.)*.9)+vec3(1.,.72,.80)*(c*3.2+s*s*2.0); gl_FragColor=vec4(col*uK,1.); }` });
  const f = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); f.renderOrder = 8; f.frustumCulled = false; f.visible = false;
  f.aim = D => { let b = null; for (const e of D.foes) if (e.glint > .02 && !e.dead && (!b || e.glint > b.glint)) b = e; f.visible = !!b; if (b) { const u = m.uniforms, k = b.glint; b.world(u.uPos.value, SN.disc, 0, SN.r, .05); u.uK.value = Math.min(1.2, k) * 1.1; const z = 1.1 + .9 * (1.25 - k); u.uSize.value.set(z, z); } }; return f;
}
function makeGlass(geo) {
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, ...S }, vertexShader: `varying vec3 vP,vN; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `varying vec3 vP,vN;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + GLSL_SKY + /* glsl */`void main(){ vec3 N=normalize(vN),V=normalize(uCam-vP); if(dot(N,V)<0.) discard; float f=.04+.96*pow(sat(1.-dot(N,V)),4.); vec3 R=reflect(-V,N); vec3 c=skyDome(R,uSunDir)*uEnvK*f*.8;
      vec3 K=normalize(vec3(.55,.72,.42)); c+=vec3(1.,.93,.80)*smoothstep(.962,.985,dot(R,K))*.75; c+=uSunCol*pow(sat(dot(R,uSunDir)),260.)*2.5; float a=softDepth(vP,.004); gl_FragColor=vec4((c+vec3(.05,.028,.008))*a,(f*.6+.05)*a); }` });
  const g = new THREE.Mesh(geo, m); g.renderOrder = 6; return g;
}
function makeDust(n) {                                           // motes exist everywhere, but only show inside sunlight
  const g = new THREE.BufferGeometry(), p = new Float32Array(n * 3), r = RNG(3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p[i * 3] = r() * 26; p[i * 3 + 1] = r() * 8; p[i * 3 + 2] = r() * 26; s[i] = r(); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uC: { value: V3(-1, 0, -5) }, uPx: { value: 1 } },
    vertexShader: `attribute float aS; varying float vA; varying vec3 vP; uniform vec3 uC; uniform float uPx;` + GLSL_COMMON + `uniform vec3 uWind; void main(){ vec3 p=position; p.xz+=uWind.xy*uTime*(.10+.12*aS); p.y+=sin(uTime*.35+aS*40.)*.35-uTime*.02*aS; p.x+=sin(uTime*.5+aS*90.)*.18; vec3 o=vec3(uC.x-13.,uC.y,uC.z-13.); p=mod(p-o,vec3(26.,8.,26.))+o; vP=p; float v=sunShadowFast(p); vA=v*(.35+.65*sin(uTime*(.6+aS)+aS*60.)*.5+.3)*smoothstep(7.8,5.,p.y-uC.y); vec4 c=projectionMatrix*viewMatrix*vec4(p,1.); gl_Position=c; gl_PointSize=uPx*(.9+1.5*aS*aS)*30./c.w; if(v<.02) gl_Position=vec4(2.,2.,2.,1.); }`,
    fragmentShader: `varying float vA; varying vec3 vP;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float r=length(gl_PointCoord-.5)*2.; if(r>1.) discard; gl_FragColor=vec4(uSunCol*.34*vA*(1.-r)*softDepth(vP,.2),1.); }` });
  const o = new THREE.Points(g, m); o.renderOrder = 8; o.frustumCulled = false; o.centre = m.uniforms.uC.value; return o;
}
function makeWaterfall(a, w, h, nrm, seed) {                    // ribbon of falling water, plus breath of mist at its foot
  const g = new THREE.PlaneGeometry(1, 1, 8, 40), m = new THREE.ShaderMaterial({ ...FXBASE, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, ...S, uA: { value: a }, uB: { value: new THREE.Vector4(w, h, nrm, seed) } },
    vertexShader: `uniform vec3 uA; uniform vec4 uB; varying vec2 q; varying vec3 vP; void main(){ q=vec2(position.x*2.,.5-position.y); float s=q.y; vec3 f=vec3(sin(uB.z),0.,cos(uB.z)),r=vec3(f.z,0.,-f.x); vP=uA+r*position.x*uB.x*(1.+.45*s)+f*(sqrt(s)*3.2)-vec3(0.,1.,0.)*s*uB.y; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `varying vec2 q; varying vec3 vP; uniform vec4 uB;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float n=texture(tNoise,vec2(q.x*.16+uB.w,q.y*.55-uTime*.10)).r,n2=texture(tNoise,vec2(q.x*.5+uB.w,q.y*1.4-uTime*.21)).r; float st=texture(tNoise,vec2(q.x*.85+uB.w,q.y*.16-uTime*.055)).r*.6+texture(tNoise,vec2(q.x*2.1+uB.w*3.,q.y*.34-uTime*.12)).g*.4; float wd=.42+.58*smoothstep(0.,.8,q.y); float a=smoothstep(1.,.25,abs(q.x)/wd+(n-.5)*1.1)*smoothstep(.36,.66,st+.10*n2)*smoothstep(.0,.16,q.y+(st-.5)*.12)*mix(.80,.30,q.y); a=sat(a+smoothstep(.55,.9,q.y)*.16*(1.-abs(q.x))*(.5+n))*smoothstep(1.,.70,q.y+(n2-.5)*.10)*smoothstep(1.,.80,abs(q.x))*softDepth(vP,.6); vec3 c=vec3(.80,.86,.86)*(uSkyCol*1.1+uSunCol*.20); gl_FragColor=vec4(applyFog(c,vP)*a,a); }` });
  const o = new THREE.Mesh(g, m); o.renderOrder = 1; o.frustumCulled = false; return o;
}
// the gate shines up through the dust of the canyon, so its light can be found from every open place
function makeBeam(pos) {
  const g = new THREE.PlaneGeometry(1, 1, 1, 1), m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uPos: { value: pos }, uK: { value: 0 } },
    vertexShader: `uniform vec3 uPos,uCam; varying vec2 q; varying vec3 vP; void main(){ q=vec2(position.x*2.,position.y+.5); vec3 f=uCam-uPos; f.y=0.; f=normalize(f); vec3 r=vec3(f.z,0.,-f.x); vP=uPos+r*q.x*17.*(.55+.75*q.y)+vec3(0.,1.,0.)*q.y*58.; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `varying vec2 q; varying vec3 vP; uniform float uK;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ float n=texture(tNoise,vec2(q.x*.13,q.y*.22-uTime*.006)).r, n2=texture(tNoise,vec2(q.x*.30+.4,q.y*.10+uTime*.003)).g; float x=abs(q.x), a=exp(-x*x*4.2)*(1.-smoothstep(.8,1.,x)); float ray=.65+.7*smoothstep(.35,.7,n2); a*=smoothstep(0.,.05,q.y)*pow(1.-q.y,1.25)*(.55+.9*n)*ray; gl_FragColor=vec4(vec3(1.,.56,.20)*a*uK*1.5*softDepth(vP,6.),1.); }` });
  const o = new THREE.Mesh(g, m); o.renderOrder = 2; o.frustumCulled = false; return o;
}
function makeBirds(centre) {
  const n = 11, v = [], id = [], w = []; for (let i = 0; i < n; i++) for (const s of [-1, 1]) for (const [x, z, k] of [[0, .16, 0], [0, -.16, 0], [.55, .02, .55], [.55, .02, .55], [0, -.16, 0], [.55, -.10, .55], [.55, .02, .55], [.55, -.10, .55], [1.15, -.24, 1.2]]) { v.push(x * s, 0, z); id.push(i); w.push(k); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('aI', new THREE.Float32BufferAttribute(id, 1)); g.setAttribute('aW', new THREE.Float32BufferAttribute(w, 1));
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...U, uC: { value: centre } }, vertexShader: `attribute float aI,aW; uniform float uTime; uniform vec3 uC; void main(){ float a=uTime*(.055+.006*sin(aI*7.))+aI*.19+sin(aI*3.1)*.4,R=17.+4.*sin(aI*2.3); vec3 c=uC+vec3(cos(a)*R,3.*sin(aI*1.7+uTime*.13),sin(a)*R*.8); vec3 f=normalize(vec3(-sin(a),0.,cos(a)*.8)),r=vec3(f.z,0.,-f.x); float fl=sin(uTime*5.5+aI*2.)*smoothstep(-.2,.5,sin(uTime*.4+aI)); vec3 p=c+r*position.x*.42+f*position.z*.6+vec3(0.,1.,0.)*aW*(fl*.26+.06); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`, fragmentShader: `void main(){ gl_FragColor=vec4(.10,.085,.10,1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; return o;
}

// the secret behind the wall: a thin warm line that creeps out over the floor where no lamp stands
function makeLeak(l) {
  const g = new THREE.PlaneGeometry(1, 1, 1, 1), m = new THREE.ShaderMaterial({ ...FXBASE, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { ...U, ...S, uPos: { value: new THREE.Vector4(l.x, l.y, l.z, l.w) } },
    vertexShader: `uniform vec4 uPos; varying vec2 q; varying vec3 vP; void main(){ q=vec2(position.x+.5,position.y*2.); vP=uPos.xyz+vec3(q.x*1.5-.05,.012,q.y*uPos.w*.62); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `varying vec2 q; varying vec3 vP;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + `void main(){ if(worldAt(gl_FragCoord.xy/uRes).y>vP.y+.07) discard; float e=1.-smoothstep(.70,.86,abs(q.y)+.10*(texture(tNoise,vec2(q.y*.4,.2)).r-.5)), n=texture(tNoise,vec2(q.y*.55,uTime*.012)).r, n2=texture(tNoise,vP.xz*.9).a, br=.80+.20*sin(uTime*.8+sin(uTime*.37)*2.); float line=exp(-q.x*q.x*900.)*7.+exp(-q.x*5.5)*.55*(.4+1.2*n); gl_FragColor=vec4(vec3(1.,.56,.19)*line*e*br*(.6+.8*n2),1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 3; return o;
}
