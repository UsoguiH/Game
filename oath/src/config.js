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
  camera: { fov: 40, back: 2.75, side: 1.34, height: 1.74, lookSide: .02, lookHeight: 1.08, portrait: { fov: 50, back: 3.3, side: 1.0, height: 1.95, lookHeight: 1.04, lookSide: -.22 } },
  // the hero's sword: seconds from the first frame of the swipe
  hero: {
    buffer: .12, blade: .83,
    cut:   { peak: .125, contact: .255, follow: .385, settle: .50, cancel: .37, end: .92, rush: 1.85, drag: 2.1 },
    heavy: { peak: .27, contact: .42, follow: .585, settle: .76, cancel: .62, end: 1.30, rush: 2.1, drag: 2.2 },
    chain: { weight: .055, hip: .048, chest: .026, shoulder: .012, wrist: .034 },          // how far each part of the body runs ahead of the blade
    draw: .046, lunge: .23, charge: { show: .18, draw: .34, full: .50 }, guard: { in: .13, out: .30 }, parry: { meet: .095, beat: .050, hold: .23, cancel: .24, end: .58 }, step: { dur: .44, dist: .78 },
    feet: { reach: .13, turn: .30, rest: .030, wait: .28, dur: .27, lift: .055 },
  },
  noon: { feet: { reach: .10, turn: .26, rest: .045, wait: .60, dur: .34, lift: .055 }, walk: .68, turn: 1.6 },
  swipe: { start: .038, minPx: 18, speed: .45, window: 130, tapPx: 12, tapTime: .26, edge: .27, low: .72, long: .42 },          // shares of the shorter side of the screen
  duel: { hero: [0.05, 0, 1.55], noon: [-0.10, 0, -1.75] },
};
