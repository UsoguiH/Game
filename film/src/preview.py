import bpy,sys,numpy as np
from util import *
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def mesh_obj(name,P,F,M=None,mats=None,smooth=True):
    me=bpy.data.meshes.new(name); F=np.asarray(F); tri=F[:,3]<0; same=F[:,3]==F[:,2]; k=np.where(tri|same,3,4)
    li=F.ravel()[(np.arange(4)[None]<k[:,None]).ravel()]
    me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li.astype(np.int32)); me.polygons.add(len(F)); st=np.concatenate([[0],np.cumsum(k)[:-1]]); me.polygons.foreach_set('loop_start',st.astype(np.int32))
    if M is not None: 
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(M,np.int32))
    me.update(calc_edges=True); me.shade_smooth()
    try: me.set_sharp_from_angle(angle=np.radians(38))
    except Exception as e: print(e)
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
COL=dict(white=(.62,.63,.58),iron=(.10,.10,.10),mail=(.06,.06,.065),quilt=(.12,.10,.08),glove=(.05,.04,.035),leather=(.09,.055,.035),black=(.004,)*3,blade=(.35,.36,.36),wrap=(.05,.03,.02),scale=(.045,.04,.038),gold=(.45,.32,.10),cloth=(.05,.055,.055),wood=(.09,.05,.03),skin=(.45,.3,.22),eye=(.7,.7,.7),boot=(.05,.035,.03),mask=(.05,.05,.05),hood=(.05,.06,.055))
def simple_mats(names):
    out=[]
    for n in names:
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*COL.get(n,(.3,.1,.3)),1); b.inputs['Metallic'].default_value=1. if n in('iron','blade','gold','mail') else 0; b.inputs['Roughness'].default_value=.45; out.append(m)
    return out
def shoot(sc,path,loc,look,lens=50,res=(700,900),spp=24):
    from mathutils import Vector
    cam=sc.camera
    if cam is None:
        c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); sc.collection.objects.link(cam); sc.camera=cam
    cam.data.lens=lens; cam.location=loc; cam.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=path; sc.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)
def studio(sc):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.52,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
    for l,e,sz in (((3,3.5,4),500,2),((-3,-3,3),160,2)):
        from mathutils import Vector
        d=bpy.data.lights.new('a','AREA'); d.energy=e; d.size=sz; o=bpy.data.objects.new('a',d); o.location=l; o.rotation_euler=(-(Vector(l)-Vector((0,0,1)))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def sheet(paths,out,cols):
    from PIL import Image
    I=[Image.open(p) for p in paths]; w,h=I[0].size; S=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols)))
    for i,im in enumerate(I): S.paste(im.convert('RGB'),((i%cols)*w,(i//cols)*h))
    S.save(out,quality=90)
