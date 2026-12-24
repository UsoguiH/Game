"""Fast grey preview: numba z-buffer with facet shading."""
import numpy as np,numba as nb
@nb.njit(cache=True,fastmath=True)
def tri(P,Z,F,X,C,zb,im,L):
    H,W=zb.shape
    for f in range(len(F)):
        for k in range(2):
            a=F[f,0]; b=F[f,1+k]; c=F[f,2+k]
            if c<0 or c==b: continue
            if Z[a]<.1 or Z[b]<.1 or Z[c]<.1: continue
            x0,y0,x1,y1,x2,y2=P[a,0],P[a,1],P[b,0],P[b,1],P[c,0],P[c,1]; D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if abs(D)<1e-9: continue
            lx=max(0,int(min(x0,x1,x2))); hx=min(W-1,int(max(x0,x1,x2))+1); ly=max(0,int(min(y0,y1,y2))); hy=min(H-1,int(max(y0,y1,y2))+1)
            if lx>hx or ly>hy: continue
            n0=(X[b,1]-X[a,1])*(X[c,2]-X[a,2])-(X[b,2]-X[a,2])*(X[c,1]-X[a,1]); n1=(X[b,2]-X[a,2])*(X[c,0]-X[a,0])-(X[b,0]-X[a,0])*(X[c,2]-X[a,2]); n2=(X[b,0]-X[a,0])*(X[c,1]-X[a,1])-(X[b,1]-X[a,1])*(X[c,0]-X[a,0]); nn=np.sqrt(n0*n0+n1*n1+n2*n2)+1e-12; s=(n0*L[0]+n1*L[1]+n2*L[2])/nn; s=.30+.70*abs(s)
            for y in range(ly,hy+1):
                for x in range(lx,hx+1):
                    w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/D; w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/D
                    if w1<-1e-4 or w2<-1e-4 or w1+w2>1.0001: continue
                    z=Z[a]*(1-w1-w2)+Z[b]*w1+Z[c]*w2
                    if z<zb[y,x]:
                        zb[y,x]=z
                        for q in range(3): im[y,x,q]=C[q]*s
def draw(items,W,H,q=None,cam=None,bg=None):
    from cam import project,view
    zb=np.full((H,W),1e9,np.float32); im=np.full((H,W,3),(46,52,46),np.float32) if bg is None else bg.astype(np.float32).copy(); L=np.array([.35,-.6,.72])
    for X,F,C in items: X=np.asarray(X,np.float32); p,z=project(X,W,H,q,cam); tri(p.astype(np.float32),z.astype(np.float32),np.asarray(F,np.int64),X,np.array(C,np.float32),zb,im,L)
    return np.clip(im,0,255).astype(np.uint8),zb
