# Oath of the Seventh Wind

A one-on-one sword duel for the browser. This is **Phase 1, one photograph**: Arena 1 (the Red Wadi) with both fighters in guard. There is no gameplay yet.

## Run

`python3 -m http.server` in this folder, then open the address it prints. Needs WebGL 2 and an internet connection for Three.js 0.170.0 (pinned, from jsDelivr). `tools/build.py` makes one self-contained page.

F1, or a tap with four fingers, opens the hidden panel: quality, camera, tone curve, exposure, dust, wetness, snow and damage on the armour, haze, switches for the main effects, and three test motions for the hero (idle, cut, block). `?q=high|medium|low` forces a quality level.

## Layout

| Path | Content |
|---|---|
| `src/config.js` | every light, camera and quality value |
| `src/glsl.js` | the lighting model: sun shadows, baked light, material patches |
| `src/post.js` | the image pipeline |
| `src/arena.js` | the wadi, scatter, tent cloth, ground memory |
| `src/fighter.js`, `cast.js`, `cloth.js` | skinning, pose solver, the two fighters, cloth |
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

The critique log of this phase is in `CRITIQUE.md`.
