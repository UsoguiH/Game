import json,numpy as np,struct
g=json.load(open('src/ual/glTF/AnimationLibrary_Godot_Standard.gltf')); B=open('src/ual/glTF/'+g['buffers'][0]['uri'],'rb').read()
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(B,'<f4',a['count']*n,o).reshape(a['count'],n)
N=g['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; name=[n['name'] for n in N]; ID={n:i for i,n in enumerate(name)}
def qm(q):
    x,y,z,w=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def mq(m):
    from scipy.spatial.transform import Rotation as R; return R.from_matrix(m).as_quat()
def chain(i): 
    c=[i]
    while c[-1] in par: c.append(par[c[-1]])
    return c[::-1]
order=sorted(range(len(N)),key=lambda i:len(chain(i)))
sk=g['skins'][0]; ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); bind={j:np.linalg.inv(m) for j,m in zip(sk['joints'],ibm)}
SRC={'hips':'DEF-hips','spine1':'DEF-spine.001','spine2':'DEF-spine.002','spine3':'DEF-spine.003','neck':'DEF-neck','head':'DEF-head'}
for s in('.L','.R'): SRC.update({'shoulder'+s:'DEF-shoulder'+s,'uparm'+s:'DEF-upper_arm'+s,'foarm'+s:'DEF-forearm'+s,'hand'+s:'DEF-hand'+s,'thigh'+s:'DEF-thigh'+s,'shin'+s:'DEF-shin'+s,'foot'+s:'DEF-foot'+s,'toe'+s:'DEF-toe'+s})
print({k:bind[ID[v]][:3,3].round(2).tolist() for k,v in SRC.items() if '.R' not in k})
CH={'hips':'spine1','spine1':'spine2','spine2':'spine3','spine3':'neck','neck':'head'}
for s in('.L','.R'): CH.update({'shoulder'+s:'uparm'+s,'uparm'+s:'foarm'+s,'foarm'+s:'hand'+s,'thigh'+s:'shin'+s,'shin'+s:'foot'+s,'foot'+s:'toe'+s})
def al(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
CL={'Idle_Loop':'idle','Sword_Idle':'guard','Walk_Loop':'walk','Jog_Fwd_Loop':'jog','Sprint_Loop':'sprint','Roll':'roll','Hit_Chest':'hit','Hit_Head':'hithead','Death01':'death','Sword_Attack':'attack','PickUp_Table':'pickup','Interact':'interact','Crouch_Idle_Loop':'crouch','Crouch_Fwd_Loop':'crouchwalk','Punch_Cross':'cross','Punch_Jab':'jab','Idle_Talking_Loop':'talk','Walk_Formal_Loop':'stroll','Sitting_Idle_Loop':'sit','Jump_Start':'jumpstart','Jump_Land':'land','Fixing_Kneeling':'fix','Spell_Simple_Shoot':'throw','Jump_Loop':'air'}
def sample(t,v,T,q):
    i=np.clip(np.searchsorted(t,T,side='right')-1,0,len(t)-1); j=np.minimum(i+1,len(t)-1); f=np.where(t[j]>t[i],(T-t[i])/np.maximum(t[j]-t[i],1e-9),0)[:,None]; a,b=v[i],v[j]
    if q: b=np.where((a*b).sum(1,keepdims=True)<0,-b,b)
    r=a+(b-a)*np.clip(f,0,1); return r/np.linalg.norm(r,axis=1,keepdims=True) if q else r
clips={}
for a in g['animations']:
    if a['name'] not in CL: continue
    ch={}; T1=0
    for c in a['channels']: s=a['samplers'][c['sampler']]; t=acc(s['input'])[:,0]; ch[(c['target']['node'],c['target']['path'])]=(t,acc(s['output'])); T1=max(T1,t[-1])
    n=max(2,int(round(T1*24))+1); T=np.linspace(0,T1,n); R=[None]*len(N); P=[None]*len(N)
    for i in order:
        nd=N[i]; q=sample(*ch[(i,'rotation')],T,1) if (i,'rotation') in ch else np.tile(nd.get('rotation',[0,0,0,1]),(n,1)); p=sample(*ch[(i,'translation')],T,0) if (i,'translation') in ch else np.tile(nd.get('translation',[0,0,0]),(n,1)); r=qm(np.asarray(q,float))
        if i in par: k=par[i]; P[i]=P[k]+np.einsum('nij,nj->ni',R[k],p); R[i]=R[k]@r
        else: R[i],P[i]=r,p
    clips[CL[a['name']]]=dict(n=n,dur=float(T1),D={b:R[ID[s]]@bind[ID[s]][:3,:3].T for b,s in SRC.items()},hip=P[ID['DEF-hips']]/bind[ID['DEF-hips']][1,3])
print({k:(v['n'],round(v['dur'],2)) for k,v in clips.items()})
import mh
def bake(who,out):
    h=json.load(open(f'out/chars/{who}.json')); bn=h['bones']; J={b:np.array(p) for b,p in zip(bn,h['J'])}; par_=h['par']; AL={}
    for b in bn:
        if b in CH and not b.startswith(('hips','foot','toe')): AL[b]=al(J[CH[b]]-J[b],bind[ID[SRC[CH[b]]]][:3,3]-bind[ID[SRC[b]]][:3,3])
        elif b.startswith('foot'): 
            d=J[CH[b]]-J[b]; e=bind[ID[SRC[CH[b]]]][:3,3]-bind[ID[SRC[b]]][:3,3]; d[1]=0;e=e.copy();e[1]=0; AL[b]=al(d,e)
        elif b.startswith('hand'): AL[b]=AL['foarm'+b[-2:]]
        else: AL[b]=np.eye(3)
    blob=b'';meta={}
    for c,v in clips.items():
        Wr={b:v['D'][b]@AL[b] for b in bn}; Q=np.zeros((v['n'],len(bn),4))
        for i,b in enumerate(bn):
            r=Wr[b] if par_[i] is None else np.swapaxes(Wr[par_[i]],1,2)@Wr[b]; q=mq(r)
            for k in range(1,len(q)):
                if q[k]@q[k-1]<0: q[k]=-q[k]
            Q[:,i]=q
        hp=v['hip']*J['hips'][1]; meta[c]=dict(n=v['n'],dur=v['dur'],off=len(blob)); blob+=np.round(Q*32767).astype('<i2').tobytes()+(hp.astype('<f4')).tobytes()
    open(f'out/chars/{who}_anim.bin','wb').write(blob); h['clips']=meta; json.dump(h,open(f'out/chars/{who}.json','w')); print(who,len(blob)//1024,'KB')
if __name__=='__main__':
    import sys
    for w in sys.argv[1:]: bake(w,None)
