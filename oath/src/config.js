// Every tunable value lives here.
export const CFG = {
  quality: {
    high:   { scale: 1.0,  shadow: 4096, fshadow: 2048, blocker: 9, pcf: 14, vol: 18, volScale: .5,  ao: 3, dof: 26, mb: 8, grass: 1.0,  stones: 1.0, contact: 12, pixelRatio: 2 },
    medium: { scale: 1.0, shadow: 2048, fshadow: 1536, blocker: 6, pcf: 9,  vol: 10, volScale: .34, ao: 2, dof: 16, mb: 5, grass: .65, stones: .7, contact: 8, pixelRatio: 1.5 },
    low:    { scale: .72, shadow: 1024, fshadow: 1024, blocker: 4, pcf: 5,  vol: 6,  volScale: .25, ao: 1, dof: 0,  mb: 0, grass: .35, stones: .45, contact: 5, pixelRatio: 1.5 },
  },
  arena1: {
    exposure: .92, tone: 'aces', white: [.93, 1.0, 1.24],
    env: .95, bounce: 1.52, fill: 1.35, sunAngle: .0135,          // penumbra: tan of the sun's (slightly hazy) disc
    fog: { density: .0034, height: 9, dust: .0095, dustHeight: 1.5, sky: [.58, .455, .36], sun: [1.50, 1.06, .68], g: .72, start: 7 },
    shaft: .55,
    bloom: { threshold: 2.6, knee: 1.2, strength: .055 },
    grade: { shadowTint: [.950, .995, 1.085], highTint: [1.03, 1.0, .955], sat: 1.04, contrast: 1.13, vignette: .26, grain: .022, sharpen: .30, lift: .0 },
    dof: { focusOn: 'noon', aperture: .0013, far: 1.6, max: 9, close: .011 },
    wind: { dir: [.86, 0, .51], speed: 5.2, gust: .75 },
  },
  // light and weather. el: height of the sun in degrees; sun, sky, amb: colour of sunlight, sky and reflected light against high noon; wind: m/s
  moods: {
    noon:   { el: 40, sun: [1, 1, 1], sky: [1, 1, 1], amb: [1, 1, 1], fogSky: [.58, .455, .36], fogSun: [1.50, 1.06, .68], fog: 1, dust: 1, exp: 1, wind: 5.2, gust: .75 },
    title:  { el: 36, sun: [1, .97, .92], sky: [1, .97, .93], amb: [1, .99, .97], fogSky: [.58, .455, .36], fogSun: [1.55, 1.05, .64], fog: 1.25, dust: 1.8, exp: 1, wind: 8.2, gust: .85 },
    low:    { el: 32, sun: [1.06, .86, .62], sky: [1, .86, .72], amb: [.98, .88, .80], fogSky: [.56, .41, .31], fogSun: [1.65, 1.02, .55], fog: 1.1, dust: 1.2, exp: 1.02, wind: 5.6, gust: .8 },
    storm:  { el: 29, sun: [1.0, .76, .50], sky: [.98, .78, .60], amb: [.98, .84, .74], fogSky: [.60, .40, .27], fogSun: [1.60, .98, .52], fog: 1.35, dust: 2.0, exp: 1.02, wind: 9.0, gust: .9 },
    gold:   { el: 25, sun: [1.08, .70, .38], sky: [1, .74, .52], amb: [.92, .76, .64], fogSky: [.56, .36, .25], fogSun: [1.70, .92, .42], fog: 1.15, dust: 1.6, exp: 1.06, wind: 8.0, gust: .9 },
    healed: { el: 24, sun: [1.12, .80, .50], sky: [1, .84, .68], amb: [1.0, .88, .78], fogSky: [.52, .42, .37], fogSun: [1.75, 1.08, .60], fog: .75, dust: .45, exp: 1.06, wind: .5, gust: .3 },
    buried: { el: 23, sun: [.92, .56, .30], sky: [.86, .60, .42], amb: [.78, .62, .54], fogSky: [.54, .33, .22], fogSun: [1.45, .76, .34], fog: 1.8, dust: 2.8, exp: 1.02, wind: 9.5, gust: .8 },
    dawn:   { el: 13, sun: [.78, .44, .29], sky: [.56, .54, .70], amb: [.56, .60, .76], fogSky: [.30, .31, .38], fogSun: [.95, .60, .44], fog: 1.2, dust: .6, exp: 1.42, wind: 1.5, gust: .5 },
  },
  shrine: { x: -5.5, z: 3.7, yaw: 2.25 },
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
  final: { turn: Math.PI, time: 3.0, radius: 3.45, height: 1.28, look: 1.05, down: .74, fov: 40 },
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
  // the second half begins at `at` percent health. wind: length of his draw-back, never under `least`; rest: pauses between attacks; chain: share of chained attacks
  phases: { at: 50, gap: 3.35, 1: { wind: 1, least: .54, rest: 1, chain: .30 }, 2: { wind: .90, least: .54, rest: .52, chain: .58 } },
  // the first duel: what he shows, how slowly, and how long before the blow time waits for the answer
  teach: { spare: 72, rest: .9, dmg: .35, floor: 40, tries: 3, hold: 5.5, rate: .035, at: { parry: .150, step: .36, guard: .20 }, list: [{ need: 'cut', max: 9 }, { need: 'parry', attack: 'reap', wind: 1.25 }, { need: 'step', attack: 'fall', wind: 1.30 }, { need: 'guard', attack: 'cleave', wind: 1.25 }] },
  // what the sword remembers of an attack it has fallen to: seconds more of warning, brightness of the glint, loudness of the breath, for each time (three at most)
  memory: { most: 3, wind: .035, glint: .42, breath: .35, dust: .30 },
  // three cuts in this order while he is open, for one breath
  technique: { cuts: ['L', 'R', 'D'], time: 1.15, dmg: 30, wall: { n: 46, speed: 7.5, reach: 6.5, spread: .42 } },
  // the camera in the scenes. p, q: where it stands at the start and at the end; l, m: what it looks at; each [whom, metres to the right, height, metres towards the other man]
  // whom: h hero, n Noon, m the middle between them, s the shrine. t.. is the same for a tall screen. d: seconds; f: lens; ap: how soft the distance is
  shots: {
    title:  { d: 30, lin: true, p: ['h', 1.20, 1.00, 1.80], q: ['h', 1.02, 1.06, 1.90], l: ['h', .50, 1.24, 0], f: 38, ap: .006, focus: ['h', 0, 1.5, .1], tp: ['h', .95, 1.00, 2.3], tq: ['h', .80, 1.04, 2.4], tl: ['h', 0, 1.42, 0], tf: 50 },
    reveal: { d: 3.9, arc: true, p: ['h', 1.20, 1.00, 1.80], q: ['h', 1.05, 1.32, -2.35], l: ['h', .50, 1.24, 0], m: ['n', -.55, 1.20, 0], f: [38, 36], ap: .004, focus: ['n', 0, 1.4, 0], tp: ['h', .95, 1.00, 2.3], tq: ['h', 1.05, 1.60, -2.7], tl: ['h', 0, 1.42, 0], tm: ['n', -.25, 1.05, 0], tf: [50, 46] },
    meet:   { d: 4.2, p: ['n', 1.10, 1.20, -1.95], q: ['n', .88, 1.42, -1.70], l: ['n', -.34, 1.34, 0], m: ['n', -.30, 1.56, 0], f: 36, ex: 1.32, ap: .009, focus: ['n', 0, 1.5, -.1], tp: ['n', .8, .9, -1.9], tq: ['n', .62, 1.28, -1.75], tl: ['n', 0, .95, 0], tm: ['n', 0, 1.45, 0], tf: 46 },
    honour: { d: 5, p: ['m', 6.3, 1.05, .30], q: ['m', 5.7, 1.16, -.75], l: ['m', 0, 1.15, 0], f: 36, ap: .003, tp: ['h', 2.2, 1.45, -3.4], tq: ['h', 2.1, 1.6, -3.1], tl: ['m', -.55, 1.1, 0], tf: 52 },
    fallen: { d: 7, p: ['h', 2.05, .62, .35], q: ['h', 1.72, .50, .55], l: ['h', 0, .30, .80], m: ['h', 0, .26, .82], f: 40, ap: .005, focus: ['h', 0, .2, .8], tp: ['h', 2.7, 1.0, -.2], tq: ['h', 2.4, .85, -.05], tl: ['h', 0, .40, .75], tf: 58 },
    dawn:   { d: 9.0, p: ['s', 2.30, .62, 1.10], q: ['s', 2.75, 1.05, 1.32], l: ['s', -.10, .56, .74], m: ['s', -.10, 1.04, .82], f: 42, ex: 1.12, ap: .004, focus: ['s', .1, .8, 1.2], tp: ['s', 3.1, .8, 1.5], tq: ['s', 3.5, 1.2, 1.7], tl: ['s', -.1, .80, .80], tm: ['s', -.1, 1.1, .85], tf: 50 },
    gift:   { d: 7, p: ['n', -1.62, .92, -1.42], q: ['n', -1.40, .86, -1.30], l: ['n', .05, .92, -.05], f: 36, ex: 1.2, ap: .008, focus: ['n', 0, 1.0, -.1], tp: ['n', -1.8, 1.0, -1.7], tq: ['n', -1.6, .95, -1.55], tl: ['n', 0, .9, -.05], tf: 48 },
    healed: { d: 10, p: ['m', -3.0, 1.5, -2.7], q: ['m', -4.1, 2.5, -3.9], l: ['m', .3, 1.30, .3], m: ['m', .3, 1.75, .6], f: 42, ap: .0016, focus: ['m', 0, 1, 0], tp: ['m', -2.8, 1.8, -3.4], tq: ['m', -3.6, 2.8, -4.6], tl: ['m', 0, 1.5, .2], tm: ['m', 0, 2.0, .4], tf: 54 },
  },
  story: { dist: 5.2, fallen: 1.6, beaten: 3.1 },
  swipe: { start: .038, minPx: 18, speed: .45, window: 130, tapPx: 12, tapTime: .26, edge: .27, low: .72, long: .42 },          // shares of the shorter side of the screen
  duel: { hero: [0.05, 0, 1.55], noon: [-0.10, 0, -1.75] },
};
