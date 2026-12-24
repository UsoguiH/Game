"""Mesh accumulation and hard-surface plate builders (pure numpy)."""
import numpy as np
from util import *
from skel import BI,BONES
from mathutils.bvhtree import BVHTree
from mathutils import Vector
MATS=[]
class Mesh:
    """collects parts; every vertex has bone weights, uv (metres), wear, cavity, rnd"""
    def __init__(s): s.P=[];s.F=[];s.M=[];s.W=[];s.A=[];s.B=[];s.UV=[];s.n=0;s.rng=np.random.default_rng(5)
    def add(s,P,F,mat,bone,uv=None,wear=None,cav=None,rnd=None,B=None):
        P=np.asarray(P,float); n=len(P)
        if isinstance(bone,str): W=np.zeros((n,len(BONES)),np.float32); W[:,BI[bone]]=1
        elif isinstance(bone,dict):
            W=np.zeros((n,len(BONES)),np.float32)
            for b,w in bone.items(): W[:,BI[b]]=w
            W/=W.sum(1,keepdims=True)
        else: W=np.asarray(bone,np.float32)
        if mat not in MATS: MATS.append(mat)
        s.P.append(P); s.W.append(W); F=np.asarray(F)
        if F.shape[1]==3: F=np.concatenate([F,-np.ones((len(F),1),int)-s.n],1)
        s.F.append(F+s.n); s.M.append(np.full(len(F),MATS.index(mat)))
        z=np.zeros(n)
        s.B.append(np.tile([0.,.2],(n,1)) if B is None else B); s.UV.append(np.zeros((n,2)) if uv is None else np.asarray(uv,float)); 
        s.A.append(np.stack([z if wear is None else wear, z if cav is None else cav, np.full(n,s.rng.random() if rnd is None else rnd)],1)); s.n+=n
    def done(s):
        r=dict(P=np.concatenate(s.P).astype(np.float32),F=np.concatenate(s.F),M=np.concatenate(s.M),W=np.concatenate(s.W),A=np.concatenate(s.A).astype(np.float32),B=np.concatenate(s.B).astype(np.float32),UV=np.concatenate(s.UV).astype(np.float32))
        # compact weights: 4 strongest
        o=np.argsort(-r['W'],1)[:,:4]; w=np.take_along_axis(r['W'],o,1); w/=np.maximum(w.sum(1,keepdims=True),1e-6); r['WI']=o.astype(np.int16); r['WW']=w.astype(np.float32); del r['W']
        r['mats']=np.array(MATS); return r
def gridfaces(nu,nv,cu=False,off=0):
    i=np.arange(nu if cu else nu-1); j=np.arange(nv-1); I,J=np.meshgrid(i,j,indexing='ij'); a=I*nv+J; b=((I+1)%nu)*nv+J
    return np.stack([a,b,b+1,a+1],-1).reshape(-1,4)+off
def gnormals(P,cu=False):
    if cu: du=np.roll(P,-1,0)-np.roll(P,1,0)
    else: du=np.gradient(P,axis=0)
    n=np.cross(du,np.gradient(P,axis=1)); return nrm(n)
def plate(m,P,mat,bone,th=.004,cu=False,trim=.012,trimh=.0025,rim=None,wear=1.,dent=.0012,seed=0,flip=False,edges=(1,1,1,1),uvs=None,rivets=0,rivmat='iron',rivr=.0045,rivin=.018,fray=0,gild=0.,relief=None):
    """P[nu,nv,3] outer surface -> thick plate with rolled edge, dents and per-vertex wear. edges = u0,u1,v0,v1 get a rolled rim"""
    P=np.asarray(P,float); nu,nv=P.shape[:2]; n=gnormals(P,cu); 
    c=P.reshape(-1,3).mean(0); e=P-c; q=(n*e).sum()/np.maximum(np.linalg.norm(e,axis=-1).sum(),1e-9)
    if abs(q)>.06: flip=q<0      # shells always thicken inwards, whatever the grid direction
    if flip: n=-n
    lu=np.linalg.norm(np.diff(P,axis=0),axis=2); lv=np.linalg.norm(np.diff(P,axis=1),axis=2)
    U=np.concatenate([np.zeros((1,nv)),np.cumsum(lu,0)],0); Vv=np.concatenate([np.zeros((nu,1)),np.cumsum(lv,1)],1)
    big=9.*np.ones((nu,nv)); d=big.copy()
    if not cu:
        if edges[0]: d=np.minimum(d,U)
        if edges[1]: d=np.minimum(d,U[-1:]-U)
    if edges[2]: d=np.minimum(d,Vv)
    if edges[3]: d=np.minimum(d,Vv[:,-1:]-Vv)
    # silhouettes are never ruler-straight: nibble the border
    if fray: P=P-0
    band=smooth(trim*1.25,trim*.8,d)*smooth(0,trim*.35,d+trim*.12)
    off=trimh*band
    if gild: off=off+trimh*.55*np.exp(-((d-trim*2.1)/.0022)**2)
    if relief is not None: off=off+relief
    if dent: off=off+dent*(N0(P+seed*3.1,9,2)+.6*np.minimum(0,N1(P+seed,22)+.35)*2)
    Q=P+n*off[...,None]; inn=P-n*th
    wr=np.clip(np.exp(-d/.006)+.75*np.exp(-np.abs(d-trim)/.003),0,1)*wear; cv=np.exp(-np.abs(d-trim*1.35)/.004)
    uv=np.stack([U,Vv],-1)+seed*.37 if uvs is None else uvs
    N=nu*nv; F=gridfaces(nu,nv,cu); Fi=gridfaces(nu,nv,cu,N)[:,::-1]
    fs=[F,Fi]
    def strip(a,b):  # a outer idx loop, b inner
        return np.stack([a[:-1],b[:-1],b[1:],a[1:]],1)
    idx=np.arange(N).reshape(nu,nv)
    r=lambda a:(np.append(a,a[0]) if cu else a)
    fs.append(strip(r(idx[:,0]),r(idx[:,0])+N)); fs.append(strip(r(idx[:,-1]),r(idx[:,-1])+N)[:,::-1])
    if not cu: fs.append(strip(idx[0],idx[0]+N)[:,::-1]); fs.append(strip(idx[-1],idx[-1]+N))
    F=np.concatenate(fs); 
    if flip: F=F[:,::-1]
    m.add(np.concatenate([Q.reshape(-1,3),inn.reshape(-1,3)]),F,mat,bone if not isinstance(bone,np.ndarray) else np.concatenate([bone.reshape(N,-1)]*2),
          np.concatenate([uv.reshape(-1,2)]*2),np.concatenate([wr.ravel(),wr.ravel()*.6]),np.concatenate([cv.ravel(),np.ones(N)]),B=np.concatenate([np.stack([(np.maximum(band*(d<trim*1.3),np.exp(-((d-trim*2.1)/.0024)**4))*gild).ravel(),np.minimum(d,.2).ravel()],1),np.tile([0.,.2],(N,1))]))
    if rim:   # separate metal edging
        b=lambda a: a
        loops=[]
        if cu: loops=[(np.concatenate([P[:,k],P[:1,k]]),np.concatenate([n[:,k],n[:1,k]])) for k,e in ((0,edges[2]),(-1,edges[3])) if e]
        else:
            if all(edges): 
                per=np.concatenate([P[:,0],P[-1,1:],P[-2::-1,-1],P[0,-2::-1]]); pn=np.concatenate([n[:,0],n[-1,1:],n[-2::-1,-1],n[0,-2::-1]]); loops=[(per,pn)]
            else:
                loops=[(p,q) for p,q,e in ((P[0],n[0],edges[0]),(P[-1],n[-1],edges[1]),(P[:,0],n[:,0],edges[2]),(P[:,-1],n[:,-1],edges[3])) if e]
        for p,q in loops: tube(m,p+q*.001,rim[1],rim[0],bone if not isinstance(bone,np.ndarray) else bone.reshape(N,-1)[0:1].repeat(1,0),k=6,wear=.8)
    if rivets:
        L=[]
        def along(p,q,inw):
            s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); k=max(2,int(s[-1]/rivets)); t=(np.arange(k)+.5)/k*s[-1]
            for a in t: 
                i=min(np.searchsorted(s,a),len(p)-1); L.append((p[i]+inw[i]*rivin,q[i]))
        if edges[2]: along(P[:,0],n[:,0],nrm(P[:,1]-P[:,0]))
        if edges[3]: along(P[:,-1],n[:,-1],nrm(P[:,-2]-P[:,-1]))
        if not cu and edges[0]: along(P[0],n[0],nrm(P[1]-P[0]))
        if not cu and edges[1]: along(P[-1],n[-1],nrm(P[-2]-P[-1]))
        for p,q in L: rivet(m,p,q,rivr,rivmat,bone if not isinstance(bone,np.ndarray) else bone.reshape(N,-1)[N//2])
def _bone(bone,n):
    return np.repeat(bone.reshape(1,-1),n,0) if isinstance(bone,np.ndarray) else bone
def rivet(m,p,n,r,mat,bone):
    n=nrm(n); x=nrm(np.cross(n,[.3,.5,.81])); y=np.cross(n,x); P=[]; k=8
    for rr,h in ((1.15,-.2),(1.0,.35),(.6,.72)):
        for i in range(k): a=2*np.pi*i/k; P.append(p+r*(rr*(np.cos(a)*x+np.sin(a)*y)+h*n))
    P.append(p+r*.85*n); F=[[i,(i+1)%k,k+(i+1)%k,k+i] for i in range(k)]+[[k+i,k+(i+1)%k,2*k+(i+1)%k,2*k+i] for i in range(k)]
    P=np.array(P); F=np.array(F); T=np.array([[2*k+i,2*k+(i+1)%k,3*k,3*k] for i in range(k)])
    m.add(P,np.concatenate([F,T]),mat,_bone(bone,len(P)),wear=np.r_[np.zeros(k),np.ones(k)*.5,np.ones(k+1)],cav=np.r_[np.ones(k),np.zeros(2*k+1)])
def tube(m,p,r,mat,bone,k=8,wear=.5,closed=False,twist=0.,flat=1.,up=None,cap=True):
    p=np.asarray(p,float); n=len(p); r=np.broadcast_to(r,(n,)); t=nrm(np.gradient(p,axis=0)) if not closed else nrm(np.roll(p,-1,0)-np.roll(p,1,0))
    if up is None: up=V(.13,.31,.94)
    up=np.broadcast_to(up,(n,3)); x=nrm(np.cross(t,up)); y=np.cross(x,t); a=np.arange(k)*2*np.pi/k
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
    A=a[None]+twist*s[:,None]; P=p[:,None]+r[:,None,None]*(np.cos(A)[...,None]*x[:,None]+flat*np.sin(A)[...,None]*y[:,None])
    idx=np.arange(n*k).reshape(n,k); F=[]
    rg=range(n if closed else n-1)
    for i in rg:
        j=(i+1)%n; F.append(np.stack([idx[i],np.roll(idx[i],-1),np.roll(idx[j],-1),idx[j]],1))
    P=P.reshape(-1,3); 
    if cap and not closed:
        c0=len(P); P=np.concatenate([P,p[:1],p[-1:]]); F.append(np.stack([np.roll(idx[0],-1),idx[0],np.full(k,c0),np.full(k,c0)],1)); F.append(np.stack([idx[-1],np.roll(idx[-1],-1),np.full(k,c0+1),np.full(k,c0+1)],1))
    uv=np.zeros((len(P),2)); uv[:n*k,0]=np.tile(a,n)*r.mean(); uv[:n*k,1]=np.repeat(s,k)
    m.add(P,np.concatenate(F),mat,_bone(bone,len(P)),uv,np.full(len(P),wear))
class Fit:
    """radial profile of a body segment around an axis, so plates follow the anatomy"""
    def __init__(s,body,bones,A,B,front,nt=72,ns=40,lo=-.1,hi=1.1,sm=2):
        W=body.W[:,[BI[b] for b in bones]].sum(1); ok=W>.45
        F=[f for f,g in zip(body.f,body.g) if g=='body' and all(ok[i] for i in f)]
        bvh=BVHTree.FromPolygons([Vector(p) for p in body.v],F)
        s.A=np.asarray(A,float); s.B=np.asarray(B,float); s.L=np.linalg.norm(s.B-s.A); s.y=nrm(s.B-s.A); f=np.asarray(front,float); s.f=nrm(f-s.y*(f@s.y)); s.r=np.cross(s.f,s.y)
        s.nt=nt;s.ns=ns;s.lo=lo;s.hi=hi; R=np.full((nt,ns),np.nan)
        for i in range(nt):
            a=2*np.pi*i/nt; d=np.cos(a)*s.f+np.sin(a)*s.r
            for j in range(ns):
                c=s.A+s.y*s.L*(lo+(hi-lo)*j/(ns-1)); h=bvh.ray_cast(Vector(c+d*1.0),Vector(-d),1.0)
                if h[0] is not None: R[i,j]=1.0-h[3]
        # fill holes from neighbours
        from scipy.ndimage import gaussian_filter
        m=np.isfinite(R); 
        for sg in (1,2,4,8,16):
            if m.all(): break
            w=gaussian_filter(m.astype(float),sg,mode=('wrap','nearest')); g=gaussian_filter(np.where(m,R,0),sg,mode=('wrap','nearest'))/np.maximum(w,1e-6)
            fill=(~m)&(w>.02); R[fill]=g[fill]; m=np.isfinite(R)
        s.R=gaussian_filter(R,sm,mode=('wrap','nearest'))
    def rad(s,th,t):
        from scipy.ndimage import map_coordinates
        th=np.asarray(th,float); t=np.asarray(t,float); th,t=np.broadcast_arrays(th,t)
        i=(np.degrees(th)%360)/360*s.nt; j=np.clip((t-s.lo)/(s.hi-s.lo)*(s.ns-1),0,s.ns-1)
        R=np.concatenate([s.R,s.R[:2]],0); sh=i.shape; return map_coordinates(R,[np.atleast_1d(i),np.atleast_1d(j)],order=1,mode='nearest').reshape(sh)
    def pt(s,th,t,off=0.,flat=0.):
        """th radians from front; off metres outwards"""
        th,t,off=np.broadcast_arrays(np.asarray(th,float),np.asarray(t,float),np.asarray(off,float))
        r=s.rad(th,t)+off; d=np.cos(th)[...,None]*s.f+np.sin(th)[...,None]*s.r
        return s.A+s.y*s.L*t[...,None]+d*r[...,None]
def UVg(nu,nv,u0,u1,v0,v1):
    return np.meshgrid(np.linspace(u0,u1,nu),np.linspace(v0,v1,nv),indexing='ij')
def body_patch(m,body,mat,off,sel,scale=1.):
    """skinned skin/cloth layer from the body mesh; sel(vertex mask)"""
    F=[f for f,g in zip(body.f,body.g) if g=='body' and all(sel[i] for i in f)]
    used=np.unique([i for f in F for i in f]); mp=-np.ones(len(body.v),int); mp[used]=np.arange(len(used)); F=np.array([[mp[i] for i in (f if len(f)==4 else list(f)+[f[-1]])] for f in F])
    P=body.v[used]; n=np.zeros_like(P); a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; fn=np.cross(b-a,c-a)
    for k in range(4): np.add.at(n,F[:,k],fn)
    n=nrm(n); th=np.arctan2(P[:,0],-P[:,1])
    m.add(P+n*off,F,mat,body.W[used],np.stack([P[:,0]+P[:,1]*.7,P[:,2]],1)*scale,cav=np.zeros(len(P))); return P,n
