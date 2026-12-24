"""Grey preview of the whole duel. usage: animatic.py part nparts"""
import sys,cv2,os,numpy as np
from stagekit import Actor; from rig import skin; from fight import *; import rast
def main(p,n,W=960,H=402,out='/tmp/fs/ani'):
    os.makedirs(out,exist_ok=True); A={k:Actor(k,None) for k in ('warden','reed')}; T=load(A); gx=np.stack(np.meshgrid(np.arange(-12,13)*.5,np.arange(-6,14)*.5,indexing='ij'),-1).reshape(-1,2)
    for f in range(p,NF,n):
        it=[]
        for k,a in A.items():
            M,_=solve(a.rig,T[k](f),k); S=a.rig.skinmats(M)
            for j,(r,b) in enumerate(a.parts): it.append((skin(r,S),r['F'],((205,212,200),(150,150,140),(150,160,150))[j] if k=='warden' else ((74,84,78),(70,160,190))[j]))
        im,_=rast.draw(it,W,H,track(f)); P,z=project(np.c_[gx,0*gx[:,0]],W,H,track(f))
        for q,d in zip(P,z):
            if d>.2 and 0<=q[0]<W and 0<=q[1]<H and (im[int(q[1]),int(q[0])]==(46,52,46)).all(): cv2.circle(im,(int(q[0]),int(q[1])),1,(96,112,96),-1)
        cv2.imwrite(f'{out}/{f:04d}.png',im)
if __name__=='__main__': main(int(sys.argv[1]),int(sys.argv[2]))
