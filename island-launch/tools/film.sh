#!/usr/bin/env bash
# bash tools/film.sh [name]   (in the project folder) → renders every frame, builds the sound, encodes name.mp4 and checks it.
# Several minutes: run it in the background. KEEP=1 reuses the frames that exist (after a sound-only change).
set -e
NAME="${1:-film}"; N=$(node --input-type=module -e "import('$PWD/js/timing.js').then(m => console.log(m.FRAMES))")
if [ -z "$KEEP" ]; then rm -rf frames; node tools/render.cjs frames "1-$N" 4 2>&1 | grep -v 404 || true; fi
[ "$(ls frames | wc -l)" = "$N" ] || { echo "only $(ls frames | wc -l) of $N frames"; exit 1; }
MIXER=mix python3 score.py score.wav
ffmpeg -y -v error -framerate 60 -i frames/%04d.jpg -i score.wav -c:v libx264 -crf 16 -preset veryfast -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart "$NAME.mp4"
ffmpeg -y -v error -i score.wav -c:a aac -b:a 192k audio/score.m4a
python3 tools/check.py frames mix score.wav; ffmpeg -v error -i "$NAME.mp4" -f null - && echo "$NAME.mp4 decodes: $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$NAME.mp4")"
