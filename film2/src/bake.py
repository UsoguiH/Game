"""Poses for every half frame: contacts closed, nothing passes through anything, then checked. -> data/anim_*.npz"""
import sys,time,pickle; from fight2 import *; import fight2
import actors; from actors import rigof,BONES,BI,D2; from show import capsules
from scipy.ndimage import gaussian_filter1d as gf
HB=.5; BLH=(.22,1.50); BLK=(.16,.92)      # useful part of each blade, metres from the grip (measured in bake)
def seg(P0,P1,Q0,Q1):
    d1,d2,r=P1-P0,Q1-Q0,P0-Q0; a,e,f=d1@d1,d2@d2,d2@r; c,b=d1@r,d1@d2; D=a*e-b*b; s=np.clip((b*f-c*e)/D,0,1) if D>1e-9 else 0.; t=(b*s+f)/e
    if t<0: t=0.;s=np.clip(-c/a,0,1)
    elif t>1: t=1.;s=np.clip((b-c)/a,0,1)
    return P0+d1*s,Q0+d2*t,s,t
def blade(M,B): W=M['weapon']; return W[:3,3]+W[:3,1]*B[0],W[:3,3]+W[:3,1]*B[1]
class Who:
    def __init__(s,n):
        s.n=n; s.king=n=='king'; s.rig,_=rigof(n); s.T=Track2(KK if s.king else HK,K0 if s.king else H0,s.king); s.t=np.concatenate([np.arange(a,b,HB) for _,a,b in SHOTS]); s.si=np.concatenate([np.full(int((b-a)/HB),i) for i,(_,a,b) in enumerate(SHOTS)]); s.Q=[s.T.at(i,f) for i,f in zip(s.si,s.t)]; n_=len(s.t); s.dW=np.zeros((n_,3)); s.dS=np.zeros((n_,3)); s.dP=np.zeros((n_,3)); s.roll=np.zeros(n_)
    def solve(s,i):
        q=dict(s.Q[i]); q['Wm']=wmat(q['G']+s.dW[i],q['az'],q['el'],np.degrees(s.roll[i])); dp=s.dP[i].copy()
        if s.king: q['Sm']=smat(q['SG']+s.dS[i],q['saz'],q['SE'],0.)
        else: q.update(gR=0.,gL=-.215,tL=-1.)
        for _ in range(14):
            M=s.rig.solve(q,dp); o=s.rig.ov; dp=dp+(o['fL']+o['fR'])*.8
            if s.king: q['Wm'][:3,3]-=o['hR']; q['Sm'][:3,3]-=o['hL']
            else:
                rl=q['frL']>.5; q['Wm'][:3,3]-=(o['hR']+(0 if rl else o['hL']))*(1. if rl else .7)
                if rl: q['hL']=q['hL']-o['hL']
            if sum(np.linalg.norm(v) for v in o.values())<.0015: break
        s.over=sum(np.linalg.norm(v) for v in o.values()); return M
def smooth_by_shot(si,X,sg):
    Y=np.empty_like(X)
    for i in np.unique(si): k=si==i; Y[k]=gf(X[k],sg/HB,axis=0,mode='nearest')
    return Y
def window(t,c,sg,hold=None): a,b=(c,c) if hold is None else hold; d=np.maximum(np.maximum(a-t,t-b),0); return np.exp(-d**2/(2*sg*sg))
def capdist(a,b,C):
    """deepest contact of the segment a-b with capsules: (depth, push direction for the segment)"""
    best=(-9.,None,None)
    for i,c in enumerate(C):
        P,Q,s,t=seg(a,b,c[:3],c[3:6]); r=c[6]+(c[7]-c[6])*t; v=P-Q; d=np.linalg.norm(v)
        if r-d>best[0]: best=(r-d,v/max(d,1e-6),i)
    return best
def shieldhit(a,b,Sm,R=.375,th=.03):
    """does the blade go through the shield disc? depth and the shortest way out: over the rim, or back out of its face"""
    n=Sm[:3,2]; c=Sm[:3,3]; da,db=(a-c)@n,(b-c)@n
    if da*db>=0:
        if min(da,db)>=0 and min(da,db)<th:
            q=(a if da<db else b)-c; q=q-n*(q@n)
            if np.linalg.norm(q)<R: return th-min(da,db),n
        return 0.,n
    x=a+(b-a)*da/(da-db)-c; r=np.linalg.norm(x)
    if r>=R+.02: return 0.,n
    rim=R+.02-r; back=th-min(da,db); return (rim,x/max(r,1e-4)) if rim<back else (back,n)
import multiprocessing as mp
G={}
def both(i): H,K=G['w']; return H.solve(i),K.solve(i)
OWN=[0,1,2,3,4,7,8]
def sep(i):
    """solve both, then the pushes that take every blade out of every body"""
    H,K=G['w']; mh,mk=both(i); a,b=blade(mh,H.B); c,d=blade(mk,K.B); CK=capsules(mk,'king'); CH=capsules(mh,'hero'); dH=np.zeros(3); dK=np.zeros(3); dS=np.zeros(3); pen=[0]*4
    dep,v,_=capdist(a,b,CK); pen[0]=dep; dH+=v*max(dep-.012,0)
    dep,v,_=capdist(c,d,CH); pen[1]=dep; dK+=v*max(dep+.010,0)
    dep,v=shieldhit(a,b,mk['shield']); pen[2]=dep; dH+=v*dep*.5; dS-=v*dep*.5
    for X,D,own,w in((mh,dH,CH[OWN],H),(mk,dK,CK[OWN],K)):
        p,q=blade(X,(w.pom,w.B[1])); dep,v,_=capdist(p,q,own); pen[3]=max(pen[3],dep); D+=v*max(dep-.01,0)*.8
    f=H.t[i]
    for h,(kd,nm) in CONTACT.items():        # blades that meet stay on their own sides until they have parted
        e=LOCK[1] if nm=='lock' else h+1
        if kd=='clash' and h-6<=f<=e+7 and H.si[i]==H.si[int(np.argmin(np.abs(H.t-h)))]:
            P,Q,u,w=seg(a,b,c,d)
            if 0<u<1 and 0<w<1: nn=nrm(np.cross(b-a,d-c)); nn=nn*np.sign(nn@(mk['chest'][:3,3]-mh['chest'][:3,3])); g_=.032-(Q-P)@nn; g_=min(max(g_,0),.25); dH-=nn*g_*.5; dK+=nn*g_*.5
    # forearms clear of the own chest: the grip moves out
    for X,C,D in((mh,CH,dH),):
        for S in 'LR':
            dep,v,_=capdist((X['farm.'+S][:3,3]*.4+X['hand.'+S][:3,3]*.6),X['hand.'+S][:3,3],C[[0,1]]); D+=v*max(dep+.02,0)*.6
    Sh=mk['shield']; q=Sh[:3,3]; dep,v,_=capdist(q-Sh[:3,1]*.30,q+Sh[:3,1]*.30,CK[[0,1]]); dS+=v*max(dep-.02,0)
    return mh,mk,dH,dK,dS,pen
def main():
    t0=time.time(); H,K=Who('hero'),Who('king'); t=H.t; n=len(t); at=lambda f: int(np.argmin(np.abs(t-f)))
    from show import swordgeo; from actors import load
    for w,k in((H,False),(K,True)): y=swordgeo(load('gsword'),k)['P'][:,1]; B=(.16,float(y.max())-.02); w.B=B; w.pom=float(y.min())
    print('blades',H.B,K.B,'pommel',H.pom,K.pom)
    MH=[None]*n; MK=[None]*n
    def allsolve():
        G['w']=(H,K)
        with mp.get_context('fork').Pool(4) as p: R=p.map(both,range(n),chunksize=24)
        for i,(h,k) in enumerate(R): MH[i]=h; MK[i]=k
    import copy; HITP={}
    for rnd in range(int(os.environ.get('ROUNDS',5))):
        allsolve(); dH=np.zeros((n,3)); dK=np.zeros((n,3)); dSd=np.zeros((n,3)); worst=0; gaps={}
        # contacts: exactly touching at the marked frame
        for f,(kind,nm) in CONTACT.items():
            i=at(f); a,b=blade(MH[i],H.B); 
            if kind=='clash':
                c,d=blade(MK[i],K.B); P,Q,s,u=seg(a+(b-a)*.12,a+(b-a)*.72,c+(d-c)*.10,c+(d-c)*.85); nn=np.cross(b-a,d-c); nn=nrm(nn); nn=nn*np.sign(nn@(MK[i]['chest'][:3,3]-MH[i]['chest'][:3,3])); m=(Q-P)-nn*.032; w=window(t,f,2.,LOCK if nm=='lock' else None)[:,None]*(H.si==H.si[i])[:,None]; dH+=w*m*.5; dK-=w*m*.5; HITP[f]=(nm,(P+Q)/2,nrm(b-a)); g=np.linalg.norm(m)
            elif kind=='cut':
                C=capsules(MK[i],'king')[:2]; dep,v,_=capdist(a+(b-a)*.35,b-(b-a)*.06,C); m=v*(dep-.015); w=window(t,f,2.)[:,None]*(H.si==H.si[i])[:,None]; dH+=w*m; P,Q,s,u=min((seg(a,b,c[:3],c[3:6]) for c in C),key=lambda z:np.linalg.norm(z[0]-z[1])); HITP[f]=(nm,P,nrm(b-a)); g=dep-.015
            else:
                S=MK[i]['shield']; T=S[:3,3]+S[:3,2]*.045; d=nrm(b-a); s=np.clip((T-a)@d,.45,H.B[1]-.30); P=a+d*s; o=P-S[:3,3]; h=o@S[:3,2]; o=o-S[:3,2]*h; T=S[:3,3]+S[:3,2]*.045+o*min(1,.20/max(np.linalg.norm(o),1e-6)); m=T-P; w=window(t,f,2.)[:,None]*(H.si==H.si[i])[:,None]; dH+=w*m*.55; dSd-=w*m*.45; HITP[f]=(nm,T,d); g=np.linalg.norm(m)
            worst=max(worst,abs(g)); gaps[nm]=round(float(g),3)
        H.dW+=dH; K.dW+=dK; K.dS+=dSd
        # nothing through anything
        pen=[0]*4
        for it in range(2):
            G['w']=(H,K)
            with mp.get_context('fork').Pool(4) as p: R=p.map(sep,range(n),chunksize=24)
            dH,dK,dSd=(np.array([r[k] for r in R]) for k in(2,3,4)); PEN=np.array([r[5] for r in R]); pen=PEN.max(0)
            sm=lambda D: smooth_by_shot(H.si,D,1.3)*1.25; H.dW+=sm(dH); K.dW+=sm(dK); G['sep']=1; K.dS+=sm(dSd)
        print('round',rnd,gaps,'depth hero>king, king>hero, hero>shield, own',np.round(pen,3),'at',t[PEN.argmax(0)],round(time.time()-t0),'s',flush=True)
    for q in range(4): bad=np.flatnonzero(PEN[:,q]>.05); print('over 5 cm',['hero>king','king>hero','hero>shield','own'][q],{int(t[i]):round(float(PEN[i,q]),2) for i in bad})
    # cutting edge follows the swing
    allsolve()
    for w,M in((H,MH),(K,MK)):
        tip=np.array([m['weapon'][:3,3]+m['weapon'][:3,1]*w.B[1]*.8 for m in M]); z=np.zeros(n,complex)
        for i in range(n):
            j=min(i+1,n-1); l=max(i-1,0); j=j if w.si[j]==w.si[i] else i; l=l if w.si[l]==w.si[i] else i; v=(tip[j]-tip[l])/max(j-l,1)/HB*24; X=wmat(V(0,0,0),w.Q[i]['az'],w.Q[i]['el'],0); e0,e1=X[:3,0],np.cross(X[:3,1],X[:3,0]); a_=np.arctan2(v@e1,v@e0); sp=np.linalg.norm(v-(v@X[:3,1])*X[:3,1]); z[i]=np.exp(2j*a_)*min(sp/6,1.5)**2+.03
        zz=np.empty(n,complex)
        for i in np.unique(w.si): k=w.si==i; zz[k]=gf(z[k].real,1.5/HB,mode='nearest')+1j*gf(z[k].imag,1.5/HB,mode='nearest'); w.roll[k]=np.unwrap(np.angle(zz[k]))/2
    allsolve()
    for w,M,nm in((H,MH,'hero'),(K,MK,'king')): B=list(BONES); np.savez(f'{D2}/anim_{nm}.npz',t=t,si=w.si,bones=B,M=np.array([[m[b] for b in B] for m in M]),frL=np.array([q.get('frL',0) for q in w.Q]))
    ER=dict(hero=((-.0585,-.080,1.698),(.0125,-.080,1.698)),king=((-.050,-.108,1.885),(.050,-.108,1.885)))
    pickle.dump({nm:dict(rest=[np.array(e) for e in ER[nm]],M=np.array([w.rig.skinmats(m)[BI['head']] for m in M])) for w,M,nm in((H,MH,'hero'),(K,MK,'king'))},open(D2+'/eyes.pkl','wb'))
    pickle.dump(dict(hits=HITP,BH=H.B,BK=K.B,pomH=H.pom,pomK=K.pom),open(D2+'/hits.pkl','wb')); print('hits',{f:(v[0],np.round(v[1],2).tolist()) for f,v in HITP.items()},round(time.time()-t0))
if __name__=='__main__': main()
