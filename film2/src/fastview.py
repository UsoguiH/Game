"""Quick clay picture of posed fighters without the renderer (z-buffer splat of triangles)."""
import numpy as np,cv2
def tris(m):
    l,c=m['loops'],m['count']; s=np.concatenate([[0],np.cumsum(c)[:-1]]); T=[]
    for k in range(3,int(c.max())+1):
        ix=s[c>=k]; T.append(np.stack([l[ix],l[ix+k-2],l[ix+k-1]],1))
    return np.concatenate(T)
def draw(items,L,R,f,W,H,bg=(150,190,165)):
    """items: (P,T,colour); camera L,R(world->cam rows x,y down,z),f in pixels"""
    im=np.full((H,W,3),bg,np.float32); Z=np.full((H,W),1e9,np.float32); A=[]
    for P,T,col in items:
        C=(P-L)@R.T; z=C[:,2]; ok=(z[T]>.05).all(1); T=T[ok]; p=np.stack([C[:,0]/np.maximum(z,.05)*f+W/2,C[:,1]/np.maximum(z,.05)*f+H/2],1); a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; lit=.25+.75*np.abs(n@np.array([.35,-.5,.79])); q=p[T]; A.append((z[T].mean(1),q,(np.array(col)[None]*lit[:,None])))
    zz=np.concatenate([a[0] for a in A]); q=np.concatenate([a[1] for a in A]); c=np.concatenate([a[2] for a in A]); k=(q[...,0].max(1)>0)&(q[...,0].min(1)<W)&(q[...,1].max(1)>0)&(q[...,1].min(1)<H); zz,q,c=zz[k],q[k],c[k]; o=np.argsort(-zz); im=im.astype(np.uint8).copy(); q8=np.round(q*8).astype(np.int32)
    for i in o: cv2.fillConvexPoly(im,q8[i],c[i].tolist(),cv2.LINE_8,3)
    return im
def look(L,T,roll=0):
    L=np.array(L,float); f=np.array(T,float)-L; f/=np.linalg.norm(f); x=np.cross(f,[0,0,1]); x/=np.linalg.norm(x); d=np.cross(f,x); r=np.radians(roll); R=np.stack([x,d,f]); return L,np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])@R
