"""Background plates for the fixed viewpoint, with overscan so the measured camera rotation can be applied exactly afterwards.
usage: plate.py kind out width spp threads   kind = fog0..fog4 | flash | gold | depth"""
import sys,time; t0=time.time()
from stagekit import *; import mats; from mats import setv; from cam import *; from mathutils import Matrix
PW,PH=2220/1920,1144/1920        # plate size in units of the picture width
WD=4.2     # the round window sits lower for this viewpoint, behind his head
HALL=dict(yaw=12.5,dx=0.,dy=-3.,dz=-.9)
def setcam(sc,q,wide=1.,fstop=2.4,focus=4.9,shift=None):
    """Cycles camera equal to cam.view; wide = plate width / picture width"""
    if sc.camera is None: c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); sc.collection.objects.link(o); sc.camera=o
    L,R,f=view(q); o=sc.camera; c=o.data; M=np.eye(4); M[:3,0]=R[0]; M[:3,1]=-R[1]; M[:3,2]=-R[2]; M[:3,3]=L; o.matrix_world=Matrix(M.tolist()); c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=36*f/wide; c.clip_start=.02; c.clip_end=500; c.dof.use_dof=fstop is not None
    if fstop: c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus; c.dof.aperture_ratio=1.2
def stage(kind):
    sc,R=start(); ob=hall(R); a=np.radians(HALL['yaw']); T=Matrix.Translation((HALL['dx'],HALL['dy'],HALL['dz']))@Matrix.Rotation(a,4,'Z')
    for n in ('pillar',): ob[n].matrix_world=T
    me=ob['pillar'].data; X=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',X); X=X.reshape(-1,3); X[:,2]-=WD*(X[:,1]>30.4); me.vertices.foreach_set('co',X.ravel()); me.update()
    W=T@Vector((0,33,11.5-WD)); setv('win',W); setv('win2',W); return sc,R,W
def main(kind,out,width,spp,th):
    sc,R,W=stage(kind); cycles(sc,(int(width),int(round(width*PH/PW))),spp); sc.render.threads_mode='FIXED'; sc.render.threads=th; setcam(sc,None,PW,fstop=None if kind=='depth' else 1.5)
    setv('gain',1.12); setv('sigma',.070); setv('mist',1.5); setv('time',0.)
    if kind.startswith('fog'):
        setv('time',float(kind[3:])*4.); key_light(sc,loc=(W.x*.9,24,17),e=9000)
        for nm,p,e,sz in (('pool',(-3.5,3.,6.5),420,2.5),): d=bpy.data.lights.new(nm,'AREA'); d.energy=e; d.size=sz; d.color=(.78,1,.88); o=bpy.data.objects.new(nm,d); o.location=p; o.rotation_euler=(Vector((-.5,0,0))-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; sc.collection.objects.link(o)
    elif kind in('flash','gold'):   # light only: the same fog dims it, but adds none of its own
        for v in ('amb','g1','g2','g3'): setv(v,0.)
        for i in range(5): setv(f'nz{i}',0.); setv(f'sh{i}',0.)
        setv('ember',(0,0,0)) if False else None
        sc.world=bpy.data.worlds.new('k'); d=bpy.data.lights.new('f','POINT'); d.energy=1000; d.shadow_soft_size=.12; o=bpy.data.objects.new('f',d); o.location=(.35,-.75,1.15) if kind=='flash' else (.05,-.05,1.25); sc.collection.objects.link(o)
        for m in bpy.data.materials:
            for n in m.node_tree.nodes:
                if n.name=='ember': [setattr(n.inputs[i],'default_value',0.) for i in range(3)]
    if kind=='depth':
        sc.cycles.samples=1; sc.cycles.use_denoising=False; vl=sc.view_layers[0]; vl.use_pass_z=True; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='32'
    [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.users==0]
    sc.render.filepath=out; bpy.ops.render.render(write_still=True); print('done',kind,time.time()-t0)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
