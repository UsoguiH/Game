#!/bin/bash
# thumbnail 1280x720: the same engine, a wide canvas and one shot (thumb.js). bash thumb/mk.sh -> thumb/out.jpg
cd /home/user/Game/hara/yanam/thumb
for f in ../p3/*.js ../p3/*.html ../p3/shoot.py ../p3/assets ../p3/node_modules ../p3/off.json ../p3/audio;do b=$(basename $f);[ $b = film.js ]||[ -e $b ]||ln -s $f $b;done
python3 - <<'P'
s=open('../p3/film.js').read();s=s.replace("const W=1080,HH=1920","const W=1920,HH=1080",1)
i=s.index("const T_=[[");j=s.index("const SH=T_.map",i);k=s.index("const WHIP=",j);l=s.index("// ---- captions",k)
s=s[:i]+open('thumb.js').read()+"\nconst T_=[[0,thumb]];\n"+s[j:s.index("const at=f",j)]+"const at=f=>0;function cards(c,t){}\nconst WHIP=[],GHOST=[];nocap(0,999);\n"+s[l:]
open('film.js','w').write(s)
P
node --check film.js && python3 - <<'P'
import sys;sys.argv=['x','none'];src=open('shoot.py').read().split("if A[1]=='part'")[0];exec(src)
s=web()
with sync_playwright() as p:
    b,g=page(p)
    open('big.jpg','wb').write(base64.b64decode(g.evaluate('shot(30)')));b.close()
s.terminate()
P
ffmpeg -y -v error -i big.jpg -vf scale=1280:720:flags=lanczos -q:v 2 out.jpg; ls -la out.jpg
