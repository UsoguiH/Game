# usage: props.py name:tris:tex[:axis] ...
import bpy,sys,os,json
def run(name,tris,tex):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f'assets/m/{name}/{name}.gltf')
    ms=[o for o in bpy.data.objects if o.type=='MESH']
    pick={'steel_frame_shelves_01':None,'modular_electricity_poles':None}
    for o in bpy.data.objects: o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0]
    bpy.ops.object.make_single_user(object=True,obdata=True)
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if len(ms)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; o.data.name=name
    for e in [x for x in bpy.data.objects if x!=o]: bpy.data.objects.remove(e)
    n=sum(len(p.vertices)-2 for p in o.data.polygons)
    if n>tris:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=0.0002); bpy.ops.object.mode_set(mode='OBJECT')
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception: pass
        n=sum(len(p.vertices)-2 for p in o.data.polygons)
        m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; bpy.ops.object.modifier_apply(modifier='d')
        bpy.ops.object.shade_smooth_by_angle(angle=0.9)
    for im in bpy.data.images:
        if im.size[0]>tex: im.scale(tex,tex)
    for mt in o.data.materials: 
        if mt and mt.name[:len(name)]!=name: mt.name=name+'_'+mt.name
    bpy.ops.export_scene.gltf(filepath=f'out/props/{name}.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=78,export_yup=True,export_apply=True,export_tangents=False)
    d=o.dimensions; print('OK',name,n,'->',sum(len(p.vertices)-2 for p in o.data.polygons),[round(x,2) for x in d],os.path.getsize(f'out/props/{name}.glb')//1024,'KB',flush=True)
for a in sys.argv[1:]:
    p=a.split(':')
    try: run(p[0],int(p[1]),int(p[2]))
    except Exception as e: print('ERR',p[0],e,flush=True)
