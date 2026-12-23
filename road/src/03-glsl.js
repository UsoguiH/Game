// =====================================================================
// 3. SHARED UNIFORMS AND THE GLSL LIGHTING LIBRARY
// =====================================================================
const MAX_LIGHTS = 6;
const U = {
  uTime: { value: 0 }, uCam: { value: V3() },
  uSunDir: { value: V3(0, 1, 0) }, uSunCol: { value: V3(1, 1, 1) },
  uSkyCol: { value: V3() }, uGndCol: { value: V3() }, uEnvI: { value: 1 }, uBounce: { value: 1 }, uAoPow: { value: 1 },
  uCloud: { value: 0 },
  tNoise: { value: null }, tNoiseN: { value: null }, tCaustic: { value: null }, tWave: { value: null }, tEnv: { value: null }, tShore: { value: null },
  uShoreRect: { value: new THREE.Vector4(-42, -11.6, 64, 48) },        // x0, z0, width, depth of the lagoon map
  tShadow: { value: null }, tShadowRaw: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowView: { value: new THREE.Matrix4() },
  uQ: { value: new THREE.Vector4(8, 16, 1, 1.5) },                     // shadow samples, reflection steps, fine detail, reflection stride
  uShadowInfo: { value: new THREE.Vector4(40, 100, 4096, 0.02) },    // width m, depth range m, map size, softness
  uLPos: { value: Array.from({ length: MAX_LIGHTS }, () => new THREE.Vector4(0, -999, 0, 1)) },
  uLCol: { value: Array.from({ length: MAX_LIGHTS }, () => V3()) },
  tLantern: { value: null }, uLanternShadow: { value: 0 },
  uFogWarm: { value: V3() }, uFogCool: { value: V3() }, uFog: { value: new THREE.Vector4() }, uMist: { value: 0 },
  tRipple: { value: null }, uRipRect: { value: new THREE.Vector4(-10.6, -1.9, 20.48, 10.24) }, tPrint: { value: null }, uPrintRect: { value: new THREE.Vector4(0, 0, 18.4, 18.4) }, uJit: { value: 0 }, uHole: { value: new THREE.Vector4(0, -99, 0, 0) }, uHoleDir: { value: V3(0, 1, 0) },
  uWaterY: { value: 0 }, uCaus: { value: 1 }, uGate: { value: new THREE.Vector4() }, uEnvK: { value: V3(1, 1, 1) }, uDeepGlow: { value: new THREE.Vector4(0, 0, 0, 1.4) },
  uBeacon: { value: new THREE.Vector4(0, -999, 0, 0) }, uBeaconCol: { value: V3() }, uWave: { value: 0 }, uLampCol: { value: V3() }, uLampK: { value: new THREE.Vector2(1, 1) }, uOut: { value: 0 },
  uWLamp: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -999, 0, 0)) },
  uWind: { value: new THREE.Vector3(1, 0, 1) }, uHero: { value: V3(0, -99, 0) }, uHoleK: { value: 1 },
};

const GLSL_COMMON = /* glsl */`
uniform float uTime; uniform vec3 uCam;
uniform vec3 uSunDir,uSunCol,uSkyCol,uGndCol; uniform float uEnvI,uBounce,uAoPow,uCloud;
uniform sampler2D tNoise,tNoiseN,tCaustic,tWave,tEnv,tShore,tShadowRaw; uniform highp sampler2DShadow tShadow;
uniform vec4 uQ; uniform mat4 uShadowMat,uShadowView; uniform vec4 uShadowInfo,uShoreRect;
uniform vec4 uLPos[${MAX_LIGHTS}]; uniform vec3 uLCol[${MAX_LIGHTS}];
uniform samplerCube tLantern; uniform float uLanternShadow;
uniform vec3 uFogWarm,uFogCool; uniform vec4 uFog; uniform float uMist;
uniform sampler2D tRipple,tPrint; uniform vec4 uRipRect,uPrintRect; uniform float uJit;
uniform float uWaterY,uWave,uCaus; uniform vec3 uEnvK,uBeaconCol,uLampCol; uniform vec4 uBeacon,uDeepGlow; uniform vec2 uLampK;
#define PI 3.14159265
#define sat(x) clamp(x,0.,1.)
// Last line of defence: replace NaN and infinity by black (bit test, so no compiler can optimise it away)
vec3 finite(vec3 c){ uvec3 e=floatBitsToUint(c)&0x7f800000u; return vec3(e.x==0x7f800000u?0.:c.x,e.y==0x7f800000u?0.:c.y,e.z==0x7f800000u?0.:c.z); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))+uJit); }   // uJit turns the pattern every frame, the temporal filter averages it away
vec4 rippleAt(vec2 xz){ vec2 u=(xz-uRipRect.xy)/uRipRect.zw; vec2 e=min(u,1.-u); return e.x<0.||e.y<0.?vec4(0.):textureLod(tRipple,u,0.); }

// ---- air ------------------------------------------------------------
vec3 fogColor(vec3 dir,float y){
  vec2 s=normalize(uSunDir.xz), d=normalize(dir.xz+1e-5);
  float w=dot(s,d)*.5+.5;
  return mix(uFogCool,uFogWarm,smoothstep(.52,1.,w)*smoothstep(-62.,-12.,y-min(uWaterY,0.)));
}
float fogAmount(vec3 a,vec3 b){                      // analytic exponential height fog between two points
  float L=distance(a,b), H=uFog.z;
  float ea=exp(-(a.y-uFog.y)/H), eb=exp(-(b.y-uFog.y)/H), dy=a.y-b.y;
  float avg=abs(dy)<.05?ea:H*(eb-ea)/dy;
  float t=uFog.x*avg*L;
  float n=texture(tNoise,b.xz*.021+uTime*vec2(.0035,.002)).r;
  float by=b.y-uWaterY; t+=uMist*exp(-max(by,0.)/.55)*smoothstep(.42,.72,n)*step(-6.,by);
  return 1.-exp(-t);
}
vec3 applyFog(vec3 c,vec3 P){ float f=fogAmount(uCam,P); return mix(c,fogColor(P-uCam,P.y)*uFog.w,f); }

// ---- sun ------------------------------------------------------------
float cloudShade(vec3 P){
  vec2 q=P.xz+uSunDir.xz/uSunDir.y*(-P.y);
  float n=texture(tNoise,q*.0075+uTime*vec2(.0021,.0012)).r;
  return 1.-uCloud*smoothstep(.45,.62,n);
}
float sunShadow(vec3 P,vec3 N,float farVis,float jit){
  vec3 nl=mat3(uShadowView)*N;
  float texel=uShadowInfo.x/uShadowInfo.z;
  vec3 q=(uShadowMat*vec4(P+N*(texel*1.6+.006),1.)).xyz;
  vec2 e=abs(q.xy-.5);
  float edge=smoothstep(.46,.495,max(e.x,e.y));
  if(edge>=1.||q.z>1.||q.z<0.) return farVis;
  vec2 slope=clamp(nl.xy/max(nl.z,.12),-3.2,3.2)/uShadowInfo.y;   // receiver plane, so wide penumbrae never self-shadow
  float phi=jit*6.2831853, z0=q.z-.0004;
  if(uQ.x<1.5) return mix(texture(tShadow,vec3(q.xy,z0)),farVis,edge);
  float R=.34, blk=0., cnt=0., nT=uQ.x, nB=floor(nT*.5)+2.;
  for(int i=0;i<10;i++){ if(float(i)>=nB) break;
    float r=sqrt((float(i)+.5)/nB)*R, a=float(i)*2.399963+phi; vec2 o=vec2(cos(a),sin(a))*r;
    float d=textureLod(tShadowRaw,q.xy+o/uShadowInfo.x,0.).r;
    float zc=z0+dot(slope,o)-.0006;
    if(d<zc){ blk+=zc-d; cnt+=1.; }
  }
  float s=1.;
  if(cnt>0.){
    float gap=blk/cnt*uShadowInfo.y;
    float pr=clamp(gap*uShadowInfo.w,texel*1.3,R);
    s=0.;
    for(int i=0;i<16;i++){ if(float(i)>=nT) break;
      float r=sqrt((float(i)+.5)/nT)*pr, a=float(i)*2.399963+phi; vec2 o=vec2(cos(a),sin(a))*r;
      s+=texture(tShadow,vec3(q.xy+o/uShadowInfo.x,z0+dot(slope,o)));
    }
    s/=nT;
  }
  return mix(s,farVis,edge);
}
float sunShadowFast(vec3 P){
  vec3 q=(uShadowMat*vec4(P,1.)).xyz; vec2 e=abs(q.xy-.5);
  if(max(e.x,e.y)>.49||q.z>1.) return 1.;
  return texture(tShadow,vec3(q.xy,q.z-.0006));
}

// ---- caustics: two drifting layers, min-blended ----------------------
float caustic(vec3 P){
  vec2 q=P.xz+uSunDir.xz/uSunDir.y*(P.y-uWaterY)*.6;
  vec2 w=(texture(tWave,q*.05+uTime*.006).rg-.5)*.9;
  float a=texture(tCaustic,q*.17+w*.35+uTime*vec2(.013,.009)).r, b=texture(tCaustic,q*.143-w*.3-uTime*vec2(.011,-.012)+.37).r;
  float c=min(a,b); return c*c*2.6;
}
`;

const GLSL_LIGHT = /* glsl */`
#undef PI
#define ENVMAP_TYPE_CUBE_UV
varying vec4 vLit; varying vec3 vDir;
#ifdef SUNBAKE
uniform float uHere;
#endif
#include <common>
#include <cube_uv_reflection_fragment>
float D_GGX2(float a,float nh){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float V_S(float a,float nl,float nv){ float k=a*.5; return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k)+1e-4); }
struct Surf{ vec3 alb; float rough; float metal; vec3 N; float trans; vec3 transCol; float sheen; vec3 emit; float cav; float wet; };

vec3 shade(Surf s,vec3 P,vec3 Ng,vec4 bake,float farVis,out float sunLit){
  vec3 V=normalize(uCam-P), N=s.N;
  float nv=clamp(dot(N,V),.04,1.), a=max(s.rough*s.rough,.02);
  vec3 F0=mix(vec3(.04),s.alb,s.metal), dif=s.alb*(1.-s.metal);
  float jit=ign(gl_FragCoord.xy);
  vec3 col=vec3(0.);
  // key light
  float ngl=dot(Ng,uSunDir), nl=dot(N,uSunDir);
  float vis=0.;
  bool thin=s.trans>0.;
  #ifdef SUNBAKE
  if(uHere<.5) vis=farVis*cloudShade(P)*-uHere; else      // a zone seen from outside keeps the sun that was baked for it
  #endif
  if(ngl>-.05||thin) vis=sunShadow(P,thin?(ngl<0.?-Ng:Ng):Ng,farVis,jit)*cloudShade(P);
  float facing=smoothstep(-.02,.09,ngl);
  vec3 sun=uSunCol*vis;
  sunLit=vis*facing*sat(nl);
  vec3 H=normalize(V+uSunDir); float nh=sat(dot(N,H)),vh=sat(dot(V,H));
  vec3 F=F0+(1.-F0)*pow(1.-vh,5.);
  col+=sun*facing*sat(nl)*(dif*(1.-F)+F*min(D_GGX2(a,nh)*V_S(a,sat(nl),nv)*PI,60.)*.9);
  if(thin){
    float back=sat(-nl), fwd=pow(sat(dot(V,-uSunDir)*.5+.5),3.);
    col+=sun*s.transCol*s.trans*(back*.85+.35*fwd+.12);
  }
  // ambient: hemisphere + directional sky + baked bounce, all multiplied by baked occlusion only
  float ao=pow(sat(bake.a),uAoPow);
  vec3 hemi=mix(uGndCol,uSkyCol,N.y*.5+.5);
  vec3 irr=mix(hemi,textureCubeUV(tEnv,N,1.).rgb*uEnvK*1.6,uEnvI);
  vec3 amb=irr*ao+bake.rgb*uSunCol*uBounce;
  col+=dif*amb*s.cav;
  if(thin) col+=s.transCol*s.trans*amb*.35;
  col+=s.sheen*pow(1.-nv,3.)*amb*mix(vec3(1.),s.alb,.5);
  vec3 R=reflect(-V,N);
  vec3 Fe=F0+(max(vec3(1.-s.rough),F0)-F0)*pow(1.-nv,5.);
  float so=sat(pow(nv+ao,2.)-1.+ao)*s.cav;
  vec3 env=textureCubeUV(tEnv,R,s.rough).rgb*uEnvK;
  env=mix(env,(bake.rgb*uSunCol+uGndCol*.5),sat(-R.y*1.4+.1)*.8);   // downward reflections see lit ground, not sky
  col+=env*Fe*so*mix(1.,1.25,s.metal);
  // small lights near the camera
  for(int i=0;i<${MAX_LIGHTS};i++){
    vec3 L=uLPos[i].xyz-P; float d2=dot(L,L),r=uLPos[i].w; if(d2>r*r) continue;
    float d=sqrt(d2); L/=d; float x=d2/(r*r); float att=(1.-x)*(1.-x)/(d2+.55);
    if(i==0&&uLanternShadow>.5){
      float sd=0.; vec3 T=normalize(cross(L,vec3(.3,1.,.2))),B=cross(L,T);
      for(int k=0;k<5;k++){ float an=float(k)*2.4+jit*6.28; vec3 dv=-L+(T*cos(an)+B*sin(an))*.018*sqrt(float(k)+.3); sd+=step(d-.05-d*.012,textureLod(tLantern,dv,0.).r); }
      att*=mix(.38,1.,sd/5.);
    }
    
    #ifdef LSELF
    if(i==0) att*=LSELF;
    #endif
    float l=sat(dot(N,L)*.85+.15); vec3 h=normalize(V+L); float n2=sat(dot(N,h));
    vec3 Fp=F0+(1.-F0)*pow(1.-sat(dot(V,h)),5.);
    col+=uLCol[i]*att*l*(dif+Fp*min(D_GGX2(max(a,.05),n2)*V_S(a,l,nv)*PI,20.)+s.transCol*s.trans*.4);
  }
  // oil lamps: their light was cast into the stone at load, shadows and all. The surface normal bends it here, as if the flame were real
  { float wd=uBeacon.w-distance(P,uBeacon.xyz), E=vLit.y*uLampK.x+vLit.z*uLampK.y*smoothstep(-.4,1.8,wd);
    if(E>.0004){ vec3 L=normalize(vDir+vec3(1e-4,2e-4,1e-4)); float a0=max(dot(Ng,L)*.85+.15,.22), nr=clamp((dot(N,L)*.85+.15)/a0,0.,1.9), fl=.86+.40*(texture(tNoise,vec2(uTime*.085,dot(P.xz,vec2(.021,.017)))).r-.36); vec3 h=normalize(V+L); float n2=sat(dot(N,h)); vec3 Fp=F0+(1.-F0)*pow(1.-sat(dot(V,h)),5.);
      col+=uLampCol*E*fl*(dif*nr*s.cav+Fp*min(D_GGX2(max(a,.05),n2)*V_S(a,max(sat(dot(N,L)),.05),nv)*PI,16.)*sat(nr)+s.transCol*s.trans*.4); }
    if(uBeacon.w>.0){ vec3 L=uBeacon.xyz-P; float d2=dot(L,L),d=sqrt(d2),x=sat(d2/361.); L/=d; float on=smoothstep(-1.2,1.2,wd)*vLit.w;
      if(on>.002){ float att=(1.-x)*(1.-x)/(d2*.55+2.2), l=sat(dot(N,L)*.88+.12), fl=.93+.22*(texture(tNoise,vec2(uTime*.06,.37)).r-.36); vec3 h=normalize(V+L); vec3 Fp=F0+(1.-F0)*pow(1.-sat(dot(V,h)),5.); col+=uBeaconCol*att*l*on*fl*(dif*s.cav+Fp*min(D_GGX2(max(a,.05),sat(dot(N,h)))*V_S(a,l,nv)*PI,20.)+s.transCol*s.trans*.6); }
      float rim=exp(-wd*wd*.55)*uWave; col+=dif*uBeaconCol*rim*(.05+.16*sat(N.y)); } }        // the wave itself, rolling over the ground
  // light dancing off the water onto nearby stone
  float wy=P.y-uWaterY; if(wy<max(1.5,uDeepGlow.w)&&wy>-5.){
    vec2 suv=(P.xz-uShoreRect.xy)/uShoreRect.zw;
    if(all(greaterThan(suv,vec2(0.)))&&all(lessThan(suv,vec2(1.)))){
      float c=caustic(P);
      if(wy<0.02){ float lens=clamp(-rippleAt(P.xz+uSunDir.xz/uSunDir.y*wy*.6).a*230.,-.75,2.6); c=c*(1.+lens*.6)+max(lens,0.)*.34; }   // every ripple is a lens: crests draw moving lines of light on the steps below
      if(wy<0.02) col+=dif*uSunCol*c*vis*.95*smoothstep(-.02,-.35,wy)*exp(wy*.35)*sat(N.y+.35);
      else{ float near=1.-smoothstep(0.,1.6,texture(tShore,suv).g*8.); col+=dif*uSunCol*c*.42*uCaus*near*smoothstep(1.4,.0,wy)*sat(1.1-N.y)*(.25+.75*bake.a); }
      if(uDeepGlow.w>1.5){ float c2=caustic(P*vec3(.62,.62,.62)+vec3(3.,0.,5.)), up=1.-smoothstep(0.,uDeepGlow.w,wy), near=1.-smoothstep(0.,7.5,texture(tShore,suv).g*8.); col+=(dif+s.transCol*s.trans*.5)*uDeepGlow.rgb*(.30+1.9*c2+.8*c)*up*up*(.25+.75*near)*sat(.75-.55*N.y)*(.2+.8*bake.a); }   // the deep water of the well shines upwards
    }
  }
  return col+s.emit;
}
`;
