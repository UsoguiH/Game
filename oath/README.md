# Oath of the Seventh Wind

A one-on-one sword duel for the browser. This is **Phase 2, the swing**: the hero cuts, steps, guards and parries in Arena 1 (the Red Wadi). The opponent stands in guard and follows on foot; he does not attack and cannot be hit yet.

## Run

`python3 -m http.server` in this folder, then open the address it prints. Needs WebGL 2 and an internet connection for Three.js 0.170.0 (pinned, from jsDelivr). `tools/build.py` makes one self-contained page.

## Controls

| | Touch | Mouse and keys |
|---|---|---|
| Cut, in 8 directions at the angle of the swipe; a longer swipe opens the arc | swipe | drag |
| Heavy cut | hold still for half a second, then swipe | the same, or Shift and drag |
| Sidestep | tap the left or right edge | A / D or the arrows, or click an edge |
| Guard | second finger, or hold low in the middle | Space |
| Parry pose | swipe while guarding | drag while holding Space |

An action asked for a little too early is kept for 120 ms.

F1, or a tap with four fingers, opens the hidden panel: slow motion, a player for every hero move with its timing, quality, camera, tone curve, exposure, dust, wetness, snow and damage on the armour, haze, switches for the main effects, and three test motions for the hero (idle, cut, block). `?q=high|medium|low` forces a quality level.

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
| `src/input.js`, `sound.js` | swipe, mouse and keys; sound made from the speed of the blade |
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
