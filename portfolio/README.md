# Portfolio

A portfolio built around one 3D object that assembles itself. Two versions share the same page: an arcade cabinet (`#arcade`) and a small robot hanging from cables (`#robot`).

## Run it

No build step. Serve the folder and open it:

    python3 -m http.server 8000

## Edit it

All text, links, projects and the six arcade buttons are in `js/content.js`. Project pictures go in `img/` as `.webp`, about 960×600.

Still to fill in there: `email`, `cvFile`, and the X and Discord links.

## What does what

| | Arcade | Robot |
|---|---|---|
| About | marquee | head (its eyes follow the pointer) |
| Projects | screen | chest screen |
| CV | green button | card in its hand |
| Socials | cyan button | antenna |
| Contact | coin slot | through the socials card |
| Moving around | joystick, or arrow keys and Enter | arrow keys and Enter |

## Code

- `js/main.js`: the timeline, hover states, popovers and page changes. Intro times are frames at 60 per second.
- `js/stage.js`: flat materials, blueprint lines, hard shadow, grey contour
- `js/arcade.js`, `js/robot.js`: the two models; `js/kit.js`, `js/bits.js`: shapes, stickers, pixel displays, signs
- `js/ribbon.js`: the curved project galleries
- `js/sfx.js`: synthesised sounds

Add `?step` to the address to drive it by hand from the console: `SITE.seek(262)`, `SITE.run(10)`.

## Credits

three.js (MIT, `vendor/three.LICENSE`). Inter and Overpass (SIL Open Font License).
