import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import type { Duel } from '../combat/duel';
import type { Fighter, PlateSlot } from '../combat/types';
import { Aura } from '../fx/aura';
import { Effects, Trail } from '../fx/effects';
import { Flares } from '../fx/flares';
import { Actor, PLATE, engage, type ActorInfo } from '../render/actor';
import { SUN } from '../render/arena';
import type { DuelCamera } from '../render/camera';
import type { ClipMarks } from '../render/cues';
import { ProjectedArena, type ArenaData, type Uniforms } from './arena';
import { depthMaterial, fighterMaterial, hairMaterial, shadeMaterial, speedMaterial, type FighterTextures } from './fighter';
import { SunMap } from './light';
import { LookPost, type LookSettings, type Quality } from './post';
import { NOISE, RANGE, SHADOW } from './shaders';

export type LookView = 'duel' | 'close' | 'full';
const HIGH: Quality = { fogSteps: 24, samples: 4, aoTaps: 12, blurTaps: 14, dofTaps: 28 };
const LOW: Quality = { fogSteps: 12, samples: 0, aoTaps: 6, blurTaps: 6, dofTaps: 10 };
const SUN_COLOR = new THREE.Color(1.0, 0.60, 0.36), STAND = new THREE.Vector3(0, 0, -0.5);
/** Heading of the player in the clash: we look over his shoulder at the other man. */
const STAGED = THREE.MathUtils.degToRad(189);
/**
 * The arena can only be seen from one place, so instead of bringing the camera round behind the player, the pair is turned about the middle
 * of the ground: he stands near, back to us, and the enemy faces us beyond him.
 */
const TURN = THREE.MathUtils.degToRad(19), TC = Math.cos(TURN), TS = Math.sin(TURN);
const CAMERA = new THREE.Vector3(3.2, 1.32, 3.85);

/** The fire behind the player's visor, and the cold sea light inside the Netwarden. */
const EMBER = { player: new THREE.Vector3(1.0, 0.36, 0.075), enemy: new THREE.Vector3(0.20, 0.78, 0.60) };

/** One man standing in his guard, for the look test. */
function posing(id: Fighter['id'], x: number, z: number): Fighter {
  return { id, pos: { x, z }, state: 'idle', t: 0, dur: Infinity, why: 'swing', health: 100, maxHealth: 100, poise: 100, struck: Infinity, swing: null, dir: { x: 0, y: 0 }, from: { x, z }, to: { x, z } };
}

/** The Ribs: one projected arena, two skinned fighters, sun, fog and the whole post chain. The duel and the look test both draw through it. */
export class Look {
  readonly settings: LookSettings = { fog: true, ao: true, motionBlur: true, dof: true, bloom: true, grade: true, grain: true, fogDensity: 1, exposure: 1 };
  readonly camera = new THREE.PerspectiveCamera(40, 16 / 9, 0.1, 1200);
  view: LookView = 'duel';
  sway = true;
  /** Fixes the clock and the camera, for repeatable screenshots. */
  frozen: number | null = null;
  actors!: { player: Actor; enemy: Actor };
  readonly fx: Effects;
  readonly flares: Flares;
  /** How much of the colour has gone from the world, 0 to 1. */
  drain = 0;
  private readonly aura: Aura;
  private readonly ember = { player: { value: EMBER.player.clone() }, enemy: { value: EMBER.enemy.clone() } };
  readonly trails = { player: new Trail(0xffc48a, 0.30), enemy: new Trail(0xd6e8ef, 0.30) };
  /** Where the two weapons touch this frame, if they do. */
  contact: THREE.Vector3 | null = null;
  private readonly meet = new THREE.Vector3();
  private readonly scene = new THREE.Scene();
  private readonly casters = new THREE.Scene();
  private readonly movers = new THREE.Scene();
  private readonly shades: Record<'player' | 'enemy', THREE.Object3D[]> = { player: [], enemy: [] };
  private readonly uniforms: Uniforms;
  private readonly quality: Quality;
  private readonly fighterSun = new SunMap(2048, 12, 6, new THREE.Vector3(0, 1.4, 0), 14);
  private arenaSun = new SunMap(2048, 40, 16, new THREE.Vector3(-2, 4, -4), 60);
  private depthOnly: THREE.ShaderMaterial;
  private arena!: ProjectedArena;
  private post!: LookPost;
  private readonly garbage: { dispose(): void }[] = [];
  private light!: ImageBitmap;
  private glow: THREE.WebGLRenderTarget | null = null;
  private readonly lamp = new THREE.Vector3();
  private time = 0;
  private readonly look = new THREE.Vector3();
  private readonly model = { player: posing('player', STAND.x, STAND.z), enemy: posing('enemy', STAND.x, STAND.z - 9) };
  private readonly alone = { ...this.model, phase: 'fight', winner: null, finisher: null, plates: [], clash: { value: 0 }, tune: { poise: { max: 100 } }, forward: () => ({ x: 0.34, z: 0.94 }) } as unknown as Duel;

  constructor(private readonly gl: THREE.WebGLRenderer, private readonly phone: boolean) {
    this.quality = phone ? LOW : HIGH;
    this.uniforms = {
      time: { value: 0 }, sunColor: { value: new THREE.Vector3().setFromColor(SUN_COLOR).multiplyScalar(9 / Math.PI) },
      skyFill: { value: new THREE.Vector3(0.60, 0.50, 0.58) },
      ambientUp: { value: new THREE.Vector3(0.36, 0.23, 0.33) }, ambientDown: { value: new THREE.Vector3(0.17, 0.115, 0.13) },
      fogUp: { value: new THREE.Vector3(0.23, 0.088, 0.105) }, fogLow: { value: new THREE.Vector3(0.34, 0.112, 0.078) },
      lamp: { value: this.lamp }, lampColor: { value: new THREE.Vector3(1.0, 0.50, 0.17) }, stir: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) },
      flash: { value: new THREE.Vector4() }, viewBefore: { value: new THREE.Matrix4() }, embers: { value: [this.ember.player.value, this.ember.enemy.value] }, embersAt: { value: [new THREE.Vector3(), new THREE.Vector3()] },
      arenaMap: { value: this.arenaSun.target.depthTexture }, fighterMap: { value: this.fighterSun.target.depthTexture }, fighterDepth: { value: this.fighterSun.target.texture },
      arenaLight: { value: this.arenaSun.matrix }, fighterLight: { value: this.fighterSun.matrix }, fighterSize: { value: new THREE.Vector2(12, this.fighterSun.range) },
    };
    this.depthOnly = depthMaterial();
    this.fx = new Effects(this.scene, 2.6);
    this.flares = new Flares(this.scene, 2.2);
    this.aura = new Aura([this.ember.player, this.ember.enemy], this.uniforms.sunColor);
    this.scene.add(this.trails.player.mesh, this.trails.enemy.mesh, this.aura.points);
  }

  async load(progress: (done: number) => void): Promise<void> {
    const size = this.phone ? '_2k' : '', base = './look/';
    let done = 0;
    const names = 21;
    const tick = <T>(p: Promise<T>) => p.then((v) => { progress(++done / names); return v; });
    const get = async (file: string) => { const r = await fetch(base + file); if (!r.ok) throw new Error(`${file}: ${r.status}`); return r; };
    const picture = async (file: string, srgb = false, mips = true) => {
      const bitmap = await createImageBitmap(await (await get(file)).blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
      const t = new THREE.Texture(bitmap);
      t.flipY = false;                                   // Already turned while decoding.
      t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      t.generateMipmaps = mips;
      t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
      t.anisotropy = mips ? 8 : 1;
      t.needsUpdate = true;
      this.garbage.push(t);
      return t;
    };
    const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const model = async (file: string) => loader.parseAsync(await (await get(file)).arrayBuffer(), base);
    const json = <T>(file: string) => tick(get(file).then((r) => r.json() as Promise<T>));
    const suit = (n: string) => Promise.all([tick(picture(`${n}_color${size}.webp`, true)), tick(picture(`${n}_orm${size}.webp`)), tick(picture(`${n}_normal${size}.webp`))]).then(([color, orm, normal]): FighterTextures => ({ color, orm, normal }));
    const [data, infoA, infoB, marks, hull, bodyA, bodyB, clips, suitA, suitB, sun, sunL, sunR, fill, fillL, fillR, sky, env] = await Promise.all([
      json<ArenaData>('ribs.json'), json<ActorInfo>('ivara.json'), json<ActorInfo>('warden.json'), json<Record<string, ClipMarks>>('clips.json'),
      tick(model('ribs.glb')), tick(model('ivara.glb')), tick(model('warden.glb')), tick(model('clips.glb')), suit('ivara'), suit('warden'),
      tick(picture(`main_sun${size}.webp`)), picture('left_sun.webp'), picture('right_sun.webp'),
      tick(picture(`main_fill${size}.webp`)), picture('left_fill.webp'), picture('right_fill.webp'),
      tick(picture('sky.webp', false, false)), tick(picture('env.webp', false, false)),
    ] as const);

    this.arena = new ProjectedArena(bake(find(hull)), data, { sun: [sun, sunL, sunR], fill: [fill, fillL, fillR], sky }, this.uniforms, this.quality.samples > 0);
    this.scene.add(this.arena.group);
    this.light = env.image as ImageBitmap;
    this.actors = { player: this.dress('player', 1, bodyA, infoA, suitA, clips, marks), enemy: this.dress('enemy', 1.17, bodyB, infoB, suitB, clips, marks) };

    const light = new THREE.DirectionalLight(SUN_COLOR, 9);
    light.position.copy(SUN);
    this.scene.add(light, this.motes());
    this.post = new LookPost(this.gl, this.scene, this.camera, this.settings, this.uniforms, this.movers, this.quality);
    this.restore();
    this.place(0);
    // Compile everything now, so the first blow never stutters.
    await Promise.all([this.gl.compileAsync(this.scene, this.camera), this.gl.compileAsync(this.casters, this.fighterSun.camera), this.gl.compileAsync(this.movers, this.camera)]);
  }

  /** Puts one skinned fighter together: his body, his mane, his shadow and his velocity all share one skeleton. */
  private dress(id: Fighter['id'], scale: number, gltf: GLTF, info: ActorInfo, tex: FighterTextures, clips: GLTF, marks: Record<string, ClipMarks>): Actor {
    gltf.scene.updateMatrixWorld(true);
    const mesh = (n: string) => gltf.scene.getObjectByName(n) as THREE.SkinnedMesh, rig = gltf.scene.getObjectByName('rig')!;
    const bones = mesh('body').skeleton.bones, heads = bones.map((b) => b.getWorldPosition(new THREE.Vector3()));
    const actor = new Actor(id, scale, { rig, heads, bones }, info, clips.animations, marks), plates = { value: actor.plates };
    const body = metres(mesh('body'), heads[0]), mane = mesh('hair') ? metres(mesh('hair'), heads[0]) : null, shade = metres(mesh('shade'), heads[0]);
    // glTF textures run top to bottom; ours were turned on load, so turn the coordinates to match.
    const uv = body.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
    const suit = fighterMaterial(tex, this.uniforms, { plates, hot: actor.hot, ember: this.ember[id], emberAt: { value: actor.faceAt }, soaked: { value: id === 'enemy' ? 1 : 0.42 } }), strands = hairMaterial(this.uniforms, this.quality.samples > 0, { value: actor.drift }), dark = shadeMaterial(plates), speed = speedMaterial(plates, actor.previousBones, this.uniforms);
    for (const [g, m, home] of [[body, suit, this.scene], [mane, strands, this.scene], [shade, dark, this.casters], [shade, speed, this.movers]] as const) {
      if (!g) continue;
      const s = new THREE.SkinnedMesh(g, m);
      s.bind(actor.skeleton, new THREE.Matrix4());
      s.frustumCulled = false;
      home.add(s);
      this.shades[id].push(s);
      this.garbage.push(g, m);
    }
    if (id === 'enemy') for (const slot of ['left', 'right', 'chest'] as PlateSlot[]) actor.thrown[slot] = torn(body, PLATE[slot].id, heads[bones.findIndex((b) => b.name === PLATE[slot].bone)], suit);
    return actor;
  }

  /** Everything drawn once and kept: also run after a lost context. */
  restore(): void {
    this.glow?.dispose();
    this.glow = this.environment(this.light);
    this.scene.environment = this.glow.texture;
    this.arena.prepare(this.gl, this.depthOnly);
    this.arenaSun.render(this.gl, this.arena.casters, this.depthOnly);
  }

  private environment(image: ImageBitmap): THREE.WebGLRenderTarget {
    const c = document.createElement('canvas');
    c.width = image.width; c.height = image.height;
    const g = c.getContext('2d', { willReadFrequently: true })!;
    g.drawImage(image, 0, 0);
    const px = g.getImageData(0, 0, c.width, c.height).data, out = new Float32Array(px.length);
    for (let i = 0; i < px.length; i += 4) {
      for (let k = 0; k < 3; k++) out[i + k] = (px[i + k] / 255) ** 2.6 * RANGE.env;
      out[i + 3] = 1;
    }
    const t = new THREE.DataTexture(out, c.width, c.height, THREE.RGBAFormat, THREE.FloatType);
    t.mapping = THREE.EquirectangularReflectionMapping;
    t.needsUpdate = true;
    const pmrem = new THREE.PMREMGenerator(this.gl), target = pmrem.fromEquirectangular(t);
    t.dispose();
    pmrem.dispose();
    return target;
  }

  /** Salt dust hanging in the air. It only shows where the sun reaches it. */
  private motes(): THREE.Points {
    const n = this.phone ? 160 : 420, p = new Float32Array(n * 3), k = new Float32Array(n);
    let seed = 3;
    const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < n; i++) { p.set([-7 + r() * 13, r() * 3.6, -9 + r() * 12], i * 3); k[i] = r(); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    g.setAttribute('kind', new THREE.BufferAttribute(k, 1));
    const m = new THREE.ShaderMaterial({
      uniforms: { ...this.uniforms, height: { value: 1080 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: /* glsl */ `
        ${NOISE}${SHADOW}
        attribute float kind; uniform float time, height; varying float vLit;
        void main() {
          vec3 p = position + vec3(-0.62, 0.0, -0.80) * time * (0.05 + kind * 0.12) + vec3(sin(time * 0.5 + kind * 40.0), sin(time * 0.33 + kind * 90.0), cos(time * 0.41 + kind * 60.0)) * 0.12;
          p.x = mod(p.x + 7.0, 13.0) - 7.0; p.z = mod(p.z + 9.0, 12.0) - 9.0;
          vLit = arenaSun(p) * fighterSun(p) * (0.4 + 0.6 * sin(time * (1.0 + kind) + kind * 50.0));
          vec4 v = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * v;
          float size = (0.0022 + 0.0045 * kind * kind) * projectionMatrix[1][1] * height * 0.5 / max(0.3, -v.z);
          vLit *= min(1.0, size * size * 0.5) * smoothstep(0.5, 1.4, -v.z); gl_PointSize = max(size, 1.4);
        }`,
      fragmentShader: 'uniform vec3 sunColor; varying float vLit; void main() { float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(sunColor * max(vLit, 0.0) * 1.1 * smoothstep(0.5, 0.1, d), 1.0); }',
    });
    const pts = new THREE.Points(g, m);
    pts.frustumCulled = false;
    pts.renderOrder = 6;
    pts.onBeforeRender = (gl) => { m.uniforms.height.value = gl.getRenderTarget()?.height ?? 1080; };
    this.garbage.push(g, m);
    return pts;
  }

  resize(w: number, h: number, ratio: number): void {
    this.camera.aspect = w / h;
    this.post.resize(w, h, ratio);
  }

  setView(v: LookView): void { this.view = v; this.post.cut(); }

  private place(dt: number): void {
    const t = this.time, d = this.alone;
    this.model.player.t += dt * 1000;
    for (const k of ['player', 'enemy'] as const) { const f = this.model[k], a = this.actors[k]; a.turned = 0; a.glance.hold = 0; a.update(d, f, f.pos.x, f.pos.z, f.t, t, dt, false); }
  }

  private get faces(): readonly [THREE.Vector3, THREE.Vector3] { return [this.actors.player.faceAt, this.actors.enemy.faceAt]; }
  private breathe(dt: number): void {
    const { player, enemy } = this.actors;
    this.aura.update(dt, this.faces, [player.burn, enemy.burn], enemy.joints, [player.root.visible, enemy.root.visible], this.time);
  }

  /** What every frame needs, whoever is directing it. */
  private illuminate(): void {
    const t = this.time, u = this.uniforms, { player, enemy } = this.actors, f = this.fx.light, stir = u.stir.value as THREE.Vector4[];
    u.time.value = t;
    u.lampColor.value.set(1.0, 0.50, 0.17).multiplyScalar(1 + 0.07 * Math.sin(t * 9.1) + 0.05 * Math.sin(t * 14.7 + 1));
    this.lamp.copy(player.lampAt);
    for (const k of ['player', 'enemy'] as const) this.ember[k].value.copy(EMBER[k]).multiplyScalar(this.actors[k].root.visible ? this.actors[k].burn : 0);
    (u.embersAt.value as THREE.Vector3[]).forEach((v, i) => v.copy(i ? enemy.faceAt : player.faceAt));
    u.flash.value.set(f.position.x, f.position.y, f.position.z, f.intensity);
    // Bodies and blades push the fog aside.
    stir[0].set(player.root.position.x, 0.5, player.root.position.z, 0.75);
    stir[1].set(enemy.root.position.x, 0.5, enemy.root.position.z, 0.85);
    stir[2].set(player.tip.x, player.tip.y, player.tip.z, 0.45);
    stir[3].set(enemy.tip.x, enemy.tip.y, enemy.tip.z, 0.5);
    for (const k of ['player', 'enemy'] as const) for (const m of this.shades[k]) m.visible = this.actors[k].root.visible;
  }

  private draw(ms: number, focusAt: number, aperture: number, stop: number): void {
    this.illuminate();
    this.gl.info.autoReset = false;
    this.gl.info.reset();
    this.fighterSun.render(this.gl, this.casters, null);
    this.post.render(ms, focusAt, aperture, stop);
    this.gl.info.autoReset = true;
  }

  /** From where the rules have them to where they are shown. */
  stage(at: Record<'player' | 'enemy', { x: number; z: number }>): void {
    for (const w of [at.player, at.enemy]) { const { x, z } = w; w.x = x * TC + z * TS; w.z = z * TC - x * TS; }
  }

  /** One frame of the duel. The caller has already placed both and moved the camera. */
  fight(duel: Duel, at: Record<'player' | 'enemy', { x: number; z: number; t: number }>, ms: number, still: boolean, view: DuelCamera): void {
    const dt = ms / 1000, { player, enemy } = this.actors;
    this.time += dt;
    // The close-up is a hard cut, so the pair can be turned about their middle on it: from the duel camera one of them would only show the back of a helmet.
    if (view.cut) for (const a of [player, enemy]) a.reset();
    player.turned = enemy.turned = TURN; enemy.glance.hold = 0;
    if (view.close) {
      const { player: p, enemy: e } = at, mx = (p.x + e.x) / 2, mz = (p.z + e.z) / 2, fw = duel.forward(duel.player), turn = Math.atan2(fw.x, fw.z) + TURN,
        near = Math.min(1, duel.tune.clash.distance / Math.max(0.1, Math.hypot(p.x - e.x, p.z - e.z)));      // They stay in the picture while they rush in and fly apart.
      // Always the same angle to the lens, wherever the fight has carried them.
      player.turned = enemy.turned = STAGED - turn + TURN;
      const c = Math.cos(STAGED - turn) * near, s = Math.sin(STAGED - turn) * near;
      for (const w of [p, e]) { const x = w.x - mx, z = w.z - mz; w.x = mx + x * c + z * s; w.z = mz - x * s + z * c; }
    }
    if (view.close) {
      // The Netwarden bows into the lock, so his head is brought up and round until the split in it shows.
      const w = at.enemy, fw = duel.forward(duel.enemy), away = Math.atan2(this.camera.position.x - w.x, this.camera.position.z - w.z) - Math.atan2(fw.x, fw.z) - enemy.turned;
      enemy.glance.yaw = Math.atan2(Math.sin(away), Math.cos(away)) * 0.55; enemy.glance.hold = 0.8;
    }
    for (const k of ['player', 'enemy'] as const) this.actors[k].pose(duel, duel[k], at[k].x, at[k].z, at[k].t, this.time, dt, still);
    this.fx.fine = view.close ? 0.36 : 1;
    this.contact = engage(player, enemy, duel, this.meet);
    player.finish();
    enemy.finish();
    if (view.cut) this.aura.reset(this.faces);
    this.breathe(dt);
  }

  shoot(view: DuelCamera, ms: number): void {
    this.flares.update(ms / 1000, this.camera);
    this.post.drain = this.drain;
    if (view.cut) this.post.cut();
    this.draw(ms, this.camera.position.distanceTo(view.focus), view.aperture, view.stop);
  }

  /** Coming back to the fight, or leaving it: nothing may carry over. */
  reset(): void { for (const a of Object.values(this.actors)) { a.reset(); a.root.visible = true; } this.fx.reset(); this.flares.reset(); this.drain = this.post.drain = 0; this.post.cut(); }

  /** One frame of the look test. */
  frame(ms: number): void {
    const dt = this.frozen === null ? ms / 1000 : 0;
    this.time = this.frozen ?? this.time + dt;
    const t = this.time, cam = this.camera;
    this.place(dt);
    this.breathe(dt);
    this.fx.update(dt);

    // The duel camera and its long lens share one position, which is where the arena was rendered from.
    const drift = this.sway ? 1 : 0, side = Math.sin(t * 0.16) * 0.42 * drift;
    cam.position.set(CAMERA.x + side * 0.77, CAMERA.y + Math.sin(t * 0.23) * 0.03 * drift, CAMERA.z - side * 0.64);
    let fov = 40, aperture = 0.0045, stop = 1;
    if (this.view === 'duel') this.look.set(-0.1 + side * 0.25, 1.08, -0.1);
    else if (this.view === 'full') { this.look.set(STAND.x - 0.05, 1.08, STAND.z); fov = 28; aperture = 0.010; stop = 0.86; }
    else { this.look.copy(this.actors.player.faceAt).add(new THREE.Vector3(-0.03, -0.035, 0)); fov = 6.4; aperture = 0.05; stop = 0.78; }
    const least = (this.view === 'duel' ? 44 : fov * 1.05) * THREE.MathUtils.DEG2RAD;      // Tall screens keep the width.
    cam.fov = Math.max(fov, 2 * Math.atan(Math.tan(least / 2) / cam.aspect) * THREE.MathUtils.RAD2DEG);
    cam.lookAt(this.look);
    if (this.sway) { cam.rotateY((Math.sin(t * 0.53) + Math.sin(t * 1.13 + 1) * 0.5) * 0.0016); cam.rotateX((Math.sin(t * 0.41 + 2) + Math.sin(t * 0.97) * 0.5) * 0.0016); }
    cam.updateProjectionMatrix();
    this.draw(ms, cam.position.distanceTo(this.view === 'close' ? this.actors.player.faceAt : this.look.setY(1.2)), aperture, stop);
  }

  dispose(): void {
    for (const g of this.garbage) g.dispose();
    this.glow?.dispose();
    this.arena?.dispose();
    this.post?.dispose();
    this.fighterSun.dispose();
    this.arenaSun.dispose();
    this.depthOnly.dispose();
  }
}

/** Compressed models carry their scale on the node; put it back into the points so the shaders see metres. */
function bake(mesh: THREE.Mesh): THREE.BufferGeometry {
  const g = mesh.geometry as THREE.BufferGeometry;
  for (const k of Object.keys(g.attributes)) {
    const a = g.attributes[k] as THREE.BufferAttribute;
    if (a.array instanceof Float32Array && !(a as unknown as { isInterleavedBufferAttribute?: boolean }).isInterleavedBufferAttribute) continue;
    const out = new Float32Array(a.count * a.itemSize);
    for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) out[i * a.itemSize + c] = a.getComponent(i, c);
    g.setAttribute(k, new THREE.BufferAttribute(out, a.itemSize));
  }
  return g.applyMatrix4(mesh.matrixWorld);
}

function find(gltf: GLTF): THREE.Mesh {
  let mesh: THREE.Mesh | undefined;
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => { if ((o as THREE.Mesh).isMesh) mesh = o as THREE.Mesh; });
  return mesh!;
}

/** Undoes the compression of a skinned mesh: its scale sits in the bind matrices, and ours are plain offsets. */
function metres(mesh: THREE.SkinnedMesh, firstHead: THREE.Vector3): THREE.BufferGeometry {
  const g = mesh.geometry, back = new THREE.Matrix4().makeTranslation(firstHead).multiply(mesh.skeleton.boneInverses[0]), out = new THREE.BufferGeometry(), v = new THREE.Vector3();
  const plain = (a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, fix?: (v: THREE.Vector3) => void) => {
    const b = new Float32Array(a.count * a.itemSize);
    for (let i = 0; i < a.count; i++) {
      if (fix) { v.set(a.getX(i), a.getY(i), a.getZ(i)); fix(v); v.toArray(b, i * 3); } else for (let c = 0; c < a.itemSize; c++) b[i * a.itemSize + c] = a.getComponent(i, c);
    }
    return new THREE.BufferAttribute(b, a.itemSize);
  };
  for (const [k, a] of Object.entries(g.attributes)) {
    const name = k === '_tint' ? 'tint' : k === '_along' ? 'along' : k;
    if (k === 'skinIndex') { const b = new Uint16Array(a.count * 4); for (let i = 0; i < a.count; i++) for (let c = 0; c < 4; c++) b[i * 4 + c] = a.getComponent(i, c); out.setAttribute(name, new THREE.BufferAttribute(b, 4)); }
    else out.setAttribute(name, plain(a, k === 'position' ? (p) => p.applyMatrix4(back) : undefined));
  }
  out.setIndex(g.index);
  return out;
}

/** One armour plate as a loose object, centred on itself so it tumbles properly once it is torn off. */
function torn(body: THREE.BufferGeometry, id: number, bone: THREE.Vector3, material: THREE.Material): THREE.Mesh {
  const mask = body.attributes._mask, index = body.index!, ids: number[] = [], map = new Map<number, number>(), order: number[] = [];
  for (let i = 0; i < index.count; i += 3) if (Math.round(mask.getZ(index.getX(i))) === id) for (let k = 0; k < 3; k++) {
    const v = index.getX(i + k);
    if (!map.has(v)) { map.set(v, order.length); order.push(v); }
    ids.push(map.get(v)!);
  }
  const g = new THREE.BufferGeometry();
  for (const k of ['position', 'normal', 'uv', '_mask']) { const a = body.attributes[k], b = new Float32Array(order.length * a.itemSize); order.forEach((v, i) => { for (let c = 0; c < a.itemSize; c++) b[i * a.itemSize + c] = k === '_mask' && c === 2 ? 0 : a.getComponent(v, c); }); g.setAttribute(k, new THREE.BufferAttribute(b, a.itemSize)); }
  g.setIndex(ids);
  g.computeBoundingBox();
  const c = g.boundingBox!.getCenter(new THREE.Vector3()), m = new THREE.Mesh(g.translate(-c.x, -c.y, -c.z), material);
  m.userData.rest = new THREE.Matrix4().makeTranslation(c.sub(bone));
  return m;
}
