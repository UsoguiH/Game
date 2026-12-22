// =====================================================================
// 11d. WHAT THE COURIER LEAVES BEHIND: ripples, footprints, splashes, dust, small animals
// =====================================================================
// --- ripples: a real wave equation on a small height field over the wading area -------------
class Ripples {
  constructor(r) {
    this.r = r; const [W, H] = [512, 256], o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.a = new THREE.WebGLRenderTarget(W, H, o); this.b = new THREE.WebGLRenderTarget(W, H, o);
    this.sp = Array.from({ length: 8 }, () => new THREE.Vector4()); this.n = 0; this.calm = 0;
    this.m = fsMat(/* glsl */`varying vec2 vUv; uniform sampler2D tA,tShore; uniform vec4 uRipRect,uShoreRect,uS[8]; uniform int uN; uniform vec2 uPix,uShift;
      float land(vec2 uv){ vec2 w=uRipRect.xy+uv*uRipRect.zw; return step(texture2D(tShore,(w-uShoreRect.xy)/uShoreRect.zw).g*8.,.03); }
      void main(){ vec4 c=texture2D(tA,vUv+uShift); if(land(vUv)>.5){ gl_FragColor=vec4(0.); return; } float s=0.; vec2 d[4]; d[0]=vec2(uPix.x,0.);d[1]=-d[0];d[2]=vec2(0.,uPix.y);d[3]=-d[2];
        for(int i=0;i<4;i++) s+=mix(texture2D(tA,vUv+uShift+d[i]).r,c.r,land(vUv+d[i])); float lap=s-4.*c.r;
        float vel=(c.r-c.g)*.988, h=c.r*.9985+vel+lap*.20, f=c.b*.972; vec2 P=uRipRect.xy+vUv*uRipRect.zw;
        for(int i=0;i<8;i++){ if(i>=uN) break; vec2 q=P-uS[i].xy; float g=exp(-dot(q,q)/(uS[i].z*uS[i].z)); h+=uS[i].w*g; f+=abs(uS[i].w)*g*24.; }
        vec2 e=min(vUv,1.-vUv)*uRipRect.zw; float edge=smoothstep(0.,.9,min(e.x,e.y)); h*=mix(.9,1.,edge); gl_FragColor=vec4(clamp(h,-.2,.2),c.r,min(f,1.),lap); }`,
      { tA: { value: null }, tShore: U.tShore, uRipRect: U.uRipRect, uShoreRect: U.uShoreRect, uS: { value: this.sp }, uN: { value: 0 }, uPix: { value: new THREE.Vector2(1 / W, 1 / H) }, uShift: { value: new THREE.Vector2() } });
    for (const t of [this.a, this.b]) { r.setRenderTarget(t); r.setClearColor(0, 0); r.clear(); } U.tRipple.value = this.a.texture;
  }
  clear() { for (const t of [this.a, this.b]) { this.r.setRenderTarget(t); this.r.setClearColor(0, 0); this.r.clear(); } this.calm = 99; this.n = 0; }
  add(x, z, r, a) { if (this.n < 8) this.sp[this.n++].set(x, z, r, a); this.calm = 0; }
  // the little sea moves along with whoever stirs it, a whole number of its cells at a time
  follow(x, z) { const R = U.uRipRect.value, cx = R.z / 512, cz = R.w / 256, dx = x - R.x - R.z / 2, dz = z - R.y - R.w / 2; if (Math.abs(dx) < 1.5 && Math.abs(dz) < 1) return; const i = Math.round(dx / cx), j = Math.round(dz / cz); R.x += i * cx; R.y += j * cz; const s = this.m.uniforms.uShift.value; s.x += i / 512; s.y += j / 256; }
  step(dt) { if (this.calm > 9 && !this.n) return; this.calm += dt; const m = this.m.uniforms; m.uN.value = this.n; m.tA.value = this.a.texture; U.tRipple.value = null; FSQ(this.r, this.m, this.b); const t = this.a; this.a = this.b; this.b = t; U.tRipple.value = this.a.texture; this.n = 0; m.uShift.value.set(0, 0); }
}
// --- prints: one map over the walkable ground. R = wet stone (dries in 5 s), G = pressed sand (fills in 45 s) --------
class Prints {
  constructor(r) {
    this.r = r; const R = U.uPrintRect.value, k = 80, o = { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.t = new THREE.WebGLRenderTarget(Math.round(R.z * k), Math.round(R.w * k), o); r.setRenderTarget(this.t); r.setClearColor(0, 0); r.clear(); U.tPrint.value = this.t.texture; this.acc = 0; this.life = 0; this.q = [];
    this.fade = fsMat(`uniform vec3 uK; void main(){ gl_FragColor=vec4(uK,0.); }`, { uK: { value: V3() } }); this.fade.transparent = true; this.fade.blending = THREE.CustomBlending; this.fade.blendEquation = THREE.ReverseSubtractEquation; this.fade.blendSrc = this.fade.blendDst = THREE.OneFactor;
    this.m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { uR: U.uPrintRect, uP: { value: new THREE.Vector4() }, uD: { value: new THREE.Vector4() } },
      vertexShader: `uniform vec4 uR,uP,uD; varying vec2 q; void main(){ q=position.xy*2.; float s=uD.x; vec2 l=q*s,w=uP.xy+vec2(l.x*uP.w+l.y*uP.z,-l.x*uP.z+l.y*uP.w); gl_Position=vec4(w/uR.zw*2.-1.,0.,1.); }`,
      fragmentShader: `uniform vec4 uD; varying vec2 q; float el(vec2 p,vec2 r){ return (length(p/r)-1.)*min(r.x,r.y); } void main(){ vec2 p=q*uD.x; float v; if(uD.w<.5){ p/=1.22; p.x+=p.y*.10*uD.z; float d=min(el(p-vec2(0.,.048),vec2(.046,.056)),el(p-vec2(0.,-.028),vec2(.036,.040))); d=min(d,el(p-vec2(0.,.008),vec2(.030,.045))); v=smoothstep(.007,-.008,d); } else { float a=atan(p.y,p.x); v=smoothstep(1.,.7,length(q)*(1.+.22*sin(a*3.+uD.z*9.)+.12*sin(a*7.+uD.z*31.))); } gl_FragColor=uD.w>=2.?vec4(0.,v*uD.y,0.,1.):uD.w>=1.?vec4(v*uD.y,0.,0.,1.):uD.y<0.?vec4(0.,-v*uD.y,0.,1.):vec4(v*uD.y,0.,0.,1.); }` });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), this.m); this.mesh.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.mesh); this.cam = new THREE.Camera();
  }
  foot(x, z, yaw, side, k, sand) { this.q.push([x, z, yaw, .150, sand ? -k : k, side ? -1 : 1, 0]); }
  drop(x, z, s, k, seed) { this.q.push([x, z, 0, s, k, seed, 1]); }
  step(dt) { this.acc += dt; this.life -= dt; if (!this.q.length && this.life < 0) return; const r = this.r;
    if (this.acc > .1) { const e = 1 / 255; this.sand = (this.sand || 0) + this.acc / 45 * 255; const g = Math.floor(this.sand); this.sand -= g; this.fade.uniforms.uK.value.set(Math.round(this.acc / 5 * 255) * e, g * e, 0); this.acc = 0; FSQ(r, this.fade, this.t); }
    while (this.q.length) { const [x, z, a, s, k, sd, ty] = this.q.shift(), S = U.uPrintRect.value.z, mod = v => v - Math.floor(v / S) * S, X = mod(x), Z = mod(z); this.m.uniforms.uD.value.set(s, k, sd, ty); r.setRenderTarget(this.t);      // the map is a torus the courier walks around on
      for (const ox of [0, X < s ? S : X > S - s ? -S : 0]) for (const oz of [0, Z < s ? S : Z > S - s ? -S : 0]) { this.m.uniforms.uP.value.set(X + ox, Z + oz, Math.sin(a), Math.cos(a)); r.render(this.sc, this.cam); if (!oz) break; } this.life = 46; } }
}
// --- droplets, dust and sparks: one draw call, simulated here, lit in the shader ----------------
const PN = 420;
class Bits {
  constructor() {
    this.p = new Float32Array(PN * 3); this.v = new Float32Array(PN * 3); this.d = new Float32Array(PN * 4); this.life = new Float32Array(PN); this.max = new Float32Array(PN); this.size = new Float32Array(PN); this.i = 0; this.live = 0; this.rnd = RNG(77); this.w = new Float32Array(PN * 3);
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('aD', new THREE.BufferAttribute(this.d, 4)); g.setAttribute('aV', new THREE.BufferAttribute(this.w, 3)); for (const k in g.attributes) g.attributes[k].setUsage(THREE.DynamicDrawUsage);
    this.m = new THREE.ShaderMaterial({ ...FXBASE, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, ...S, uPx: { value: 1 } },
      vertexShader: `attribute vec4 aD; attribute vec3 aV; varying vec4 vD; varying vec3 vP,vA; varying float vS; uniform float uPx;` + GLSL_COMMON + `void main(){ vD=aD; vP=position; vS=sunShadowFast(position); vec4 c=projectionMatrix*viewMatrix*vec4(position,1.); vec3 e=mat3(viewMatrix)*aV; float el=length(e.xy); vA=vec3(el>.001?e.xy/el:vec2(1.,0.),el); gl_Position=c; gl_PointSize=max(uPx*aD.x/c.w,aD.x>0.?1.5:0.); if(aD.x<=0.) gl_Position=vec4(2.,2.,2.,1.); }`,
      fragmentShader: `varying vec4 vD; varying vec3 vP,vA; varying float vS;` + GLSL_COMMON + GLSL_SCREEN + GLSL_SOFT + /* glsl */`void main(){ if(vD.z>4.5){ vec2 z=vec2(gl_PointCoord.x,1.-gl_PointCoord.y)*2.-1.; float r=length(z),al=dot(z,vA.xy),an=atan(z.y,z.x+1e-5),f=vD.w*6.283; float ray=pow(sat(.5+.5*cos(an*5.+f*3.)),14.)*.55+pow(sat(.5+.5*cos(an*3.-f*2.)),22.)*.8; float go=.30+.45*sat(al/max(r,.02))+.25*vD.w; float s=smoothstep(go,go*.15,r)*ray+smoothstep(.17,.03,r)*1.2; s*=vD.y*softDepth(vP+normalize(uCam-vP)*.75,.03); if(s<.015) discard; gl_FragColor=vec4((vD.z>5.25?mix(vec3(1.,.03,.13),vec3(1.,.42,.46),sat(s*.8-.15))*s*3.4:mix(vec3(1.,.36,.06),vec3(1.,.86,.60),sat(s*1.1))*s*6.),sat(s*1.2)); return; }
        if(vD.z>3.5){ vec2 z=vec2(gl_PointCoord.x,1.-gl_PointCoord.y)*2.-1.; float al=dot(z,vA.xy),ac=dot(z,vec2(-vA.y,vA.x)); float t=al*.5+.5,wd=mix(.03,.19,t); float b=smoothstep(1.,.2,abs(ac)/wd)*smoothstep(0.,.55,t)*smoothstep(1.,.86,t)*vD.y*smoothstep(.25,1.3,vA.z); b*=softDepth(vP+normalize(uCam-vP)*.32,.01); if(b<.01) discard; vec3 h=mix(vec3(1.,.20,.02),vec3(1.,.72,.34),t*vD.y); if(vD.z>4.15) h=mix(vec3(.85,.01,.10),vec3(1.,.13,.20),t*vD.y)*.42; gl_FragColor=vec4(h*b*(2.2+5.*vD.y),sat(b*1.25)); return; }
        if(vD.z>2.5){ float sp=vD.w*6.283+uTime*(vD.w-.5)*24.*step(.05,vA.z); vec2 z=gl_PointCoord*2.-1.; z=mat2(cos(sp),sin(sp),-sin(sp),cos(sp))*z; z.x*=1.25+.5*fract(vD.w*7.); float e=max(abs(z.x)*.9+z.y*.32,abs(z.y)*1.05-z.x*.25); if(e>.72) discard; float k=fract(vD.z*4.); vec3 A=vD.z<3.1?vec3(.52,.215,.115):vD.z<3.3?vec3(.72,.47,.29):vec3(.80,.52,.20); float li=.5+.5*sin(sp*2.+vD.w*9.); vec3 cc=A*(uSkyCol*.62+uSunCol*vS*(.12+.55*li)); for(int i=0;i<6;i++){ vec3 L=uLPos[i].xyz-vP; float r2=uLPos[i].w*uLPos[i].w; cc+=A*uLCol[i]*max(0.,1.-dot(L,L)/r2)*.5/(dot(L,L)+.45); } float a=vD.y*smoothstep(.72,.60,e)*softDepth(vP,.01); gl_FragColor=vec4(applyFog(cc,vP)*a,a); return; } vec2 q=gl_PointCoord*2.-1.; float r=length(q); if(r>1.) discard; vec3 c; float a;
        if(vD.z<.5){ a=smoothstep(1.,.55,r)*vD.y; float spec=smoothstep(.55,.0,length(q-vec2(.28,-.34))); c=uSkyCol*.55+uSunCol*vS*(.10+1.25*spec); a*=softDepth(vP,.02); gl_FragColor=vec4(c*a,a*.62); }
        else if(vD.z<1.5){ float n=texture(tNoise,q*.11+vD.w*vec2(3.7,1.9)).r,m=texture(tNoise,q*.25+vD.w*vec2(1.7,2.9)).g; a=smoothstep(1.,.1,r+(n-.5)*1.1)*smoothstep(.15,.6,m+.2)*vD.y*softDepth(vP,.16); float th=.5+.5*dot(normalize(vec3(q.x,-q.y,.6)),normalize(vec3(.55,.75,.2))); c=vec3(.74,.47,.27)*(uSkyCol*.75+uSunCol*vS*(.16+.42*th)); for(int i=0;i<2;i++){ vec3 L=uLPos[i].xyz-vP; c+=uLCol[i]*.05/(dot(L,L)+.6); } gl_FragColor=vec4(applyFog(c,vP)*a,a); }
        else { a=smoothstep(1.,.0,r)*vD.y*softDepth(vP,.02); gl_FragColor=vec4(vec3(1.,.46,.12)*a*a*7.,a*.4); } }` });
    this.o = new THREE.Points(g, this.m); this.o.frustumCulled = false; this.o.renderOrder = 4;
  }
  add(type, x, y, z, vx, vy, vz, size, life, a = 1) { const i = this.i; this.i = (i + 1) % PN; this.p.set([x, y, z], i * 3); this.v[i * 3] = vx; this.v[i * 3 + 1] = vy; this.v[i * 3 + 2] = vz; this.life[i] = this.max[i] = life; this.size[i] = size; this.d[i * 4 + 1] = a; this.d[i * 4 + 2] = type; this.d[i * 4 + 3] = this.rnd(); this.al = this.al || new Float32Array(PN); this.al[i] = a; this.w.set([vx, vy, vz], i * 3); }
  step(dt, rip) { this.live = 0; for (let i = 0; i < PN; i++) { if (this.life[i] <= 0) { this.d[i * 4] = 0; continue; } this.live++; this.life[i] -= dt; const k = i * 3, t = 1 - this.life[i] / this.max[i], ty = this.d[i * 4 + 2], v = this.v, p = this.p;
      if (ty < .5) { v[k + 1] -= 8.6 * dt; this.d[i * 4] = this.size[i] * (1 - .35 * t); if (p[k + 1] < U.uWaterY.value + .004 && v[k + 1] < 0) { if (rip && this.rnd() < .5) rip.add(p[k], p[k + 2], .055, -.0035); this.life[i] = 0; } this.d[i * 4 + 1] = this.al[i] * sstep(0, .12, 1 - t); }
      else if (ty < 1.5) { const f = Math.exp(-dt * 4.2), w = U.uWind.value; v[k] = v[k] * f + w.x * .35 * dt; v[k + 1] = v[k + 1] * f + .10 * dt; v[k + 2] = v[k + 2] * f + w.y * .35 * dt; this.d[i * 4] = this.size[i] * (.45 + 1.15 * Math.sqrt(t)); this.d[i * 4 + 1] = this.al[i] * sstep(0, .08, t) * (1 - t) * (1 - t); }
      else if (ty > 4.5) { v[k] *= .2; v[k + 1] *= .2; v[k + 2] *= .2; this.d[i * 4] = this.size[i] * (.72 + .5 * Math.sqrt(t)); this.d[i * 4 + 1] = this.al[i] * (1 - t * t); }
      else if (ty > 2.5) { v[k + 1] -= (ty > 3.5 ? 7.5 : 9.8) * dt; const f = Math.exp(-dt * (ty > 3.5 ? 2.2 : .5)); v[k] *= f; v[k + 2] *= f; if (this.nav) { const g = this.nav.bil(this.nav.body, p[k], p[k + 2]) + .012; if (p[k + 1] < g && v[k + 1] < 0) { if (g < U.uWaterY.value) { if (rip && ty < 3.5) rip.add(p[k], p[k + 2], .06, -.006); this.life[i] = 0; } p[k + 1] = g; v[k + 1] *= -.32; v[k] *= .55; v[k + 2] *= .55; if (ty < 3.5 && Math.abs(v[k + 1]) < .35) { v[k] = v[k + 1] = v[k + 2] = 0; } } } this.d[i * 4] = this.size[i] * (ty > 3.5 ? 1 - .5 * t : 1); this.d[i * 4 + 1] = this.al[i] * (ty > 3.5 ? (1 - t) : 1 - sstep(.72, 1, t)); this.w[k] = v[k]; this.w[k + 1] = v[k + 1]; this.w[k + 2] = v[k + 2]; }
      else { const f = Math.exp(-dt * 2.4); v[k] = v[k] * f + (this.rnd() - .5) * 2.2 * dt; v[k + 1] = v[k + 1] * f + .75 * dt; v[k + 2] = v[k + 2] * f + (this.rnd() - .5) * 2.2 * dt; this.d[i * 4] = this.size[i]; this.d[i * 4 + 1] = this.al[i] * (1 - t) * (.6 + .4 * Math.sin(t * 40 + i)); }
      for (let e = 0; e < 3; e++) p[k + e] += v[k + e] * dt; }
    this.o.visible = this.live > 0 || this.had; this.had = this.live > 0; if (this.o.visible) { this.g.attributes.position.needsUpdate = true; this.g.attributes.aD.needsUpdate = true; this.g.attributes.aV.needsUpdate = true; } }
}
// --- turn movement events into water, prints and dust -----------------------------------------------
class Traces {
  constructor(r) { this.rip = new Ripples(r); this.pr = new Prints(r); this.bits = new Bits(); this.R = RNG(4242); this.legs = [V3(), V3()]; this.drip = 0; this.first = true; }
  step(dt, m) {
    const { rip, pr, bits, R } = this;
    for (const e of m.ev) { const d = U.uWaterY.value - e.y, water = d > .012, sand = e.kind === 'sand', fx = Math.sin(e.yaw), fz = Math.cos(e.yaw);
      if (e.type === 'step') {
        if (water) { const k = e.k * clamp(.35 + d * 3); rip.add(e.x, e.z, .085, -.046 * k); this.crown(e.x, e.z, Math.round(4 + 12 * e.k * sstep(0, .08, d)), .7 + 1.0 * e.k, m); }
        else { if (m.wet > .25) pr.foot(e.x, e.z, e.yaw, e.s, clamp(.35 + m.wet * .8), false); if (sand) { pr.foot(e.x, e.z, e.yaw, e.s, .9, true); if (m.wet < .5) this.puff(e.x, e.y, e.z, 1 + Math.round(e.k), .20 * e.k, .10, .30 * e.k); } else if (m.wet < .2 && e.k > .8) this.puff(e.x, e.y, e.z, 1, .12, .07, .15); } }
      else if (e.type === 'lift' && water) { rip.add(e.x, e.z, .08, .016 * e.k); if (e.k > .8) this.crown(e.x + fx * .05, e.z + fz * .05, 3, .7, m); }
      else if (e.type === 'roll') { const F = m.ft; if (water) this.crown(e.x, e.z, 16, 1.7, m); else { this.puff(e.x, e.y, e.z, 5, .5, .14, sand ? .55 : .32, -F.ax * .9, -F.az * .9); if (sand) { pr.drop(e.x + F.ax * .8, e.z + F.az * .8, .20, .8, R()); pr.q[pr.q.length - 1][6] = 2; } } }
      else if (e.type === 'land') { water ? this.crown(e.x, e.z, 10, 1.3, m) : this.puff(e.x, e.y, e.z, 4, .6, .13, sand ? .5 : .28, m.vx * .2, m.vz * .2); }
      else if (e.type === 'swing' && e.k === 2 && water) this.crown(e.x + fx * .5, e.z + fz * .5, 12, 1.5, m);
      else if ((e.type === 'pivot' || e.type === 'stop') && !water && m.sp > 1) this.puff(e.x + m.vx * .05, m.y, e.z + m.vz * .05, e.type === 'pivot' ? 6 : 3, .55, .15, sand ? .62 : .38, m.vx * .35, m.vz * .35);
      else if (e.type === 'pivot' && water) this.crown(e.x, e.z, 14, 1.6, m);
    }
    // legs pushing through the surface: raise it in front, draw it down behind
    for (const s of [0, 1]) { const f = m.feet[s], l = this.legs[s], c = m.cur.p, a = BN.sh[s] * 3, b = BN.ft[s] * 3, ya = c[a + 1], yb = c[b + 1]; const wy = U.uWaterY.value; let t = clamp((ya - wy) / Math.max(.01, ya - yb)); const x = lerp(c[a], c[b], t), z = lerp(c[a + 2], c[b + 2], t); if (yb < wy + .02 && !this.first) { const vx = (x - l.x) / dt, vz = (z - l.z) / dt, v = Math.hypot(vx, vz); if (v > .25 && v < 9) { const k = Math.min(v, 4) * .00145; rip.add(x + vx / v * .055, z + vz / v * .055, .070, k); rip.add(x - vx / v * .055, z - vz / v * .055, .070, -k); } } l.set(x, 0, z); }
    if (m.depth > .33) { const v = m.sp; if (v > .3) rip.add(m.p.x + m.vx / v * .10, m.p.z + m.vz / v * .10, .13, .0011 * v); }
    this.first = false;
    // dripping dry
    if (m.wet > .15 && m.depth < .02) { this.drip -= dt * (1 + m.sp * 1.5); if (this.drip < 0) { this.drip = lerp(.55, .10, m.wet) * (.6 + R() * .8); const a = R() * TAU, r = .05 + .12 * R(); bits.add(0, m.p.x + Math.cos(a) * r, m.y + .20 + .1 * R(), m.p.z + Math.sin(a) * r, m.vx * .6, -.2, m.vz * .6, .020, .22, .8); pr.drop(m.p.x + Math.cos(a) * r + m.vx * .1, m.p.z + Math.sin(a) * r + m.vz * .1, .020 + .030 * R(), .55 + .4 * R(), R()); } }
    // sparks shaken loose by hard turns
    if (m.w.skid > .5 && R() < .35) { const h = m.head; bits.add(2, h.x, h.y + .16, h.z, m.vx * .3 + (R() - .5) * .5, .5 + R() * .5, m.vz * .3 + (R() - .5) * .5, .016, .5 + R() * .5, 1); }
    rip.step(dt); pr.step(dt); bits.step(dt, rip);
  }
  clear() { this.rip.clear(); this.first = true; }
  // --- what blows leave in the air and on the ground -------------------------------------------------------------------
  spray(kind, x, y, z, hx, hz, n, v, wide, size, life, up = .35) { const R = this.R; for (let i = 0; i < n; i++) { const a = (R() - .5) * wide * 2, c = Math.cos(a), s = Math.sin(a), q = v * (.35 + .75 * R()); this.bits.add(kind, x + (R() - .5) * .06, y + (R() - .5) * .08, z + (R() - .5) * .06, (hx * c + hz * s) * q, q * (up * (R() * 1.5 - .15)) + .4 * R(), (-hx * s + hz * c) * q, size * (.55 + .9 * R()), life * (.6 + .7 * R()), 1); } }
  fight(dt, D) {
    const { bits, pr, rip, R } = this, sandAt = (x, z) => x > 8.1 && z > -5;
    for (const e of D.ev) {
      if (e.type === 'hit') { let ox = e.hx - e.nx * 1.15, oz = e.hz - e.nz * 1.15; { const l = Math.hypot(ox, oz) || 1; ox /= l; oz /= l; } const foe = e.foe, st = foe.kind === 'sentinel' ? 3.2 : 3, k = e.heavy || e.behind ? 1.5 : 1; bits.add(5, e.x, e.y + .06, e.z, ox * 2, .5, oz * 2, 1.25 * (k > 1 ? 1.35 : 1), .10, 1); this.spray(4, e.x, e.y, e.z, ox, oz, Math.round(13 * k), 6.0 * k, .75, .46, .30, .45); this.spray(st, e.x, e.y, e.z, ox, oz, Math.round(11 * k), 3.1 * k, .95, .088, 1.5, .85); if (foe.kind === 'sweeper' && !e.behind) this.spray(3.4, e.x, e.y, e.z, ox, oz, 3, 2.6, .8, .060, 1.3, .9); this.puff(e.x, e.y - .1, e.z, Math.round(2 * k), .5, .16, .42, e.hx * 1.1, e.hz * 1.1); this.puff(foe.p.x, foe.y, foe.p.z, 2, .6, .16, .4, e.hx, e.hz); if (e.behind) for (let i = 0; i < 6; i++) bits.add(2, e.x, e.y, e.z, e.hx * 1.5 * R(), .6 + R(), e.hz * 1.5 * R(), .03, .5 + .4 * R(), 1); if (e.dead) { this.puff(foe.p.x, foe.y, foe.p.z, 9, 1.0, .30, .55, e.hx * .8, e.hz * .8); this.spray(st, foe.p.x, foe.y + .35, foe.p.z, e.hx, e.hz, 16, 2.6, 2.6, .060, 2.2, 1.1); } }
      else if (e.type === 'hurt') { this.spray(3, e.x, e.y, e.z, e.hx, e.hz, e.big ? 12 : 8, 2.6, .9, .068, 1.6, .9); bits.add(5.5, e.x, e.y, e.z, e.hx * 2, .3, e.hz * 2, e.big ? 1.35 : 1.05, .10, 1); this.spray(4.3, e.x, e.y, e.z, e.hx, e.hz, e.big ? 14 : 9, 4.6, .9, .38, .28, .5); for (let i = 0; i < 9; i++) bits.add(2, e.x, e.y + .45, e.z, e.hx * 1.4 * R() + (R() - .5), .5 + 1.2 * R(), e.hz * 1.4 * R() + (R() - .5), .022, .5 + .6 * R(), 1); }
      else if (e.type === 'heal') for (let i = 0; i < 5; i++) { const a = R() * TAU; bits.add(2, e.x + Math.cos(a) * .16, e.y, e.z + Math.sin(a) * .16, Math.cos(a) * .5, .5 + .6 * R(), Math.sin(a) * .5, .022, .55, 1); }
      else if (e.type === 'slip') this.puff(e.x, e.y, e.z, 3, .8, .14, .35);
    }
    for (const f of D.foes) { for (const e of f.ev) { const sand = sandAt(e.x, e.z), g = e.y;
        if (e.type === 'tick') { if (sand) { pr.drop(e.x, e.z, .040, .7, R()); pr.q[pr.q.length - 1][6] = 2; if (e.k > .6 && R() < .5) this.puff(e.x, g, e.z, 1, .15, .07, .25); } }
        else if (e.type === 'stomp') { this.puff(e.x, g, e.z, e.k > .8 ? 5 : 2, .5 * e.k, .13, .42 * e.k); }
        else if (e.type === 'shake') { const s = f.kind === 'sweeper'; for (let i = 0; i < (s ? 3 : 1); i++) { const a = R() * TAU, r = s ? .42 : .1; this.bits.add(3.2, e.x + Math.cos(a) * r * R(), e.y + (s ? .16 : 0), e.z + Math.sin(a) * r * R(), Math.cos(a) * .9 * R(), .7 * R(), Math.sin(a) * .9 * R(), .018 + .020 * R(), .7, .95); } this.puff(e.x, e.y + (s ? .05 : 0), e.z, s ? 2 : 1, s ? .9 : .2, .15, .42); }
        else if (e.type === 'wake' && f.kind === 'sweeper') this.puff(e.x, g, e.z, 8, 1.1, .22, .55);
        else if (e.type === 'scrape') { sand ? this.puff(e.x, g, e.z, 1, .35, .10, .4) : 0; bits.add(4, e.x, g + .03, e.z, (R() - .5) * 2.4, .8 + R(), (R() - .5) * 2.4, .20, .2, .8); }
        else if (e.type === 'plant') { this.puff(e.x, g, e.z, 5, .7, .14, .5); this.spray(4, e.x, g + .05, e.z, f.lx, f.lz, 8, 3.4, 1.0, .26, .25, .8); this.spray(3.2, e.x, g + .05, e.z, f.lx, f.lz, 5, 2, 1.4, .045, 1.3, 1.2); }
        else if (e.type === 'chunk') { this.puff(e.x, g, e.z, 1, .4, .10, .4 * e.k); if (e.k > .6) this.spray(f.kind === 'sentinel' ? 3.2 : 3, e.x, g + .03, e.z, 1, 0, 2, 1.3, 3.1, .034, 1.1, 1); }
        else if (e.type === 'rebuild') this.puff(e.x, g, e.z, 4, .5, .2, .4); }
      if (f.arcOn) { const b = f.cur.p, i = SW.blade * 3, y = f.nav.bil(f.nav.body, b[i], b[i + 2]); if (R() < .8) this.puff(b[i], y, b[i + 2], 1, .5, .13, .38, f.vx, f.vz); } }
    for (const b of D.embers) if (b.t > 0) { bits.add(2, b.x, b.y, b.z, 0, 0, 0, .085, 1 / 60 * 1.5, 1); bits.add(2, b.x, b.y, b.z, b.vx * .1, b.vy * .1, b.vz * .1, .034, .26 + .2 * R(), .9); }
  }
  crown(x, z, n, v, m) { const R = this.R; for (let i = 0; i < n; i++) { const a = R() * TAU, s = (.25 + .75 * R()) * v; this.bits.add(0, x + Math.cos(a) * .05, .012, z + Math.sin(a) * .05, Math.cos(a) * s * .55 + m.vx * .38, s * (.85 + .7 * R()), Math.sin(a) * s * .55 + m.vz * .38, .020 + .036 * R() * R(), .9, .95); } }
  puff(x, y, z, n, v, size, a, bx = 0, bz = 0) { const R = this.R; for (let i = 0; i < n; i++) { const t = R() * TAU; this.bits.add(1, x + Math.cos(t) * .05, y + .035, z + Math.sin(t) * .05, Math.cos(t) * v * R() + bx * (.5 + R()), .10 + .25 * R() * v, Math.sin(t) * v * R() + bz * (.5 + R()), size * (1.2 + 1.2 * R()), .55 + .5 * R(), a * (.7 + .5 * R())); } }
}
