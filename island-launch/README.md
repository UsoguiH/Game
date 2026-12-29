# Island launch film

A 50.6 s, 1920×1080, 60 fps launch film for Dynamic Island for Windows, drawn on one canvas. Layout, cuts and motion were
measured frame by frame from a reference film; name, mascot, copy, screens, footage and music are different.

The finished video, stock footage, music and sound recordings are not in this repository, so a fresh clone shows the drawn scenes only.

| File | What it holds |
| --- | --- |
| `js/open.js` | falling letters, logo, words over footage, Bloub |
| `js/chat.js` | the chat, the site being read, agents joining, the island counting up |
| `js/tabs.js` | pinning tabs, the ready card, the rolling list |
| `js/team.js` | the agents, their map, the opened island, the cards |
| `js/made.js` | live tabs, the mural, "Start shipping", the ending |
| `js/draw.js` | shapes, text, Bloub and footage helpers |
| `js/timing.js` | length; scenes use the reference recording's own frame numbers |
| `score.py` | places a recorded click on what moves and cuts the music on its bars |

- Footage: Coverr, as 30 fps stills in `assets/clip/<name>/001.jpg …`
- Sound: `sounds-video/ready/*.wav` (cut by `tools/cutsounds.py` from a recording whose voice and music were separated out first) and `sounds/minimal-tech.flac`
- Render everything: `bash tools/film.sh island-launch` (Node with Playwright, Python with numpy, scipy, soundfile, OpenCV, and ffmpeg)

Figures shown (plan limits, tokens, files, commands, project names) are the app's own demo values. Icons: Lucide (ISC).
