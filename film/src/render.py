"""Fighters' pass: every frame its own EXR (RGBA + depth), skipped when it already exists.
usage: render.py part nparts threads [width] [spp] [frames a:b:step or list]"""
import sys,time,os; t0=time.time()
import mats; mats.FOG=False
from stagekit import *; from cam import *; from plate import setcam; from fight import *; import cloth
from rig import skin
OUTD='/tmp/fs/fr'
def velocity(o,v):
    a=o.data.attributes.get('velocity') or o.data.attributes.new('velocity','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(v,np.float32).ravel())
FLASH={'blow1':1.,'blow2':1.15,'blow3':2.3,'blow4':1.15,'blow5':2.1,'cut1':1.0,'cut2':1.2,'cut3':1.5,'finish':4.2,'burst2':3.2}
def flashes(f):
    """active bursts: (point, colour, strength 0..1, name). Blocked blows flash when the hold lets go."""
    out=[]
    for hf,(nm,P,d) in sorted(HITS.items()):
        if nm not in FLASH: continue
        on=hf+(3.2 if nm.startswith('blow') else -.4); age=f-on; k=FLASH[nm]
        if age<0 or age>40: continue
        big=nm in('finish','burst2'); w=smooth(-.01,.9,age); s=w*k*(np.exp(-age/(6.5 if big else 5. if nm=='blow5' else 2.1)) if age>.9 else 1.)
        cool=V(.80,.96,1.); gold=V(1.,.74,.40); c=cool if nm.startswith('blow') else gold
        if nm=='blow5': c=cool*(1-.45*smooth(1,5,age))+gold*.45*smooth(1,5,age)
        if big: c=V(1.,.80,.50)
        if s>.004: out.append((P,c,s,nm,age))
    return out
class Show:
    def __init__(s,width,spp,th,wait=True):
        s.sc,R=start(); s.R=R; sc=s.sc; cycles(sc,(width,int(round(width*804/1920))),spp); sc.render.film_transparent=True; sc.render.threads_mode='FIXED'; sc.render.threads=th; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.fps=24; sc.cycles.adaptive_threshold=.02; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=2; sc.cycles.transparent_max_bounces=12
        vl=sc.view_layers[0]; vl.use_pass_mist=True; sc.world.mist_settings.start=0; sc.world.mist_settings.depth=20; sc.world.mist_settings.falloff='LINEAR'
        s.sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'; sc.render.image_settings.exr_codec='DWAA'
        s.A={}; s.C={}; s.an={}
        for k in ('warden','reed'):
            a=Actor(k,R); a.objects(); s.A[k]=a; z=np.load(DATA+f'/anim_{k}.npz',allow_pickle=True); s.an[k]=dict(M=z['M'],bones=list(z['bones']),c=[z[f'c{i}'] for i in range(sum(n[0]=='c' for n in z.files))]); pn=panels(k,a.b); [p.reset(np.stack([np.eye(4)]*len(BONES)),BI) for p in pn]; s.C[k]=(pn,cloth_objects(pn,R)); load(s.A) if len(s.A)==2 else None
        sc.world.node_tree.nodes['str'].outputs[0].default_value=.72
        key_light(sc,loc=(-5.6,24,16),e=9000); rims(sc,at=(0,0,1.3),k=.72); rims(sc,at=(.93,-1.41,1.2),k=.66); s.fl=[]
        for i in range(2): d=bpy.data.lights.new(f'fl{i}','POINT'); d.shadow_soft_size=.10; o=bpy.data.objects.new(f'fl{i}',d); sc.collection.objects.link(o); s.fl.append(o)
        [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.users==0]
    def mats4(s,k,f):
        M=s.an[k]['M']; f=np.clip(f,0,len(M)-1); i=int(f); j=min(i+1,len(M)-1); u=f-i; A=M[i]*(1-u)+M[j]*u; return dict(zip(s.an[k]['bones'],A))
    def frame(s,f):
        for k,a in s.A.items():
            S0,S,S1=(a.rig.skinmats(s.mats4(k,q)) for q in (f-.25,f,f+.25))
            for o,(r,_) in zip(a.obs,a.parts): X=skin(r,S); v=(skin(r,S1)-skin(r,S0))*48.; o.data.vertices.foreach_set('co',X.ravel()); velocity(o,v); o.data.update()
            pn,ob=s.C[k]
            for p,o,x in zip(pn,ob,s.an[k]['c']):
                i=int(f); a_,b_=x[max(i-1,0)],x[min(i+1,len(x)-1)]; P=p.mesh(3,x[i])[0]; o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); velocity(o,(p.mesh(3,b_)[0]-p.mesh(3,a_)[0])*12.); o.data.update()
        setcam(s.sc,track(f)); fl=flashes(f)[-2:]
        for i,o in enumerate(s.fl):
            if i<len(fl): P,c,k,nm,age=fl[i]; o.location=P+V(0,(-.10 if nm.startswith('blow') else .22),.05); o.data.color=c; o.data.energy=105*k*(1.6 if nm in('finish','burst2') else 1)
            else: o.data.energy=0
        s.sc.cycles.seed=f
    def border(s,f):
        """only trace the part of the picture the fighters fill"""
        P=[]
        for k,a in s.A.items():
            for o,(r,_) in zip(a.obs,a.parts): X=np.empty(len(r['P'])*3,np.float32); o.data.vertices.foreach_get('co',X); P.append(X.reshape(-1,3)[::17])
            for o in s.C[k][1]: X=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',X); P.append(X.reshape(-1,3)[::7])
        p,z=project(np.concatenate(P),1.,804/1920,track(f)); p=p[z>.1]; m=.035; r=s.sc.render; r.use_border=True; r.use_crop_to_border=False
        r.border_min_x=max(0,p[:,0].min()-m); r.border_max_x=min(1,p[:,0].max()+m); H=804/1920; r.border_min_y=max(0,1-p[:,1].max()/H-m*2); r.border_max_y=min(1,1-p[:,1].min()/H+m*2)
def main(p,n,th,width=1280,spp=12,frames=None):
    os.makedirs(OUTD,exist_ok=True); S=Show(width,spp,th); print('setup',time.time()-t0,flush=True); L=sorted(range(NF),key=lambda f:-((f&-f) if f else 1<<20)) if frames is None else frames[p::n]   # coarse to fine, so faults show early; workers share the list
    for f in L:
        out=f'{OUTD}/{f:04d}.exr'
        if os.path.exists(out): continue
        try: os.close(os.open(out+'.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        t=time.time(); S.frame(f); S.border(f); tmp=f'{OUTD}/_{f:04d}.exr'; S.sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,out); os.remove(out+'.lock'); print('frame',f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv; fr=None
    if len(a)>6: OUTD=a[7] if len(a)>7 else OUTD; fr=[int(x) for x in a[6].split(',')]
    main(int(a[1]),int(a[2]),int(a[3]),int(a[4]) if len(a)>4 else 1280,int(a[5]) if len(a)>5 else 12,fr)
