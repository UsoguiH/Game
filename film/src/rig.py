"""Pose solver. A pose is a dict of scalars; output is a 4x4 per bone. Yaw 0 faces -Y; az/el give weapon direction the same way."""
import numpy as np
from util import *
from skel import *
def Rz(d): return rot(V(0,0,1),d)
def adir(az,el):
    a,e=np.radians(az),np.radians(el); return V(np.cos(e)*np.sin(a),-np.cos(e)*np.cos(a),np.sin(e))
def wmat(p,az,el,roll):
    a,e=np.radians(az),np.radians(el); d=adir(az,el); e0=V(np.sin(e)*np.sin(a),-np.sin(e)*np.cos(a),-np.cos(e)); r=np.radians(roll); ed=np.cos(r)*e0+np.sin(r)*np.cross(d,e0)
    M=np.eye(4); M[:3,0]=ed; M[:3,1]=d; M[:3,2]=np.cross(ed,d); M[:3,3]=p; return M
def smat(p,az,el,roll):
    n=adir(az,el); up=V(0,0,1)-n*n[2]; up=nrm(up) if np.linalg.norm(up)>1e-3 else nrm(V(np.sin(np.radians(az)),-np.cos(np.radians(az)),0)); x=np.cross(up,n); r=np.radians(roll); u2=np.cos(r)*up+np.sin(r)*x
    M=np.eye(4); M[:3,1]=u2; M[:3,2]=n; M[:3,0]=np.cross(u2,n); M[:3,3]=p; return M
def ik(A,T,l1,l2,pole):
    d=T-A; D=np.linalg.norm(d); over=max(0,D-(l1+l2)*.9985); D2=np.clip(D,abs(l1-l2)*1.05+.02,(l1+l2)*.9985); d=nrm(d); T=A+d*D2; a=(l1*l1-l2*l2+D2*D2)/(2*D2); h=np.sqrt(max(l1*l1-a*a,1e-8)); p=pole-d*(pole@d); p=nrm(p); E=A+d*a+p*h
    return E,T,np.cross(p,d),over
class Rig:
    def __init__(s,body,kind):
        s.b=body; s.k=kind; J=body.J; s.R=body.rest; s.J=J; s.Ri={k:np.linalg.inv(v) for k,v in s.R.items()}
        L=np.linalg.norm; s.l=dict(ua=L(J['elbow.L']-J['shoulder.L']),fa=L(J['wrist.L']-J['elbow.L']),th=L(J['knee.L']-J['hip.L']),sh=L(J['ankle.L']-J['knee.L']))
        s.g={S:s.Ri['hand.'+S][:3,:3]@(J['grip.'+S]-J['wrist.'+S]) for S in 'LR'}
        s.palmz={S:np.sign((s.R['hand.'+S][:3,2])@body.palm[S]) for S in 'LR'}
        s.foot={S:(J['ankle.'+S]-V(J['ball.'+S][0],J['ball.'+S][1],0),J['ball.'+S][2]) for S in 'LR'}
        s.footyaw={S:np.degrees(np.arctan2((J['ball.'+S]-J['ankle.'+S])[0],-(J['ball.'+S]-J['ankle.'+S])[1])) for S in 'LR'}
    def hand(s,S,shoulder,grip,axis,pole,wristbias=None):
        g=s.g[S]; a=nrm(axis); E=(shoulder+grip)/2+pole*.2; hy=nrm(grip-E)
        for it in range(6):
            f=hy-a*(hy@a); f=nrm(f) if np.linalg.norm(f)>.05 else nrm(np.cross(a,pole))
            H=np.eye(4); H[:3,0]=a; H[:3,1]=f; H[:3,2]=np.cross(a,f)
            W=grip-H[:3,:3]@g; E,T,n,ov=ik(shoulder,W,s.l['ua'],s.l['fa'],pole); hy=nrm(nrm(W-E)*.8+hy*.2)
        H[:3,3]=T; return E,T,n,H,ov
    def solve(s,q,dp=np.zeros(3)):
        J,R=s.J,s.R; M={}; G=q.get; o=lambda a,b:J[a]-J[b]
        base=180. if s.k=='reed' else 0.
        yaw=G('yaw',0.)+base; P=V(q['px'],q['py'],q['pz'])+dp
        Rp=Rz(yaw)@rot(V(1,0,0),G('pitch',0.))@rot(V(0,1,0),G('roll',0.))
        Rc=Rz(yaw+G('cyaw',0.))@rot(V(1,0,0),G('pitch',0.)+G('cpitch',0.))@rot(V(0,1,0),G('roll',0.)+G('croll',0.))
        Rb=slerpM(Rp,Rc,.45)
        hy=np.clip((base+G('hy',0.)-(yaw+G('cyaw',0.))+180)%360-180,-72,72) if not G('hfree') else G('hy',0.)
        Rh=Rz(yaw+G('cyaw',0.)+hy)@rot(V(1,0,0),G('hp',0.))@rot(V(0,1,0),G('hr',0.)); Rn=slerpM(Rc,Rh,.45)
        def put(b,Ro,p): X=np.eye(4); X[:3,:3]=Ro@R[b][:3,:3]; X[:3,3]=p; M[b]=X
        put('pelvis',Rp,P); pb=P+Rp@o('belly','pelvis'); put('belly',Rb,pb); pc=pb+Rb@o('chest','belly'); put('chest',Rc,pc)
        pn=pc+Rc@o('neck','chest'); put('neck',Rn,pn); put('head',Rh,pn+Rn@o('head','neck'))
        ov={}
        # weapon
        W=q['Wm'] if 'Wm' in q else wmat(V(q['wx'],q['wy'],q['wz']),q['waz'],q['wel'],G('wroll',0.)); M['weapon']=W; wd=W[:3,1]
        tg={}
        if s.k=='reed': 
            tg['R']=(W[:3,3]+wd*G('gR',-.26),wd*G('tR',1.)); tg['L']=(W[:3,3]+wd*G('gL',.26),-wd*G('tL',1.)); M['shield']=np.eye(4)
        else:
            tg['R']=(W[:3,3],wd); Sh=q['Sm'] if 'Sm' in q else smat(V(q['sx'],q['sy'],q['sz']),q['saz'],G('sel',0.),G('sroll',0.)); M['shield']=Sh; tg['L']=(Sh[:3,3]-Sh[:3,2]*.052-Sh[:3,0]*.0+Sh[:3,1]*.0,Sh[:3,1])
        s.tg=tg
        for S_,k_ in (('R','frR'),('L','frL')):   # a hand that has let go of the shaft
            if G(k_,0.)>0: a_,b_=tg[S_]; tg[S_]=(a_*(1-q[k_])+V(*q['h'+S_])*q[k_],b_)
        for S,sg in (('L',1),('R',-1)):
            sh0=pc+Rc@o('clav.'+S,'chest'); d0=Rc@o('shoulder.'+S,'clav.'+S); grip,ax=tg[S]
            t=nrm(grip-(sh0+d0)); up=Rc[:,2]; rise=np.clip(t@up+.15,0,1.1)*24; fw=np.clip(t@(-Rc[:,1]),-1,1)*13-2; Rk=rot(up,-sg*fw)@rot(-Rc[:,1],-sg*rise)
            Rcl=Rk@Rc; M['clav.'+S]=np.eye(4); M['clav.'+S][:3,:3]=Rcl@R['clav.'+S][:3,:3]; M['clav.'+S][:3,3]=sh0; A=sh0+Rk@d0
            e=np.radians(G('e'+S,20.)); pole=Rc@V(sg*np.cos(e)*.9,.55,-np.sin(e)-.35); pole=nrm(pole)
            E,T,n,H,o_=s.hand(S,A,grip,ax,pole); ov['h'+S]=o_*nrm(grip-A)
            M['uarm.'+S]=frame(A,E-A,n); Fm=frame(E,T-E,n); M['farm.'+S]=Fm; M['hand.'+S]=H
            # twist of the forearm follows the hand
            h0=R['farm.'+S][:3,:3].T@R['hand.'+S][:3,:3]; X0=h0[:,0]; X1=Fm[:3,:3].T@H[:3,0]; ang=np.degrees(np.arctan2(X1[0],X1[2])-np.arctan2(X0[0],X0[2])); ang=(ang+180)%360-180
            s.tw=ang; F2=Fm.copy(); F2[:3,:3]=Fm[:3,:3]@rot(V(0,1,0),ang*.55); M['farm2.'+S]=F2; C=F2.copy(); C[:3,:3]=Fm[:3,:3]@rot(V(0,1,0),ang*.8); M['cuff.'+S]=C
            c=frame(E,M['uarm.'+S][:3,1]+Fm[:3,1],n) if (M['uarm.'+S][:3,1]@Fm[:3,1])>-.97 else M['uarm.'+S].copy(); c[:3,3]=E; M['cop.'+S]=c
            # pauldron: half of the arm's rotation away from rest-with-chest
            U0=Rcl@R['uarm.'+S][:3,:3]; X=np.eye(4); X[:3,:3]=slerpM(U0,M['uarm.'+S][:3,:3],.42); X[:3,3]=A; M['pauld.'+S]=X
        for S,sg in (('L',1),('R',-1)):
            H=P+Rp@o('hip.'+S,'pelvis'); fy=q['f%sa'%S]+base; lift=G('f%sh'%S,0.); bz=G('f%sz'%S,0.); B=V(q['f%sx'%S],q['f%sy'%S],bz)
            Rf=Rz(fy-s.footyaw[S]*1.0); off,ballz=s.foot[S]; piv=B+V(0,0,ballz*0); Rl=Rf@rot(V(1,0,0),lift) if False else rot(Rz(fy)@V(1,0,0),lift)@Rf
            An=piv+Rl@off; kp=nrm(Rz(fy)@V(0,-1,0)*.65+Rp@V(sg*.30,-1,0)*.6+Rz(yaw)@V(sg*G('kn',.12),0,0)); K,T,n,o_=ik(H,An,s.l['th'],s.l['sh'],kp); ov['f'+S]=o_*nrm(An-H)
            M['thigh.'+S]=frame(H,K-H,n); M['shin.'+S]=frame(K,T-K,n); X=np.eye(4); X[:3,:3]=Rl@R['foot.'+S][:3,:3]; X[:3,3]=An; M['foot.'+S]=X
            X=np.eye(4); X[:3,:3]=(rot(Rz(fy)@V(1,0,0),min(lift,0)+max(lift,0)*.12)@Rf)@R['toe.'+S][:3,:3]; X[:3,3]=B+V(0,0,ballz); M['toe.'+S]=X
            c=frame(K,M['thigh.'+S][:3,1]+M['shin.'+S][:3,1],n) if (M['thigh.'+S][:3,1]@M['shin.'+S][:3,1])>-.97 else M['thigh.'+S].copy(); c[:3,3]=K; M['knee.'+S]=c
            U0=Rp@R['thigh.'+S][:3,:3]; X=np.eye(4); X[:3,:3]=slerpM(U0,M['thigh.'+S][:3,:3],.80); X[:3,3]=H; M['tass.'+S]=X
        M['world']=np.eye(4)
        s.ov=ov; return M
    def skinmats(s,M): 
        return np.stack([M[b]@s.Ri[b] for b in BONES]).astype(np.float32)
def skin(mesh,S):
    P=np.c_[mesh['P'],np.ones(len(mesh['P']),np.float32)]; out=np.zeros((len(P),3),np.float32); WI,WW=mesh['WI'],mesh['WW']
    r=WW[:,0]>.999; Q=S[WI[:,0]][:,:3]; 
    out[r]=np.einsum('nij,nj->ni',Q[r],P[r]); k=~r
    A=np.einsum('nk,nkij->nij',WW[k],S[WI[k]][:,:,:3]); out[k]=np.einsum('nij,nj->ni',A,P[k]); return out
