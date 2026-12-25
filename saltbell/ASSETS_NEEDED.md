# Assets needed

The duel still uses grey-box placeholders. The look test uses the made assets listed at the end. Only use assets whose licence allows commercial use, and record the licence here when one arrives.

| Placeholder now | Final asset | Size and format | Needed by |
|---|---|---|---|
| Procedural poses, `render/pose.ts` | Motion clips: guard, 4 cuts, 4 parries, brace, step x2, stagger, clash, hook, ring, 3 finishers, hits x4 | glTF, 60 fps, one skeleton per fighter; list length, contact frame and licence | Stage 3 |
| Capsule mannequin, warden | The Netwarden, with 3 removable plates | 60k to 90k triangles, 4K and 2K texture sets | Stage 5 |
| Look-test figure of Ivara: one still pose, no skeleton, no face morphs, 4K set | Ivara Senn, rigged, with coat layers and face morphs | 60k to 90k triangles, 4K and 2K texture sets | Stage 5 |
| Box blade on a cylinder | Boarding glaive and gaff pole | up to 8k triangles each, 2K textures | Stage 5 |
| Flat-shaded salt chips | Water sheet and salt flipbooks | 2048 px atlas, KTX2, 8 x 8 frames | Stage 6 |
| Synthesised effects, `audio/sound.ts` | Swing, contact, material and tail layers; footsteps; ambience | 48 kHz, 24-bit WAV masters, 3 to 5 takes each | Stage 6 |
| Synthesised bell | 4 tuned bell notes per arena | 48 kHz WAV | Stage 6 |
| None | Score in layers: cello, bowed metal, percussion, alto | loopable stems at one tempo | Stage 6 |
| 8-bit WebP renders and textures, `public/look/` | The same pictures as KTX2 (about a quarter of the graphics memory) | 4096 px and 2048 px KTX2 | Stage 10 |

## Made for Stage 2

| Asset | Made from | Licence of the sources |
|---|---|---|
| The Ribs: renders, geometry, light map | `blender/arena_ribs.py`. Timbers, planks, sand, nets, chain and bell are built in the script | Own work |
| Wrecks, barrels in The Ribs | Poly Haven: dutch_ship_large_01, dutch_ship_medium, wooden_barrels_01 | CC0 |
| Surface photographs | Poly Haven: rough_wood, weathered_planks, coast_sand_01, damp_beach_sand_02, rusty_metal_02, rough_linen, denim_fabric, fabric_leather_01, fabric_leather_02 | CC0 |
| Cloud pattern in the sky | Poly Haven: qwantani_dusk_2_puresky, recoloured | CC0 |
| Ivara, look-test version | `blender/ivara.py`. Body and head shape from the MakeHuman base mesh and targets; clothes, collar, rope, glaive, hair and skin colour are built in the script | MakeHuman assets CC0; rest own work |
