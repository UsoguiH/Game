# Saltbell

A one-on-one sword-duel game for the browser. Three.js and WebGL 2, TypeScript, Vite.

**Stage 1 of 10: grey-box duel.** Capsule figures, placeholder sound, one practice warden.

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

## Code

- `src/tuning.ts`: every combat number
- `src/combat/`: rules only, no Three.js, tested; `bot.ts` is the simulated player
- `src/ai/`: the warden's choices and habit memory
- `src/render/`, `src/fx/`, `src/audio/`, `src/ui/`, `src/core/`: picture, effects, sound, interface, loop and input
- `ASSETS_NEEDED.md`: what replaces each placeholder
