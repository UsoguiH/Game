"""Set, fog, light, materials. The fog lives in every surface shader, so blur and motion treat it exactly."""
from actors import *
import cloth,math
from mathutils import Vector,Matrix
PHD=os.environ.get('POLYHAVEN','/tmp/fs/v3/ph/')
GLOW=V(.10,1.,.155)             # where the light sits behind the fog
FOGV={}
def grp():
    g=bpy.data.node_groups.new('FogColour','ShaderNodeTree'); g.interface.new_socket('dir',in_out='INPUT',socket_type='NodeSocketVector'); g.interface.new_socket('Color',in_out='OUTPUT',socket_type='NodeSocketColor'); N=g.nodes; L=g.links; i=N.new('NodeGroupInput'); o=N.new('NodeGroupOutput')
    def m(op,a,b=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for k,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[k].default_value=v
            else: L.new(v,n.inputs[k])
        return n.outputs[0]
    nz=N.new('ShaderNodeVectorMath'); nz.operation='NORMALIZE'; L.new(i.outputs[0],nz.inputs[0]); gl=N.new('ShaderNodeCombineXYZ'); gl.name='glow'; s=nrm(GLOW); [setattr(gl.inputs[k],'default_value',s[k]) for k in range(3)]
    d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(nz.outputs[0],d.inputs[0]); L.new(gl.outputs[0],d.inputs[1]); c=d.outputs['Value']; x=m('SUBTRACT',c,1.)
    tx=N.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=1.7; tx.inputs['Detail'].default_value=3.; mp=N.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(1.,1.,2.4); L.new(nz.outputs[0],mp.inputs[0]); ad=N.new('ShaderNodeVectorMath'); ad.name='drift'; L.new(mp.outputs[0],ad.inputs[0]); L.new(ad.outputs[0],tx.inputs[0]); w=m('MULTIPLY_ADD',tx.outputs[0],.55,.725)
    a=m('MULTIPLY',m('EXPONENT',m('MULTIPLY',x,16.)),.60); b=m('MULTIPLY',m('EXPONENT',m('MULTIPLY',x,3.4)),.40); s0=m('ADD',m('MULTIPLY',m('ADD',a,b),w),.10); sp=N.new('ShaderNodeSeparateXYZ'); L.new(nz.outputs[0],sp.inputs[0]); lo=N.new('ShaderNodeMapRange'); lo.inputs['From Min'].default_value=-.55; lo.inputs['From Max'].default_value=.08; lo.inputs['To Min'].default_value=.42; L.new(sp.outputs[2],lo.inputs[0]); s1=m('MULTIPLY',s0,lo.outputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.040,.074,.060,1); e[1].position=1.; e[1].color=(.86,1.16,1.0,1)
    for p,cl in ((.22,(.098,.186,.146,1)),(.50,(.27,.49,.385,1)),(.75,(.51,.84,.675,1))): q=e.new(p); q.color=cl
    L.new(s1,r.inputs[0]); gain=N.new('ShaderNodeVectorMath'); gain.operation='SCALE'; gain.name='gain'; gain.inputs['Scale'].default_value=.62; L.new(r.outputs[0],gain.inputs[0]); tint=N.new('ShaderNodeVectorMath'); tint.name='tint'; tint.operation='MULTIPLY'; tint.inputs[1].default_value=(1,1,1); L.new(gain.outputs[0],tint.inputs[0]); L.new(tint.outputs[0],o.inputs[0]); return g
def fogout():
    g=bpy.data.node_groups.new('FogOut','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader'); N=g.nodes; L=g.links; i=N.new('NodeGroupInput'); o=N.new('NodeGroupOutput'); geo=N.new('ShaderNodeNewGeometry'); neg=N.new('ShaderNodeVectorMath'); neg.operation='SCALE'; neg.inputs['Scale'].default_value=-1; L.new(geo.outputs['Incoming'],neg.inputs[0]); fc=N.new('ShaderNodeGroup'); fc.node_tree=bpy.data.node_groups['FogColour']; L.new(neg.outputs[0],fc.inputs[0])
    lp=N.new('ShaderNodeLightPath'); cd=N.new('ShaderNodeCameraData'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sp.inputs[0])
    def m(op,a,b=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for k,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[k].default_value=v
            else: L.new(v,n.inputs[k])
        return n
    sg=N.new('ShaderNodeValue'); sg.name='sigma'; sg.outputs[0].default_value=.030; st=N.new('ShaderNodeValue'); st.name='start'; st.outputs[0].default_value=1.5
    h=m('MULTIPLY_ADD',m('EXPONENT',m('MULTIPLY',sp.outputs[2],-1.6).outputs[0]).outputs[0],.9,1.); d=m('MAXIMUM',m('SUBTRACT',cd.outputs['View Distance'],st.outputs[0]).outputs[0],0.); T=m('EXPONENT',m('MULTIPLY',m('MULTIPLY',d.outputs[0],h.outputs[0]).outputs[0],m('MULTIPLY',sg.outputs[0],-1.).outputs[0]).outputs[0]); f=m('MULTIPLY',m('SUBTRACT',1.,T.outputs[0]).outputs[0],lp.outputs['Is Camera Ray']); em=N.new('ShaderNodeEmission'); L.new(fc.outputs[0],em.inputs[0]); mx=N.new('ShaderNodeMixShader'); L.new(f.outputs[0],mx.inputs[0]); L.new(i.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); return g
def wrap(mat):
    """put the fog in front of whatever this material does"""
    nt=mat.node_tree; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; l=out.inputs['Surface'].links
    if not l or l[0].from_node.name=='fog': return
    s=l[0].from_socket; n=nt.nodes.new('ShaderNodeGroup'); n.name='fog'; n.node_tree=bpy.data.node_groups['FogOut']; nt.links.new(s,n.inputs[0]); nt.links.new(n.outputs[0],out.inputs['Surface'])
def bsdf(m): return [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
def tone(m,mul=(1,1,1),sat=1.,rough=None,detail=.0,scale=60.):
    """re-tone a downloaded material: colour, roughness, and a fine worn surface on top of its own normal map"""
    nt=m.node_tree; b=bsdf(m); N=nt.nodes; L=nt.links; i=b.inputs['Base Color']; hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1.; mu.inputs[7].default_value=(*mul,1)
    if i.links: L.new(i.links[0].from_socket,hs.inputs['Color'])
    else: hs.inputs['Color'].default_value=i.default_value
    L.new(hs.outputs[0],mu.inputs[6]); at=N.new('ShaderNodeAttribute'); at.attribute_name='rest'; nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9.; nz.inputs['Detail'].default_value=3.5; nz.inputs['Roughness'].default_value=.62; L.new(at.outputs['Vector'],nz.inputs[0]); gr=N.new('ShaderNodeMapRange'); gr.inputs[1].default_value=.38; gr.inputs[2].default_value=.60; gr.inputs[3].default_value=.42; L.new(nz.outputs[0],gr.inputs[0]); m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=1.; L.new(mu.outputs[2],m2.inputs[6]); L.new(gr.outputs[0],m2.inputs[7]); L.new(m2.outputs[2],i)
    r=b.inputs['Roughness']; ra=N.new('ShaderNodeMath'); ra.operation='MULTIPLY_ADD'; ra.inputs[1].default_value=rough[0] if rough else 1.; ra.inputs[2].default_value=rough[1] if rough else 0.
    if r.links: L.new(r.links[0].from_socket,ra.inputs[0])
    else: ra.inputs[0].default_value=r.default_value
    cl=N.new('ShaderNodeMath'); cl.operation='ADD'; cl.use_clamp=True; L.new(ra.outputs[0],cl.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=-.22; q.inputs[2].default_value=.12; L.new(nz.outputs[0],q.inputs[0]); L.new(q.outputs[0],cl.inputs[1]); L.new(cl.outputs[0],r)
    if detail:
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale; n2.inputs['Detail'].default_value=2.; L.new(at.outputs['Vector'],n2.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=detail; bp.inputs['Distance'].default_value=.004; L.new(n2.outputs[0],bp.inputs['Height']); ni=b.inputs['Normal']
        if ni.links: L.new(ni.links[0].from_socket,bp.inputs['Normal'])
        L.new(bp.outputs[0],ni)
def ph(name,scale,col=(1,1,1),bump=1.,rough=1.,coord='obj',disp=0.,sat=1.):
    """box-projected Poly Haven texture"""
    m=bpy.data.materials.new(name+str(scale)); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=bsdf(m); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
    if coord=='uv': L.new(tc.outputs['UV'],mp.inputs[0])
    else: g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],mp.inputs[0])
    def im(k,cs):
        p=[PHD+f'{name}/{k}.{e}' for e in('jpg','png') if os.path.exists(PHD+f'{name}/{k}.{e}')][0]; n=N.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(p); n.image.colorspace_settings.name=cs; L.new(mp.outputs[0],n.inputs[0])
        if coord!='uv': n.projection='BOX'; n.projection_blend=.25
        return n.outputs[0]
    mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[7].default_value=(*col,1); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L.new(im('Diffuse','sRGB'),hs.inputs['Color']); L.new(hs.outputs[0],mu.inputs[6]); L.new(mu.outputs[2],b.inputs['Base Color']); r=N.new('ShaderNodeMath'); r.operation='MULTIPLY'; r.inputs[1].default_value=rough; L.new(im('Rough','Non-Color'),r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
    h=im('Displacement','Non-Color'); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05/scale; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def emit(name,col,k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=bsdf(m); b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=k; return m
def gltf(n):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PHD+f'{n}/{n}.gltf'); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in old and o.type=='MESH']
def quad(name,P,F,mat,sm=False):
    me=bpy.data.meshes.new(name); me.from_pydata(P,[],F); me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); sm and me.shade_smooth(); return o
def world(sc,k=1.15):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; bg=N['Background']; g=N.new('ShaderNodeNewGeometry'); neg=N.new('ShaderNodeVectorMath'); neg.operation='SCALE'; neg.inputs['Scale'].default_value=-1; L.new(g.outputs['Incoming'],neg.inputs[0]); fc=N.new('ShaderNodeGroup'); fc.node_tree=bpy.data.node_groups['FogColour']; L.new(neg.outputs[0],fc.inputs[0]); L.new(fc.outputs[0],bg.inputs[0]); lp=N.new('ShaderNodeLightPath'); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=k; mr.inputs[4].default_value=1.; mr.name='wk'; L.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); L.new(mr.outputs[0],bg.inputs[1]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=256
def area(sc,nm,loc,at,e,size,col=(.80,1.,.89)):
    d=bpy.data.lights.new(nm,'AREA'); d.energy=e; d.size=size; d.color=col; o=bpy.data.objects.new(nm,d); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; sc.collection.objects.link(o); return o
def setting(seed=3):
    """broken hall: uneven ground, boulders, tall shafts in the fog, two flights of steps as in the game"""
    g=np.random.default_rng(seed); gm=ph('dark_rock_02',.38,(.62,.72,.67),1.,.72,sat=.25); rm=ph('rock_face_03',.22,(.30,.36,.33),1.,1.,sat=.15); O=[]
    n=220; x=np.linspace(-1,1,n); X,Y=np.meshgrid(np.sign(x)*np.abs(x)**1.7*26,np.sign(x)*np.abs(x)**1.7*26+6,indexing='ij'); P=np.stack([X,Y,0*X],-1); r=np.hypot(X,Y); h=.10*N0(P*.33,1.,3)+.035*N1(P*1.4,1.,3); Z=h*smooth(.6,3.4,r)*1.6+.10*np.maximum(0,r-5)**.85*(.5+.5*N2(P*.21,1.,2))-.012; P[...,2]=Z; idx=np.arange(n*n).reshape(n,n); F=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); O.append(quad('ground',P.reshape(-1,3).tolist(),F.tolist(),gm,True)); hz=lambda a,b: float(Z[np.abs(X[:,0]-a).argmin(),np.abs(Y[0]-b).argmin()])
    src=[o for k in ('namaqualand_boulder_04','rock_07','rock_09','moon_rock_03','namaqualand_boulders_01') for o in gltf(k)]
    for o in src:
        for m in o.data.materials: tone(m,(.40,.46,.43),.35)
        o.hide_render=True
    size=[max(o.dimensions) for o in src]; sc=bpy.context.scene
    def rock(p,s): i=g.integers(len(src)); o=bpy.data.objects.new('rk',src[i].data); sc.collection.objects.link(o); k=s/max(size[i],1e-3); o.scale=(k,k*g.uniform(.8,1.2),k*g.uniform(.7,1.1)); o.rotation_euler=(g.uniform(-.3,.3),g.uniform(-.3,.3),g.uniform(0,6.3)); o.location=(p[0],p[1],p[2]); return o
    for i in range(900):
        a=g.uniform(0,2*np.pi); d=1.9+8*g.random()**1.4; q=(d*np.cos(a)+.1,d*np.sin(a)); s=g.uniform(.025,.13)*(1+1.8*(g.random()<.10))*(1+.12*d); rock((*q,hz(*q)-s*.12),s)
    for q,s in (((-3.4,3.2),1.5),((-4.6,1.0),1.2),((4.2,3.6),1.7),((5.2,.6),1.3),((-2.2,6.2),1.3),((2.6,7.2),1.6),((-6.5,6),2.6),((7,7),2.8)): rock((*q,hz(*q)-s*.15),s)
    for q,k,rz in(((.55,5.75,.30),2.5,.4),((1.5,6.3,.1),2.2,1.7),((-.5,6.5,.0),2.0,2.6)): o=bpy.data.objects.new('ledge',src[0].data); sc.collection.objects.link(o); e=k/max(size[0],1e-3); o.scale=(e,e,e*1.25); o.rotation_euler=(0,0,rz); o.location=q
    def shaft(x,y,w,H,lean,br,sd):
        n,m=72,110; t=np.linspace(0,1,m); a=np.linspace(0,2*np.pi,n,endpoint=False); A,T=np.meshgrid(a,t,indexing='ij'); sq=1/np.maximum(np.abs(np.cos(A)),np.abs(np.sin(A)))**.92; R=w*sq*(1-.45*T)*(1+.32*np.exp(-T*H/.5)); q=np.stack([np.cos(A)*R,np.sin(A)*R,T*H],-1); nn=N0(q*.55+sd,1.,4)[...,None]; R2=1+.055*nn[...,0]+.022*N1(q*2.2+sd,1.,3); q[...,:2]*=R2[...,None]; q[...,2]=np.minimum(q[...,2],H*(br+(1-br)*np.clip(.5+.55*np.cos(A-sd),0,1))); q[...,0]+=2.6*lean*q[...,2]; q+=V(x,y,-.3); ix=np.arange(n*m).reshape(n,m); F=np.stack([ix,np.roll(ix,-1,0)],-1); F=np.stack([F[:,:-1,0],F[:,:-1,1],F[:,1:,1],F[:,1:,0]],-1).reshape(-1,4); return quad('shaft',q.reshape(-1,3).tolist(),F.tolist(),rm,True)
    for i,(x,y,w,H,l,b) in enumerate(((-6.2,8.5,1.0,22,.03,1),(6.8,9.5,1.15,24,-.04,1),(-9.5,14,1.3,26,.05,1),(2.2,24,1.3,13,.05,.6),(10.5,16,1.4,26,-.05,1),(-4.8,21,1.2,15,-.06,.6),(-14,22,1.7,30,.02,1),(16,24,1.8,30,-.02,1),(-1.6,33,1.5,20,.02,.7),(7.5,30,1.6,22,.03,.8),(-7.8,-3.5,1.1,22,.02,1),(8.4,-2.5,1.1,22,-.03,1))): shaft(x,y,w,H,l,b,i*3.1)
    # steps, curving up into the fog on both sides
    P=[];F=[]
    for sd in(-1,1):
        for k in range(15):
            r0=8.8-.06*k; a0,a1=(math.radians(18),math.radians(64)); cx,cy=(sd*-1.2,1.); z=.17*(k+1); rin=5.6+.36*k; m=14; b=len(P)
            for j in range(m+1):
                a=a0+(a1-a0)*j/m; w=.02*float(N0(V(k*3.1,j*.7,sd),1.)); c,s=math.cos(a)*sd,math.sin(a)
                P+= [(cx+c*(rin+w),cy+s*(rin+w),z-.20),(cx+c*(rin+w),cy+s*(rin+w),z+w*.6),(cx+c*(rin+.40),cy+s*(rin+.40),z+w*.4)]
            for j in range(m): q=b+3*j; F+=[(q,q+3,q+4,q+1),(q+1,q+4,q+5,q+2)]
    st=quad('steps',P,F,rm); bv=st.modifiers.new('b','BEVEL'); bv.width=.018; bv.segments=2; return O
class DressCloth:
    """the torn mail skirt as a cloth net: pinned at the belt, free below"""
    def __init__(s,dress):
        P,F,U,mt=dress; s.P0=P.copy(); s.F=F; s.U=U; s.mat=mt; E={}
        def ad(a,b,k):
            k0=(min(a,b),max(a,b)); E[k0]=max(E.get(k0,0),k)
        nb={}
        for f in F:
            for i in range(len(f)): a,b=f[i],f[(i+1)%len(f)]; ad(a,b,1.); nb.setdefault(a,set()).add(b); nb.setdefault(b,set()).add(a)
            if len(f)==4: ad(f[0],f[2],.45); ad(f[1],f[3],.45)
        for a,n in nb.items():
            for b in n:
                for c in nb[b]:
                    if c!=a and (min(a,c),max(a,c)) not in E:
                        u,v=nrm(P[b]-P[a]),nrm(P[c]-P[b])
                        if u@v>.8: ad(a,c,.22)
        s.C=np.array(list(E)); s.K=np.array(list(E.values())); g=np.random.default_rng(0).permutation(len(s.C)); s.C,s.K=s.C[g],s.K[g]; s.L=np.linalg.norm(P[s.C[:,0]]-P[s.C[:,1]],axis=1); s.pin=P[:,2]>.93; s.inv=np.where(s.pin,0.,1.)
    def world(s,S): M=S[BI['pelvis']]; return s.P0@M[:3,:3].T+M[:3,3]
    def reset(s,S): s.X=s.world(S).astype(float); s.Xp=s.X.copy()
    def step(s,S,caps,dt,it,wind,t):
        s.X[s.pin]=s.world(S)[s.pin]; q=s.X; n=np.stack([N0(q*1.6+V(t*1.7,t*.6,9),1.),N1(q*1.6+V(t*1.5,9,t*.5),1.),N2(q*1.4+V(t*1.3,0,9),1.)*.3],1); W=np.asarray(wind)*(1+n[:,:1])+n*np.linalg.norm(wind)*.6; cloth._step(s.X,s.Xp,s.inv,s.C,s.L,s.K,caps,len(s.X),dt,it,W,0,.98,.012)
