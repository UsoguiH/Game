"""The look: soft bloom of the lit fog, deep green-black shadows, gold kept, fine grain."""
import numpy as np,cv2,OpenEXR,sys
def exr(p):
    with OpenEXR.File(p) as f:
        ch=f.parts[0].channels if len(f.parts)==1 else {k:v for q in f.parts for k,v in q.channels.items()}; R={}
        for k,v in ch.items(): R[k]=v.pixels
    c=next(v for k,v in R.items() if 'Combined' in k); m=next((v for k,v in R.items() if 'Mist' in k),None)
    return np.asarray(c)[...,:3].astype(np.float32),(np.asarray(m).astype(np.float32) if m is not None else None)
def curve(x):
    x=np.maximum(x,0)*1.12; a,b,c,d,e=2.51,.03,2.43,.59,.14; y=np.clip((x*.80)*(a*x*.80+b)/((x*.80)*(c*x*.80+d)+e),0,1); return np.where(y<.0031308,12.92*y,1.055*y**(1/2.4)-.055)
def grade(c,seed=0,W=1920,H=804,grain=.011):
    h,w=c.shape[:2]; k=w/1920; c=np.minimum(c,7.); big=lambda s: cv2.GaussianBlur(c,(0,0),s*k); b=.55*big(18)+.30*big(60)+.15*big(170); l=c.mean(2,keepdims=True); c=c*.86+b*.14+np.maximum(big(9)-1.05,0)*.25
    if (w,h)!=(W,H): c=cv2.resize(c,(W,H),interpolation=cv2.INTER_LANCZOS4); 
    c=np.maximum(c,0); s=cv2.GaussianBlur(c,(0,0),1.1); c=np.maximum(c+np.clip((c-s)*.38,-.10*np.minimum(c,1.),.10),0)
    y=curve(c); lum=(y@np.array([.2126,.7152,.0722],np.float32))[...,None]; sh=np.array([-.004,.006,.002],np.float32); y=lum+(y-lum)*1.10; y=y+sh*(1-lum)**3; y=y*(1+np.array([-.115,.0,-.062],np.float32)*np.clip(lum*1.5-.35,0,1)*(np.clip(1.12-(y[...,:1]-y[...,2:])*6,0,1)))*np.array([.985,1.,.985],np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=((xx/W-.5)**2*1.1+((yy/H-.5)*.62)**2); y=y*(1-.62*np.clip(r-.05,0,1))[...,None]
    g=np.random.default_rng(seed).normal(size=(H,W,1)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.75)[...,None]*1.9; y=y+g*grain*(1.1-lum); return np.clip(y,0,1)
def main(a,b): c,m=exr(a); cv2.imwrite(b,(grade(c)[...,::-1]*255+.5).astype(np.uint8))
if __name__=='__main__': main(*sys.argv[1:3])
