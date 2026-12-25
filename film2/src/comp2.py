"""Air and light over the rendered frames: ash, embers, sparks, dust, debris, eye trails, dark aura, flashes; then the grade.
python comp2.py part parts [f,f,..] ; reads out/fr/NNNN.exr, writes out/cg/NNNN.png"""
import sys,os,cv2,pickle; from cams import *; import fastview as fv,grade2; from actors import D2
OUT=os.path.join(HERE,'..','out'); W,H=1920,804
GOLD=np.array([1.,.66,.30]); WHITE=np.array([.90,1.,.96]); FOG=np.array([.40,.66,.53])
hx=pickle.load(open(D2+'/hits.pkl','rb')); HP={f:(n,np.array(p),np.array(d)) for f,(n,p,d) in hx['hits'].items()}
AN={w:dict(np.load(f'{D2}/anim_{w}.npz')) for w in('hero','king')}; AM={w:AN[w]['M'] for w in AN}; BN=list(AN['hero']['bones']); TT=AN['hero']['t']; SI=AN['hero']['si']; EY=pickle.load(open(D2+'/eyes.pkl','rb')) if os.path.exists(D2+'/eyes.pkl') else None
def idx(f): return int(np.argmin(np.abs(TT-f)))
def bone(w,b,f): return AM[w][idx(f),BN.index(b)]
def shot(f): return int(SI[idx(np.floor(f))])
def fbm(n,seed,oct=5,base=4):
    g=np.random.default_rng(seed); a=np.zeros((n,n),np.float32); k=1.
    for o in range(oct): m=base*2**o; t=g.random((m,m)).astype(np.float32); t=np.pad(t,((0,1),(0,1)),mode='wrap'); a+=k*cv2.resize(t,(n,n),interpolation=cv2.INTER_CUBIC); k*=.55
    a-=a.min(); return a/a.max()
yy,xx=np.mgrid[-1:1:192j,-1:1:192j]; rr=np.hypot(xx,yy); PUFF=[(np.clip(1-rr*(.80+.55*p),0,1)**1.3*np.clip(p*1.8-.40,0,1)).astype(np.float32) for p in (fbm(192,i,5,3) for i in range(10))]
class Cloud:       # particles in closed form: position after a seconds with drag and gravity
    def __init__(s,t0,p,v,life,drag,g,size,col,kind,floor=True): s.__dict__.update(t0=np.broadcast_to(t0,len(p)).astype(float),p=p,v=v,life=life,drag=drag,g=g,size=size,col=col,kind=kind,floor=floor)
    def at(s,f):
        a=(f-s.t0)/24; e=(1-np.exp(-s.drag*a))/s.drag; q=s.p+s.v*e[:,None]; q[:,2]-=.5*s.g*np.maximum(a,0)**2*np.exp(-.3*s.drag*a)
        if s.floor: q[:,2]=np.maximum(q[:,2],.01)
        return q,a
def clouds():
    g=np.random.default_rng(5); C=[]; N=lambda n,s: g.normal(size=(n,3))*s
    def sparks(f,p,d,n,sp,col=GOLD,up=1.2,life=.5): v=N(n,1.); v=nrm(v)*g.uniform(.25,1,(n,1))**1.5*sp; v+=nrm(d)*sp*.35*g.normal(size=(n,1)); v[:,2]=np.abs(v[:,2])*.7+up*g.random(n); C.append(Cloud(f-.6+g.random(n)**2*2.2,p+N(n,.03),v*g.uniform(.35,1.35,(n,1)),life*g.uniform(.3,1.4,n),3.2,8.5,g.uniform(.0011,.0030,n),col*g.uniform(4,16,(n,1)),'spark'))
    def debris(f,p,n,sp,sz,up): v=N(n,1.); v=nrm(v)*g.uniform(.3,1,(n,1))*sp; v[:,2]=np.abs(v[:,2])*up; C.append(Cloud(f-.3,p+N(n,.12)*V(1,1,.2),v,g.uniform(.6,1.6,n),.9,8.,sz*g.uniform(.3,1.,n)**2+.002,np.zeros((n,3))+.02,'chip'))
    def dust(f,p,n,r,sp,life,dens,up=.25): a=g.uniform(0,2*np.pi,n); v=np.stack([np.cos(a),np.sin(a),g.random(n)*up],1)*(sp*g.uniform(.3,1,n))[:,None]; C.append(Cloud(f+g.uniform(-.3,1.5,n),p+N(n,.15)*V(1,1,.3),v,life*g.uniform(.6,1.3,n),2.2,-.12,r*g.uniform(.6,1.4,n),np.full((n,1),dens),'dust'))
    for f,(nm,p,d) in HP.items():
        big={'smash':2.6,'lock':1.1,'block':1.3}.get(nm,1.); sparks(f,p,d,int(150*big),6.5*big**.4,GOLD if nm!='lock' else GOLD*.6+WHITE*.4); debris(f,p,int(26*big),3.2,.012,1.)
        if nm=='lock': [sparks(h,p,d,26,3.2,life=.35) for h in range(268,300,4)]
    k=bone('king','pelvis',LAND+3)[:3,3]*V(1,1,0); dust(LAND,k,70,.46,4.2,1.9,.50); debris(LAND,k,90,3.6,.011,1.5)
    b=bone('hero','hand.L',BURST)[:3,3]; sparks(BURST,b,V(.3,1,0),320,9.,WHITE*.6+GOLD*.5,life=.55); dust(BURST,b*V(1,1,0)+V(.1,.4,0),44,.40,4.4,1.3,.22); debris(BURST,b*V(1,1,0)+V(.1,.3,.05),60,4.,.016,1.2)
    p=HP[450][1]*V(1,1,0); dust(SMASH,p,80,.50,5.2,2.0,.38); debris(SMASH,p,150,5.6,.034,1.6); sparks(SMASH,p+V(0,0,.5),V(0,0,1),230,9.,life=.9)
    for w in('hero','king'):          # dust from quick feet
        Z=AM[w]
        for S in 'LR':
            q=Z[:,BN.index('foot.'+S),:3,3]; 
            for i in range(2,len(q)-2):
                if SI[i]==SI[i-2]==SI[i+1]:
                    v0=np.linalg.norm(q[i]-q[i-2])*24; v1=np.linalg.norm(q[i+1]-q[i])*48
                    if v0>1.2 and v1<.45 and q[i,2]<.35: dust(TT[i],q[i]*V(1,1,0),6,.20,1.1,.9,.16)
    # ash and embers everywhere, all the time
    n=1300; p=np.stack([g.uniform(-5,5,n),g.uniform(-4,9,n),g.uniform(0,4.6,n)],1); C.append(('ash',p,(.0010+.0042*g.random(n)**3),g.uniform(0,6.3,(n,3)),N(n,.10)+V(.30,-.20,.02))); n=260; p=np.stack([g.uniform(-4,4,n),g.uniform(-3.4,7,n),g.uniform(0,4,n)],1); C.append(('ember',p,g.uniform(.0010,.0024,n),g.uniform(0,6.3,(n,3)),N(n,.12)+V(.35,-.15,.22))); return C
def flashes(f):
    o=[]
    for h,(nm,p,d) in HP.items():
        a=f-h; k={'smash':2.6,'lock':1.2,'block':1.2}.get(nm,.9); 
        if -.6<=a<14: o.append((p,GOLD*.7+WHITE*.3 if nm!='smash' else GOLD,k*(np.exp(-max(a,0)/(1.4 if nm!='smash' else 3.4))),nm,d,a))
    if -1<=f-BURST<16: o.append((bone('hero','hand.L',min(f,BURST+5))[:3,3]+V(.06,.16,0),WHITE*.75+GOLD*.25,1.5*np.exp(-max(f-BURST,0)/3.),'burst',V(.3,1,0),f-BURST))
    return o
def charge(f): return float(smooth(145,165,f)*(1-smooth(166,170,f)))      # light gathering in the fist
def kinglow(f): return float(smooth(IGNITE[0],IGNITE[0]+14,f)*(1.-.90*smooth(98,150,f))*(1-.75*smooth(452,470,f))*(1+.12*np.sin(f*1.7)+.08*np.sin(f*2.9)))
def heroglow(f): return float(smooth(426,447,f)*(1-smooth(452,474,f))*2.2+smooth(150,166,f)*(1-smooth(240,262,f))*.55)
def eyeglow(f): s=shot(f); return 1.+1.6*smooth(114,122,f)*(1-smooth(141,142,f))+.8*heroglow(f)*(s!=1)
def eyes(w,f): S=EY[w]; return [ (S['rest'][i]@S['M'][idx(f)][:3,:3].T+S['M'][idx(f)][:3,3]) for i in (0,1)]
class Comp:
    def __init__(s): s.C=clouds()
    def frame(s,f):
        si=shot(f); c,m=grade2.exr(f'{OUT}/fr/{f:04d}.exr'); m=(m if m.ndim==2 else m[...,0]); m=cv2.morphologyEx(np.ascontiguousarray(m),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); h0,w0=c.shape[:2]; c=cv2.resize(np.maximum(c,0),(W,H),interpolation=cv2.INTER_CUBIC); Z=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)*25; Z[Z>24.9]=99
        pt={w:bone(w,'head',f)[:3,3] for w in('hero','king')}; pt['mid']=(pt['hero']+pt['king'])/2
        def view(g): q={w:bone(w,'head',g)[:3,3] for w in('hero','king')}; q['mid']=(q['hero']+q['king'])/2; L,T,lens,roll,fs,fo=camera(si,g,q); L,R=fv.look(L,T,roll); return L,R,lens/36*W,fs,float(R[2]@(fo-L)),lens
        L,R,F,fs,zf,lens=view(f); L2,R2,F2,*_=view(f+.5); a_,b_,_=SHOTS[si][1],SHOTS[si][2],0
        def proj(P,L=L,R=R,F=F): q=(np.atleast_2d(P)-L)@R.T; z=np.maximum(q[:,2],.02); return np.stack([q[:,0]/z*F+W/2,q[:,1]/z*F+H/2],1),q[:,2]
        coc=lambda z: (lens/1000)**2/(fs*(zf-lens/1000))*np.abs(z-zf)/np.maximum(z,.05)/.036*W*.5
        fogz=lambda z: np.exp(-.030*np.maximum(z-1.5,0)*2.2)
        lit=cv2.GaussianBlur(cv2.resize(c,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),22); lit=cv2.resize(lit,(W,H)); base=.55*lit+.45*FOG*max(.5,float(lit.mean())*1.6)
        vis=lambda p,z: (z>.12)&(p[:,0]>-60)&(p[:,0]<W+60)&(p[:,1]>-60)&(p[:,1]<H+60)
        def front(p,z,soft=.08): x=np.clip(p[:,0],0,W-1).astype(int); y=np.clip(p[:,1],0,H-1).astype(int); return np.clip((Z[y,x]-z)/soft+.5,0,1)
        fl=flashes(f)
        # dark breath of the hero: smoke rising from shoulders and blade, carried by the wind
        for w,n_,k in(('hero',26,1.),):
            for i in range(n_):
                g=np.random.default_rng(900+i); per=30.; ph=g.random()*per; age=(f+ph)%per; born=f-age
                if born<a_: continue
                bn=['uarm.L','uarm.R','head','chest','farm.R','weapon','weapon','weapon'][i%8]; X=bone(w,bn,born); o=X[:3,3]+(X[:3,1]*g.uniform(.2,1.1) if bn=='weapon' else V(*g.normal(size=3))*.07); q=o+V(.20,-.16,.42)*(age/24)*1.1+V(*g.normal(size=3))*.10*age/24; p,z=proj(q); 
                if z[0]<.5 or not vis(p,z)[0]: continue
                s.sprite(c,Z,p[0],z[0],(.09+.24*age/per)*F/z[0],i,.50*k*np.sin(np.pi*min(age/per,1))**.8,np.zeros(3)+.012,.12,g.uniform(0,6.3)+age*.03)
        add=np.zeros((3,H,W,3),np.uint8); dark=np.zeros((3,H,W),np.uint8); SC=np.array([16.,8.,4.])
        def bucket(c_): return 0 if c_<2.2 else 1 if c_<9 else 2
        def stroke(buf,p,q,th,col): cv2.line(buf,tuple(int(v*16) for v in np.clip(p,-4000,6000)),tuple(int(v*16) for v in np.clip(q,-4000,6000)),col,max(1,int(round(th))),cv2.LINE_AA,4)
        def chip(buf,p,d,r,co,i,age,al):      # a tumbling splinter of stone, smeared along its flight
            g=np.random.default_rng(7000+i); n=5+i%3; an=np.sort(g.uniform(0,2*np.pi,n)); rr=r*g.uniform(.55,1.25,n)+co*.4; t=g.uniform(0,6.3)+age*g.uniform(-14,14); w=.35+.65*abs(np.cos(age*g.uniform(5,12)+i)); x=np.stack([rr*np.cos(an),rr*np.sin(an)*w],1)@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
            h=cv2.convexHull(np.concatenate([p+x,p+d*.6+x]).astype(np.float32)); cv2.fillConvexPoly(buf,np.int32(np.clip(h,-4000,6000)*16),al,cv2.LINE_AA,4)
        for C in s.C:
            if isinstance(C,tuple):
                kind,p0,sz,ph,v=C; T=f/24; box=V(10,13,4.6); lo=V(-5,-4,0); wob=lambda T: np.stack([np.sin(T*1.3+ph[:,0]),np.sin(T*1.1+ph[:,1]),np.sin(T*1.7+ph[:,2])],1)*.07; q=(p0+v*T+wob(T)-lo)%box+lo; q2=q+v/48+wob(T+1/48)-wob(T); p,z=proj(q); p2,_=proj(q2,L2,R2,F2); k=vis(p,z)&(z>.35)&(front(p,z)>.5)
                for i in np.flatnonzero(k):
                    co=coc(z[i]); b=bucket(co); r=sz[i]*F/z[i]; th=2*r+co*1.0; al=min(1.,(2*r/max(th,1.))**1.5*1.5)*fogz(z[i])*(.45+.55*abs(np.sin(T*5+ph[i,1]*3)))
                    if al<.03: continue
                    d=p2[i]-p[i]; d*=min(1,60/max(np.linalg.norm(d),1e-6))
                    if kind=='ash': stroke(dark[b],p[i],p[i]+d,th,int(255*min(1,al*.9)))
                    else: fk=.55+.45*np.sin(T*9+ph[i,0]*7); cc=np.array([1.,.40,.14])*9*al*fk/SC[b]; stroke(add[b],p[i],p[i]+d,th,tuple(np.clip(cc*255,0,255).tolist()))
                continue
            q,a=C.at(f); on=(a>=0)&(a<C.life)&(C.t0>=a_-1)&(C.t0<b_)
            if not on.any(): continue
            if C.kind=='dust':
                p,z=proj(q)
                for i in np.flatnonzero(on&vis(p,z)&(z>.35)): u=a[i]/C.life[i]; s.sprite(c,Z,p[i],z[i],C.size[i]*(.5+1.5*u**.5)*F/z[i],i,float(C.col[i,0])*(1-u)**1.4*min(1,a[i]*14),base,C.size[i]*.8,i*1.7+u*.5,fl,q[i])
                continue
            q2,_=C.at(f+(.5 if C.kind=='chip' else .75)); p,z=proj(q); p2,z2=proj(q2,L2,R2,F2); k=on&vis(p,z)&(z2>.12); k[k]&=front(p[k],z[k],.15)>.4
            for i in np.flatnonzero(k):
                co=coc(z[i]); b=bucket(co); r=min(C.size[i]*F/z[i],3.2 if C.kind=='spark' else 60); th=2*r+co*(.5 if C.kind=='spark' else 1.); d=p2[i]-p[i]; d*=min(1,260/max(np.linalg.norm(d),1e-6)); u=a[i]/C.life[i]
                if C.kind=='chip': chip(dark[b],p[i],d,r,co,i,a[i],int(255*min(1,(2*r/max(th,1))**1.*1.6)*min(1,(1-u)*4)*fogz(z[i])))
                else: cc=C.col[i]*(1-u)**1.5*min(1,2*r/max(th,1)*1.6)*np.array([1,(1-u*.5),(1-u*.8)])/SC[b]; stroke(add[b],p[i],p[i]+d,min(th,40),tuple(np.clip(cc*255,0,255).tolist()))
        for b,sg in enumerate((0,2.5,7.)):
            A=dark[b].astype(np.float32)/255; A=cv2.GaussianBlur(A,(0,0),sg) if sg else A; c=c*(1-A[...,None])+(.02+.06*base)*A[...,None]
            if add[b].any(): E=add[b].astype(np.float32)/255*SC[b]; E=cv2.GaussianBlur(E,(0,0),sg) if sg else E+cv2.GaussianBlur(E,(0,0),3)*.6+cv2.GaussianBlur(E,(0,0),12)*.5; c=c+E
        # white eyes: glow and trails
        G=np.zeros((H,W,3),np.uint8)
        for w,k,cl in(('hero',1.,WHITE),('king',.36,GOLD)):
            X=bone(w,'head',f); fc=EY[w]['M'][idx(f)][:3,:3]@V(0,-1,0)
            for e in (0,1):
                P=[]
                for j in range(0,17 if w=='hero' else 1 if si==0 else 6):
                    g=f-j*.5
                    if g<a_: break
                    P.append(eyes(w,g)[e]+V(.10,-.07,.05)*(j*.5/24))
                p,z=proj(np.array(P)); face=float(np.clip(-fc@R[2]*2.5+.15,0,1)); vz=front(p[:1],z[:1]-.05,.06)[0]*face
                if vz<=.02 or z[0]<.2: continue
                for j in range(len(P)-1): u=j/16; stroke(G,p[j],p[j+1],max(1.,.018*F/z[j]*(1-u)),tuple((cl*255*k*(1-u)**1.8*vz*.8).tolist()))
                r=min(.024*F/z[0],17.)*(.9+.1*np.sin(f*1.3)); s.glow(c,p[0],r,cl*.60*k*vz*eyeglow(f)**.6); s.glow(c,p[0],r*3.6,cl*.075*k*vz*eyeglow(f)); ln=min(.10*F/z[0],110.)*eyeglow(f)*.8; s.glow(c,p[0],ln,cl*.22*k*vz,.035)
        G=G.astype(np.float32)/255; c=c+G*1.6+cv2.GaussianBlur(G,(0,0),7)*1.4
        # flashes, slash lines, burst rays
        for P,cl,k,nm,d,a in fl:
            p,z=proj(P); p=p[0]; z=max(z[0],.3); r=F/z; s.glow(c,p,.15*r*k**.4,cl*1.1*k); s.glow(c,p,.50*r*k**.4,cl*.14*k); s.glow(c,p,1.8*r*k**.35,cl*.028*k); s.glow(c,p,.9*r*k**.4,cl*.12*k,.016)
            if (nm.startswith('cut') or nm in('smash','block')) and a<5:
                q,_=proj(np.stack([P-d*(1.0 if nm!='smash' else 1.6),P+d*(1.0 if nm!='smash' else 1.6)])); S=np.zeros((H,W),np.uint8); u=max(a,0)/5; g=np.random.default_rng(int(P[0]*1e4)%9999); pts=[q[0]+(q[1]-q[0])*x+nrm(np.array([-(q[1]-q[0])[1],(q[1]-q[0])[0]]))*g.normal()*5*(.3+u*3) for x in np.linspace(0,1,16)]
                for j in range(15): w_=np.sin(np.pi*(j+.5)/15); stroke(S,pts[j],pts[j+1],1+7*w_*(1-u)*(2. if nm=='smash' else 1.),int(255*w_))
                S=S.astype(np.float32)/255; S=(S*2.6+cv2.GaussianBlur(S,(0,0),7)*1.4+cv2.GaussianBlur(S,(0,0),30)*.7)*(1-u)**1.6*(1.8 if nm=='smash' else 1.); c=c+S[...,None]*(cl*.8+.2)
            if nm in('burst','smash') and a>-.5: s.rays(c,p,r,cl,k,int(a) if a>0 else 0,nm)
        q=charge(f)
        if q>.01: p,z=proj(bone('hero','hand.L',f)[:3,3]+V(.05,.14,.0)); r=F/z[0]; s.glow(c,p[0],.28*r,(WHITE*.7+GOLD*.3)*1.5*q); s.glow(c,p[0],1.1*r,(WHITE*.7+GOLD*.3)*.22*q)
        k=heroglow(f)*.5
        if k>.02: 
            X=bone('hero','weapon',f); q,z=proj(np.stack([X[:3,3]+X[:3,1]*u for u in np.linspace(.2,1.15,14)])); o=[float(front(q[j:j+1],z[j:j+1],.1)[0]) for j in range(14)]; [s.glow(c,q[j],.16*F/max(z[j],.3),GOLD*.20*k*o[j]) for j in range(14)]; s.glow(c,q[7],.9*F/max(z[7],.3),GOLD*.14*k*float(np.mean(o)))
        k=kinglow(f)
        if k>.02: X=bone('king','weapon',f); q,z=proj(np.stack([X[:3,3]+X[:3,1]*u for u in np.linspace(.2,.9,10)])); [s.glow(c,q[j],.12*F/max(z[j],.3),GOLD*.22*k*float(front(q[j:j+1],z[j:j+1],.1)[0])) for j in range(10)]
        ex=1+.0*f; 
        if f in(BURST,SMASH-1): ex=1.08
        fade=float(smooth(0,10,f)*(1-smooth(NF-20,NF-2,f))); y=grade2.grade((c*ex).astype(np.float32),seed=f); return y*fade
    def rays(s,c,p,r,cl,k,a,nm):
        g=np.random.default_rng(77 if nm=='burst' else 78); n=1024; ang=np.repeat(g.random(128)**5,8); ang=cv2.GaussianBlur(ang.reshape(-1,1).astype(np.float32),(0,0),4,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)[:,0]; y,x=np.mgrid[0:H//2,0:W//2].astype(np.float32); x=x*2-p[0]; y=y*2-p[1]; d=np.hypot(x,y)/r; t=((np.arctan2(y,x)+np.pi)/(2*np.pi)*n).astype(int)%n; R0=.4+.55*a; e=ang[t]*np.exp(-d/1.5)*np.exp(-a/3.)*1.6+.35*np.exp(-((d-R0)/.10)**2)*np.exp(-a/2.2); c+=cv2.resize(e.astype(np.float32),(W,H))[...,None]*cl*min(k,2.5)*.17
    def glow(s,c,p,r,col,sq=1.):
        r=max(float(r),2.); R_=int(min(r*3,2600)); x0,x1=max(0,int(p[0]-R_)),min(W,int(p[0]+R_)+1); ry=max(int(R_*sq),3); y0,y1=max(0,int(p[1]-ry)),min(H,int(p[1]+ry)+1)
        if x1<=x0 or y1<=y0: return
        x=np.exp(-((np.arange(x0,x1)-p[0])/r)**2) if sq==1 else np.exp(-np.abs(np.arange(x0,x1)-p[0])/r); y=np.exp(-((np.arange(y0,y1)-p[1])/max(r*sq,1.2))**2); c[y0:y1,x0:x1]+=(y[:,None]*x[None]).astype(np.float32)[...,None]*np.asarray(col,np.float32)
    def sprite(s,c,Z,p,z,r,i,al,col,soft,rot=0.,fl=(),P=None):
        r=float(min(r,1100)); 
        if al<.004 or r<1: return
        x0,x1=max(0,int(p[0]-r)),min(W,int(p[0]+r)+1); y0,y1=max(0,int(p[1]-r)),min(H,int(p[1]+r)+1)
        if x1-x0<2 or y1-y0<2: return
        x=(np.arange(x0,x1)-p[0])/r; y=(np.arange(y0,y1)-p[1])/r; X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32)); co,sn=np.cos(rot),np.sin(rot); a=cv2.remap(PUFF[i%10],(((X*co-Y*sn)*.5+.5)*191).astype(np.float32),(((X*sn+Y*co)*.5+.5)*191).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)*al*np.clip((Z[y0:y1,x0:x1]-z)/max(soft,.02)+.5,0,1); a=a[...,None]*min(1,max(0,(z-.3)/.5)); k=col[y0:y1,x0:x1]*1.05 if getattr(col,'ndim',1)==3 else col.astype(np.float32)
        for q,cl,kk,nm,d,ag in fl: k=k+(cl*kk*.30/(.12+np.sum((q-P)**2))).astype(np.float32)
        c[y0:y1,x0:x1]=c[y0:y1,x0:x1]*(1-a)+k*a
if __name__=='__main__':
    cv2.setNumThreads(1); os.makedirs(OUT+'/cg',exist_ok=True); part,parts=int(sys.argv[1]),int(sys.argv[2]); fs=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else list(range(NF)); C=Comp()
    for f in fs[part::parts]:
        o=f'{OUT}/cg/{f:04d}.png'
        if (len(sys.argv)>3 or not os.path.exists(o)) and os.path.exists(f'{OUT}/fr/{f:04d}.exr'): y=C.frame(f); cv2.imwrite(o,(y[...,::-1]*255+.5).astype(np.uint8),[1,3])
