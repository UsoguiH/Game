# طريق الظل / Road of Shadows

A playable prototype inside the Lantern of the Drowned Canyon world: one continuous journey, no levels.
The courier's head is a lantern, so each pillar ahead throws a shadow away from him. Press as you reach it to go in one side and fly out the other.
Leaps last whole beats of a synthesised song (100 BPM), so pressing on the beat is pressing on time. Nothing kills; a late press thins the music.

- Move: WASD / arrows / stick, left side of a touch screen. Press: Space, mouse, pad button, right side of a touch screen. Hold on the great column.
- Order: stairs, falling pillars, rafts, great column, night chain, the sleeping island, the crown, over the edge to the gate.

`src/` is a fork of the Lantern engine; new parts are `09f`, `09y`, `11l` (song), `11m` (glow), `11n` (whale), `11p` (the leap).

    node road/tools/build.mjs                          # writes road/index.html
    NM=<node_modules> node road/tools/play.cjs out 1 1280 720 low none       # bot plays it all; skill 0..1
    NM=<node_modules> node road/tools/play.cjs out 1 1280 720 low 2@.6,ride@.5,last@9   # pictures
    NM=<node_modules> node road/tools/hands.cjs keys   # real key / touch events (keys|touch [live])
    node road/tools/check-song.cjs out.wav             # song loudness and build

## Speed

Quality is a ladder of six steps (`01-config.js`). `audition()` picks the first step behind the curtain by timing real pictures, and `watch()` steps down at any
point of the road if frames get slow. Steps change sizes and loop counts only, never a shader. `?q=high|medium|low|lite|tiny|least` fixes a step.

    node road/tools/passes.cjs medium 640 360          # cost of each pass
    node road/tools/cost.cjs road/index.html medium,lite   # cost of a full HD picture per step
    node road/tools/perf.cjs                           # step cost, first key press, draws and triangles
    node road/tools/governor.cjs                       # the ladder against made-up devices
