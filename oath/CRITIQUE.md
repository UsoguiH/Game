# Critique log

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

## Round 8 (after review: the points scored 7, and the new skeleton)
Fixed first:
1. Hero's left hand was an open claw beside the buckler. Now a closed fist round the grip bar; the buckler has a real forearm strap and moves with the arm.
2. Flaw above the eye slit gone. At the far temple one could see through the slit to the rock: a dark lining now closes it.
3. Noon's lower legs: greaves with a keel, rolled bands and raised chevrons, knee plates, lames over the foot. His belt no longer looks melted.
4. Jagged sword edge: smaller nicks, calmer edge. The blade is a clean line at 1080p.
5. The light line around heads no longer shows in the close shots.

New skeleton: both fighters use the 65 joints of Universal Animation Library 2 (same names and parents), with our own bone lengths. Helpers for forearm twist, plates and weapons hang on it. The mannequin is not in the project.

Found while playing `Idle_Shield_Loop`, `Sword_Regular_A` (and its recovery) and `Sword_Block`, all fixed:
- The front knee bent the wrong way in the lunge (ankle 119 degrees, now 68 at most).
- The face wrap melted when he looked over his shoulder. It now rides rigidly on the head, and a look stops at 65 degrees (the clip asks for 97).
- Skirt and cloak floated up like a hoop, trousers came through the tunic, shoulder blades and scabbard came through the cloak, hip plates flew up. Collision shapes were fitted to the measured clothing.
- The scabbard dug into the ground in the low lunge.

Measured at 60 steps a second: planted feet drift 0.0 mm, no invalid numbers, no memory growth; also stable at 20, 144 and random frame rates.

## Still weak
- In the fastest frames of the cut (about 0.2 to 0.3 s) the front of the tunic falls between the legs and trouser shows through it, and the ends of the head wrap can touch the head by about 2 cm.
- The guard in the duel picture is still our own pose on the new skeleton, not a library clip.
- Out-of-focus foreground is only air: no object near the lens.
- Undersides of the hero's armour are quiet from the duel camera, because the sun is behind him.
- Real frame rate is not measured: this environment has no graphics card.

# Phase 2: the swing

Every cut was looked at as a strip of frames from the front and from the game camera, and measured without drawing: wrist and forearm angles, blade against body, feet against ground, for 8 cuts, 8 heavy cuts, 8 parries, guard, charge, steps and all 64 pairs of cuts.

## Found and fixed
1. Wrists bent up to 170 degrees and forearms flipped over in one frame. The arm was planned one moment at a time and ran into its own limits. It is now planned along the whole movement.
2. The blade passed through head, chest, thigh and buckler arm between two cuts, because it avoided a standing body and not the leaning one.
3. The back foot slid when the hips went forward. It is now drawn up at contact; measured slide is 0.0 mm at 20, 60, 144 and random frames per second.
4. The thumb stood off the hilt and the fingers did not follow its slant.
5. The upper edge of the cloak opened into black teeth. It is now a folded collar.
6. From the game camera the blade could not be seen at the moment of the cut. Camera moved higher and to the sword side, lit edge of the wake made clearer.
7. The first swipe after loading was lost under the fading title, and short flicks were lost on slow phones.
8. The opponent walked faster than his feet.
9. The lit edge of the wake broke into dashes when the blade's plane was seen edge-on, and nearly vanished in flat cuts. It is now its own line that always faces the camera.

## Still weak
- Three heavy cuts (up, up-right, down-left) brush a thigh by 1 to 2.5 cm; the trousers hide it. Up after down-right touches the back thigh by 3 cm.
- The hero is still dark from behind against the sun.
- From the game camera the hero's body hides the blade in the first part of the up-right and down-left cuts.
- Sound was built and connected but never heard; speed was never measured on a real graphics card or phone.

# Phase 3: the exchange

Every attack was measured against every answer (59 cases), looked at from the game camera on a wide and on a tall screen, and played by simple bots.

## Found and fixed
1. Blades were up to 50 cm apart at contact, because they were meant to meet when Noon's blade already pointed at the man. They now meet earlier on the arc; parrying blades touch within 2 mm.
2. Sparks were drawn facing away from the camera and could not be seen; the flash burned out the ground.
3. At close range, and in portrait, the hero hid Noon's weapon. The share of the blade that is hidden during a wind-up was measured and the camera moved: at most 6 percent on a wide screen; on a tall one 16 percent in the rising cut, 10 in the turning cut and 4 or less in the others.
4. A blow on the buckler folded Noon's arm into his own shoulder and turned the forearm over. The blade now lies across the buckler.
5. Noon's left wrist bent back up to 178 degrees; in his attacks it now stays under 110.
6. The thrust came out behind the hero, and the light trail of a cut was drawn on through his body.
7. In the second duel Noon never attacked, because his feet were still locked from his fall.
8. Random swiping won one duel in three. A blade that has just been swung can no longer parry cleanly: random swiping then lost 20 of 20.
9. Sparks started up to 19 cm away from the blades, because their place was worked out before the last correction of the arms. They now wait for it: within 2 mm of both blades in every parry and every cut into his guard, and within 10 mm of the blade on the buckler, at 24 to 144 frames per second.
10. At 30 frames per second that last correction could be skipped altogether. It no longer depends on the frame rate.

## Measured
- Bots: perfect parry, plain parry and stepping won all duels; a player with human errors won 3 of 4 and ran out of time in one. Doing nothing, guarding only, answering wrongly, attacking only and random swiping lost all.
- Parry windows agree to within 10 ms at 30, 60, 144 and uneven frames per second. Planted feet slide 0.0 mm. Memory is flat over 105 seconds of fighting.
- Sound: 13 kinds, 3 to 6 variations each, peaks below full scale. The posture break and the last blow lie low and will be weaker on a phone speaker.

## Still weak
- When Noon blocks a falling cut his left forearm still turns over quickly in one frame; in the fall his right wrist reaches 137 degrees and the blade brushes his own shoulder by 2 cm.
- After a perfect parry Noon's front foot reaches 3 to 5 cm short of its place for a moment.
- In a parry from the game camera the crossing of the blades is often behind the hero's head; sparks and light show it, the steel itself less.
- After a blocked cut the hero's cape stands up above his head for about half a second.
- A level cut that catches a hero who steps the wrong way shows its scraps about 8 cm from the blade.
- The hero is dark from behind against the sun.
- The cracking of the buckler and the last blow have 3 sound variations, not 6.
- Nobody has heard the sound, and speed was never measured on a real graphics card or phone.

# Phase 4: the full first duel

The whole story was played by scripts from the title to victory and to defeat, looked at on a wide and a tall screen, in English and Arabic.

## Found and fixed
1. A forearm of the hero spun through 107 degrees in one step after an upper-right cut, and Noon's upper left arm through 180 when he blocked a falling cut. The arm solver lost its side when the elbow bent far. The largest step left is 37 degrees.
2. The cape stood up above the hero's head after a blocked cut. It now stays at the shoulders.
3. Defeat played the victory scene, because the signal did not say who had fallen.
4. The sand over the fallen hero was invisible (its triangles faced down).
5. The Noon Cut made two small puffs instead of a wall of sand.
6. Random swiping could win while Noon was still teaching. He now interrupts it, and his health cannot fall below 72 in the lessons.
7. The introduction showed the salute with one man half out of the picture. Both now stand in it.
8. The lesson marks for stepping and guarding were too faint to see on sand.
9. The fighters' shaded side was too dark; the light thrown back by the ground was raised.

## Measured
- Lessons answered well, answered by random swiping, a won duel and two lost duels in a row all run through in the right order; progress is saved.
- Bots over both halves, 2 duels each: perfect parry, stepping and a player with human errors won all; random swiping lost all.
- Parry windows agree to within 10 ms at 30, 60, 144 and uneven frames per second.
- Title, first touch, sound start and skipping work with mouse, with touch in portrait, and with storage refused; no errors.
- Memory flat over 90 seconds of fighting. The single file is 33.9 MB and needs only Three.js from outside.

## Still weak
- When Noon blocks a cut from the right, his arm is too short to bring the hilt to the wanted place by up to 21 cm. The hand stays on the hilt and the blades still meet, but the arm is stretched.
- In portrait the hero hides up to 16 percent of Noon's blade in the rising cut.
- In portrait, during the salute, Noon stands close to the right edge.
- In the fall Noon's right wrist reaches 137 degrees.
- The clearer warnings of known attacks were checked in the code and the save, not judged by eye.
- Two input tests (a second swipe far too early; a swipe while guarding) fail on the slow test machine because it delivers finger events late.
- Nobody has heard the sound or the music, and speed was never measured on a real graphics card or phone.

# Phase 6: the Glass Sea, the final duel and the ending

The road was played by scripts from the first duel to the ending and into the second round, and looked at on a wide and a tall screen, in English and Arabic.

## Found and fixed
1. The sun and the sky near it washed out to a pale grey. Haze and light shafts were lowered; the sunset now burns.
2. The first second of both victory scenes was black: the camera glided through the hero's body. It now cuts.
3. The master's wall of water never appeared, and then looked like sand. It is now mist and falling drops.
4. The mirrored lightning broke into dots. Its width now follows the size of the picture.
5. The hood was closed at the nape and showed the head inside. Modelled and baked again.
6. The master's left elbow jumped above his shoulder in the attack from the left.
7. The red skirt came through the long cloak.
8. The camera flew through empty space before the bow; it now cuts to both men.
9. The ending returned to the title while still on the sea.
10. Each change of place left one shape behind in memory.
11. The single file had grown to 41.9 MB. Its assets are now written in a denser way without loss: 38.7 MB.

## Measured
- The road runs in the right order, normally and with every scene skipped: first duel, gift, walk, sea, defeat, dawn, victory, ending, second round. Progress is saved.
- Bots, 2 duels each on both arenas: random swiping lost all, perfect parrying won all (60 frames a second; on the sea also at 30).
- Three attack directions: the right step misses and the wrong step is hit, for both opponents and both stances.
- Parry windows on the sea agree to within 10 ms at 30, 60, 144 and uneven frames per second.
- Blades and shafts meet within 3 mm; sparks start on the steel within 7 mm.
- Eight changes of place: textures and shaders steady, memory grows by about 0.2 MB a round trip.
- The single file starts and reaches the sea without errors and needs only Three.js from outside.

## Still weak
- The standing stones are plain and browner than they should be, and their mirror image is stepped at low quality.
- Against the sunset the master is close to a silhouette; his armour is hard to read from the duel camera.
- The hero's cape hangs as one large sheet in the close picture.
- Two touch tests (a second swipe far too early; a swipe while guarding) still fail on the slow test machine, as in Phase 4.
- The feints and the second round were not judged by a person for difficulty.
- Nobody has heard the sound or the music, and speed was never measured on a real graphics card or phone.

# The new main menu, the Sand Duel display, and the powers

The menu, the display and each power were looked at in pictures on wide, tall and very wide screens, in English and Arabic, and played by scripts.

## Found and fixed
1. The first menu used drawn grass and looked painted. It was replaced by layers that were modelled hair by hair and path-traced, under a photographed storm.
2. The wind folded the plumes into worms. Neighbours now lean together in long waves.
3. The blade ended in a notch, as if cut off above the sand. The sand is now piled against it.
4. The red cloth began in the air. It now comes out of a knot on the grip.
5. The far dunes were a blur. They are now sharp, and shadows of clouds pass over them.
6. On a tall screen the sword covered the list. The list now has the sky and the sword stands below it.
7. In the Arabic options the values were printed over the names.
8. Losing a duel stopped the game: a leftover from the removal of the old name label. Found by the script that plays the whole road.
9. The single file had grown to 40.5 MB. The models are now packed twice without loss: 39.6 MB.

## Measured
- The whole road runs in order, normally and with every scene skipped, with one defeat in it.
- Symbols drawn with a real mouse and with real touch: 18 of 18 read rightly, also shaky, squeezed or drawn backwards. A straight swipe while a symbol hangs is still a cut.
- Bots, 2 duels each on both arenas: random swiping lost all, perfect parrying won all. These bots do not use powers.
- Parry windows at 30, 60, 144 and uneven frames per second agree to within 10 ms.
- The menu costs about a seventeenth of a fight picture on the software renderer.
- The single file starts, goes from the menu into the fight without errors, and needs only Three.js from outside.

## Still weak
- The lower half of the blade is plain, because it mirrors plain sand.
- The menu's sword, grass and dunes are pictures in depth, so the view can only sway a little.
- The Glass Sea and the Red Wadi share the same dunes in the menu; only their weather differs.
- Two touch tests (a second swipe far too early; a swipe while guarding) still fail on the slow test machine, as in Phase 4.
- Nobody has judged how strong the powers feel, and nothing was measured on a real phone or graphics card.

# The sand desert, a new display, and moments that can be felt

The user asked for a very realistic sand desert instead of the stormy grass, for a better display with better lettering and fewer things to choose from (Hick's law), and for every power and every timed press to be felt.

## Found and fixed
1. The first dunes looked like crumpled paper and had beads along their crests. Crests are now measured as distances from drawn lines, with a hollow slope towards the wind and a steep fall away from it.
2. When the view swayed, the sand tore along every crest and stepped on flat ground. The picture now bends by a softened depth kept in two bytes.
3. The far dunes were cut off flat: the picture was too low. A strip above was rendered and laid in.
4. Streaks of blown sand lay across the dune faces as straight bands. They now run only over the flat ground.
5. The old display showed up to fourteen things at once and up to three timing marks on top of each other. Now one ring closes at a time, on the man it is meant for, and one number counts the damage.
6. While a blow is coming, only the arrows that work stay lit. Two power buttons became one.
7. The symbols looked like torn paper. They are now written in light.
8. The word MISSED was printed over the health number, and key signs fell off the lower edge.

## Measured
- Symbols by real mouse and real touch: 18 of 18 read rightly; three perfect presses by real clicks and taps; a straight swipe while a symbol hangs is still a cut.
- All four powers with perfect, good and missed presses, over the half-turn and as a last blow: no errors.
- The whole road, normal and skipped, with a defeat in it; the lessons; wide and tall phones; without storage: no errors.
- Bots, 2 duels each on both arenas: random swiping lost all, perfect parrying won all. Parry windows at four frame rates agree to within 10 ms.
- The nine sound models checked have no clipping and no broken samples. The single file is 38.6 MB and needs only Three.js from outside.

## Still weak
- The new sounds were checked by numbers only; nobody has listened to them yet.
- Vibration was not tried on a phone. Safari on the iPhone offers no vibration to web pages, so there the answer is only heard and seen.
- The menu's desert is a picture with depth: the view can sway, not walk.
- Two touch tests (a second swipe far too early; a swipe while guarding) still fail on the slow test machine, as in Phase 4.
