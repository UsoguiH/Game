// =====================================================================
// 13. BOOT, FRAME LOOP, QUALITY, DEBUG PANEL
// =====================================================================
const params = new URLSearchParams(location.search), canvas = document.getElementById('view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, stencil: false, powerPreference: 'high-performance' });
renderer.setOpaqueSort((a, b) => a.groupOrder - b.groupOrder || a.renderOrder - b.renderOrder || a.z - b.z || a.id - b.id);      // nearest first, so stone behind stone is never coloured in
renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.autoClear = false; renderer.info.autoReset = false;
const scene = new THREE.Scene(), fx = new THREE.Scene(), cam = new THREE.PerspectiveCamera(CONFIG.camera.fov, 1, 4, 420);
scene.matrixWorldAutoUpdate = true;
const setBar = (t, msg) => { document.getElementById('prog').style.strokeDashoffset = 100 * (1 - t); if (msg) document.getElementById('loadmsg').textContent = msg; };
const touch = matchMedia('(pointer: coarse)').matches;
let nav, motion, rig, traces, input, hint, hint2, life, fight, D, lamp, sling, glint, halo, dust; const sound = new Sound(), chunks = [], T1 = V3(), T2 = V3(), T3 = V3();
let quality = params.get('q') || (touch ? 'low' : 'medium'), Q = CONFIG.quality[quality], pipe, shadowRT, shadowCam, hero, world, ground, heroLight = V3(), paused = false, time = 0;

// everything that depends on the mood of the zone goes to the shaders from here
const col3 = (u, c, k = 1) => u.value.set(c[0] * k, c[1] * k, c[2] * k);
function applyLook() {
  const c = LOOK, el = c.sun.elevation * Math.PI / 180, az = c.sun.azimuth * Math.PI / 180, b = -Math.SQRT1_2, dark = 1 - .97 * c.hush;
  const hx = b * Math.cos(az) + Math.SQRT1_2 * Math.sin(az), hz = b * Math.cos(az) - Math.SQRT1_2 * Math.sin(az);
  U.uSunDir.value.set(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
  col3(U.uSunCol, c.sun.color, c.sun.intensity * dark); U.uCloud.value = c.sun.cloud;
  col3(U.uSkyCol, c.ambient.sky, c.ambient.skyI * 2); col3(U.uGndCol, c.ambient.ground, c.ambient.groundI * 2); col3(U.uEnvK, c.ambient.envK);
  U.uEnvI.value = c.ambient.env; U.uBounce.value = c.ambient.bounce * dark; U.uAoPow.value = c.ambient.aoPower;
  col3(U.uFogWarm, c.fog.warm); col3(U.uFogCool, c.fog.cool); U.uFog.value.set(c.fog.density, c.fog.base, c.fog.height, c.fog.inscatter); U.uMist.value = c.fog.mist;
  U.uDeepGlow.value.set(c.glow.color[0] * c.glow.intensity, c.glow.color[1] * c.glow.intensity, c.glow.color[2] * c.glow.intensity, c.glow.height);
  U.uCaus.value = c.water.caustics ?? 1; col3(WATER_U.uShallow, c.water.shallow); col3(WATER_U.uDeep, c.water.deep); WATER_U.uClar.value = c.water.clarity; WATER_U.uW.value.set(c.water.waves, c.water.reflect, c.water.glint, c.water.foam);
}
function applyConfig() { const c = CONFIG; U.uWind.value.set(...c.wind.dir, c.wind.strength); const wl = Math.hypot(...c.wind.dir); U.uWind.value.x /= wl; U.uWind.value.y /= wl; if (world) world.mood(true); else applyLook(); }
function placeCamera(s) {
  const c = CONFIG.camera, p = s.p * Math.PI / 180, y = c.yaw * Math.PI / 180, asp = cam.aspect;
  const d = s.d;
  const T = T1.set(s.x, s.y, s.z); if (window.__cam) { window.__cam(cam, motion); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position); return; }
  cam.fov = c.fov; cam.position.set(T.x + Math.sin(y) * Math.cos(p) * d, T.y + Math.sin(p) * d, T.z + Math.cos(y) * Math.cos(p) * d); cam.lookAt(T); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position);
}
let shadowStill = null; const cell = { x: 1e9, y: 0, z: 0, key: '' }, SH = { size: 44, range: 90, reach: 15, centre: V3(), off: (() => { const f = F(3.0, -.6); return [f[0] - T0.x, f[1] - T0.z]; })() };
function setupShadow() {
  const n = Q.shadow; if (shadowRT && shadowRT.width === n) return; for (const t of [shadowRT, shadowStill]) if (t) { t.depthTexture.dispose(); t.dispose(); }
  const make = cmp => { const dt = new THREE.DepthTexture(n, n, THREE.UnsignedIntType); if (cmp) { dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = THREE.LinearFilter; } const t = new THREE.WebGLRenderTarget(n, n, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: dt }); renderer.initRenderTarget(t); return t; };
  shadowRT = make(true); shadowStill = make(false); cell.key = '';
  U.tShadow.value = shadowRT.depthTexture; U.tShadowRaw.value = shadowRT.texture; U.uShadowInfo.value.set(SH.size, SH.range, n, LOOK.sun.softness);
  shadowCam = shadowCam || new THREE.OrthographicCamera(-SH.size / 2, SH.size / 2, SH.size / 2, -SH.size / 2, 0, SH.range);
}
const casters = [], hidden = [];
function withDepthMats(which, fn) { const back = casters.map(o => o.material); hidden.forEach(o => { o.userData.v = o.visible; o.visible = false; }); casters.forEach(o => { if (o.userData.ghost && which === 'depth') o.visible = world.at === o.userData.zone; o.material = o.material.userData[which]; if (which === 'dist') { o.userData.v = o.visible; o.visible = !o.userData.noLantern && !!o.userData.near; } }); fn(); casters.forEach((o, i) => { o.material = back[i]; if (which === 'dist') o.visible = o.userData.v; else if (o.userData.ghost) o.visible = false; }); hidden.forEach(o => { o.visible = o.userData.v; }); }
// What stands still is drawn into its own shadow map only when the light's window has moved on by a few metres. Every frame starts from a copy
// of that and adds just the things that move.
function renderShadows() {
  const s = U.uSunDir.value, texel = SH.size / Q.shadow, q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(s, V3(), V3(0, 1, 0))), iq = q.clone().invert(), c = SH.centre.clone().applyQuaternion(iq), G_ = Math.round(2.5 / texel) * texel, key = Q.shadow + '|' + world.at + '|' + world.seen;
  const move = cell.key !== key || Math.abs(c.x - cell.x) > G_ || Math.abs(c.y - cell.y) > G_ || Math.abs(c.z - cell.z) > 12; if (move) { cell.x = Math.round(c.x / G_) * G_; cell.y = Math.round(c.y / G_) * G_; cell.z = c.z; cell.key = key; } c.set(cell.x, cell.y, cell.z).applyQuaternion(q);
  shadowCam.quaternion.copy(q); shadowCam.position.copy(c).addScaledVector(s, SH.range * .55); shadowCam.updateMatrixWorld(); shadowCam.updateProjectionMatrix();
  U.uShadowView.value.copy(shadowCam.matrixWorldInverse); U.uShadowMat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(shadowCam.projectionMatrix).multiply(shadowCam.matrixWorldInverse); U.uShadowInfo.value.w = LOOK.sun.softness;
  U.tShadow.value = null; U.tShadowRaw.value = null;
  const pass = (still, rt) => { const far = []; for (const o of casters) { if (!o.visible) continue; const fixed = !!o.userData.zone; let skip = fixed !== still || o.name === 'sand' || o.userData.kind === 'pebble' || o.userData.kind === 'grass' && Q.detail < 1;      // flat sand has nothing to throw a shadow on
      if (!skip && fixed) { const b = o.boundingSphere || (o.geometry && o.geometry.boundingSphere); if (b) { const v = T3.copy(b.center).sub(c), k = v.dot(s); v.addScaledVector(s, -k); skip = v.length() > SH.size * .72 + b.radius; } } if (skip) { o.visible = false; far.push(o); } }
    withDepthMats('depth', () => { renderer.setRenderTarget(rt); if (still) { renderer.setClearColor(0xffffff, 1); renderer.clear(); } renderer.render(scene, shadowCam); }); for (const o of far) o.visible = true; };
  if (move) pass(true, shadowStill);
  { const gl = renderer.getContext(), P = renderer.properties, n = Q.shadow, S_ = renderer.state; S_.bindFramebuffer(gl.READ_FRAMEBUFFER, P.get(shadowStill).__webglFramebuffer); S_.bindFramebuffer(gl.DRAW_FRAMEBUFFER, P.get(shadowRT).__webglFramebuffer); gl.disable(gl.SCISSOR_TEST); gl.blitFramebuffer(0, 0, n, n, 0, 0, n, n, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST); S_.bindFramebuffer(gl.READ_FRAMEBUFFER, null); S_.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null); }
  pass(false, shadowRT); U.tShadow.value = shadowRT.depthTexture; U.tShadowRaw.value = shadowRT.texture; U.uLanternShadow.value = 0;
}

async function boot() {
  const T = performance.now(); setBar(.02, 'نخلط الألوان'); await paint();
  applyConfig(); buildTextures(renderer); buildSky(renderer);
  setBar(.08, 'نقص الحجر'); await paint();
  world = new World(renderer); ground = world.ground; const S0 = ZONES.A(); world.begin(['F'], {}, +(params.get('rays') || (touch ? 12 : 20)));
  setBar(.24, 'نبني الوادي'); await paint(); const tb = performance.now();
  const pack = await carve(S0, { rays: +(params.get('rays') || 32), sunDir: U.uSunDir.value.toArray(), progress: t => setBar(.26 + .30 * t, 'ننور المكان') }), bakeMs = performance.now() - tb;
  setBar(.84, 'نزرع القصب'); await paint(); const Z = world.install(pack), A = { ...pack.data, gm: new THREE.Matrix4() }; A.gm.elements = [...pack.data.gm];
  nav = new Nav(ground, navSolve([pack.nav], HERO_POS)); world.grid = nav; window.__nav = nav; window.__navdef = NAV; world.farThings = [];
  // --- the gate's living light: gold through the door, the only gold beside the lantern ---
  const glowM = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uTime: U.uTime, uGate: U.uGate }, vertexShader: `varying vec3 p; void main(){ p=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`, fragmentShader: `varying vec3 p; uniform float uTime; uniform vec4 uGate; void main(){ if(uGate.w>.5&&distance(p.xz,uGate.xz)>6.5) discard; gl_FragColor=vec4(vec3(1.,.55,.17)*(18.+2.*sin(uTime*.9+p.z*.7))*mix(1.,.30,uGate.w),1.); }` }); const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(A.glow.p, 3)); gg.setIndex(new THREE.BufferAttribute(A.glow.i, 1)); const gm = new THREE.Mesh(gg, glowM); world.farThings.push(gm); gm.frustumCulled = false; gm.userData.night = true; scene.add(gm); hidden.push(gm);
  { // the drowned canyon floor: still, dark water that carries the light of the gate
    const g = new THREE.PlaneGeometry(420, 420); g.rotateX(-Math.PI / 2); const c = F(70, 0), door = V3(0, 0, 4).applyMatrix4(A.gm), m = new THREE.ShaderMaterial({ defines: ENV_DEFINES, uniforms: { ...U, uDoor: { value: door } }, toneMapped: false, vertexShader: `varying vec3 vP; void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
      fragmentShader: `varying vec3 vP; uniform vec3 uDoor;` + GLSL_COMMON + GLSL_SKY + /* glsl */`void main(){ vec3 V=normalize(uCam-vP); vec2 w=(texture(tWave,vP.xz*.013+uTime*vec2(.0015,-.002)).rg-.5)*.22+(texture(tWave,vP.xz*.037-uTime*vec2(.003,.002)).ba-.5)*.16; vec3 N=normalize(vec3(-w.x,1.,-w.y)); float f=.03+.97*pow(1.-sat(dot(N,V)),5.); vec3 R=reflect(-V,N);
        float shoal=smoothstep(.50,.66,texture(tNoise,vP.xz*.011).r); vec3 c=mix(vec3(.012,.085,.090),vec3(.045,.240,.215),shoal)*(uSkyCol*1.2+uSunCol*.13); c+=skyDome(normalize(R+vec3(0.,.02,0.)),uSunDir)*vec3(.75,1.,.85)*sat(f*2.0+.05)*.7;
        vec2 q=vP.xz+w*16.-uDoor.xz, ax=normalize(uCam.xz-uDoor.xz); float al=dot(q,ax),cr=dot(q,vec2(-ax.y,ax.x)); float s=exp(-cr*cr*.045)*smoothstep(-1.,1.5,al)*exp(-al*.055); s*=.35+1.1*smoothstep(.35,.7,texture(tNoise,vP.xz*vec2(.06)+w*2.+uTime*.004).g); c+=vec3(1.,.50,.16)*s*1.5;
        gl_FragColor=vec4(c,1.); }` }); const o = new THREE.Mesh(g, m); o.position.set(c[0], A.floorY, c[1]); scene.add(o); world.farThings.push(o); }
  const birds = makeBirds(V3(F(46, 2)[0], -13, F(46, 2)[1])); scene.add(birds); hidden.push(birds); world.farThings.push(birds);

  world.gateM = A.gm; const cook = sound.cook(); for (let on = true; on;) { await Promise.race([world.done.then(() => { on = false; }), new Promise(r => setTimeout(r, 120))]); for (let n = 0; n < 6 && !cook.next().done; n++); setBar(.56 + .26 * (world.prog.F || 0), 'نرفع الطريق من البحر'); } while (world.settle()); world.gridDone = true; for (const _ of cook); await paint();
  // --- hero ---
  hero = buildHero(); scene.add(hero.root); fx.add(hero.glass); U.uHero.value.copy(HERO_POS); hero.setBake(ground.probe(HERO_POS.x, HERO_POS.y + .55, HERO_POS.z, 32));
  motion = new Motion(hero, nav, HERO_POS, 1.30); { const d = V3(0, 3.9, 1.6).applyMatrix4(A.gm); motion.poi = [{ x: d.x, y: d.y, z: d.z, r: 500, k: .10 }, { x: -5.02, y: 2.5, z: 3.05, r: 4.5, k: 1 }, { x: -1.05, y: 2.7, z: -6.55, r: 2.6, k: 1 }, { x: 7.5, y: 1.0, z: -3.0, r: 3.6, k: 1 }, { x: 3.9, y: 2.0, z: -6.1, r: 2.4, k: .8 }, { x: -3.9, y: 2.7, z: -9.2, r: 2.2, k: .9 }, { x: 2.0, y: 5.4, z: -8.7, r: 3.0, k: .7 }]; }
  fight = new Fight(motion); lamp = new Lamp(); D = new Director(motion, nav, lamp); fight.D = D; fx.add(D.arcs.o); glint = makeGlint(); fx.add(glint);
  traces = new Traces(renderer); traces.bits.nav = nav; fx.add(traces.bits.o); life = new Life(nav, ground); for (const f of life.all) scene.add(f.mesh); rig = new Rig(motion); rig.D = D; D.rig = rig; if (matchMedia('(prefers-reduced-motion:reduce)').matches) CONFIG.feel.shake = 0; input = new Input(canvas, () => sound.start()); hint = new Hint(); hint2 = new FightHint(); sound.vol = CONFIG.sound.volume;
  fx.add(makeFlame(), halo = makeHalo(heroLight, 2.0, lamp.halo, .20), dust = makeDust(900), world.lampO); nav.onuse = () => { D.map(nav); for (const id in MACHINES) if (world.z[id] && !wake[id] && world.reached(id)) { wake[id] = true; wake(id); } };
  { const g = A.gate, m = A.gm, at = (x, y, z) => V3(x, y, z).applyMatrix4(m); const h = makeHalo(at(0, 3.9, 1.6), 12, V3(1, .50, .17), .60), w = makeWaterfall(at(-40, 33, 11), 3.0, 28, g.rotY, .2); h.userData.night = true; fx.add(h, w); world.farThings.push(h, w); const beam = world.beam = makeBeam(at(0, 1, 3)); fx.add(beam); world.farThings.push(beam); }
  sling = new Sling(motion, nav); rig.over = (g, asp, nar) => sling.camera(g, asp, nar);
  // interior light of the drowned temple front stays dark on purpose: nothing glows without a reason
  scene.traverse(o => { if (casters.includes(o) || hidden.includes(o)) return; if (o.userData.cast) casters.push(o); else if (o.isMesh) hidden.push(o); });

  setBar(.92, 'نشعل الفانوس'); await paint();
  pipe = new Pipeline(renderer); useQ(); setupShadow(); resize(); addEventListener('resize', resize);
  for (let i = 0; i < 160; i++) { time += 1 / 60; tick(1 / 60, true); }
  world.see(true); chunks.forEach(m => { m.material = m.userData.holed; }); frame(1); await paint(); frame(1); motion.idle = 0;
  // (both versions of every material are compiled before the curtain opens)
  if (autoQ && !params.has('still')) audition();
  setBar(1, ' '); await paint();
  for (const k in sling.dyn) { const a = ROAD[k]; sling.dyn[k].shine(ground.probe(a.x, 2.2, a.z, 32)); } sling.whale.shine(ground.probe(sling.whale.p.x, 3.4, sling.whale.p.z, 32)); document.getElementById('load').classList.add('done'); buildDebug();
  window.__info = { bakeMs: Math.round(bakeMs), loadMs: Math.round(performance.now() - T), ...pack.stat };
  window.__w = world; window.__visit = visit; window.__zoneAt = ZONE_AT; window.__count = () => { const n = {}; renderer.info.reset(); const own = renderer.render, R0 = own.bind(renderer); let last = 0; renderer.render = (a, b) => { R0(a, b); const c = renderer.info.render.calls, k = b.isOrthographicCamera && a === scene ? 'shadow' : a === scene ? 'main' : a === fx ? 'fx' : 'screen'; n[k] = (n[k] || 0) + c - last; last = c; }; frame(1); renderer.render = own; return n; };
  window.__sim = (n, x = 0, z = 0) => { paused = true; for (let i = 0; i < n; i++) { window.__input = { x, y: z }; time += 1 / 60; tick(1 / 60); } }; window.__m = motion; window.__foes = l => { for (const e of D.foes) scene.remove(e.mesh); D.foes.length = 0; for (const [k, x, z, yaw, sd] of l) addFoe(new (k === 'sweeper' ? Sweeper : Sentinel)(D, { x, z, yaw }, sd)); }; document.getElementById('again').addEventListener('click', () => { document.getElementById('end').classList.remove('on'); sling.reset(); }); window.__g = { sling, cam, scene, rig, traces, sound, hero, input, life, fight, D, lamp };
  window.__shot = (t, n = 10) => { paused = true; if (t !== undefined) { while (time < t) { time += 1 / 60; tick(1 / 60); } } for (let i = 0; i < n - 1; i++) frame(1); renderer.info.reset(); frame(1); return { calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; };
  window.__gl = { renderer, pipe, U }; window.__cfg = (fn) => { fn(CONFIG); applyConfig(); }; window.__LOOK = () => LOOK; window.__C = CONFIG;
  window.__zones = async () => { if (!world.done) return {}; await world.done; while (world.settle()); await new Promise(r => { const f = () => world.gridN >= Object.values(world.z).filter(z => z.pack.nav && z.id !== 'E').length && (!world.z.E || world.gridE) ? r() : setTimeout(f, 50); f(); }); return Object.fromEntries(Object.values(world.z).map(z => [z.id, { ...z.pack.stat, up: Math.round(z.ms) }])); };
  if (!params.has('still')) requestAnimationFrame(loop); window.__ready = true;
}

// --- one simulation step: always 1/60 s ---
let probeN = 0;
function tick(dt, warm = false) {
  const m = motion, frozen = D.stop > 0; for (const k of input.presses()) if (!warm) sling.press(input.origin === undefined || !k.t ? time : clamp(input.origin + k.t / 1000, time - .12, time + .12)); D.ev.length = 0; lamp.step(dt);
  if (frozen) { D.stop--; m.begin(); m.ev.length = 0; hero.cape.hold(); D.step(dt, true); if (fight.buf) fight.buf.t = Math.max(0, fight.buf.t - dt * .5); life.step(dt, m); }      // both stand still for a few hundredths of a second while the sparks fly on
  else { m.begin(); const inp = input.read(); if (!warm) sling.step(dt, inp); m.step(dt, inp); hero.cape.floor = m.air && !m.air.stand ? m.y - 3 : m.y; hero.cape.step(dt, m.chestM, time, m.caps); if (fight.strike || (fight.act === 'swing' && fight.t < FT.swing[fight.n][0] + FT.swing[fight.n][1] + .03 && fight.t > FT.swing[fight.n][0])) D.arcs.push(fight, m.edge[0], m.edge[1], ARC); D.step(dt, false); life.step(dt, m); }
  world.step(dt, m, fight); if (!warm) { traces.step(dt, m); traces.fight(dt, D); sound.life(life, m); sound.world(world, m); places(dt, m); if (!frozen) sound.events(m, m.p.x - m.p.z > 0 ? .12 : -.08); sound.fight(D, m); revive(dt); } warm ? rig.snap(cam.aspect) : rig.step(dt, cam.aspect);
  if (probeN % 10 === 3 && sling) { const W = sling.whale; if (W.o.visible) W.shine(ground.probe(W.p.x, Math.max(W.p.y, 0) + 3.2, W.p.z, 24)); const L = Object.keys(sling.dyn), g = sling.dyn[L[(probeN / 10 | 0) % L.length]]; if (g.visible) g.shine(ground.probe(g.position.x, 2.2, g.position.z, 24)); }
  if (++probeN % 6 === 0) { hero.setBake(ground.probe(m.p.x, m.y + .55, m.p.z, 24), .3); if (D.foes.length) { const e = D.foes[(probeN / 6) % D.foes.length]; if (e) e.bake(ground.probe(e.p.x, e.y + .6, e.p.z, 24), e.baked ? .4 : 1), e.baked = true; } const h = m.p; for (const c of chunks) { const g = c.geometry.boundingSphere; c.userData.near = c.name === 'cut' && c.visible && Math.hypot(g.center.x - h.x, g.center.y - m.y, g.center.z - h.z) < g.radius + 4; } }
}
// --- the flame goes out, the world goes dark, and it is lit again on the stair ---
function revive(dt) {
  if (!D.down) return; const t = fight.deadT; if (t > 1.7 && !revive.on) { revive.on = true; document.getElementById('dark').classList.add('on'); } if (t > 2.6) { revive.on = false; D.down = false; D.embers.length = 0; lamp.hp = lamp.max; lamp.l.x = 0; lamp.l.v = 0; lamp.out = 1; lamp.flick = 0; fight.reset(); { const h = world.home, E = world.at === 'E' && world.z.E.data.enter; if (E) motion.place(E.x, E.z, E.yaw, hero.cape); else if (h) motion.place(h.x, h.z, h.yaw, hero.cape); else motion.place(HERO_POS.x, HERO_POS.z, 1.30, hero.cape); } motion.s.pitch.x = .5; for (const e of D.foes) e.reset(); rig.snap(cam.aspect); setTimeout(() => document.getElementById('dark').classList.remove('on'), 120); }
}
// --- what the zones ask for: birds and light at a beacon, drips in the dark, the way down to the gate ---
let dripT = 1, passT = -1, passTo = null; const falling = [];
function places(dt, m) {
  U.uGate.value.set(GATE_AT.x, 0, GATE_AT.z, world.at === 'E' ? 1 : 0); for (const e of world.ev) { if (e.type === 'kindle') { life.lift(); lamp.hp = lamp.max; lamp.warm = 1; rig.kick(0, 0, 0, .7); } }
  const Z = world.z[world.at], dr = Z && Z.data.drips; if (dr && (dripT -= dt) < 0) { dripT = .5 + 1.5 * traces.R(); const q = dr[traces.R.int(0, dr.length - 1)]; if (Math.hypot(q[0] - m.p.x, q[1] - m.p.z) < 11) { const y = U.uWaterY.value; traces.bits.add(0, q[0], y + 4.4, q[1], 0, 0, 0, .026, 1.4, .9); falling.push({ t: 1.01, x: q[0], z: q[1] }); } }
  for (let i = falling.length; i--;) { const f = falling[i]; if ((f.t -= dt) < 0) { falling.splice(i, 1); traces.rip.add(f.x, f.z, .07, -.030); for (let k = 0; k < 3; k++) traces.bits.add(0, f.x, U.uWaterY.value + .02, f.z, (traces.R() - .5) * .5, .7 + .5 * traces.R(), (traces.R() - .5) * .5, .013, .4, .8); sound.play('drop', .32 / (1 + .25 * Math.hypot(f.x - m.p.x, f.z - m.p.z)), .8 + .5 * traces.R(), clamp(((f.x - m.p.x) - (f.z - m.p.z)) * .1, -.6, .6)); } }
  if (world.go && passT < 0) { passT = 0; passTo = world.go; document.getElementById('dark').classList.add('on'); }
  if (passT >= 0) { passT += dt; if (passTo && passT > .7) { visit(passTo); passTo = null; } if (passT > 1.0 && !passTo) { document.getElementById('dark').classList.remove('on'); passT = -1; } }
}
// put the courier somewhere, with the floor map, the light and the camera that belong there
function visit(q) { const e = q.id === 'E'; nav.use(e ? world.gridE : world.grid); motion.place(q.x, q.z, q.yaw || 0, hero.cape); motion.travel = Math.max(motion.travel, 2); rig.moved = 1; world.enter(q.id || world.zoneOf(motion), true); traces.clear(); rig.snap(cam.aspect); hero.setBake(ground.probe(motion.p.x, motion.y + .55, motion.p.z, 24)); }
// a place that is still being carved: the ring from the first screen comes back, small, until its floor is there
const waitE = document.getElementById('wait'), waitR = waitE.querySelector('.prog'); let waitOn = false;
function waiting(m) { let id = null; if (!world.gridDone) { if (m.y > 3.9 && m.p.z < -11 && (world.gridN || 1) < 2) id = 'B'; else if (m.p.x > 24.5 && m.p.z < -14 && m.p.z > -19 && !world.reached('C')) id = 'C'; else if (m.p.x > 41 && m.p.z < -12.4 && world.at === 'C' && !world.reached('D')) id = 'D'; else if (world.at === 'D' && world.lit.D && m.p.z < -38 && !world.gridE) id = 'E'; } const on = !!id; if (on !== waitOn) { waitOn = on; waitE.className = on ? 'on' : ''; } if (on) waitR.style.strokeDashoffset = 100 * (1 - (world.prog && world.prog[id] || 0)); }
const ARC = V3(1.0, .52, .17);
// --- one picture: anywhere between two steps ---
function frame(k = 1) {
  const m = motion, t = U.uTime.value = time - (1 - k) / 60; m.show(k); hero.cape.show(k); life.show(k); for (const e of D.foes) e.show(k, frameDt); D.arcs.show(k); lamp.show(t); hero.glass.matrix.copy(m.headM); hero.glass.matrixWorld.copy(m.headM); heroLight.setFromMatrixPosition(m.headM); U.uHero.value.set(lerp(m.prev.p[0], m.cur.p[0], k), m.y, lerp(m.prev.p[2], m.cur.p[2], k)); hero.wetLine.set(m.y + m.wetTop, m.wet); if (window.__ready) sling.show(k);
  // organic flicker: three layers of smooth noise, never a jump. Running makes the flame lean back and gutter; warming hands makes it swell
  const n = (f, o) => noise3(t * f, o, 0), sp = m.sp / CONFIG.move.run, warm = m.warming, fl = (1 + .06 * n(1.3, 1) + (.05 + .03 * sp) * n(4.1, 2) + (.03 + .04 * sp) * n(9.7, 3)) * (1 + .13 * warm); FLAME.uLife.value = lamp.life; FLAME.uFlick.value = Math.min(1.12, fl) * (1 - lamp.out); FLAME.uPos.value.copy(heroLight).add(T2.set(0, .012, 0)); FLAME.uLean.value = m.s.lean.x + (.16 * n(.9, 5) - .12) * (1 - .6 * sp); FLAME.uSize.value.set(.275 * (1 + .06 * warm), .310 * (1 + .05 * n(2.3, 7) + .10 * warm - m.s.leanD.x - .10 * Math.abs(m.s.lean.x))).multiplyScalar(Math.max(.02, lamp.size));
  U.uLPos.value[0].set(heroLight.x, heroLight.y, heroLight.z, Math.max(.3, lamp.r)); U.uLCol.value[0].copy(lamp.col).multiplyScalar(LOOK.lantern.intensity * fl * lamp.k); D.lights(k); glint.aim(D);
  world.show(k); dust.centre.set(m.p.x - 1, Math.max(-60, Math.floor(m.y / 4) * 4), m.p.z - 5);
  const s = rig.show(k); placeCamera(s); const V = T2; cam.getWorldDirection(V); WATER_U.uGlintDir.value.set(V.x * .62 - .42, .70, V.z * .62 + .42).normalize();
  // whatever stands between the lens and the courier opens in a soft round hole
  { const h = holeAt; let x = 0, z = 0, far = 0, n = 0; for (const e of D.foes) if (e.awake && e.dist < 4) { const w = 1 - sstep(2.6, 4, e.dist); x += (e.p.x - m.p.x) * w * .5; z += (e.p.z - m.p.z) * w * .5; far = Math.max(far, e.dist * w); n++; } const s = 1 - Math.exp(-frameDt * 5); h.x += ((n ? x / n : 0) - h.x) * s; h.z += ((n ? z / n : 0) - h.z) * s; h.k += (1 + far * .42 - h.k) * s; T1.set(U.uHero.value.x + h.x, m.y + .60, U.uHero.value.z + h.z); U.uHoleK.value = h.k; }
  halo.material.uniforms.uK.value = .20 * (1 - .62 * D.heat); U.uHole.value.set(T1.x, T1.y, T1.z, 1); U.uHoleDir.value.copy(cam.position).sub(T1).normalize(); const hd = U.uHoleDir.value;
  if (!holdMats) for (const c of chunks) { const g = c.geometry.boundingSphere, x = g.center.x - T1.x, y = g.center.y - T1.y, z = g.center.z - T1.z, a = x * hd.x + y * hd.y + z * hd.z; c.material = a > -g.radius && Math.hypot(x - hd.x * a, y - hd.y * a, z - hd.z * a) < g.radius + 1.6 * holeAt.k ? c.userData.holed : c.userData.solid; }
  SH.centre.set(s.x + SH.off[0], Math.max(0, m.y > -30 ? m.y - 2 : 0) + (m.y < -30 ? m.y : 0), s.z + SH.off[1]); renderShadows();
  { const B = pipe.bodies, h = B[0] || (B[0] = { p: V3(), r: .66, h: 1.45 }); h.p.copy(U.uHero.value); h.r = fight.act === 'swing' ? .95 : .66; let i = 1; for (const e of D.foes) { if (i > 3) break; const q = e.tb || (e.tb = { p: V3(), r: 1.15, h: e.kind === 'sweeper' ? 1.75 : 2.6 }); q.p.set(lerp(e.prev.p[0], e.cur.p[0], k), e.y, lerp(e.prev.p[2], e.cur.p[2], k)); q.r = e.kind === 'sweeper' ? (e.attacking || e.st === 'recover' ? 1.75 : 1.0) : .9; B[i++] = q; } B.length = i; pipe.busy = m.air || fight.act === 'swing' || fight.act === 'roll' || D.foes.some(e => e.st === 'attack') ? 1 : 0; }
  pipe.render(scene, fx, cam, cam.position.distanceTo(T1));
}
let frameDt = 1 / 60; const holeAt = { x: 0, z: 0, k: 1 }; let holdMats = false; 
document.addEventListener('visibilitychange', () => { if (sound.ctx) document.hidden ? sound.ctx.suspend() : sound.ctx.resume(); });
let lastT = 0, acc = 0, fpsT = 0, fpsN = 0, fps = 0, autoQ = !params.has('q');
function loop(t) {
  requestAnimationFrame(loop); if (world.arrived) world.settle(); if (paused) { lastT = t; return; } const raw = lastT ? (t - lastT) / 1000 : 0, dt = Math.min(.25, raw); lastT = t; acc += dt; input.origin = time + acc - t / 1000; let k = 0; while (acc >= 1 / 60 && k++ < 16) { time += 1 / 60; tick(1 / 60); acc -= 1 / 60; } if (k > 16) acc = 0;
  renderer.info.reset(); frameDt = raw; frame(clamp(acc * 60));  hint.update(raw, input, motion, cam, innerWidth, innerHeight); sound.ambience(sstep(2.2, .1, motion.y), raw, world.at); waiting(motion); if (document.hidden) fpsT = fpsN = 0; else { fpsT += raw; fpsN++; } if (fpsT > .75) { fps = fpsN / fpsT; fpsT = fpsN = 0; const e = document.getElementById('fps'); if (e) e.textContent = `${fps.toFixed(0)} fps, ${renderer.info.render.calls} draws, ${(renderer.info.render.triangles / 1e6).toFixed(2)}M tris`;
  }
  if (autoQ && !document.hidden) watch(raw);
}
const LADDER = Object.keys(CONFIG.quality), level = () => LADDER.indexOf(quality), useQ = () => U.uQ.value.set(Q.taps, Q.steps, Q.detail, Q.steps > 20 ? 1 : Q.steps > 13 ? 1.5 : Q.steps > 9 ? 2 : 2.7);
function setQuality(q) { quality = q; Q = CONFIG.quality[q]; useQ(); setupShadow(); resize(); wN = wT = 0; rest = .5; document.querySelectorAll('#dbg [data-q]').forEach(b => b.setAttribute('aria-pressed', b.dataset.q === q)); }
// The picture steps down as soon as it costs the player's timing, at any point of the road, and stays down.
// Unless two steps in a row change nothing: then something else holds the frame rate (a battery saver, a slow screen) and the picture goes back.
let wN = 0, wT = 0, bad = 0, rest = 1, was = 0, tried = [];
function watch(raw) {
  const jolt = raw > .25 && was < .1; was = raw; if (jolt || raw > 1.5) return; if (rest > 0) { rest -= raw; return; } wN++; wT += raw; if (wT < .4 || wN < (wT > .9 ? 2 : 5)) return; const ms = wT / wN * 1000; wN = wT = 0; if (ms < 20.5) { bad = 0; tried.length = 0; return; } if (++bad < 2 && ms < 32) return; bad = 0;
  tried.push([quality, ms]); if (tried.length > 2 && ms > tried[tried.length - 3][1] * .9) { autoQ = false; setQuality(tried[tried.length - 3][0]); return; }
  const L = level(), n = Math.min(LADDER.length - 1, L + (ms > 48 ? 2 : 1)); if (n !== L) setQuality(LADDER[n]); }
window.__watch = (l, from) => { setQuality(from); autoQ = true; bad = 0; tried.length = 0; const seen = [from]; for (let i = 0; i < l.length; i++) { if (autoQ) watch(l[i](quality) / 1000); if (seen[seen.length - 1] !== quality) seen.push(quality); } return seen; };
// Behind the curtain: draw the opening picture, wait for the graphics chip to really finish it, and choose where on the ladder to begin.
function audition() { const gl = renderer.getContext(), px = new Uint8Array(4), cost = () => { let best = 1e9; for (let i = 0; i < 4; i++) { const t = performance.now(); cell.key = i ? cell.key : ''; frame(1); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const d = performance.now() - t; if (i) best = Math.min(best, d); if (i && d > 90) break; } return best; };
  const log = []; for (;;) { const ms = cost(), L = level(); log.push([quality, +ms.toFixed(1)]); if (ms < 11 || L === LADDER.length - 1) { if (L === 1 && ms < 4.5 && log.length === 1 && !touch) setQuality('high'); break; } setQuality(LADDER[Math.min(LADDER.length - 1, L + (ms > 45 ? 2 : 1))]); } window.__audition = log; }
function resize() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, Q.cap, Math.sqrt(Q.px / Math.max(1, w * h))); renderer.setPixelRatio(1); const W = Math.max(2, Math.round(w * d)), H = Math.max(2, Math.round(h * d)); renderer.setSize(W, H, false); cam.aspect = w / h; pipe.resize(W, H, Q); traces.bits.m.uniforms.uPx.value = H / (2 * Math.tan(CONFIG.camera.fov * Math.PI / 360)); }
// if the graphics chip gives the page up, come back once with the lightest picture instead of standing frozen
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); paused = true; if (!/least/.test(location.search)) { const u = new URL(location.href); u.searchParams.set('q', 'least'); setTimeout(() => location.replace(u), 300); } });

const actsE = document.getElementById('acts'); let actsS = ''; function acts() { const s = input.device === 'touch' && motion.travel > 1.2 && !D.down ? (D.heat > .15 || D.near(3) ? 'on hot' : 'on') : ''; if (s !== actsS) actsE.className = actsS = s; }
const ZPLACES = { A: [-.85, -1.58, 1.3], B: [11.4, -17.9, 2.4], C: [29.6, -13.2, 1.3], D: [44.1, -16.0, 3.14], E: null };
const PLACES = { Stair: [-.85, -1.58, 1.3], Arch: [1.6, -7.4, 3.6], Beach: [9.6, -1.4, -.6], Water: [.8, 1.1, .8], Garden: [16.4, -8.4, -1.2] };
// the machines of each zone stand where they were left. A has none: the first ones wait on the terrace
const MACHINES = { B: [['sweeper', 16.4, -20.6, .9, 11], ['sentinel', 20.9, -29.9, .5, 23], ['sweeper', 24.0, -23.2, -1.2, 41]], C: [['sentinel', 44.9, -5.6, -1.2, 53], ['sweeper', 36.0, 5.4, 2.2, 61]], D: [['sentinel', 42.6, -28.4, .3, 71], ['sweeper', 46.9, -31.6, .2, 73]] };
function wake(id) { for (const [k, x, z, yaw, sd] of MACHINES[id] || []) { const e = new (k === 'sweeper' ? Sweeper : Sentinel)(D, { x, z, yaw }, sd); e.zone = id; addFoe(e); } }
function addFoe(e) { D.add(e); scene.add(e.mesh); casters.push(e.mesh); e.bake(ground.probe(e.p.x, e.y + .6, e.p.z, 24), 1); }
function buildDebug() {
  const d = document.getElementById('dbg'), C = CONFIG; let h = `<div id="fps">measuring</div><h2>Quality</h2><div class="row">${LADDER.map(q => `<button data-q="${q}" aria-pressed="${q === quality}">${q[0].toUpperCase() + q.slice(1)}</button>`).join('')}</div><h2>Zones</h2><div class="row">${[['A', 'Drowned Stair'], ['B', 'Terrace'], ['C', 'Well'], ['D', 'Hall'], ['E', 'Great Gate']].map(([q, n]) => `<button data-zone="${q}">${n}</button>`).join('')}</div><h2>Beacons</h2><div class="row">${['B', 'C', 'D'].map((q, i) => `<button data-beacon="${q}" aria-pressed="false">${['Terrace', 'Well', 'Hall'][i]}</button>`).join('')}</div><h2>Places on the stair</h2><div class="row">${Object.keys(PLACES).map(q => `<button data-go="${q}">${q}</button>`).join('')}</div><h2>Combat</h2><div class="row"><button data-shake aria-pressed="${CONFIG.feel.shake > 0}">Camera shake</button><button data-foe="again">Rebuild machines</button><button data-foe="heal">Full light</button><button data-foe="three">Add a sweeper</button></div><h2>Tone mapping</h2><div class="row">${[['aces', 'ACES'], ['agx', 'AgX'], ['neutral', 'Neutral']].map(([q, n]) => `<button data-tm="${q}" aria-pressed="${q === C.grade.tonemap}">${n}</button>`).join('')}</div>`;
  const G_ = [['Sound', [['sound', 'volume', 0, 1]]], ['Movement', [['move', 'run', 1.5, 5], ['move', 'accel', 4, 30], ['move', 'brake', 4, 34]]], ['Sun', [['sun', 'intensity', 0, 8], ['sun', 'elevation', 12, 60], ['sun', 'azimuth', 0, 180], ['sun', 'softness', .004, .08], ['sun', 'cloud', 0, .5]]], ['Ambient', [['ambient', 'skyI', 0, 1.5], ['ambient', 'groundI', 0, 1], ['ambient', 'env', 0, 1], ['ambient', 'bounce', 0, 3], ['ambient', 'aoPower', .5, 3]]], ['Air', [['fog', 'density', 0, .04], ['fog', 'height', 6, 60], ['fog', 'mist', 0, .3], ['shafts', 'strength', 0, 6]]], ['Image', [['grade', 'exposure', .3, 2.5], ['bloom', 'strength', 0, .6], ['bloom', 'threshold', .6, 4], ['grade', 'contrast', 0, 1], ['grade', 'saturation', .5, 1.6], ['grade', 'liftI', 0, .2], ['grade', 'gainI', 0, 1], ['ao', 'strength', 0, 1.5], ['dof', 'amount', 0, 1]]], ['Water and flame', [['water', 'waves', 0, 3], ['water', 'clarity', .2, 1.6], ['water', 'foam', 0, 1.5], ['water', 'glint', 0, 3], ['lantern', 'intensity', 0, 20], ['lantern', 'radius', 2, 9], ['wind', 'strength', 0, 2]]]];
  for (const [n, l] of G_) h += `<h2>${n}</h2>` + l.map(([a, b, lo, hi]) => `<label>${b.replace(/I$/, '').replace(/([A-Z])/g, ' $1').toLowerCase()}<input type="range" id="r-${a}-${b}" min="${lo}" max="${hi}" step="${(hi - lo) / 200}" value="${C[a][b]}"><output>${+C[a][b].toFixed(3)}</output></label>`).join('');
  // a slider belongs to the place the courier stands in: it edits the value that is really in use there
  const holder = (a, b) => { const z = C.zones[world.at] || {}, l = world.isLit(world.at) && z.lit; return l && l[a] && b in l[a] ? l[a] : z[a] && b in z[a] ? z[a] : C[a]; }, sync = () => d.querySelectorAll('input[id^="r-"]').forEach(i => { const [, a, b] = i.id.split('-'), v = holder(a, b)[b]; if (document.activeElement === i) return; i.value = v; i.nextElementSibling.textContent = +(+v).toFixed(3); }); setInterval(() => { if (d.classList.contains('on')) sync(); }, 600);
  d.innerHTML = h; d.addEventListener('input', e => { const [, a, b] = e.target.id.split('-'); holder(a, b)[b] = +e.target.value; e.target.nextElementSibling.textContent = +(+e.target.value).toFixed(3); applyConfig(); sound.setVol(C.sound.volume); });
  d.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.q) { autoQ = false; setQuality(b.dataset.q); } if (b.dataset.zone) { const q = b.dataset.zone, Z = world.z[q], E = Z && Z.data.enter; if (Z && (q === 'A' || world.reached(q))) visit(q === 'E' ? { id: 'E', ...E } : { id: q, x: ZPLACES[q][0], z: ZPLACES[q][1], yaw: ZPLACES[q][2] }); } if (b.dataset.beacon) { const q = b.dataset.beacon; if (world.z[q]) { world.force(q, !world.lit[q]); b.setAttribute('aria-pressed', world.lit[q]); } } if (b.dataset.go) { if (world.at !== 'A') visit({ id: 'A', x: 0, z: -3, yaw: 0 }); motion.place(...PLACES[b.dataset.go], hero.cape); motion.travel = 9; } if ('shake' in b.dataset) { C.feel.shake = C.feel.shake ? 0 : 1; b.setAttribute('aria-pressed', C.feel.shake > 0); } if (b.dataset.foe === 'again') for (const e of D.foes) e.reset(); if (b.dataset.foe === 'heal') { lamp.hp = lamp.max; lamp.warm = 1; } if (b.dataset.foe === 'three' && D.foes.length < 12) { addFoe(new Sweeper(D, { x: motion.p.x + 2.4, z: motion.p.z - 1.6, yaw: 1.4 }, 41)); b.disabled = true; } if (b.dataset.tm) { C.grade.tonemap = b.dataset.tm; applyConfig(); d.querySelectorAll('[data-tm]').forEach(x => x.setAttribute('aria-pressed', x === b)); } });
  addEventListener('keydown', e => { if (e.key === 'F1') { e.preventDefault(); d.classList.toggle('on'); } });
  let taps = []; canvas.addEventListener('pointerup', e => { if (e.pointerType !== 'touch' || input.moved) return; const n = performance.now(); taps = [...taps.filter(t => n - t < 700), n]; if (taps.length > 2) { taps = []; d.classList.toggle('on'); } });   // no F1 key on a phone: triple tap
}
boot().catch(e => { console.error(e); document.getElementById('loadmsg').textContent = 'This scene needs WebGL 2 with floating-point render targets. ' + e.message; });
</script>
</body>
</html>
