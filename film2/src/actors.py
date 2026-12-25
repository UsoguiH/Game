"""The fighters inside Blender: meshes with per-corner uvs, posed by our own rig."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/../../film/src']
import numpy as np,bpy,pickle
from util import *; from skel import BONES,BI; from rig import *
D2=os.path.join(HERE,'..','data')
class B: pass
def rigof(name):
    d=pickle.load(open(f'{D2}/{name}.pkl','rb')); b=B(); b.J=d['J']; b.rest=d['rest']; b.palm=d['palm']; r=Rig(b,'reed' if name=='hero' else 'warden'); return r,d
def load(name): z=np.load(f'{D2}/{name}.npz'); return {k:z[k] for k in z.files}
def mesh(name,P,loops,count,U,M,mats,angle=42):
    me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops.astype(np.int32)); me.polygons.add(len(count)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(count)[:-1]]).astype(np.int32))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',np.asarray(M,np.int32)); me.update(calc_edges=True); uv=me.uv_layers.new(name='UVMap'); uv.uv.foreach_set('vector',np.asarray(U,np.float32).ravel()); me.shade_smooth()
    if angle: me.set_sharp_from_angle(angle=np.radians(angle))
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(P,np.float32).ravel()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def skinV(m,S):
    P=np.c_[m['P'],np.ones(len(m['P']),np.float32)]; A=np.einsum('nk,nkij->nij',m['WW'],S[m['WI']][:,:,:3]); return np.einsum('nij,nj->ni',A,P)
