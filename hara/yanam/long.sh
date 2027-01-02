#!/bin/bash
# the third part for the long film is out/final_long.mp4 (p3/long_end.py, then p3/out joined up to the card and that end after it)
# the three parts as one wide film: bash long.sh a.mp4 b.mp4 c.mp4 out.mp4   (no hooks of 2 and 3, no «next part» cards)
cd /home/user/Game/hara/yanam
eval $(python3 - <<'P'
import json
L=lambda p:json.load(open(p+'/audio/tl_ref.json'))['L'];f=lambda x:round(x*30)/30
a,b,c=L('p1'),L('p2'),L('p3')
print('Z1=%.4f S2=%.4f Z2=%.4f S3=%.4f Z3=%.4f'%(f(a[60][1]+.72)-2/30,f(b[2][0]-.12)+1/30,f(b[75][1]+.72)-2/30,f(c[2][0]-.12)+1/30,f(c[75][1]+2.93)-1/60))
P
)
echo $Z1 $S2 $Z2 $S3
D1=$Z1;D2=$(echo "$Z2-$S2"|bc -l)
W="split[a][b];[a]scale=240:-2,crop=240:136,gblur=sigma=5,eq=brightness=-0.09:saturation=1.1,scale=1920:1080:flags=bicubic,setsar=1[bg];[b]scale=608:1080:flags=lanczos,setsar=1[fg];[bg][fg]overlay=(W-w)/2:0:format=auto,format=yuv420p"
part(){ [ -f $4 ]&&[ $4 -nt "$1" ]&&return;ffmpeg -y -v error -ss $2 ${3:+-to $3} -i "$1" -filter_complex "[0:v]$W[v]" -map "[v]" -an -r 30 -c:v libx264 -crf 17 -preset fast -threads 2 -video_track_timescale 30000 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $4; }
mkdir -p lg;part "$1" 0 $Z1 lg/1.mp4 & part "$2" $S2 $Z2 lg/2.mp4 & wait;part "$3" $S3 $Z3 lg/3.mp4
printf "file '1.mp4'\nfile '2.mp4'\nfile '3.mp4'\n">lg/l.txt
d(){ ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 lg/$1.mp4; }
python3 - "$S2" "$S3" $(d 1) $(d 2) $(d 3) <<'P'
import sys,numpy as np,soundfile as sf
s=[0,float(sys.argv[1]),float(sys.argv[2])];n=[int(x) for x in sys.argv[3:]];sr=44100;out=[]
for i in range(3):# each part's own mix, cut on the same frames, 60 ms in and out where they meet
    x=sf.read('p%d/audio/mix.wav'%(i+1))[0];a=round(s[i]*sr);m=round(n[i]/30*sr);y=x[a:a+m];y=np.pad(y,((0,m-len(y)),(0,0))).copy();k=int(.06*sr);r=np.linspace(0,1,k)[:,None]
    if i:y[:k]*=r
    if i<2:y[-k:]*=r[::-1]
    out.append(y);print('part',i+1,n[i],'frames')
sf.write('lg/mix.wav',np.concatenate(out),sr)
P
ffmpeg -y -v error -f concat -safe 0 -i lg/l.txt -i lg/mix.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.70:level=false:attack=2:release=40,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart "$4" && ls -la "$4"
