"""Puts the fighters, their cloth and weapons into the set and renders. Also: look-test stills."""
from stage import *
from cloth import Panel
GS=(2.35,1.16)     # great sword: broader, longer blade than the original piece
def capsules(M,who):
    p=lambda b:M[b][:3,3]; c=[]; w=who=='king'; ad=lambda a,b,ra,rb: c.append([*a,*b,ra,rb]); up=M['chest'][:3,1]
    ad(p('pelvis')-up*.04,p('chest'),.175 if w else .165,.20 if w else .165); ad(p('chest')+up*.02,p('neck')-up*.10,.225 if w else .185,.215 if w else .165); ad(p('neck')-up*.02,p('head')+M['head'][:3,1]*.12,.13,.13)
    for S in 'LR':
        ad(p('thigh.'+S),p('shin.'+S),.125 if w else .110,.10 if w else .088); ad(p('shin.'+S),p('foot.'+S),.095 if w else .080,.07 if w else .06); ad(p('uarm.'+S),p('farm.'+S),.105 if w else .085,.09 if w else .07); ad(p('farm.'+S),p('hand.'+S),.085 if w else .065,.07 if w else .06); ad(p('foot.'+S),p('toe.'+S),.075,.06)
    ad(p('uarm.L'),p('uarm.R'),.18 if w else .13,.18 if w else .13); return np.array(c)
def panels(who):
    a=np.linspace(0,1,24)[:,None]
    if who=='hero': top=V(.205,.10,1.495)*(1-a)+V(-.155,.245,1.495)*a+V(.03,.085,.035)*np.sin(a*np.pi); return [Panel('cape_h','cape','chest',top,1.22,36,flare=1.85,out=V(.10,.26,0),seed=3,rag=.42,gather=1.38)]
    top=V(.27,.175,1.63)*(1-a)+V(-.27,.175,1.63)*a+V(0,.115,.03)*np.sin(a*np.pi); return [Panel('cape_k','cape','chest',top,1.38,38,flare=1.55,out=V(0,.20,0),seed=1,rag=.30,gather=1.32)]
def swordgeo(m,king=False):
    m=dict(m); P=m['P'].copy(); 
    if king: P[:,1]*=np.where(P[:,1]>.10,.90,.42); P[:,1]+=np.where(P[:,1]>.0,0,0); P[:,0]*=np.where(P[:,1]>.17*.9,1.75,1.05); P[:,2]*=1.25
    else:
        P[:,1]*=np.where(P[:,1]<-.05,.53,1.); k=P[:,1]>.17; P[k,0]*=GS[0]; P[k,1]=.17+(P[k,1]-.17)*GS[1]; P[:,2]*=1.25
    m['P']=P; return m
def capemat(name,col,coarse=26.):
    m=ph('denim_fabric_04',coarse/10,col,.8,1.25,'uv'); m.name=name; b=bsdf(m); b.inputs['Sheen Weight'].default_value=.35; b.inputs['Sheen Roughness'].default_value=.45; b.inputs['Specular IOR Level'].default_value=.25; N=m.node_tree.nodes; L=m.node_tree.links; at=N.new('ShaderNodeAttribute'); at.attribute_name='wear'; sp=N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'],sp.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=16.; n.inputs['Detail'].default_value=6.; uv=N.new('ShaderNodeTexCoord'); L.new(uv.outputs['UV'],n.inputs[0]); gt=N.new('ShaderNodeMath'); gt.operation='SUBTRACT'; L.new(n.outputs[0],gt.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=.62; q.inputs[2].default_value=.16; L.new(sp.outputs[1],q.inputs[0]); L.new(q.outputs[0],gt.inputs[1]); st=N.new('ShaderNodeMath'); st.operation='GREATER_THAN'; st.inputs[1].default_value=0.; L.new(gt.outputs[0],st.inputs[0]); L.new(st.outputs[0],b.inputs['Alpha']); return m
def dark(m,k):
    m=m.copy(); b=bsdf(m); i=b.inputs['Base Color']; L=m.node_tree.links; x=m.node_tree.nodes.new('ShaderNodeVectorMath'); x.operation='SCALE'; x.inputs['Scale'].default_value=k
    if i.links: L.new(i.links[0].from_socket,x.inputs[0]); L.new(x.outputs[0],i)
    else: i.default_value=tuple(c*k for c in i.default_value[:3])+(1,)
    b.inputs['Specular IOR Level'].default_value=.15; return m
class Show:
    def __init__(s,width=1280,spp=16,th=4,cloth_on=True,setup=True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(D2+'/mats.blend') as (a,b): b.materials=a.materials
        sc=bpy.context.scene; s.sc=sc; grp(); fogout(); world(sc); mt={m.name:m for m in bpy.data.materials}; s.mt=mt
        tone(mt['MAT_METAL'],(.40,.44,.42),.45,(.72,.10),.10); tone(mt['MAT_CLOTH'],(.42,.45,.43),.55,(1.,0),.10,160); tone(mt['MAT_SWORD'],(.42,.45,.44),.5,(.75,.05),.06)
        tone(mt['material'],(.80,.86,.82),.5,(.85,.02),.06); [tone(mt[k],(1.05,.98,.78),1.05,(.85,.02),.06) for k in('material_1','material_3')]; tone(mt['material_2'],(.80,.86,.82),.5,(.85,.02),.06); tone(mt['Metal'],(.62,.70,.66),.25,(.95,.05),.06); tone(mt['model_Material_u1_v1'],(.95,.95,.82),.9,(.75,.22),.03); tone(mt['ChainMail'],(.6,.64,.62),.4); tone(mt['Leather'],(.5,.52,.5),.6)
        capeH=capemat('capeH',(.13,.17,.15)); capeK=capemat('capeK',(.30,.31,.17)); eye=emit('eye',(.92,1.,.97),13.); s.eye=eye; s.F={}
        for who in('hero','king'):
            r,d=rigof(who); m=load(who); o=mesh(who,m['P'],m['loops'],m['count'],m['U'],m['M'],[mt[str(x)] for x in m['mats']]); w=swordgeo(load('gsword'),who=='king'); wm=mt['MAT_SWORD']
            if who=='king': wm=mt['MAT_SWORD'].copy(); wm.name='SWORD_K'; mt['SWORD_K']=wm; bsdf(wm).inputs['Emission Color'].default_value=(1.,.70,.34,1); [setattr(n.inputs[7],'default_value',(1.25,1.25,1.1,1)) for n in wm.node_tree.nodes if n.type=='MIX' and not n.inputs[7].links]
            wo=mesh(who+'_w',w['P'],w['loops'],w['count'],w['U'],w['M'],[wm]); bv=None
            f=dict(rig=r,d=d,m=m,o=o,w=wo,wP=w['P'],pan=panels(who),cl=[],mat={'hero':capeH,'king':capeK}[who])
            for p in f['pan']: p.reset(np.stack([np.eye(4)]*len(BONES)),BI); f['cl'].append(s.panelobj(p,f['mat']))
            if who=='hero': dc=DressCloth(d['dress']); f['dress']=dc; o=mesh('dress',dc.P0,np.concatenate(dc.F),np.array([len(q) for q in dc.F]),dc.U,np.zeros(len(dc.F)),[dark(mt[dc.mat],.42)],None); sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=2; f['do']=o; E=((-.0585,-.080,1.698),(.0125,-.080,1.698))
            else:
                E=((-.050,-.108,1.885),(.050,-.108,1.885)); s.shield(f)
            f['eyes']=[]
            for e in E: bpy.ops.mesh.primitive_uv_sphere_add(radius=.013 if who=='hero' else .017,segments=12,ring_count=8); q=bpy.context.object; q.scale=(1.35,.8,.30) if who=='hero' else (1.5,.8,.34); q.data.materials.append(eye); q.visible_shadow=False; f['eyes'].append((q,np.array(e)))
            s.F[who]=f
        if setup: setting()
        for m in bpy.data.materials:
            if m.node_tree: wrap(m)
        s.light(); s.cycles(width,spp,th)
    def shield(s,f):
        fn=D2+'/shield.npz'; D=.74
        if not os.path.exists(fn):
            raw=pickle.load(open(D2+'/shield_raw.pkl','rb')); o=0; P=[];lp=[];ct=[];U=[]
            for _,p,F,u in raw: P.append(p); lp.append(np.concatenate(F)+o); ct+=[len(q) for q in F]; U.append(u); o+=len(p)
            ob=mesh('sh',np.concatenate(P),np.concatenate(lp),np.array(ct),np.concatenate(U),np.zeros(len(ct)),[],None); mo=ob.modifiers.new('d','DECIMATE'); mo.ratio=.16; dg=bpy.context.evaluated_depsgraph_get(); me=ob.evaluated_get(dg).to_mesh(); n=len(me.vertices); X=np.empty(n*3,np.float32); me.vertices.foreach_get('co',X); X=X.reshape(-1,3); l=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',l); c=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',c); uu=np.empty(len(l)*2,np.float32); me.uv_layers[0].uv.foreach_get('vector',uu)
            m_=(X.min(0)+X.max(0))/2; rim=np.median(X[np.linalg.norm(X[:,1:]-m_[1:],axis=1)>.125][:,0]); k=D/.277; Y=np.stack([-(X[:,1]-m_[1]),X[:,2]-m_[2],X[:,0]-rim],1)*k; Y=np.stack([X[:,1]-m_[1],X[:,2]-m_[2],X[:,0]-rim],1)*k; np.savez(fn,P=Y,l=l,c=c,U=uu.reshape(-1,2)); bpy.data.objects.remove(ob); print('shield',len(Y),Y.min(0),Y.max(0))
        z=dict(np.load(fn)); q=z['P']; k_=(np.linalg.norm(q[:,:2],axis=1)<.035)&(q[:,2]>.085); q[k_,2]=.085+(q[k_,2]-.085)*.16      # the long centre spike, cut down to a boss
        f['so']=mesh('shield',z['P'],z['l'],z['c'],z['U'],np.zeros(len(z['c'])),[s.mt['model_Material_u1_v1']],50); f['sP']=z['P']
    def panelobj(s,p,mat):
        P,F,uv,A=p.mesh(3); F=np.asarray(F); o=mesh(p.name,P,F.ravel(),np.full(len(F),4),uv[F.ravel()],np.zeros(len(F)),[mat],None); a=o.data.attributes.new('wear','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',A.astype(np.float32).ravel()); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.005; return o
    def light(s):
        sc=s.sc; s.L=dict(key=area(sc,'key',(3.2,9.5,6.4),(0,0,1.),1500,3.6),rimL=area(sc,'rimL',(-4.2,4.6,3.6),(0,0,1.2),330,1.6),rimR=area(sc,'rimR',(4.4,3.0,2.6),(0,0,1.2),190,1.2),fill=area(sc,'fill',(-3.2,-5.5,3.2),(0,0,1.),42,4.))
        s.LP={s.L['key']:((3.2,9.5,6.4),(0,0,1.)),s.L['rimL']:((-4.2,4.6,3.6),(0,0,1.2)),s.L['rimR']:((4.4,3.0,2.6),(0,0,1.2)),s.L['fill']:((-3.2,-5.5,3.2),(0,0,1.))}
        for i in range(2): d=bpy.data.lights.new(f'fl{i}','POINT'); d.shadow_soft_size=.10; d.energy=0; o=bpy.data.objects.new(f'fl{i}',d); sc.collection.objects.link(o); s.L[f'fl{i}']=o
    def cycles(s,w,spp,th):
        sc=s.sc; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=0; c.transparent_max_bounces=10; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False; r=sc.render; r.resolution_x=w; r.resolution_y=int(round(w*804/1920)); r.resolution_percentage=100; r.threads_mode='FIXED'; r.threads=th; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.fps=24; sc.view_settings.view_transform='Standard'
        vl=sc.view_layers[0]; vl.use_pass_mist=True; sc.world.mist_settings.start=0; sc.world.mist_settings.depth=25; sc.world.mist_settings.falloff='LINEAR'; r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'
    def glow(s,v,k=1.):
        """turn the lit part of the fog (and the back lights) to where this shot needs it"""
        n=nrm(v); g=bpy.data.node_groups['FogColour'].nodes; [setattr(g['glow'].inputs[i],'default_value',n[i]) for i in range(3)]; g['gain'].inputs['Scale'].default_value=.62*k; a=np.arctan2(v[0],v[1])-np.arctan2(.10,1.); c,q=np.cos(a),np.sin(a)
        for o,(L0,A0) in s.LP.items(): L=V(c*L0[0]+q*L0[1],-q*L0[0]+c*L0[1],L0[2])+V(*s.at); T=V(*s.at)+V(0,0,A0[2]); o.location=L; o.rotation_euler=(Vector(T)-Vector(L)).to_track_quat('-Z','Y').to_euler()
    at=(.0,.3,0)
    def cam(s,loc,look,lens,roll=0,fstop=2.,focus=None):
        sc=s.sc
        if sc.camera is None: c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); sc.collection.objects.link(o); sc.camera=o
        import fastview as fv
        L,R=fv.look(loc,look,roll); M=np.eye(4); M[:3,0]=R[0]; M[:3,1]=-R[1]; M[:3,2]=-R[2]; M[:3,3]=L; o=sc.camera; o.matrix_world=Matrix(M.tolist()); c=o.data; c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=lens; c.clip_start=.02; c.clip_end=300; c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=float(R[2]@(np.array(focus if focus is not None else look)-L)); c.dof.aperture_ratio=1.3; s.view=(L,R,lens/36*sc.render.resolution_x)
    def setv(s,o,P,v=None):
        o.data.vertices.foreach_set('co',P.astype(np.float32).ravel())
        if v is not None: a=o.data.attributes.get('velocity') or o.data.attributes.new('velocity','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v.astype(np.float32).ravel())
        o.data.update()
    def put(s,who,M,M0=None,M1=None,k=0.):
        """set the pose; M0,M1 = poses a little before/after, k = 1/(time between) for motion blur"""
        f=s.F[who]; r=f['rig']; S=r.skinmats(M); f['S']=S; f['M']=M; A=[r.skinmats(q) for q in (M0,M1)] if M0 is not None else None
        rg=lambda P,X: P@X[:3,:3].T+X[:3,3]
        s.setv(f['o'],skinV(f['m'],S),(skinV(f['m'],A[1])-skinV(f['m'],A[0]))*k if A else None)
        s.setv(f['w'],rg(f['wP'],M['weapon']),(rg(f['wP'],M1['weapon'])-rg(f['wP'],M0['weapon']))*k if A else None)
        if 'so' in f: s.setv(f['so'],rg(f['sP'],M['shield']),(rg(f['sP'],M1['shield'])-rg(f['sP'],M0['shield']))*k if A else None)
        for o,e in f['eyes']: o.location=Vector(rg(e[None],S[BI['head']])[0]); o.rotation_euler=Matrix(S[BI['head']][:3,:3].tolist()).to_euler()
    def cloths(s,who,X,V0=None):
        f=s.F[who]
        for p,o,x,i in zip(f['pan'],f['cl'],X,range(9)): s.setv(o,p.mesh(3,x)[0],p.mesh(3,V0[i])[0]-p.mesh(3,x)[0] if V0 is not None else None)
        if 'dress' in f: s.setv(f['do'],X[-1],V0[-1]-X[-1] if V0 is not None else None)
    def settle(s,who,M,wind,T=1.6,sub=6):
        f=s.F[who]; S=f['rig'].skinmats(M); caps=capsules(M,who); C=f['pan']+([f['dress']] if 'dress' in f else [])
        for p in f['pan']: p.reset(S,BI)
        if 'dress' in f: f['dress'].reset(S)
        dt=1/24/sub
        for k in range(int(T*24*sub)):
            for p in f['pan']: p.step(p.pins(S,BI),caps,dt,14,wind,k*dt)
            if 'dress' in f: f['dress'].step(S,caps,dt,14,V(*wind)*.25,k*dt)
        s.cloths(who,[c.X for c in C])
    def render(s,out): s.sc.render.filepath=out; bpy.ops.render.render(write_still=True)
