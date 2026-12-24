"""The Warden: chalk-white lacquered plate over mail and quilted cloth."""
import numpy as np
from util import *
from skel import *
from geo import *
R=np.radians
def build():
    b=Body(**WARDEN); m=Mesh(); J=b.J; WH='white'; GI=1.
    dom=lambda bones: b.W[:,[BI[x] for x in bones]].sum(1)
    # ---- under layers (skinned)
    bodyW=b.W
    arms=[f'{a}.{s}' for a in ('uarm','farm','farm2') for s in 'LR']; hands=['hand.L','hand.R']
    body_patch(m,b,'mail',.012,(dom(['belly','chest','clav.L','clav.R','neck']+[f'uarm.{s}' for s in 'LR']+['farm.L','farm.R','farm2.L','farm2.R','pelvis'])>.5))
    body_patch(m,b,'quilt',.010,(dom(['thigh.L','thigh.R','pelvis'])>.3)); body_patch(m,b,'quilt',.001,(dom(['shin.L','shin.R'])>.5)&(b.v[:,2]>.10))
    body_patch(m,b,'glove',.004,(dom(hands)>.3))
    # ---- torso
    T=Fit(b,['pelvis','belly','chest','clav.L','clav.R'],V(0,.02,.98),V(0,.0,1.60),V(0,-1,0),lo=-.15,hi=1.05,sm=3)
    H=lambda z:(z-.98)/.62
    # breastplate: two hard pectoral planes meeting in a keel, undercut below, drawn in to the waist
    def torso(th,z,o):
        t=H(z); w=np.mod(th+np.pi,2*np.pi)-np.pi; c=np.cos(w); front=np.clip(c,0,1); keel=np.exp(-(w/.16)**2)
        pec=np.exp(-np.abs((z-1.405)/.105)**2.6)*np.exp(-((np.abs(w)-.55)/.52)**4); under=np.exp(-((z-1.268)/.030)**2)*front
        return T.pt(th,t,o+keel*.030*smooth(1.0,1.2,z)*smooth(1.56,1.42,z)+pec*.030-under*.012+np.abs(np.sin(w))**3*.004)
    u,v=UVg(220,70,R(-88),R(88),0,1); au=np.abs(u)
    ztop=1.565-.050*np.cos(u)**8-.13*smooth(R(52),R(80),au); zbot=1.205+.060*np.minimum(au/.9,1)-.055*np.exp(-(u/.22)**2)
    z=zbot+(ztop-zbot)*v
    # raised ribs sweeping from the keel out to the shoulders
    rib=0
    for k in range(4): rib=rib+np.exp(-((z-(1.30+.050*k+.115*np.minimum(au,1.25)**1.15))/.0065)**2)*smooth(.10,.22,au)*smooth(1.30,1.0,au)
    plate(m,torso(u,z,.032),WH,'chest',.007,rivets=.085,seed=1,trim=.013,trimh=.005,gild=GI,relief=.0075*rib)
    # segmented abdomen, each lame drawn to a point
    for k in range(4):
        u,v=UVg(120,14,R(-86),R(86),0,1); zb=1.225-.055*k-.052*np.exp(-(u/.30)**2)-.0; z=zb+(.074)*v
        plate(m,torso(u,np.maximum(z,.99),.030-.003*k+.010*(1-v)),WH,{'belly':.35+.18*k,'chest':.65-.18*k},.004,seed=2+k,trim=.007,trimh=.0025,gild=GI,rivets=.09,edges=(1,1,1,0))
    # backplate
    u,v=UVg(80,50,R(94),R(266),0,1); a=np.abs(u-np.pi); zt=1.555-.10*smooth(R(50),R(80),a); zb=1.06+0*u
    w=u-np.pi; rib=sum(np.exp(-((zb+(zt-zb)*v-(1.20+.075*k+.10*np.abs(w)))/.006)**2)*smooth(.08,.2,np.abs(w)) for k in range(4)); P=torso(u,zb+(zt-zb)*v,.026+.016*np.exp(-(w/.09)**2)); plate(m,P,WH,'chest',.005,rivets=.08,seed=3,trim=.013,trimh=.005,gild=GI,relief=.006*rib)
    # side straps
    for s in (-1,1):
        for zz in (1.17,1.29):
            u,v=UVg(14,6,R(72),R(110),zz-.014,zz+.014); P=torso(u*s,v,.044)
            plate(m,P if s>0 else P,'leather','chest',.004,flip=s<0,trim=.004,trimh=.001,rivets=.05,rivin=.012,seed=4+s)
            rivet(m,torso(R(90)*s,np.float64(zz),.046),V(s,0,0),.012,'iron','chest')
    # fauld: overlapping hoops
    for k in range(4):
        z0=1.045-.047*k; u,v=UVg(120,9,0,2*np.pi,0,1); u=u[:]; 
        z=z0-.062*v+.012*np.cos(u)**2; o=.034+.011*k+.012*v+.004*np.sin(v*np.pi)
        P=T.pt(-u[:-1],H(np.maximum(z[:-1],.955)),o[:-1]); P[...,2]=z[:-1]
        plate(m,P,WH,{'pelvis':1-.15*(3-k)/3,'belly':.15*(3-k)/3+1e-4},.0035,cu=True,trim=.009,trimh=.0025,rivets=.085,rivin=.045,seed=8+k,flip=False,edges=(0,0,1,1))
    # belt + buckle
    u,v=UVg(100,7,0,2*np.pi,-.02,.02); P=T.pt(-u[:-1],H(1.055)+0*v[:-1],.052+0*v[:-1]); P[...,2]=1.055+v[:-1]; plate(m,P,'leather','pelvis',.006,cu=True,trim=.006,trimh=.0015,seed=13)
    c=T.pt(R(8),H(1.055),.062); u,v=UVg(12,12,-.034,.034,-.034,.034); P=c+u[...,None]*V(1,0,0)+v[...,None]*V(0,0,1)-(1-(u/.05)**2-(v/.05)**2)[...,None]*V(0,.01,0)
    plate(m,P,'iron','pelvis',.006,trim=.012,trimh=.004,seed=14)
    # tassets: big thigh plates on the half-way hinge bones
    for s,S in ((1,'L'),(-1,'R')):
        G=Fit(b,['thigh.'+S,'pelvis'],J['hip.'+S],J['knee.'+S],V(0,-1,0),sm=3)
        for k in range(3):
            u,v=UVg(44,22,R(-50),R(50),0,1); w=u/R(50); hw=1-.18*k; u=w*R(50)*hw+R(24)
            z=-.03+.115*k+(.13+.02*k+.085*(1-np.abs(w)**1.3))*v; o=.054-.006*k+.016*v+.016*np.exp(-(w/.16)**2); P=G.pt(u*s,z,o)
            plate(m,P,WH,'tass.'+S,.004,flip=(s<0),trim=.009,trimh=.0035,rivets=.07,seed=15+k+3*s,gild=GI)
        for a in (-20,45):   # hanging straps
            tube(m,[G.pt(R(a)*s,-.13,.045),G.pt(R(a)*s,-.05,.058),G.pt(R(a)*s,.06,.066)],.011,'leather',{'pelvis':.5,'tass.'+S:.5},flat=.35,up=V(0,-1,0))
        # cuisse
        u,v=UVg(44,30,R(-115),R(115),.36,.86); P=G.pt(u*s,v,.016+.014*np.exp(-(u/.25)**2)); plate(m,P,WH,'thigh.'+S,.004,flip=(s<0),trim=.012,trimh=.003,seed=20+s,rivets=.08,gild=GI)
        for t in (.48,.74): u,v=UVg(24,5,R(100),R(260),t-.03,t+.03); plate(m,G.pt(u*s,v,.014),'leather','thigh.'+S,.004,flip=(s<0),trim=.004,trimh=.001,seed=22)
        # knee cop
        K=J['knee.'+S]; fr=b.rest['knee.'+S]; y=fr[:3,1]
        u,v=UVg(40,30,-1,1,-1,1); a=u*R(98); h=v*.088*(1-.25*np.abs(u)**2)+.060*np.clip(v,0,1)*np.exp(-(u/.20)**2)-.030*np.clip(-v,0,1)*np.exp(-(u/.2)**2); rr=(.083-.030*np.abs(v)**2.2)+.022*np.exp(-(np.abs(u)/.13))+.004
        f=V(0,-1,0); f=nrm(f-y*(f@y)); r=np.cross(f,y)*1.; P=K+V(0,.012,0)+h[...,None]*y+(np.cos(a)*rr)[...,None]*f+(np.sin(a)*rr*.86)[...,None]*r
        plate(m,P,WH,'knee.'+S,.005,flip=True,trim=.010,trimh=.003,seed=24+s,rivets=.05,rivin=.016,gild=GI)
        # outer fan of the knee
        ct=K+s*V(.080,0,0); u,v=UVg(20,12,0,2*np.pi,.004,.052); q=1+.18*np.cos(u*2); P=ct+(np.cos(u)*v*q)[...,None]*V(0,1,0)+(np.sin(u)*v*q*1.15)[...,None]*V(0,0,1)+(s*(.012-.18*v))[...,None]*V(1,0,0)
        plate(m,P,WH,'knee.'+S,.004,flip=(s>0),trim=.008,trimh=.0025,seed=26,edges=(0,0,0,1)); rivet(m,ct+s*V(.014,0,0),V(s,0,0),.011,'iron','knee.'+S)
        for q in (-1,1):
            u,v=UVg(30,8,R(-85),R(85),0,1); z=q*(.055+.05*v); rr=.079+.0*v-.004*v
            P=K+V(0,.012,0)+z[...,None]*y+(np.cos(u)*rr)[...,None]*f+(np.sin(u)*rr*.88)[...,None]*r; plate(m,P,WH,'knee.'+S if q<0 else {'knee.'+S:.5,'thigh.'+S:.5},.0035,flip=(q>0)^False,trim=.007,trimh=.002,seed=28+q)
        # greave: shin ridge, calf swell
        C=Fit(b,['shin.'+S,'foot.'+S],J['knee.'+S],J['ankle.'+S],V(0,-1,0),sm=3)
        u,v=UVg(80,40,0,2*np.pi,.16,.93); u=u[:-1];v=v[:-1]; P=C.pt(-u,v,.015+.018*np.exp(-((np.mod(u+np.pi,2*np.pi)-np.pi)/.2)**2)*smooth(1,.8,v)+.012*smooth(.86,.95,v)+.01*smooth(.24,.16,v))
        plate(m,P,WH,'shin.'+S,.004,cu=True,trim=.013,trimh=.0035,seed=30+s,rivets=.08,gild=GI)
        for t in (.36,.66):
            u,v=UVg(60,5,0,2*np.pi,t-.018,t+.018); plate(m,C.pt(-u[:-1],v[:-1],.021+.018*np.exp(-((np.mod(u[:-1]+np.pi,2*np.pi)-np.pi)/.2)**2)),'leather','shin.'+S,.004,cu=True,trim=.004,trimh=.001,seed=32)
        # sabaton: lames over the foot
        A=J['ankle.'+S]; B=J['ball.'+S]; fd=nrm(V(B[0]-A[0],B[1]-A[1],0)); sd=np.cross(V(0,0,1),fd)
        L=np.linalg.norm((B-A)[:2])
        for k in range(8):
            t0=-.12+k*.215; u,v=UVg(26,7,-1,1,0,1); t=t0+.30*v; w=np.interp(t,[-.2,0,.5,1.0,1.35,1.65],[.052,.054,.058,.064,.060,.040])+.004; h=np.interp(t,[-.2,0,.5,1.0,1.35,1.7],[.150,.130,.096,.072,.058,.040])+.004*(1-v)
            a=u*R(96); P=V(A[0],A[1],0)+(t*L*1.02)[...,None]*fd+(np.sin(a)*w)[...,None]*sd+((np.cos(a)*(h-.0))*(np.cos(a)>0)+.004)[...,None]*V(0,0,1)
            plate(m,P,WH,'foot.'+S if k<5 else 'toe.'+S,.003,flip=False,trim=.006,trimh=.002,seed=34+k)
        tt=np.linspace(0,1,10); u,v=UVg(26,10,-1,1,0,1); a=u*R(96); q=np.sqrt(1-v**2*.98); P=V(A[0],A[1],0)+((1.36+.42*v)*L*1.02)[...,None]*fd+(np.sin(a)*.062*q)[...,None]*sd+((np.cos(a)*.060*q**.7)*(np.cos(a)>0)+.004)[...,None]*V(0,0,1); plate(m,P,WH,'toe.'+S,.003,flip=False,trim=.005,trimh=.002,seed=41)
        u,v=UVg(24,6,R(100),R(260),0,.085); P=V(A[0],A[1]-.0,0)+(np.cos(u)*.062)[...,None]*fd+(np.sin(u)*.050)[...,None]*sd+v[...,None]*V(0,0,1); plate(m,P,WH,'foot.'+S,.004,flip=False,trim=.008,seed=42)
        u,v=UVg(20,14,0,2*np.pi,.0,1); t=np.cos(u)*v; P=V(A[0],A[1],0)+((.62+1.12*t)*L)[...,None]*fd+(np.sin(u)*v*.052)[...,None]*sd+V(0,0,.008); plate(m,P,'leather','foot.'+S,.008,seed=43,trim=.004)
    # mail skirt and quilted skirt
    for lay,(mat,o,l0,l1) in enumerate((('mail',.030,1.02,.70),('quilt',.020,1.02,.60))):
        u,v=UVg(141,34,0,2*np.pi,0,1); u=u[:-1]; v=v[:-1]; z=l0+(l1-l0)*v; fold=.010*v*np.sin(u*(17 if lay else 23)+1.3*np.sin(u*3))*(1.5 if lay else .8)
        P=T.pt(-u,H(np.maximum(z,.99)),o+.05*v+fold); P[...,2]=z+(.02*N0(np.stack([np.cos(u)*2,np.sin(u)*2,0*u],-1),1.7)*v)
        W=np.zeros(u.shape+(len(BONES),),np.float32); sL=smooth(-.10,.10,P[...,0]); k=.75*smooth(.15,1,v)*(.35+.65*np.clip(np.cos(u),0,1)+.25*np.clip(-np.cos(u),0,1)); W[...,BI['thigh.L']]=k*sL; W[...,BI['thigh.R']]=k*(1-sL); W[...,BI['pelvis']]=1-k
        plate(m,P,mat,W,.004 if lay==0 else .010,cu=True,trim=.004,trimh=.001,seed=44+lay,dent=.002)
    # ---- arms
    for s,S in ((1,'L'),(-1,'R')):
        U=Fit(b,['uarm.'+S],J['shoulder.'+S],J['elbow.'+S],V(0,-1,0),sm=3); out=nrm(V(s,0,.3)-U.y*(V(s,0,.3)@U.y)); 
        Fo=Fit(b,['farm.'+S,'farm2.'+S],J['elbow.'+S],J['wrist.'+S],out,sm=3); Uo=Fit(b,['uarm.'+S],J['shoulder.'+S],J['elbow.'+S],out,sm=3)
        fl=(s<0)
        # pauldron: domed cap + lames, larger on the shield side
        big=1.10 if s>0 else 1.0; C=J['shoulder.'+S]; ox=V(s,0,0); up=V(0,0,1); fr0=V(0,-1,0)
        def shell(path,dy,dz,u,v,peak,point,drop=0.):
            k=np.linspace(0,1,len(path)); path=np.array(path)*big; px=np.interp(v,k,path[:,0]); pz=np.interp(v,k,path[:,1]); 
            from scipy.interpolate import PchipInterpolator as Pc
            px=Pc(k,path[:,0])(v); pz=Pc(k,path[:,1])(v); a=u*R(104); sy=np.sign(a)*np.abs(np.sin(a))**.86; ey=np.interp(v,k,dy)*big; ez=np.interp(v,k,dz)*big
            rd=np.exp(-(np.abs(u)/.13)); px=px+point*smooth(.4,1,v)*(1-np.abs(u))**1.2; q=(1-np.cos(a))
            return C+px[...,None]*ox+(sy*ey)[...,None]*fr0+(pz-q*ez+peak*rd*smooth(0,.25,v))[...,None]*up-(q*drop)[...,None]*ox
        u,v=UVg(180,190,-1,1,0,1)
        main=[(-.120,.082),(-.055,.118),(.030,.128),(.105,.092),(.150,.018)]
        plate(m,shell(main,[.080,.108,.126,.130,.126],[.055,.088,.105,.105,.092],u,v,.020,.030),WH,'pauld.'+S,.006,flip=(s>0),trim=.013,trimh=.006,seed=50+5*s,rivets=.075,gild=GI,rivin=.034,relief=.0060*sum(np.exp(-((v-(.30+.17*k+.16*np.abs(u)))/.019)**2)*smooth(.05,.14,np.abs(u))*smooth(1,.8,np.abs(u)) for k in range(3)))
        for k in range(3):   # lames marching down the arm, each to a point
            u,v=UVg(70,16,-1,1,0,1); x0=.128-.004*k; z0=.028-.060*k
            plate(m,shell([(x0-.028,z0+.018),(x0+.010,z0-.010),(x0+.024,z0-.062)],[.118-.008*k]*3,[.100-.004*k]*3,u,v,.014,.026-.004*k),WH,{'pauld.'+S:1-.22*k,'uarm.'+S:.22*k+1e-4},.0045,flip=(s>0),trim=.009,trimh=.004,seed=54+k+5*s,rivets=.07,gild=GI,edges=(1,1,0,1),rivin=.02)
        # rerebrace
        u,v=UVg(60,24,0,2*np.pi,.42,.88); u=u[:-1];v=v[:-1]; plate(m,Uo.pt(-u*s,v,.018),WH,'uarm.'+S,.004,cu=True,flip=(s<0),trim=.010,trimh=.003,seed=62+s,rivets=.07,gild=GI)
        # elbow cop + wing
        E=J['elbow.'+S]; fr=b.rest['cop.'+S]; y=fr[:3,1]; el=nrm(V(s*.35,1,0)); el=nrm(el-y*(el@y)); sd=np.cross(el,y)
        u,v=UVg(40,24,-1,1,-1,1); a=u*R(115); h=v*.066*(1-.2*u*u); rr=.070-.022*np.abs(v)**2.2+.012*np.exp(-(u/.2)**2-(v/.4)**2)
        P=E+h[...,None]*y+(np.cos(a)*rr)[...,None]*el+(np.sin(a)*rr*.95)[...,None]*sd; plate(m,P,WH,'cop.'+S,.004,flip=True,trim=.009,trimh=.003,seed=64+s,rivets=.05,rivin=.014,gild=GI)
        o2=nrm(out-y*(out@y)); ct=E+o2*.062; e2=np.cross(y,o2); u,v=UVg(24,10,0,2*np.pi,.004,.056); q=1+.25*np.cos(2*u); P=ct+(np.cos(u)*v*q)[...,None]*y+(np.sin(u)*v)[...,None]*e2+(.012-.16*v)[...,None]*o2
        plate(m,P,WH,'cop.'+S,.004,flip=False,trim=.007,trimh=.0025,seed=66,edges=(0,0,0,1)); rivet(m,ct+o2*.014,o2,.010,'iron','cop.'+S)
        # vambrace with flared cuff
        u,v=UVg(64,34,0,2*np.pi,.20,.97); u=u[:-1];v=v[:-1]; plate(m,Fo.pt(-u*s,v,.015+.014*smooth(.28,.18,v)+.010*np.exp(-((np.mod(u+np.pi,2*np.pi)-np.pi)/.3)**2)),WH,{'farm.'+S:.5,'farm2.'+S:.5},.004,cu=True,flip=(s<0),trim=.012,trimh=.003,seed=68+s,rivets=.07,gild=GI)
        for t in (.42,.74): u,v=UVg(50,5,0,2*np.pi,t-.022,t+.022); plate(m,Fo.pt(-u[:-1]*s,v[:-1],.020+.010*np.exp(-((np.mod(u[:-1]+np.pi,2*np.pi)-np.pi)/.3)**2)),'leather',{'farm.'+S:.5,'farm2.'+S:.5},.004,cu=True,flip=(s<0),trim=.004,trimh=.001,seed=70)
        # gauntlet: flared cuff, back-of-hand plate, finger lames
        w=J['wrist.'+S]; hf=b.rest['hand.'+S]; hy=hf[:3,1]; hx=hf[:3,0]; back=-b.palm[S]
        u,v=UVg(44,16,0,2*np.pi,0,1); u=u[:-1];v=v[:-1]; fy=Fo.y; rr=.043+.026*(1-v)**1.6; e1=nrm(hx-fy*(hx@fy)); e2=np.cross(fy,e1); P=w+((-.095+.115*v))[...,None]*fy+(np.cos(u)*rr*1.05)[...,None]*e1+(np.sin(u)*rr*.92)[...,None]*e2
        plate(m,P,WH,'cuff.'+S,.0035,cu=True,flip=False,trim=.009,trimh=.003,seed=72+s,rivets=.05,gild=GI)
        L=np.linalg.norm(J['kn1.'+S]-w)
        for k in range(3):
            u,v=UVg(24,8,-1,1,0,1); a=u*R(80); y0=.08+.30*k; P=w+((y0+.38*v)*L)[...,None]*hy+(np.sin(a)*(.046-.002*k))[...,None]*hx+(np.cos(a)*(.030-.0012*k)+.004)[...,None]*back
            plate(m,P,WH,'hand.'+S,.003,flip=(np.dot(np.cross(hx,hy),back)<0),trim=.006,trimh=.002,seed=74+k)
        for k in range(4):
            # follow the curled finger by sampling the posed glove: knuckle row + first phalanx
            kc=J['kn0.'+S]+(J['kn2.'+S]-J['kn0.'+S])*(k/3.); rad=.0125
            for q in range(3):
                an=R(10+34*q); c=kc+hy*(.004+.016*q*np.cos(an))-back*(.010*q*q*.8)+back*.010; dy=nrm(hy*np.cos(an)-back*np.sin(an)); db=nrm(back*np.cos(an)+hy*np.sin(an))
                u,v=UVg(10,5,-1,1,-1,1); a=u*R(85); P=c+(v*.011)[...,None]*dy+(np.sin(a)*rad)[...,None]*hx+(np.cos(a)*rad*.8)[...,None]*db
                plate(m,P,WH,'hand.'+S,.002,flip=(np.dot(np.cross(hx,hy),back)<0),trim=.003,trimh=.001,seed=78+k+q,dent=0)
    # ---- gorget
    u,v=UVg(110,16,0,2*np.pi,0,1); u=u[:-1];v=v[:-1]; sx=np.abs(np.sin(u)); rr=.098+(.075+.075*sx**1.5+.02*np.clip(np.cos(u),0,1))*v; zz=1.612-(.066+.020*sx+.050*np.exp(-(((np.mod(u+np.pi,2*np.pi)-np.pi))/.34)**2))*v**1.25
    P=V(0,-.018,0)+(np.cos(u)*rr*1.02)[...,None]*V(0,-1,0)+(np.sin(u)*rr)[...,None]*V(1,0,0)+zz[...,None]*V(0,0,1); plate(m,P,WH,{'chest':.85,'neck':.15},.005,cu=True,flip=True,trim=.013,trimh=.005,seed=83,rivets=.05,edges=(0,0,0,1),gild=GI)
    for k in range(3):
        u,v=UVg(72,8,0,2*np.pi,0,1); u=u[:-1];v=v[:-1]; zz=1.535+.036*k+.052*v+.012*np.cos(u)*(-1); rr=(.112-.014*k-.010*v+.010*(k==0)*(1-v)); c=V(0,-.022-.006*k,0)
        P=c+(np.cos(u)*rr*1.08)[...,None]*V(0,-1,0)+(np.sin(u)*rr)[...,None]*V(1,0,0)+zz[...,None]*V(0,0,1); plate(m,P,WH,{'neck':.35+.2*k,'chest':.65-.2*k},.004,cu=True,flip=False,trim=.008,trimh=.0025,seed=84+k,rivets=.05)
    # ---- helm: smooth closed shell with one narrow vertical slit
    hc=V(0,-.050,1.770)
    def helm(u,v,o=0.):   # v 0 rim .. 1 crown; narrow wedge face drawn to a pointed chin
        w=np.mod(u+np.pi,2*np.pi)-np.pi; e=v*np.pi/2; f=np.clip(np.cos(w),0,1); tap=np.cos(e)**.62; low=smooth(.62,0,v)
        zz=-.120+.258*np.sin(e)**1.02; rx=(.104+o)*(1-.10*low-.14*low*f**2); ry=(.128+o)
        x=np.sin(w)*rx*tap; y=-np.cos(w)*ry*tap
        wedge=np.clip(1-np.abs(w)/.95,0,1); y=y-(wedge*.030+np.exp(-np.abs(w)/.10)*.010)*tap*(.55+.45*low)
        chin=smooth(.42,0,v); zz=zz-chin*(.078*np.clip(1-np.abs(w)/.80,0,1)**1.15)+chin*.004*np.exp(-((np.abs(w)-1.25)/.42)**2)
        y=y+chin*.012*f
        return hc+np.stack([x,y,zz],-1)
    sl=R(2.3)
    u,v=UVg(220,80,sl,2*np.pi-sl,0,.985); P=helm(u,v); plate(m,P,WH,'head',.004,trim=.006,trimh=.0030,seed=90,edges=(1,1,1,0),dent=.0007,gild=GI)
    for v0,v1 in ((0,.07),(.56,.985)):
        u,v=UVg(8,24,-sl*1.05,sl*1.05,v0,v1); P=helm(u,v); P[...,1]-=.0006; plate(m,P,WH,'head',.0045,trim=.003,trimh=.001,seed=91,edges=(0,0,0,0),dent=0)
    # brow plate: a second shell whose lower edge sweeps from the slit back to the nape
    u,v=UVg(200,40,-np.pi,np.pi,0,1); a=np.abs(u); lo=.50+.20*np.exp(-(a/.16)**2)-.10*smooth(.3,1.5,a)-.16*smooth(1.5,3.0,a); P=helm(u,lo+(.985-lo)*v,.0065); plate(m,P,WH,'head',.0045,trim=.008,trimh=.0035,seed=92,gild=GI,edges=(0,0,1,0),rivets=.04,rivr=.003,rivin=.018)
    # cheek plates swept back from the slit
    for sx in (-1,1):
        u,v=UVg(60,40,0,1,0,1); a=(.30+1.25*u); lo=.03+.10*u**1.5; hi=.40-.20*u**1.3+.03*np.sin(u*np.pi); P=helm(a*sx,lo+(hi-lo)*v,.0045); plate(m,P,WH,'head',.003,flip=(sx<0),trim=.005,trimh=.0022,seed=93+sx,gild=GI)
        for i in range(5):   # breaths: slanted cuts
            uu=(.46+.13*i)*sx; q0=helm(np.float64(uu),np.float64(.135+.012*i),.0085); q1=helm(np.float64(uu+.05*sx),np.float64(.235+.004*i),.0085); tube(m,[q0,(q0*2+q1)/3,(q0+2*q1)/3,q1],[.0008,.0030,.0030,.0008],'black','head',k=6,flat=.5)
    # crest: one thin iron blade rising along the crown and swept back past the nape
    t=np.linspace(0,1,80); a=R(34)+t*R(118); base=np.stack([0*t,-np.cos(a)*.126,np.sin(a)*.126+.012],1); nn=np.stack([0*t,-np.cos(a),np.sin(a)],1); hgt=.012+.082*t**1.25*(1-smooth(.90,1.,t)*.96); back=np.stack([0*t,.055*t**2,.012*t],1)
    tip=base+nn*hgt[:,None]+back; tip[:,2]+=.0012*np.sin(t*40)*(t>.3); vv=np.linspace(0,1,14); th=.0042*(1-vv)**.7+.0006
    for sd in (-1,1):
        P=hc+(base-nn*.012)[:,None]*(1-vv[None,:,None])+tip[:,None]*vv[None,:,None]; P=P+np.stack([sd*np.repeat(th[None],80,0),0*P[...,0],0*P[...,0]],-1); plate(m,P,'iron','head',.0015,flip=(sd>0),trim=.004,trimh=.0008,seed=94,dent=.0004)
    u,v=UVg(40,20,0,2*np.pi,0.02,.97); P=helm(u[:-1],v[:-1]); P=hc+(P-hc)*.93; plate(m,P,'black','head',.002,cu=True,dent=0)
    # rear lobster tail
    for k in range(4):
        u,v=UVg(40,8,R(105),R(255),0,1); zz=hc[2]-.100-.020*k-.036*v; rr=.112+.010*k+.016*v; P=V(hc[0],hc[1],0)+(-np.cos(u)*(rr*1.10))[...,None]*V(0,1,0)+(np.sin(u)*rr)[...,None]*V(1,0,0)+zz[...,None]*V(0,0,1)
        plate(m,P,WH,{'head':.75-.12*k,'neck':.25+.12*k},.003,flip=False,trim=.007,trimh=.002,seed=95+k,rivets=.05,gild=GI)
    u,v=UVg(180,44,0,2*np.pi,0,1); u=u[:-1];v=v[:-1]; q=v*np.pi*1.25; w=np.mod(u+np.pi,2*np.pi)-np.pi; r0=.128+.012*np.cos(2*u); fat=.036+.012*np.sin(u*2+1); lay=.0075*np.sin(v*30+2.2*np.sin(u*2)+3*N0(np.stack([np.cos(u),np.sin(u),0*u],-1),1.3))+.010*N0(np.stack([np.cos(u)*2,np.sin(u)*2,v*2.5],-1),1.5,3)
    rr=r0+np.sin(q)*(fat+lay)*1.0+.035*smooth(.55,1,v)*(1+.8*np.abs(np.sin(u))); zz=1.598+np.cos(q)*(fat*.9+lay)-.060*smooth(.5,1,v)*(1+.9*np.exp(-(w/.5)**2))-.018*np.exp(-(w/.5)**2)
    P=V(0,-.026,0)+(np.cos(u)*rr*1.04)[...,None]*V(0,-1,0)+(np.sin(u)*rr)[...,None]*V(1,0,0)+zz[...,None]*V(0,0,1); plate(m,P,'cape',{'chest':.75,'neck':.25},.006,cu=True,flip=True,trim=.004,trimh=.001,seed=99,dent=.004,edges=(0,0,0,1))
    # cape clasp and collar roll over the left shoulder
    for y in (-.10,.12): rivet(m,J['shoulder.L']+V(-.06,y,.115),V(.2,-.3 if y<0 else .3,1),.013,'iron','chest')
    b,m=heroic(b,m,.085,.88,.022,.13,1.10); return b,m
def shield():
    m=Mesh(); D=.90; r0=D/2
    u,v=UVg(145,40,0,2*np.pi,.02,1); u=u[:-1]; v=v[:-1]; dome=lambda r:.115*(1-(r/r0)**2)**1.0
    r=v*r0*.965; P=np.stack([np.cos(u)*r,np.sin(u)*r,dome(r)],-1); plate(m,P,'white','shield',.010,cu=True,trim=.004,trimh=.0,seed=3,dent=.004,edges=(0,0,0,1),wear=.6)
    # iron rim with thickness
    u,v=UVg(181,16,0,2*np.pi,0,2*np.pi); P=np.stack([np.cos(u)*(r0-.022+np.cos(v)*.030),np.sin(u)*(r0-.022+np.cos(v)*.030),.002+np.sin(v)*.014],-1); nn=N0(P,30)*.0016; P[...,2]+=nn; m.add(P[:-1].reshape(-1,3),gridfaces(180,16,True)[:, ::-1],'iron','shield',np.stack([u*r0,v*.03],-1)[:-1].reshape(-1,2),np.full(180*16,.45))
    for i in range(24):
        a=2*np.pi*(i+.5)/24; rivet(m,V(np.cos(a)*(r0-.022),np.sin(a)*(r0-.022),.0155),V(0,0,1),.009,'iron','shield')
    for i in range(12):  # radial ribs
        a=2*np.pi*i/12; rr=np.linspace(.09,r0-.03,24); w=.017-.006*(rr/r0); d=V(np.cos(a),np.sin(a),0); n=V(-np.sin(a),np.cos(a),0)
        vv=np.linspace(-1,1,9); P=rr[:,None,None]*d+(w[:,None]*vv[None])[...,None]*n+((dome(rr)+.002)[:,None]+.013*np.sqrt(np.clip(1-vv**2,0,1))[None])[...,None]*V(0,0,1)
        plate(m,P,'iron','shield',.012,flip=False,trim=.003,trimh=.0,seed=i,wear=.6)
        for q in (.17,.27,.37): rivet(m,q*d+V(0,0,dome(q)+.014),V(0,0,1),.0065,'iron','shield')
    u,v=UVg(65,22,0,2*np.pi,.02,1); u=u[:-1];v=v[:-1]; r=.105*v; P=np.stack([np.cos(u)*r,np.sin(u)*r,.112+.055*np.sqrt(np.clip(1-v**2*.96,0,1))+.004],-1); plate(m,P,'iron','shield',.012,cu=True,trim=.012,trimh=.003,seed=9,rivets=.05,edges=(0,0,0,1))
    # inside: planks and arm straps
    for y in (-.13,.10): tube(m,[V(-.09,y,.06),V(-.075,y,-.03),V(0,y,-.055),V(.075,y,-.03),V(.09,y,.06)],.016,'leather','shield',flat=.4,up=V(0,1,0))
    return m
def sword():
    """grip centre at origin, blade along +Y, edge towards +X"""
    m=Mesh(); L=1.22; g=.155
    y=np.linspace(0,L,90); 
    back=-.030-.006*(y/L); edge=.050-.008*(y/L)+.010*np.exp(-((y-.95)/.18)**2); tip=smooth(L-.17,L,y); edge=edge-(edge-back-.002)*tip**1.25
    nick=np.minimum(0,N1(np.stack([y*0,y*38,y*0],-1))+.42)*.016+np.minimum(0,N0(np.stack([y*0,y*90,y*0],-1))+.5)*.006; edge=edge+nick*(1-tip)*(y>.05)
    prof=[(0.,.006),(.10,.0062),(.16,.0040),(.36,.0040),(.42,.0060),(.62,.0050),(.90,.0018),(1.0,.0002)]
    U=np.array([p[0] for p in prof]); T=np.array([p[1] for p in prof]); 
    x=back[:,None]+(edge-back)[:,None]*U[None]; th=T[None]*(1-.35*(y/L))[:,None]*np.where(tip[:,None]>0,1-.6*tip[:,None],1)
    Pf=np.stack([x,np.repeat(y[:,None],len(U),1)+g,th],-1); Pb=Pf.copy(); Pb[...,2]*=-1; P=np.concatenate([Pf,Pb[:,::-1]],1); n,k=P.shape[:2]
    idx=np.arange(n*k).reshape(n,k); F=np.concatenate([np.stack([idx[i],idx[i+1],np.roll(idx[i+1],-1),np.roll(idx[i],-1)],1) for i in range(n-1)])
    wear=np.concatenate([np.repeat(np.array([.5,.3,.0,.0,.3,.2,.7,1])[None],n,0),np.repeat(np.array([1,.7,.2,.3,0,0,.3,.5])[None],n,0)],1); cav=np.concatenate([np.repeat(np.array([0,.2,1,1,.3,0,0,0])[None],n,0),np.repeat(np.array([0,0,0,.3,1,1,.2,0])[None],n,0)],1)
    P2=P.reshape(-1,3); P2[:,2]+=0; m.add(P2,F,'blade','weapon',np.stack([P2[:,0],P2[:,1]],1),wear.ravel(),cav.ravel())
    # guard: heavy down-swept bar
    t=np.linspace(-1,1,31); pg=np.stack([t*.125,g-.012+.030*np.abs(t)**2*np.sign(1),0*t],1); tube(m,pg,.0135+.006*np.abs(t)**3,'iron','weapon',k=10,flat=1.25,wear=.7,up=V(0,0,1))
    tube(m,[V(-.034,g+.0,0),V(.054,g+.0,0)],.020,'iron','weapon',k=8,flat=.9)
    yy=np.linspace(-.165,g-.02,60); tube(m,np.stack([0*yy,yy,0*yy],1),.0165+.0022*np.abs(np.sin(yy*95))+.002*np.cos(yy*9),'wrap','weapon',k=12,flat=1.15,wear=.2,up=V(0,0,1))
    for q in (-.10,.02,.12): tube(m,[V(0,q-.006,0),V(0,q+.006,0)],.0215,'iron','weapon',k=12)
    u,v=UVg(24,12,0,2*np.pi,0,np.pi); q=.034*(1+.10*np.cos(u*6)*np.sin(v)); P=np.stack([np.cos(u)*np.sin(v)*q,-.195-np.cos(v)*.030,np.sin(u)*np.sin(v)*q*.8],-1); m.add(P.reshape(-1,3),gridfaces(24,12),'iron','weapon',wear=np.full(24*12,.6))
    return m
