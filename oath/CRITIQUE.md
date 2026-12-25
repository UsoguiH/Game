# Phase 1 critique log

Every round: render the duel camera, one close shot of each fighter and a portrait frame, look at them, list the ten weakest things (worst first), fix, compare, undo what did not help. Frames are rendered in software (no GPU in the build machine), so they show the image, not the speed.

## Round 1 (looking at the first complete frame)
1. Pink, milky picture. The light buffer is warm orange, the tone curve and grey-pink haze throw it away.
2. The hero, a third of the frame, is out of focus.
3. Underexposed. The sun does not feel strong.
4. The cloak runs through the scarf and shoulder plates.
5. Hero blade and buckler front are black / inside out (faces turned inwards before the bake).
6. Dust on hems and legs is a smooth gradient, like spray paint; Noon's lower legs read as bare skin.
7. The ruined tower is a black hole.
8. The hero's sword cannot be seen from the duel camera.
9. Haze hides the gorge instead of giving it depth; cart wheels and tent cloth stand outside the frame.
10. The hero's index finger sticks out of the grip.

Result: kept. Tone curves compared on the same frame (AgX, ACES, Neutral): AgX pushed the orange light to pink, Neutral oversaturated the sand, ACES kept sand, steel and shadow closest to film. ACES chosen, with a mild camera white balance.

## Round 2
1. The hero is one dark mass from behind: no light bounced from the sand, cloak nearly black.
2. The loose end of the headwrap hangs like a plank.
3. Noon stands in front of a boulder of the same brown and brightness: no separation.
4. Noon's blade is seen edge-on, a thin line.
5. The fallen tower reads as a strange ring of blocks, not as a watchtower.
6. Pebbles are black specks spread like pepper.
7. Footprints look drawn: an outline, always the same shape.
8. Sky is a dull grey after the white balance.
9. Mid-distance sand is smooth, nothing breaks it.
10. Background blur is stronger than a real lens at this distance; rock loses its relief.

Result: kept. New tower, moved boulder, sand bounce on the fighters, blade turned to show its flat.

## Round 3 (close shots and zoomed inspection)
1. The cloak is a flat sheet with blocky holes; in the sun it turns sky blue instead of worn deep blue.
2. Black blotches on hips, strips and trousers: occlusion baked in the modelling pose is fully black where parts overlapped.
3. Noon's blade is a saturated blue, almost a light source.
4. Noon's waist cloth has large scalloped bites instead of rips.
5. The scroll case at the hero's hip looks like the hilt of a second sword; the scabbard sticks out too far.
6. The eye slit runs round to the back of the head.
7. Dust in the air is big flat discs.
8. Thin light outline round heads against the blurred background.
9. Headwrap and scarf look flat in the light: too much even fill.
10. Dust on the cloth is a pink cloud, not dirt.

Result: kept. Steel reads as steel, the cloak has folds and rips, black blotches gone.

## Round 4
1. The picture is slightly soft everywhere: focus falls off too fast on the hero and on the cliffs.
2. The far cliff on the right looks melted: relief without crisp layers.
3. Nothing between the lens and the hero; the depth starts at the hero.
4. Dust on the cloak is a camouflage pattern.
5. Inside of the cloak and collar gap are pure black.
6. The hero's left hand hangs open beside the buckler instead of gripping.
7. The loose end of the headwrap lies on the shoulder like a strap.
8. Sky at the top is pale.
9. The sun is bright but does not cut: contrast between lit sand and shadow could be stronger.
10. Lit edges of the fighters towards the sun are weak, so the hero's left side sinks into the background.

Result: kept, except the headwrap end: the wider ribbon looked worse than before, replaced in round 5. The cliffs are the clearest gain.

## Round 5
1. The loose end of the headwrap is a smooth tongue of cloth.
2. Noon's armour turned to grey gunmetal; it must be sun-bleached bronze. His blade is still blue.
3. Small round bumps on the hero's face cloth, and a black hole beside the temple.
4. Haze on the left is mustard yellow.
5. The sand close to the camera is smooth clay: no small stones, no grit where the fight happens.
6. Undyed trousers on the forward thigh are the brightest cloth on the hero and pull the eye.
7. The tent cloth and banner are flat colour with little wear.
8. The hero's skirt is one plain brown.
9. The far gap between the cliffs is empty.
10. No sign of wind on the ground in a still frame.

Result: kept. Bronze reads as bronze, two torn wrap ends show the wind, grit and small stones sit in the ring.

## Round 6
1. Portrait: the hero is cut in half by the left edge.
2. The hero's face cloth is smooth and boxy, like a bucket.
3. Still nothing between the lens and the hero.
4. Grit is too white and grey for this sand.
5. The hero's skirt is one plain brown surface in the middle of the frame.
6. Blade highlights are round, not stretched along the steel.
7. Reflections ignore where a fighter stands (no box projection).
8. Wetness, snow and damage do not exist as parameters, only dust.
9. Medium quality lowers the resolution before cheaper things.
10. The cloak has no border or detail to show its scale.

Result: kept: portrait framing, woven borders, folds in the face cloth, box-projected reflections, stretched blade highlights, wetness, snow and damage parameters, darker grit, quality order.
Undone: tall reeds in front of the lens (one stalk looked like a laser line), so the near layer is only drifting sand and dust. Repaired on the way: blades had become too bright and speckled; the smoothed veil let the head underneath show at the nose, so the veil was modelled again.

## Round 7 (measurements)
1. Lit to shadow on the sand measured 9.4 to 1. Bounce light raised, slight blue edge added: now 6.7 to 1 (target about 6).
2. Sand streams in a gust could not be seen in any frame. Made visible; they stay away in calm air.
3. Switching quality leaked about 22 textures each time. Fixed: the count is flat over six switches.
4. Eight simulated seconds: no broken cloth, breathing visible, no memory growth. Rotation to portrait works.

5. Live mode threw the cloth about: the first frame could get a negative time step, and the cloth assumed even frame times. Fixed and tested at 20, 60 and 144 frames a second and with random frame times.

Tone curve: ACES, AgX and Neutral were compared on the same frame (switch in the hidden panel). AgX turned the orange light pink, Neutral oversaturated the sand, ACES with a corrected white balance looked most like film.

## Still weak
- Out-of-focus foreground is only air: no object near the lens.
- Undersides of the hero's armour are quiet from the duel camera, because the sun is behind him.
- Noon's lower legs and boots are plain compared with his torso.
- A thin light line is left around heads in close shots.
- Real frame rate is not measured: this environment has no graphics card.
