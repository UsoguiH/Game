// shared GLSL + the patch that turns Three's standard material into ours:
// one physically placed sun with contact-hardening shadows, baked / probe indirect light, and three outputs
import * as THREE from 'three';
export const G = {   // global uniforms, shared by reference
  uTime: { value: 0 }, uFrame: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color(1, 1, 1) },
  uSA: { value: null }, uSF: { value: null }, uSAm: { value: new THREE.Matrix4() }, uSFm: { value: new THREE.Matrix4() }, uSAp: { value: new THREE.Vector4(1, 1, 1, 0) }, uSFp: { value: new THREE.Vector4(1, 1, 1, 0) }, uPen: { value: .012 },
  uCliff: { value: null }, uCliffHalf: { value: 15 }, uCapture: { value: 0 }, uWind: { value: new THREE.Vector4(1, 0, 0, 1) }, uWay: { value: 0 }, uAmb: { value: new THREE.Vector3(1, 1, 1) }, uCover: { value: new THREE.Vector3(.80, .84, .90) }, uFogSky: { value: new THREE.Vector3() }, uFogSun: { value: new THREE.Vector3() }, uDustK: { value: 1 }, uSkyT: { value: new THREE.Vector3(1, 1, 1) }, uVPc: { value: new THREE.Matrix4() }, uVPp: { value: new THREE.Matrix4() }, uBounce: { value: 1 },
  uGuard: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] }, uRoom: { value: 1 }, uBoltD: { value: new THREE.Vector3(0, 1, 0) }, uBoltC: { value: new THREE.Color(0, 0, 0) }, uBolt: { value: 0 }, uDetail: { value: null }, uState: { value: null }, uStateHalf: { value: 8 },
};
for (const k in G) G[k].shared = true;
export const Q = { blocker: 9, pcf: 14 };
export const NOISE = /* glsl */`
float h13(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float h12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y); }
float vn3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm2(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vn2(p); p=p*2.03+17.1; a*=.5; } return s; }
`;
export const SHADOW = () => /* glsl */`
uniform sampler2D uSA,uSF,uCliff; uniform mat4 uSAm,uSFm; uniform vec4 uSAp,uSFp; uniform float uPen,uFrame,uCliffHalf,uBolt; uniform vec3 uSun,uBoltD; uniform vec3 uBoltC;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p+5.588238*mod(uFrame,64.),vec2(.06711056,.00583715)))); }
vec2 vogel(int i,int n,float ph){ float r=sqrt((float(i)+.5)/float(n)),t=float(i)*2.39996323+ph; return r*vec2(cos(t),sin(t)); }
// p: xy = 1/world extent of the map, z = depth range in metres, w = texel in metres
float pcss(sampler2D m,vec3 c,vec4 p,float ph,float bias){
  if(any(lessThan(c.xy,vec2(.002)))||any(greaterThan(c.xy,vec2(.998)))||c.z>1.) return 1.;
  float zr=c.z-bias/p.z, sr=.05, bs=0., bc=0.;
  for(int i=0;i<${Q.blocker};i++){ vec2 o=vogel(i,${Q.blocker},ph)*sr*(1.+float(i&3))*.6; float d=textureLod(m,c.xy+o*p.xy,0.).r; if(d<zr){ bs+=d; bc+=1.; } }
  if(bc<.5) return 1.;
  float pen=clamp((zr-bs/bc)*p.z*uPen,p.w*.9,.22), s=0.;
  for(int i=0;i<${Q.pcf};i++){ vec2 o=vogel(i,${Q.pcf},ph)*pen; float d=textureLod(m,c.xy+o*p.xy,0.).r; s+=d<zr?0.:1.; }
  return s/float(${Q.pcf}); }
float cliffSun(vec3 w){ vec2 q=(w-uSun*(w.y/uSun.y)).xz/uCliffHalf*.5+.5; return (any(lessThan(q,vec2(0.)))||any(greaterThan(q,vec2(1.))))?1.:texture2D(uCliff,q).r; }
float sunShadow(vec3 w,vec3 n,vec2 fc,float self){
  float ph=ign(fc)*6.2831853, k=clamp(1.-dot(n,uSun),0.,1.);
  vec3 a=(uSAm*vec4(w+n*uSAp.w*(1.2+2.*k),1.)).xyz, f=(uSFm*vec4(w+n*(uSFp.w*(1.+2.*k)+.0015*self),1.)).xyz;
  float s=uBolt>0.?1.:pcss(uSA,a,uSAp,ph,uSAp.w*2.+.004); if(s>.003) s*=pcss(uSF,f,uSFp,ph,uSFp.w*1.5+.0022*self); return s; }
// while lightning stands in the sky the wide map, empty on the open sea, holds the shadows it throws
float boltShadow(vec3 w,vec3 n,vec2 fc){ vec3 a=(uSAm*vec4(w+n*uSAp.w*2.,1.)).xyz; return pcss(uSA,a,uSAp,ign(fc)*6.2831853,uSAp.w*2.+.004); }
`;
const PARS = () => /* glsl */`
layout(location=1) out highp vec4 gInd; layout(location=2) out highp vec4 gAux;
varying vec3 vW; varying vec4 vCc; varying vec4 vCp;
uniform vec3 uSunCol,uAmb,uCover; uniform float uTime,uCapture,uBounce,uWay,uRoom; uniform vec4 uWind;
${NOISE}${SHADOW()}
#if defined(USE_ENVMAP) && defined(ENVMAP_TYPE_CUBE_UV)
#define HAS_REFL
#endif
vec3 shE(vec3 c[9],vec3 n){ return max(vec3(0.),.886227*c[0]+1.023328*(c[1]*n.y+c[2]*n.z+c[3]*n.x)+.858086*(c[4]*n.x*n.y+c[5]*n.y*n.z+c[7]*n.x*n.z)+.247708*c[6]*(3.*n.z*n.z-1.)+.429043*c[8]*(n.x*n.x-n.y*n.y)); }
`;
const LIGHT = /* glsl */`
vec3 aT=(viewMatrix*vec4(oAx,0.)).xyz, aN=normal; bool isAn=dot(oAx,oAx)>.5;
vec3 sunV=normalize((viewMatrix*vec4(uSun,0.)).xyz);
vec3 geometryPosition=-vViewPosition, geometryNormal=normal, geometryViewDir=(isOrthographic)?vec3(0,0,1):normalize(vViewPosition), geometryClearcoatNormal=vec3(0.);
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 )
 PointLight pointLight;
 #pragma unroll_loop_start
 for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) { pointLight=pointLights[i]; getPointLightInfo(pointLight,geometryPosition,directLight); RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight); }
 #pragma unroll_loop_end
#endif
float sunVis=oSun*sunShadow(vW,oGeoN,gl_FragCoord.xy,oSelf);
directLight.direction=sunV; directLight.color=uSunCol*sunVis; directLight.visible=true;
vec3 spec0=reflectedLight.directSpecular;
RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
if(uBolt>0.){ directLight.direction=normalize((viewMatrix*vec4(uBoltD,0.)).xyz); directLight.color=uBoltC*uBolt*boltShadow(vW,oGeoN,gl_FragCoord.xy); RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight); directLight.direction=sunV; directLight.color=uSunCol*sunVis; }
if(isAn){   // steel ground across the blade: the highlight stretches along it
  aT=normalize(aT-normal*dot(aT,normal)); vec3 aB=cross(normal,aT), H=normalize(sunV+geometryViewDir); float al=pow2(material.roughness), at=min(1.,al*2.6+.05), ab=max(.05,al*.8), nl=saturate(dot(normal,sunV)), nv=saturate(dot(normal,geometryViewDir)), nh=saturate(dot(normal,H)); float e=pow2(dot(aT,H)/at)+pow2(dot(aB,H)/ab)+nh*nh;
  reflectedLight.directSpecular=spec0+directLight.color*nl*F_Schlick(material.specularColor,1.,saturate(dot(geometryViewDir,H)))*V_GGX_SmithCorrelated(al,nl,nv)*min(7.,RECIPROCAL_PI/(at*ab*e*e));
  vec3 bn=normalize(cross(cross(aB,geometryViewDir),aB)); aN=normalize(mix(bn,normal,pow2(pow2(1.-.55*(1.-material.roughness))))); }
float wrapL=clamp((dot(geometryNormal,sunV)+oWrap)/(1.+oWrap),0.,1.)-clamp(dot(geometryNormal,sunV),0.,1.);
reflectedLight.directDiffuse+=uSunCol*sunVis*RECIPROCAL_PI*(diffuseColor.rgb*wrapL*(oWrap>0.?1.:0.)+oTrans*clamp(-dot(geometryNormal,sunV)*.8+.2,0.,1.));
float fz=pow(1.-clamp(dot(geometryNormal,geometryViewDir),0.,1.),3.2); reflectedLight.directDiffuse+=uSunCol*sunVis*oFuzz*fz*clamp(dot(geometryNormal,sunV)+.35,0.,1.)*RECIPROCAL_PI;
oE*=uAmb; vec3 irradiance=oE*uBounce*vec3(.96,1.01,1.16), iblIrradiance=vec3(0.), radiance=vec3(0.), clearcoatRadiance=vec3(0.);
#if defined(USE_ENVMAP) && defined(ENVMAP_TYPE_CUBE_UV)
 { // box projection: the reflection depends on where in the gorge this point stands
  vec3 rv=inverseTransformDirection(normalize(mix(reflect(-geometryViewDir,aN),aN,pow2(material.roughness))),viewMatrix), iv=1./(rv+vec3(1e-5)), tb=max((vec3(15.,26.,14.)-vW)*iv,(vec3(-15.,0.,-22.)-vW)*iv); vec3 bp=uRoom>.5?vW+rv*min(min(tb.x,tb.y),tb.z)-vec3(0.,1.25,0.):rv;
  radiance=textureCubeUV(envMap,envMapRotation*normalize(bp),material.roughness).rgb*envMapIntensity*oSpec*uAmb; } radiance=mix(vec3(dot(radiance,vec3(.25,.6,.15)))*vec3(1.04,1.,.95),radiance,uRoom<.5?1.:isAn?.45:.80); if(isAn) radiance*=.72;
#endif
RE_IndirectDiffuse(irradiance,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
RE_IndirectSpecular(radiance,iblIrradiance,clearcoatRadiance,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
reflectedLight.indirectDiffuse+=oE*oFuzz*fz*RECIPROCAL_PI*.8;
float horizonAO=clamp(oAO,0.,1.); reflectedLight.indirectDiffuse*=horizonAO; reflectedLight.indirectSpecular*=clamp(pow(clamp(dot(geometryNormal,geometryViewDir),0.,1.)+horizonAO,exp2(-16.*material.roughness-1.))-1.+horizonAO,0.,1.);
`;
const OUT = /* glsl */`
vec3 oDir=reflectedLight.directDiffuse+reflectedLight.directSpecular+totalEmissiveRadiance, oInd=reflectedLight.indirectDiffuse+reflectedLight.indirectSpecular;
oDir=min(oDir,vec3(400.)); gl_FragColor=vec4(oDir+oInd*uCapture,1.); gInd=vec4(oInd,1.);
gAux=vec4(vCc.xy/vCc.w-vCp.xy/vCp.w,1.,sunVis);
#ifndef DYNAMIC
 gAux.xyz=vec3(0.);
#endif
`;
/** hooks: vpars, vpos (may change `transformed`, `objectNormal`; may set prevT), fpars, surf */
export function patch(mat, h = {}, uniforms = {}) {
  mat.defines = Object.assign(mat.defines || {}, h.dynamic ? { DYNAMIC: '' } : {}); mat.fog = false; mat.dithering = false; mat.userData.un = uniforms;
  const key = h.key || Math.random().toString(36); mat.customProgramCacheKey = () => key + Q.blocker + '_' + Q.pcf;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, G, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; varying vec4 vCc; varying vec4 vCp; uniform mat4 uVPc,uVPp; uniform float uTime,uWay; uniform vec4 uWind;\n${h.vpars || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n vec3 prevT=position; ${h.vnormal || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${h.vpos || ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\n vec4 wP=vec4(transformed,1.);
        #ifdef USE_INSTANCING
          wP=instanceMatrix*wP;
        #endif
        wP=modelMatrix*wP; vW=wP.xyz; vCc=uVPc*wP; vCp=uVPp*${h.dynamic ? 'vec4(prevT,1.)' : 'wP'};`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${PARS()}\n${h.fpars || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        vec3 oGeoN=inverseTransformDirection(nonPerturbedNormal,viewMatrix), oE=vec3(0.), oTrans=vec3(0.), oFuzz=vec3(0.); vec3 oAx=vec3(0.); float oSun=1.,oAO=1.,oSelf=0.,oWrap=0.,oSpec=1.;
        ${h.surf || ''}`)
      .replace('#include <lights_fragment_begin>', LIGHT).replace('#include <lights_fragment_maps>', '').replace('#include <lights_fragment_end>', '').replace('#include <aomap_fragment>', '')
      .replace(/#include <opaque_fragment>[\s\S]*#include <dithering_fragment>/, OUT);
  };
  return mat;
}
/** matching depth-only material for the shadow passes */
export function depthMat({ vpars = '', vpos = '', fpars = '', ftest = '', side = THREE.DoubleSide, uniforms = {} } = {}) {
  return new THREE.ShaderMaterial({ side, uniforms: { ...G, ...uniforms }, vertexShader: `uniform float uTime,uWay; uniform vec4 uWind; varying vec2 vU;\n${vpars}\nvoid main(){ vU=uv; vec3 transformed=position,prevT=position,objectNormal=normal; ${vpos}\n vec4 wP=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    wP=instanceMatrix*wP;
    #endif
    gl_Position=projectionMatrix*viewMatrix*modelMatrix*wP; }`, fragmentShader: `varying vec2 vU; ${fpars}\nvoid main(){ ${ftest} gl_FragColor=vec4(1.); }` });
}
