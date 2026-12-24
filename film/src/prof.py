import sys,time
from stagekit import *; from hero import *
mode=sys.argv[1]
sc,R=start(); cycles(sc,(320,134),8); a=Actor('warden',R); hall(R); a.objects(); a.q=WH; a.pose(a.q); a.push(); key_light(sc); camera(sc,(.55,-4.0,.42),(.05,0,1.22),32,2.8,(0,-.2,1.2))
sc.render.filepath='/tmp/fs/prof_'+mode+'.exr'; sc.render.threads_mode='FIXED'; sc.render.threads=1
g=bpy.data.node_groups['Fog']
if mode=='nofog':
    for l in list(g.links):
        if l.to_node.type=='GROUP_OUTPUT': g.links.remove(l)
    gi=[n for n in g.nodes if n.type=='GROUP_INPUT'][0]; go=[n for n in g.nodes if n.type=='GROUP_OUTPUT'][0]; g.links.new(gi.outputs[0],go.inputs[0])
if mode=='nobump':
    for m in bpy.data.materials:
        for n in list(m.node_tree.nodes):
            if n.type=='BUMP': m.node_tree.nodes.remove(n)
if mode=='nohall':
    for n in ('floor','pillar','rubble'): bpy.data.objects[n].hide_render=True
bpy.ops.render.render(); t=time.time(); bpy.ops.render.render(write_still=True); print('RES',mode,'second render',round(time.time()-t,1),flush=True)
