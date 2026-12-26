#!/bin/bash
# fin.sh p2 "name.mp4": waits for every piece, joins, limits, then measures the finished file
cd /home/user/Game/hara/yanam/$1; N=$(cat out/N);n=$(((N-1)/120+1))
while [ $(ls out/ok | wc -l) -lt $n ];do sleep 3;done
bash out/mux.sh >/dev/null&&ffmpeg -y -v error -i out/final.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.70:level=false:attack=2:release=40,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart out/final2.mp4&&bash ../fchk.sh out/final2.mp4 audio/mix.wav&&cp out/final2.mp4 "/tmp/claude-0/s/696920657915/scratchpad/$2"
