// Every tunable value lives here.
export const CFG = {
  quality: {
    high:   { scale: 1.0,  shadow: 4096, fshadow: 2048, blocker: 9, pcf: 14, vol: 18, volScale: .5,  ao: 3, dof: 26, mb: 8, grass: 1.0,  stones: 1.0, contact: 12, pixelRatio: 2 },
    medium: { scale: 1.0, shadow: 2048, fshadow: 1536, blocker: 6, pcf: 9,  vol: 10, volScale: .34, ao: 2, dof: 16, mb: 5, grass: .65, stones: .7, contact: 8, pixelRatio: 1.5 },
    low:    { scale: .72, shadow: 1024, fshadow: 1024, blocker: 4, pcf: 5,  vol: 6,  volScale: .25, ao: 1, dof: 0,  mb: 0, grass: .35, stones: .45, contact: 5, pixelRatio: 1.5 },
  },
  arena1: {
    exposure: .92, tone: 'aces', white: [.93, 1.0, 1.24],
    env: .95, bounce: 1.52, fill: .96, sunAngle: .0135,          // penumbra: tan of the sun's (slightly hazy) disc
    fog: { density: .0034, height: 9, dust: .0095, dustHeight: 1.5, sky: [.58, .455, .36], sun: [1.50, 1.06, .68], g: .72, start: 7 },
    shaft: .55,
    bloom: { threshold: 2.6, knee: 1.2, strength: .055 },
    grade: { shadowTint: [.950, .995, 1.085], highTint: [1.03, 1.0, .955], sat: 1.04, contrast: 1.13, vignette: .26, grain: .022, sharpen: .30, lift: .0 },
    dof: { focusOn: 'noon', aperture: .0013, far: 1.6, max: 9, close: .011 },
    wind: { dir: [.86, 0, .51], speed: 5.2, gust: .75 },
  },
  camera: { near: { side: 1.15, back: -.42, hero: .34, look: -.30, rate: 1.9 }, fov: 40, back: 2.75, side: 2.08, height: 1.85, lookSide: .02, lookHeight: 1.08, portrait: { fov: 50, back: 3.5, side: 2.05, height: 2.35, lookHeight: 1.04, lookSide: -.27 } },
  // the hero's sword: seconds from the first frame of the swipe
  hero: {
    buffer: .12, blade: .83, steel: [.13, .90],          // the part of the blade that can meet something, from the hilt
    cut:   { peak: .125, contact: .255, follow: .385, settle: .50, cancel: .37, end: .92, rush: 1.85, drag: 2.1 },
    heavy: { peak: .27, contact: .42, follow: .585, settle: .76, cancel: .62, end: 1.30, rush: 2.1, drag: 2.2 },
    chain: { weight: .055, hip: .048, chest: .026, shoulder: .012, wrist: .034 },          // how far each part of the body runs ahead of the blade
    draw: .046, lunge: .23, charge: { show: .18, draw: .34, full: .50 }, guard: { in: .13, out: .30 }, parry: { meet: .095, beat: .050, hold: .23, cancel: .24, end: .58 }, step: { dur: .44, dist: .78 },
    feet: { reach: .13, turn: .30, rest: .030, wait: .28, dur: .27, lift: .055 },
  },
  // Noon's sword. Times of his cuts come with each attack below
  noon: {
    buffer: .12, blade: 1.18, steel: [.20, 1.16], turn: 1.7, walk: .72, lunge: .20, draw: .05,
    cut: { peak: .62, contact: .82, follow: .99, settle: 1.13, cancel: 1.40, end: 1.95, rush: 2.3, drag: 2.0 }, heavy: { peak: .62, contact: .82, follow: .99, settle: 1.13, cancel: 1.40, end: 1.95, rush: 2.3, drag: 2.0 },
    chain: { weight: .070, hip: .062, chest: .036, shoulder: .016, wrist: .036 }, charge: { show: .2, draw: .4, full: .6 }, guard: { in: .15, out: .35 }, parry: { meet: .12, beat: .06, hold: .27, cancel: .34, end: .78 }, step: { dur: .5, dist: .6 },
    feet: { reach: .10, turn: .26, rest: .045, wait: .60, dur: .34, lift: .055 },
  },
  // ---- the exchange. Times in seconds, distances in metres, health and posture out of 100
  fight: {
    start: 3.5, far: 2.95, near: 2.55, clash: 2.02, body: 1.62, closest: 1.72,          // how far apart they circle, attack from, meet blade to blade, blade to body
    parry: { window: .180, perfect: .070, look: .340, angle: 45, least: .065, calm: .50 },          // look: a swipe against the blade this early is still meant as a parry, but comes too soon
    dodge: { side: .36, lock: .07 },          // sideways way that is enough; how long before the strike he stops following
    guard: { up: .07, push: .34 },
    regen: { wait: 1.7, hero: 9, noon: 5.5 },
    hero: { early: .45, breakTime: 1.25 },
    open: 2.5, hesitate: 1.55,          // length of an opening, and how long he lets the player wait in it
    gain: { parry: 20, perfect: 42, blocked: 3, blockedHeavy: 15, punish: 13, dodge: 4 },          // posture taken from Noon
    dmg: { cut: 5, heavy: 9, open: 9, openHeavy: 16, varied: 1.35, same: .55, trade: 2 },          // health taken from Noon
    patience: 2,          // cuts into his guard before he answers with a counter
  },
  // ---- what a blow feels like. stop: the picture holds its breath; slow: [seconds, speed]; kick: camera; light: strength of the flash; push: camera goes in; shake: phone
  impact: {
    light: { time: .085, power: 13, steel: [1, .84, .62], bronze: [1, .70, .40], iron: [.92, .90, .86] },
    parry:   { stop: .085, kick: .75, sparks: 1.7, light: 1.0, push: .10, shake: 28 },
    perfect: { stop: .110, slow: [.25, .28], kick: .55, sparks: 3.0, light: 1.7, push: .42, shake: [18, 30, 60] },
    early:   { stop: .070, kick: 1.0, sparks: .55, light: .55, shake: 45 },
    block:   { stop: .080, kick: 1.35, sparks: .9, light: .6, shake: 55 },
    guarded: { stop: .070, kick: .55, sparks: 1.1, light: .75, shake: 18 },
    hitLight:{ stop: .070, kick: .60, light: .25, shake: 20 },
    hitHeavy:{ stop: .105, kick: 1.25, light: .4, shake: 45 },
    hero:    { stop: .095, kick: 1.9, light: .2, shake: [60, 25, 40] },
    break:   { stop: .110, slow: [.55, .38], kick: 1.1, push: .30, shake: [40, 40, 90] },
    final:   { stop: .110, slow: [2.6, .20], kick: 1.0, light: .9, shake: [50, 40, 140] },
  },
  // the camera of the last blow: half a circle round both, near and low
  final: { turn: Math.PI, time: 3.0, radius: 3.45, height: 1.28, look: 1.05, down: .52, fov: 40 },
  opening: { back: -.42, side: -.10, height: -.40, look: -.10, fov: -2 },
  // step: 'both', 'left', 'right' (the side that avoids it) or none. wind: draw-back until the strike breaks loose, strike: until contact
  attacks: {
    fall:   { cut: 'D',  wind: .74, strike: .20, step: 'both',  dmg: 24, posture: 26, buckler: 17, weight: 1.15, aim: .13 },
    reap:   { cut: 'L',  wind: .70, strike: .20, step: '',      dmg: 20, posture: 22, buckler: 14, weight: 1 },
    turn:   { cut: 'R',  wind: .66, strike: .20, step: '',      dmg: 18, posture: 20, buckler: 13, weight: .95 },
    cleave: { cut: 'DL', wind: .72, strike: .20, step: 'left',  dmg: 22, posture: 24, buckler: 15, weight: 1.1 },
    back:   { cut: 'DR', wind: .66, strike: .20, step: 'right', dmg: 20, posture: 22, buckler: 14, weight: 1 },
    rise:   { cut: 'UL', wind: .64, strike: .20, step: 'right', dmg: 18, posture: 20, buckler: 13, weight: .9 },
    thrust: { thrust: true, reach: .06, wind: .62, strike: .17, step: 'both', dmg: 22, posture: 14, buckler: 10, weight: .8 },
  },
  chains: [['reap', 'turn'], ['cleave', 'back', 'fall'], ['rise', 'fall']],
  chainWind: .54,
  swipe: { start: .038, minPx: 18, speed: .45, window: 130, tapPx: 12, tapTime: .26, edge: .27, low: .72, long: .42 },          // shares of the shorter side of the screen
  duel: { hero: [0.05, 0, 1.55], noon: [-0.10, 0, -1.75] },
};
