#!/bin/bash
# after run.sh: composite every frame (finished ones are kept), sound, final film
. /tmp/fs/venv/bin/activate; cd "$(dirname "$0")"; O=/tmp/fs/out; mkdir -p $O ../out/sound
for p in 0 1 2 3; do python comp.py $p 4 "" /tmp/fs/fr $O > /tmp/fs/cp$p.txt 2>&1 & done; wait
python foley.py ../out/sound/real.wav 1.15 > /tmp/fs/sound.txt 2>&1   # recordings; sound.py is the old synthetic track
n=$(ls $O/*.png | wc -l); echo "composited $n"; [ "$n" = 388 ] || exit 1
ffmpeg -v error -y -framerate 24 -i $O/%04d.png -i ../out/sound/real.wav -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709" -c:a aac -b:a 320k -shortest -movflags +faststart ../out/duel_final.mp4 && ls -la ../out/duel_final.mp4
