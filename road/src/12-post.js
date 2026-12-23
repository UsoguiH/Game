// =====================================================================
// 12. IMAGE PIPELINE: scene, AO, fog, overlays, shafts, tilt-shift, bloom, tone map, grade, temporal antialiasing
// =====================================================================
const HF = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
const VOL_BOX = { C: [28.2, -13.6, 45.6, 6.5], D: [37.8, -42.8, 50.8, -14.4] };       // light shafts live only in the air of the well and of the hall
class Pipeline {
  constructor(renderer) {
    this.r = renderer; const u = (o = {}) => ({ ...U, ...S, ...o });
    this.mAO = fsMat(`varying vec2 vUv; uniform float uRad,uProj; uniform vec2 uPix;` + GLSL_COMMON + GLSL_SCREEN + /* glsl */`
      void main(){ vec3 P=worldAt(vUv); float dist=distance(P,uCam); if(dist>150.){ gl_FragColor=vec4(1.); return; }
        vec3 dx1=worldAt(vUv+vec2(uPix.x,0.))-P,dx2=P-worldAt(vUv-vec2(uPix.x,0.)),dy1=worldAt(vUv+vec2(0.,uPix.y))-P,dy2=P-worldAt(vUv-vec2(0.,uPix.y));
        vec3 dx=dot(dx1,dx1)<dot(dx2,dx2)?dx1:dx2, dy=dot(dy1,dy1)<dot(dy2,dy2)?dy1:dy2; vec3 N=cross(dx,dy); N/=max(length(N),1e-9);
        float rad=uRad*(1.+smoothstep(45.,100.,dist)*2.5), pr=min(rad*uProj/dist,.12); float phi=ign(gl_FragCoord.xy)*6.2832, s=0.;
        for(int i=0;i<AOTAPS;i++){ float t=(float(i)+.5)/float(AOTAPS), a=t*6.2832*5.+phi; vec2 o=vec2(cos(a)*uPix.x/uPix.y,sin(a))*pr*t; vec3 v=worldAt(vUv+o)-P; float d2=dot(v,v),vn=dot(v,N)-.012*(1.+dist*.02); float f=max(rad*rad-d2,0.)/(rad*rad); s+=f*f*max(vn/(sqrt(d2)+.02),0.); }
        gl_FragColor=vec4(sat(1.-s*2.3/float(AOTAPS)*1.6),dist/200.,0.,1.); }`, u({ uRad: { value: .8 }, uProj: { value: 1 }, uPix: { value: new THREE.Vector2() } }), { AOTAPS: 8 });
    this.mBlurD = fsMat(`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uDir; void main(){ vec4 c=texture2D(tA,vUv); vec4 s=c; float w=1.; for(int i=-3;i<=3;i++){ if(i==0) continue; vec4 v=texture2D(tA,vUv+uDir*float(i)); float k=exp(-float(i*i)*.12)*exp(-abs(v.g-c.g)*KD); s+=v*k; w+=k; } gl_FragColor=vec4((s/w).r,c.g,0.,1.); }`, { tA: { value: null }, uDir: { value: new THREE.Vector2() } }, { KD: '900.' });
    this.mComp = fsMat(`varying vec2 vUv; uniform sampler2D tAO,tRaw; uniform vec3 uTint; uniform float uStr;` + GLSL_COMMON + GLSL_SCREEN + /* glsl */`
      void main(){ vec4 c=texture2D(tRaw,vUv); vec3 P=worldAt(vUv); float ao=mix(1.,texture2D(tAO,vUv).r,uStr*(1.-c.a*.75));
        vec3 col=finite(c.rgb)*mix(uTint*2.2+.06,vec3(1.),ao); col=applyFog(col,P); gl_FragColor=vec4(finite(col),1.); }`, u({ tAO: { value: null }, tRaw: { value: null }, uTint: { value: V3() }, uStr: { value: 1 } }));
    this.mCopy = fsMat(`varying vec2 vUv; uniform sampler2D tA; void main(){ gl_FragColor=vec4(texture2D(tA,vUv).rgb,1.); }`, { tA: { value: null } });
    this.mVol = fsMat(`varying vec2 vUv; uniform vec2 uVol; uniform vec4 uVolBox;` + GLSL_COMMON + GLSL_SCREEN + /* glsl */`
      void main(){ vec3 E=worldAt(vUv), d=E-uCam; float Lm=length(d); d/=Lm; float t0=(uVol.x-uCam.y)/d.y, t1=min((uVol.y-uCam.y)/d.y,Lm); t0=max(t0,0.); float s=0.; if(t1>t0){ float dt=(t1-t0)/float(VSTEPS), t=t0+dt*ign(gl_FragCoord.xy);
          for(int i=0;i<VSTEPS;i++){ vec3 p=uCam+d*t; vec3 q=(uShadowMat*vec4(p,1.)).xyz; vec2 e=abs(q.xy-.5); float v=max(e.x,e.y)>.49?.12:texture(tShadow,vec3(q.xy,q.z-.0005)); v*=uVolBox.x>-900.?.03+.97*smoothstep(-.6,.9,min(min(p.x-uVolBox.x,uVolBox.z-p.x),min(p.z-uVolBox.y,uVolBox.w-p.z))):max(smoothstep(-15.5,-9.,p.z),smoothstep(7.,9.,p.x)); float n=texture(tNoise,p.xz*.045+vec2(p.y*.06,-p.y*.04)+uTime*vec2(-.006,.004)).r; s+=v*dt*(.45+1.1*smoothstep(.3,.7,n))*exp(-max(p.y-uVol.y,0.)*.10); t+=dt; } }
        float mu=dot(d,uSunDir), g=.55; float ph=(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5)*.25; gl_FragColor=vec4(s*ph*.05,Lm/200.,0.,1.); }`, u({ uVolBox: { value: new THREE.Vector4(-999, 0, 0, 0) }, uVol: { value: new THREE.Vector2(9.5, -.05) } }), { VSTEPS: 13 });
    this.mPre = fsMat(`varying vec2 vUv; uniform sampler2D tA,tVol; uniform vec4 uDof; uniform vec3 uShaft; uniform vec2 uPix;` + GLSL_COMMON + GLSL_SCREEN + /* glsl */`
      float coc(vec2 uv){ float t=distance(worldAt(uv),uCam)-uDof.x; float f=smoothstep(uDof.y,uDof.y+uDof.z*2.6,t)*.24+smoothstep(6.,15.,-t); f+=smoothstep(.36,.52,abs(uv.y-.5))*.30*smoothstep(3.,8.,abs(t)); return sat(f)*uDof.w; }
      void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i&1,i>>1)-.5; vec3 v=finite(texture2D(tA,vUv+o*uPix).rgb); c+=min(v,vec3(24.)); } c*=.25; c+=uShaft*texture2D(tVol,vUv).r; gl_FragColor=vec4(c,coc(vUv)); }`, u({ tA: { value: null }, tVol: { value: null }, uDof: { value: new THREE.Vector4() }, uShaft: { value: V3() }, uPix: { value: new THREE.Vector2() } }));
    this.mDof = fsMat(/* glsl */`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uPix; uniform float uMax,uRot;
      void main(){ vec4 c=texture2D(tA,vUv); vec3 s=c.rgb; float w=1.; for(int i=0;i<20;i++){ float r=sqrt((float(i)+.5)/20.),a=float(i)*2.399963+uRot; vec4 v=texture2D(tA,vUv+vec2(cos(a),sin(a))*r*max(c.a,.0)*uMax*uPix); float k=smoothstep(-.1,.25,v.a-r*c.a*.55); s+=v.rgb*k; w+=k; } gl_FragColor=vec4(s/w,c.a); }`, { tA: { value: null }, uPix: { value: new THREE.Vector2() }, uMax: { value: 5 }, uRot: { value: 0 } });
    this.mBright = fsMat(`varying vec2 vUv; uniform sampler2D tA; uniform float uT; void main(){ vec3 c=texture2D(tA,vUv).rgb; float l=max(c.r,max(c.g,c.b)); float k=max(l-uT,0.); k=k*k/(k+.6); c*=k/max(l,1e-4); gl_FragColor=vec4(c/(1.+max(c.r,max(c.g,c.b))*.10),1.); }`, { tA: { value: null }, uT: { value: 1 } });
    this.mDown = fsMat(`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uPix; void main(){ vec3 s=texture2D(tA,vUv).rgb*4.; s+=texture2D(tA,vUv+uPix).rgb+texture2D(tA,vUv-uPix).rgb+texture2D(tA,vUv+uPix*vec2(1.,-1.)).rgb+texture2D(tA,vUv+uPix*vec2(-1.,1.)).rgb; gl_FragColor=vec4(s/8.,1.); }`, { tA: { value: null }, uPix: { value: new THREE.Vector2() } });
    this.mUp = fsMat(`varying vec2 vUv; uniform sampler2D tA,tB; uniform vec2 uPix; uniform float uK; void main(){ vec3 s=vec3(0.); for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++) s+=texture2D(tA,vUv+vec2(x,y)*uPix).rgb*float((2-abs(x))*(2-abs(y))); gl_FragColor=vec4(s/16.*uK+texture2D(tB,vUv).rgb,1.); }`, { tA: { value: null }, tB: { value: null }, uPix: { value: new THREE.Vector2() }, uK: { value: 1.15 } });
    this.mFinal = fsMat(`varying vec2 vUv; uniform sampler2D tA,tVol,tDof,tBloom; uniform vec3 uShaft,uLift,uGain; uniform vec4 uG,uG2; uniform float uBloom,uDofOn; uniform int uTM; uniform float uTime2; uniform vec2 uResF;
      #include <tonemapping_pars_fragment>
      ` + /* glsl */`
      float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      void main(){ vec3 c=texture2D(tA,vUv).rgb+uShaft*texture2D(tVol,vUv).r; vec4 d=texture2D(tDof,vUv); c=mix(c,d.rgb,smoothstep(.03,.28,d.a)*uDofOn);
        c+=texture2D(tBloom,vUv).rgb*uBloom;
        vec2 q=vUv-.5; float vg=1.-uG.z*smoothstep(.30,.86,length(q*vec2(1.12,1.)));  c*=vg;
        c=uTM==0?ACESFilmicToneMapping(c):uTM==1?AgXToneMapping(c):NeutralToneMapping(c);
        c=mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));
        float l=dot(c,vec3(.2126,.7152,.0722));
        c*=mix(vec3(.84,.985,1.13),vec3(1.),smoothstep(.04,.52,l));                 // split tone: cool, coloured shadows
        c+=uLift*uG2.x*pow(clamp(1.-l,0.,1.),3.)*(1.-c);                                          // shadows drift to teal, never to black
        c*=mix(vec3(1.),uGain,uG2.y*smoothstep(.35,.95,l));                         // highlights drift to apricot
        c=mix(c,c*c*(3.-2.*c),uG.x);
        l=dot(c,vec3(.2126,.7152,.0722)); float mid=1.-pow(abs(l*2.-1.),2.); c=mix(vec3(l),c,1.+(uG.y-1.)*(.35+.65*mid));
        gl_FragColor=vec4(clamp(c,0.,1.),1.); }`, { tA: { value: null }, tVol: { value: null }, tDof: { value: null }, tBloom: { value: null }, uShaft: { value: V3() }, uLift: { value: V3() }, uGain: { value: V3() }, uG: { value: new THREE.Vector4() }, uG2: { value: new THREE.Vector4() }, uBloom: { value: 0 }, uDofOn: { value: 1 }, uTM: { value: 1 }, uTime2: { value: 0 }, uResF: { value: new THREE.Vector2() }, toneMappingExposure: { value: 1 } });
    // Temporal antialiasing: the camera is nudged by less than a pixel every frame and the frames are averaged where they still show the
    // same surface. This cleans edges and turns the grain of wide soft shadows into real gradients.
    this.mTaa = fsMat(`varying vec2 vUv; uniform sampler2D tA,tHist,tFx; uniform highp sampler2D tDepth; uniform mat4 uIVPj,uVP0,uVP1; uniform vec2 uRes; uniform float uNew,uBusy; uniform vec4 uBody[4],uBodyD[4];` + /* glsl */`
      vec3 yc(vec3 c){ return vec3(dot(c,vec3(.25,.5,.25)),dot(c,vec3(.5,0.,-.5)),dot(c,vec3(-.25,.5,-.25))); } vec3 rg(vec3 y){ return vec3(y.x+y.y-y.z,y.x+y.z,y.x-y.y-y.z); }
      vec3 hist(vec2 uv){ vec2 p=uv*uRes,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2; vec2 a=(c-1.)/uRes,b=(c+w2/w)/uRes,d=(c+2.)/uRes;
        vec4 s=vec4(texture2D(tHist,vec2(b.x,a.y)).rgb,1.)*(w.x*w0.y)+vec4(texture2D(tHist,vec2(a.x,b.y)).rgb,1.)*(w0.x*w.y)+vec4(texture2D(tHist,b).rgb,1.)*(w.x*w.y)+vec4(texture2D(tHist,vec2(d.x,b.y)).rgb,1.)*(w3.x*w.y)+vec4(texture2D(tHist,vec2(b.x,d.y)).rgb,1.)*(w.x*w3.y); return max(s.rgb/s.a,0.); }
      void main(){ vec2 px=1./uRes; vec3 c=yc(texture2D(tA,vUv).rgb),m=c,q=c*c; float dn=texture2D(tDepth,vUv).r; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ if(x==0&&y==0) continue; vec2 o=vec2(x,y)*px; vec3 s=yc(texture2D(tA,vUv+o).rgb); m+=s; q+=s*s; dn=min(dn,texture2D(tDepth,vUv+o).r); }
        m/=9.; vec3 sd=sqrt(max(q/9.-m*m,0.)); vec4 P=uIVPj*vec4(vUv*2.-1.,dn*2.-1.,1.); P/=P.w; float body=0.; vec3 bd=vec3(0.); for(int i=0;i<4;i++){ vec3 hq=P.xyz-uBody[i].xyz; float r=uBody[i].w,b=smoothstep(r,r*.83,length(hq.xz))*step(.035,hq.y)*step(hq.y,uBodyD[i].w); if(b>body){ body=b; bd=uBodyD[i].xyz; } }   // the courier and the machines carry their own motion, or they would smear
        vec4 a=uVP0*P,b=uVP1*vec4(P.xyz-bd*body,1.); vec2 mv=(b.xy/b.w-a.xy/a.w)*.5,u=vUv-mv; vec2 inb=step(vec2(0.),u)*step(u,vec2(1.)); float ok=inb.x*inb.y*(1.-uNew);
        float moved=length(mv*uRes); body*=clamp(length(bd)*60.,uBusy,1.); sd=sd*mix(mix(1.9,1.25,clamp(moved*.5,0.,1.)),.85,body)+.004; vec3 h=yc(hist(u)); vec3 d=h-m,e=abs(d)/sd; float k=max(e.x,max(e.y,e.z)); vec3 hc=k>1.?m+d/k:h;  float al=mix(.075,.16,clamp(moved*.12,0.,1.)); al=mix(al,.34,body); al=mix(al,.32,clamp((k-1.6)*.18,0.,1.)); al=mix(al,.88,clamp((1.-texture2D(tFx,vUv).a)*1.6,0.,1.));   // sparks, dust and blade trails live a few frames only: show them at once
        gl_FragColor=vec4(max(rg(mix(c,hc,(1.-al)*ok)),0.),1.); }`,
      { tA: { value: null }, tHist: { value: null }, tFx: { value: null }, tDepth: { value: null }, uIVPj: { value: new THREE.Matrix4() }, uVP0: { value: new THREE.Matrix4() }, uVP1: { value: new THREE.Matrix4() }, uRes: { value: new THREE.Vector2() }, uNew: { value: 1 }, uBusy: { value: 0 }, uBody: { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, -99, 0, .1)) }, uBodyD: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) } }); this.bodies = []; this.busy = 0;
    this.mOut = fsMat(`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uPix; uniform float uSharp,uGrain,uT; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      void main(){ vec3 c=texture2D(tA,vUv).rgb,a=texture2D(tA,vUv+vec2(uPix.x,0.)).rgb,b=texture2D(tA,vUv-vec2(uPix.x,0.)).rgb,d=texture2D(tA,vUv+vec2(0.,uPix.y)).rgb,e=texture2D(tA,vUv-vec2(0.,uPix.y)).rgb; vec3 lo=min(c,min(min(a,b),min(d,e))),hi=max(c,max(max(a,b),max(d,e))); c=clamp(c+(c*4.-a-b-d-e)*uSharp,lo,hi);
        float l=dot(c,vec3(.2126,.7152,.0722)); c+=(h(gl_FragCoord.xy+fract(uT)*61.)-.5)*uGrain*(1.2-l); gl_FragColor=vec4(clamp(c,0.,1.),1.); }`, { tA: { value: null }, uPix: { value: new THREE.Vector2() }, uSharp: { value: .22 }, uGrain: { value: 0 }, uT: { value: 0 } });
    this.rt = {}; this.n = 0; this.fresh = true; this.vp0 = new THREE.Matrix4(); this.vp1 = new THREE.Matrix4();
  }
  resize(w, h, q) {
    for (const k in this.rt) this.rt[k].dispose(); (this.mips || []).forEach(m => m.dispose()); (this.ups || []).forEach(m => m.dispose()); const rt = (s, o = HF) => new THREE.WebGLRenderTarget(Math.max(1, Math.round(w * s)), Math.max(1, Math.round(h * s)), o);
    this.w = w; this.h = h; this.q = q; const dt = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); dt.minFilter = dt.magFilter = THREE.NearestFilter;
    this.rt = { scene: new THREE.WebGLRenderTarget(w, h, { ...HF, depthBuffer: true, samples: q.msaa, depthTexture: dt }), a: rt(1), b: rt(1), ao: rt(q.ao || .02), ao2: rt(q.ao || .02), vol: rt(q.vol || .02), vol2: rt(q.vol || .02), half: rt(.5), d1: rt(.5), d2: rt(.5), ldr: rt(1), h0: rt(1), h1: rt(1) }; this.fresh = true;
    this.mips = []; this.ups = []; for (let i = 0, s = .25; i < 6; i++, s /= 2) { this.mips.push(rt(s)); this.ups.push(rt(s)); }
    this.bright = this.rt.br = rt(.5); S.uRes.value.set(w, h);
    for (const [t, c] of [[this.rt.ao, 0xffffff], [this.rt.vol, 0]]) { this.r.setRenderTarget(t); this.r.setClearColor(c, 1); this.r.clear(); }      // what the lighter steps leave out reads as nothing
  }
  render(scene, fx, cam, focus) {
    const { r, rt, w, h } = this, p = (m, t) => FSQ(r, m, t), set = (m, o) => { for (const k in o) { const v = m.uniforms[k]; o[k] && o[k].isVector2 ? v.value.copy(o[k]) : (v.value = o[k]); } return m; }, px = (t, k = 1) => new THREE.Vector2(k / t.width, k / t.height);
    const J = this.n++ % 16 + 1, hal = b => { let f = 1, v = 0, i = J; while (i > 0) { f /= b; v += f * (i % b); i = Math.floor(i / b); } return v - .5; };
    this.vp0.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); cam.projectionMatrix.elements[8] += 2 * hal(2) / w; cam.projectionMatrix.elements[9] += 2 * hal(3) / h; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); U.uJit.value = (this.n % 64) * .61803399 % 1;
    r.setRenderTarget(rt.scene); r.setClearColor(0x000000, 0); r.clear(); r.render(scene, cam);
    S.tDepth.value = rt.scene.depthTexture; S.uVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); S.uIVP.value.copy(S.uVP.value).invert();
    if (this.q.ao) { p(set(this.mAO, { uRad: CONFIG.ao.radius, uProj: .5 / Math.tan(cam.fov * Math.PI / 360), uPix: px(rt.ao) }), rt.ao);
    p(set(this.mBlurD, { tA: rt.ao.texture, uDir: new THREE.Vector2(1 / rt.ao.width, 0) }), rt.ao2); p(set(this.mBlurD, { tA: rt.ao2.texture, uDir: new THREE.Vector2(0, 1 / rt.ao.height) }), rt.ao); }
    p(set(this.mComp, { tRaw: rt.scene.texture, tAO: rt.ao.texture, uTint: lin(CONFIG.ao.tint), uStr: CONFIG.ao.strength }), rt.a);
    p(set(this.mCopy, { tA: rt.a.texture }), rt.b); S.tScene.value = rt.a.texture; r.setRenderTarget(rt.b); r.render(fx, cam);
    this.mVol.uniforms.uVol.value.set(LOOK.vol.top, LOOK.vol.low); { const b = VOL_BOX[world.at]; this.mVol.uniforms.uVolBox.value.set(...(b || [-999, 0, 0, 0])); } if (this.q.vol) { p(this.mVol, rt.vol); for (let i = 0; i < 2; i++) { p(set(this.mBlurD, { tA: rt.vol.texture, uDir: new THREE.Vector2((1 + i) / rt.vol.width, 0) }), rt.vol2); p(set(this.mBlurD, { tA: rt.vol2.texture, uDir: new THREE.Vector2(0, (1 + i) / rt.vol.height) }), rt.vol); } }
    const D = CONFIG.dof, sh = U.uSunCol.value.clone().multiplyScalar(LOOK.shafts.strength);
    p(set(this.mPre, { tA: rt.b.texture, tVol: rt.vol.texture, uDof: new THREE.Vector4(focus, D.near, D.far, D.amount), uShaft: sh, uPix: px(rt.b) }), rt.half);
    let dof = rt.half; if (this.q.dof) { const m = D.max * h / 1080; p(set(this.mDof, { tA: rt.half.texture, uPix: px(rt.half), uMax: m * 1.25, uRot: 0 }), rt.d1); p(set(this.mDof, { tA: rt.d1.texture, uPix: px(rt.half), uMax: m * .7, uRot: 1.2 }), rt.d2); dof = rt.d2; }
    p(set(this.mBright, { tA: rt.half.texture, uT: LOOK.bloom.threshold }), this.bright); let src = this.bright; for (const m of this.mips) { p(set(this.mDown, { tA: src.texture, uPix: px(src) }), m); src = m; }
    let up = this.mips[5]; for (let i = 4; i >= 0; i--) { p(set(this.mUp, { tA: up.texture, tB: this.mips[i].texture, uPix: px(up) }), this.ups[i]); up = this.ups[i]; }
    const g = LOOK.grade; p(set(this.mFinal, { tA: rt.b.texture, tVol: rt.vol.texture, tDof: dof.texture, tBloom: up.texture, uShaft: sh, uLift: V3(...g.lift).multiplyScalar(4), uGain: V3().fromArray(new THREE.Color(...g.gain).convertLinearToSRGB().toArray()), uG: new THREE.Vector4(g.contrast, g.saturation, g.vignette, g.grain), uG2: new THREE.Vector4(g.liftI, g.gainI, 0, 0), uBloom: LOOK.bloom.strength, uDofOn: this.q.dof ? 1 : 0, uTM: { aces: 0, agx: 1, neutral: 2 }[g.tonemap], uTime2: U.uTime.value, toneMappingExposure: g.exposure * (1 - .90 * LOOK.hush) * (1 - (LOOK.veil || 0)) }), rt.ldr);
    const M = this.mTaa.uniforms, A = this.n & 1 ? rt.h0 : rt.h1, B = this.n & 1 ? rt.h1 : rt.h0; M.tA.value = rt.ldr.texture; M.tHist.value = B.texture; M.tFx.value = rt.b.texture; M.tDepth.value = rt.scene.depthTexture; M.uIVPj.value.copy(S.uIVP.value); M.uVP0.value.copy(this.vp1); M.uVP1.value.copy(this.vp0); M.uRes.value.set(w, h); M.uNew.value = this.fresh ? 1 : 0; M.uBusy.value = this.busy; for (let i = 0; i < 4; i++) { const b = this.bodies[i], B = M.uBody.value[i], D = M.uBodyD.value[i]; if (!b) { B.set(0, -99, 0, .1); D.set(0, 0, 0, 0); continue; } const o = b.old || (b.old = V3().copy(b.p)); D.set(b.p.x - o.x, b.p.y - o.y, b.p.z - o.z, b.h); if (D.x * D.x + D.y * D.y + D.z * D.z > .25) D.set(0, 0, 0, b.h); B.set(b.p.x, b.p.y, b.p.z, b.r); o.copy(b.p); } this.fresh = false; p(this.mTaa, A); this.vp1.copy(this.vp0);
    const O = this.mOut.uniforms; O.tA.value = A.texture; O.uPix.value.set(1 / w, 1 / h); O.uGrain.value = g.grain; O.uT.value = U.uTime.value; p(this.mOut, null);
  }
}
