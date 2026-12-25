"""Compositing: background plates + fighters + fog light, flashes, shadows, sparks, dust, ash, grade.
usage: comp.py part nparts [frames a,b,c] [frames dir] [out dir]"""
import sys,os,cv2,numpy as np
from util import *; from cam import *; import grade
from fight import HITS,NF,BL,F as I2F
import pickle,OpenEXR
HITS.update(pickle.load(open(DATA+'/keys.pkl','rb'))[2])
PL=OUT+'/plates/'; W,H=1920,804; PW,PH=2220/1920,1144/1920; SIG=.055
def exr(p):
    r={}
    with OpenEXR.File(p) as f:
        for q in f.parts:
            for k,v in q.channels.items(): r[k]=np.asarray(v.pixels,np.float32)
    return r
def flashes(f):
    from importlib import import_module
    out=[]; FL={'blow1':1.,'blow2':1.15,'blow3':2.3,'blow4':1.15,'blow5':2.1,'cut1':1.0,'cut2':1.2,'cut3':1.5,'finish':4.2,'burst2':3.2}
    for hf,(nm,P,d) in sorted(HITS.items()):
        if nm not in FL: continue
        on=hf+(3.2 if nm.startswith('blow') else -.4); age=f-on; k=FL[nm]
        if age<0 or age>40: continue
        big=nm in('finish','burst2'); s=smooth(-.01,.9,age)*k*(np.exp(-age/(6.5 if big else 5. if nm=='blow5' else 2.1)) if age>.9 else 1.); cool=V(.80,.96,1.); gold=V(1.,.74,.40); c=cool if nm.startswith('blow') else gold
        if nm=='blow5': c=cool*(1-.45*smooth(1,5,age))+gold*.45*smooth(1,5,age)
        if big: c=V(1.,.80,.50)
        if big: s*=1+1.1*np.exp(-age/2.6)
        if s>.004: out.append((P,c,s,nm,age))
    return out
def fbm(n,seed,oct=5,base=4):
    g=np.random.default_rng(seed); a=np.zeros((n,n),np.float32); k=1.
    for o in range(oct):
        m=base*2**o; t=g.random((m,m)).astype(np.float32); t=np.pad(t,((0,1),(0,1)),mode='wrap'); a+=k*cv2.resize(t,(n,n),interpolation=cv2.INTER_CUBIC); k*=.55
    a-=a.min(); return a/a.max()
class Comp:
    def __init__(s):
        L=lambda n: grade.load(PL+n+'.exr'); s.fog=[L(f'fog{i}') for i in range(5)] if not os.path.exists(PL+'hi.exr') else drift(L('hi'),[L(f'lo{i}') for i in range(5)]); s.fl=dict(cool=L('flash'),gold=L('gold')); d=exr(PL+'depth.exr'); z=[v for k,v in d.items() if 'Depth' in k or k.endswith('Z')][0]; s.dep=np.minimum(z,200.).astype(np.float32); s.ph,s.pw=s.fog[0].shape[:2]
        R=base(*CAM[3:6]); s.R0=R; v,u=np.mgrid[0:s.dep.shape[0],0:s.dep.shape[1]].astype(np.float32); x=((u+.5)/s.dep.shape[1]-.5)*PW/FN; y=((v+.5)/s.dep.shape[0]-.5)*PH/FN; D=np.stack([x,y,np.ones_like(x)],-1)@R; s.wp=CAM[:3]+D*s.dep[...,None]   # Z pass is planar depth
        s.puff=[fbm(256,i,5,3) for i in range(8)]; yy,xx=np.mgrid[-1:1:256j,-1:1:256j]; r=np.hypot(xx,yy); s.puff=[(np.clip(1-r*(.82+.5*p),0,1)**1.25*np.clip(p*1.7-.35,0,1)).astype(np.float32) for p in s.puff]; s.haze=fbm(1024,77,6,3); s.rn=np.stack([fbm(1024,90+i,4,6)[:,0] for i in range(10)])
        s.an={k:np.load(DATA+f'/anim_{k}.npz',allow_pickle=True) for k in ('warden','reed')}; s.bn={k:list(a['bones']) for k,a in s.an.items()}; s.M={k:a['M'] for k,a in s.an.items()}; s.parts=particles(s)
    def rays(s,f):
        _,R,fn=view(shot(f)); v,u=np.mgrid[0:H,0:W].astype(np.float32); d=np.stack([((u+.5)/W-.5)/fn,((v+.5)-H/2)/W/fn,np.ones_like(u)],-1); return d,R
    def bone(s,k,b,f): M=s.M[k]; f=np.clip(f,0,len(M)-1); i=int(f); j=min(i+1,len(M)-1); return M[i,s.bn[k].index(b)]*(1-f+i)+M[j,s.bn[k].index(b)]*(f-i)
    def caps(s,f):
        c=[]; B=lambda k,b:s.bone(k,b,f)[:3,3]
        for k,w in (('warden',1.35),('reed',1.)):
            c+=[(B(k,'pelvis'),B(k,'neck'),.16*w),(B(k,'neck'),B(k,'head')+V(0,0,.15),.11*w)]
            for S in 'LR': c+=[(B(k,'thigh.'+S),B(k,'shin.'+S),.085*w),(B(k,'shin.'+S),B(k,'foot.'+S),.062*w),(B(k,'foot.'+S),B(k,'toe.'+S),.05*w),(B(k,'uarm.'+S),B(k,'farm.'+S),.06*w),(B(k,'farm.'+S),B(k,'hand.'+S),.05*w)]
            c.append((B(k,'pelvis')-V(0,0,.05),B(k,'pelvis')-V(0,0,.55),.17*w))
        m=s.bone('warden','weapon',f); c.append((m[:3,3],m[:3,3]+m[:3,1]*1.6,.05)); m=s.bone('reed','weapon',f); c.append((m[:3,3]-m[:3,1]*1.1,m[:3,3]+m[:3,1]*1.1,.025)); m=s.bone('warden','shield',f); c.append((m[:3,3]-m[:3,1]*.2,m[:3,3]+m[:3,1]*.2,.34)); return c
    def shadow(s,P,f,light,size,near=None):
        """soft occlusion of floor points P (n,3) from the capsules, cone of angular radius size toward the light"""
        L=(light-P) if near else np.broadcast_to(nrm(light),P.shape); dl=np.linalg.norm(L,axis=-1,keepdims=True); L=L/dl; vis=np.ones(len(P),np.float32)
        for a,b,r in s.caps(f):
            # closest approach of the light ray to the capsule axis
            ab=b-a; w=P-a; A=np.sum(L*L,-1); Bq=L@ab; C=ab@ab+1e-9; D_=np.sum(L*w,-1); E=w@ab; den=A*C-Bq*Bq+1e-6; t=np.clip((Bq*E-C*D_)/den,0,None); u=np.clip((E+t*Bq)/C,0,1); t=np.clip(np.sum((a+ab*u[:,None]-P)*L,-1),0,None)
            if near: t=np.minimum(t,dl[:,0]*.97)
            d=np.linalg.norm(P+L*t[:,None]-a-ab*u[:,None],axis=-1); pen=np.maximum(t*size,.012); cov=np.clip((r-d)/(2*pen)+.5,0,1)*np.minimum(1,r/pen); vis*=1-cov*(t>.0)
        return vis
    def ao(s,P,f):
        o=np.ones(len(P),np.float32)
        for a,b,r in s.caps(f):
            ab=b-a; u=np.clip(((P-a)@ab)/(ab@ab+1e-9),0,1); q=a+ab*u[:,None]-P; d=np.linalg.norm(q,axis=-1); o*=1-np.clip(q[:,2]/np.maximum(d,1e-3),0,1)*np.minimum(1.,(r/np.maximum(d,r))**2)*.85
        return o
    def render(s,f,FR,out):
        d,R=s.rays(f); T=f/24.
        # ---- background through the measured rotation
        Rb=s.R0@R.T; e=d@Rb.T; mu=((e[...,0]/e[...,2]*FN/PW+.5)*s.pw-.5).astype(np.float32); mv=((e[...,1]/e[...,2]*FN/PH+.5)*s.ph-.5).astype(np.float32); wr=lambda im,i=cv2.INTER_CUBIC: cv2.remap(im,mu*im.shape[1]/s.pw,mv*im.shape[0]/s.ph,i,borderMode=cv2.BORDER_REFLECT)
        q=np.clip(T/4.,0,3.999); j=int(q); w=smooth(0,1,q-j); bg=np.maximum(wr(s.fog[j])*(1-w)+wr(s.fog[j+1])*w,0); dep=wr(s.dep,cv2.INTER_NEAREST); dn=np.linalg.norm(d,axis=-1); bd=dep*dn
        # ---- floor: contact shadow and shade under the fighters (computed small, soft anyway)
        k=4; wp=cv2.resize(wr(s.wp.astype(np.float32),cv2.INTER_NEAREST),(W//k,H//k),interpolation=cv2.INTER_NEAREST).reshape(-1,3); near=(wp[:,2]<.35)&(np.abs(wp[:,0])<4.5)&(wp[:,1]>-5.5)&(wp[:,1]<4); sh=np.ones(len(wp),np.float32); P=wp[near]; key=nrm(V(-5.6,24,16)); vis=s.shadow(P,f,key,.17); ao=s.ao(P,f); sh[near]=(.30+.70*vis)*(.25+.75*ao); up=lambda a: cv2.GaussianBlur(cv2.resize(a.reshape(H//k,W//k),(W,H),interpolation=cv2.INTER_LINEAR),(0,0),2.5)
        fogc=cv2.GaussianBlur(cv2.resize(bg,(240,100)),(0,0),12); fogc=cv2.resize(fogc,(W,H),interpolation=cv2.INTER_LINEAR); bg=bg*up(sh)[...,None]
        fl=flashes(f); L=CAM[:3]; dw=(d/dn[...,None])@R; air=lambda P,far: airlight(L,dw,P,far)
        for (P,c,st,nm,age) in fl:
            g='cool' if nm.startswith('blow') else 'gold'; sf=np.ones(len(wp),np.float32); sf[near]=s.shadow(wp[near],f,P+V(0,0,.0),.05,near=True); e_=.10*st*(1.6 if nm in('finish','burst2') else 1); bg=bg+np.maximum(wr(s.fl[g]),0)*(up(sf)[...,None]*c*e_)
        # ---- fighters
        X=exr(FR+f'/{f:04d}.exr'); C=X['ViewLayer.Combined']; mz=X['ViewLayer.Mist.Z']; al=np.clip(C[...,3],0,1); hw=C.shape[1]
        rs=lambda a: cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC if hw<W else cv2.INTER_AREA)
        md=np.where(al>.02,np.clip(mz-(1-al),0,1)/np.maximum(al,.02),0)*20; A=np.clip(rs(al),0,1); wq=np.where(al>.05,al**2,0).astype(np.float32); md=np.clip(md,2,12).astype(np.float32); num=den=0.
        for sg,kw in ((2.,1.),(7.,1e-2),(28.,1e-4)): num=num+kw*cv2.GaussianBlur(md*wq,(0,0),sg); den=den+kw*cv2.GaussianBlur(wq,(0,0),sg)
        D=np.where(den>1e-9,num/np.maximum(den,1e-9),60.); D=np.clip(rs(D.astype(np.float32)),2.,60.).astype(np.float32)
        rgb=np.maximum(rs(C[...,:3]),0); l=rgb.max(-1,keepdims=True); top=.46+1.1*min(1.,sum(x[2] for x in flashes(f))*.6); hot=np.clip((l-top)/1.2,0,1); rgb=rgb*np.where(l>top,(top+.17*np.tanh((l-top)/1.5))/np.maximum(l,1e-6),1.)*(1-hot*(1-np.float32([.84,1.,.92])))
        # the big sword is steel, not glass: broad reflections of the fog are held well under the fog itself, streaks and flashes still show
        bm=np.zeros((H,W),np.float32)
        for t in np.linspace(-.25,.25,5):
            m=s.bone('warden','weapon',float(np.clip(f+t,0,NF-1))); c=np.array([m[:3,3]+m[:3,1]*y+m[:3,0]*x for x,y in ((-.14,.08),(.14,.08),(.14,BL+.07),(-.14,BL+.07))]); p,z=project(c,W,H,shot(f))
            if (z>.2).all(): o_=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(o_,cv2.convexHull(np.round(p).astype(np.int32)),1); bm=np.maximum(bm,o_)
        bm=cv2.GaussianBlur(cv2.dilate(bm,np.ones((9,9))),(0,0),2.)[...,None]; l=rgb.max(-1,keepdims=True); kb=.075+.07*float(smooth(322,342,f))+.30*min(1.,sum(x[2] for x in flashes(f))*.6); rgb=rgb*(1-bm+bm*np.where(l>kb,(np.maximum(l,kb)/kb)**-.80,1.))
        Df=np.maximum(D-3.2,0)+.32; hz=np.exp(-Df*SIG*1.35); fg=rgb*hz[...,None]+fogc*1.05*((1-hz)*A)[...,None]
        # layers of dust and trails that live between the fighters
        pic=bg*(1-A[...,None])+fg; sd=np.where(A>.5,D,bd)
        occ=lambda z,soft=.25: np.clip((sd-z)/soft+.5,0,1)
        pic=s.dust(pic,sd,f,fogc,fl); 
        for (P,c,st,nm,age) in fl:
            big=nm in('finish','burst2'); a=air(P,np.minimum(D,bd))*A+air(P,bd)*(1-A); pic=pic+a[...,None]*c*(1.25*st); p,z=project(P,W,H,shot(f)); pic=pic+s.beams(p,z,A,D,f,nm,age)[...,None]*c*(st*.40)
        s.trails(pic,f,sd); s.sparks(pic,f,sd); pic=s.ash(pic,f,sd)
        # drifting haze close to the floor and light wrap from the window
        hzn=cv2.remap(s.haze,np.mod(np.mgrid[0:H,0:W][1]*.42+T*21+f*0,1023).astype(np.float32),np.mod(np.mgrid[0:H,0:W][0]*.9+T*4,1023).astype(np.float32),cv2.INTER_LINEAR); vv=np.linspace(0,1,H,dtype=np.float32)[:,None]; pic=pic*(1-.10*hzn*smooth(.35,.8,vv))[...,None]+fogc*(.16*np.clip(hzn-.35,0,1)*smooth(.30,.85,vv))[...,None]
        wrap=cv2.GaussianBlur(bg*(1-A[...,None]),(0,0),9)*A[...,None]*.10; pic=pic+wrap
        mv=sum(min(st,2.5) for *_,st,nm,age in fl)*.02
        # final fade
        fade=1-smooth(NF-26,NF-3,f) if f>NF-28 else 1.
        ca_=float(.0011+.0012*min(1,mv*20)); o=grade.finish(np.minimum(pic,60).astype(np.float32),out=(W,H),seed=f,exposure=.92*fade,sat=1.10,vig=.26,ca=ca_); o=(o*(fade if fade<1 else 1)).astype(np.float32); fr=np.zeros((1080,1920,3),np.float32); fr[138:942]=o; cv2.imwrite(out,(fr[...,::-1]*255+.5).astype(np.uint8)); return pic
    def beams(s,p,z,A,D,f,nm,age):
        n=1024; m=(A*np.clip((z+.15-D)/.2,0,1)).astype(np.float32); sm=cv2.resize(m,(W//2,H//2)); mr=900.; pol=cv2.warpPolar(1-sm,(450,n),(float(p[0]/2),float(p[1]/2)),mr/2*1.6,cv2.WARP_POLAR_LINEAR|cv2.WARP_FILL_OUTLIERS); r=np.linspace(0,1,450,dtype=np.float32)[None]; cum=np.cumsum(pol,1)/np.arange(1,451)[None]; cum=np.clip(cum*1.35-.35,0,1)
        g=np.random.default_rng(abs(hash(nm))%999 if False else sum(map(ord,nm))); st=np.zeros(n,np.float32); th=np.arange(n)/n*2*np.pi
        for _ in range(11): a,wd,k=g.uniform(0,2*np.pi),g.uniform(.018,.085),g.uniform(.4,1.); q=(th-a+np.pi)%(2*np.pi)-np.pi; st+=k*np.exp(-(q/wd)**2)
        st=.22+st; ray=cum*st[:,None]*np.exp(-r*3.1)*(1/(r*7+.55)); ray=cv2.GaussianBlur(ray,(0,0),2.2); o=cv2.warpPolar(ray,(W//2,H//2),(float(p[0]/2),float(p[1]/2)),mr/2*1.6,cv2.WARP_POLAR_LINEAR|cv2.WARP_FILL_OUTLIERS|cv2.WARP_INVERSE_MAP); return cv2.resize(o,(W,H))
    def sparks(s,pic,f,sd):
        lay=np.zeros_like(pic); q=shot(f)
        for e in s.parts['spark']:
            t=(f-e['f'])/24; 
            if t<-.02 or t>e['life'].max(): continue
            i=int(round((f-e['f'])*4)); tr=e['X']; a,b=max(i-1,0),min(max(i+1,0),len(tr)-1); ok=(t<e['life']); pa,za=project(tr[a],W,H,q); pb,zb_=project(tr[b],W,H,q); u=np.clip(t/e['life'],0,1)
            for n in np.where(ok&(za>.15))[0]:
                x,y=pb[n]
                if not(0<=x<W and 0<=y<H) or sd[int(y),int(x)]<za[n]-.06: continue
                k=e['k'][n]*(1-u[n])**1.4*(1. if e['kind']!='ember' else .6+.4*np.sin(t*21+n)); hot=e['col'][0]*(1-u[n])+e['col'][1]*u[n]; th=max(1,int(round(e['r'][n]*FN*W/za[n]))); ln=max(1.,np.hypot(*(pb[n]-pa[n]))/ (th*5)); cv2.line(lay,(int(pa[n,0]*8),int(pa[n,1]*8)),(int(x*8),int(y*8)),tuple(float(v) for v in hot*k/ln**.55),th,cv2.LINE_AA,3)
        lay=cv2.GaussianBlur(lay,(0,0),.7); pic+=lay*1.0+cv2.GaussianBlur(lay,(0,0),5)*.35
    def trails(s,pic,f,sd):
        """thin gold arc left by the blade tip: a smooth curve through the tip positions, tapering and cooling with age"""
        from scipy.interpolate import CubicSpline
        for hf,(nm,P,d) in HITS.items():
            if nm not in('cut1','cut2','cut3','finish') or not hf-4<=f<=hf+8: continue
            q=shot(f); w=s.bone('reed','weapon',hf); sg=1. if (P-w[:3,3])@w[:3,1]>0 else -1.; K=np.arange(hf-6,hf+4); E=np.array([[(M:=s.bone('reed','weapon',float(k)))[:3,3]+M[:3,1]*sg*1.12,M[:3,3]+M[:3,1]*sg*.86] for k in K]); C=CubicSpline(K,E)
            t1=min(f+.25,hf+1.); ts=np.arange(hf-3.6,t1,.04)
            if len(ts)<4: continue
            pp,zz=project(C(ts),W,H,q); core=np.zeros((H,W),np.float32); veil=np.zeros((H,W),np.float32); k=np.exp(-(f-ts)/1.9)*smooth(hf-3.6,hf-1.2,ts)*(1-.75*smooth(hf+.2,hf+1.,ts))
            for i in range(len(ts)-1):
                a,b=pp[i,0],pp[i+1,0]; cv2.line(core,tuple(np.int32(a*8)),tuple(np.int32(b*8)),float(k[i]),max(1,int(round(3.2*k[i]**.5))),cv2.LINE_AA,3)
                for c0,c1,g in ((0,.3,.30),(.3,.65,.13),(.65,1,.05)):
                    pl=np.array([a+(pp[i,1]-a)*c0,b+(pp[i+1,1]-b)*c0,b+(pp[i+1,1]-b)*c1,a+(pp[i,1]-a)*c1]); one=np.zeros(0); cv2.fillConvexPoly(veil,np.int32(pl*8),float(k[i]*g),cv2.LINE_AA,3)
            lay=cv2.GaussianBlur(core,(0,0),1.3)*1.5+cv2.GaussianBlur(core,(0,0),11)*1.3+cv2.GaussianBlur(veil,(0,0),5); z=float(np.median(zz)); lay=lay*np.clip((sd-z)/.5+.8,.12,1); pic+=lay[...,None]*V(1.,.70,.30).astype(np.float32)*{'cut1':.9,'cut2':1.05,'cut3':1.25,'finish':1.6}[nm]
    def dust(s,pic,sd,f,fogc,fl):
        q=shot(f); warm=sum(st*c for (P,c,st,nm,age) in fl) if fl else np.zeros(3)
        for e in s.parts['dust']:
            t=(f-e['f'])/24
            if t<0 or t>e['life']: continue
            P=e['p']+e['v']*(1-np.exp(-t*2.6))/2.6+V(-.10,-.14,.05)*t; r=e['r0']+e['gr']*(1-np.exp(-t*2.2)); p,z=project(P,W,H,q)
            if z<.5: continue
            R_=r*FN*W/z; x0,x1,y0,y1=int(p[0]-R_),int(p[0]+R_),int(p[1]-R_*.8),int(p[1]+R_*.8); cx0,cx1,cy0,cy1=max(x0,0),min(x1,W),max(y0,0),min(y1,H)
            if cx1-cx0<3 or cy1-cy0<3: continue
            M=cv2.getRotationMatrix2D((128,128),e['rot']+t*14,1); tex=cv2.warpAffine(s.puff[e['n']],M,(256,256)); gx=((np.arange(cx0,cx1)-x0)/(x1-x0)*255).astype(np.float32); gy=((np.arange(cy0,cy1)-y0)/(y1-y0)*255).astype(np.float32); a=cv2.remap(tex,*np.meshgrid(gx,gy),cv2.INTER_LINEAR); a=a*e['a']*smooth(0,.10,t)*(1-smooth(.35,1,t/e['life'])); a=a*np.clip((sd[cy0:cy1,cx0:cx1]-z)/.45+.5,0,1); a=np.clip(a,0,.9)[...,None]
            col=fogc[cy0:cy1,cx0:cx1]*e['b']+np.float32(warm)*.12; pic[cy0:cy1,cx0:cx1]=pic[cy0:cy1,cx0:cx1]*(1-a)+col*a
        return pic
    def ash(s,pic,f,sd):
        e=s.parts['ash']; q=shot(f); T=f/24; X=e['p']+e['v']*T+.05*np.sin(T*e['w']+e['ph']); lo,hi=V(-3.4,-5.7,-.1),V(3.8,6,3.6); X=lo+np.mod(X-lo,hi-lo); p,z=project(X,W,H,q); ok=(z>.22)&(p[:,0]>-30)&(p[:,0]<W+30)&(p[:,1]>-30)&(p[:,1]<H+30); coc=np.abs(1/np.maximum(z,.2)-1/4.9)*21.; r=e['r']*FN*W/np.maximum(z,.2)
        for b0,b1,sg in ((0,1.2,1.),(1.2,3.5,2.),(3.5,8,4.5),(8,99,10.)):
            lay=np.zeros((H,W),np.float32); any_=False
            for n in np.where(ok&(coc>=b0)&(coc<b1))[0]:
                x,y=p[n]; 
                if 0<=x<W and 0<=y<H and sd[int(y),int(x)]<z[n]: continue
                rr=max(r[n],.7); an=e['ph'][n,0]*57+T*e['w'][n,0]*50; ax=(int(max(rr*8,6)),int(max(rr*8*(.35+.5*abs(np.sin(T*e['w'][n,1]+n))),4))); cv2.ellipse(lay,(int(x*8),int(y*8)),ax,an,0,360,float(min(1.,(r[n]/.9)**2)),-1,cv2.LINE_AA,3); any_=True
            if any_: lay=cv2.GaussianBlur(lay,(0,0),sg); lay=np.clip(lay*(1. if sg<1 else 1.25),0,.92); pic=pic*(1-lay[...,None])+.012*lay[...,None]
        return pic
def drift(hi,lo):
    y=np.linspace(0,1,hi.shape[0],dtype=np.float32)[:,None,None]; l=hi.max(-1,keepdims=True); k=np.where(l>.55,(.55+.35*np.tanh((l-.55)/.35))/np.maximum(l,1e-6),1.); hi=hi*(1+(k-1)*smooth(.38,.46,y)).astype(np.float32)
    g=[cv2.GaussianBlur(a,(0,0),9) for a in lo]; return [hi*cv2.resize(np.clip(a/np.maximum(g[0],1e-3),.6,1.7),(hi.shape[1],hi.shape[0]),interpolation=cv2.INTER_LINEAR) for a in g]
def airlight(L,dw,P,far):
    Fv=P-L; t0=dw@Fv; h=np.sqrt(np.maximum((Fv@Fv)-t0*t0,0)+.018); at=np.arctan((far-t0)/h)+np.arctan(t0/h); return (at/h*SIG*np.exp(-np.maximum(t0,0)*SIG)).astype(np.float32)
def particles(S):
    g=np.random.default_rng(5); sp=[]; du=[]
    def burst(f,P,d,n,sp0,col,life,kind='spark',spread=.9,up=.8,r=(.0011,.0024),k=(3,9),grav=9.8,drag=1.6):
        v=nrm(nrm(d)*1.0+g.normal(size=(n,3))*spread+V(0,0,up*.5))*(sp0*g.random(n)**.7+.4)[:,None]; X=np.tile(P,(n,1))+g.normal(size=(n,3))*.02; tr=[X.copy()]; dt=1/96
        lf=g.uniform(*life,n)
        for _ in range(int(max(life)*96)+4):
            curl=np.cross(v,V(0,0,1))*g.normal(size=(n,1))*.6; v=v+(V(0,0,-grav)-v*drag+curl)*dt; X=X+v*dt; b=X[:,2]<.02; X[b,2]=.02; v[b]*=V(.55,.55,-.35); tr.append(X.copy())
        sp.append(dict(f=f,X=np.array(tr),life=lf,k=g.uniform(*k,n),r=g.uniform(*r,n),col=(V(*col[0]),V(*col[1])),kind=kind))
    def puffs(f,P,n,v,r0,gr,a,life,b=1.05,ring=False,vz=.25):
        for i in range(n):
            an=g.uniform(0,2*np.pi) if not ring else 2*np.pi*(i+g.random()*.6)/n; du.append(dict(f=f+g.uniform(0,1.5),p=np.array(P)+V(np.cos(an),np.sin(an),0)*r0*.6*g.random(),v=V(np.cos(an)*v,np.sin(an)*v,vz*g.random())*g.uniform(.6,1.2),r0=r0*g.uniform(.6,1.2),gr=gr*g.uniform(.7,1.3),a=a*g.uniform(.6,1.1),life=life*g.uniform(.7,1.2),b=b*g.uniform(.85,1.15),n=int(g.integers(8)),rot=g.uniform(0,360)))
    COOL=((1.,.97,.90),(1.,.42,.10)); WARM=((1.,.86,.55),(1.,.30,.06)); foot=lambda k,Sd,f: S.bone(k,'toe.'+Sd,f)[:3,3]*V(1,1,0)+V(0,0,.05)
    for hf,(nm,P,d) in sorted(HITS.items()):
        if nm.startswith('blow'):
            n={'blow1':60,'blow2':70,'blow3':170,'blow4':70,'blow5':110}[nm]; burst(hf,P,d,n//3,3.2,COOL,(.10,.30)); burst(hf+3.2,P,nrm(d+V(0,0,.5)),n,6.5,COOL,(.18,.75)); burst(hf+3.2,P,V(0,0,.4),n//4,2.6,COOL,(.5,1.3),grav=4.); big=nm=='blow3'
            for k,Sd in (('warden','L'),('warden','R'),('reed','R'),('reed','L')): puffs(hf,foot(k,Sd,hf),7 if big else 4,1.5 if big else .9,.14,.55 if big else .34,.42 if big else .28,1.5)
        elif nm=='kick': burst(hf,P,V(.4,-1,.2),16,4.,WARM,(.25,.8)); puffs(hf,P,7,1.3,.08,.38,.38,.9); puffs(hf+1,foot('reed','R',hf),5,1.1,.12,.4,.36,1.3)
        elif nm=='charge': burst(hf,P,V(.3,-1,.3),26,4.4,WARM,(.25,.9)); puffs(hf,P,10,1.9,.10,.5,.42,1.); puffs(hf,foot('reed','L',hf),6,1.3,.14,.45,.40,1.4); puffs(hf,foot('warden','L',hf),6,1.2,.14,.45,.38,1.4)
        elif nm.startswith('cut'):
            n=40+20*int(nm[3]); burst(hf,P,nrm(d*V(1,1,.6)+V(-.3,-.4,.5)),n,5.5,WARM,(.2,.8)); burst(hf,P,V(-.2,-.5,.6),16,3.6,((.36,.40,.35),(.16,.18,.16)),(.6,1.2),kind='chip',r=(.004,.011),k=(.8,1.1),drag=.5); puffs(hf,foot('warden','L',hf),4,.9,.13,.35,.3,1.3)
        elif nm=='finish': burst(hf,P,V(-.1,.5,.4),260,9.,WARM,(.25,1.2),spread=1.2); burst(hf,P,V(0,0,.8),90,3.6,WARM,(1.2,3.4),kind='ember',grav=.5,drag=1.3,r=(.0010,.0022),k=(2,5)); burst(hf,P,V(0,-.4,.5),70,5.2,((.42,.42,.34),(.18,.20,.17)),(.8,1.9),kind='chip',r=(.004,.016),k=(.8,1.1),drag=.4); puffs(hf,V(P[0],P[1],.08),18,3.6,.25,1.1,.46,2.6,ring=True)
        elif nm=='burst2': burst(hf,P,V(0,.2,.6),200,7.5,WARM,(.4,1.8),spread=1.3); burst(hf,P,V(0,0,.6),120,2.6,WARM,(1.6,4.2),kind='ember',grav=.28,drag=1.0,r=(.0010,.0022),k=(2,5)); burst(hf,P,V(0,-.2,.6),60,4.2,((.40,.40,.32),(.18,.20,.17)),(1.,2.2),kind='chip',r=(.004,.018),k=(.8,1.1),drag=.4); puffs(hf,V(P[0],P[1],.08),20,3.0,.3,1.3,.46,3.2,ring=True)
    kn=I2F(172); puffs(kn,foot('warden','R',kn),12,1.1,.2,.7,.42,2.4,ring=True)
    n=520; a=dict(p=np.stack([g.uniform(-3.4,3.8,n),g.uniform(-5.7,6,n),g.uniform(-.1,3.6,n)],1),v=np.stack([g.uniform(.05,.30,n),g.uniform(-.30,-.05,n),g.uniform(-.16,.05,n)],1),w=g.uniform(.5,2.2,(n,3)),ph=g.uniform(0,6.3,(n,3)),r=g.uniform(.0018,.0058,n)*(1+1.*(g.random(n)<.07)))
    return dict(spark=sp,dust=du,ash=a)
if __name__=='__main__':
    p,n=int(sys.argv[1]),int(sys.argv[2]); L=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3] else list(range(NF)); FR=sys.argv[4] if len(sys.argv)>4 else '/tmp/fs/fr'; O=sys.argv[5] if len(sys.argv)>5 else '/tmp/fs/out'; os.makedirs(O,exist_ok=True); cv2.setNumThreads(1); C=Comp(); import time
    for f in L[p::n]:
        if os.path.exists(FR+f'/{f:04d}.exr') and not os.path.exists(O+f'/{f:04d}.png'): t=time.time(); C.render(f,FR,O+f'/{f:04d}.png'); print(f,round(time.time()-t,1),flush=True)
