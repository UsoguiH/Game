"""Bodies and cloth for every frame -> data/anim.npz. Cloth runs on the moving bodies, with a gust from every hit."""
import numpy as np,sys,time
from stagekit import Actor,panels; import cloth; from fight import *; from skel import BI
def main(kind):
    t0=time.time(); A={k:Actor(k,None) for k in ('warden','reed')}; T=load(A); a=A[kind]; pn=panels(kind,a.b); sub=8; dt=1/24/sub; Tk=T[kind]; X=[[] for _ in pn]; Ms=[]; cache={}
    def pose(f):
        if f not in cache: 
            M,_=solve(a.rig,Tk(f),kind); cache[f]=(a.rig.skinmats(M),cloth.capsules(M,kind,a.b.J),M)
        return cache[f]
    S0,c0,_=pose(0.); [p.reset(S0,BI) for p in pn]; hits=sorted((f,h) for f,h in HITS.items())
    p_c=pn[0].X.mean(0)
    for f in range(-44,NF):
        for k in range(sub):
            g=max(0.,f+k/sub); q=np.floor(g*2)/2; u=(g-q)*2; S1,c1,_=pose(q); S2,c2,_=pose(q+.5) if q+.5<=NF else (S1,c1,0); S=S1*(1-u)+S2*u; c=c1*(1-u)+c2*u
            w=V(1.5,-1.9,.25)*(1+.35*np.sin(g*.11))
            for hf,(nm,P,d) in hits:
                on=hf+4 if nm.startswith('blow') else hf; age=(g-on)/24
                if 0<=age<.45: r=p_c-P; r=r/np.linalg.norm(r); w=w+(r*V(1,1,.5)+V(0,-.2,.25))*{'finish':46,'burst2':40}.get(nm,15 if nm=='blow3' else 9)*np.exp(-age/.13)
            for p in pn: p.step(p.pins(S,BI),c,dt,14,w,g/24)
        p_c=pn[0].X.mean(0)
        if f>=0: [x.append(p.X.astype(np.float32).copy()) for x,p in zip(X,pn)]; Ms.append(pose(float(f))[2]); cache={k:v for k,v in cache.items() if k>=f-1}
    B=list(Ms[0]); np.savez(DATA+f'/anim_{kind}.npz',bones=B,M=np.array([[m[b] for b in B] for m in Ms]),**{f'c{i}':np.array(x) for i,x in enumerate(X)}); print(kind,'cloth',[p.name for p in pn],'max speed m/s',[round(float(np.linalg.norm(np.diff(np.array(x),axis=0),axis=2).max()*24),1) for x in X],time.time()-t0)
main(sys.argv[1])
