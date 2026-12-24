"""Small numpy helpers shared by every module."""
import numpy as np, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,'data'); OUT=os.path.join(ROOT,'out')
def nrm(v,axis=-1):
    v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=axis,keepdims=True),1e-9)
def V(*a): return np.array(a,float)
def rot(axis,deg):
    a=nrm(axis); t=np.radians(deg); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def frame(p,y,x):
    """4x4 with Y along y, X as close to x as possible."""
    y=nrm(y); x=np.asarray(x,float); x=nrm(x-y*np.dot(x,y)); z=np.cross(x,y)
    M=np.eye(4); M[:3,0]=x; M[:3,1]=y; M[:3,2]=z; M[:3,3]=p; return M
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a+1e-12),0,1); return t*t*(3-2*t)
def qfrom(R):
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(R)
def slerpM(A,B,t):
    """rotation blend of two 3x3"""
    from scipy.spatial.transform import Rotation as Ro
    d=Ro.from_matrix(A.T@B).as_rotvec(); return A@Ro.from_rotvec(d*t).as_matrix()
class Noise:
    def __init__(s,seed=0,n=32):
        s.n=n; s.g=np.random.default_rng(seed).random((n,n,n)).astype(np.float32)*2-1
    def __call__(s,p,f=1.0,oct=1,gain=.5):
        p=np.asarray(p,float); out=np.zeros(p.shape[:-1]); a=1.
        for o in range(oct):
            q=p*f*2**o+17.3*o; i=np.floor(q).astype(int); w=q-i; w=w*w*(3-2*w); n=s.n; r=0
            for dx in (0,1):
                for dy in (0,1):
                    for dz in (0,1):
                        c=s.g[(i[...,0]+dx)%n,(i[...,1]+dy)%n,(i[...,2]+dz)%n]
                        r=r+c*(w[...,0] if dx else 1-w[...,0])*(w[...,1] if dy else 1-w[...,1])*(w[...,2] if dz else 1-w[...,2])
            out+=a*r; a*=gain
        return out
N0=Noise(1); N1=Noise(2); N2=Noise(3)
