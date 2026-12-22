# جمرة (Jamra)

A playable prototype of a game idea, built on a copy of *Lantern of the Drowned Canyon* (`UsoguiH/rebalance`, `lantern/`, commit f22ebea). The original is untouched.

**The idea in one line:** you strike the flame out of your own head, it lights whatever it meets, and it always comes back. Strike it again at the exact moment it arrives.

## One verb, four games

| | how the ember does it |
|---|---|
| Duels | machines strike it back; every clean hit is faster, brighter and one note higher, until the machine cannot keep up |
| Exploring | it reaches places you cannot, and what it lights stays lit |
| Puzzles (not built yet) | bounce it off bronze, route it through several lamps in one flight |
| Builds | seals change what the ember does, and they stack |

The story is the same verb. The machines are not villains: the city was drowned on purpose to put out a fire, and the last ember of that fire is the one you carry.

## What is in the prototype

One place (the Drowned Stair), nine lamps, four machines of two kinds, three waves, four seals, a sea that falls after every wave, an ending, then endless rounds. Your longest rally is kept in the browser.

Controls: WASD or stick to move; J, Enter, left click or the big button to strike; Space or the small button to roll. The stick chooses the target.

## Code

- `src/11m-ember.js` is the whole game: the ember, the machines' behaviour, sound, seals, waves. Timing windows and speeds are in `EM` at the top; waves in `FOES_A` and `WAVES`.
- The other files in `src/` are the original engine with small hooks (`01`, `09`, `11f`, `11k`, `13`, `00-head`).
- `node tools/build.mjs` joins `src/` into `index.html`. three.js loads from cdn.jsdelivr.net. `?world` also loads the original's other four zones.
