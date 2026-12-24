import sys,time
from stagekit import *; from hero import *
mode=sys.argv[1]
sc,R=start(); cycles(sc,(320,134),1); a=Actor('warden',R); hall(R); a.objects(); a.pose(WH); a.push(); key_light(sc); camera(sc,(.55,-4.0,.42),(.05,0,1.22),32,2.8,(0,-.2,1.2)); sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.cycles.use_adaptive_sampling=False
if mode=='orphan':   # keep only the bump height input simple
    pass
if mode=='noshell':
    g=bpy.data.node_groups['Fog']
    for n in list(g.nodes):
        if n.type=='TEX_NOISE': g.nodes.remove(n)
if mode=='grpbump':
    for m in bpy.data.materials:
        for n in list(m.node_tree.nodes):
            if n.type=='BUMP' and m.name in('floor','pillar','rubble'): m.node_tree.nodes.remove(n)
if mode=='world': 
    nt=sc.world.node_tree
    for n in list(nt.nodes):
        if n.type=='TEX_NOISE': nt.nodes.remove(n)
if mode=='fewmat': [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.users==0]
if mode=='flat':
    for o in bpy.data.objects:
        if o.type=='MESH':
            for i in range(len(o.data.materials)): o.data.materials[i]=R['black']
    [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.users==0]
for s in (1,4):
    sc.cycles.samples=s; t=time.time(); bpy.ops.render.render(); print('RES',mode,s,'spp',round(time.time()-t,1),flush=True)
