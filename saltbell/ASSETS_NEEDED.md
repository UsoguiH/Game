# Assets needed

Everything on screen in Stage 1 is a grey-box placeholder. Only use assets whose licence allows commercial use, and record the licence here when one arrives.

| Placeholder now | Final asset | Size and format | Needed by |
|---|---|---|---|
| Curved tubes and boxes, `render/arena.ts` | The Ribs: Cycles render, 2 or 3 side patches, projection geometry | 4096 px wide linear half-float KTX2; glTF under 60k triangles, Meshopt | Stage 2 |
| Flat sky shader and hemisphere light | HDR environment map from the same Blender scene | 1024 x 512 half-float | Stage 2 |
| Procedural poses, `render/pose.ts` | Motion clips: guard, 4 cuts, 4 parries, brace, step x2, stagger, clash, hook, ring, 3 finishers, hits x4 | glTF, 60 fps, one skeleton per fighter; list length, contact frame and licence | Stage 3 |
| Capsule mannequin, warden | The Netwarden, with 3 removable plates | 60k to 90k triangles, 4K and 2K texture sets | Stage 5 |
| Capsule mannequin, player | Ivara Senn, with coat, collar and face morphs | 60k to 90k triangles, 4K and 2K texture sets | Stage 5 |
| Box blade on a cylinder | Boarding glaive and gaff pole | up to 8k triangles each, 2K textures | Stage 5 |
| Flat-shaded salt chips | Water sheet and salt flipbooks | 2048 px atlas, KTX2, 8 x 8 frames | Stage 6 |
| Synthesised effects, `audio/sound.ts` | Swing, contact, material and tail layers; footsteps; ambience | 48 kHz, 24-bit WAV masters, 3 to 5 takes each | Stage 6 |
| Synthesised bell | 4 tuned bell notes per arena | 48 kHz WAV | Stage 6 |
| None | Score in layers: cello, bowed metal, percussion, alto | loopable stems at one tempo | Stage 6 |
