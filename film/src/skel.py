"""MakeHuman CC0 body -> metres, Z up, facing -Y, reduced rig, gripping hands."""
import json,numpy as np,os
from util import *
RM={'pelvis':['root','pelvis.L','pelvis.R','spine05'],'belly':['spine04','spine03'],'chest':['spine02','spine01','breast.L','breast.R'],
    'neck':['neck01','neck02'],'head':['neck03','head']}
for s in 'LR':
    RM.update({f'clav.{s}':[f'clavicle.{s}',f'shoulder01.{s}'],f'uarm.{s}':[f'upperarm01.{s}',f'upperarm02.{s}'],f'farm.{s}':[f'lowerarm01.{s}'],f'farm2.{s}':[f'lowerarm02.{s}'],
      f'hand.{s}':[f'wrist.{s}'],f'thigh.{s}':[f'upperleg01.{s}',f'upperleg02.{s}'],f'shin.{s}':[f'lowerleg01.{s}',f'lowerleg02.{s}'],f'foot.{s}':[f'foot.{s}'],f'toe.{s}':[]})
EXTRA=['pauld.L','pauld.R','cop.L','cop.R','knee.L','knee.R','tass.L','tass.R','cuff.L','cuff.R']   # half-way helper bones for rigid plates
BONES=list(RM)+EXTRA+['weapon','shield','world']
BI={b:i for i,b in enumerate(BONES)}
def load_obj():
    v=[];f=[];g=[];cur='';uv=[];fuv=[]
    for l in open(DATA+'/base.obj'):
        if l[:2]=='v ': v.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ': uv.append([float(x) for x in l.split()[1:3]])
        elif l[0] in 'go' and l[1]==' ': cur=l.split()[1]
        elif l[:2]=='f ':
            p=[x.split('/') for x in l.split()[1:]]; f.append([int(x[0])-1 for x in p]); g.append(cur)
    return np.array(v),f,np.array(g)
def target(n):
    d=[l.split() for l in open(f'{DATA}/{n}.target') if l.strip() and l[0]!='#']
    return np.array([int(x[0]) for x in d]),np.array([[float(y) for y in x[1:4]] for x in d])
class Body:
    def __init__(s,targets,height,widen=1.0,curl=1.0,finger_r=1.0):
        v,f,g=load_obj()
        for n,w in targets:
            i,d=target(n); v[i]+=d*w
        sk=json.load(open(DATA+'/default.mhskel')); W=json.load(open(DATA+'/default_weights.mhw'))['weights']
        v=np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1
        bodyv=np.unique([i for a,b in zip(f,g) if b=='body' for i in a]); v[:,2]-=v[bodyv,2].min()
        k=height/v[bodyv,2].max(); v*=k; v[:,0]*=widen
        J={n:v[ix].mean(0) for n,ix in sk['joints'].items()}
        hd=lambda b:J[sk['bones'][b]['head']]; tl=lambda b:J[sk['bones'][b]['tail']]
        # remaining bones (face, fingers, toes) go to nearest reduced ancestor
        own={}
        for r,bs in RM.items():
            for b in bs: own[b]=r
        def red(b):
            o=b
            while b not in own: b=sk['bones'][b]['parent']
            if o.startswith('toe'): return 'toe.'+o[-1]
            return own[b]
        n=len(v); Wt=np.zeros((n,len(BONES)),np.float32); Wf={}
        for b,ws in W.items():
            ws=np.array(ws); 
            if len(ws)==0: continue
            Wt[ws[:,0].astype(int),BI[red(b)]]+=ws[:,1]
            Wf[b]=(ws[:,0].astype(int),ws[:,1])
        Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-6)
        s.J=j={}
        j['pelvis']=hd('root'); j['belly']=hd('spine04'); j['chest']=hd('spine02'); j['neck']=hd('neck01'); j['head']=hd('neck03'); j['headtop']=tl('head')
        for S in 'LR':
            j['clav.'+S]=hd('clavicle.'+S); j['shoulder.'+S]=hd('upperarm01.'+S); j['elbow.'+S]=hd('lowerarm01.'+S); j['wrist.'+S]=hd('wrist.'+S)
            j['hip.'+S]=hd('upperleg01.'+S); j['knee.'+S]=hd('lowerleg01.'+S); j['ankle.'+S]=hd('foot.'+S); j['ball.'+S]=hd('toe2-1.'+S)
            for i,q in enumerate(['finger2-1','finger3-1','finger5-1']): j[f'kn{i}.'+S]=hd(q+'.'+S)
            # ----- fingers curled to a grip, baked into the rest shape
            w=j['wrist.'+S]; hy=nrm(j['kn1.'+S]-w); hx=j['kn0.'+S]-j['kn2.'+S]; hx=nrm(hx-hy*hx.dot(hy)); hz=np.cross(hx,hy)
            tip=tl('finger3-3.'+S); palm=hz if (hz@(hd('finger1-3.'+S)-w))>0 else -hz
            s.__dict__.setdefault('palm',{})[S]=palm
            cum=v.copy(); 
            for fi in range(1,6):
                chain=[f'finger{fi}-{q}.{S}' for q in (1,2,3)]
                Ms=[];M=np.eye(4)
                for ci,b in enumerate(chain):
                    p=hd(b); 
                    if fi==1:
                        ax=nrm(np.cross(nrm(tl(b)-p),palm)); ang=[8,38,42][ci]*curl
                        if ci==0: 
                            R=rot(hy,(-1 if S=='L' else 1)*34)@rot(ax,ang)
                        else: R=rot(ax,ang)
                    else:
                        ax=nrm(np.cross(hy,palm)); ang=([58,82,52][ci]+(fi-3)*3)*curl; R=rot(ax,ang)
                    T=np.eye(4); T[:3,:3]=R; T[:3,3]=p-R@p; M=M@T; Ms.append(M.copy())
                d=np.zeros((n,3)); 
                for M,b in zip(Ms,chain):
                    if b not in Wf: continue
                    ix,ww=Wf[b]; d[ix]+=ww[:,None]*((v[ix]@M[:3,:3].T+M[:3,3])-v[ix])
                cum+=d
            v=cum
            hw=np.linalg.norm(j['kn1.'+S]-w)
            j['grip.'+S]=w+hy*hw*1.02+palm*hw*.36
        s.v=v; s.f=f; s.g=g; s.W=Wt; s.bodyv=bodyv; s.h=height
        s.rest=s.rest_frames()
    def tail(s,b): pass
    def rest_frames(s):
        j=s.J; R={}
        up=V(0,0,1); X=V(1,0,0)
        R['pelvis']=frame(j['pelvis'],up,X); R['belly']=frame(j['belly'],up,X); R['chest']=frame(j['chest'],up,X)
        R['neck']=frame(j['neck'],up,X); R['head']=frame(j['head'],up,X)
        for S in 'LR':
            R['clav.'+S]=frame(j['clav.'+S],j['shoulder.'+S]-j['clav.'+S],V(0,1,0))
            for a,b,c,n1,n2 in [('shoulder.','elbow.','wrist.','uarm.','farm.'),('hip.','knee.','ankle.','thigh.','shin.')]:
                A,B,C=j[a+S],j[b+S],j[c+S]; d=nrm(C-A); p=(B-A)-d*((B-A)@d)
                if np.linalg.norm(p)<.004: p=V(0,1 if a[0]=='s' else -1,0)*.01
                # blend the measured bend with the anatomical one so the hinge is clean
                p=nrm(p)+ (V(0,1.5,0) if a[0]=='s' else V(0,-3,0)); p=nrm(p-d*(p@d)); n=np.cross(p,d)
                R[n1+S]=frame(A,B-A,n); R[n2+S]=frame(B,C-B,n)
            R['farm2.'+S]=R['farm.'+S].copy(); 
            w=j['wrist.'+S]; R['hand.'+S]=frame(w,j['kn1.'+S]-w,(j['kn0.'+S]-j['kn2.'+S]))
            a=j['ankle.'+S]; b=j['ball.'+S]; R['foot.'+S]=frame(a,V(b[0]-a[0],b[1]-a[1],0),V(0,0,1)); R['toe.'+S]=frame(b,V(b[0]-a[0],b[1]-a[1],0),V(0,0,1))
            R['pauld.'+S]=R['uarm.'+S].copy(); R['cop.'+S]=frame(j['elbow.'+S],R['uarm.'+S][:3,1]+R['farm.'+S][:3,1],R['uarm.'+S][:3,0])
            R['knee.'+S]=frame(j['knee.'+S],R['thigh.'+S][:3,1]+R['shin.'+S][:3,1],R['thigh.'+S][:3,0])
            R['tass.'+S]=R['thigh.'+S].copy(); R['cuff.'+S]=R['farm2.'+S].copy()
        R['weapon']=np.eye(4); R['shield']=np.eye(4); R['world']=np.eye(4)
        return R
WARDEN=dict(targets=[('caucasian-male-young',1.0),('universal-male-young-maxmuscle-averageweight',.8)],height=1.90,widen=1.06)
REED=dict(targets=[('caucasian-female-young',.5),('asian-female-young',.5),('universal-female-young-averagemuscle-minweight',.45),('universal-female-young-maxmuscle-minweight',.35)],height=1.72)
def heroic(b,m,leg,head,shoulder,waist,zw):
    """tall, small-headed proportions: one smooth warp applied to body, plates and joints alike"""
    J=b.J; zh=J['hip.L'][2]; nk=J['neck'].copy(); sx=J['shoulder.L'][0]; c=(zh-.10)*leg
    def f(P):
        P=np.array(P,float); one=P.ndim==1; P=np.atleast_2d(P); x,y,z=P.T.copy(); k=smooth(nk[2]+.0,nk[2]+.07,z)*(np.abs(x)<.2)
        q=1-(1-head)*k; x2=x*q; y2=nk[1]+(y-nk[1])*q; z2=np.where(k>0,nk[2]+(z-nk[2])*q,z)
        x2=x2*(1-waist*np.exp(-((z-zw)/.105)**2)*smooth(.33,.22,np.abs(x))); y2=y2*(1-waist*.45*np.exp(-((z-zw)/.105)**2)*smooth(.33,.22,np.abs(x)))
        x2=x2+np.sign(x)*shoulder*smooth(sx*.35,sx*.95,np.abs(x))*smooth(zh+.0,zh+.10,z+.25*(np.abs(x)>.34))
        z2=z2+np.where(z<.10,0,np.where(z<zh,(z-.10)*leg,c)); r=np.stack([x2,y2,z2],1); return r[0] if one else r
    for i in range(len(m.P)): m.P[i]=f(m.P[i])
    b.v=f(b.v); b.J={k:f(v) for k,v in J.items()}; b.rest=b.rest_frames(); 
    if hasattr(b,'eyec'): b.eyec=f(b.eyec)
    return b,m
if __name__=='__main__':
    for n,c in (('W',WARDEN),('R',REED)):
        b=Body(**c); print(n,len(b.bodyv)); 
        for k,q in b.J.items():
            if not k.endswith('.R'): print(' ',k,np.round(q,3))

