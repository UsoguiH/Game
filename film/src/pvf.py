"""Side-by-side: reference picture above, my pose below. usage: pvf.py out.jpg i i i ..."""
import sys,cv2,numpy as np
from stagekit import Actor
from rig import skin; from fight import *; import rast
def main(out,I,cols=6,W=1600,H=737):
    A={k:Actor(k,None) for k in ('warden','reed')}; T=load(A); col={0:(205,205,190),1:(200,120,60),2:(90,120,170)}; colr={0:(96,104,120),1:(60,190,240)}; cells=[]
    for i in I:
        f=F(i); it=[]; ov={}
        for k,a in A.items():
            M,q=solve(a.rig,T[k](f),k); S=a.rig.skinmats(M); ov[k]=max(np.linalg.norm(v) for v in a.rig.ov.values())
            for j,(r,b) in enumerate(a.parts): it.append((skin(r,S),r['F'],(col if k=='warden' else colr)[j]))
        g=np.stack(np.meshgrid(np.arange(-8,9),np.arange(-6,12),indexing='ij'),-1).reshape(-1,2)
        im,_=rast.draw(it,W//2,H//2,track(f)); 
        for (x,y) in g:   # floor dots
            p,z=project(V(x*.5,y*.5,0),W//2,H//2,track(f))
            if z>.2 and 0<=p[0]<W//2 and 0<=p[1]<H//2 and (im[int(p[1]),int(p[0])]==[46,52,46]).all(): cv2.circle(im,(int(p[0]),int(p[1])),1,(110,130,110),-1)
        x0=int(382.5/2); im=im[:,x0:x0+478]; ref=cv2.imread('/tmp/fs/ref/g/%03d.jpg'%min(int(i),186)); im=cv2.resize(im,(ref.shape[1],ref.shape[0])); cv2.putText(im,f'{i}  {ov["warden"]:.2f} {ov["reed"]:.2f}',(6,20),0,.55,(255,255,255),1); cells.append(np.vstack([ref,im]))
    while len(cells)%cols: cells.append(np.zeros_like(cells[0]))
    cv2.imwrite(out,np.vstack([np.hstack(cells[r:r+cols]) for r in range(0,len(cells),cols)]),[1,85])
if __name__=='__main__': main(sys.argv[1],[float(x) for x in sys.argv[2:]])
