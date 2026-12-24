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
