# Oath of the Seventh Wind

A one-on-one sword duel for the browser. This is **Phase 6, the final duel and the ending**. The Red Wadi (Phase 4) leads over a dark walk to the Glass Sea, where the hero meets the Seventh Wind, the master who taught him. After the ending the road begins again with other weather and a faster rhythm. Phase 5 (Arena 2 and the Hush) was skipped at the user's request and is still to be built; the main menu, the settings, the display and the powers came after Phase 6.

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

| Draw a power (when its symbol hangs in the air) | draw the symbol | the same |
| Use the power button: calls a symbol, or the Sandstorm when that is full | tap the star | F (R: the Sandstorm at once) |
| Press at the right moment | tap | click, Space or Enter |

An action asked for a little too early is kept for 120 ms.

## Main menu

Continue, New Game+ (after the ending has been seen), New Game, each place directly, Options (language, lightning, attack direction, graphics) and Credits. Arrows or W and S, Enter, Escape; or mouse; or touch. Every line has its own weather.

The background is a sand desert, modelled and path-traced for this place by `tools/dunes.py` and `tools/menu.py` in Blender: dunes with sharp crests and slip faces, and wind ripples that fork and join as real ones do. The saif with its gold inscription «الريح السابعة» and the amulet stand in it. Everything is rendered twice, under the sky and under a low sun, together with how far away it is. `src/menu.js` mixes and colours the two lights, bends the picture a little as the view sways, and adds shadows of clouds, sand that runs over the ground and blows off the crests, glinting grains, haze and live cloth, in front of a photographed sky.

## Display and powers

The display was designed anew for this game. It follows one rule (Hick's law: the fewer things to choose from, the faster the answer): **only what matters now is shown**.

- **Two blades** grow out of the sign of seven winds: gold is the player's life, red the opponent's. The last blow stays white for a moment and drains away.
- **One button for all powers.** Its rim fills in three parts, the thin line outside is the Sandstorm. It rings and glows when a power is ready.
- **When a blow is coming**, everything steps back except the answers that work: from the left only the left arrow is lit, from the right only the right one, from above both. A ring closes beside the opponent on the side the blow comes from; inside its gold band is the moment to answer. It can be hidden in Options.
- **Powers**: a symbol appears when there is power and nobody is attacking. Draw it, then press each time the ring closes into the gold band, one ring after another and each a little faster. **Fire** (3 ninths of the rim) strikes three times, **Shock** (4) strikes and goes on hurting, **Heal** (3) gives health back. The **Sandstorm** needs no drawing. One number counts the damage together.

Every moment is answered at once, to the ear, the hand and the eye:

| | Heard | Felt (phones that can) | Seen |
|---|---|---|---|
| A power is ready | two bells and a drum | two short pulses | the button blooms, gold light at the edge |
| A symbol appears / is drawn rightly | a low bowl / drum and rising bells | pulses | the world slows; a burst of light, the camera pushes in |
| The ring closes | air that swells up to the moment | | |
| **Perfect** | a bell that climbs a step of the Hijaz scale with every perfect moment in a row, and a drum | a strong double pulse | a held frame, a camera push, rays, a golden edge, PERFECT ×2, ×3 … |
| Good | a dry click | a light tap | a small ring |
| Missed | a dull thud | a long buzz | the ring breaks, a red edge, the camera jolts |
| All perfect | a chord and a deep drum | a long roll | slow motion |

Parries and steps are answered in the same way. "Lightning: Soft" and the system's reduced-motion setting soften the flashes. All of it is synthesised in `src/sound.js`.

## How an exchange is decided

- **Parry**: a swipe within 45 degrees of the direct answer, in the last 180 ms before the blades meet. In the last 70 ms it is a **perfect parry**: far more posture taken, slow motion and one mark of breath. Too early, or with a blade swung less than half a second ago, it only softens the blow. A thrust is beaten to either side.
- Opponents attack from only three sides, as the player sees them: **above, left and right**.
- **Step**: from the left, step left; from the right, step right; from above, step either way. The wrong way is hit.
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

Address options: `?lang=ar` or `?lang=en`, `?q=low`, `?q=medium` or `?q=high`, `?story=0` (straight into the fight), `?duel=1` or `?duel=3` (the wadi or the sea).

## The final duel

- **The Glass Sea**: two centimetres of still water that mirror the sky and both men, standing stones, a storm wall on one side and a burning sunset on the other. Steps, falling men and rain make rings.
- **The spear**: longer reach, held in both hands. He begins cuts that he does not finish. At half of his health the shaft breaks and he fights with both halves; he steps aside when the player only repeats cuts, and his falling cut can send a wall of water.
- **Lightning** in two or three uneven pulses with real shadows; thunder follows by distance. "Lightning: Soft" in Options, or the system's reduced-motion setting, softens it.
- **Ending**: seven winds rise from the water and the storm clears to morning. The hero learns the **Seventh Step**: with one breath, step aside at the last moment and the opponent stands open.
- The main menu offers both places directly.

## Layout

| Path | Content |
|---|---|
| `src/config.js` | every light, camera and quality value |
| `src/glsl.js` | the lighting model: sun shadows, baked light, material patches |
| `src/post.js` | the image pipeline |
| `src/arena.js` | the wadi, scatter, tent cloth, ground memory |
| `src/sea.js` | the Glass Sea: mirror, rings, spray, rain, lightning, stones |
| `src/fighter.js`, `cast.js`, `cloth.js` | skinning, pose solver, the three fighters, cloth |
| `src/poses.js` | the key poses of all cuts, parries, guard and charge |
| `src/motion.js` | joins the poses: timing chain from hip to blade, way of the steel round the body, elbow and wrist planning, feet that hold the ground |
| `src/duel.js` | the referee, Noon's decisions, and the point where steel meets steel or body |
| `src/story.js`, `mood.js`, `stage.js` | title, introduction, defeat, dawn and victory; light and weather; the shrine and the sand drift |
| `src/menu.js`, `list.js` | the main menu: its scene, its lines |
| `src/hud.js`, `brush.js` | the display: the two blades, the power button, buckler, arrows; its letters, glows and the closing ring |
| `src/magic.js`, `recog.js` | the powers, the attack mark and the row of perfect moments; reading a drawn symbol |
| `src/text.js`, `words.js`, `save.js` | all words in English and Arabic; how they are shown; progress |
| `src/music.js` | low strings, frame drum, reed flute and oud, played live and following the duel |
| `src/impact.js` | sparks, scraps, contact light, the falling buckler |
| `src/input.js`, `sound.js` | swipe, mouse and keys; all sound is synthesised, from the speed of the blades and models of struck metal |
| `src/moves.js` | plays the motion clips |
| `tools/rig.py` | the 65-joint skeleton of both fighters, and packing of the clips |
| `tools/` | offline: models and bakes the fighters (Blender as a Python module), the arena and its light (Embree), packs textures, builds the page |

## Assets and licences

All third-party material is CC0 except the fonts (SIL Open Font License, texts in `licences/`), Three.js (MIT) and the shapes of the drawn symbols from the Sand Duel pack, which the project's owner supplied. The armour, weapons, clothing cuts, terrain, cliffs, tower, wheels, trees and tents were modelled by the scripts in `tools/`.

| Source | Used for |
|---|---|
| [MakeHuman](http://www.makehumancommunity.org) base mesh, default weights, body targets | the bodies under the armour |
| [Universal Animation Library 2](https://quaternius.com) by Quaternius, CC0 1.0 | the 65-joint skeleton of both fighters and the clips `Idle_Shield_Loop`, `Sword_Regular_A`, `Sword_Regular_A_Rec`, `Sword_Block`. Its grey mannequin is not in this project |
| [Poly Haven](https://polyhaven.com) HDRI `harties_cliff_view` | sky and sky light (sun removed and placed again by us) |
| Poly Haven HDRIs `cedar_bridge_sunset_1`, `the_sky_is_on_fire`, `umhlanga_sunrise` | the storm sky and the morning sky of the Glass Sea |
| Poly Haven HDRI `kloppenheim_06_puresky` | the sky behind the main menu and the light on its sand and steel |
| Sand Duel handoff pack | the shapes of the three symbols, the reading of a drawn stroke, and the numbers of the powers |
| Cinzel, Aref Ruqaa (Arabic; also on the blade), Cabin, El Messiri | lettering |
| Poly Haven models `rock_face_01`, `rock_face_02`, `namaqualand_boulder_02` to `06`, `namaqualand_stones_01`, `namaqualand_rocks_01`, `dry_branches_medium_01`, `dead_tree_trunk` | scanned rock, stones, dead wood |
| Poly Haven textures `sandy_gravel_02`, `gravelly_sand`, `cliff_side`, `rock_face_03`, `weathered_planks` | ground, rock and wood surfaces |
| Poly Haven textures `brown_leather`, `fabric_leather_01`, `fabric_leather_02` | leather, inside the fighter bakes |
| [Three.js](https://threejs.org) 0.170.0 (MIT) | renderer |

The hero's cuts, steps, guard and parries are our own key poses on that skeleton; the library has no directional cuts. Its clips can still be played from the hidden panel.

The critique log is in `CRITIQUE.md`.
