# Oath of the Seventh Wind

A one-on-one sword duel for the browser. This is **Phase 4, the full first duel**: a live title screen, a skippable introduction, lessons inside the fight, two halves, a defeat at dawn by a shrine, and a victory in which Noon gives up his technique. Arena 1 (the Red Wadi) and one opponent; Arena 2, menus and settings come later.

## Run

`python3 -m http.server` in this folder, then open the address it prints. Needs WebGL 2 and an internet connection for Three.js 0.170.0 (pinned, from jsDelivr). `tools/build.py` makes one self-contained page.

## Controls

| | Touch | Mouse and keys |
|---|---|---|
| Cut, in 8 directions at the angle of the swipe; a longer swipe opens the arc | swipe | drag |
| Heavy cut | hold still for half a second, then swipe | the same, or Shift and drag |
| Sidestep | tap the left or right edge | A / D or the arrows, or click an edge |
| Guard | second finger, or hold low in the middle | Space |
| Parry | swipe against the incoming blade, from the opposite side, as it arrives | drag against it (also while holding Space) |

An action asked for a little too early is kept for 120 ms.

## How an exchange is decided

- **Parry**: a swipe within 45 degrees of the direct answer, in the last 180 ms before the blades meet. In the last 70 ms it is a **perfect parry**: far more posture taken, slow motion and one mark of breath. Too early, or with a blade swung less than half a second ago, it only softens the blow. A thrust is beaten to either side.
- **Step**: avoids falling cuts and thrusts. Level cuts reach whoever steps the wrong way.
- **Guard**: always holds, but the buckler dents and in the end breaks for the rest of the duel.
- When Noon's posture breaks he stands open for 2.5 seconds. Cuts from changing directions do more than the same cut again. He recovers sooner if the player waits.
- Outcomes come from the data of the attack and the time of the input, in fixed steps of 1/120 s; the bodies are then led so that the steel meets at one point.

F1, or a tap with four fingers, opens the hidden panel: slow motion, a player for every hero move and every attack of Noon with its timing, a bar that shows the parry windows, an assist line, a switch for Noon's thinking, quality, camera, tone curve, exposure, dust, wetness, snow and damage on the armour, haze, switches for the main effects, and three test motions for the hero (idle, cut, block). `?q=high|medium|low` forces a quality level.

## The duel around the exchange

- **Lessons**, in the first duel only: Noon waits, then attacks slowly and shows each answer once: cut, parry, step, guard. The world holds its breath until the player answers. Whoever fights well is not held up.
- **Second half**, at half of his health: another stance, a dust storm, a lower sun, more music.
- **Defeat**: the wind covers the hero with sand and he wakes at dawn beside a shrine. Attacks he has already seen are then warned of a little more clearly, up to three times.
- **Victory**: the weather heals and Noon gives the **Noon Cut**. While he stands open, cut left, right, then down: it costs one breath.
- Progress is kept in the browser under `oath.save`; without storage the game still runs.

Address options: `?lang=ar` or `?lang=en`, `?q=low`, `?q=medium` or `?q=high`, `?story=0` (straight into the fight).

## Layout

| Path | Content |
|---|---|
| `src/config.js` | every light, camera and quality value |
| `src/glsl.js` | the lighting model: sun shadows, baked light, material patches |
| `src/post.js` | the image pipeline |
| `src/arena.js` | the wadi, scatter, tent cloth, ground memory |
| `src/fighter.js`, `cast.js`, `cloth.js` | skinning, pose solver, the two fighters, cloth |
| `src/poses.js` | the key poses of all cuts, parries, guard and charge |
| `src/motion.js` | joins the poses: timing chain from hip to blade, way of the steel round the body, elbow and wrist planning, feet that hold the ground |
| `src/duel.js` | the referee, Noon's decisions, and the point where steel meets steel or body |
| `src/story.js`, `mood.js`, `stage.js` | title, introduction, defeat, dawn and victory; light and weather; the shrine and the sand drift |
| `src/text.js`, `words.js`, `save.js` | all words in English and Arabic; how they are shown; progress |
| `src/music.js` | low strings, frame drum, reed flute and oud, played live and following the duel |
| `src/impact.js`, `hud.js` | sparks, scraps, contact light, the falling buckler; the thin display |
| `src/input.js`, `sound.js` | swipe, mouse and keys; all sound is synthesised, from the speed of the blades and models of struck metal |
| `src/moves.js` | plays the motion clips |
| `tools/rig.py` | the 65-joint skeleton of both fighters, and packing of the clips |
| `tools/` | offline: models and bakes the fighters (Blender as a Python module), the arena and its light (Embree), packs textures, builds the page |

## Assets and licences

All third-party material is CC0. The armour, weapons, clothing cuts, terrain, cliffs, tower, wheels, trees and tents were modelled by the scripts in `tools/`.

| Source | Used for |
|---|---|
| [MakeHuman](http://www.makehumancommunity.org) base mesh, default weights, body targets | the bodies under the armour |
| [Universal Animation Library 2](https://quaternius.com) by Quaternius, CC0 1.0 | the 65-joint skeleton of both fighters and the clips `Idle_Shield_Loop`, `Sword_Regular_A`, `Sword_Regular_A_Rec`, `Sword_Block`. Its grey mannequin is not in this project |
| [Poly Haven](https://polyhaven.com) HDRI `harties_cliff_view` | sky and sky light (sun removed and placed again by us) |
| Poly Haven models `rock_face_01`, `rock_face_02`, `namaqualand_boulder_02` to `06`, `namaqualand_stones_01`, `namaqualand_rocks_01`, `dry_branches_medium_01`, `dead_tree_trunk` | scanned rock, stones, dead wood |
| Poly Haven textures `sandy_gravel_02`, `gravelly_sand`, `cliff_side`, `rock_face_03`, `weathered_planks` | ground, rock and wood surfaces |
| Poly Haven textures `brown_leather`, `fabric_leather_01`, `fabric_leather_02` | leather, inside the fighter bakes |
| [Three.js](https://threejs.org) 0.170.0 (MIT) | renderer |

The hero's cuts, steps, guard and parries are our own key poses on that skeleton; the library has no directional cuts. Its clips can still be played from the hidden panel.

The critique log is in `CRITIQUE.md`.
