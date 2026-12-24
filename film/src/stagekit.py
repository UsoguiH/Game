"""Scene assembly: hall, fighters, cloth, light."""
import bpy,numpy as np,sys,os,time
from util import *; from skel import *; from rig import *; import geo,warden,reed,cloth,mats
from geo import gridfaces
from mathutils import Vector
CACHE=DATA+'/actors.npz'
def newmesh(name,P,F,A,UV,rest=None,M=None,mlist=None,B=None,smooth_angle=40):
    me=bpy.data.meshes.new(name); F=np.asarray(F); k=np.where((F[:,3]<0)|(F[:,3]==F[:,2]),3,4); li=F.ravel()[(np.arange(4)[None]<k[:,None]).ravel()]
    me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li.astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(k)[:-1]]).astype(np.int32))
    if M is not None and mlist and len(mlist)>1:   # only the materials this mesh really uses
        u,M=np.unique(M,return_inverse=True); mlist=[mlist[i] for i in u]
    for m in (mlist or []): me.materials.append(m)
    if M is not None: me.polygons.foreach_set('material_index',np.asarray(M,np.int32))
    me.update(calc_edges=True)
    for n,t,d in (('A','FLOAT_VECTOR',A),('rest','FLOAT_VECTOR',P if rest is None else rest),('uvm','FLOAT_VECTOR',np.c_[UV,0*UV[:,:1]]),('B','FLOAT_VECTOR',None if B is None else np.c_[B,0*B[:,:1]])):
        if d is not None: at=me.attributes.new(n,t,'POINT'); at.data.foreach_set('vector',np.asarray(d,np.float32).ravel())
    me.shade_smooth()
    if smooth_angle: me.set_sharp_from_angle(angle=np.radians(smooth_angle))
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
class Actor:
    def __init__(s,kind,R):
        mod=warden if kind=='warden' else reed; s.kind=kind; s.b,m=mod.build(); extra=[(warden.sword(),'weapon'),(warden.shield(),'shield')] if kind=='warden' else [(reed.glaive(),'weapon')]; s.mesh=m.done(); s.rig=Rig(s.b,kind); s.parts=[(s.mesh,None)]+[(e.done(),b) for e,b in extra]; kind=='warden' and s.big(); s.R=R; s.obs=[]; s.M=None
    def big(s):   # greatsword: longer and broader blade, same grip
        P=s.parts[1][0]['P']; k=P[:,1]>.10; P[k,1]=.10+(P[k,1]-.10)*1.20; P[k,0]*=1.55; P[:,2]*=1.25
    def objects(s):
        for i,(r,b) in enumerate(s.parts): s.obs.append(newmesh(f'{s.kind}{i}',r['P'],r['F'],r['A'],r['UV'],M=r['M'],mlist=[s.R[n] for n in geo.MATS],B=r['B']))
    def pose(s,q): s.M=s.rig.solve(q); s.S=s.rig.skinmats(s.M); s.X=[skin(r,s.S) for r,_ in s.parts]; return s
    def push(s):
        for o,X in zip(s.obs,s.X): o.data.vertices.foreach_set('co',X.ravel()); o.data.update()
def panels(kind,b):
    J=b.J; P=[]; ln=lambda a,c,n: np.linspace(a,c,n)
    if kind=='warden':
        z=J['chest'][2]; hz=J['pelvis'][2]; sh=J['shoulder.L']
        a=ln(0,1,22)[:,None]; top=V(sh[0]+.075,.03,sh[2]+.10)*(1-a)+V(-.16,.125,sh[2]+.055)*a+V(0,.075,0)*np.sin(a*np.pi); P.append(cloth.Panel('cape','cape','chest',top,1.36,36,flare=1.45,out=V(.05,.16,0),seed=1,rag=.30,gather=1.25))
        for sg,nm in ((-1,'tabf'),(1,'tabb')):
            x=ln(-.125,.125,19); y=(-.185+.25*x**2/.1) if sg<0 else (.165-.2*x**2/.1); P.append(cloth.Panel(nm,'cape','pelvis',np.stack([x,y,0*x+hz+.03],1),.82,34,flare=1.15,out=V(0,sg*.05,0),seed=4+sg,rag=.24,gather=1.42))
    else:
        hz=J['pelvis'][2]; 
        for i,(a0,a1,l,sd) in enumerate(((14,62,.70,1),(-62,-14,.66,2),(70,122,.80,3),(-122,-70,.82,4),(128,176,.90,5),(-176,-128,.86,6))):   # split coat
            th=np.radians(ln(a0,a1,9)); top=np.stack([np.sin(th)*.166,.02-np.cos(th)*.142,0*th+hz+.050],1); P.append(cloth.Panel('coat%d'%i,'strip','pelvis',top,l,24,flare=1.4,out=V(np.sin(th.mean())*.20,-np.cos(th.mean())*.20,0),seed=10+sd,rag=.26,gather=1.22))
        for i,(a,l) in enumerate(((-8,.62),(6,.74))): th=np.radians(ln(a-5,a+5,4)); P.append(cloth.Panel('sash%d'%i,'strip','pelvis',np.stack([np.sin(th)*.17,.02-np.cos(th)*.160,0*th+hz+.055],1),l,22,out=V(0,-.10,0),seed=20+i,rag=.12))
        nk=J['neck']; x=ln(-.035,.055,6)
        for i,l in enumerate((1.05,.86)): P.append(cloth.Panel('scarf%d'%i,'strip','chest',np.stack([x+.03*i,0*x+nk[1]+.115,0*x+nk[2]-.02],1),l,34,flare=1.5,out=V(0,.35,0),seed=30+i,rag=.22))
    return P
def settle(act,pan,wind,T=2.2,sub=6,it=14,qf=None):
    """run cloth on a held pose; qf(t)->pose optional"""
    act.pose(qf(0) if qf else act.q); caps=cloth.capsules(act.M,act.kind,act.b.J)
    for p in pan: p.reset(act.S,BI)
    dt=1/24/sub
    for k in range(int(T*24*sub)):
        for p in pan: p.step(p.pins(act.S,BI),caps,dt,it,wind,k*dt)
def cloth_objects(pan,R,up=3):
    o=[]
    for p in pan:
        P,F,uv,A=p.mesh(up); ob=newmesh(p.name,P,F,A,uv,rest=np.c_[uv,0*uv[:,:1]],M=np.zeros(len(F)),mlist=[R[p.mat]],smooth_angle=None); sm=ob.modifiers.new('s','SOLIDIFY'); sm.thickness=.004; o.append(ob)
    return o
def hall(R):
    h=np.load(DATA+'/hall.npz',allow_pickle=True); mm=list(h['mats']); obs={}
    for i,n in enumerate(mm):
        if n not in ('floor','pillar','rubble'): continue
        F=h['F'][h['M']==i]; tri=F[:,3]<0; F=F.copy(); F[tri,3]=F[tri,2]; u,inv=np.unique(F,return_inverse=True); inv=inv.reshape(F.shape); ob=newmesh(n,h['P'][u],inv,h['A'][u],h['UV'][u],mlist=[R[n]],M=np.zeros(len(F)),smooth_angle=None if n=='floor' else 35); obs[n]=ob
    ob=obs['pillar']; ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False; obs['rubble'].visible_diffuse=False
    # camera-only dome that carries the fog behind everything
    bpy.ops.mesh.primitive_uv_sphere_add(radius=120,segments=48,ring_count=24); d=bpy.context.object; d.data.materials.append(R['dome']); d.visible_shadow=d.visible_diffuse=d.visible_glossy=d.visible_transmission=False
    return obs
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=mats.build_all(); mats.world(sc); return sc,R
def key_light(sc,e=9000,loc=(0,24,17),size=11,col=(.80,1.,.89)):
    d=bpy.data.lights.new('key','AREA'); d.energy=e; d.size=size; d.color=col; o=bpy.data.objects.new('key',d); o.location=loc; o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
def rims(sc,at=(0,0,1.3),k=1.,flip=1):
    """light the fog would throw round a figure: two high back kickers and a weak broad side fill"""
    for nm,(x,y,z),e,sz in (('rimL',(-2.6*flip,2.7,3.4),330,1.3),('rimR',(2.9*flip,2.2,2.3),190,1.1),('fill',(-3.6*flip,-2.2,2.6),62,2.6)):
        d=bpy.data.lights.new(nm,'AREA'); d.energy=e*k; d.size=sz; d.color=(.78,1.,.88); o=bpy.data.objects.new(nm,d); p=Vector((at[0]+x,at[1]+y,z)); o.location=p; o.rotation_euler=(Vector(at)-p).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; sc.collection.objects.link(o)
def ash(R,cam,look,n=420,seed=0,near=.35,far=9.):
    """dark flecks at every depth inside the view"""
    g=np.random.default_rng(seed); cam=np.array(cam,float); f=nrm(np.array(look,float)-cam); x=nrm(np.cross(f,V(0,0,1))); y=np.cross(x,f); d=near+(far-near)*g.random(n)**.75; c=cam+f*d[:,None]+x*(g.uniform(-.75,.75,n)*d)[:,None]+y*(g.uniform(-.34,.34,n)*d)[:,None]
    sz=g.uniform(.0025,.0085,n)*(1+1.2*(g.random(n)<.08)); sz=np.minimum(sz,.004+.004*d); a=nrm(g.normal(size=(n,3))); b=nrm(np.cross(a,g.normal(size=(n,3)))); q=np.stack([c-a*sz[:,None],c+b*sz[:,None]*.45,c+a*sz[:,None]*.9+b*sz[:,None]*.2,c-b*sz[:,None]*.55],1).reshape(-1,3); F=np.arange(4*n).reshape(n,4)
    o=newmesh('ash',q,F,0*q,q[:,:2],mlist=[R['ash']],M=np.zeros(n),smooth_angle=None); o.visible_shadow=False; return o
def camera(sc,loc,look,lens,fstop=2.8,focus=None,roll=0.):
    if sc.camera is None: c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); sc.collection.objects.link(o); sc.camera=o
    o=sc.camera; c=o.data; c.sensor_width=36; c.lens=lens; c.clip_end=500; c.clip_start=.02; o.location=loc; q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y'); from mathutils import Quaternion; o.rotation_euler=(q@Quaternion((0,0,1),np.radians(roll))).to_euler(); c.dof.use_dof=fstop is not None
    if fstop: c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus if focus is not None else look)-Vector(loc)).length; c.dof.aperture_ratio=1.25
def cycles(sc,res=(960,402),spp=24):
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=24; c.transmission_bounces=1; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100; sc.render.image_settings.media_type='IMAGE' if hasattr(sc.render.image_settings,'media_type') else None; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Standard'; sc.render.use_persistent_data=True
