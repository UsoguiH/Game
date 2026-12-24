"""Position-based cloth: rectangular panels pinned to bones, colliding with body capsules and the floor."""
import numpy as np, numba as nb
from util import *
@nb.njit(cache=True,fastmath=True)
def _step(X,Xp,inv,cons,L,stf,caps,n,dt,it,wind,seedt,damp,floor):
    N=len(X)
    for i in range(N):
        if inv[i]==0: continue
        for k in range(3):
            v=(X[i,k]-Xp[i,k])*damp; Xp[i,k]=X[i,k]; X[i,k]+=v+(wind[i,k]-(9.81 if k==2 else 0.))*dt*dt
    for _ in range(it):
        for c in range(len(cons)):
            a=cons[c,0]; b=cons[c,1]; w=inv[a]+inv[b]
            if w==0: continue
            d0=X[b,0]-X[a,0]; d1=X[b,1]-X[a,1]; d2=X[b,2]-X[a,2]; l=np.sqrt(d0*d0+d1*d1+d2*d2)+1e-9; s=(l-L[c])/l*stf[c]/w
            X[a,0]+=d0*s*inv[a]; X[a,1]+=d1*s*inv[a]; X[a,2]+=d2*s*inv[a]; X[b,0]-=d0*s*inv[b]; X[b,1]-=d1*s*inv[b]; X[b,2]-=d2*s*inv[b]
        for i in range(N):
            if inv[i]==0: continue
            for c in range(len(caps)):
                ax,ay,az,bx,by,bz,ra,rb=caps[c]; ux=bx-ax; uy=by-ay; uz=bz-az; q=((X[i,0]-ax)*ux+(X[i,1]-ay)*uy+(X[i,2]-az)*uz)/(ux*ux+uy*uy+uz*uz+1e-9); q=min(1.,max(0.,q)); r=ra+(rb-ra)*q
                e0=X[i,0]-(ax+ux*q); e1=X[i,1]-(ay+uy*q); e2=X[i,2]-(az+uz*q); dd=np.sqrt(e0*e0+e1*e1+e2*e2)+1e-9
                if dd<r:
                    s=(r-dd)/dd; X[i,0]+=e0*s; X[i,1]+=e1*s; X[i,2]+=e2*s
                    for k in range(3): Xp[i,k]+=(X[i,k]-Xp[i,k])*.35
            if X[i,2]<floor:
                X[i,2]=floor; Xp[i,0]+=(X[i,0]-Xp[i,0])*.6; Xp[i,1]+=(X[i,1]-Xp[i,1])*.6
class Panel:
    """top row pinned at 'top' [nu,3] in bone rest space; hangs 'length' metres, flares by 'flare'"""
    def __init__(s,name,mat,bone,top,length,nv,flare=1.0,out=None,seed=0,taper=None,rag=.10,stiff=.35,gather=1.0):
        s.name=name;s.mat=mat;s.bone=bone;s.top=np.asarray(top,float);s.nu=len(top);s.nv=nv;s.seed=seed;s.rag=rag
        nu=s.nu; c=s.top.mean(0); t=np.linspace(0,1,nv); g=np.random.default_rng(seed)
        o=out if out is not None else V(0,0,0); s.rest=np.stack([c+(s.top-c)*(1+(flare-1)*q)*(1 if taper is None else 1-(1-taper)*q**1.5)+V(0,0,-1)*length*q+np.asarray(o)*q*length for q in t],1)
        idx=np.arange(nu*nv).reshape(nu,nv); C=[];K=[]
        def ad(a,b,k): C.append(np.stack([a.ravel(),b.ravel()],1)); K.append(np.full(a.size,k))
        ad(idx[:-1],idx[1:],.9); ad(idx[:,:-1],idx[:,1:],1.); ad(idx[:-1,:-1],idx[1:,1:],.45); ad(idx[1:,:-1],idx[:-1,1:],.45)
        if nu>2: ad(idx[:-2],idx[2:],stiff*.5)
        ad(idx[:,:-2],idx[:,2:],stiff*.5); s.C=np.concatenate(C); s.K=np.concatenate(K); g.shuffle(o_:=np.arange(len(s.C))); s.C=s.C[o_]; s.K=s.K[o_]
        R=s.rest.reshape(-1,3); s.L=np.linalg.norm(R[s.C[:,0]]-R[s.C[:,1]],axis=1); hz=(s.C[:,1]//nv-s.C[:,0]//nv); s.L=np.where((hz!=0)&(s.C[:,1]%nv==s.C[:,0]%nv),s.L*gather,np.where(hz!=0,s.L*(1+(gather-1)*.45),s.L)); s.gather=gather; s.inv=np.ones(nu*nv); s.inv[idx[:,0]]=0; s.X=None
    def pins(s,S,BI): M=S[BI[s.bone]]; return s.top@M[:3,:3].T+M[:3,3]
    def reset(s,S,BI): M=S[BI[s.bone]]; s.X=s.rest.reshape(-1,3)@M[:3,:3].T+M[:3,3]; s.Xp=s.X.copy()
    def step(s,pins,caps,dt,it,wind,t,damp=.985,floor=.012):
        X=s.X.reshape(s.nu,s.nv,3); X[:,0]=pins; q=s.X; n=np.stack([N0(q*1.3+V(t*1.7,t*.6,s.seed),1.),N1(q*1.3+V(t*1.5,s.seed,t*.5),1.),N2(q*1.1+V(t*1.3,0,s.seed),1.)*.4],1); W=(np.asarray(wind)*(1+1.4*n[:,:1])+n*np.linalg.norm(wind)*.9)
        _step(s.X,s.Xp,s.inv,s.C,s.L,s.K,caps,len(s.X),dt,it,W,0,damp,floor)
    def mesh(s,up=3,X=None):
        """smooth upsampled surface with thickness and torn-hem attribute"""
        from scipy.ndimage import zoom
        X=(s.X if X is None else X).reshape(s.nu,s.nv,3); nu,nv=(s.nu-1)*up+1,(s.nv-1)*up+1
        from scipy.interpolate import RectBivariateSpline as RB
        a,b=np.arange(s.nu),np.arange(s.nv); A,B_=np.linspace(0,s.nu-1,nu),np.linspace(0,s.nv-1,nv); P=np.stack([RB(a,b,X[...,k],kx=min(3,s.nu-1),ky=3,s=0)(A,B_) for k in range(3)],-1)
        from geo import gnormals,gridfaces
        n=gnormals(P); U,Vv=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); W=np.linalg.norm(s.rest[-1,0]-s.rest[0,0])*s.gather; H=np.linalg.norm(s.rest[0,-1]-s.rest[0,0]); uv=np.stack([U*W,Vv*H],-1)+s.seed*.71
        P=P+n*(.0065*N0(np.stack([U*W*9,Vv*H*3,0*U+s.seed],-1),1.,3))[...,None]
        ed=np.minimum(U,1-U)*W; hem=(1-Vv)*H; g=N1(np.stack([U*W*7,0*U,0*U+s.seed],-1),1.,2)*.5+.5; dmg=np.clip(1-hem/(s.rag*(.25+1.6*g)+1e-3),0,1)*.95+np.clip(1-ed/.012,0,1)*.55*smooth(.1,.5,Vv)
        N=nu*nv; F=gridfaces(nu,nv); bd=np.exp(-((ed-.020)/.0055)**4)+.8*np.exp(-((ed-.034)/.0022)**4); A3=np.stack([bd*(W>.09),dmg,0*dmg+s.seed*.137%1],-1).reshape(-1,3)
        return P.reshape(-1,3),F,uv.reshape(-1,2),A3
def capsules(M,kind,J):
    """body colliders from the solved pose"""
    k=1.0; p=lambda b:M[b][:3,3]; c=[]; w=kind=='warden'
    def ad(a,b,ra,rb): c.append([*a,*b,ra,rb])
    up=M['chest'][:3,:3]@V(0,1,0)
    ad(p('pelvis')-up*.02,p('chest'),.150 if w else .120,.165 if w else .110); ad(p('chest')+up*.04,p('neck')-up*.04,.185 if w else .125,.150 if w else .095); ad(p('neck'),p('head')+M['head'][:3,1]*.12,.11,.13)
    for S in 'LR':
        ad(p('thigh.'+S),p('shin.'+S),.125 if w else .090,.095 if w else .068); ad(p('shin.'+S),p('foot.'+S),.092 if w else .064,.066 if w else .050); ad(p('uarm.'+S),p('farm.'+S),.115 if w else .066,.085 if w else .055); ad(p('farm.'+S),p('hand.'+S),.075 if w else .05,.065 if w else .045)
        t=M['toe.'+S][:3,3]; ad(p('foot.'+S),t,.07,.055)
    # shoulder yoke
    ad(p('uarm.L'),p('uarm.R'),.15 if w else .085,.15 if w else .085)
    return np.array(c)
