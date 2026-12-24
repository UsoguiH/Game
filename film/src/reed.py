"""The Reed: blackened leather scales over dark cloth, tarnished gold edging, hood, half-mask."""
import numpy as np
from util import *
from skel import *
from geo import *
R=np.radians
def scale(m,p,n,dn,w,l,mat,bone,seed,rnd,lift=.35):
    """one curved leather scale hanging down 'dn' on normal n"""
    sd=np.cross(dn,n); nu,nv=7,8; u,v=UVg(nu,nv,-1,1,0,1); wid=np.where(v<.45,1,np.sqrt(np.clip(1-((v-.45)/.56)**2,0,1)))*w*.5
    ridge=np.exp(-(u/.22)**2)*.0022; P=p+(u*wid)[...,None]*sd+(v*l)[...,None]*dn+((1-u*u)*.10*w+ridge+lift*.030*v+.004)[...,None]*n
    N=nu*nv; F=gridfaces(nu,nv); nn=-n*.0028; Q=np.concatenate([P.reshape(-1,3),(P+nn).reshape(-1,3)]); idx=np.arange(N).reshape(nu,nv)
    fs=[F,F[:,::-1]+N]
    for a,fl in ((idx[0],1),(idx[-1],0),(idx[:,-1],0),(idx[:,0],1)):
        q=np.stack([a[:-1],a[1:],a[1:]+N,a[:-1]+N],1); fs.append(q if fl else q[:,::-1])
    e=np.clip(np.maximum(np.abs(u)**6,smooth(.8,1.,v))+ridge/.0022*.35,0,1).ravel()
    m.add(Q,np.concatenate(fs),mat,np.repeat(bone[None],2*N,0) if isinstance(bone,np.ndarray) else bone,np.concatenate([np.stack([P[...,0]+P[...,1],P[...,2]],-1).reshape(-1,2)]*2)+rnd,np.concatenate([e,e]),np.concatenate([(1-smooth(0,.4,v)).ravel(),np.ones(N)]),rnd)
def build():
    b=Body(**REED); m=Mesh(); J=b.J; dom=lambda bones: b.W[:,[BI[x] for x in bones]].sum(1); rng=np.random.default_rng(4)
    body_patch(m,b,'cloth',.002,(dom(['belly','chest','pelvis','clav.L','clav.R','neck']+[f'{a}.{s}' for a in('uarm','thigh') for s in 'LR'])>.4))
    body_patch(m,b,'cloth',.005,(dom([f'{a}.{s}' for a in('farm','farm2') for s in 'LR'])>.4)); body_patch(m,b,'cloth',.004,dom(['shin.L','shin.R'])>.4)
    body_patch(m,b,'glove',.003,(dom(['hand.L','hand.R'])>.3)); pass
    body_patch(m,b,'skin',.0,(dom(['head','neck'])>.5)&(b.v[:,2]>1.54)); hz=(dom(['head','neck'])>.5); body_patch(m,b,'hood',.010,hz&((b.v[:,2]>1.632)|(b.v[:,1]>.01)|(b.v[:,2]<1.575)))
    # eyes
    for g in ('helper-l-eye','helper-r-eye'):
        F=[f for f,q in zip(b.f,b.g) if q==g]; ix=np.unique(sum(F,[])); mp={a:i for i,a in enumerate(ix)}; P=b.v[ix]; c=P.mean(0); 
        # clean sphere at the measured centre
        r=np.linalg.norm(P-c,axis=1).mean(); u,v=UVg(24,16,0,2*np.pi,0,np.pi); Q=c+r*np.stack([np.sin(v)*np.cos(u),-np.cos(v)*1.0,np.sin(v)*np.sin(u)],-1); m.add(Q.reshape(-1,3),gridfaces(24,16)[:,::-1],'eye','head',np.stack([v,u],-1).reshape(-1,2)); b.__dict__.setdefault('eyes',[]).append(c)
    T=Fit(b,['pelvis','belly','chest','clav.L','clav.R'],V(0,.02,.86),V(0,-.005,1.43),V(0,-1,0),lo=-.15,hi=1.05,sm=2); H=lambda z:(z-.86)/.57
    # ---- fine scales over the ribs, waist and hips
    z=1.300; k=0; n=46
    while z>.845:
        for i in range(n):
            th=2*np.pi*(i+.5*(k%2))/n; w=np.mod(th+np.pi,2*np.pi)-np.pi
            if z>(1.225 if np.abs(np.cos(th))>.25 else 1.27): continue
            p=T.pt(th,H(z),.008); p2=T.pt(th+.02,H(z),.008); p3=T.pt(th,H(z)-.03,.008); nn=nrm(np.cross(p2-p,p3-p)); 
            if nn@(p-V(0,0,p[2]))<0: nn=-nn
            dn=nrm(V(0,0,-1)-nn*(nn@V(0,0,-1))); per=np.linalg.norm(T.pt(th+2*np.pi/n,H(z),0.008)-p); q=np.zeros(len(BONES),np.float32); hh=np.clip((z-1.10)/.12,0,1); lo=np.clip((1.0-z)/.10,0,1); q[BI['chest']]=hh; q[BI['pelvis']]=lo*(1-hh); q[BI['belly']]=max(0,1-hh-q[BI['pelvis']])
            scale(m,p,nn,dn,per*1.20,.036,'scale',q,i,rng.random(),lift=.16+.12*rng.random())
        z-=.0205; k+=1
    # ---- sculpted leather corselet: deep V, ribs following the muscle, gold edge
    def tor(th,z,o):
        w=np.mod(th+np.pi,2*np.pi)-np.pi; bust=np.exp(-((z-1.262)/.060)**2)*np.exp(-((np.abs(w)-.55)/.42)**2); return T.pt(th,H(z),o+.006*bust+.007*np.exp(-(w/.07)**2)*smooth(1.0,1.1,z))
    u,v=UVg(170,60,R(-92),R(92),0,1); a=np.abs(u); zt=1.352-.030*np.cos(u)**6-.075*smooth(R(55),R(88),a); zb=1.150+.045*np.minimum(a/1.1,1)**1.2-.085*np.exp(-(a/.26)); z=zb+(zt-zb)*v
    rib=sum(np.exp(-((z-(1.115+.045*k+.095*np.minimum(a,1.4)))/.0045)**2)*smooth(.07,.16,a)*smooth(1.55,1.2,a) for k in range(5))
    plate(m,tor(u,z,.021),'scale','chest',.005,seed=60,trim=.007,trimh=.0025,gild=1.,relief=.0048*rib,dent=.0006)
    u,v=UVg(130,50,R(96),R(264),0,1); w=u-np.pi; a=np.abs(w); zt=1.360-.075*smooth(R(50),R(84),a); zb=1.120+.05*np.minimum(a,1.)-.07*np.exp(-(a/.22)); z=zb+(zt-zb)*v
    rib=sum(np.exp(-((z-(1.13+.05*k+.10*a))/.0045)**2)*smooth(.10,.2,a) for k in range(5)); plate(m,T.pt(u,H(z),.021+.010*np.exp(-(w/.075)**2)*(1+.4*np.sin(z*140))),'scale','chest',.005,seed=61,trim=.007,trimh=.0025,gild=1.,relief=.0048*rib,dent=.0006)
    # hip plates, pointed, one each side over the coat
    for s0 in (-1,1):
        for k in range(2):
            u,v=UVg(40,26,-1,1,0,1); th=(R(82)+u*R(30-7*k)); z=.985-.055*k-(.085+.060*(1-np.abs(u)**1.4))*v; P=T.pt(th*s0,H(np.maximum(z,.86)),.034-.006*k+.030*v+.008*np.exp(-np.abs(u)/.14)); P[...,2]=z; plate(m,P,'scale',{'pelvis':.55,'tass.'+('L' if s0>0 else 'R'):.45},.004,flip=(s0<0),seed=62+k,trim=.006,trimh=.0025,gild=1.)
    # collar: gold-edged standing neck guard and yoke
    u,v=UVg(80,20,0,2*np.pi,0,1); u=u[:-1];v=v[:-1]; sx=np.abs(np.sin(u)); rr=.070+(.052+.050*sx**1.5)*v; zz=1.452-(.040+.030*sx+.045*np.exp(-((np.mod(u+np.pi,2*np.pi)-np.pi)/.4)**2))*v**1.4
    P=V(0,-.0,0)+(np.cos(u)*rr*1.02)[...,None]*V(0,-1,0)+(np.sin(u)*rr)[...,None]*V(1,0,0)+zz[...,None]*V(0,0,1); plate(m,P,'scale',{'chest':.9,'neck':.1},.005,cu=True,flip=True,trim=.008,trimh=.002,seed=2,edges=(0,0,0,1)); 
    tube(m,np.concatenate([P[:,-1],P[:1,-1]]),.0055,'gold','chest',k=8,wear=.8); tube(m,np.concatenate([P[:,-4],P[:1,-4]])+V(0,0,.004),.0026,'gold','chest',k=6,wear=.8)
    # belt wraps and clasp
    for q,(zz,h,o,mt) in enumerate(((1.005,.026,.026,'leather'),(.965,.018,.030,'cloth'),(.935,.022,.030,'leather'))):
        u,v=UVg(90,7,0,2*np.pi,-1,1); P=T.pt(-u[:-1],H(zz+h*v[:-1]*.0),o+.004*np.cos(v[:-1]*1.5)); P[...,2]=zz+h*v[:-1]+.012*np.sin(u[:-1]+q*2); plate(m,P,mt,'pelvis' if q else {'belly':.5,'pelvis':.5},.005,cu=True,trim=.005,trimh=.0015,seed=q)
    c=T.pt(R(-12),H(.98),.036); u,v=UVg(32,8,0,2*np.pi,.010,.030); plate(m,c+(np.cos(u)*v)[...,None]*V(1,0,0)+(np.sin(u)*v)[...,None]*V(0,0,1)-(.01-.25*v)[...,None]*V(0,-1,0)*-1,'gold','pelvis',.004,cu=False,trim=.004,trimh=.002,edges=(0,0,1,1))
    # a pouch and knife sheath for silhouette
    for th,zz in ((70,.93),(-80,.92)):
        c=T.pt(R(th),H(zz),.045); n=nrm(V(c[0],c[1]-.02,0)); s=np.cross(V(0,0,1),n); u,v=UVg(16,16,-1,1,-1,1); P=c+(u*.038)[...,None]*s+(v*.045)[...,None]*V(0,0,1)+(.022*(1-u**4)*(1-v**4))[...,None]*n; plate(m,P,'leather','pelvis',.010,trim=.006,trimh=.002,flip=False,seed=int(th))
    for s,S in ((1,'L'),(-1,'R')):
        out0=V(s,0,.25); U=J['shoulder.'+S]; E=J['elbow.'+S]; Wr=J['wrist.'+S]; y=nrm(E-U); out=nrm(out0-y*(out0@y))
        Uo=Fit(b,['uarm.'+S,'clav.'+S],U,E,out,sm=2,lo=-.35); Fo=Fit(b,['farm.'+S,'farm2.'+S],E,Wr,out,sm=2)
        # layered shoulder blades, swept back and out to a point
        C0=U; ox=V(s,0,0); fr0=V(0,-1,0)
        for k in range(4):
            u,v=UVg(64,30,-1,1,0,1); from scipy.interpolate import PchipInterpolator as Pc; q=np.linspace(0,1,4); path=np.array([(-.062,.036),(-.005,.058),(.050,.040),(.088,-.002)])+np.array([.016,-.050])*k*1.05
            px=Pc(q,path[:,0])(v)+(.034-.004*k)*smooth(.35,1,v)*(1-np.abs(u))**1.15; pz=Pc(q,path[:,1])(v); an=u*R(98); dy=(.064+.012*np.sin(v*np.pi))*(1-.05*k); sy=np.sign(an)*np.abs(np.sin(an))**.9
            P=C0+px[...,None]*ox+(sy*dy)[...,None]*fr0+(pz-(1-np.cos(an))*.058+.010*np.exp(-np.abs(u)/.10)*smooth(0,.3,v))[...,None]*V(0,0,1)-(.018*v*(1-np.abs(u)))[...,None]*fr0
            plate(m,P,'scale',{'pauld.'+S:1-.12*k,'uarm.'+S:.12*k+1e-4},.0035,flip=(s>0),seed=70+k,trim=.006,trimh=.0025,gild=1.,relief=.003*np.exp(-((v-.45-.3*np.abs(u))/.02)**2)*smooth(.06,.16,np.abs(u)),edges=(1,1,0 if k else 1,1))
        # upper-arm wraps
        for t in (.60,.68,.76): u,v=UVg(40,5,0,2*np.pi,-.05,.05); plate(m,Uo.pt(-u[:-1]*s,t+v[:-1]+.02*np.sin(u[:-1]),.008+.003*np.cos(v[:-1]*30)),'cloth','uarm.'+S,.003,cu=True,flip=s<0,trim=.003,trimh=.001,seed=int(t*100))
        # bracer with gold edging and a raised spine
        u,v=UVg(56,26,0,2*np.pi,.22,.95); u=u[:-1];v=v[:-1]; P=Fo.pt(-u*s,v,.009+.006*np.exp(-((np.mod(u+np.pi,2*np.pi)-np.pi)/.35)**2)+.007*smooth(.32,.22,v)); plate(m,P,'scale',{'farm.'+S:.5,'farm2.'+S:.5},.004,cu=True,flip=s<0,trim=.007,trimh=.002,seed=20+s)
        for j,rd in ((0,.0042),(-1,.0036),(9,.0018),(16,.0018)): tube(m,np.concatenate([P[:,j],P[:1,j]])+0*out,rd,'gold',{'farm.'+S:.5,'farm2.'+S:.5},k=6,wear=.8)
        q=np.linspace(.26,.92,20); tube(m,np.array([Fo.pt(0.,t,.0165) for t in q]),.0030,'gold',{'farm.'+S:.5,'farm2.'+S:.5},k=6,wear=.9)
        # elbow pad, knuckle guard
        u,v=UVg(24,16,-1,1,-1,1); fr=b.rest['cop.'+S]; yy=fr[:3,1]; el=nrm(V(s*.35,1,0)); el=nrm(el-yy*(el@yy)); sd=np.cross(el,yy); a=u*R(80); P=E+(v*.042)[...,None]*yy+(np.cos(a)*(.050-.012*v**2))[...,None]*el+(np.sin(a)*.046)[...,None]*sd; plate(m,P,'scale','cop.'+S,.004,flip=True,trim=.006,trimh=.0025,seed=30,gild=1.)
        hf=b.rest['hand.'+S]; back=-b.palm[S]; L=np.linalg.norm(J['kn1.'+S]-Wr); u,v=UVg(16,10,-1,1,0,1); a=u*R(65); P=Wr+((.15+.75*v)*L)[...,None]*hf[:3,1]+(np.sin(a)*.036)[...,None]*hf[:3,0]+(np.cos(a)*.020+.006)[...,None]*back
        plate(m,P,'scale','hand.'+S,.003,flip=(np.dot(np.cross(hf[:3,0],hf[:3,1]),back)<0),trim=.005,trimh=.002,seed=31)
        # thigh scales (outer side), straps, knee guard, shin wraps and guard, boot cuff
        G=Fit(b,['thigh.'+S],J['hip.'+S],J['knee.'+S],V(0,-1,0),sm=2)
        # thigh guard: one long pointed plate, sculpted lines
        u,v=UVg(56,50,-1,1,0,1); w=u*R(62)*(1-.35*v**2); t=.10+(.50+.14*(1-np.abs(u)**1.3))*v; P=G.pt((w+R(28))*s,t,.013+.010*np.exp(-np.abs(u)/.10)+.004*np.sin(v*np.pi))
        plate(m,P,'scale','thigh.'+S,.004,flip=(s<0),trim=.006,trimh=.0025,seed=80,gild=1.,relief=.0035*sum(np.exp(-((v-(.12+.2*k+.22*np.abs(u)))/.012)**2)*smooth(.08,.18,np.abs(u)) for k in range(4)))
        for t in (.70,.80): u,v=UVg(50,5,0,2*np.pi,-.022,.022); plate(m,G.pt(-u[:-1],t+v[:-1]+.012*np.sin(u[:-1]),.010),'leather','thigh.'+S,.004,cu=True,trim=.004,trimh=.001,seed=int(t*50))
        C=Fit(b,['shin.'+S],J['knee.'+S],J['ankle.'+S],V(0,-1,0),sm=2); K=J['knee.'+S]; yy=b.rest['knee.'+S][:3,1]; f=nrm(V(0,-1,0)-yy*(V(0,-1,0)@yy)); r=np.cross(f,yy)
        u,v=UVg(28,24,-1,1,-1,1); a=u*R(85); P=K+V(0,.010,0)+(v*.062*(1-.2*u*u))[...,None]*yy+(np.cos(a)*(.070-.018*v**2)+.006*np.exp(-(u/.15)**2))[...,None]*f+(np.sin(a)*.056)[...,None]*r; plate(m,P,'scale','knee.'+S,.005,flip=True,trim=.007,trimh=.003,seed=33,rivets=.04,rivin=.012,rivmat='gold',rivr=.003,gild=1.)
        u,v=UVg(30,26,R(-75),R(75),.17,.88); P=C.pt(u,v,.012+.010*np.exp(-(u/.2)**2)); plate(m,P,'scale','shin.'+S,.005,trim=.007,trimh=.003,seed=34,gild=1.)
        for q in range(9): t=.16+.085*q; u,v=UVg(44,5,0,2*np.pi,-.04,.04); plate(m,C.pt(-u[:-1],t+v[:-1]+.03*np.sin(u[:-1]+q),.006+.003*np.cos(v[:-1]*35)),'cloth','shin.'+S,.003,cu=True,trim=.003,trimh=.001,seed=q)
        for t in (.34,.62,.90): u,v=UVg(44,5,0,2*np.pi,-.02,.02); plate(m,C.pt(-u[:-1],t+v[:-1],.017+.010*np.exp(-((np.mod(u[:-1]+np.pi,2*np.pi)-np.pi)/.2)**2)),'leather','shin.'+S,.004,cu=True,trim=.004,trimh=.001,seed=40)
        A=J['ankle.'+S]; B=J['ball.'+S]; fd=nrm(V(B[0]-A[0],B[1]-A[1],0)); sd=np.cross(V(0,0,1),fd)
        for (t0,t1,bn,sd0) in ((-.066,.130,'foot.',0),(.122,.216,'toe.',1)):
            u,v=UVg(40,24,-1,1,0,1); t=t0+(t1-t0)*v; a=u*R(100); w=np.interp(t,[-.07,-.05,0,.06,.13,.17,.20,.216],[.012,.032,.040,.041,.048,.045,.030,.004])+.003; h=np.interp(t,[-.07,-.045,0,.03,.08,.13,.18,.205,.216],[.06,.115,.125,.112,.078,.060,.046,.030,.012]); cr=.0022*np.sin(t*230+2*np.cos(a))*smooth(.03,.07,t)*smooth(.16,.12,t)
            P=V(A[0],A[1],0)+t[...,None]*fd+(np.sin(a)*(w+cr))[...,None]*sd+((np.cos(a)*(h+cr))*(np.cos(a)>0)+.006)[...,None]*V(0,0,1); plate(m,P,'boot',bn+S,.004,trim=.004,trimh=.001,seed=44+sd0,edges=(1,1,0,0))
        u,v=UVg(44,10,0,2*np.pi,.80,1.02); plate(m,C.pt(-u[:-1],v[:-1],.012+.010*smooth(.85,.80,v[:-1])),'boot',{'shin.'+S:.7,'foot.'+S:.3},.005,cu=True,trim=.005,trimh=.002,seed=46)
        for t in (.05,.09): q=np.linspace(-1,1,20)*R(95); h=np.interp(t,[0,.03,.08,.13],[.125,.112,.078,.060])+.006; tube(m,V(A[0],A[1],.006)+t*fd+(np.sin(q)*.049)[:,None]*sd+(np.cos(q)*h)[:,None]*V(0,0,1),.006,'leather','foot.'+S,flat=.4,k=6)
        u,v=UVg(28,14,0,2*np.pi,0,1); P=V(A[0],A[1],0)+(.068+np.cos(u)*v*.135)[...,None]*fd+(np.sin(u)*v*(.042+.006*np.cos(u)))[...,None]*sd+V(0,0,.010); plate(m,P,'leather','foot.'+S,.010,seed=43,trim=.004)
    # ---- half mask
    hc=(b.eyes[0]+b.eyes[1])/2; b.eyec=hc
    HF=Fit(b,['head','neck'],hc+V(0,.075,-.17),hc+V(0,.075,.13),V(0,-1,0),sm=2,lo=0,hi=1)
    u,v=UVg(70,34,R(-100),R(100),0,1); t=np.interp(v,[0,1],[.10,1.]); top=(hc[2]-.020-.004*np.cos(u*2)+.012*np.exp(-(u/.20)**2)*0 -(hc[2]-.17))/.30; tt=.08+(top-.08)*v
    tt=tt+.030*np.exp(-(np.abs(u)/.16))*v+.018*smooth(.5,1.4,np.abs(u))*v; P=HF.pt(u,tt,.009+.019*np.exp(-(np.abs(u)/.20))*smooth(.15,.95,v)+.012*np.exp(-(u/.45)**2)*smooth(.5,.1,v)); plate(m,P,'mask','head',.003,trim=.004,trimh=.0018,seed=50,gild=1.)
    # ---- deep hood
    c0=hc+V(0,.095,.0)
    def hood(a,q,inner=0.):
        # a: angle over the head from left jaw (-1) over crown (0) to right (+1); q: 0 = front rim, 1 = back
        an=a*R(128+52*smooth(.45,.8,q)) if False else a*(R(128)+R(58)*smooth(.30,.62,np.asarray(q))); w=.108+.012*np.cos(an); h=.142
        rimy=-.168-.052*np.exp(-(an/.55)**2)-.010*np.cos(an)+.030*np.abs(a)**2; back=.130
        y=rimy+(back-rimy)*q; close=np.sqrt(np.clip(1-np.clip((q-.42)/.58,0,1)**2.3,0,1)); peak=(.034*np.exp(-(np.abs(an)/.34))-.030*np.exp(-(an/.9)**2)*np.exp(-(q/.10)))*(1-q)**1.5
        x=np.sin(an)*w*close*(1-.10*np.exp(-(q/.12)**2)); zz=np.cos(an)*(h+peak)*(.35+.65*close if True else 1)*np.where(np.cos(an)>0,1,1.35)-.030*q*(np.cos(an)>0)
        fold=.009*N0(np.stack([a*2.4,q*6,0*a],-1),1.0,3)+.0055*np.sin(q*19+4*np.abs(a)**2+2.5*np.sin(a*4))*smooth(0,.2,q)*(.5+np.abs(a))
        d=nrm(np.stack([np.sin(an),0*an,np.cos(an)],-1)); return c0+np.stack([x,y,zz-.0],-1)+d*(fold)[...,None]
    u,v=UVg(90,56,-1,1,0,.995); P=hood(u,v); plate(m,P,'hood','head',.006,flip=False,trim=.010,trimh=.003,seed=52,edges=(0,0,1,0),dent=.003,gild=.0); tube(m,P[4:-4,1],.0030,'gold','head',k=6,wear=.8)
    b.hoodrim=P[:,0]
    # cowl draped over neck and shoulders
    u,v=UVg(140,30,0,2*np.pi,0,1); u=u[:-1];v=v[:-1]; sx=np.abs(np.sin(u)); f=np.clip(np.cos(u),0,1); rr=.100+(.034+.058*sx**1.4+.040*(1-f))*v**1.1+.013*np.sin(v*11+2.2*np.cos(u)+np.sin(u*2))*(1-v*.35); zz=1.520-.02*f-(.090+.075*np.exp(-((np.mod(u+np.pi,2*np.pi)-np.pi)/.5)**2)+.06*np.clip(-np.cos(u),0,1))*v**1.25
    fold=.007*np.sin(u*8+2*np.sin(2*u)+v*4)*v+.006*N0(np.stack([np.cos(u)*3,np.sin(u)*3,v*3],-1),1.,2); P=V(0,.002,0)+(np.cos(u)*(rr+fold))[...,None]*V(0,-1,0)+(np.sin(u)*(rr+fold))[...,None]*V(1,0,0)+zz[...,None]*V(0,0,1)
    W=np.zeros(u.shape+(len(BONES),),np.float32); W[...,BI['neck']]=.55*(1-v); W[...,BI['head']]=.25*(1-v); W[...,BI['chest']]=1-.80*(1-v)
    plate(m,P,'hood',W,.006,cu=True,flip=True,trim=.006,trimh=.002,seed=53,dent=.002,edges=(0,0,0,1)); Wc=np.zeros((len(P)+1,len(BONES)),np.float32); Wc[:,BI['chest']]=1; hem=np.concatenate([P[:,-1],P[:1,-1]]); tube(m,hem+V(0,0,.002),.0042,'gold','chest',k=6,wear=.8); h2=np.concatenate([P[:,-4],P[:1,-4]]); tube(m,h2+V(0,0,.0055),.0020,'gold','chest',k=6,wear=.8)
    b,m=heroic(b,m,.105,.90,.004,.09,1.02); return b,m
def glaive():
    """centre at origin, shaft along +Y, flat of the blades facing Z"""
    m=Mesh(); hl=.66
    y=np.linspace(-hl,hl,120); r=.0162+.0006*N0(np.stack([0*y,y*14,0*y],1)); tube(m,np.stack([.0008*N1(np.stack([y*0,y*6,y*0],1)),y,0*y],1),r,'wood','weapon',k=12,wear=.15,up=V(0,0,1))
    for a,b0 in ((-.46,-.16),(.16,.46)):
        q=np.linspace(a,b0,90); tube(m,np.stack([0*q,q,0*q],1),.0178+.0012*np.abs(np.sin(q*150)),'wrap','weapon',k=10,wear=.2,up=V(0,0,1))
        for e in (a,b0): tube(m,[V(0,e-.007,0),V(0,e+.007,0)],.0200,'gold','weapon',k=12,wear=.8)
    for sg in (-1,1):
        for q,w,r0 in ((hl-.10,.012,.0205),(hl-.02,.030,.0225),(hl+.045,.010,.0215)): tube(m,[V(0,sg*(q-w),0),V(0,sg*(q-w*.3),0),V(0,sg*(q+w*.3),0),V(0,sg*(q+w),0)],np.array([r0*.86,r0,r0,r0*.86]),'gold','weapon',k=12,wear=.8)
        tube(m,[V(0,sg*q,0) for q in (hl-.03,hl+.01,hl+.05,hl+.085)],np.array([.0205,.0195,.0170,.0085]),'iron','weapon',k=12,wear=.7)   # socket
        L=.47; t=np.linspace(0,1,64); c=.030*np.sin(t*np.pi*.9)*0+.045*t**2; wd=(.022+.016*np.sin(np.clip(t*1.25,0,1)*np.pi)**.8*(1-t*.3))*np.sqrt(np.clip(1-t**6,0,1))+.0002; wd*=1+.0*t; 
        nick=np.minimum(0,N1(np.stack([t*0,t*30+sg,t*0],-1))+.45)*.012
        U=np.array([-1,-.72,-.25,0,.25,.72,1.]); T=np.array([.0002,.0022,.0042,.0055,.0042,.0022,.0002])
        x=c[:,None]*sg+wd[:,None]*U[None]+np.where(np.abs(U)==1,nick[:,None]*np.sign(U),0); yy=np.repeat((hl+.02+t*L)[:,None],7,1); zt=T[None]*(1-.55*t)[:,None]
        P=np.concatenate([np.stack([x,yy,zt],-1),np.stack([x,yy,-zt],-1)[:,::-1]],1); P[...,1]*=sg; P[...,2]*=1; n,k=P.shape[:2]; idx=np.arange(n*k).reshape(n,k)
        F=np.concatenate([np.stack([idx[i],idx[i+1],np.roll(idx[i+1],-1),np.roll(idx[i],-1)],1) for i in range(n-1)]); F=F if sg>0 else F[:,::-1]
        w=np.array([1,.5,0,.6,0,.5,1]); cv=np.array([0,.1,.8,.0,.8,.1,0]); m.add(P.reshape(-1,3),F,'blade','weapon',P.reshape(-1,3)[:,:2]*1.,np.tile(np.r_[w,w[::-1]],n),np.tile(np.r_[cv,cv[::-1]],n))
    return m
