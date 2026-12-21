import bpy,sys,math,mathutils,numpy as np
V=mathutils.Vector
def run(n,diag):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'out/props/{n}.glb'); s=bpy.context.scene
    ms=[o for o in bpy.data.objects if o.type=='MESH']; P=np.array([o.matrix_world@v.co for o in ms for v in o.data.vertices]); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; d=hi-lo
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e)
    for o in ms:
        if o.parent is None: o.parent=e
    # show widest side to camera (-Y view)
    M=mathutils.Matrix.Translation(-V(c)); 
    R=mathutils.Matrix.Rotation(math.pi/2,4,'Z') if d[1]>d[0]*1.3 else mathutils.Matrix()
    if diag: R=mathutils.Matrix.Rotation(math.radians(-42),4,'Y')@mathutils.Matrix.Rotation(math.radians(18),4,'Z')@R; R=R
    else: R=mathutils.Matrix.Rotation(math.radians(16),4,'X')@mathutils.Matrix.Rotation(math.radians(-32),4,'Z')
    e.matrix_world=R@M; bpy.context.view_layer.update()
    Q=np.array([o.matrix_world@v.co for o in ms for v in o.data.vertices]); w=max(Q[:,0].max()-Q[:,0].min(),Q[:,2].max()-Q[:,2].min())
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); cam.data.type='ORTHO'; cam.data.ortho_scale=w*1.1; cam.location=((Q[:,0].max()+Q[:,0].min())/2,-10,(Q[:,2].max()+Q[:,2].min())/2); cam.rotation_euler=(math.pi/2,0,0); s.camera=cam
    for dr,en,col in(((.5,.8,-.6),5,(1,.86,.68)),((-1,.25,-.1),4,(1,.68,.4)),((.9,.3,.5),1.6,(.6,.7,.9))):
        l=bpy.data.lights.new('l','SUN'); l.energy=en; l.color=col; l.angle=.3; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V(dr).to_track_quat('-Z','Y')
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.42,.32,1)
    s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=192; s.view_settings.view_transform='AgX'
    s.render.filepath=f'out/icons/{n}.png'; bpy.ops.render.render(write_still=True)
for a in sys.argv[1:]: n,d=a.split(':'); run(n,d=='1')
