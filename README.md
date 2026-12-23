# Under Tallow Row

A third-person dungeon game in the browser. Fight goblins through Hall Six, The Sump and The Crest, take what they carry, sell it on Tallow Row, and spend the scrip on stats and gear. Then go deeper: the floors repeat, harder each time.

## Run it

There is no build step. Serve the folder and open it:

    python3 -m http.server 8000

Then visit http://localhost:8000. It needs WebGL 2.

## Controls

| | Keyboard and mouse | Touch | Gamepad |
|---|---|---|---|
| Move / run | WASD / Shift | left stick, push further to run | left stick / LT or L3 |
| Look | mouse | drag the right side | right stick |
| Strike / heavy | left / right click (J / K) | sword / hammer | X or RT / Y |
| Dodge | Space | round arrow | B |
| Repair glass | Q | lamp | RB |
| Use | E | USE | A |
| Pack / pause | I / Esc | top right | Back / Start |

Strike three times for a combo. Dodge just before a hit lands to slow time and make your next hits critical.

## The Row

- **Salvage** buys what you bring back.
- **Lamp Oil** trains glass (health), edge (damage), stamina and luck, and refills the lamp.
- **Valves** forges blades, guards and charms up to +9.

Dying costs 30% of your scrip. You keep your pack.

## Code

- `js/engine.js`: renderer, atmosphere, puddle reflections, post-processing
- `js/zones.js`, `js/kit.js`: the four places and the parts they are built from
- `js/chars.js`: rigs, animation blending, weapon arcs, cloth
- `js/game.js`: player, goblins, loot, camera, main loop
- `js/items.js`: items, prices, stats; tune the economy here
- `js/ui.js`, `css/game.css`: HUD and menus, sized in units of one pixel of the 1156-wide reference frame
- `tools/pack.py`: writes a copy of the game with its assets joined into a few files, for hosting
- the rest of `tools/`: the Blender scripts that made the characters and props, and the playtest bot. Their paths point at the machine they ran on, so edit those first.

## Portfolio

`portfolio/` is a separate site: an arcade cabinet or a robot that assembles itself and opens the projects. See `portfolio/README.md`.

## Credits

- Props and textures: Poly Haven, CC0
- Character base meshes: MakeHuman base data, CC0
- Animations: Quaternius Universal Animation Library, CC0
- three.js, MIT (`vendor/three.LICENSE`); `GLTFLoader.js` has one small local change, marked in the file
- Fonts: Big Shoulders and Alegreya Sans, SIL Open Font License
