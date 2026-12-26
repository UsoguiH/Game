#!/bin/bash
# fchk.sh film.mp4 mix.wav : size, frames, loudness, black, frozen, and how far the sound is from the mix
F=$1;ffprobe -v error -count_packets -select_streams v -show_entries stream=width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 "$F"
(ffmpeg -nostats -i "$F" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" )&
(ffmpeg -nostats -i "$F" -an -vf "scale=360:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.001:d=0.5" -f null - 2>&1 | grep -oE "black_start.*|freeze_(start|end|duration).*")&
wait
python3 - "$F" "$2" <<'P'
import sys,subprocess,numpy as np
r=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4')
a,b=r(sys.argv[1]),r(sys.argv[2]);n=1<<int(np.ceil(np.log2(len(a)+len(b))));c=np.fft.irfft(np.fft.rfft(a,n)*np.conj(np.fft.rfft(b,n)),n);k=int(c.argmax());k=k-n if k>n//2 else k;print('sound offset ms',k/16)
P
