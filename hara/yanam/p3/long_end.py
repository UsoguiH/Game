"""the end of the long film: no card; the picture in the notebook stays to the last note and goes dark.   python3 long_end.py -> out/q_long_end.mp4"""
import sys,json,base64,subprocess
s=open('film.js').read()
for a,b in(("if(t>=BLACK&&t<1000){X.fillStyle='#000';X.fillRect(0,0,W,HH);}","if(t>END_-.55){X.fillStyle=`rgba(0,0,0,${Math.min(1,(t-END_+.55)/.48)})`;X.fillRect(0,0,W,HH);}"),("endCard(c,t);}\n","}\n")):assert a in s;s=s.replace(a,b,1)
open('film_l.js','w').write(s);h=open('film.html').read();assert 'film.js' in h;open('film_l.html','w').write(h.replace('film.js','film_l.js'))
sys.argv=['shoot.py','none'];exec(open('shoot.py').read().split("if A[1]=='part'")[0])
E=json.load(open('audio/tl.json'))['L'][75][1];a=int((E+.88)*30)-4;w=web()
try:
    with sync_playwright() as p:
        b,g=page(p,'film_l.html');N=g.evaluate('window.TOTAL');f=subprocess.Popen('ffmpeg -y -v error -f image2pipe -c:v mjpeg -framerate 30 -i - -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/q_long_end.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,N):f.stdin.write(base64.b64decode(g.evaluate(f'shot({n})')))
        f.stdin.close();assert f.wait()==0;b.close();print('from frame',a,'to',N)
finally:w.terminate()
