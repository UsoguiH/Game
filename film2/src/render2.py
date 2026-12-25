"""Render frames, resumable: python render2.py width spp threads [f,f,..] -> out/fr/NNNN.exr"""
import sys,time; from show import *; from cams import *
from comp2 import heroglow,kinglow,eyeglow,charge,flashes,bone as cbone
GL={'leap':((.10,1,.155),1.),'ignite':((.10,1,.155),.95),'eyes':((-.30,-1,.13),1.),'combo':((.16,1,.155),1.05),'lock':((.35,1,.12),1.05),'parry':((-.35,1,.14),1.05),'dodge':((.12,1,.155),1.05),'smash':((-.45,1,.20),1.05),'end':((-.35,-1,.14),1.10)}
def main():
    w,spp,th=map(int,sys.argv[1:4]); fs=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None; out=os.environ.get('OUT',os.path.join(D2,'..','out','fr')); os.makedirs(out,exist_ok=True); s=Show(w,spp,th); s.sc.cycles.adaptive_threshold=.05; s.sc.cycles.max_bounces=2; s.sc.cycles.glossy_bounces=1; s.sc.cycles.use_light_tree=False
    A={k:dict(np.load(f'{D2}/anim_{k}.npz')) for k in('hero','king')}; CL={k:np.load(f'{D2}/cloth_{k}.npz') for k in A}; CL={k:[z[f'c{i}'] for i in range(len(z.files))] for k,z in CL.items()}; B=list(A['hero']['bones']); t=A['hero']['t']; si=A['hero']['si']; KE=bsdf(s.mt['SWORD_K']).inputs['Emission Strength']; hb=bsdf(s.mt['MAT_SWORD']); hb.inputs['Emission Color'].default_value=(1.,.72,.38,1); eye=[n for n in s.eye.node_tree.nodes if n.type=='EMISSION'][0].inputs[1] if any(n.type=='EMISSION' for n in s.eye.node_tree.nodes) else bsdf(s.eye).inputs['Emission Strength']; last=None
    order=fs or [f for k in(8,4,2,1) for f in range(0,NF,k) if k==8 or f%(2*k)]
    for f in order:
        fn=f'{out}/{f:04d}.exr'; lk=f'{out}/{f:04d}.lock'
        if not fs:
            if os.path.exists(fn): continue
            try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
        T0=time.time(); i=int(np.argmin(np.abs(t-f))); i1=i+1 if i+1<len(t) and si[i+1]==si[i] else i; i0=i-1 if i and si[i-1]==si[i] else i; n=int(si[i]); d={}
        for k in A:
            P=lambda q: {b:A[k]['M'][q,j] for j,b in enumerate(B)}
            s.put(k,P(i),P(i0),P(i1),1./max((i1-i0)*.5,.5)); s.cloths(k,[c[i] for c in CL[k]],[c[i]+(c[i1]-c[i0])/max((i1-i0)*.5,.5) for c in CL[k]]); d[k]=P(i)['head'][:3,3]
        d['mid']=(d['hero']+d['king'])/2; v,g=GL[SHOTS[n][0]]; s.at=(float(d['mid'][0]),float(d['mid'][1]),0); s.glow(v,g); L,T,lens,roll,fst,fo=camera(n,f,d); s.cam(L,T,lens,roll,fst,fo)
        if s.sc.camera.animation_data: s.sc.camera.animation_data_clear()
        KE.default_value=.01+4.2*kinglow(f); hb.inputs['Emission Strength'].default_value=2.6*heroglow(f); eye.default_value=5*eyeglow(f)
        e=[0,0]; W=cbone('king','weapon',f); s.L['fl1'].location=(W[:3,3]+W[:3,1]*.5+W[:3,2]*.12).tolist(); s.L['fl1'].data.color=(1,.62,.28); s.L['fl1'].data.energy=26*kinglow(f)
        q=flashes(f); o=s.L['fl0']; o.data.color=(1,.70,.36); o.data.energy=0
        if q: P,cl,k,nm,dd,a=q[-1]; o.location=(P+V(0,-.10,.15)).tolist(); o.data.color=tuple(cl/cl.max()); o.data.energy=40*min(k,2.2)
        elif charge(f)>.01: P=cbone('hero','hand.L',f)[:3,3]+V(.06,.16,.02); o.location=P.tolist(); o.data.color=(.95,1.,.9); o.data.energy=30*charge(f)
        elif heroglow(f)>.02: W=cbone('hero','weapon',f); o.location=(W[:3,3]+W[:3,1]*.6).tolist(); o.data.energy=20*heroglow(f)
        s.render(fn if fs else fn.replace('.exr','.part.exr'))
        if not fs: os.replace(fn.replace('.exr','.part.exr'),fn); os.remove(lk)
        print('frame',f,SHOTS[n][0],round(time.time()-T0,1),flush=True)
main()
