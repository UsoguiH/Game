"""Last look at every frame: do hands, arms, blades or feet go where they must not?  python check2.py"""
from bake import *; from actors import load,skinV
def runs(x):
    o=[]
    for q in x: o.append([q,q]) if not o or q-o[-1][1]>.6 else o[-1].__setitem__(1,q)
    return ' '.join(f'{a:g}-{b:g}' if a<b else f'{a:g}' for a,b in o) or 'never'
def main():
    A={k:dict(np.load(f'{D2}/anim_{k}.npz')) for k in('hero','king')}; B=list(A['hero']['bones']); t=A['hero']['t']; si=A['hero']['si']; hx=pickle.load(open(D2+'/hits.pkl','rb')); n=len(t); bad={}
    g=lambda k,i: {b:A[k]['M'][i,j] for j,b in enumerate(B)}; rec={k:[] for k in('hero hand off grip','king hand off grip','hero hands overlap','forearm in own chest hero','forearm in own chest king','arms cross hero','blade hero>king','blade king>hero','hero blade in shield','blades cross through','shield in own arm','foot under floor')}
    RG={'hero':rigof('hero')[0],'king':rigof('king')[0]}
    for i in range(n):
        H,K=g('hero',i),g('king',i); CH,CK=capsules(H,'hero'),capsules(K,'king'); a,b=blade(H,hx['BH']); c,d=blade(K,hx['BK'])
        grip=lambda k,M,S: (M['hand.'+S]@np.r_[RG[k].g[S],1])[:3]
        W=H['weapon']; rl=A['hero']['frL'][i]; rec['hero hand off grip'].append(max(np.linalg.norm(grip('hero',H,'R')-W[:3,3]),0 if rl>.02 else np.linalg.norm(grip('hero',H,'L')-(W[:3,3]-W[:3,1]*.215))))
        rec['king hand off grip'].append(np.linalg.norm(grip('king',K,'R')-K['weapon'][:3,3])); rec['hero hands overlap'].append(max(0,.125-np.linalg.norm(grip('hero',H,'L')-grip('hero',H,'R'))))
        for k,M,C in(('hero',H,CH),('king',K,CK)): rec['forearm in own chest '+k].append(max(capdist((M['farm.'+S][:3,3]+M['hand.'+S][:3,3])/2,grip(k,M,S),C[[0,1]])[0]-C[8][6]*.0 for S in 'LR'))
        P,Q,_,_=seg(H['farm.L'][:3,3],H['hand.L'][:3,3],H['farm.R'][:3,3],H['hand.R'][:3,3]); rec['arms cross hero'].append(max(0,.075-np.linalg.norm(P-Q)))
        rec['blade hero>king'].append(max(0,capdist(a,b,CK)[0])); rec['blade king>hero'].append(max(0,capdist(c,d,CH)[0])); rec['hero blade in shield'].append(shieldhit(a,b,K['shield'],th=0.)[0]); s=K['shield']; f0,f1=K['farm.R'][:3,3],K['hand.R'][:3,3]; rec['shield in own arm'].append(shieldhit(f0,f1,s,R=.33,th=0.)[0]); rec['foot under floor'].append(max(0,-min(H['foot.'+S][2,3]-.05 for S in 'LR')))
        # blades: side on which one passes the other must not flip while they overlap
        P,Q,u,v=seg(a,b,c,d); rec['blades cross through'].append((np.linalg.norm(P-Q),float(np.sign(np.cross(b-a,d-c)@(P-Q))) if .02<u<.98 and .02<v<.98 else 0.))
    X=rec.pop('blades cross through'); flips=[(float(t[i]),round(float(max(X[i][0],X[i-1][0])),2)) for i in range(1,n) if si[i]==si[i-1] and X[i][1]*X[i-1][1]<0 and min(X[i][0],X[i-1][0])<.5]
    for k,v in rec.items(): v=np.array(v); print(f'{k:28s} worst {v.max()*100:5.1f} cm at {t[v.argmax()]:.1f}   over 5 cm: {runs(t[v>.05])}')
    print('blades pass through each other at',flips)
    sl=[]
    for k in A:
        for S in 'LR':
            q=A[k]['M'][:,B.index('foot.'+S),:3,3]; v=np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1)*48; low=(q[1:,2]<q[:,2].min()+.012)&(si[1:]==si[:-1]); u=(v*low)*(t[1:]>40); sl.append((k+S,round(float(u.max()),2),float(t[1:][u.argmax()])))
    print('fastest foot on the ground m/s',sl)
    W={k:np.linalg.norm(np.diff(A[k]['M'][:,B.index('weapon'),:3,3]+A[k]['M'][:,B.index('weapon'),:3,1],axis=0),axis=1)*(si[1:]==si[:-1])*48 for k in A}; print('fastest blade tip m/s',{k:(round(float(v.max()),1),float(t[v.argmax()])) for k,v in W.items()})
if __name__=='__main__': main()
