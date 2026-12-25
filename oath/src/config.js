// Every tunable value lives here.
export const CFG = {
  quality: {
    high:   { scale: 1.0,  shadow: 4096, fshadow: 2048, blocker: 9, pcf: 14, vol: 18, volScale: .5,  ao: 3, dof: 26, mb: 8, grass: 1.0,  stones: 1.0, contact: 12, pixelRatio: 2 },
    medium: { scale: .85, shadow: 2048, fshadow: 1536, blocker: 6, pcf: 9,  vol: 10, volScale: .34, ao: 2, dof: 16, mb: 5, grass: .65, stones: .7, contact: 8, pixelRatio: 1.75 },
    low:    { scale: .66, shadow: 1024, fshadow: 1024, blocker: 4, pcf: 5,  vol: 6,  volScale: .25, ao: 1, dof: 0,  mb: 0, grass: .35, stones: .45, contact: 5, pixelRatio: 1.5 },
  },
  arena1: {
    exposure: .92, tone: 'aces', white: [.93, 1.0, 1.24],
    env: .95, bounce: 1.0, fill: 1.55, sunAngle: .0135,          // penumbra: tan of the sun's (slightly hazy) disc
    fog: { density: .0034, height: 9, dust: .0095, dustHeight: 1.5, sky: [.62, .455, .33], sun: [1.75, 1.10, .60], g: .72, start: 7 },
    shaft: .55,
    bloom: { threshold: 2.6, knee: 1.2, strength: .055 },
    grade: { shadowTint: [.965, .995, 1.045], highTint: [1.03, 1.0, .955], sat: 1.04, contrast: 1.07, vignette: .26, grain: .022, sharpen: .22, lift: .0 },
    dof: { focusOn: 'noon', aperture: .0022, far: 1.5, max: 9, close: .011 },
    wind: { dir: [.86, 0, .51], speed: 5.2, gust: .75 },
  },
  camera: { fov: 40, back: 2.75, side: 1.16, height: 1.54, lookSide: .04, lookHeight: 1.13, portrait: { fov: 50, back: 3.0, side: .98, height: 1.92, lookHeight: 1.02, lookSide: .36 } },
  duel: { hero: [0.05, 0, 1.55], noon: [-0.10, 0, -1.75] },
};
