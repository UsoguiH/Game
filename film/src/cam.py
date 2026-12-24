"""The duel camera: one fixed viewpoint behind the Reed's shoulder, plus the measured rotation/zoom of the reference, frame by frame."""
import numpy as np
from util import *
FN=30/36.                    # focal length / picture width
_T=None
def track(f):
    global _T
    if _T is None: _T=np.load(DATA+'/gamecam.npy')[:,:4]
    f=np.clip(f,0,len(_T)-1); i=int(f); j=min(i+1,len(_T)-1); return _T[i]*(1-(f-i))+_T[j]*(f-i)
def Rq(q):
    y,x,r=q[:3]; cy,sy,cx,sx,c,s=np.cos(y),np.sin(y),np.cos(x),np.sin(x),np.cos(r),np.sin(r)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
def base(yaw,pitch,roll):
    """world->camera, x right, y down, z forward. yaw + turns right, pitch + looks up, roll + makes the floor run downhill to the right"""
    a,p,r=np.radians([yaw,pitch,roll]); f=V(np.sin(a)*np.cos(p),np.cos(a)*np.cos(p),np.sin(p)); x=V(np.cos(a),-np.sin(a),0); d=np.cross(f,x); X=np.cos(r)*x+0; M=np.stack([x,d,f]); return np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])@M
try: CAM=np.load(DATA+'/basecam.npy')
except Exception: CAM=np.array([.3,-5.3,1.5,0,-3,9.])
def view(q=None,cam=None):
    c=CAM if cam is None else cam; R=base(*c[3:6]); z=1.
    if q is not None: R=Rq(q)@R; z=np.exp(q[3])
    return c[:3],R,FN*z
def project(P,W,H,q=None,cam=None):
    L,R,f=view(q,cam); X=(np.asarray(P,float)-L)@R.T; z=np.maximum(X[...,2],.05); return np.stack([X[...,0]/z*f*W+W/2,X[...,1]/z*f*W+H/2],-1),X[...,2]

_S=None
def shot(f):
    """the camera of the film: the measured path with its tracking jitter removed, the weight of an operated camera, and a push from every hit"""
    global _S
    if _S is None:
        import pickle; n=420; t=np.arange(n,dtype=float); q=np.array([track(x) for x in t]); r=np.arange(-14,15)
        def sm(a,sg): k=np.exp(-r**2/(2*sg*sg)); k/=k.sum(); return np.stack([np.convolve(np.pad(a[:,c],14,mode='edge'),k,'valid') for c in range(a.shape[1])],1)
        q=sm(sm(q,3.2),2.4); T=t/24; w=lambda *p: sum(a*np.sin(2*np.pi*h*T+c) for a,h,c in p)
        life=np.stack([w((.13,.23,0),(.07,.51,1.3),(.018,1.7,.4)),w((.11,.19,2.),(.06,.43,.2),(.018,1.9,2.2)),w((.10,.13,.7),(.05,.37,1.9)),w((.16,.11,1.),)],1)*np.radians([1,1,1,1.])[None]*1.
        life[:,3]=life[:,3]*1.2; q=q+life
        for hf,(nm,P,d) in pickle.load(open(DATA+'/keys.pkl','rb'))[2].items():
            k={'blow1':.55,'blow2':.62,'blow3':1.25,'blow4':.62,'blow5':.95,'kick':.60,'charge':.85,'cut1':.50,'cut2':.60,'cut3':.75,'finish':1.7,'burst2':.9}[nm]; a=(t-hf)/24; on=(a>=0)*1.; g=on*np.exp(-a.clip(0)/.15); sx=1 if d[0]>=0 else -1
            q[:,0]+=np.radians(.30*k*sx)*g*np.sin(2*np.pi*5.2*a); q[:,1]+=np.radians(.42*k)*g*np.sin(2*np.pi*6.1*a+.3)*on; q[:,2]+=np.radians(.26*k*sx)*g*np.sin(2*np.pi*4.3*a)
            q[:,3]+=.016*k*on*(1-np.exp(-a.clip(0)/.05))*np.exp(-a.clip(0)/.42)      # leans in, then lets go
        q[:,3]+=.045*smooth(318,392,t)                                               # slow push at the end
        _S=q
    f=np.clip(f,0,len(_S)-1); i=int(f); j=min(i+1,len(_S)-1); return _S[i]*(1-(f-i))+_S[j]*(f-i)
