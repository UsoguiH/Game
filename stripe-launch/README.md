# Stripe launch film

A 34.8 s, 1920×1080, 60 fps launch film in HTML, CSS and WebGL. Layout, cuts and motion were measured frame by
frame from a reference film; copy, brand, colour and imagery are new. The finished video is `stripe-launch.mp4`.

**Concept piece. Not made by, affiliated with or endorsed by Stripe.**

## Play or render
- Live: `python3 -m http.server` in this folder, open `http://localhost:8000`, press Play.
- Stills: `node tools/render.cjs frames 1-2089 4` (needs Playwright with Chromium)
- Sound: `python3 tools/score.py score.wav <SFX pack folder> <music file>` (needs numpy, scipy, soundfile, ffmpeg; neither source is in this repository)
- Encode: `ffmpeg -framerate 60 -i frames/%04d.jpg -i score.wav -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart stripe-launch.mp4`

## Where things are
| File | What it holds |
| --- | --- |
| `js/act0.js` | the hook: one tap, the $1.9 trillion counter, the flight through a zero, the live globe |
| `js/act1.js` | opening card, people, product list, clock, tile ring |
| `js/act3.js` | the self-building checkout, and first sale to first million |
| `js/act2.js` | search panel, claims, call to action, sign-off |
| `js/gradient.js` | the folded-light gradient shader and its palettes (`PAL`) |
| `js/tiles.js` | the collage tiles |
| `js/motion.js` | the movement curves: every element's position on each reference film frame, smoothed |
| `js/timing.js` | which beat of the music each moment lands on |
| `js/main.js` | scene cuts (frame numbers) and the player |
| `tools/score.py` | cuts the music to the picture and places a click on every tap and cut and on the main word or card of each group |

## Figures shown
$1.9 trillion in 2025: Stripe's 2025 annual letter. 195 countries and 135+ currencies: stripe.com/payments.
The shop, prices and sales in the checkout and chart scenes are made up for illustration.

## Asset sources
- Globe: Natural Earth land shapes (public domain), via world-atlas.
- Photos (`retail, cafe, dev, chef, hills, open, store, coffee, terminal, grocery, merchant, laptop, headphones, ceramic, lamp, plant, watch`): Unsplash.
- `wave, bfcm, gamma, phone, retailers, sessions` and the Stripe wordmark: Stripe's public website. These belong to
  Stripe; get permission or replace them before any public or commercial use.
- Payment and brand icons: Simple Icons. The marks belong to their owners.
- Music: "Minimal Tech" by Elijah Studio, supplied by the project owner. Check its licence and credit line before publishing.
- Sound effects: "SaaS SFX Pack" by MahdiEdits (ko-fi.com/s/4cfe36987f, listed as free to use in projects). Deep hits: Mixkit Sound
  Effects Free License. The raw files are not stored here.
- Fonts: Host Grotesk, Inter, JetBrains Mono (SIL Open Font License).
