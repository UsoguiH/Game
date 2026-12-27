# Stripe launch film

A 20.4 s, 1920×1080, 60 fps launch film in HTML, CSS and WebGL. Layout, cuts and motion were measured frame by
frame from a reference film; copy, brand, colour, imagery and sound are new. The finished video is `stripe-launch.mp4`.

**Concept piece. Not made by, affiliated with or endorsed by Stripe.**

## Play or render
- Live: `python3 -m http.server` in this folder, open `http://localhost:8000`, press Play.
- Stills: `node tools/render.cjs frames 1-1222 4` (needs Playwright with Chromium)
- Sound: `python3 tools/score.py score.wav` (needs numpy)
- Encode: `ffmpeg -framerate 60 -i frames/%04d.jpg -i score.wav -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart stripe-launch.mp4`

## Where things are
| File | What it holds |
| --- | --- |
| `js/act1.js` | opening, people, product list, clock, tile ring |
| `js/act2.js` | search panel, editor, claims, call to action, sign-off |
| `js/gradient.js` | the folded-light gradient shader and its palettes (`PAL`) |
| `js/tiles.js` | the collage tiles |
| `js/motion.js` | the movement curves: every element's position on each reference film frame, smoothed |
| `js/main.js` | scene cuts (frame numbers) and the player |
| `tools/score.py` | the original score and sound effects, fully synthesised |

## Asset sources
- Photos (`retail, cafe, dev, chef, hills, open, store, coffee, terminal, grocery, merchant, laptop`): Unsplash.
- `wave, bfcm, gamma, phone, retailers, sessions` and the Stripe wordmark: Stripe's public website. These belong to
  Stripe; get permission or replace them before any public or commercial use.
- Payment and brand icons: Simple Icons. The marks belong to their owners.
- Fonts: Host Grotesk, Inter, JetBrains Mono (SIL Open Font License).
