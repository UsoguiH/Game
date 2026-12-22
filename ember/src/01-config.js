// =====================================================================
// 1. CONFIG: every lighting and image value lives here
// =====================================================================
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';

const CONFIG = {
  seed: 7,
  camera: { fov: 24, pitch: 38, yaw: 45, dist: 31, target: [0.5, 1.9, -4.1] },
  move: { run: 2.95, accel: 13, brake: 17, pivot: .17 },                 // m/s, m/s2, seconds
  follow: { dist: 21.0, pitch: 38, fx: .15, fy: .85, fz: -.65, ahead: 1.15 },
  fight: {                                                                // seconds, metres, points of light
    swing: [[.030, .060, .150], [.030, .060, .150], [.045, .070, .200]],  // anticipation, strike, recovery
    step: [.18, .18, .46], damage: [1, 1, 2], reach: .84, link: .55, buffer: .150,
    roll: { time: .380, safe: [.040, .260], dist: 2.15 },
    stop: [.067, .067, .083, .083], flash: 1, light: 5, rebuild: 1e9,
    sweeper: { raise: .52, hold: .26, sweep: .27, recover: 1.05, damage: 1 },
    sentinel: { wind: 1.15, warn: .34, thrust: .13, lunge: .62, recover: 1.45, damage: 2 },
  },
  feel: { shake: 1 },
  views: [                                                                // camera zones: place, radius, distance factor, pitch change, shift into the scene / right
    { x: .9, z: -8.6, r: 5.2, dist: 1.24, pitch: -.6, fwd: 1.3, right: .4 },     // the arch: pull back, let the gate in
    { x: 9.6, z: -1.6, r: 5.0, dist: 1.0, pitch: .5, fwd: .6, right: -1.6 },     // the beach
    { x: 1.0, z: 1.6, r: 4.0, dist: .97, pitch: .8, fwd: .2, right: 0 },         // wading
    { x: 12.6, z: -30.6, r: 6.4, dist: 1.26, pitch: -4.2, fwd: 2.3, right: .2 }, // the first beacon above the canyon
    { x: 9.4, z: -28.2, r: 3.2, dist: 1.05, pitch: -3, fwd: 3.4, right: -.6 },   // at the railing: the gate far below
    { x: 11.0, z: -13.0, r: 4.0, dist: 1.10, pitch: -1.5, fwd: 1.6, right: .4 }, // climbing the long stair
    { x: 25.6, z: -24.6, r: 4.4, dist: .94, pitch: 1.0, fwd: .4, right: -.4 },   // between the stalls
    { x: 30.0, z: -13.6, r: 4.6, dist: 1.44, pitch: 3.0, fwd: 0, right: 0, hold: .74, tall: 1, to: [37.4, -3.4] }, // the first look down into the well
    { x: 37.0, z: -2.5, r: 8.4, dist: 1.06, pitch: 2.4, fwd: .6, right: 0 },      // at the water
    { x: 44.4, z: -27.5, r: 13, dist: .84, pitch: .6, fwd: .5, right: 0 },       // the hall: closer
    { x: 44.5, z: -39.2, r: 6.2, dist: 1.20, pitch: -2.6, fwd: 1.7, right: 0 },  // the third beacon and the door
    { x: -37.1, z: -72.4, r: 60, dist: 1.78, pitch: -20.5, fwd: 3.2, right: -.6, up: 5.8, hold: .55, tallView: { dist: .34, right: -3.0, up: 1.5, hold: .30 } },   // the giant
  ],
  sound: { volume: 0.8 },
  sun: {
    color: '#FFB87A', intensity: 3.5,
    elevation: 25,      // degrees above horizon
    azimuth: 75,        // degrees from "straight behind the scene", towards screen right
    softness: 0.016,    // penumbra growth per metre between blocker and receiver
    cloud: 0.18,        // strength of drifting cloud shadows
  },
  ambient: {
    sky: '#5C93B8', skyI: 0.62,
    ground: '#C9784E', groundI: 0.10,
    env: 0.30, envK: '#FFFFFF',          // directional ambient from the procedural sky, and a tint for it
    bounce: 0.75,        // baked one-bounce light
    aoPower: 1.25,
  },
  fog: {
    warm: '#D89A7C', cool: '#3D5F82', density: 0.0125, base: -58, height: 30,
    mist: 0.05, inscatter: 0.62,
  },
  shafts: { strength: 0.11, steps: 22 }, vol: { top: 9.5, low: -.05 }, glow: { color: '#000000', intensity: 0, height: 1.4 },
  water: { caustics: 1, shallow: '#4FC3B5', deep: '#0F4C5C', clarity: 0.62, waves: 1.0, reflect: 1.0, glint: 1.0, foam: 0.9 },
  lantern: { color: '#FFC36B', intensity: 3.9, radius: 5.0 },
  ao: { radius: 0.8, strength: 1.0, tint: '#14282c' },
  dof: { amount: 1.0, near: 12, far: 40, max: 2.4 },
  bloom: { threshold: 1.55, strength: 0.16 },
  grade: {
    tonemap: 'aces',    // 'aces' | 'agx' | 'neutral'
    exposure: 1.0, lift: '#1F4E5F', liftI: 0.05, gain: '#FFD9B0', gainI: 0.35, contrast: 0.22, saturation: 1.03,
    vignette: 0.16, grain: 0.012,
  },
  wind: { dir: [-0.86, 0.5], strength: 1.0 },
  // --- the light of each zone. Only what differs from the values above (which are zone A) is written down.
  //     "lit" is what changes for good once the beacon of that zone burns. Zones blend into each other over blend seconds.
  blend: 2.6,
  lamps: { color: '#FF9B4A', intensity: 2.3, beacon: '#FFB45C', beaconI: 34 },
  zones: {
    A: { sun: { color: '#C98A9A', intensity: .95, cloud: .30 }, ambient: { sky: '#3C5AA8', skyI: .60, ground: '#4A4A80', groundI: .10, env: .16, bounce: .35 }, fog: { warm: '#6A5478', cool: '#1E2F56' }, shafts: { strength: .05 }, water: { shallow: '#2C7C98', deep: '#0A2A48', glint: .7 }, lantern: { intensity: 5.4, radius: 5.6 }, grade: { exposure: .98, lift: '#1C2C5A', liftI: .07, gain: '#D9CFE8', gainI: .22 },
      lit: { sun: { color: '#FFB87A', intensity: 3.5, cloud: .18 }, ambient: { sky: '#5C93B8', skyI: .62, ground: '#D98A5A', groundI: .13, env: .30, bounce: .75 }, fog: { warm: '#D89A7C', cool: '#3D5F82' }, shafts: { strength: .11 }, water: { shallow: '#4FC3B5', deep: '#0F4C5C', glint: 1 }, lantern: { intensity: 3.9, radius: 5 }, grade: { exposure: 1.03, lift: '#1F4E5F', liftI: .05, gain: '#FFD9B0', gainI: .35 } } },
    B: { sun: { color: '#FFC98A', intensity: 3.35, cloud: .18 }, ambient: { sky: '#5868C4', skyI: 1.06, ground: '#A8707A', groundI: .08, bounce: .50 }, fog: { warm: '#D8A080', cool: '#4A4E7C', density: .0122, mist: 0 }, grade: { lift: '#4A4E7C', liftI: .07, gain: '#FFDDAE', gainI: .22 }, vol: { top: 14, low: 5.0 },
      lit: { sun: { color: '#FFC384' }, ambient: { sky: '#6A6CC0', ground: '#C98A56', groundI: .15, bounce: .80 }, fog: { warm: '#E2A070', cool: '#564C80' }, grade: { exposure: 1.05, saturation: 1.09, gain: '#FFD49C', gainI: .32 } } },
    C: { sun: { color: '#FFD09A', intensity: 6.8, cloud: 0 }, ambient: { sky: '#257688', skyI: .70, ground: '#1C8C8A', groundI: .20, env: .22, envK: '#4E8C98', bounce: 1.25, aoPower: 1.35 }, fog: { warm: '#3E7A78', cool: '#12414D', density: .0150, mist: .10, inscatter: .50 }, shafts: { strength: 4.4 }, water: { shallow: '#1F8C88', deep: '#07323C', clarity: .55, foam: .30 }, grade: { lift: '#12414D', liftI: .07, exposure: 1.12, gainI: .30 }, glow: { color: '#2FE0CC', intensity: .44, height: 5.2 }, vol: { top: 13, low: -.05 }, lantern: { intensity: 4.6 },
      lit: { ambient: { sky: '#3A6C74', ground: '#B0784E', groundI: .24 }, fog: { warm: '#8E7A5E', cool: '#1B4A54' }, grade: { exposure: 1.14, saturation: 1.08 } } },
    D: { sun: { color: '#FFC183', intensity: 5.5, cloud: 0 }, ambient: { sky: '#1D2440', skyI: .85, ground: '#2A2036', groundI: .32, env: .10, envK: '#2A2C46', bounce: .55, aoPower: .9 }, fog: { warm: '#1E1C30', cool: '#131830', density: .0100, mist: 0, inscatter: .55 }, shafts: { strength: .55 }, water: { shallow: '#1E5A66', caustics: .35, deep: '#0B2638', foam: .10, clarity: .7 }, grade: { lift: '#1D2440', liftI: .09, exposure: 1.18, gain: '#FFD0A0', gainI: .40 }, vol: { top: 7.5, low: .6 }, lantern: { intensity: 6.4, radius: 6.0 },
      lit: { ambient: { sky: '#33304E', ground: '#8A5434', groundI: .42 }, fog: { warm: '#3A2A30', cool: '#201D34' }, grade: { exposure: 1.22, saturation: 1.10 } } },
    E: { sun: { color: '#7FA6E4', intensity: 1.75, elevation: 50, azimuth: 118, softness: .02, cloud: .22 }, ambient: { sky: '#2F3A80', skyI: .46, ground: '#2A2350', groundI: .26, env: .30, envK: '#6A74B4', bounce: .8 }, fog: { warm: '#4A4478', cool: '#2A2350', density: .0070, mist: .05, inscatter: .55, base: -72 }, shafts: { strength: .10 }, water: { shallow: '#2A6A8E', deep: '#0C1838', clarity: .5, glint: 1.3, caustics: .5 }, grade: { lift: '#2A2350', liftI: .08, gain: '#BFD4FF', gainI: .46, exposure: .90, saturation: 1.06 }, vol: { top: -42, low: -55 }, lantern: { intensity: 5.0, radius: 5.4 } },
  },
  quality: {
    high:   { scale: 1.0,  msaa: 4, shadow: 4096, taps: 26, dof: true,  vol: 0.5,  volSteps: 22, ao: 0.5,  aoTaps: 14, lanternShadow: true },
    medium: { scale: 1.0,  msaa: 2, shadow: 2048, taps: 10, dof: true,  vol: 0.33, volSteps: 16, ao: 0.5,  aoTaps: 9,  lanternShadow: false },
    low:    { scale: 0.75, msaa: 0, shadow: 1024, taps: 7,  dof: false, vol: 0.25, volSteps: 12, ao: 0.34, aoTaps: 7,  lanternShadow: false },
  },
};
