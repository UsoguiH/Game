# Assets needed

Made assets are listed further down, with the licence of everything they came from. Only use assets whose licence allows commercial use, and record the licence here when one arrives.

| Placeholder now | Final asset | Size and format | Needed by |
|---|---|---|---|
| `ivara_*` and `warden_*` are modelled in scripts and baked to 4K maps | A hand sculpt over the same shapes: hammer marks, dents and finer wear on the helmets and plate | 60k to 90k triangles each, 4K and 2K texture sets | Optional |
| One detail level for each fighter | Lighter versions for phones, with a simpler net and a thinner mane | up to 45k triangles each, 2K textures | Stage 10 |
| Most fighting clips are hand-keyed in `blender/animate.py` | Staff or polearm motion capture, cleaned by hand, under a licence that allows commercial use | glTF, 60 fps, same skeleton and clip names | Optional |
| Glaive and gaff pole, built in the character script | Finer weapons with chips, scratches and engraving | up to 8k triangles each, 2K textures | Optional |
| Flat-shaded salt chips; dripping water drawn as streaks | Water sheet, splash and salt flipbooks | 2048 px atlas, KTX2, 8 x 8 frames | Stage 6 |
| Synthesised effects, `audio/sound.ts` | Swing, contact, material and tail layers; footsteps; ambience | 48 kHz, 24-bit WAV masters, 3 to 5 takes each | Stage 6 |
| Synthesised bell | 4 tuned bell notes per arena | 48 kHz WAV | Stage 6 |
| None | Score in layers: cello, bowed metal, percussion, alto | loopable stems at one tempo | Stage 6 |
| 8-bit WebP renders and textures, `public/look/` | The same pictures as KTX2 (about a quarter of the graphics memory) | 4096 px and 2048 px KTX2 | Stage 10 |

## Made assets

| Asset | Made from | Licence of the sources |
|---|---|---|
| The Ribs: renders, geometry, light map | `blender/arena_ribs.py`. Timbers, planks, sand, nets, chain and bell are built in the script | Own work |
| Wrecks, barrels in The Ribs | Poly Haven: dutch_ship_large_01, dutch_ship_medium, wooden_barrels_01 | CC0 |
| Surface photographs | Poly Haven: rough_wood, weathered_planks, coast_sand_01, damp_beach_sand_02, rusty_metal_02, coral_ground_02, rough_linen, denim_fabric, fabric_leather_01, fabric_leather_02 | CC0 |
| Cloud pattern in the sky | Poly Haven: qwantani_dusk_2_puresky, recoloured | CC0 |
| Player (`ivara_*`) and the Netwarden (`warden_*`) | `blender/ivara.py`, `helms.py`, `armour.py`. The body under the clothes is the MakeHuman base mesh; helmets, plate, clothes, net, rope, chain, coral, weapons and mane are built in the scripts | MakeHuman assets CC0; rest own work |
| Lettering in the fight | Saira Stencil One, by the Saira Stencil Project Authors, npm `@fontsource/saira-stencil-one` | SIL Open Font License 1.1 |

## Clips

All in `public/look/clips.glb`, 60 fps, written by `blender/animate.py`. Contact is the frame in which the blade meets its target.

- **Hand-keyed** clips are own work.
- **CMU** clips start from the Carnegie Mellon University Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), created with funding from NSF EIA-0196217. It may be copied, changed and used in commercial products; the motion data itself may not be resold. The takes are retargeted, smoothed, looped and mixed with keyed poses here.

| Clip | Player: length, contact | Opponent: length, contact | Source |
|---|---|---|---|
| guard | 8.00 s loop | 8.00 s loop | CMU 139_02 (standing sway) + hand-keyed / CMU 140_06 (standing sway) + hand-keyed |
| weak | 8.00 s loop | 8.00 s loop | as guard |
| cut_left | 0.81 s, frame 9 | 1.45 s, frame 39 | hand-keyed |
| recoil_left | 0.86 s | 0.86 s | hand-keyed |
| parry_left | 0.56 s | 0.56 s | hand-keyed |
| hit_left | 0.60 s | 0.60 s | hand-keyed |
| cut_right | 0.81 s, frame 9 | 1.45 s, frame 39 | hand-keyed |
| recoil_right | 0.86 s | 0.86 s | hand-keyed |
| parry_right | 0.56 s | 0.56 s | hand-keyed |
| hit_right | 0.60 s | 0.60 s | hand-keyed |
| cut_up | 0.81 s, frame 9 | 1.45 s, frame 39 | hand-keyed |
| recoil_up | 0.86 s | 0.86 s | hand-keyed |
| parry_up | 0.56 s | 0.56 s | hand-keyed |
| hit_up | 0.60 s | 0.60 s | hand-keyed |
| cut_down | 0.81 s, frame 9 | 1.45 s, frame 39 | hand-keyed |
| recoil_down | 0.86 s | 0.86 s | hand-keyed |
| parry_down | 0.56 s | 0.56 s | hand-keyed |
| hit_down | 0.60 s | 0.60 s | hand-keyed |
| brace | 2.00 s loop | 2.00 s loop | hand-keyed |
| step_left | 0.46 s | 0.46 s | hand-keyed |
| step_right | 0.46 s | 0.46 s | hand-keyed |
| stagger | 2.20 s | 2.20 s | CMU 137_15 (loss of balance) + hand-keyed |
| rouse | none | 1.20 s, frame 29 | hand-keyed |
| clash | 2.00 s loop | 2.00 s loop | hand-keyed |
| clash_drive | 2.00 s loop | 2.00 s loop | hand-keyed |
| clash_yield | 2.00 s loop | 2.00 s loop | hand-keyed |
| finish_centre | 2.60 s, frame 19 | 2.60 s, frame 19 | hand-keyed |
| finish_left | 2.60 s, frame 19 | 2.60 s, frame 19 | hand-keyed |
| finish_right | 2.60 s, frame 19 | 2.60 s, frame 19 | hand-keyed |
| fall | 2.60 s | 2.60 s | hand-keyed |
| heavy_left |  | 2.13 s, frame 59 | hand-keyed |
| heavy_right |  | 2.13 s, frame 59 | hand-keyed |
| heavy_up |  | 2.13 s, frame 59 | hand-keyed |
| heavy_down |  | 2.13 s, frame 59 | hand-keyed |
| ring | 0.92 s, frame 16 |  | hand-keyed |
| leap | 1.06 s, frame 19 |  | hand-keyed |
| cast | 1.04 s, frame 19 |  | hand-keyed |
| dodge_left | 0.74 s |  | hand-keyed |
| dodge_right | 0.74 s |  | hand-keyed |
