# Saltbell

A one-on-one sword-duel game for the browser. Three.js and WebGL 2, TypeScript, Vite.

**Stage 5 of 10: final characters, with the fight rebuilt around swipes, dodges, a shield and health bars.** Both fighters are closed in full helmets and plate, with moving cloth, a mane, wet metal and light behind the visors. "Look test" on the title screen, or `#look` in the address, shows the figure, the helmet and each layer of the picture. Add `?box` to the address for the old grey box, which also takes over if the models cannot be loaded.

    npm install
    npm run dev      # play at the address it prints
    npm test         # combat rules, gestures, the enemy's choices and over 1,500 simulated duels, clip timing and planted feet
    npm run build    # static files in dist/

## Controls

| | Mouse and keys | Touch | Gamepad |
|---|---|---|---|
| Attack | drag, or arrow keys | swipe | right stick flick |
| Parry | drag against the blade's path as it lands | swipe against it | right stick against it |
| Dodge | A / D | tap a corner arrow | left stick or D-pad |
| Block | hold right button, or Space | hold the shield | LB |
| Great blow (left orb full) | R | tap the left orb | Y |
| Cold tide (right orb full) | Q, then draw a V; Q again draws it for you | tap the right orb, then draw a V | B, B again |
| Crossed blades | click or Space, fast | tap, fast | A |
| Pause | Esc or P | pause button | Start |

`` ` `` or Tune on the pause sheet opens the debug panel: live state, timing of your last answer, practice switches and every number in `src/tuning.ts`.

## The fight

- He attacks in strings of one to four blows. **Parry** each one with a swipe against its path, in the last 170 ms (260 ms with easier parries), **dodge** it, or **block** it.
- A sweep has to be dodged to the side it is travelling to, away from where it comes from. Overhead and rising blows can be dodged either way.
- The shield starts with 25 points: a light blow costs 5, a heavy one 10. They do not come back in a duel, and a blow that finds too few breaks it.
- Every answer costs him balance: parry 21, dodge 18, block 10, of 100. At zero he is dazed for 3.3 seconds, and only then do swipes cut deep. ← → ↓ and ← → ↑ ↓ (or mirrored) end in a leaping blow, and every cut sets him smouldering.
- Cuts at his guard are blocked. A cut into his wind-up only scratches him.
- Five cuts to one side loosen the plate there, and the next leaping blow tears it off. That side then takes more damage.
- **Great blow** (left orb): full at the start, refilled by blows given and taken. It stuns him and cannot be interrupted. **Cold tide** (right orb): refills in 30 seconds.
- **Crossed blades:** some blows come down and stay. Tap to push him off and he is open; fail and he hits you. A dodge avoids it.

## The Netwarden

His attacks are in `src/ai/netwarden.ts`, how he thinks is in `src/ai/warden.ts`, and his numbers are the `enemy` and `warden` groups in `src/tuning.ts`.

- **Phase 1** always opens with the same three short strings. **Phase 2**, from 70% health: blows that hang before they fall, three and four in a row. **Phase 3**, from 35%: feints, less waiting. Each phase starts with him driving his pole into the sand.
- **Habits.** From your last eight actions: parry a lot and he feints; swipe early and he hangs; dodge a lot and his strings get longer; hide behind the shield and he hits harder.
- **Distance.** He drifts in and out. Strings that end in a heavy sweep come from far.
- He stops every cut thrown at his guard, and it makes him attack sooner.

`src/ai/play.ts` plays whole duels without a picture. The tests hold the balance: careful play wins in about a minute; mashing, one repeated cut, endless dodging or hiding behind the shield does not.

## Motion

The rules own the clock; the picture follows it.

1. **Clips.** 68 clips, 60 fps, listed in `ASSETS_NEEDED.md`. `render/cues.ts` turns the state of the fight into clips and a time inside them, so the contact frame of a clip always falls on the frame the rules call contact.
2. **Layers.** Lower and upper body are separate `AnimationMixer` actions with 80 to 150 ms cross-fades (`render/layers.ts`).
3. **Feet.** A foot is planted in the world and only moves by stepping (`render/planter.ts`). Two-bone IK carries the hip, knee and rolling heel.
4. **Hands and blade.** The shaft leads and both hands are fitted to it. It is run through the hands until the tip reaches its target, brought onto the other weapon for parries, blocks and clashes, and held off both bodies the rest of the time (`render/actor.ts`).
5. **Coat and net.** Ten chains of cloth points for the coat, which collide with the legs, and nine for the Netwarden's cape, which collide with his body and drag on the sand (`render/skirt.ts`).
6. **Camera.** The arena is a render seen from one place, so the camera stays there and the pair is turned instead: 19° in the fight, so the player stands near with his back to us, and further for crossed blades, seen over his shoulder through a long lens.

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
- `src/fx/`: sparks, salt, trails; `flares.ts` draws the streaks, rays and rings of light as flat cards in one shader
- `src/ui/hud.ts`: bars, orbs, shield, words and numbers of the fight
- `src/audio/`, `src/ui/`, `src/core/`: sound, interface, loop and input
- `ASSETS_NEEDED.md`: what replaces each placeholder
