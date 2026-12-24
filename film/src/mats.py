"""Cycles materials. Every material ends in the same analytic fog, evaluated per camera sample, so it is exact through
defocus and motion blur and adds no noise. Flashes scatter in the fog through the closed-form airlight integral."""
import bpy,numpy as np,os
from util import *
TEX=DATA+'/tex/'
class S:
    """socket wrapper with arithmetic"""
    def __init__(s,nt,k): s.nt=nt; s.k=k
    def m(s,op,*o,clamp=False):
        n=s.nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,x in enumerate((s,)+o): lk(s.nt,x,n.inputs[i])
        return S(s.nt,n.outputs[0])
    def __add__(s,o): return s.m('ADD',o)
    __radd__=__add__
    def __mul__(s,o): return s.m('MULTIPLY',o)
    __rmul__=__mul__
    def __sub__(s,o): return s.m('SUBTRACT',o)
    def __rsub__(s,o): return const(s.nt,o).m('SUBTRACT',s)
    def __truediv__(s,o): return s.m('DIVIDE',o)
    def __rtruediv__(s,o): return const(s.nt,o).m('DIVIDE',s)
    def __neg__(s): return s*-1.
    def __pow__(s,o): return s.m('POWER',o)
    def exp(s): return s.m('EXPONENT')
    def abs(s): return s.m('ABSOLUTE')
    def sat(s): return s.m('ADD',0.,clamp=True)
    def max(s,o): return s.m('MAXIMUM',o)
    def min(s,o): return s.m('MINIMUM',o)
    def sstep(s,a,b):
        n=s.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; lk(s.nt,s,n.inputs[0]); lk(s.nt,a,n.inputs[1]); lk(s.nt,b,n.inputs[2]); return S(s.nt,n.outputs[0])
class Vv:
    def __init__(s,nt,k): s.nt=nt; s.k=k
    def v(s,op,o=None,scale=None,out=0):
        n=s.nt.nodes.new('ShaderNodeVectorMath'); n.operation=op; lk(s.nt,s,n.inputs[0])
        if o is not None: lk(s.nt,o,n.inputs[1])
        if scale is not None: lk(s.nt,scale,n.inputs['Scale'])
        return (S if out==1 else Vv)(s.nt,n.outputs[out])
    def __add__(s,o): return s.v('ADD',o)
    def __sub__(s,o): return s.v('SUBTRACT',o)
    def __mul__(s,o): return s.v('SCALE',scale=o) if not isinstance(o,(Vv,tuple)) else s.v('MULTIPLY',o)
    def dot(s,o): return s.v('DOT_PRODUCT',o,out=1)
    def len(s): return s.v('LENGTH',out=1)
    def norm(s): return s.v('NORMALIZE')
    def xyz(s): n=s.nt.nodes.new('ShaderNodeSeparateXYZ'); lk(s.nt,s,n.inputs[0]); return [S(s.nt,n.outputs[i]) for i in range(3)]
def lk(nt,x,inp):
    if isinstance(x,(S,Vv)): nt.links.new(x.k,inp)
    elif isinstance(x,(tuple,list,np.ndarray)): 
        x=tuple(float(a) for a in x); inp.default_value=x if len(inp.default_value)==len(x) else (*x,1.)
    else: inp.default_value=float(x) if not hasattr(inp.default_value,'__len__') else (float(x),)*3+((1.,) if len(inp.default_value)==4 else ())
def const(nt,x): n=nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value=float(x); return S(nt,n.outputs[0])
def val(nt,name,x=0.): n=nt.nodes.new('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=float(x); return S(nt,n.outputs[0])
def vec(nt,name,x=(0,0,0)): 
    n=nt.nodes.new('ShaderNodeCombineXYZ'); n.name=name
    for i in range(3): n.inputs[i].default_value=float(x[i])
    return Vv(nt,n.outputs[0])
def comb(nt,x,y,z):
    n=nt.nodes.new('ShaderNodeCombineXYZ'); [lk(nt,q,n.inputs[i]) for i,q in enumerate((x,y,z))]; return Vv(nt,n.outputs[0])
def noise(nt,p,scale,detail=2.,rough=.5,dist=0.,color=False):
    n=nt.nodes.new('ShaderNodeTexNoise'); lk(nt,p,n.inputs['Vector']); lk(nt,scale,n.inputs['Scale']); lk(nt,detail,n.inputs['Detail']); lk(nt,rough,n.inputs['Roughness']); lk(nt,dist,n.inputs['Distortion']); return (Vv(nt,n.outputs[1]) if color else S(nt,n.outputs[0]))
def attr(nt,name,vecq=True,typ='GEOMETRY'):
    n=nt.nodes.new('ShaderNodeAttribute'); n.attribute_name=name; n.attribute_type=typ; return Vv(nt,n.outputs['Vector']) if vecq else S(nt,n.outputs['Fac'])
_img={}
FOG=True   # off for the fighters' own pass: their fog is added in compositing from the depth
def image(nt,name,uv,nc=True,color=False):
    n=nt.nodes.new('ShaderNodeTexImage'); 
    if name not in _img: _img[name]=bpy.data.images.load(TEX+name+'.jpg')
    im=_img[name]; im.colorspace_settings.name='Non-Color' if nc else 'sRGB'; n.image=im; lk(nt,uv,n.inputs[0])
    if color: return Vv(nt,n.outputs[0])
    b=nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(n.outputs[0],b.inputs[0]); return S(nt,b.outputs[0])
def mixc(nt,f,a,b):
    n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; lk(nt,f,n.inputs[0]); lk(nt,a,n.inputs[6]); lk(nt,b,n.inputs[7]); return Vv(nt,n.outputs[2])
def lerp(a,b,f): return a+(b-a)*f
def geom(nt,o): n=nt.nodes.new('ShaderNodeNewGeometry'); return n.outputs[o]
# --------------------------------------------------------------------- fog
WIN=(0.,33.,11.5)
def fog_group():
    g=bpy.data.node_groups.new('Fog','ShaderNodeTree'); g.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    gi=g.nodes.new('NodeGroupInput'); go=g.nodes.new('NodeGroupOutput'); nt=g
    cd=g.nodes.new('ShaderNodeCameraData'); D=S(nt,cd.outputs['View Distance']); P=Vv(nt,geom(nt,'Position')); I=Vv(nt,geom(nt,'Incoming')); d=I*-1.; C=P+I*D
    sig=val(nt,'sigma',.055); hz=val(nt,'mist',.8); hh=.9; t=val(nt,'time',0.); gain=val(nt,'gain',1.)
    z0=C.xyz()[2]; z1=P.xyz()[2]; dz=z1-z0; safe=dz.abs().max(.02)*(dz.sstep(-.0001,.0001)*2.-1.); avg=((z0.max(0.)*(-1/hh)).exp()-(z1.max(0.)*(-1/hh)).exp())*hh/safe
    Df=(D-val(nt,'clear',3.2)).max(0.)+D.min(3.2)*.10; tau=sig*Df*(1.+hz*avg.sat()); T=(-tau).exp()
    # directional brightness of the fog: the window is the source
    v=(vec(nt,'win',WIN)-C).norm(); mu=d.dot(v).max(0.); up=d.xyz()[2]
    b=val(nt,'amb',.115)+(mu**3.)*val(nt,'g1',.20)+(mu**14.)*val(nt,'g2',.26)+(mu**70.)*val(nt,'g3',.22); b=b*lerp(const(nt,.62),const(nt,1.18),up.sstep(-.30,.45))
    # five shells of drifting density and radiating shafts
    dirs=[2.4,5.5,10.,17.,27.]; acc=None; prev=0.; W=vec(nt,'win2',WIN)
    for i,di in enumerate(dirs):
        nx=(dirs[i+1]+di)/2 if i<4 else 45.; w=(sig*-prev).exp()-(sig*-nx).exp(); prev=nx
        p=C+d*di; dr=comb(nt,t*(.10+.03*i),t*.05,t*-.03); n=noise(nt,(p+dr)*(1.,1.,1.7),.21+.03*i,2.5,.55); q=p-W; qx,qy,qz=q.xyz(); ph=qx/(qy.abs()+3.); el=qz/(qy.abs()+3.)
        sh=noise(nt,comb(nt,ph*3.4+t*.012,el*.55,i*.35),2.6,1.5,.5)
        md=(n-.5)*val(nt,'nz%d'%i,1.5)+(sh-.5)*val(nt,'sh%d'%i,1.9); mask=(D-di).sstep(-.6-di*.12,.8+di*.12); e=w*mask*md; acc=e if acc is None else acc+e
    amt=((1.-T)+acc).max(0.)
    lo=(.118,.222,.162); hi=(.68,1.0,.83); warm=val(nt,'warm',0.)
    col=mixc(nt,(b*1.35).sat(),mixc(nt,.5,lo,(.42,.78,.59)),hi); col=mixc(nt,warm,col,(1.25,.86,.46))
    L=col*(b*amt*gain)
    # flashes: single scattering from two animated point sources
    for k in (0,1):
        F=vec(nt,'fp%d'%k,(0,0,1.5))-C; t0=F.dot(d); h=((F-d*t0).len()**2.+.018)**.5; at=((D-t0)/h).m('ARCTANGENT')+(t0/h).m('ARCTANGENT'); air=at/h*sig*((t0.max(0.)*sig*-1.).exp()); L=L+vec(nt,'fc%d'%k,(0,0,0))*air
    em=nt.nodes.new('ShaderNodeEmission'); lk(nt,L,em.inputs[0]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); 
    lp=nt.nodes.new('ShaderNodeLightPath'); cam=S(nt,lp.outputs['Is Camera Ray'])
    # surface*T + fog  (black mix keeps energy right)
    hold=nt.nodes.new('ShaderNodeEmission'); hold.inputs[1].default_value=0.; mx=nt.nodes.new('ShaderNodeMixShader'); lk(nt,lerp(const(nt,1.),T,cam),mx.inputs[0]); nt.links.new(hold.outputs[0],mx.inputs[1]); nt.links.new(gi.outputs[0],mx.inputs[2])
    lk(nt,cam,em.inputs[1]); ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(mx.outputs[0],ad.inputs[0]); nt.links.new(em.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],go.inputs[0]); return g
def new(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt
def finish(nt,sh,alpha=None):
    o=nt.nodes.new('ShaderNodeOutputMaterial'); r=sh
    if FOG: f=nt.nodes.new('ShaderNodeGroup'); f.node_tree=bpy.data.node_groups['Fog']; nt.links.new(sh,f.inputs[0]); r=f.outputs[0]
    if alpha is not None: t=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeMixShader'); lk(nt,alpha,x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(r,x.inputs[2]); r=x.outputs[0]
    nt.links.new(r,o.inputs[0])
def pbr(nt,col,rough,metal=0.,bump=None,bd=.002,spec=.5,sheen=0.,emis=None,alpha=None,sub=None,coat=0.):
    b=nt.nodes.new('ShaderNodeBsdfPrincipled'); lk(nt,col,b.inputs['Base Color']); lk(nt,rough,b.inputs['Roughness']); lk(nt,metal,b.inputs['Metallic']); lk(nt,spec,b.inputs['Specular IOR Level'])
    if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.5
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.25
    if bump is not None: n=nt.nodes.new('ShaderNodeBump'); n.inputs['Distance'].default_value=bd; lk(nt,bump,n.inputs['Height']); nt.links.new(n.outputs[0],b.inputs['Normal'])
    if emis is not None: lk(nt,emis,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.
    finish(nt,b.outputs[0],alpha); return b
def scratches(nt,p):
    a=None
    for k,(ax,s) in enumerate((((1,.03,.25),170.),((.04,1,.3),150.),((.5,.55,.05),210.))):
        q=p*ax; n=noise(nt,q,s,1.,.5); m=n.sstep(.66,.74); a=m if a is None else a.max(m)
    return a
def common(nt): 
    A=attr(nt,'A').xyz(); uv=attr(nt,'uvm'); r=attr(nt,'rest'); return A[0],A[1],A[2],uv,r
def ornament(nt,r,w,c):
    B=attr(nt,'B').xyz(); q=noise(nt,r,17.,1.,.3)*7.; fr=(q-q.m('FLOOR')-.5).abs(); line=fr.sstep(.40,.47); zone=B[1].sstep(.018,.024)*B[1].sstep(.085,.060); return B[0],line*zone
def build_all():
    fog_group(); R={}
    def white():
        m,nt=new('white'); w,c,rn,uv,r=common(nt); tr,eng=ornament(nt,r,w,c); paint=image(nt,'rusty_metal_04_diff',uv*1.7); n1=noise(nt,r,7.,4.,.6); n2=noise(nt,r,48.,3.,.6); sc=scratches(nt,r)
        chip=(w*.62+(n1-.5)*1.25+(n2-.5)*.75+(paint-.35)*.35).sstep(.33,.40); chip=chip.max(sc*.75*n1.sstep(.42,.6))
        dirt=(c*.8+(noise(nt,r,3.,5.,.65)-.5)*2.0+(noise(nt,r,14.,4.,.65)-.5)*.9+(.55-r.xyz()[2]).max(0.)*.7-.10+(n2-.5)*.5).sstep(-.30,.62); drip=noise(nt,r*(26.,26.,2.2),1.,3.,.6).sstep(.45,.8)
        dirt=(dirt+drip*.42).sat(); col=mixc(nt,dirt,(.33,.325,.28),(.030,.027,.021)); col=mixc(nt,rn*.40,col,(.16,.16,.138));  iron=mixc(nt,n2,(.045,.045,.045),(.13,.10,.075)); col=mixc(nt,chip,col,iron)
        gm=(tr*(1.15-n1.sstep(.50,.72)*.9-n2.sstep(.58,.75)*.7)).sat(); gc=mixc(nt,(c*.6+(n1-.4)*1.3).sat(),(.25,.175,.068),(.040,.028,.014)); col=mixc(nt,gm,col,gc)
        h=(1.-chip)*.6+n2*.35+sc*-.35+paint*.25; pbr(nt,col,lerp(lerp(lerp(.34+n2*.22,.62,dirt),const(nt,.38)+n1*.25,chip),.36+n2*.2,gm),chip.max(gm)*.88,h,.0012); return m
    def metal(name,a,b,ro,bright=(.5,.5,.48)):
        m,nt=new(name); w,c,rn,uv,r=common(nt); n1=noise(nt,r,9.,5.,.62); n2=noise(nt,r,70.,3.,.6); sc=scratches(nt,r); rust=image(nt,'rusty_metal_02_diff',uv*2.3)
        col=mixc(nt,n1.sstep(.35,.7),a,b); grime=(c*.9+(n1-.5)*1.1).sstep(.1,.8); col=mixc(nt,grime,col,tuple(np.array(a)*.25)); ew=(w*.8+(n2-.5)*.9+sc*.35-.18).sstep(.25,.6); col=mixc(nt,ew,col,bright)
        pbr(nt,col,(lerp(ro+(n2-.5)*.35+(rust-.4)*.25,const(nt,.75),grime*.7)-ew*.10).max(.16),1.-grime*.6,n2*.5+rust*.4-sc*.5,.0009); return m
    def leather(name,a,b,ro,scale=3.,sheen=.0,gold=False):
        m,nt=new(name); w,c,rn,uv,r=common(nt); tr,eng=ornament(nt,r,w,c); lt=image(nt,'brown_leather_disp',uv*scale); n1=noise(nt,r,14.,4.,.6); n2=noise(nt,r,60.,2.,.5); ew=(w*.9+(n1-.5)*1.2+(n2-.5)*.5-.1).sstep(.35,.75)
        col=mixc(nt,(rn*.7+n1*.5-.2).sat(),a,b); col=mixc(nt,ew,col,tuple(np.array(b)*2.6+.012)); col=mixc(nt,(c*.8+(n1-.5)*.6).sstep(.2,1.),col,tuple(np.array(a)*.3)); gm=(tr*(1.1-n1.sstep(.42,.64)*.95-n2.sstep(.55,.72)*.7)).sat(); col=mixc(nt,gm,col,mixc(nt,(c*.6+(n1-.4)*1.2).sat(),(.21,.148,.060),(.034,.024,.013))); pbr(nt,col,lerp(ro+(n1-.5)*.35-ew*.08+(rn-.5)*.10,.36,gm),gm*.9,lt*.9+n1*.8-eng*.9,.0016,spec=.45); return m
    def cloth(name,a,b,scale=5.,sheen=.25,alpha=False,quilt=False):
        m,nt=new(name); w,c,rn,uv,r=common(nt); li=image(nt,'rough_linen_disp',uv*scale); n1=noise(nt,r,5.,5.,.65); n2=noise(nt,r,38.,3.,.6); col=mixc(nt,(n1*1.6-.4+(n2-.5)*.6).sat(),a,b); col=mixc(nt,(c*.8+w*.0+(n1-.5)*.8).sstep(.3,1.),col,tuple(np.array(a)*.35))
        h=li*.35+n2*.5+noise(nt,r*(1.,1.,.35),22.,3.,.6)*1.4
        al=None
        if quilt: u=uv.xyz(); h=h+(((u[0]+u[1])*52.).m('SINE').abs()**.5+((u[0]-u[1])*52.).m('SINE').abs()**.5)*1.6
        if alpha: # tarnished thread along the border
            col=mixc(nt,w*(1.15-n1.sstep(.45,.65)*.8),col,(.17,.125,.058))
        if alpha: # torn hem: c carries distance-to-edge damage
            al=1.-(c+(noise(nt,uv*(1.,.35,1.),26.,4.,.7)-.5)*.95+(noise(nt,uv,9.,2.,.5)-.5)*.5).sstep(.70,.74)
        pbr(nt,col,.85,0.,h,.0022,spec=.25,sheen=sheen,alpha=al); return m
    def mail():
        m,nt=new('mail'); w,c,rn,uv,r=common(nt); u=uv.xyz(); k=128.; x=u[0]*k*2*np.pi/2; y=u[1]*k*2*np.pi/2; a=((x.m('SINE')*y.m('SINE')).abs()); ring=(a-.42).abs().sstep(.34,.05); n1=noise(nt,r,8.,4.,.6)
        pbr(nt,mixc(nt,ring,(.006,.006,.006),mixc(nt,n1,(.05,.048,.045),(.16,.15,.14))),.42+(n1-.5)*.3,ring,ring,.0025); return m
    def stone(name,floor=False,rub=False):
        m,nt=new(name); A=attr(nt,'A').xyz(); uv=attr(nt,'uvm'); P=Vv(nt,geom(nt,'Position')); n1=noise(nt,P,.55,5.,.6); n2=noise(nt,P,6.,4.,.6); 
        if floor:
            t1=image(nt,'dirty_concrete_diff',uv*.62); d1=image(nt,'rock_boulder_dry_disp',uv*.8); cr=image(nt,'cracked_concrete_disp',uv*.5); deb=image(nt,'concrete_debris_disp',uv*1.25); dc=image(nt,'concrete_debris_diff',uv*1.25)
            wet=(A[0]+(n2-.5)*.7-A[1]*.2).sstep(.42,.62); dust=(n1*1.2+(n2-.5)*.7+A[1]*.35).sstep(.52,.80)*(1.-wet)
            v=(t1*.55+.10)*lerp(const(nt,.72),const(nt,1.15),A[2]); col=mixc(nt,dust,mixc(nt,v.sat(),(.030,.031,.028),(.34,.34,.30)),mixc(nt,dc.sat(),(.05,.05,.042),(.42,.41,.36))); col=mixc(nt,A[1]*.85,col,(.008,.008,.007)); col=mixc(nt,wet*.72,col,(.010,.012,.011))
            grit=noise(nt,P,1.7,6.,.68); col=mixc(nt,(grit*1.5-.32+(n1-.5)*.9).sat(),mixc(nt,.88,col,(.012,.013,.012)),mixc(nt,.60,col,(.030,.032,.029))); h=lerp(d1*.8+cr*.8+n2*.25,deb*1.6,dust)*(1.-wet*.93); pbr(nt,col,lerp(.72-t1*.18,const(nt,.07)+n2*.10,wet),0.,h,.011,spec=.5)
        else:
            q=.45 if not rub else .9; t1=image(nt,'quarry_wall_diff' if not rub else 'rock_boulder_dry_diff',uv*q); d1=image(nt,'quarry_wall_disp' if not rub else 'rock_boulder_dry_disp',uv*q); d2=image(nt,'rock_boulder_dry_disp',uv*.33)
            v=t1*.8+(n1-.5)*.35+(A[2]-.5)*.16; col=mixc(nt,v.sat(),(.026,.027,.024),(.40,.40,.355)); col=mixc(nt,A[1]*.6,col,(.012,.012,.011)); em=None
            if name=='pillar':   # ember cracks deep in a few piers
                vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; w3=noise(nt,P,1.3,3.,.6,color=True); lk(nt,P+(w3*(.9)),vo.inputs['Vector']); vo.inputs['Scale'].default_value=1.25; ck=S(nt,vo.outputs[0]).sstep(.028,.004)
                patch=noise(nt,P*(1.,1.,.55),.33,2.,.5).sstep(.60,.70); px,py,pz=P.xyz(); em=vec(nt,'ember',(.95,.10,.045))*(ck*patch*pz.sstep(.6,2.)*pz.sstep(13.,8.)*py.sstep(30.,27.))
            pbr(nt,col,.80-t1*.15,0.,d1+d2*1.5+n2*.3,.03 if not rub else .02,emis=em)
        return m
    def flat(name,col,ro,metal=0.): m,nt=new(name); pbr(nt,col,ro,metal); return m
    R['white']=white(); R['iron']=metal('iron',(.075,.075,.075),(.15,.125,.10),.46); R['blade']=metal('blade',(.17,.175,.175),(.33,.34,.33),.34,(.78,.79,.76)); R['gold']=metal('gold',(.075,.050,.020),(.20,.140,.058),.42,(.46,.34,.15))
    R['leather']=leather('leather',(.030,.019,.012),(.060,.038,.024),.55); R['scale']=leather('scale',(.012,.0115,.011),(.034,.031,.028),.43,4.); R['mask']=leather('mask',(.012,.012,.012),(.022,.021,.020),.55); R['glove']=leather('glove',(.016,.013,.010),(.030,.024,.018),.6); R['boot']=leather('boot',(.018,.014,.011),(.036,.028,.021),.55); R['wrap']=leather('wrap',(.020,.013,.008),(.045,.028,.017),.6,8.)
    R['cloth']=cloth('cloth',(.016,.018,.017),(.040,.043,.040)); R['hood']=cloth('hood',(.018,.022,.019),(.046,.053,.046)); R['quilt']=cloth('quilt',(.045,.038,.028),(.105,.092,.070),quilt=True); R['cape']=cloth('cape',(.060,.075,.058),(.150,.178,.140),alpha=True,sheen=.35); R['strip']=cloth('strip',(.016,.019,.017),(.046,.052,.046),alpha=True)
    R['mail']=mail(); R['black']=flat('black',(.002,.002,.002),.9); 
    m,nt=new('skin'); w,c,rn,uv,r=common(nt); n1=noise(nt,r,30.,4.,.6); pbr(nt,mixc(nt,n1,(.150,.105,.080),(.235,.165,.125)),.52,0.,noise(nt,r,420.,2.,.6),.0004); R['skin']=m
    m,nt=new('wood'); w,c,rn,uv,r=common(nt); u=uv.xyz(); g=image(nt,'dark_wood_diff',comb(nt,u[1]*.9,u[0]*4.,0.)); pbr(nt,mixc(nt,g*1.6,(.012,.008,.005),(.075,.045,.026)),.40+g*.3,0.,g,.001); R['wood']=m
    m,nt=new('eye'); pbr(nt,(.80,.83,.80),.10,0.,emis=(.55,.66,.60)); R['eye']=m
    R['floor']=stone('floor',True); R['pillar']=stone('pillar'); R['rubble']=stone('rubble',rub=True)
    m,nt=new('dome'); h=nt.nodes.new('ShaderNodeEmission'); h.inputs[1].default_value=0; finish(nt,h.outputs[0]); R['dome']=m
    # effects
    m,nt=new('spark'); A=attr(nt,'A').xyz(); e=nt.nodes.new('ShaderNodeEmission'); lk(nt,mixc(nt,A[0],(1.,.22,.035),(1.,.80,.50)),e.inputs[0]); lk(nt,A[1],e.inputs[1]); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0]); R['spark']=m
    m,nt=new('ash'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.012,.012,.011,1); finish(nt,d.outputs[0]); R['ash']=m
    # dust card: soft noise-shaped puff, lit by fog colour
    m,nt=new('dust'); A=attr(nt,'A').xyz(); uv=attr(nt,'uvm'); u=uv.xyz(); rr=((u[0]*u[0]+u[1]*u[1])**.5); rs=attr(nt,'rest'); n=noise(nt,comb(nt,u[0],u[1],A[2]*37.)+rs*.0,1.5,5.,.62); al=((1.-rr).sat()**1.3*(n-.30).max(0.)*2.6*A[0]).sat()
    e=nt.nodes.new('ShaderNodeEmission'); lk(nt,vec(nt,'dcol',(.16,.27,.20))*(.75+n*.6)*(.6+A[1]),e.inputs[0]); t=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeMixShader'); lk(nt,al,x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(x.outputs[0],o.inputs[0]); R['dust']=m
    # blade trail
    m,nt=new('trail'); A=attr(nt,'A').xyz(); e=nt.nodes.new('ShaderNodeEmission'); lk(nt,vec(nt,'tcol',(1.,.62,.22))*(A[0]),e.inputs[0]); t=nt.nodes.new('ShaderNodeBsdfTransparent'); a=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(e.outputs[0],a.inputs[0]); nt.links.new(t.outputs[0],a.inputs[1]); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0],o.inputs[0]); R['trail']=m
    for m in bpy.data.materials: m.cycles.emission_sampling='NONE'   # fog glow is not a light source
    return R
def world(sc):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); tc=nt.nodes.new('ShaderNodeTexCoord'); d=Vv(nt,tc.outputs['Generated']); x,y,z=d.xyz(); k=d.dot((0.,.86,.51)).max(0.)
    band=noise(nt,comb(nt,x/(y.abs()+.25),z*.25,0.),2.2,2.,.5).sstep(.36,.62); b=.055+(k**3.)*1.7*lerp(const(nt,.45),const(nt,1.25),band)+z.max(0.)*.30+(k**14.)*2.2; b=b*z.sstep(-.12,.10)
    e=nt.nodes.new('ShaderNodeBackground'); lk(nt,mixc(nt,(b*.6).sat(),(.50,.84,.66),(.78,1.,.88)),e.inputs[0]); lk(nt,b*val(nt,'str',1.),e.inputs[1]); o=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(e.outputs[0],o.inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512; return w
def setv(name,x):
    """set a named fog/world parameter"""
    for g in [bpy.data.node_groups['Fog']]:
        n=g.nodes.get(name)
        if n is None: raise KeyError(name)
        if n.type=='VALUE': n.outputs[0].default_value=float(x)
        else:
            for i in range(3): n.inputs[i].default_value=float(x[i])
