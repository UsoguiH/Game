"""Numeric checks on every frame: reach, planted-foot slip, contact gap, speeds."""
import numpy as np
from stagekit import Actor; from fight import *
A={k:Actor(k,None) for k in ('warden','reed')}; T=load(A); Ms={}
for k,a in A.items():
    ov=[];P=[];B=[]
    for f in range(NF):
        M,q=solve(a.rig,T[k](f),k); Ms[k,f]=M; ov.append(max(np.linalg.norm(v) for v in a.rig.ov.values())); P.append([M['toe.'+S][:3,3] for S in 'RL']); B.append([M['pelvis'][:3,3],M['head'][:3,3],M['weapon'][:3,3]])
    P=np.array(P); B=np.array(B); ov=np.array(ov); g=min(A[k].rig.foot[S][1] for S in 'LR')
    slip=[]
    for s in (0,1):
        v=np.linalg.norm(np.diff(P[:,s],axis=0),axis=1); low=(P[1:,s,2]<g+.003)&(P[:-1,s,2]<g+.003); slip.append(v[low].max())
    print(k,'over-reach max %.3f at'%ov.max(),np.where(ov>.01)[0].tolist()[:30],'| slip/frame of planted feet (m)',np.round(slip,4)); v=np.linalg.norm(np.diff(B,axis=0),axis=2)*24; print('  peak speed pelvis/head/weapon m/s',v.max(0).round(1),'at',v.argmax(0)); a2=np.linalg.norm(np.diff(B[:,0],2,axis=0),axis=1)*576; print('  pelvis acc peaks',[(int(i),round(float(a2[i]),1)) for i in np.argsort(-a2)[:8]],'pelvis z min/max',B[:,0,2].min().round(2),B[:,0,2].max().round(2))
for a,b in BLOWS.items():
    for f in (int(F(a)),int(F(a))+2):
        w=Ms['warden',f]['weapon']; r=Ms['reed',f]['weapon']; p,q,s,t=closest(w[:3,3],w[:3,1],r[:3,3],r[:3,1],(.3,1.6),(-1.1,1.1)); print('blow',a,'f',f,'axis gap %.3f (touching at .088) blade s=%.2f shaft t=%.2f'%(np.linalg.norm(p-q),s,t))
for i,nm in ((132,'cut1'),(139,'cut2'),(146,'cut3'),(153,'finish')):
    f=int(F(i)); r=Ms['reed',f]['weapon']; M=Ms['warden',f]; c=M['chest'][:3,3]; b=M['pelvis'][:3,3]; p,q,s,t=closest(r[:3,3],r[:3,1],b,(c-b)*1.6,(-1.15,1.15),(0,1)); print(nm,'blade to spine %.2f (plate surface ~.19) at s=%.2f'%(np.linalg.norm(p-q),s))
