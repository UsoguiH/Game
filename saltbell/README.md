# Saltbell

A one-on-one sword-duel game for the browser. Three.js and WebGL 2, TypeScript, Vite.

**Stage 2 of 10: look test.** The duel is still the Stage 1 grey box. "Look test" on the title screen, or `#look` in the address, shows the finished picture: one projected arena, one still fighter, sun, fog and the full post chain.

    npm install
    npm run dev      # play at the address it prints
    npm test         # combat rules, gestures and 800 simulated duels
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

## Look test

Buttons switch between the duel camera, the whole figure and the face. "Layers" turns each effect on and off, sets fog and exposure, and shows frame time and draw calls.

How the picture is made, in order:

1. **Arena.** `public/look/ribs.glb` (simplified geometry) wears Cycles renders projected from the duel camera and one camera 1.15 m to each side. Sun and sky are separate renders, so a fighter's live shadow removes only sunlight. Nets and ropes are live geometry; the render holds their shadows.
2. **Sun.** Two depth maps from one light: the arena once, the fighters every frame. The fog, the arena and the fighter all read both.
3. **Fighter.** One material: normal, roughness and metal maps, light bleed and a second highlight on skin, light through canvas, a rim that vanishes in shadow, and a lantern.
4. **Post.** Linear HDR, contact shadow at half size, fog at quarter size (24 steps, 12 on phones), motion blur, focus, bloom, AgX once, 3D grade, SMAA, grain.

Motion blur follows the camera only. Blur from moving bodies arrives with animation in Stage 3.

### Rebuilding the assets

`blender/` holds the sources. It needs Blender 5.3 as a Python module (`bpy`), numpy, scipy, Pillow, OpenEXR, the MakeHuman data folder and the Poly Haven files named in `ASSETS_NEEDED.md`. Two environment variables point at the inputs and outputs: `SALTBELL_SRC` and `SALTBELL_OUT`.

    python blender/arena_ribs.py preview          # quick look
    python blender/arena_ribs.py low|env|sky|final|side [samples] [width]
    python blender/ivara.py preview|bake [size]   # run from a folder holding src/mh (MakeHuman) and assets/t (textures)
    python blender/pack.py arena ivara            # writes public/look
    blender/compress.sh <output folder>           # Meshopt models

## Code

- `src/tuning.ts`: every combat number
- `src/combat/`: rules only, no Three.js, tested; `bot.ts` is the simulated player
- `src/ai/`: the warden's choices and habit memory
- `src/look/`: the look test: projected arena, fighter materials, light maps, fog and post
- `blender/`: arena, character and packing scripts
- `src/render/`, `src/fx/`, `src/audio/`, `src/ui/`, `src/core/`: picture, effects, sound, interface, loop and input
- `ASSETS_NEEDED.md`: what replaces each placeholder
