# ظلين (Two shadows)

Playable prototype of a physics puzzle platformer. Throw a gold and a blue lantern around a stone idol: it casts two
shadows, and the two shadows are one door. Whatever goes in one comes out of the other at the same speed.

One new thing per level: the door, falling for speed, shadow size (crate), a swinging idol, fireballs, a wall that only
speed breaks, and a boss you beat with its own fire. Green brass never takes a door.

- Keys: A/D or arrows, Space to jump, left mouse gold, right mouse blue (hold to preview, slows time in the air), R restart.
- Touch: left/right/jump buttons, tap to throw; the colour alternates, the round button swaps it.

`sim.js` is the whole game without a picture (tuning in `T`), `levels.js` the levels with a worked solution each,
`game.js` the look, sound and input. `node tools/check.mjs` plays every solution through the real physics and checks that
running and jumping alone never wins.

Run: `npx serve .` (three.js 0.180.0 loads from jsDelivr).
