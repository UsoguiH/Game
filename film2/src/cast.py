"""Builds the two fighters from openly licensed models (see CREDITS.md) on our own skeleton.
Output: data/hero.npz, data/king.npz (rest mesh, uv, weights, joints) and data/mats.blend (their materials)."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/../../film/src']
import numpy as np,bpy,pickle
from mathutils import Vector
from util import *; from skel import BONES,BI,Body
G=os.environ.get('MODELS','/tmp/fs/v3/ov/g/'); DATA2=os.path.join(HERE,'..','data')
class Part:
    def __init__(s,name,mat,P,F,U): s.name=name;s.mat=mat;s.P=np.asarray(P,float);s.F=F;s.U=U;s.W=np.zeros((len(P),len(BONES)),np.float32)
    def copy(s,**k): q=Part(s.name,s.mat,s.P.copy(),[f.copy() for f in s.F],s.U.copy()); q.W=s.W.copy(); [setattr(q,a,b) for a,b in k.items()]; return q
def weld(P,F,U,tol):
    q=np.round(P/tol).astype(np.int64); _,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); return P[ix],[inv[f] for f in F],U
HS=1.05
def glb(name,scale=1.,off=(0,0,0),tol=1e-4):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=G+name+'.glb'); bpy.context.view_layer.update(); R=[]
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type!='MESH': continue
        me=o.data; n=len(me.vertices); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); M=np.array(o.matrix_world); P=P@M[:3,:3].T+M[:3,3]; P=P*scale+np.array(off)
        li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); st=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_start',st); tot=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',tot)
        U=np.zeros(len(li)*2,np.float32); 
        if me.uv_layers: me.uv_layers[0].uv.foreach_get('vector',U)
        F=np.split(li,st[1:]); P,F,U=weld(P,F,U.reshape(-1,2),tol*scale if scale<.1 else tol); R.append(Part(o.name,me.materials[0].name if me.materials else '',P,F,U))
    return R
def comps(p):
    """connected pieces of one mesh"""
    n=len(p.P); L=np.arange(n)
    def find(a):
        while L[a]!=a: L[a]=L[L[a]]; a=L[a]
        return a
    for f in p.F:
        r=find(f[0])
        for v in f[1:]: L[find(v)]=r
    root=np.array([find(i) for i in range(n)]); fr=np.array([root[f[0]] for f in p.F]); st=np.concatenate([[0],np.cumsum([len(f) for f in p.F])]); out=[]
    for r in np.unique(fr): out.append(sub(p,np.where(fr==r)[0],st))
    return out
def sub(p,ix,st=None):
    if st is None: st=np.concatenate([[0],np.cumsum([len(f) for f in p.F])])
    F=[p.F[i] for i in ix]; U=np.concatenate([p.U[st[i]:st[i+1]] for i in ix]) if len(ix) else p.U[:0]; u,inv=np.unique(np.concatenate(F),return_inverse=True); c=np.cumsum([len(f) for f in F]); return Part(p.name,p.mat,p.P[u],np.split(inv,c[:-1]),U)
def segd(P,a,b):
    d=b-a; t=np.clip((P-a)@d/(d@d+1e-9),0,1); return np.linalg.norm(P-(a+t[:,None]*d),axis=1),t
class Body2: pass
def segs(J):
    s={'pelvis':(J['pelvis']-V(0,0,.05),J['belly']),'belly':(J['belly'],J['chest']),'chest':(J['chest'],J['neck']-V(0,0,.08)),'neck':(J['neck'],J['head']),'head':(J['head'],J['headtop'])}
    for S in 'LR':
        m=(J['elbow.'+S]+J['wrist.'+S])/2; s.update({'clav.'+S:(J['clav.'+S],J['shoulder.'+S]),'uarm.'+S:(J['shoulder.'+S],J['elbow.'+S]),'farm.'+S:(J['elbow.'+S],m),'farm2.'+S:(m,J['wrist.'+S]),'hand.'+S:(J['wrist.'+S],J['grip.'+S]),'thigh.'+S:(J['hip.'+S],J['knee.'+S]),'shin.'+S:(J['knee.'+S],J['ankle.'+S]),'foot.'+S:(J['ankle.'+S],J['ball.'+S]),'toe.'+S:(J['ball.'+S],J['ball.'+S]+(J['ball.'+S]-J['ankle.'+S])*V(.6,.6,0))})
    return s
def auto(p,J,bones,k=5.,rigid=False):
    """weights from distance to the bones it may follow; rigid = one common weight for the whole piece"""
    sg=segs(J); D=np.stack([segd(p.P,*sg[b])[0] for b in bones],1); w=1/np.maximum(D,.012)**k; 
    if rigid: w[:]=w.mean(0)
    w/=w.sum(1,keepdims=True); w[w<.06]=0; w/=w.sum(1,keepdims=True); p.W[:]=0
    for i,b in enumerate(bones): p.W[:,BI[b]]=w[:,i]
    return p
def to(p,**w):
    p.W[:]=0
    for b,x in w.items(): p.W[:,BI[b.replace('_','.')]]=x
    return p
def blend(p,a,b,t): p.W[:]=0; p.W[:,BI[a]]=1-t; p.W[:,BI[b]]+=t; return p
def newton(J,xR,xL):
    b=Body2(); J=dict(J); [J.update({f'kn{i}.'+S:J['wrist.'+S]+V(.03*(1-i),0,-.08) for i in range(3)}) for S in 'LR']; b.J=J; b.rest=Body.rest_frames(b); b.palm={S:V(0,0,1) for S in 'LR'}
    for S,x in (('R',xR),('L',xL)):
        y=J['grip.'+S]-J['elbow.'+S]; x=nrm(x); y=nrm(y-x*(y@x)); b.rest['hand.'+S]=frame(J['wrist.'+S],y,x)
    return b
def hero():
    A=glb('e2208bdc4630',.01*1.0); f=lambda *n:[p for p in A if any(q in p.name for q in n)]; c=lambda p:p.P.mean(0); J={k:np.array(v)/100. for k,v in {'pelvis':(.5,2,98),'belly':(.6,3,108),'chest':(.7,4,122),'neck':(0,5,157),'head':(-1,2,165),'headtop':(-1,0,183),'clav.L':(4,4,151),'clav.R':(-3,8,151),'shoulder.L':(20,2,147),'shoulder.R':(-18.5,12.5,147),'elbow.L':(31,1.5,122),'elbow.R':(-24.5,18.5,122),
      'wrist.L':(33,-4,98),'wrist.R':(-29,15.5,98),'hip.L':(9,-1,93),'hip.R':(-9,5,93),'knee.L':(13,-7,54),'knee.R':(-12,10,54),'ankle.L':(14,-5,9),'ankle.R':(-11.5,12.5,9),'ball.L':(18.5,-18,3),'ball.R':(-19.5,4.,3)}.items()}
    sw=f('Merged_Sword'); B=[p for p in sw if '62261' in p.name][0]; m=B.P.mean(0); _,_,vt=np.linalg.svd(B.P-m,full_matrices=False); d=vt[0]; pom=c([p for p in sw if '26170' in p.name][0]); d=d*np.sign((m-pom)@d); e=vt[1]
    gl=[p for p in f('Gloves_Gloves') if c(p)[0]<0][0]; gp=[p for p in f('Glove_MainPlate') if c(p)[0]<0]; fz=gl.P[gl.P[:,2]<.915].mean(0); grip=pom+d*((fz-pom)@d); J['grip.R']=grip
    # weapon in its own frame: origin at the grip, +Y towards the tip, X along the edge
    Mw=frame(grip,d,e); Wi=np.linalg.inv(Mw); W=[p.copy(P=p.P@Wi[:3,:3].T+Wi[:3,3],name='weapon') for p in sw]
    b0=newton({**J,'grip.L':J['wrist.L']+V(0,-.02,-.09)},d,V(0,-1,0)); HR=b0.rest['hand.R']; g=np.linalg.inv(HR)@np.append(grip,1); J['grip.L']=(b0.rest['hand.L']@np.array([g[0],g[1],-g[2],1]))[:3]; b=newton(J,d,V(0,-1,0))
    fist=[p.copy(P=(np.c_[p.P,np.ones(len(p.P))]@np.linalg.inv(HR).T)[:,:3]) for p in [gl]+gp]
    out=[]
    for p in f('Crown'):      # taller, sharper spikes
        z=p.P[:,2]; q=p.P; cx=q[:,:2].mean(0); up=np.maximum(z-1.772,0); q[:,2]+=up*2.1; q[:,:2]+=nrm(q[:,:2]-cx)*(up*.55)[:,None]
    for p in f('Crown','Head_Mask'): out.append(to(p,head=1))
    for p in f('Padded_Cover','NeckStrap'): out.append(auto(p,J,['head','neck','chest'],4))
    for p in f('Hood_Hood'): t=smooth(1.63,1.50,p.P[:,2]); w=p.W; w[:,BI['head']]=1-t; w[:,BI['chest']]=t*.75; w[:,BI['neck']]=t*.25; out.append(p)
    for p in f('Chest_','UnderShoulder'): out.append(to(p,chest=1))
    for p in f('Padded_Shirt'): out.append(auto(p,J,['pelvis','belly','chest','neck']+[q+S for S in('.L','.R') for q in('clav','uarm','farm','farm2')],6))
    for p in f('Padded_Pants'): out.append(auto(p,J,['pelvis','belly','thigh.L','thigh.R','shin.L','shin.R'],5))
    for p in f('Shoulder_','ArmStrap','Bracer'):
        S='L' if c(p)[0]>0 else 'R'; z=c(p)[2]
        if 'Rings_low4:Group50309' in p.name or 'Straps_low3:Group57527' in p.name:      # one mesh, two arms
            for q in comps(p): S='L' if c(q)[0]>0 else 'R'; out.append(to(q,**{'cop.'+S:1}))
            continue
        if p.P[:,0].min()<-.15 and p.P[:,0].max()>.15: to(p,chest=1); out.append(p) if p not in out else None; continue   # the collar over both shoulders
        if 'Shoulder_Right' in p.name or 'Shoulder_Left' in p.name: to(p,**{'pauld.'+S:1})
        elif 'Elbow' in p.name: to(p,**{'cop.'+S:1})
        elif 'Bracer' in p.name: to(p,**{'farm2.'+S:1})
        elif 'Plate_01' in p.name: to(p,**{'pauld.'+S:.65,'uarm.'+S:.35})
        elif 'Plate_02' in p.name: to(p,**{'pauld.'+S:.35,'uarm.'+S:.65})
        else: to(p,**{'pauld.'+S:.12,'uarm.'+S:.88})
        out.append(p)
    out+=hands(fist,b)
    for p in f('Belt_SideRing'): out.append(to(p,pelvis=1))
    for p in f('Boot_Toe'):
        S='L' if c(p)[0]>0 else 'R'; k=p.name.split('Group')[1][:5]
        if k=='61824': to(p,**{'toe.'+S:1})
        elif k in('47025',): to(p,**{'foot.'+S:1})
        elif k in('16499',): to(p,**{'foot.'+S:.8,'toe.'+S:.2})
        elif k=='1941_': to(p,**{'foot.'+S:.5,'toe.'+S:.5})
        elif k=='13725': to(p,**{'foot.'+S:.2,'toe.'+S:.8})
        elif k in('41992','16572') : 
            if k=='41992': to(p,**{'shin.'+S:1})
            else: auto(p,J,['shin.'+S],3)
        else:   # greave with its knee point and heel
            t=smooth(.13,.05,p.P[:,2]); p.W[:]=0; k2=smooth(.50,.57,p.P[:,2])*.6; p.W[:,BI['foot.'+S]]=t; p.W[:,BI['shin.'+S]]=(1-t)*(1-k2); p.W[:,BI['knee.'+S]]=(1-t)*k2
        out.append(p)
    dress=f('Dress_Dress')[0]; return b,out,W,dress,fist
def hands(fist,b,scale=1.,who='LR'):
    """the closed fist of the sword hand, placed in every hand (mirrored on the left)"""
    out=[]
    for S in who:
        H=b.rest['hand.'+S]; s=V(1,1,1 if S=='R' else -1)
        for i,p in enumerate(fist):
            q=p.copy(P=(p.P*s*scale)@H[:3,:3].T+H[:3,3],name='fist.'+S)
            if S=='L': q.F=[f[::-1] for f in q.F]; st=np.concatenate([[0],np.cumsum([len(f) for f in q.F])]); q.U=np.concatenate([q.U[st[j]:st[j+1]][::-1] for j in range(len(q.F))])
            y=p.P[:,1]*scale; t=smooth(.028,-.012,y) if i==0 else 0*y; blend(q,'hand.'+S,'farm2.'+S,t); out.append(q)
    return out
def king(fist):
    s=.80; oz=.965; oy=.012; K=glb('cd19678c5bb0',s,(0,oy,oz)); N=glb('6234171380f1',1.,(0,0,1.)); c=lambda p:p.P.mean(0); q=lambda x,y,z:V(x*s,y*s+oy,z*s+oz)
    J={'pelvis':V(0,.0,1.0),'belly':V(0,.01,1.12),'chest':V(0,.02,1.30),'neck':V(0,.045,1.70),'head':V(0,.04,1.79),'headtop':V(0,.03,2.07)}
    for S,g in (('L',1),('R',-1)):
        J['clav.'+S]=V(g*.05,.04,1.60); J['shoulder.'+S]=q(g*.36,.06,.80); J['elbow.'+S]=q(g*.675,.045,.60); J['wrist.'+S]=q(g*.985,-.055,.375); J['hip.'+S]=V(g*.10,0,.95); J['knee.'+S]=V(g*.135,-.01,.53); J['ankle.'+S]=V(g*.185,.07,.11); J['ball.'+S]=V(g*.207,-.07,.035)
    F=1.10; gl=np.linalg.inv; HRg=fist[1]; J['grip.R']=J['wrist.R']; J['grip.L']=J['wrist.L']
    for S in 'LR': d=nrm(J['wrist.'+S]-J['elbow.'+S]); J['grip.'+S]=J['wrist.'+S]+d*.08
    b=newton(J,V(0,-1,0),V(0,-1,0)); 
    for S,g in (('L',-1),('R',1)): o=HRg*V(1,1,g)*F; J['grip.'+S]=(b.rest['hand.'+S]@np.append(o,1))[:3]
    b.J.update(J); out=[]; A,C1,C2,C3=K
    for p in comps(A):   # overlapping lames ride rigidly along the arm
        S='L' if c(p)[0]>0 else 'R'; a,e,w=J['shoulder.'+S],J['elbow.'+S],J['wrist.'+S]; x=(c(p)-a)@nrm(e-a)/np.linalg.norm(e-a)
        if x<.88: t=smooth(-.05,.45,x); to(p,**{'pauld.'+S:1-t,'uarm.'+S:t})
        elif x<1.13: to(p,**{'cop.'+S:1})
        else: y=(c(p)-e)@nrm(w-e)/np.linalg.norm(w-e); t=smooth(.2,.8,y); to(p,**{'farm.'+S:1-t,'farm2.'+S:t})
        out.append(p)
    for M in (C1,C2,C3):
        for p in comps(M):
            x=c(p); w=np.ptp(p.P[:,0])
            if M is C1 and abs(x[0])>.16 and x[2]>1.60: S='L' if x[0]>0 else 'R'; to(p,**{'pauld.'+S:.55,'chest':.45})
            elif M is C2: t=smooth(1.33,1.06,x[2]); to(p,chest=1-t,pelvis=t) if len(p.P)<3000 else blendz(p,1.36,1.06)
            else: to(p,chest=1)
            out.append(p)
    mt=[p for p in N if p.mat.startswith('Metal')]
    for p in mt:
        for r in comps(p):
            x=c(r); lo,hi=r.P[:,2].min(),r.P[:,2].max(); S='L' if x[0]>0 else 'R'
            if x[2]>1.68 and abs(x[0])<.13 and lo>1.60: r.P[:,2]+=.055; out.append(to(r,head=1)); continue
            if x[2]>1.06 or abs(x[0])>.27 or hi>1.13: continue
            if lo>.70 : t=smooth(1.04,.80,x[2]); to(r,**{'tass.'+S:.55+.40*t,'pelvis':.45-.40*t})
            elif x[2]>.60: to(r,**{'knee.'+S:.45,'thigh.'+S:.55}) if lo<.56 else to(r,**{'thigh.'+S:1})
            elif x[2]>.47: to(r,**{'knee.'+S:1})
            elif lo>.13 or x[2]>.17: to(r,**{'shin.'+S:1})
            else: t=smooth(-.02,-.09,r.P[:,1]); blend(r,'foot.'+S,'toe.'+S,t)
            out.append(r)
    for p in N:
        if p.mat in('ChainMail','Leather'):
            fc=np.array([p.P[f].mean(0) for f in p.F]); leg=np.where((fc[:,2]<1.16)&(np.abs(fc[:,0])<.285))[0]; r=sub(p,leg); out.append(auto(r,J,['pelvis','thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R'],6))
            nk=np.where((fc[:,2]>1.50)&(np.abs(fc[:,0])<.13))[0]
            if len(nk): r=sub(p,nk); r.P[:,2]+=.06; out.append(auto(r,J,['neck','head','chest'],4))
    out+=hands(fist[0],b,F); return b,out
def blendz(p,z0,z1): t=smooth(z0,z1,p.P[:,2]); p.W[:]=0; p.W[:,BI['chest']]=1-t; p.W[:,BI['pelvis']]=t; return p
def pack(name,b,parts,extra):
    mats=sorted(set(p.mat for p in parts)); P=np.concatenate([p.P for p in parts]); W=np.concatenate([p.W for p in parts]); o=0; li=[];ft=[];mi=[]
    for p in parts: li+= [f+o for f in p.F]; mi+=[mats.index(p.mat)]*len(p.F); o+=len(p.P)
    WI=np.argsort(-W,1)[:,:4]; WW=np.take_along_axis(W,WI,1); assert (WW.sum(1)>.7).all(),(name,[p.name for p in parts if (p.W.sum(1)<.98).any()]); WW/=WW.sum(1,keepdims=True)
    np.savez(f'{DATA2}/{name}.npz',P=P.astype(np.float32),loops=np.concatenate(li),count=np.array([len(f) for f in li]),U=np.concatenate([p.U for p in parts]),M=np.array(mi),mats=np.array(mats),WI=WI,WW=WW.astype(np.float32),names=np.array([p.name for p in parts]),pn=np.array([len(p.P) for p in parts]))
    pickle.dump(dict(J=b.J,rest=b.rest,palm=b.palm,**extra),open(f'{DATA2}/{name}.pkl','wb')); print(name,len(P),'verts',len(mi),'faces',mats)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); b,parts,W,dress,fist=hero(); g=(np.linalg.inv(b.rest['hand.R'])@np.append(b.J['grip.R'],1))[:3]
    pack('hero',b,parts,dict(dress=(dress.P,dress.F,dress.U,dress.mat))); w0=Body2(); w0.J={};w0.rest={};w0.palm={}
    for p in W: to(p,weapon=1)
    pack('gsword',w0,W,{}); kb,kp=king((fist,g)); pack('king',kb,kp,{})
    sh=glb('ef735474305b',.01,tol=1e-3); 
    P=np.concatenate([p.P for p in sh]); print('shield',P.min(0),P.max(0)); pickle.dump([(p.mat,p.P,p.F,p.U) for p in sh],open(DATA2+'/shield_raw.pkl','wb'))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in bpy.data.materials: m.use_fake_user=True
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=DATA2+'/mats.blend'); print([m.name for m in bpy.data.materials])
