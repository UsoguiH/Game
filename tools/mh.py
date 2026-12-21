import numpy as np, json, os, functools
D='src/mh/makehuman/data/'
@functools.lru_cache(None)
def base():
    V=[];F=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]); G.append(g)
    return np.array(V),F,G
def target(n):
    ix=[];d=[]
    for l in open(D+'targets/'+n+'.target'):
        if l[0]=='#' or not l.strip(): continue
        p=l.split(); ix.append(int(p[0])); d.append([float(x) for x in p[1:4]])
    return np.array(ix,int),np.array(d,float).reshape(-1,3)
def shape(T):
    V=base()[0].copy()
    for n,w in T.items():
        for m in ([n.replace('*',s) for s in 'lr'] if '*' in n else [n]):
            if '@' in m: m=[m.replace('@',s) for s in ('left','right')]
            for q in (m if isinstance(m,list) else [m]):
                i,d=target(q); V[i]+=d*w
    return V
SK=json.load(open(D+'rigs/default.mhskel')); W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def jpos(V,n): return V[SK['joints'][n]].mean(0)
def head(V,b): return jpos(V,SK['bones'][b]['head'])
def tail(V,b): return jpos(V,SK['bones'][b]['tail'])
BN=['hips','spine1','spine2','spine3','neck','head']+[a+s for s in ('.L','.R') for a in ('shoulder','uparm','foarm','hand','thigh','shin','foot','toe')]
PAR={'hips':None,'spine1':'hips','spine2':'spine1','spine3':'spine2','neck':'spine3','head':'neck'}
for s in ('.L','.R'): PAR.update({'shoulder'+s:'spine3','uparm'+s:'shoulder'+s,'foarm'+s:'uparm'+s,'hand'+s:'foarm'+s,'thigh'+s:'hips','shin'+s:'thigh'+s,'foot'+s:'shin'+s,'toe'+s:'foot'+s})
SRC={'hips':'root','spine1':'spine04','spine2':'spine03','spine3':'spine02','neck':'neck01','head':'head'}
for s in ('.L','.R'): SRC.update({'shoulder'+s:'clavicle'+s,'uparm'+s:'upperarm01'+s,'foarm'+s:'lowerarm01'+s,'hand'+s:'wrist'+s,'thigh'+s:'upperleg01'+s,'shin'+s:'lowerleg01'+s,'foot'+s:'foot'+s,'toe'+s:'toe2-1'+s})
def gb(b):
    s=b[-2:] if b[-2:] in('.L','.R') else ''; n=b[:-2] if s else b
    if n in('root','pelvis','spine05'): return 'hips'
    if n=='spine04': return 'spine1'
    if n=='spine03': return 'spine2'
    if n in('spine02','spine01','breast'): return 'spine3'
    if n.startswith('neck'): return 'neck'
    if n in('clavicle','shoulder01'): return 'shoulder'+s
    if n.startswith('upperarm'): return 'uparm'+s
    if n.startswith('lowerarm'): return 'foarm'+s
    if n.startswith(('wrist','metacarpal','finger')): return 'hand'+s
    if n.startswith('upperleg'): return 'thigh'+s
    if n.startswith('lowerleg'): return 'shin'+s
    if n=='foot': return 'foot'+s
    if n.startswith('toe'): return 'toe'+s
    return 'head'
@functools.lru_cache(None)
def weights():
    M=np.zeros((len(base()[0]),len(BN)))
    for b,l in W.items():
        k=BN.index(gb(b))
        for i,w in l: M[i,k]+=w
    s=M.sum(1,keepdims=True); 
    M=np.where(s>0,M/np.maximum(s,1e-9),0); M[s[:,0]==0,0]=1
    return M
def rot(ax,a):
    ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
    return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def curl(V,side,amt):
    """curl fingers into a fist; returns grip info"""
    V0=V.copy(); J=lambda b:head(V0,b+side)
    k=J('finger2-1')-J('finger5-1'); fdir=J('finger3-2')-J('finger3-1'); n=np.cross(k,fdir); n/=np.linalg.norm(n)
    # palm side: thumb tip lies toward the palm
    if np.dot(n,tail(V0,'finger1-3'+side)-J('finger2-1'))<0: n=-n
    out=np.zeros_like(V); tot=np.zeros(len(V))
    for f in range(1,6):
        R=np.eye(3); t=np.zeros(3)
        for s in range(1,4):
            b=f'finger{f}-{s}'; j=J(b); d=tail(V0,b+side)-j
            if f==1: ax=np.cross(d,n*0.8-fdir/np.linalg.norm(fdir)*0.25-k/np.linalg.norm(k)*0.6); a=np.radians([18,28,38][s-1])*amt
            else: ax=np.cross(d,n); a=np.radians([62,82,45][s-1])*amt
            Rl=rot(ax,a); A=R@Rl; tt=R@(j-Rl@j)+t; R,t=A,tt
            for i,w in W.get(b+side,[]): out[i]+=w*(R@V0[i]+t); tot[i]+=w
    V[:]=out+V0*(1-np.minimum(tot,1))[:,None]
    kn=np.mean([J(f'finger{i}-1') for i in (2,3,4,5)],0)
    return dict(pos=kn+n*0.30+fdir/np.linalg.norm(fdir)*0.10,dir=k/np.linalg.norm(k),palm=n)
def joints(V): return {b:head(V,SRC[b]) for b in BN}
def propor(V,J,G,scale,length):
    """bone scale / length deformation"""
    N={}
    for b in BN:
        p=PAR[b]; N[b]=J[b].copy() if p is None else N[p]+(J[b]-J[p])*np.array(length.get(b.split('.')[0],1.0))
    M=weights(); O=np.zeros_like(V)
    for i,b in enumerate(BN):
        s=np.array(scale.get(b.split('.')[0],1.0)); O+=M[:,i:i+1]*((V-J[b])*s+N[b])
    for h,g in G.items():
        b='hand'+h; s=np.array(scale.get('hand',1.0)); g['pos']=(g['pos']-J[b])*s+N[b]
    dy=O[:,1].min() if False else 0
    return O,N
