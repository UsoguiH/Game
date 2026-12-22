"""python3 frames.py outprefix frame frame ...   full-size stills by frame number, run inside a film folder"""
import sys,base64
P,N=sys.argv[1],[int(x) for x in sys.argv[2:]]
sys.argv=['shoot.py','none'];sys.path.insert(0,'.')
src=open('shoot.py').read().split("if A[1]=='part'")[0];exec(src)
s=web()
try:
    with sync_playwright() as p:
        b,g=page(p)
        for n in N:open(f'{P}{n}.jpg','wb').write(base64.b64decode(g.evaluate(f'shot({n})')))
        b.close()
finally:s.terminate()
