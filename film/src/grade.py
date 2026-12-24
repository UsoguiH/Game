"""Linear EXR -> graded picture: bloom, lens distortion, fringing, flare, vignette, tone, grain."""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
def load(p):
    import OpenEXR
    with OpenEXR.File(p) as f:
        c=f.channels(); k=next(q for q in ('RGB','RGBA','Combined','ViewLayer.Combined') if q in c) if any(q in c for q in ('RGB','RGBA','Combined','ViewLayer.Combined')) else None
        x=c[k].pixels[...,:3] if k else np.stack([c[q].pixels for q in 'RGB'],-1)
    return np.maximum(np.nan_to_num(np.asarray(x,np.float32)),0)
def tone(x):
    a=.20*(np.maximum(x,1e-6)/.20)**1.22*1.06; y=np.where(a<.55,a,.55+.45*(1-np.exp(-(a-.55)/.45))); return np.clip(np.where(y<.0031308,12.92*y,1.055*np.maximum(y,1e-6)**(1/2.4)-.055),0,1)
def finish(x,out=(1920,804),grain=.009,seed=0,exposure=1.,bloom=.16,sat=1.0,vig=.20,ca=.0011,barrel=.018):
    h,w=x.shape[:2]; x=x*exposure; s=w/1280
    b=sum(cv2.GaussianBlur(np.minimum(x,12),(0,0),k*s)*g for k,g in ((3,.40),(12,.33),(45,.27))); x=x*(1-bloom)+b*bloom
    W,H=out; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=(xx+.5)/W*2-1; v=((yy+.5)/H*2-1)*H/W; r2=u*u+v*v; ch=[]
    for c,k in enumerate((1+ca,1.,1-ca)):
        f=(1+barrel*r2)/(1+barrel*(1+(H/W)**2))*k; ch.append(cv2.remap(x[...,c],((u*f+1)/2*w-.5),((v*f*W/H+1)/2*h-.5),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT))
    y=np.maximum(np.stack(ch,-1),0); y=y+np.clip(y-cv2.GaussianBlur(y,(0,0),1.1),-.05,.05)*.35; y=np.maximum(y,0)*(1-vig*np.clip(r2,0,1.2)**1.3)[...,None]
    l=y@np.array([.2126,.7152,.0722],np.float32); y=l[...,None]+(y-l[...,None])*sat; y=np.maximum(y,0)
    d=tone(y); d=.030*np.array([.82,1.05,.98])+d*(1-.030); g=np.random.default_rng(seed); n=g.normal(size=(H,W)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.75); n/=n.std(); L=d.mean(-1,keepdims=True); return np.clip(d+n[...,None]*grain*(.35+1.3*np.sqrt(np.clip(L*(1-L),0,1))),0,1).astype(np.float32)
def save(p,d): cv2.imwrite(p,(np.clip(d,0,1)[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
