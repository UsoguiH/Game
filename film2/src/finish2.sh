#!/bin/bash
# composite every frame (finished ones are kept), sound, bars, final film
. /tmp/fs/venv/bin/activate; cd "$(dirname "$0")"; O=../out; mkdir -p $O/sound
for p in 0 1 2 3; do python comp2.py $p 4 > /tmp/fs/v3/cp$p.txt 2>&1 & done; wait
python foley2.py $O/sound/film2.wav 1.15 > /tmp/fs/v3/sound.txt 2>&1; cat /tmp/fs/v3/sound.txt | grep -v INFO
n=$(ls $O/cg/*.png | wc -l); echo "composited $n"; [ "$n" = 548 ] || exit 1
ffmpeg -v error -y -framerate 24 -i $O/cg/%04d.png -i $O/sound/film2.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "pad=1920:1080:0:138:black,scale=out_color_matrix=bt709" -af volume=-1.7dB -c:a aac -b:a 320k -shortest -movflags +faststart $O/duel_2.mp4 && ls -la $O/duel_2.mp4
