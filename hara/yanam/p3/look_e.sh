#!/bin/bash
# look_e.sh frame frame ...: full-size stills, three at a time, and one sheet of them
cd /home/user/Game/hara/yanam/p3; N=/tmp/claude-0/s/696920657915/scratchpad/e; rm -rf $N; mkdir -p $N; n=$#; k=$(((n+2)/3)); a=("$@")
for j in 0 1 2;do p=(${a[@]:$((j*k)):$k}); [ ${#p[@]} -gt 0 ]&&python3 frames.py $N/a ${p[@]} & done 2>&1 | head -12; wait
ffmpeg -y -v error -pattern_type glob -i "$N/a*.jpg" -vf "scale=${SZ:-300}:-1,tile=${TL:-7}x$(((n+${TL:-7}-1)/${TL:-7}))" -frames:v 1 $N/s.jpg
