"""Measure the camera of the reference duel: per-frame rotation (yaw,pitch,roll) + zoom relative to frame 1, from background features only."""
import cv2,numpy as np,sys
from util import DATA
from scipy.optimize import least_squares
D='/tmp/fs/trk/'; F=30.*1600/36; n=int(sys.argv[1]) if len(sys.argv)>1 else 370
rd=lambda i: cv2.imread(D+'%03d.jpg'%i,0); a=rd(1); H,W=a.shape; m=np.zeros_like(a); m[60:470,100:560]=255; m[60:470,980:1500]=255; m[100:150,440:480]=0; m[20:170,1480:]=0; m[20:170,:120]=0
cv2.setRNGSeed(1); sf=cv2.SIFT_create(3000,contrastThreshold=.008); ka,da=sf.detectAndCompute(a,m); pa=np.array([k.pt for k in ka]); bf=cv2.BFMatcher(); C=np.array([W/2,H/2])
def proj(q,p):
    y,x,r,z=q; d=np.c_[(p-C)/F,np.ones(len(p))]; cy,sy,cx,sx,c,s=np.cos(y),np.sin(y),np.cos(x),np.sin(x),np.cos(r),np.sin(r)
    R=np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); e=d@R.T; return e[:,:2]/e[:,2:]*F*np.exp(z)+C
out=[]; q=np.zeros(4)
for i in range(1,n+1):
    b=rd(i); kb,db=sf.detectAndCompute(b,None); pb=np.array([k.pt for k in kb]); mt=[x for x,y in bf.knnMatch(da,db,k=2) if x.distance<.78*y.distance]; A=pa[[x.queryIdx for x in mt]]; B=pb[[x.trainIdx for x in mt]]
    ok=np.linalg.norm(A-B,axis=1)<170; A,B=A[ok],B[ok]; g=0; r=None
    if len(A)>12:
        _,in_=cv2.estimateAffinePartial2D(A,B,ransacReprojThreshold=5); k=in_.ravel()>0
        if k.sum()>10: r=least_squares(lambda v:(proj(v,A[k])-B[k]).ravel(),q,loss='soft_l1',f_scale=2.); q=r.x; g=k.sum()
    out.append([*q,g,np.median(np.abs(r.fun)) if r is not None else 99])
o=np.array(out); np.save(DATA+'/gamecam.npy',o)
for i in range(0,n,6): print(i,'yaw %.2f pitch %.2f roll %.2f zoom %.3f  n=%d err=%.1f'%(*np.degrees(o[i,:3]),np.exp(o[i,3]),o[i,4],o[i,5]))
