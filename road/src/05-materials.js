// =====================================================================
// 5. MATERIALS
//    One vertex program (wind, instancing, baked light) and one lighting
//    model. Each material only supplies its own surface() function.
// =====================================================================
const GLSL_WIND = /* glsl */`
uniform vec3 uWind; uniform vec3 uHero;
float gust(vec2 p){ float s=dot(p,uWind.xy); return .55+.3*sin(s*.32-uTime*1.05)+.22*sin(s*.11-uTime*.47+1.7)+.12*sin(s*.9-uTime*2.3); }
vec3 windAt(vec3 p,float flex,float flutter,float ph){
  float g=gust(p.xz)*uWind.z; vec3 d=vec3(uWind.x,0.,uWind.y);
  vec3 o=d*g*flex*.34; o.y-=g*g*flex*.10;
  o+=vec3(sin(uTime*3.1+ph+p.x*2.),.7*sin(uTime*3.7+ph*1.7+p.z*2.3),cos(uTime*2.7+ph+p.y*2.))*flutter*g*.05;
  return o;
}`;
const VERT = /* glsl */`
#ifndef TNOISE_IN_VERT
uniform float uTime;
#endif
${GLSL_WIND}
attribute vec4 aCol;
#ifdef LIFT
uniform float uLift;
#endif
#ifdef BAKE_ATTR
attribute vec4 aBake,aLit; attribute vec3 aDir;
#elif defined(BAKE_INST)
attribute vec4 iBake,iTint,iLit;
#else
uniform vec4 uObjBake,uObjLit; uniform vec3 uObjDir;
#endif
#ifdef BONES
attribute vec3 aSkin; uniform mat4 uBones[BONES];
#endif
#if FLEX==4
uniform sampler2D tRipple; uniform vec4 uRipRect;
#endif
varying vec3 vP,vN; varying vec4 vCol,vBake; varying vec4 vLit; varying vec3 vDir; varying vec2 vUv; varying vec3 vO;
void main(){
  vec4 p=vec4(position,1.); vec3 n=normal;
  #ifdef LIFT
  p.y-=uLift;
  #endif
  #ifdef BONES
  { mat4 b=uBones[int(aSkin.x+.5)]*(1.-aSkin.z)+uBones[int(aSkin.y+.5)]*aSkin.z; p=b*p; n=mat3(b)*n; }
  #endif
  #ifdef USE_INSTANCING
  p=instanceMatrix*p; mat3 m=mat3(instanceMatrix); n=m*(n/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2])));
  float ph=instanceMatrix[3].x*3.7+instanceMatrix[3].z*2.3;
  #else
  float ph=0.;
  #endif
  vec4 w=modelMatrix*p; n=normalize(mat3(modelMatrix)*n);
  #if FLEX==1
  { float f=uv.y*uv.y; w.xyz+=windAt(w.xyz,f*1.25,f*2.2+uv.x*uv.y*1.6,ph+uv.y*3.); }
  #elif FLEX==2
  { float f=uv.y*uv.y; vec3 o=windAt(w.xyz,f*.85,f*1.2,ph); vec2 a=w.xz-uHero.xz; float d=length(a); o.xz+=a/max(d,.05)*f*.45*smoothstep(1.1,.2,d); o.y-=f*.2*smoothstep(1.,.2,d); w.xyz+=o; }
  #elif FLEX==4
  { vec2 u=(w.xz-uRipRect.xy)/uRipRect.zw; if(all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.)))) w.y+=textureLod(tRipple,u,0.).r*1.6; w.y+=.004*sin(uTime*1.1+w.x*2.+w.z); }
  #elif FLEX==3
  { float f=aCol.a; float g=gust(w.xz)*uWind.z; float s=dot(w.xz,uWind.xy)*2.1+w.y*1.7;
    w.xyz+=vec3(uWind.x*.24,.10,uWind.y*.24)*f*(g*.9+.55*sin(s-uTime*2.6)*g+.18*sin(s*2.3-uTime*4.4)); }
  #endif
  vP=w.xyz; vN=n; vUv=uv; vO=position;
  vCol=aCol; vLit=vec4(1.,0.,0.,0.); vDir=vec3(0.,1.,0.);
  #ifdef BAKE_ATTR
  vBake=aBake*2.; vLit=aLit*4.; vDir=aDir;
  #elif defined(BAKE_INST)
  vBake=iBake; vCol.rgb*=iTint.rgb; vLit=iLit;
  #else
  vBake=uObjBake; vLit=uObjLit; vDir=uObjDir;
  #endif
  gl_Position=projectionMatrix*viewMatrix*w;
}`;
const FRAG_HEAD = /* glsl */`
varying vec3 vP,vN; varying vec4 vCol,vBake; varying vec2 vUv; varying vec3 vO;
`;
const GLSL_TRI = /* glsl */`
vec3 triW(vec3 n){ vec3 w=pow(abs(n),vec3(5.)); return w/(w.x+w.y+w.z); }
vec4 tri(sampler2D t,vec3 p,vec3 w){ return texture(t,p.zy)*w.x+texture(t,p.xz+.37)*w.y+texture(t,p.xy+.71)*w.z; }
vec3 triG(vec3 p,vec3 w,bool fine){
  vec4 a=texture(tNoiseN,p.zy)-.5,b=texture(tNoiseN,p.xz+.37)-.5,c=texture(tNoiseN,p.xy+.71)-.5;
  vec2 x=fine?a.ba:a.rg,y=fine?b.ba:b.rg,z=fine?c.ba:c.rg;
  return vec3(0.,x.y,x.x)*w.x+vec3(y.x,0.,y.y)*w.y+vec3(z.x,z.y,0.)*w.z;
}
vec3 bump(vec3 N,vec3 g,float k){ return normalize(N-k*(g-dot(g,N)*N)); }
`;
// ---- surface functions ------------------------------------------------
const SURF = {
  stone: /* glsl */`
  const vec3 DEEP=vec3(.355,.125,.066), MID=vec3(.66,.315,.155), PALE=vec3(.80,.575,.355), ROSE=vec3(.50,.185,.115), SAND=vec3(.74,.415,.205), DUST=vec3(.20,.085,.055);
  Surf surface(vec3 P,vec3 N){
    Surf s; vec3 w=triW(N); float wy=P.y-uWaterY;
    float far=smoothstep(35.,75.,distance(P,uCam));
    vec4 L=tri(tNoise,P*.043,w), M=tri(tNoise,P*.27,w), F=uQ.z>.5?tri(tNoise,P*1.35,w):M.gbra;
    // sediment: irregular bands, continuous in world height
    float y=P.y+(L.r-.5)*2.6+(M.r-.5)*.35;
    #ifdef CUT
    y+=vCol.r*3.;
    #endif
    float b1=texture(tNoise,vec2(y*.034,.13)).r, b2=texture(tNoise,vec2(y*.17,.57)).r, b3=texture(tNoise,vec2(y*.61,.83)).r;
    vec3 c=mix(DEEP,MID,smoothstep(.30,.56,b1));
    c=mix(c,PALE,smoothstep(.52,.72,b2)*.75);
    c=mix(c,ROSE,smoothstep(.46,.28,b2)*.55);
    #ifdef CUT
    c=mix(c,mix(MID,PALE,.42),.62);
    c*=mix(vec3(1.),vCol.rgb*2.,.85);
    #else
    c*=.86+.28*smoothstep(.35,.65,b3);
    #endif
    c*=.72+.56*L.r;                                         // metres: colour drift
    c=mix(c,c*vec3(.66,.60,.62),smoothstep(.55,.8,M.g)*.55);   // tens of cm: stains
    c*=.86+.28*F.a;                                         // cm: grain
    float ck=max(M.b*.9,F.b*.35*(1.-far));
    #ifndef CUT
    ck*=mix(.30,.75,far);
    #else
    ck*=smoothstep(.35,.75,vUv.y);                          // only some blocks are cracked
    #endif
    #ifdef SANDY
    ck*=.15;
    #endif
    #ifdef SANDY
    { float q=dot(P.xz,vec2(.55,.84))*2.9+(L.r-.5)*9.+(M.r-.5)*2.2; float rp=sin(q*6.283*.55); c*=1.+.10*rp*(1.-smoothstep(.45,.7,M.g)); }
    #endif
    float worn=vCol.a*smoothstep(.25,.75,M.r+F.a*.4);
    c=mix(c,mix(c*1.5,PALE,.5),worn*.75);                   // edges rubbed pale
    float path=vUv.x*smoothstep(.2,.6,M.r+.25);
    c=mix(c,PALE*.98,path*.42);
    float occ=1.-vBake.a;
    c=mix(c,DUST,sat(ck*.85+occ*occ*.45*M.r));              // dust in cracks and corners
    float up=smoothstep(.72,.95,N.y);
    float sand=up*smoothstep(.50,.78,M.r*.7+L.g*.35+occ*.55-path*.35);
    #ifdef SANDY
    sand=max(sand,up*SANDY);
    #endif
    c=mix(c,SAND*(.86+.3*F.a),sand);
    vec3 g=triG(P*.27,w,false)*(.85+far*.7); if(uQ.z>.5&&far<.99) g+=triG(P*1.35,w,true)*(.85*(1.-far));
    #ifdef SANDY
    { float q=dot(P.xz,vec2(.55,.84))*2.9+(L.r-.5)*9.+(M.r-.5)*2.2; g+=vec3(.55,0.,.84)*cos(q*6.283*.55)*.20*step(0.,wy); }
    #endif
    #ifdef CUT
    float bk=1.25;
    #else
    float bk=2.1;
    #endif
    s.N=bump(N,g,mix(bk,.45,max(sand,path*.6)));
    s.rough=mix(.80+.15*M.g,.95,sand)-path*.10;
    // the waterline: darker, shinier
    float wet=(1.-smoothstep(.04,.34,wy+(M.r-.5)*.30))*step(-6.,wy)*step(-12.,P.z+step(20.,P.x)*90.-min(uWaterY,0.)*9.);
    #ifdef PRINTS
    vec2 pu=P.xz/uPrintRect.zw;
    if(N.y>.5&&distance(P,uPrintRect.xyx*vec3(1.,0.,0.)+vec3(0.,P.y,uPrintRect.y))<8.6){ vec4 pr=textureLod(tPrint,pu,0.); float wp=smoothstep(.05,.55,pr.r+(F.a-.5)*.35*step(.02,pr.r)); wet=max(wet,wp*.92);
      #ifdef SANDY
      vec2 e=vec2(.012)/uPrintRect.zw; float gx=textureLod(tPrint,pu+vec2(e.x,0.),0.).g-textureLod(tPrint,pu-vec2(e.x,0.),0.).g,gz=textureLod(tPrint,pu+vec2(0.,e.y),0.).g-textureLod(tPrint,pu-vec2(0.,e.y),0.).g; s.N=normalize(s.N+vec3(gx,0.,gz)*.95); c*=1.-.30*smoothstep(.1,.8,pr.g);
      #endif
    }
    #endif
    float algae=smoothstep(.16,-.25,wy+(M.g-.5)*.4)*step(-6.,wy)*step(-12.,P.z+step(20.,P.x)*90.-min(uWaterY,0.)*9.);
    c*=mix(1.,.52,wet); c=mix(c,c*vec3(.52,.92,.70),algae*.7);
    s.rough=mix(s.rough,wy>0.?.32:.9,wet);
    s.alb=c; s.metal=0.; s.trans=0.; s.transCol=vec3(0.); s.sheen=.12*sand; s.emit=vec3(0.); s.cav=1.-ck*.5; s.wet=wet;
    return s; }`,
  leaf: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s;
    vec3 base=vec3(.105,.175,.060)*vCol.rgb*2., tip=vec3(.30,.27,.075)*vCol.rgb*2.;
    float t=smoothstep(.35,1.,vUv.x*.55+vUv.y*.5)*vCol.a; vec3 c=mix(base,tip,t);
    float rib=.86+.14*cos(vUv.x*90.); c*=rib; c=mix(c,vec3(.30,.17,.07),smoothstep(.80,1.,vUv.x)*.65*vCol.a);
    s.alb=c; s.rough=.52+.2*vUv.x; s.metal=0.; s.N=N; s.trans=1.; s.transCol=mix(vec3(.24,.30,.035),vec3(.46,.33,.05),t); s.sheen=.0; s.emit=vec3(0.); s.cav=1.; s.wet=0.; return s; }`,
  bark: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s; vec3 w=triW(N); vec4 M=tri(tNoise,P*vec3(1.6,.5,1.6),w);
    vec3 c=mix(vec3(.115,.066,.042),vec3(.40,.25,.155),smoothstep(.2,.8,M.r*.6+vCol.a*.5)); c*=vCol.rgb*2.;
    s.alb=c; s.rough=.9; s.metal=0.; s.N=bump(N,triG(P*vec3(1.9,.6,1.9),w,false),1.4); s.trans=0.; s.transCol=vec3(0.); s.sheen=.1; s.emit=vec3(0.); s.cav=.6+.4*vCol.a; s.wet=0.; return s; }`,
  cloth: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s; vec4 M=texture(tNoise,vUv*.35);
    vec2 q=vUv*vec2(46.,46.); float wv=sin(q.x*6.283)*.5+.5, wh=sin(q.y*6.283+floor(q.x)*3.1416)*.5+.5;
    float lod=sat(1.-fwidth(q.x)*1.6); float weave=mix(.86,.72+.28*mix(wv,wh,step(.5,fract(q.x*.5))),lod);
    vec3 c=vCol.rgb; float stripe=smoothstep(.0,.03,abs(fract(vUv.y*1.6+.1)-.5)-.40); c=mix(c,vec3(.78,.52,.33),stripe*CLOTH_STRIPE);
    c*=.72+.5*M.r; c=mix(c,c*vec3(.62,.55,.55),smoothstep(.5,.8,M.g)*.5);
    s.alb=c*weave; s.rough=.88; s.metal=0.; s.N=normalize(N+(vec3(wv,wh,.5)-.5)*.12*lod); s.trans=1.; s.transCol=pow(c,vec3(1.15))*1.05*weave; s.sheen=.35; s.emit=vec3(0.); s.cav=1.; s.wet=0.; return s; }`,
  clay: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s; vec3 q=vO*1.; vec3 w=triW(N); vec4 M=tri(tNoise,q*1.1+.2,w), F=tri(tNoise,q*4.3,w);
    vec3 c=mix(vec3(.27,.080,.042),vec3(.46,.165,.082),smoothstep(.25,.75,M.r)); c*=vCol.rgb*2.;
    float ck=smoothstep(.25,.8,M.b)*.8; c=mix(c,vec3(.085,.032,.022),ck);
    c=mix(c,c*vec3(.55,.48,.47),vCol.a*smoothstep(.3,.7,F.r)*.8);
    float whorl=sin(length(q.xy*vec2(1.,.7)+(M.rg-.5)*.12)*420.)*.5+.5; c*=.94+.10*whorl*smoothstep(.5,.7,M.g);
    s.alb=c; s.rough=.78+.14*F.a; s.metal=0.; s.N=bump(N,triG(q*2.6,w,false),.55); s.trans=0.; s.transCol=vec3(0.); s.sheen=.65; s.emit=vec3(0.); s.cav=1.-ck*.5; s.wet=0.; return s; }`,
  brass: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s; vec3 q=vO; vec3 w=triW(N); vec4 M=tri(tNoise,q*1.7+.4,w), F=tri(tNoise,q*7.,w);
    float pat=smoothstep(.42,.72,M.r*.6+M.g*.45-vCol.a*.75+(1.-vBake.a)*.15);
    vec3 brass=mix(vec3(.62,.36,.115),vec3(.92,.62,.24),vCol.a)*vCol.rgb*2.;
    s.alb=mix(brass,vec3(.115,.27,.215),pat); s.metal=1.-pat*.9; s.rough=mix(mix(.42,.20,vCol.a)+.14*F.r,.85,pat);
    s.N=bump(N,triG(q*3.4,w,false),.35); s.trans=0.; s.transCol=vec3(0.); s.sheen=0.; s.emit=vec3(0.); s.cav=1.; s.wet=0.; return s; }`,
  // the machines: one shader for clay, bronze, stone and the living glow, chosen per vertex by uv.x, so a whole machine is one draw call
  machine: /* glsl */`
  uniform vec3 uHit;
  uniform vec4 uMach; uniform vec3 uGlow;            // white flash, danger, damage, dust
  Surf surface(vec3 P,vec3 N){ Surf s; vec3 q=vO+vUv.y*vec3(3.1,1.7,2.3), w=triW(N); vec4 L=tri(tNoise,q*.55,w), M=tri(tNoise,q*1.5+.2,w), F=tri(tNoise,q*5.3,w); float id=vUv.x, e=vCol.a, occ=1.-vBake.a;
    float ck=smoothstep(.34,.86,M.b), soot=smoothstep(.45,.75,L.g);
    // clay: thrown, fired unevenly, rubbed at the edges
    vec3 clay=mix(vec3(.170,.058,.040),vec3(.360,.135,.078),smoothstep(.25,.75,M.r)); clay=mix(clay,vec3(.62,.34,.20),e*smoothstep(.3,.7,F.r)*.6); clay=mix(clay,clay*vec3(.50,.42,.42),soot*.6);
    // stone: the same sediment the canyon is cut from
    float b=texture(tNoise,vec2(q.y*.52+(M.r-.5)*.16,.31)).r; vec3 st=mix(vec3(.108,.098,.118),vec3(.225,.195,.200),smoothstep(.32,.66,b)); st*=.72+.5*L.r; st=mix(st,vec3(.50,.415,.36),e*smoothstep(.25,.7,M.r+F.a*.3)*.80); st=mix(st,st*vec3(.56,.52,.56),soot*.5); st*=.86+.28*F.a;
    // bronze: green where rain sits, bright where it rubs
    float pat=smoothstep(.27,.54,M.r*.6+L.g*.5-e*.85); vec3 br=mix(vec3(.56,.31,.10),vec3(.95,.64,.26),e);
    float isB=step(.5,id)*step(id,1.5), isS=step(1.5,id)*step(id,2.5), isG=step(2.5,id), isC=1.-min(1.,isB+isS+isG);
    vec3 c=clay*isC+st*isS+mix(br,vec3(.040,.150,.150),pat)*isB+vec3(.03,.01,.012)*isG; c*=vCol.rgb*2.; ck*=1.-isB*.9; c=mix(c,vec3(.075,.030,.024),ck*.8);
    s.metal=isB*(1.-pat*.9); s.rough=mix(.80+.14*F.a,mix(mix(.40,.16,e)+.14*F.r,.85,pat),isB); 
    float dust=uMach.w*smoothstep(.15,.75,N.y+(M.r-.5)*.7+(F.a-.5)*.4); c=mix(c,vec3(.74,.415,.205)*(.8+.35*F.a),dust); s.metal*=1.-dust; s.rough=mix(s.rough,.95,dust);
    s.alb=c; s.N=bump(N,triG(q*1.5,w,false)*.7+triG(q*5.3,w,true)*.6,mix(1.,.30,isB)*(1.-.5*dust)); s.trans=0.; s.transCol=vec3(0.); s.sheen=.35*isC; s.cav=1.-ck*.5; s.wet=0.;
    float hot=smoothstep(.40,.95,M.b+(uMach.z-.5)*.5)*(1.-isB)*(uMach.z*1.1+uMach.y*.35), pulse=.82+.18*sin(uTime*5.+q.x*9.);
    float vein=.55+.9*smoothstep(.25,.75,M.r), rim=pow(sat(dot(N,normalize(uCam-P))),1.5); s.emit=uGlow*(isG*(.10+3.6*uMach.y)*mix(.30,1.,rim)*vein*pulse+hot*1.7*pulse)+vec3(1.,.36,.42)*isG*rim*rim*vein*uMach.y*uMach.y*.55; { vec3 hd=P-uHit; float hk=exp(-dot(hd,hd)*7.), hr=pow(1.-sat(dot(N,normalize(uCam-P))),1.5); s.emit+=uMach.x*(vec3(3.4,2.7,1.9)*hk+vec3(1.05,.40,.11)*(.30+.35*sat(N.y)+1.1*hr)); }   // white where the blade lands, cooling across the body
    return s; }`,
  leather: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s; vec3 w=triW(N); vec4 M=tri(tNoise,vO*2.3,w); vec3 c=mix(vec3(.13,.055,.028),vec3(.30,.145,.07),M.r)*vCol.rgb*2.; c=mix(c,c*2.1,vCol.a*.6);
    s.alb=c; s.rough=.52+.2*M.g; s.metal=0.; s.N=bump(N,triG(vO*6.,w,true),.5); s.trans=0.; s.transCol=vec3(0.); s.sheen=.15; s.emit=vec3(0.); s.cav=1.; s.wet=0.; return s; }`,
  wood: /* glsl */`
  Surf surface(vec3 P,vec3 N){ Surf s; vec3 w=triW(N); vec4 M=tri(tNoise,vO*vec3(.35,1.6,1.6),w), F=tri(tNoise,vO*vec3(1.2,7.,7.),w); vec3 c=mix(vec3(.15,.085,.052),vec3(.42,.285,.185),M.r*.6+F.r*.4)*vCol.rgb*2.; c=mix(c,vec3(.55,.42,.30),vCol.a*.5);
    float wet=1.-smoothstep(.02,.2,P.y-uWaterY); c*=1.-.45*wet;
    s.alb=c; s.rough=mix(.82,.35,wet); s.metal=0.; s.N=bump(N,triG(vO*vec3(.8,4.,4.),w,false),.7); s.trans=0.; s.transCol=vec3(0.); s.sheen=.1; s.emit=vec3(0.); s.cav=1.; s.wet=wet; return s; }`,
};
const DEPTH_FRAG = /* glsl */`void main(){ gl_FragColor=vec4(gl_FragCoord.z,0.,0.,1.); }`;
const DIST_FRAG = /* glsl */`varying vec3 vP; uniform vec4 uLPos[${MAX_LIGHTS}]; void main(){ gl_FragColor=vec4(distance(vP,uLPos[0].xyz),0.,0.,1.); }`;

const ALL_MATS = [];
const putLight = (u, v) => { u.uObjBake.value.set(v[0], v[1], v[2], v[3]); u.uObjLit.value.set(1, v[5], v[6], v[7]); u.uObjDir.value.set(v[8], v[9], v[10]); };      // what a Ground.probe() found, for things that move
function makeMat(kind, { bake = 'attr', flex = 0, side = THREE.FrontSide, defines = {}, extra = {} } = {}) {
  if (kind === 'stone') defines = { PRINTS: 1, ...defines };
  const def = { FLEX: flex, ...ENV_DEFINES, ...defines }; if (bake === 'uni') { def.LSELF = def.LSELF || '.55'; def.BAKE_UNI = 1; extra = { uWetLine: { value: new THREE.Vector2(-9, 0) }, ...extra }; }
  if (bake === 'attr') def.BAKE_ATTR = 1; if (bake === 'inst') def.BAKE_INST = 1;
  const uniforms = { ...U, uObjBake: { value: new THREE.Vector4(0, 0, 0, 1) }, uObjLit: { value: new THREE.Vector4(1, 0, 0, 0) }, uObjDir: { value: V3(0, 1, 0) }, ...extra };
  const m = new THREE.ShaderMaterial({ defines: def, uniforms, side, toneMapped: false, vertexShader: VERT,
    fragmentShader: FRAG_HEAD + GLSL_COMMON + GLSL_LIGHT + GLSL_TRI + SURF[kind] + /* glsl */`
    #ifdef HOLE
    uniform vec4 uHole; uniform vec3 uHoleDir; uniform float uHoleK;
    #endif
    #ifdef BAKE_UNI
    uniform vec2 uWetLine;
    #endif
    void main(){
      #ifdef HOLE
      { vec3 q=vP-uHole.xyz; float t=dot(q,uHoleDir); if(t>.55){ float d=length(q-uHoleDir*t)/uHoleK; if(ign(gl_FragCoord.xy)>=mix(1.,smoothstep(.62,1.55,d)+.05,uHole.w)) discard; } }
      #endif
      vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N;
      #ifdef OBJP
      Surf s=surface(vO+vec3(0.,4.,0.),N); float lit;
      #else
      Surf s=surface(vP,N); float lit;
      #endif
      #ifdef BAKE_UNI
      { float w=uWetLine.y*smoothstep(.035,-.030,vP.y-uWetLine.x+(texture(tNoise,vO.xy*3.+vO.z).r-.5)*.09); s.alb*=mix(1.,.46,w); s.rough=mix(s.rough,.24,w*.85); s.sheen*=1.-w; }   // clay that has been in the water
      #endif
      vec3 c=shade(s,vP,N,vBake,vLit.x,lit);
      #ifdef VOID
      c*=vCol.r*vCol.r*6.;                         // rock where the model is cut open: it sinks into darkness
      #endif
      gl_FragColor=vec4(c,sat(lit));              // alpha carries sunlit amount, so AO never dirties direct light
    }` });
  const vary = frag => new THREE.ShaderMaterial({ defines: { ...def }, uniforms, side: THREE.DoubleSide, vertexShader: VERT, fragmentShader: frag, toneMapped: false });
  m.userData.depth = vary(DEPTH_FRAG); m.userData.dist = vary(DIST_FRAG);
  ALL_MATS.push(m);
  return m;
}
