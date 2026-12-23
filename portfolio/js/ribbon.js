// Project galleries: rows of cards on the inside of a cylinder. Scrolling is native (the DOM row holds
// empty slots); this only draws what the scroll positions say.
import { THREE } from './stage.js';
export class Ribbons {
  constructor() { this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 1, 10, 6000); this.rows = []; this.u = { uC: { value: new THREE.Vector2() }, uR: { value: 500 } }; this.load = new THREE.TextureLoader(); }
  clear() { for (const r of this.rows) for (const c of r.cards) { this.scene.remove(c.m); c.m.geometry.dispose(); c.m.material.dispose(); } this.rows = []; }
  row(el, slots) {
    const cards = slots.map(s => { const c = { on: 0, a: 0 }; const t = this.load.load(s.dataset.src, () => c.on = 1); t.anisotropy = 8; t.generateMipmaps = true; const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 28, 1), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...this.u, uT: { value: t }, uS: { value: new THREE.Vector2() }, uP: { value: new THREE.Vector2() }, uA: { value: 1 }, uH: { value: 0 } },
      vertexShader: `uniform vec2 uS,uP,uC; uniform float uR; varying vec2 vUv; varying float vX; void main(){ vUv=uv; float x=position.x*uS.x+uP.x-uC.x, a=x/uR; a=clamp(a,-1.45,1.45); vX=a; gl_Position=projectionMatrix*viewMatrix*vec4(uC.x+uR*sin(a), position.y*uS.y+uP.y, uR*(1.-cos(a)), 1.); }`,
      fragmentShader: `uniform sampler2D uT; uniform vec2 uS; uniform float uA,uH; varying vec2 vUv; varying float vX; void main(){ vec2 p=(vUv-.5)*uS, b=uS*.5-7.*vec2(1.); float r=length(max(abs(p)-b,0.))-7.; float a=1.-smoothstep(-.8,.6,r); vec3 c=texture2D(uT,vUv).rgb; c=mix(c,vec3(1.),.10*smoothstep(.55,1.2,abs(vX))); gl_FragColor=vec4(c,1.)*a*uA; }` })); m.frustumCulled = false; this.scene.add(m); c.m = m; c.s = s; return c; });
    this.rows.push({ el, cards, dx: 0 });
  }
  // col = visible column rect, H = card height; both css px relative to the card
  draw(r, col, W, H, dpr, clip) {
    if (!this.rows.length || col.w < 4) return; const D = H * 1.9; this.cam.fov = 2 * Math.atan(H / 2 / D) * 180 / Math.PI; this.cam.aspect = W / H; this.cam.position.set(col.x + col.w * .5 - W / 2, 0, D); this.cam.setViewOffset(W, H, -(col.x + col.w * .5 - W / 2) * -1 * -1, 0, W, H); this.cam.updateProjectionMatrix(); this.u.uC.value.set(col.x + col.w * .36 - W / 2, 0); this.u.uR.value = col.w * .74;
    for (const q of this.rows) { const b = q.el.getBoundingClientRect(), y = b.top - clip.top + b.height / 2, on = y > -b.height && y < H + b.height; for (const c of q.cards) { c.m.visible = on; if (!on) continue; c.a += (c.on - c.a) * .16; c.m.material.uniforms.uA.value = c.a; const s = c.s, x = b.left - clip.left + s.offsetLeft - q.el.scrollLeft + q.dx; c.m.material.uniforms.uS.value.set(s.offsetWidth, s.offsetHeight); c.m.material.uniforms.uP.value.set(x + s.offsetWidth / 2 - W / 2, H / 2 - y); c.m.visible = x < col.x + col.w * 2 && x > -col.w; } }
    r.setScissorTest(true); r.setScissor(col.x, 0, col.w, H); r.render(this.scene, this.cam); r.setScissorTest(false);
  }
}
