"""Capes and mail skirt on the moving bodies -> data/cloth_*.npz (positions at each frame and half a frame later)
python sim2.py hero|king"""
import sys,time; from show import *; from cams import *
def main(who):
    t0=time.time(); z=np.load(f'{D2}/anim_{who}.npz'); r,d=rigof(who); B=list(z['bones']); si=z['si']; t=z['t']; S=np.array([r.skinmats({b:m[j] for j,b in enumerate(B)}) for m in z['M']]); caps=np.array([capsules({b:m[j] for j,b in enumerate(B)},who) for m in z['M']]); C=panels(who)+([DressCloth(d['dress'])] if who=='hero' else []); sub=8; dt=1/24/sub; out=[[] for _ in C]; hx=pickle.load(open(D2+'/hits.pkl','rb'))['hits']; wind=V(1.5,-1.3,.25); gust={BURST:26,SMASH:30,LAND:12,**{h:7 for h in hx}}
    carry={}
    def step(k,S_,c_,f):
        if who=='hero' and nm=='dodge':       # the quick turn: the cape is dragged round with the shoulders in part, it does not bunch up behind the neck
            Q=S_[BI['chest']]; O=carry.get('Q',Q); carry['Q']=Q; D=Q@np.linalg.inv(O)
            for p in C[:-1]:
                for n_ in('X','Xp'): x=getattr(p,n_); setattr(p,n_,x+(x@D[:3,:3].T+D[:3,3]-x)*.55)
        if who=='king' and nm=='leap':        # in the leap the air moves with him in part: the cape streams behind, not over his head
            q=S_[BI['chest']][:3,3]+S_[BI['chest']][:3,:3]@V(0,0,1.4); d=q-carry.get('q',q); carry['q']=q
            for p in C: p.X+=d*.86; p.Xp+=d*.86
        w=wind*(1+.35*np.sin(f*.11)+.18*np.sin(f*.31+1))
        for h,a in gust.items():
            g=(f-h)/24
            if 0<=g<.45: P=np.array(hx.get(h,(0,S_[BI['chest']][:3,3]*0+V(0,.2,.6)))[1]); q=C[0].X.mean(0)-P; q=q/max(np.linalg.norm(q),.3); w=w+(q*V(1,1,.5)+V(0,0,.25))*a*np.exp(-g/.13)
        for p in C:
            if isinstance(p,DressCloth): p.step(S_,c_,dt,14,np.clip(w*.10,-.9,.9),f/24); v=p.X-p.Xp; p.Xp=p.X-v*.985
            else: p.step(p.pins(S_,BI),c_,dt,14,w,f/24)
    only=sys.argv[2:]; old=dict(np.load(f'{D2}/cloth_{who}.npz')) if only else {}     # sim2.py hero dodge: that shot alone, the rest is kept
    for n,(nm,a,b) in enumerate(SHOTS):
        if only and nm not in only: m=si==n; [o.extend(old[f'c{i}'][m]) for i,o in enumerate(out)]; continue
        i0=int(np.flatnonzero(si==n)[0]); 
        for p in C: p.reset(S[i0]) if isinstance(p,DressCloth) else p.reset(S[i0],BI)
        for k in range(26*sub): step(k,S[i0],caps[i0],a-26+k/sub)
        for h in range((b-a)*2):       # half frames
            i=i0+h; [o.append(p.X.astype(np.float32).copy()) for o,p in zip(out,C)]; j=min(i+1,i0+(b-a)*2-1)
            for k in range(sub//2): u=(k+1)/(sub//2); step(k,S[i]*(1-u)+S[j]*u,caps[i]*(1-u)+caps[j]*u,a+h/2+k/sub)
        print(who,nm,round(time.time()-t0),'s',flush=True)
    np.savez(f'{D2}/cloth_{who}.npz',**{f'c{i}':np.array(o) for i,o in enumerate(out)}); print(who,'fastest cloth m/s',[round(float(np.linalg.norm(np.diff(np.array(o),axis=0),axis=2).max()*48),1) for o in out],'finite',all(np.isfinite(np.array(o)).all() for o in out))
main(sys.argv[1])
