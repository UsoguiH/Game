# Saltbell

A one-on-one sword-duel game for the browser. Three.js and WebGL 2, TypeScript, Vite.

**Stage 5 of 10: final characters.** Both fighters are closed in full helmets and plate, with moving cloth, a mane, wet metal and light behind the visors. "Look test" on the title screen, or `#look` in the address, shows the figure, the helmet and each layer of the picture. Add `?box` to the address for the old grey box, which also takes over if the models cannot be loaded.

    npm install
    npm run dev      # play at the address it prints
    npm test         # combat rules, gestures the enemy's choices and over 1,500 simulated duels, clip timing and planted feet
    npm run build    # static files in dist/

## Controls

| | Mouse and keys | Touch | Gamepad |
|---|---|---|---|
| Cut | drag, or arrow keys | swipe | right stick flick |
| Parry | drag against the blade's path | swipe against it | right stick against it |
| Brace | right button, or Space | two fingers | LB |
| Step | A / D | tap the left or right edge | left stick + A |
| Hook a loose plate | hold still, then drag down, or E | hold still, then swipe down | RT |
| Ring at four notes | draw a circle, or R | draw a circle | LB + RB |
| Clash | drag or hold a key against the push | drag | right stick |

`` ` `` or the Tune button opens the debug panel: live state, timing of your last answer, practice switches and every number in `src/tuning.ts`.

## Rules added to the design

The brief left these open. They came out of simulated duels, where button mashing won 97% of the time without them.

- An opposing swipe within 350 ms of contact is a parry. Anything else is a cut.
- A cut into a wind-up only glances: 40% damage, no footing loss, no interruption.
- The warden braces cuts thrown at a closed guard, and is likelier to parry them the more often you repeat a direction or attack a closed guard. After parrying it may answer at once, but never within 700 ms of its last string.
- Overhead and rising blows are cleared sideways, sweeps by distance. A step moves diagonally back, so it clears both if timed.
- Five cuts to one side loosen the plate there. Once hooked off, that side takes 35% more damage.

## The Netwarden

His attacks are in `src/ai/netwarden.ts`, how he thinks is in `src/ai/warden.ts`, and his numbers are the `enemy` and `warden` groups in `src/tuning.ts`.

- **Phase 1** slow single sweeps from a distance, always opening with the same three. **Phase 2**, from 72% health: feints, blows that hang before they fall, two-part strings. **Phase 3**, from 40%: three-part strings, less waiting. Each phase starts with him driving his pole into the sand.
- **Habits.** From your last eight actions: parry a lot and he feints; swipe early and he hangs; step or guard a lot and his strings get longer; repeat a cut and he reads it.
- **Distance.** He drifts between 2.5 and 3.4 m. Long sweeps come from far, short ones from near.
- **Openings.** A sweep that hits nothing swings him round for longer, so stepping is worth as much as parrying. A blow caught on the guard leaves almost no opening.
- From phase 2 he sometimes slips a cut instead of blocking it.

`src/ai/play.ts` plays whole duels without a picture. The tests hold the balance: careful play wins, mashing, one repeated cut, or hiding behind the guard does not.

## Motion

The rules own the clock; the picture follows it.

1. **Clips.** 65 clips, 60 fps, listed in `ASSETS_NEEDED.md`. `render/cues.ts` turns the state of the fight into clips and a time inside them, so the contact frame of a clip always falls on the frame the rules call contact.
2. **Layers.** Lower and upper body are separate `AnimationMixer` actions with 80 to 150 ms cross-fades (`render/layers.ts`).
3. **Feet.** A foot is planted in the world and only moves by stepping (`render/planter.ts`). Two-bone IK carries the hip, knee and rolling heel.
4. **Hands and blade.** The shaft leads and both hands are fitted to it. It is run through the hands until the tip reaches its target, brought onto the other weapon for parries, blocks and clashes, and held off both bodies the rest of the time (`render/actor.ts`).
5. **Coat and net.** Ten chains of cloth points for the coat, which collide with the legs, and nine for the Netwarden's cape, which collide with his body and drag on the sand (`render/skirt.ts`).
6. **Clash.** A hard cut to a long lens. The arena is a render seen from one place, so the camera stays there and the pair is turned side on to it instead.

## Look test

Buttons switch between the duel camera, the whole figure and the helmet. "Layers" turns each effect on and off, sets fog and exposure, and shows frame time and draw calls.

How the picture is made, in order:

1. **Arena.** `public/look/ribs.glb` (simplified geometry) wears Cycles renders projected from the duel camera and one camera 1.15 m to each side. Sun and sky are separate renders, so a fighter's live shadow removes only sunlight. Nets and ropes are live geometry; the render holds their shadows.
2. **Sun.** Two depth maps from one light: the arena once, the fighters every frame. The fog, the arena and the fighter all read both.
3. **Fighters.** One material: normal, roughness and metal maps, seawater running down the plate, light through canvas, a rim that vanishes in shadow, a lantern, and the fire in each helmet, which also lights the metal and the fog around it. There is no face to read, so that fire flares with effort and gutters with pain. The mane bends in its own shader. Sparks, vapour and dripping water are one draw call (`fx/aura.ts`).
4. **Post.** Linear HDR, contact shadow at half size, fog at quarter size (24 steps, 12 on phones), motion blur, focus, bloom, AgX once, 3D grade, SMAA, grain.

Motion blur has two sources: the camera, from depth, and the fighters, from a half-size velocity buffer drawn with this frame's bones and the last frame's.

A screen held upright shows a square picture, because the arena render ends there.

### Rebuilding the assets

`blender/` holds the sources. It needs Blender 5.3 as a Python module (`bpy`), numpy, scipy, Pillow, OpenEXR, the MakeHuman data folder and the Poly Haven files named in `ASSETS_NEEDED.md`. Two environment variables point at the inputs and outputs: `SALTBELL_SRC` and `SALTBELL_OUT`.

    python blender/arena_ribs.py preview          # quick look
    python blender/arena_ribs.py low|env|sky|final|side [samples] [width]
    python blender/ivara.py preview|bake [size]   # run from a folder holding src/mh (MakeHuman) and assets/t (textures)
    SALTBELL_WHO=warden python blender/ivara.py bake 4096          # the Netwarden, same script
    python blender/helms.py ivara|warden <folder>                  # quick look at one helmet
    SALTBELL_MOCAP=<CMU folder> python blender/animate.py <output folder>/clips.npz
    python blender/pack.py arena ivara warden clips               # writes public/look
    blender/compress.sh <output folder> ribs ivara warden clips   # Meshopt models

## Code

- `src/tuning.ts`: every combat number
- `src/combat/`: rules only, no Three.js, tested; `bot.ts` is the simulated player
- `src/ai/`: the Netwarden's attack list, choices, footwork and habit memory; `play.ts` runs whole duels for the tests
- `src/look/`: the finished picture, used by the duel and the look test: projected arena, fighter materials, light maps, fog and post
- `src/render/`: fighters in motion, camera; `mannequin.ts`, `pose.ts` and `arena.ts` are the old grey box
- `blender/`: arena, character (`ivara.py`, with `helms.py` and `armour.py`), animation and packing scripts
- `src/fx/`, `src/audio/`, `src/ui/`, `src/core/`: picture, effects, sound, interface, loop and input
- `ASSETS_NEEDED.md`: what replaces each placeholder
