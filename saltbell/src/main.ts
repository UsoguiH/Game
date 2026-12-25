import * as THREE from 'three';
import { Warden } from './ai/warden';
import { Sound } from './audio/sound';
import { Bot } from './combat/bot';
import { Duel } from './combat/duel';
import { lerp } from './combat/math';
import type { DuelEvent } from './combat/types';
import { Input } from './core/input';
import { Loop, STEP } from './core/loop';
import { Effects, Trail } from './fx/effects';
import { buildArena } from './render/arena';
import { DuelCamera } from './render/camera';
import { Mannequin } from './render/mannequin';
import { tuning } from './tuning';
import { DebugPanel, type Options, type Stats } from './ui/debug';
import { Hud } from './ui/hud';
import { LookScreen } from './ui/look';

const $ = (id: string) => document.getElementById(id)!;
const canvas = $('view') as HTMLCanvasElement;
const phone = matchMedia('(pointer: coarse)').matches;

// ---------------------------------------------------------------- picture

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.25;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene();
const { sun } = buildArena(scene);
if (phone) sun.shadow.mapSize.set(1024, 1024);
const view = new DuelCamera();
const fx = new Effects(scene);
const bodies = {
  player: new Mannequin('player', { body: 0xb2552e, limb: 0x5a4a44, head: 0x8a5b45, metal: 0xa5794a }),
  enemy: new Mannequin('enemy', { body: 0x4b5763, limb: 0x39424d, head: 0x6d7f86, metal: 0x7d9a94 }),
};
const trails = { player: new Trail(0xffc48a), enemy: new Trail(0xd6e8ef) };
scene.add(bodies.player.root, bodies.enemy.root, trails.player.mesh, trails.enemy.mesh);
const plateIndex = { left: 0, right: 0, chest: 0 };
for (const slot of ['left', 'right', 'chest'] as const) plateIndex[slot] = fx.addPlate(bodies.enemy.plateMesh(slot)!);

// ---------------------------------------------------------------- game

const options: Options = {
  easy: false, reducedShake: matchMedia('(prefers-reduced-motion: reduce)').matches, reducedFlash: false, arc: true,
  enemyActive: true, only: '', unhurt: false, bot: false, showWindow: false, volume: 0.7,
};
const sound = new Sound();
const input = new Input(canvas);
const hud = new Hud();
const stats: Stats = { frame: 16, worst: 0, calls: 0, triangles: 0, latency: 0, scale: 1 };
let warden: Warden;
let duel: Duel;
let bot: Bot;
let screen: 'title' | 'fight' | 'over' = 'title';
let overAt = 0;
let inputAt = 0;
let time = 0;
const was = { player: { x: 0, z: 0 }, enemy: { x: 0, z: 0 } };

function applyOptions(): void {
  duel.easy = options.easy;
  duel.unhurt = options.unhurt;
  warden.active = options.enemyActive && screen !== 'title';
  warden.only = options.only || null;
  view.reducedShake = options.reducedShake;
  fx.reducedFlash = options.reducedFlash;
  hud.arc = options.arc;
  sound.setVolume(options.volume);
}

function newDuel(): void {
  warden = new Warden();
  duel = new Duel(tuning, warden);
  bot = new Bot({ jitter: 38, read: 0.95, step: 0.2, reaction: 120 });
  fx.reset();
  remember();
  applyOptions();
}

function remember(): void {
  for (const k of ['player', 'enemy'] as const) { was[k].x = duel[k].pos.x; was[k].z = duel[k].pos.z; }
}

const panel = new DebugPanel(options, applyOptions, () => begin());
newDuel();

function begin(): void {
  sound.unlock();
  screen = 'fight';
  $('title').hidden = true;
  $('again').hidden = true;
  hud.show(true);
  newDuel();
}

$('begin').addEventListener('click', () => {
  options.easy = ($('titleEasy') as HTMLInputElement).checked;
  panel.sync();
  begin();
});
input.onPress = () => {
  sound.unlock();
  if (screen === 'over' && performance.now() - overAt > 700) begin();
};
input.onIntent = (i) => {
  if (screen !== 'fight') return;
  inputAt = performance.now();
  duel.input(i);
};

// ---------------------------------------------------------------- what the fight looks and sounds like

const at = new THREE.Vector3();
const sceneTip = new THREE.Vector3();
/** Where two blades meet, or where a blade meets a body. */
function between(low = 0): THREE.Vector3 {
  return at.addVectors(bodies.player.chestAt, bodies.enemy.chestAt).multiplyScalar(0.5).setY(at.y + low);
}

function react(e: DuelEvent): void {
  switch (e.type) {
    case 'windup':
      if (e.who === 'enemy') {
        sound.windup(e.swing.kind, e.swing.windup + e.swing.contact);
        // Weight goes into the ground before a blow, so it kicks up salt.
        const foot = bodies.enemy.feet[1].at;
        fx.salt(foot, e.swing.kind === 'heavy' ? 16 : 7, e.swing.kind === 'heavy' ? 1.5 : 0.9);
      }
      break;
    case 'strike':
      sound.swing(e.swing.kind === 'heavy', e.who === 'player');
      break;
    case 'hit': {
      const p = e.swing.path, body = bodies[e.who];
      sound.hit(e.heavy);
      body.flinch(p.x, p.y, e.heavy ? 7 : 4);
      at.copy(body.chestAt);
      at.x -= p.x * 0.1;
      if (e.who === 'enemy') fx.spark(at, 26, p.x * 0.8, p.y * 0.6 + 0.3, 0.4, 3.2);
      fx.salt(at, e.heavy ? 26 : 14, 1.6, 0.022);
      if (e.heavy) view.kick(p.x, p.y, 0.022);
      else if (e.who === 'player') view.kick(p.x, p.y, 0.008);
      break;
    }
    case 'blocked': {
      const p = e.swing.path, heavy = e.swing.kind === 'heavy';
      sound.block();
      fx.spark(between(0.05), heavy ? 60 : 30, p.x * 0.7, 0.3, 0, heavy ? 4.5 : 3);
      bodies[e.who].flinch(p.x, p.y, heavy ? 4 : 1.6);
      if (heavy) view.kick(p.x, p.y, 0.014);
      break;
    }
    case 'parried': {
      const p = e.swing.path, mine = e.who === 'player';
      sound.parry(mine ? e.notes : 0);
      between(0.12);
      fx.spark(at, mine ? 110 : 60, -p.x * 0.8, 0.4 - p.y * 0.5, 0.1, mine ? 6 : 4);
      if (mine) fx.burst(at, 90);
      break;
    }
    case 'parryMiss':
      if (e.who === 'player') sound.slip();
      break;
    case 'whiff':
      if (e.swing.path.y < 0) fx.salt(sceneTip.copy(bodies[e.who].tip).setY(0.05), 20, 1.8);
      break;
    case 'step':
      sound.step();
      fx.salt(bodies.player.feet[1].at, 9, 1.2);
      break;
    case 'stagger':
      sound.stagger();
      fx.salt(at.copy(bodies[e.who].root.position), 24, 1.6);
      break;
    case 'plateLoose':
      sound.plate(false);
      break;
    case 'plateOff':
      sound.plate(true);
      fx.throwPlate(plateIndex[e.slot], bodies.enemy.plateMesh(e.slot)!, bodies.player.root.position);
      fx.spark(between(0.1), 40, 0, 0.4, 0.8, 3.4);
      break;
    case 'hookSlip':
      sound.slip();
      break;
    case 'ring':
      sound.ring();
      fx.shockwave(duel.player.pos.x, duel.player.pos.z);
      fx.burst(at.copy(bodies.player.chestAt), 70);
      fx.salt(at.setY(0.05), 60, 3, 0.026);
      break;
    case 'clash':
      sound.clash();
      input.anchorHold();
      fx.spark(between(0.2), 90, 0, 0.6, 0, 4.5);
      fx.burst(at, 45);
      break;
    case 'clashTurn':
      input.anchorHold();
      fx.spark(between(0.2), 24, e.push.x, 0.4, 0, 3);
      break;
    case 'clashEnd':
      sound.swing(true, e.won);
      fx.spark(between(0.2), 70, 0, 0.7, 0, 5);
      break;
    case 'finisher':
      sound.end(e.loser === 'enemy');
      if (e.loser === 'enemy') fx.burst(between(0.1), 80);
      break;
    case 'over':
      screen = 'over';
      overAt = performance.now();
      $('result').textContent = `${e.winner === 'player' ? 'The warden lets go.' : 'The water takes this one.'} ${phone ? 'Tap' : 'Press anything'} to fight again.`;
      $('again').hidden = false;
      break;
  }
}

for (const k of ['player', 'enemy'] as const) {
  bodies[k].onFoot = (p, hard) => { sound.foot(hard); fx.salt(p, hard ? 5 : 2, hard ? 0.9 : 0.4, 0.014); };
}

// ---------------------------------------------------------------- loop

function tick(dt: number): void {
  if (screen === 'title') { remember(); duel.tick(dt); duel.drain(); return; }
  input.ringReady = duel.notes >= 4;
  duel.braceHeld = input.brace;
  duel.hold = input.hold;
  if (options.bot) bot.tick(duel, dt);
  remember();
  duel.tick(dt);
  for (const e of duel.drain()) react(e);
}

const calmBlade = new THREE.Color(0x000000), hotBlade = new THREE.Color(0xffa040);
let slowFrames = 0, scaling = true, frameBefore = 0;

function frame(alpha: number, ms: number, now: number): void {
  input.poll();
  const dt = ms / 1000;
  time += dt;
  const still = duel.freeze > 0;
  // Show state time slightly ahead of the last logic step, so a swipe moves on the very next frame.
  const ahead = still ? 0 : alpha * STEP * tuning.game.speed * (duel.phase === 'finisher' && duel.enemy.t < 240 ? 0.3 : 1);
  for (const k of ['player', 'enemy'] as const) {
    const f = duel[k], b = bodies[k];
    b.update(duel, f, lerp(was[k].x, f.pos.x, alpha), lerp(was[k].z, f.pos.z, alpha), f.t + ahead, time, dt, still);
    const cutting = f.state === 'strike' || (f.state === 'recover' && f.why === 'swing' && f.t < 130) || (f.state === 'finisher' && f.t < 400);
    trails[k].update(b.tip, b.mid, cutting && b.root.visible, time);
  }
  const ttc = duel.timeToContact(duel.enemy);
  bodies.enemy.blade.emissive.copy(options.showWindow && ttc <= duel.parryWindow && duel.enemy.swing?.kind !== 'feint' ? hotBlade : calmBlade);
  if (duel.phase !== 'fight' && duel.winner === 'player' && duel.enemy.t > 900 && bodies.enemy.root.visible) {
    at.copy(duel.enemy.pos as unknown as THREE.Vector3).setY(0.3);
    fx.salt(at, 3, 1.5, 0.028);
  }
  fx.update(dt);
  view.update(duel, dt, time);
  hud.update(duel);
  renderer.render(scene, view.camera);

  if (inputAt) { stats.latency = performance.now() - inputAt; inputAt = 0; }
  stats.frame += (ms - stats.frame) * 0.05;
  stats.worst = Math.max(ms, stats.worst * 0.995);
  stats.calls = renderer.info.render.calls;
  stats.triangles = renderer.info.render.triangles;
  panel.update(duel, warden.last, stats, now);

  // Lower the internal resolution before anything else, and only between blows.
  slowFrames = stats.frame > 18.5 ? slowFrames + 1 : 0;
  if (slowFrames > 90 && scaling && ttc === Infinity) {
    slowFrames = 0;
    if (stats.scale < 1 && stats.frame > frameBefore * 0.96) {
      // Fewer pixels did not help, so the limit is elsewhere (a 50 Hz screen, say). Put them back.
      stats.scale += 0.1;
      scaling = false;
    } else if (stats.scale > 0.55) {
      frameBefore = stats.frame;
      stats.scale -= 0.1;
    } else scaling = false;
    resize();
  }
}

function resize(): void {
  const most = phone ? 1.5 : 2;
  renderer.setPixelRatio(Math.min(devicePixelRatio, most) * stats.scale);
  renderer.setSize(innerWidth, innerHeight, false);
  view.camera.aspect = innerWidth / innerHeight;
  view.camera.updateProjectionMatrix();
}

const loop = new Loop(tick, frame);
addEventListener('resize', () => { resize(); lookScreen.resize(); });
/** The look test runs on its own; the duel waits behind it. */
const lookScreen = new LookScreen(renderer, phone, (open) => {
  input.release();
  if (open) { loop.stop(); hud.show(false); $('title').hidden = true; $('again').hidden = true; panel.hide(true); return; }
  screen = 'title';
  newDuel();
  resize();
  $('title').hidden = false;
  panel.hide(false);
  loop.start();
});
document.addEventListener('visibilitychange', () => {
  input.release();
  sound.suspend(document.hidden);
  if (lookScreen.open) lookScreen.pause(document.hidden);
  else if (document.hidden) loop.stop();
  else loop.start();
});
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); loop.stop(); lookScreen.pause(true); $('lost').hidden = false; });
canvas.addEventListener('webglcontextrestored', () => { $('lost').hidden = true; if (lookScreen.open) lookScreen.restore(); else loop.start(); });

resize();
// Compile every shader up front, so the first hit never stutters.
void renderer.compileAsync(scene, view.camera).then(() => { if (!lookScreen.open) loop.start(); });

// For the playtest script and the console.
Object.assign(window, { saltbell: { get duel() { return duel; }, get warden() { return warden; }, options, tuning, begin, tick, stats, view, panel, renderer, lookScreen } });
