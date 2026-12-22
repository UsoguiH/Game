# الظل أرض (shade)

A light and shadow puzzle adventure. Plant the lantern, walk on the shadows it throws, call it back.

- Run: `python3 -m http.server` in this folder. three.js loads from jsdelivr.
- Keys: WASD or arrows, E or Space to plant and call, Z undo, R restart. Touch: drag to walk, round button to plant and call.
- `rules.js` is the whole logic. `levels.js` holds the chambers.
- `node tools/solve.mjs` proves every chamber can be solved and shows how many spots work. `node tools/find.mjs two|fire|last <seed> <seconds>` searches for new chambers.
- `game.js` draws it. The road shader repeats the maths in `rules.js`; change both together.
