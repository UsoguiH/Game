import bpy,bmesh,numpy as np,math,mathutils,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Vec, Matrix as Mat
A=os.path.abspath('assets/t')+'/'
PARTS=[]
def link(o): bpy.context.scene.collection.objects.link(o); return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def obj(name,V,F,mat,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); me.update()
    o=link(bpy.data.objects.new(name,me)); 
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def mod(o,t,apply=True,**k):
    m=o.modifiers.new(t,t)
    for a,b in k.items(): setattr(m,a,b)
    if apply: act(o); bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def verts(o):
    a=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setv(o,a): o.data.vertices.foreach_set('co',np.asarray(a).ravel()); o.data.update()
def part(o,w,tris,uvs=1): PARTS.append(dict(hi=o,w=w,tris=tris,uvs=uvs)); return o
def join(os,name=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active=os[0]
    if len(os)>1: bpy.ops.object.join()
    if name: os[0].name=name
    return os[0]
def xf(o,m): o.data.transform(m); o.data.update(); return o
def frame(pos,y,z=(0,0,1)):
    y=Vec(y).normalized(); z=Vec(z); x=y.cross(z)
    if x.length<1e-4: x=y.cross(Vec((1,0,0)))
    x.normalize(); z=x.cross(y); m=Mat((x,y,z)).transposed().to_4x4(); m.translation=Vec(pos); return m
def lathe(prof,mat,seg=32,m=None,name='lathe'):
    V=[];F=[]
    for r,y in prof:
        for i in range(seg): a=2*math.pi*i/seg; V.append((r*math.cos(a),y,r*math.sin(a)))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; F.append((j*seg+i,(j+1)*seg+i,(j+1)*seg+k,j*seg+k))
    o=obj(name,V,F,mat); mod(o,'WELD',merge_threshold=1e-5)
    act(o); bpy.ops.object.shade_smooth_by_angle(angle=.7)
    if m is not None: xf(o,m)
    return o
def spline(P,n=8):
    P=[np.array(p,float) for p in P]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; O=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=P[i-1:i+3]; O.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return O+[P[-2]]
def tube(P,r,mat,seg=12,n=8,name='tube'):
    P=spline(P,n) if n>1 else [np.array(p,float) for p in P]; R=r if callable(r) else (lambda t:r); V=[];F=[]; up=None
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9
        if up is None: up=np.cross(t,[0,1,0]) if abs(t[1])<.9 else np.cross(t,[1,0,0])
        up=up-t*np.dot(up,t); up/=np.linalg.norm(up); s=np.cross(t,up); rr=R(i/(len(P)-1))
        for k in range(seg): a=2*math.pi*k/seg; V.append(p+rr*(math.cos(a)*up+math.sin(a)*s))
    for i in range(len(P)-1):
        for k in range(seg): F.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range(len(V)-seg,len(V))))
    return obj(name,V,F,mat)
def box(c,s,mat,bev=.006,m=None,seg=3):
    x,y,z=[q/2 for q in s]; V=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    o=obj('box',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
    mod(o,'BEVEL',width=bev,segments=seg,limit_method='NONE'); act(o); bpy.ops.object.shade_smooth_by_angle(angle=.8)
    if m is not None: xf(o,m)
    return xf(o,Mat.Translation(Vec(c)))
def bvh(os):
    V=[];P=[]
    for o in os:
        k=len(V); V+=[v.co.copy() for v in o.data.vertices]; P+=[[i+k for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V,P)
def strap(P,width,thick,mat,B,axis=None,off=.002,n=10,closed=False,name='strap'):
    """ribbon following a surface. P: guide points; each projected to nearest surface point"""
    P=[np.array(p,float) for p in P]
    if closed: Q=spline(P+[P[0],P[1]],n)[:len(P)*n]
    else: Q=spline(P,n)
    S=[];N=[]
    for q in Q:
        c,nn,_,_=B.find_nearest(Vec(q)); d=np.array(q)-np.array(c); nn=np.array(nn)
        if np.dot(d,nn)<0 and np.linalg.norm(d)>.03: nn=-nn
        S.append(np.array(c)); N.append(nn)
    for _ in range(4):
        N=[N[i]+.8*(N[(i-1)%len(N)] if closed or i>0 else N[i])+.8*(N[(i+1)%len(N)] if closed or i<len(N)-1 else N[i]) for i in range(len(N))]; N=[a/np.linalg.norm(a) for a in N]
        S=[S[i]*.5+.25*(S[(i-1)%len(S)] if closed or i>0 else S[i])+.25*(S[(i+1)%len(S)] if closed or i<len(S)-1 else S[i]) for i in range(len(S))]
    V=[];F=[];L=len(S); sec=[(-.5,0),(-.5,.7),(-.42,1),(.42,1),(.5,.7),(.5,0)]; K=len(sec)
    for i in range(L):
        a=S[(i-1)%L if closed else max(i-1,0)]; b=S[(i+1)%L if closed else min(i+1,L-1)]; t=(b-a)/np.linalg.norm(b-a); s=np.cross(t,N[i]); s/=np.linalg.norm(s)
        for u,h in sec: V.append(S[i]+s*u*width+N[i]*(off+h*thick))
    for i in range(L if closed else L-1):
        j=(i+1)%L
        for k in range(K): F.append((i*K+k,i*K+(k+1)%K,j*K+(k+1)%K,j*K+k))
    if not closed: F+= [tuple(range(K))[::-1],tuple(range((L-1)*K,L*K))]
    o=obj(name,V,F,mat); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=.8)
    return o
def grab(V,F,sel,mat,name):
    f=[a for a in F if sel(a)]; u=sorted({i for a in f for i in a}); r={v:i for i,v in enumerate(u)}
    return obj(name,V[u],[[r[i] for i in a] for a in f],mat),u
def inflate(o,d):
    n=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',n); setv(o,verts(o)+n.reshape(-1,3)*(d if np.isscalar(d) else np.asarray(d)[:,None]))
def noise3(p,s,seed=0):
    from mathutils import noise
    o=Vec((seed*7.1,seed*3.3,seed*1.7)); return np.array([noise.noise(Vec(q)*s+o) for q in p])
def cloth(o,col,pins,shrink=-.12,frames=28,sub=1,smooth=2,quality=6,stiff=8,bend=.3,grav=.6):
    """swell the garment and let it buckle against the body: natural folds"""
    if sub: mod(o,'SUBSURF',levels=sub)
    g=o.vertex_groups.new(name='pin'); P=verts(o)
    for i,p in enumerate(P):
        w=pins(p)
        if w>0: g.add([i],w,'REPLACE')
    for c in col:
        if 'COLLISION' not in [m.type for m in c.modifiers]: c.modifiers.new('col','COLLISION'); c.collision.thickness_outer=.004; c.collision.cloth_friction=20
    s=bpy.context.scene; s.gravity=(0,-9.8*grav,0); s.frame_start=1; s.frame_end=frames
    m=o.modifiers.new('cloth','CLOTH'); c=m.settings; c.quality=quality; c.mass=.35; c.tension_stiffness=c.compression_stiffness=stiff; c.shear_stiffness=stiff*.6; c.bending_stiffness=bend; c.shrink_min=shrink; c.vertex_group_mass='pin'; c.air_damping=3
    m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=False; m.point_cache.frame_end=frames
    for f in range(1,frames+1): s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); old=o.data; o.modifiers.clear(); mt=list(old.materials); o.data=me
    s.frame_set(1); P2=verts(o); bad=~np.isfinite(P2).all(1); 
    d=np.linalg.norm(P2-P,axis=1); print('cloth',o.name,len(P),'move',d.mean().round(4),d.max().round(3),'bad',bad.sum())
    if smooth: mod(o,'SMOOTH',iterations=smooth,factor=.4)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
# ---------- materials
def ramp(nt,inp,a,b,ca=(0,0,0,1),cb=(1,1,1,1)):
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=a; r.color_ramp.elements[1].position=b; r.color_ramp.elements[0].color=ca; r.color_ramp.elements[1].color=cb; nt.links.new(inp,r.inputs[0]); return r.outputs[0]
def mix(nt,f,a,b,mode='MIX'):
    m=nt.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
    for s,v in ((0,f),(6,a),(7,b)):
        if isinstance(v,(int,float)): m.inputs[s].default_value=v
        elif isinstance(v,tuple): m.inputs[s].default_value=(*v,1)[:4]
        else: nt.links.new(v,m.inputs[s])
    return m.outputs[2]
def mat(name,tint=(1,1,1),tex=None,scale=2,rough=.7,metal=0,wear=None,wearr=(.54,.6),dirt=(.02,.014,.01),dirta=.75,bump=.6,blot=None,noise_s=9,pores=0,attr=None,sat=0.,val=1.0,rough2=None,metalwear=None,stretch=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); bs=N.new('ShaderNodeBsdfPrincipled'); em=N.new('ShaderNodeEmission'); em2=N.new('ShaderNodeEmission')
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3 if stretch is None else tuple(scale*s for s in stretch); L.new(tc.outputs['Object'],mp.inputs[0]); H=None
    def img(sfx,cs):
        i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(A+tex+sfx,check_existing=True); i.image.colorspace_settings.name=cs; i.projection='BOX'; i.projection_blend=.25; L.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    if tex:
        hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; L.new(img('_d.jpg','sRGB'),hs.inputs['Color']); c=mix(nt,1.0,hs.outputs[0],tuple(tint),'MULTIPLY')
        ro=ramp(nt,img('_r.jpg','Non-Color'),0,1,(max(0,rough-.35),)*3+(1,),(min(1,rough+.2),)*3+(1,)); H=img('_h.jpg','Non-Color') if os.path.exists(A+tex+'_h.jpg') else None
    else:
        c=mix(nt,1.0,tuple(tint),(1,1,1),'MULTIPLY'); ro=ramp(nt,tc.outputs['Object'],0,1,(rough,)*3+(1,),(rough,)*3+(1,))
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=noise_s; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.62; L.new(tc.outputs['Object'],n.inputs['Vector'])
    if blot: c=mix(nt,ramp(nt,n.outputs[0],.42,.62),c,mix(nt,.75,c,tuple(blot)) )
    if attr:
        for an,colr in attr:
            at=N.new('ShaderNodeAttribute'); at.attribute_name=an; c=mix(nt,at.outputs['Fac'],c,tuple(colr))
    g=N.new('ShaderNodeNewGeometry'); pt=g.outputs['Pointiness']; me=metal
    c=mix(nt,ramp(nt,pt,.40,.495,(dirta,)*3+(1,),(0,0,0,1)),c,tuple(dirt))
    if wear:
        w=N.new('ShaderNodeMath'); w.operation='ADD'; L.new(pt,w.inputs[0]); w2=N.new('ShaderNodeMath'); w2.operation='MULTIPLY_ADD'; L.new(n.outputs[0],w2.inputs[0]); w2.inputs[1].default_value=.12; w2.inputs[2].default_value=-.06; L.new(w2.outputs[0],w.inputs[1]); wf=ramp(nt,w.outputs[0],*wearr); c=mix(nt,wf,c,tuple(wear))
        if metalwear is not None: me=mix(nt,wf,(metal,)*3,(metalwear,)*3)
        if rough2 is not None: ro=mix(nt,wf,ro,(rough2,)*3)
    b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.004; nh=n.outputs[0]
    if pores:
        v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=pores; L.new(tc.outputs['Object'],v.inputs[0]); nh=mix(nt,.5,n.outputs[0],v.outputs[0])
    if H is not None: nh=mix(nt,.75,nh,H)
    L.new(nh,b.inputs['Height']); L.new(b.outputs[0],bs.inputs['Normal'])
    L.new(c,bs.inputs['Base Color']); L.new(ro,bs.inputs['Roughness'])
    if isinstance(me,(int,float)): bs.inputs['Metallic'].default_value=me
    else: L.new(me,bs.inputs['Metallic'])
    L.new(c,em.inputs[0]); cb=N.new('ShaderNodeCombineColor'); cb.inputs[0].default_value=1
    r2=N.new('ShaderNodeSeparateColor'); L.new(ro,r2.inputs[0]); L.new(r2.outputs[0],cb.inputs[1])
    if isinstance(me,(int,float)): cb.inputs[2].default_value=me
    else: s=N.new('ShaderNodeSeparateColor'); L.new(me,s.inputs[0]); L.new(s.outputs[0],cb.inputs[2])
    L.new(cb.outputs[0],em2.inputs[0]); L.new(bs.outputs[0],out.inputs[0]); m['io']=[bs.name,em.name,em2.name,out.name]; return m
def mode(k):
    for m in bpy.data.materials:
        if 'io' in m: 
            io=m['io']; m.node_tree.links.new(m.node_tree.nodes[io[k]].outputs[0],m.node_tree.nodes[io[3]].inputs[0])
# ---------- bake + export
def finish(name,size,wfun,extra,outdir='out/chars'):
    import json,time
    os.makedirs(outdir,exist_ok=True); t0=time.time(); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    los=[]
    for i,p in enumerate(PARTS):
        h=p['hi']; h.modifiers.clear(); lo=h.copy(); lo.data=h.data.copy(); link(lo); lo.name=f'lo{i}'; mod(lo,'TRIANGULATE'); mod(lo,'WELD',merge_threshold=1e-4)
        n=len(lo.data.polygons)
        if n>p['tris']: mod(lo,'DECIMATE',ratio=p['tris']/n,use_symmetry=False)
        lo.data.materials.clear(); p['lo']=lo; los.append(lo); lo.data.polygons.foreach_set('use_smooth',[True]*len(lo.data.polygons))
        try: act(lo); bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception: pass
        if p.get('hard'): act(lo); bpy.ops.object.shade_smooth_by_angle(angle=1.0)
        while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
        lo.data.uv_layers.new(name='uv')
    for p in PARTS:
        if p.get('uvs',1)!=1: setv(p['lo'],verts(p['lo'])*p['uvs'])
    bpy.ops.object.select_all(action='DESELECT')
    for l in los: l.select_set(True)
    bpy.context.view_layer.objects.active=los[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.0025,area_weight=.6); bpy.ops.object.mode_set(mode='OBJECT')
    for p in PARTS:
        if p.get('uvs',1)!=1: setv(p['lo'],verts(p['lo'])/p['uvs'])
    bm=bpy.data.materials.new('bake'); bm.use_nodes=True; tn=bm.node_tree.nodes.new('ShaderNodeTexImage'); bm.node_tree.nodes.active=tn
    for l in los: l.data.materials.append(bm)
    I={}
    s.render.bake.use_selected_to_active=True; s.render.bake.margin=6; s.cycles.samples=2; s.cycles.use_denoising=False
    for k,ty,mo in (('c','EMIT',1),('o','EMIT',2),('n','NORMAL',0)):
        im=bpy.data.images.new(name+k,size,size,alpha=False,float_buffer=False); im.colorspace_settings.name='sRGB' if k=='c' else 'Non-Color'; I[k]=im
        im.generated_color=(.5,.5,1,1) if k=='n' else (.1,.08,.06,1); tn.image=im; mode(mo); s.cycles.samples=4 if k=='n' else 2
        for p in PARTS:
            bpy.ops.object.select_all(action='DESELECT'); p['hi'].hide_render=False; p['hi'].select_set(True); p['lo'].select_set(True); bpy.context.view_layer.objects.active=p['lo']
            for q in PARTS: q['hi'].hide_render=q is not p
            bpy.ops.object.bake(type=ty,use_clear=False,use_selected_to_active=True,cage_extrusion=p.get('cage',.008),max_ray_distance=p.get('cage',.008)*2.5,margin=6)
    print('baked',round(time.time()-t0,1),flush=True)
    for p in PARTS: p['hi'].hide_render=True
    # weights
    for i,p in enumerate(PARTS): p['n']=len(p['lo'].data.vertices)
    order=[p['lo'] for p in PARTS]; pid=np.concatenate([np.full(p['n'],i) for i,p in enumerate(PARTS)])
    j=join(order,'low'); im=bpy.data.images.new(name+'ao',size//2,size//2); im.colorspace_settings.name='Non-Color'; tn.image=im; I['ao']=im; s.cycles.samples=20; act(j)
    s.world=s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance=.35
    bpy.ops.object.bake(type='AO',use_selected_to_active=False,use_clear=True,margin=6)
    from PIL import Image
    def arr(im): a=np.zeros(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); return (np.clip(a.reshape(im.size[1],im.size[0],4)[::-1,:,:3],0,1)*255).astype(np.uint8)
    ao=np.array(Image.fromarray(arr(I['ao'])).resize((size,size),3))[:,:,0]; orm=arr(I['o']); orm[:,:,0]=ao; col=arr(I['c']).astype(float)*(.45+.55*(ao[...,None]/255.)); col=np.clip(col,0,255).astype(np.uint8)
    # images saved bottom-up consistent with glTF uv flip handled below (v'=1-v)
    Image.fromarray(col).save(f'{outdir}/{name}_c.webp',quality=86,method=5); Image.fromarray(orm).save(f'{outdir}/{name}_o.webp',quality=80,method=5); Image.fromarray(arr(I['n'])).save(f'{outdir}/{name}_n.webp',quality=86,method=5)
    me=j.data; me.calc_loop_triangles(); T=me.loop_triangles; nl=len(me.loops)
    co=verts(j); tri=np.zeros(len(T)*3,int); T.foreach_get('loops',tri); lv=np.zeros(nl,int); me.loops.foreach_get('vertex_index',lv); uv=np.zeros(nl*2); me.uv_layers[0].uv.foreach_get('vector',uv); uv=uv.reshape(-1,2)
    no=np.zeros(nl*3); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3)
    W=np.zeros((len(co),wfun.__self__.shape[1] if hasattr(wfun,'__self__') else extra['nb']))
    for i,p in enumerate(PARTS):
        m=pid==i; W[m]=wfun(co[m]) if p['w']=='body' else (p['w'](co[m]) if callable(p['w']) else np.eye(extra['nb'])[extra['bn'].index(p['w'])])
    ix=np.argsort(-W,1)[:,:4]; ww=np.take_along_axis(W,ix,1); ww/=ww.sum(1,keepdims=True)
    key=np.concatenate([lv[tri][:,None],np.round(uv[tri]*8192),np.round(no[tri]*60)],1); u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); L=tri[first]; vi=lv[L]
    P=co[vi].astype('<f4'); NN=no[L].astype('<f4'); UV=uv[L].copy(); UV[:,1]=1-UV[:,1]; idx=inv.ravel().astype('<u2' if len(u)<65536 else '<u4')
    w8=np.round(ww[vi]*255).astype(int); w8[:,0]+=255-w8.sum(1); hd=dict(nv=len(u),ni=len(idx),bones=extra['bn'],**extra['json'])
    blob=P.tobytes()+NN.tobytes()+UV.astype('<f4').tobytes()+ix[vi].astype(np.uint8).tobytes()+w8.astype(np.uint8).tobytes()+idx.astype('<u4').tobytes()
    open(f'{outdir}/{name}.bin','wb').write(blob); json.dump(hd,open(f'{outdir}/{name}.json','w'))
    print('EXPORT',name,'verts',len(u),'tris',len(idx)//3,'KB',len(blob)//1024,round(time.time()-t0,1),flush=True); return j
