"""Ruined cathedral hall: slab floor, pillars, broken round window, stair, rubble. Built once, saved to data/hall.npz"""
import numpy as np, bpy, bmesh, os, sys
from util import *
from geo import Mesh,gridfaces,tube,plate,UVg
from scipy.spatial import cKDTree
rng=np.random.default_rng(11); LO=[]
def slabs(X,Y):
    """height (m), crack mask, slab id-random for floor points"""
    # rows of irregular slabs, jittered brick layout
    H=1.15; wob=.03*N0(np.stack([X,Y,0*X],-1),.9); y=Y+wob; row=np.floor(y/H); fy=y/H-row
    rr=lambda a,k: np.mod(np.sin(a*127.1+k*311.7)*43758.5453,1.)
    Wd=1.35+.5*rr(row,1); x=(X+.03*N1(np.stack([X,Y,0*X],-1),.9))/Wd+rr(row,2)*3; col=np.floor(x); fx=x-col
    ex=np.minimum(fx,1-fx)*Wd; ey=np.minimum(fy,1-fy)*H; e=np.minimum(ex,ey); idr=rr(row*7.3+col*3.1,5)
    corner=.05*np.maximum(0,N1(np.stack([X,Y,0*X],-1),3.1,2)-.15); e2=e-corner
    # interior fractures: voronoi borders inside randomly chosen slabs
    P=np.stack([X.ravel(),Y.ravel()],1); W=P+.10*np.stack([N0(np.stack([X,Y,0*X],-1),2.3,2).ravel(),N1(np.stack([X,Y,0*X],-1),2.3,2).ravel()],1)
    g=np.random.default_rng(3); pts=g.uniform(-26,26,(4200,2)); d,i=cKDTree(pts).query(W,k=2); br=((d[:,1]**2-d[:,0]**2)/(2*np.linalg.norm(pts[i[:,1]]-pts[i[:,0]],axis=1)+1e-6)).reshape(X.shape)
    has=(N2(np.stack([X,Y,0*X],-1),.35)>-.12); frag=np.sin(i[:,0]*91.7).reshape(X.shape)
    calm=smooth(2.2,5.5,np.hypot(X,Y))   # fighting ground is nearly level
    h=(idr-.5)*(.010+.05*calm)+(fx-.5)*(rr(col+row*5,7)-.5)*(.012+.05*calm)+(fy-.5)*(rr(col+row*3,9)-.5)*(.012+.05*calm)
    h=h+np.where(has,frag*(.004+.022*calm),0)
    gap=smooth(.022,.0,e2); round_=smooth(.05,.0,e2)*.012
    ck=np.where(has,smooth(.012,.0,br),0); rk=np.where(has,smooth(.035,0,br)*.006,0)
    h=h-gap*.045-round_-ck*.026-rk
    h=h+.0025*N0(np.stack([X,Y,0*X],-1),7,3)+.0012*N1(np.stack([X,Y,0*X],-1),41,2)
    h=np.where(e2<0,np.minimum(h,-.03+.01*N1(np.stack([X,Y,0*X],-1),9)),h)
    low=smooth(.05,.30,N1(np.stack([X+31,Y,0*X],-1),.42,2))  # shallow basins hold water
    h=h-low*.012
    return h,np.maximum(gap,ck),idr,low
def heap(X,Y):
    """rubble mound under the window and drifts at pillar feet"""
    d=np.hypot((X+1.5)/9.0,(Y-29)/6.5); m=np.clip(1-d,0,1)**1.3*3.6
    m=m+np.clip(1-np.hypot((X-9.5)/4.0,(Y-15)/4.0),0,1)**1.4*1.1+np.clip(1-np.hypot((X+10)/4.5,(Y-10)/4.0),0,1)**1.4*1.0
    return m*(1+.25*N0(np.stack([X,Y,0*X],-1),.8,3))
def stone_variants(n=14,lo=False):
    out=[]
    for k in range(n):
        g=np.random.default_rng(100+k); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.)
        s=g.uniform([.7,.5,.35],[1.2,1.,.8]); 
        for v in bm.verts: v.co=[v.co[i]*s[i] for i in range(3)]
        for q in range(g.integers(3,7)):
            nn=nrm(g.normal(size=3)*[1,1,.8]); r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=nn*g.uniform(.20,.40),plane_no=nn,clear_outer=True); 
            ed=[e for e in bm.edges if e.is_boundary]
            if ed: bmesh.ops.edgenet_fill(bm,edges=ed)
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.03 if lo else .022,segments=1,affect='EDGES',profile=.6); bmesh.ops.triangulate(bm,faces=bm.faces[:]); 
        for q in range(0 if lo else 2): 
            L=[e for e in bm.edges if e.calc_length()>.13]; 
            if L: bmesh.ops.subdivide_edges(bm,edges=L,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        P=np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); F=np.array([[v.index for v in f.verts] for f in bm.faces]); d=nrm(P); P=P+d*(.030*N0(P+k*7,3,2)+.012*N1(P+k*3,11,2))[:,None]; out.append((P,F)); bm.free()
    return out
def scatter(m,lib,pos,size,g,mat='rubble',flat=.6,sink=.25):
    P=[];F=[];n=0;A=[];U=[]
    from scipy.spatial.transform import Rotation as Ro
    for p,s in zip(pos,size):
        v,f=(LO if s<.13 or np.hypot(p[0],p[1])>17 else lib)[g.integers(len(lib))]; r=Ro.from_euler('zyx',[g.uniform(0,6.28),g.normal()*.45,g.normal()*.45]).as_matrix(); q=(v*[1,1,flat+(1-flat)*g.random()]*s)@r.T; q[:,2]+=-q[:,2].min()*(1-sink); q=q+p; P.append(q); F.append(f+n); n+=len(v); A.append(np.full(len(v),g.random())); U.append((v[:,:2]+v[:,2:]*.7)*s+g.random(2)*3)
    P=np.concatenate(P);F=np.concatenate(F);A=np.concatenate(A); m.P.append(P)
    F4=np.concatenate([F,F[:,2:3]],1); m.F.append(F4+m.n); 
    from geo import MATS
    if mat not in MATS: MATS.append(mat)
    m.M.append(np.full(len(F),MATS.index(mat))); m.W.append(np.zeros((len(P),1),np.float32)); m.A.append(np.stack([0*A,0*A,A],1)); m.UV.append(np.concatenate(U)); m.n+=len(P)
def addg(m,P,mat,uv=None,cu=False,wear=None,cav=None,rnd=None,flip=False):
    from geo import MATS
    nu,nv=P.shape[:2]; F=gridfaces(nu,nv,cu); F=F[:,::-1] if flip else F
    if mat not in MATS: MATS.append(mat)
    N=nu*nv; m.P.append(P.reshape(-1,3)); m.F.append(F+m.n); m.M.append(np.full(len(F),MATS.index(mat))); m.W.append(np.zeros((N,1),np.float32)); z=np.zeros(N)
    m.A.append(np.stack([z if wear is None else wear.ravel(),z if cav is None else cav.ravel(),np.full(N,rng.random()) if rnd is None else rnd.ravel()],1)); m.UV.append(np.zeros((N,2)) if uv is None else uv.reshape(-1,2)); m.n+=N
def pillar(m,cx,cy,w,top,near,seed):
    """square pier in block courses, broken edges, plinth"""
    step=.055 if near==2 else .11 if near==1 else .3; cours=1.05; nz=int(top/step)+1; per=[]
    nn=max(6,int(w/step)); h=w/2
    a=np.linspace(-h,h,nn+1)[:-1]; P2=np.concatenate([np.stack([a,-h+0*a],1),np.stack([h+0*a,a],1),np.stack([-a,h+0*a],1),np.stack([-h+0*a,-a],1)]); nr=np.concatenate([np.tile(q,(nn,1)) for q in ((0,-1),(1,0),(0,1),(-1,0))]); arc=np.arange(4*nn)*w/nn
    z=np.linspace(-.05,top,nz); X=P2[:,None,0]+0*z[None]; Y=P2[:,None,1]+0*z[None]; Z=0*X+z[None]
    # plinth steps
    ex=.34*smooth(1.15,1.05,Z)+.14*smooth(1.55,1.45,Z)+.10*smooth(top*.80,top*.80+.1,Z)*0
    row=np.floor(Z/cours+.2*np.sin(seed)); fz=np.mod(Z/cours+.2*np.sin(seed),1); ez=np.minimum(fz,1-fz)*cours
    bl=1.1; q=(arc[:,None]+.5*bl*np.mod(row,2))/bl; fb=np.mod(q,1); eb=np.minimum(fb,1-fb)*bl; id_=np.mod(np.sin(np.floor(q)*12.9+row*78.2+seed*3)*43758.5,1); e=np.minimum(ez,eb)
    p3=np.stack([X+cx,Y+cy,Z],-1); chips=np.maximum(0,N0(p3,.9,3)-.12)*.22; cor=np.minimum(np.abs(np.abs(X)-h)+np.abs(np.abs(Y)-h),1.); edge=smooth(.45,0,cor)
    d=-.030*smooth(.03,0,e)-(id_-.5)*.025-chips*(.25+1.2*edge)-.012*N1(p3,4,2)*1.0-.06*edge*np.maximum(0,N1(p3,1.6,2)+.1)
    d=d+ex; corner=nrm(np.stack([np.sign(X)*(np.abs(X)>h-.02)+0*X,np.sign(Y)*(np.abs(Y)>h-.02)],-1)+nr[:,None]*1.0)
    # push mostly along the face normal, diagonal at the corners
    s=1+(ex/h); PX=X*s+nr[:,None,0]*(d-ex); PY=Y*s+nr[:,None,1]*(d-ex)
    cut=smooth(top-3.2,top,Z+2.2*N0(np.stack([X+cx,Y+cy,0*X],-1),.6,2)) if top<24 else 0*Z
    Zc=Z-cut*(Z-(top-2.8+1.6*N1(np.stack([X+cx,Y+cy,0*X],-1),.9,2)))*.8
    P=np.stack([PX+cx,PY+cy,Zc],-1); addg(m,P,'pillar',np.stack([arc[:,None]+0*Z+seed,Z],-1),cu=True,cav=smooth(.05,0,e)+chips*2,wear=edge,rnd=id_)
    if top<24: c=P[:,-1]; ctr=c.mean(0); addg(m,np.stack([c,np.repeat(ctr[None],len(c),0)],1),'pillar',cu=True)
def build():
    m=Mesh(); lib=stone_variants(); LO.extend(stone_variants(lo=True)); print('stone verts',np.mean([len(a) for a,b in lib]),np.mean([len(a) for a,b in LO])); g=np.random.default_rng(7)
    # ---- floor: fine centre, coarser surround
    def floor(x0,x1,y0,y1,step,hole=None,drop=0.):
        x=np.arange(x0,x1+step/2,step); y=np.arange(y0,y1+step/2,step); X,Y=np.meshgrid(x,y,indexing='ij'); h,c,i,low=slabs(X,Y); h=h+heap(X,Y)-drop
        F=gridfaces(len(x),len(y)); P=np.stack([X,Y,h],-1).reshape(-1,3)
        if hole is not None:
            cc=P[F].mean(1); F=F[~((cc[:,0]>hole[0])&(cc[:,0]<hole[1])&(cc[:,1]>hole[2])&(cc[:,1]<hole[3]))]
        from geo import MATS
        if 'floor' not in MATS: MATS.append('floor')
        m.P.append(P); m.F.append(F+m.n); m.M.append(np.full(len(F),MATS.index('floor'))); m.W.append(np.zeros((len(P),1),np.float32)); m.A.append(np.stack([low.ravel(),c.ravel(),i.ravel()],1)); m.UV.append(P[:,:2]); m.n+=len(P)
    floor(-4,4,-5,5,.0145); floor(-10,10,-13,15,.05,(-4,4,-5,5)); floor(-26,26,-24,40,.2,(-10,10,-13,15))
    # ---- pillars both sides, fading into the mist
    for i,y in enumerate(np.arange(-17.5,34,7.0)):
        for x,w in ((-7.6,2.3),(7.6,2.3),(-14.6,2.5),(14.6,2.5),(-21.5,2.6),(21.5,2.6)):
            top=26 if g.random()>.22 else g.uniform(9,17); near=2 if abs(x)<8 and -4<y<11 else 1 if abs(x)<15 else 0
            pillar(m,x+g.normal()*.1,y+g.normal()*.12,w,top,near,g.random()*50)
    # ---- end wall with the broken round window (outer radius 6.2 m, centre 11.5 m)
    yw=33.; zc=11.5; R0=6.2; na,nr_=200,40; a=np.linspace(0,2*np.pi,na+1)[:-1]
    out=np.minimum(23/np.maximum(np.abs(np.cos(a)),1e-3),np.where(np.sin(a)>0,16./np.maximum(np.sin(a),1e-3),12.5/np.maximum(-np.sin(a),1e-3))); br=.35*np.maximum(0,N0(np.stack([np.cos(a)*2,np.sin(a)*2,0*a],1),1.6,3)+.15)*3; r0=R0+br
    t=np.linspace(0,1,nr_)**1.6; r=r0[:,None]+(out-r0)[:,None]*t[None]; P=np.stack([np.cos(a)[:,None]*r,yw+0*r,zc+np.sin(a)[:,None]*r],-1); P[...,1]+=.12*N0(P,.5,3)-.05*smooth(.06,0,np.abs(np.mod(P[...,2],1.05)-.5)-.45); addg(m,P,'pillar',P[...,[0,2]],cu=True)
    P=np.stack([np.cos(a)[:,None]*r0[:,None]+0*t[:8][None],yw+np.linspace(0,1.7,8)[None]+0*r0[:,None],zc+np.sin(a)[:,None]*r0[:,None]+0*t[:8][None]],-1); addg(m,P,'pillar',P[...,[0,1]],cu=True)
    # tracery: rings and spokes, some gone
    def bar(p,q,r):
        k=14; s=np.linspace(0,1,k)[:,None]; c=p+(q-p)*s; c=c+.05*np.stack([N0(c,1.1),0*c[:,0],N1(c,1.1)],1); tube(m2,c,r*(1+.18*N0(c,2.2)),'pillar','world',k=6,up=V(0,1,0),flat=1.5)
    m2=Mesh(); gone={2,3,7}
    for k in range(12):
        th=2*np.pi*(k+.5)/12; d=V(np.cos(th),0,np.sin(th)); c=V(0,yw+.8,zc)
        if k in gone: 
            bar(c+d*R0,c+d*(R0-g.uniform(.6,1.9)),.19); continue
        bar(c+d*1.9,c+d*(R0+.1),.19)
    for rr,sk in ((1.9,.16),(4.1,.15)):
        for k in range(24):
            if rr>3 and k in (4,5,6,7,13,14,15,22): continue
            if rr<3 and k in (5,6,7): continue
            t0,t1=2*np.pi*k/24,2*np.pi*(k+1.05)/24; c=V(0,yw+.8,zc); bar(c+rr*V(np.cos(t0),0,np.sin(t0)),c+rr*V(np.cos(t1),0,np.sin(t1)),sk)
    # ---- collapsed stair below the window
    for k in range(11):
        z=.0+.32*k; y=21.5+.72*k
        for q in range(6):
            x0=-5.4+1.8*q
            if g.random()<.10+.03*k or (q>3 and k>5): continue
            v,f=lib[g.integers(len(lib))]
            u,vv=UVg(16,16,-1,1,-1,1); jj=g.normal(size=3)*[.05,.05,.03]; sx,sy,sz=.90,.46,.17
            P=np.stack([np.sign(u)*np.abs(u)**.25*sx,np.sign(vv)*np.abs(vv)**.25*sy,sz*np.sqrt(np.clip(1-np.maximum(np.abs(u),np.abs(vv))**10,0,1))],-1); P=P+.05*N0(P+k+q*3,2.2,2)[...,None]*V(0,0,1); R=rot(V(0,1,0),g.normal()*4)@rot(V(1,0,0),g.normal()*4); P=P@R.T+V(x0+.9,y,z)+jj; addg(m,P,'pillar',P[...,:2])
            S=np.concatenate([P[:,0],P[-1,1:],P[-2::-1,-1],P[0,-2:0:-1]]); addg(m,np.stack([S,S-V(0,0,.9)],1),'pillar',np.stack([S[:,[0,1]],S[:,[0,1]]-.9],1),cu=True,flip=False)
    # ---- rubble
    def fl(p): h,_,_,_=slabs(p[:,0],p[:,1]); return h+heap(p[:,0],p[:,1])
    def drop(n,f,s0,s1,mn=None,pw=2.5):
        p=f(n); z=fl(p); s=s0+(s1-s0)*g.random(n)**pw; 
        if mn is not None: k=np.hypot(p[:,0],p[:,1])>mn+s*.7; p,z,s=p[k],z[k],s[k]
        scatter(m,lib,np.column_stack([p,z-.004]),s,g)
    clump=lambda n,x,y,sx,sy: np.column_stack([g.normal(x,sx,n),g.normal(y,sy,n)])
    drop(5200,lambda n:np.column_stack([g.uniform(-6,6,n),g.uniform(-9,8,n)]),.008,.035)       # grit everywhere
    drop(900,lambda n:np.column_stack([g.uniform(-8,8,n),g.uniform(-10,12,n)]),.03,.12,2.3)
    for cx,cy,k in ((-3.6,-3.4,90),(3.9,-2.6,90),(-4.4,2.5,110),(4.6,3.2,110),(-5.8,-6.5,80),(5.6,-7,80),(-5.6,7.5,120),(5.8,8.5,120),(2.8,-4.6,60),(-2.4,-4.9,50),(3.6,5.6,60),(-3.2,5.4,50)):
        drop(k*3,lambda n:clump(n,cx,cy,.9,.7),.012,.07,2.1); drop(k//3,lambda n:clump(n,cx,cy,.75,.6),.08,.38,2.4)
    drop(700,lambda n:np.column_stack([g.normal(-1.5,4.0,n),g.normal(26,3.6,n)]),.15,1.25)
    drop(500,lambda n:np.column_stack([g.uniform(-20,20,n),g.uniform(-12,30,n)]),.06,.5,4.5)
    for sx in (-1,1): drop(420,lambda n:np.column_stack([sx*7.6+g.normal(0,1.5,n),g.uniform(-16,30,n)]),.06,.65,3.5)
    r2=m2.done(); A=dict(P=np.concatenate(m.P+[r2['P']]).astype(np.float32),F=np.concatenate(m.F+[r2['F']+m.n]),M=np.concatenate(m.M+[r2['M']]),A=np.concatenate(m.A+[r2['A']]).astype(np.float32),UV=np.concatenate(m.UV+[r2['UV']]).astype(np.float32))
    from geo import MATS
    A['mats']=np.array(MATS); return A
if __name__=='__main__':
    import time; t=time.time(); a=build(); np.savez(DATA+'/hall.npz',**a); print('hall',len(a['P']),len(a['F']),a['mats'],time.time()-t)
