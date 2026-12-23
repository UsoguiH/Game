// =====================================================================
// 1. CONFIG: every lighting and image value lives here
// =====================================================================
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';

const CONFIG = {
  seed: 7,
  camera: { fov: 24, pitch: 38, yaw: 45, dist: 31, target: [0.5, 1.9, -4.1] },
  move: { run: 2.95, accel: 13, brake: 17, pivot: .17 },                 // m/s, m/s2, seconds
  follow: { dist: 23.5, pitch: 38, fx: .15, fy: .85, fz: -.65, ahead: 1.15 },
  fight: {                                                                // seconds, metres, points of light
    swing: [[.090, .070, .180], [.070, .070, .180], [.180, .080, .320]],  // anticipation, strike, recovery
    step: [.18, .18, .46], damage: [1, 1, 2], reach: .84, link: .55, buffer: .150,
    roll: { time: .380, safe: [.040, .260], dist: 2.15 },
    stop: [.067, .067, .083, .083], flash: 1, light: 5, rebuild: 16,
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
    A: { lit: { ambient: { ground: '#D98A5A', groundI: .13 }, grade: { exposure: 1.03 } } },
    // N: the night of the chain. W: the swimmer wakes. M: the crown at first light. S: over the edge of the world
    N: { sun: { color: '#7FA6E4', intensity: 1.55, cloud: .10 }, ambient: { sky: '#3A4C9C', skyI: .50, ground: '#2A2350', groundI: .16, env: .26, envK: '#7C88C8', bounce: .7 }, fog: { warm: '#4C4A80', cool: '#1E2450', density: .0115, mist: .03, inscatter: .5 }, water: { shallow: '#1F6E8E', deep: '#0A1A3C', clarity: .55, glint: 1.3 }, lantern: { intensity: 6.2, radius: 7.0 }, bloom: { strength: .22 }, grade: { lift: '#232A5C', liftI: .07, gain: '#BFD4FF', gainI: .40, exposure: 1.18, saturation: 1.08 } },
    W: { sun: { color: '#9CC0FF', intensity: 2.5, cloud: .06 }, ambient: { sky: '#4460B0', skyI: .62, ground: '#3A3468', groundI: .16, env: .34, envK: '#93A4E0', bounce: .8 }, fog: { warm: '#5C64A0', cool: '#26306A', density: .0090, mist: .03, inscatter: .6 }, water: { shallow: '#2C90A8', deep: '#0C244C', clarity: .62, glint: 1.6 }, lantern: { intensity: 6.0, radius: 7.0 }, bloom: { strength: .22 }, grade: { lift: '#26346C', liftI: .06, gain: '#CFE0FF', gainI: .36, exposure: 1.12, saturation: 1.10 } },
    M: { sun: { color: '#FFA874', intensity: 4.3, cloud: .06 }, ambient: { sky: '#7C78C4', skyI: .70, ground: '#D9785A', groundI: .13, env: .32, bounce: .85 }, fog: { warm: '#F2A084', cool: '#5E5490', density: .0105, mist: .04, inscatter: .85 }, water: { shallow: '#4FB8B5', deep: '#20406C', clarity: .62, glint: 1.7 }, lantern: { intensity: 5.0, radius: 6.5 }, bloom: { strength: .22 }, grade: { lift: '#4A3C74', liftI: .06, gain: '#FFD2A8', gainI: .38, exposure: 1.06, saturation: 1.12 } },
    S: { sun: { color: '#FFB27C', intensity: 4.6, cloud: .04 }, ambient: { sky: '#6E86CC', skyI: .74, ground: '#D9805A', groundI: .13, env: .34, bounce: .85 }, fog: { warm: '#FFAE84', cool: '#54609C', density: .0082, mist: .02, inscatter: .95 }, water: { shallow: '#4FC3B5', deep: '#1C4A70', clarity: .62, glint: 1.5 }, lantern: { intensity: 5.4, radius: 7.5 }, bloom: { strength: .24 }, grade: { lift: '#3C4480', liftI: .05, gain: '#FFD9B0', gainI: .36, exposure: 1.08, saturation: 1.12 } },
  },
  // six steps from sharpest to lightest. Only sizes and loop counts change between them, so moving along the ladder never compiles a shader.
  // px: most pixels drawn; cap: most pixels per screen pixel; taps: shadow samples; steps: reflection march on the water; detail: fine stone layer
  quality: {
    high:   { px: 3.0e6, cap: 1.5, msaa: 2, shadow: 2048, taps: 14, steps: 26, detail: 1, dof: true,  vol: 0.33, ao: 0.5 },
    medium: { px: 1.8e6, cap: 1.0, msaa: 0, shadow: 2048, taps: 8,  steps: 16, detail: 1, dof: true,  vol: 0.33, ao: 0.5 },
    low:    { px: 1.1e6, cap: 1.0, msaa: 0, shadow: 1536, taps: 5,  steps: 11, detail: 1, dof: false, vol: 0.25, ao: 0.34 },
    lite:   { px: 0.72e6, cap: 1.0, msaa: 0, shadow: 1024, taps: 3, steps: 8,  detail: 0, dof: false, vol: 0, ao: 0 },
    tiny:   { px: 0.44e6, cap: 1.0, msaa: 0, shadow: 1024, taps: 1, steps: 5,  detail: 0, dof: false, vol: 0, ao: 0 },
    least:  { px: 0.26e6, cap: 1.0, msaa: 0, shadow: 1024, taps: 1, steps: 0,  detail: 0, dof: false, vol: 0, ao: 0 },
  },
};
