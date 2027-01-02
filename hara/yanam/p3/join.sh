#!/bin/bash
# join.sh: the short (out/final_card.mp4) and the third part for the long film without its card (out/final_long.mp4)
cd /home/user/Game/hara/yanam/p3;C="-maxrate 16M -bufsize 32M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
K=$(python3 -c "import json;print(int((json.load(open('audio/tl.json'))['L'][75][1]+.88)*30)-4)")
ffmpeg -y -v error -f concat -safe 0 -i out/l.txt -an -c:v libx264 -crf 19 -preset medium -threads 2 $C out/picture.mp4 &
ffmpeg -y -v error -f concat -safe 0 -i out/l.txt -i out/q_long_end.mp4 -filter_complex "[0:v]trim=end_frame=$K,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1" -an -c:v libx264 -crf 17 -preset fast -threads 2 $C out/final_long.mp4 &
wait
ffmpeg -y -v error -i out/picture.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.70:level=false:attack=2:release=40,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart out/final_card.mp4 && bash ../fchk.sh out/final_card.mp4 audio/mix.wav
ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 out/final_long.mp4
