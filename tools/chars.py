import sys,bpy,math,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True)
import mh,prev; from kit import *; from scipy.spatial import cKDTree
WHO=sys.argv[1]; FAST='fast' in sys.argv; P='macrodetails/'; E='expression/units/caucasian/'; Bv,F,GR=mh.base()
SCALE=.1
if WHO in('player','civ'):
    T={P+'caucasian-male-young':1,P+'universal-male-young-averagemuscle-averageweight':.35,P+'universal-male-young-maxmuscle-averageweight':.65,P+'proportions/male-young-averagemuscle-averageweight-idealproportions':.6}
else:
    k={'scrapper':1,'tinker':.75,'brute':1.1}[WHO]
    T={P+'caucasian-male-old':1,P+'universal-male-young-maxmuscle-'+('maxweight' if WHO=='brute' else 'averageweight'):.7,P+'universal-male-old-maxmuscle-averageweight':.3,
     'nose/nose-hump-incr':1.3,'nose/nose-point-down':1.1,'nose/nose-scale-depth-incr':1.3*k,'nose/nose-scale-vert-incr':.8,'nose/nose-flaring-incr':1.6,'nose/nose-scale-horiz-incr':1.5,
     'mouth/mouth-scale-horiz-incr':2.4,'chin/chin-prominent-incr':1.2,'chin/chin-triangle':.8,'chin/chin-prognathism-incr':1.2,'cheek/*-cheek-bones-incr':1.8,'cheek/*-cheek-inner-decr':1.2,
     'eyebrows/eyebrows-angle-down':1.6,'eyebrows/eyebrows-trans-forward':1.0,'eyebrows/eyebrows-trans-up':.7,'eyes/*-eye-scale-incr':2.2,E+'eye-@-opened-up':1.3,'head/head-age-incr':1.3,'forehead/forehead-trans-backward':1.2,'head/head-scale-vert-decr':1.5,'head/head-scale-horiz-incr':.9,
     E+'mouth-open':{'scrapper':1.1,'tinker':.35,'brute':.7}[WHO],E+'mouth-upward-retraction':1.1,E+'mouth-retraction':.9,E+'mouth-depression':.7,E+'nose-compression':1.2,E+'eyebrows-@-down':.35,
     'armslegs/*-upperarm-muscle-incr':1.3,'armslegs/*-lowerarm-muscle-incr':1.5,'armslegs/*-upperarm-shoulder-muscle-incr':1,'armslegs/*-lowerleg-muscle-incr':1,'armslegs/*-upperleg-muscle-incr':1}
V=mh.shape(T); G={'.L':mh.curl(V,'.L',1 if WHO in('player','civ') else .5),'.R':mh.curl(V,'.R',1)}; J=mh.joints(V); WB=mh.weights()
if WHO not in('player','civ'):
    big=1.18 if WHO=='brute' else 1
    V,J=mh.propor(V,J,G,{'head':1.55/big,'neck':[1.3,1,1.3],'hand':1.45,'foot':[1.35,1.1,1.35],'toe':[1.35,1.1,1.45],'foarm':1.2,'uparm':1.1*big,'shoulder':1.1,'shin':[1.2,.62,1.2],'thigh':[1.12,.74,1.12],'spine3':[1.12,1,1.12],'spine2':[1.05*big,.92,1.05*big],'spine1':[1.05*big,.9,1.05*big]},
      {'shin':[1,.74,1],'foot':[1,.62,1],'uparm':1.12,'foarm':1.12,'hand':1.12,'neck':[1,.93,1],'spine2':.9,'spine3':.92})
Vm=V*SCALE; bodyF=[f for f,g in zip(F,GR) if g=='body']; bi=np.unique(np.concatenate([np.array(f) for f in bodyF])); fl=Vm[bi][:,1].min(); Vm[:,1]-=fl
for b in J: J[b]=J[b]*SCALE-np.array([0,fl,0])
for g in G.values(): g['pos']=g['pos']*SCALE-np.array([0,fl,0])
dom=np.array(WB.argmax(1)); BI={b:i for i,b in enumerate(mh.BN)}; kd=cKDTree(Vm[bi]); H=Vm[bi][:,1].max(); print('height',H)
def wfun(p):
    d,i=kd.query(p,k=6); w=1/(d+.004)**2; w/=w.sum(1,keepdims=True); return (WB[bi][i]*w[...,None]).sum(1)
def isb(f,*names): 
    return any(mh.BN[dom[f[0]]].split('.')[0]==n for n in names)
def ysel(f): return Vm[f].mean(0)
tights=[f for f,g in zip(F,GR) if g=='helper-tights']
full,_=grab(Vm,bodyF,lambda f:True,None,'fullbody'); full.hide_render=True; BB=bvh([full])
col,_=grab(Vm,tights,lambda f:True,None,'collider'); inflate(col,-.004); col.hide_render=True
# materials
leather=mat('leather',(.30,.17,.095),'fabric_leather_01',5,.55,wear=(.20,.12,.07),wearr=(.53,.62),blot=(.045,.026,.016),bump=.5,val=1.5)
leatherD=mat('leatherD',(.11,.072,.052),'fabric_leather_02',5,.5,wear=(.21,.135,.085),wearr=(.535,.62),blot=(.025,.018,.014),bump=.5,val=1.6)
brown=mat('brown',(.36,.185,.09),'brown_leather',4,.5,wear=(.34,.2,.11),wearr=(.53,.6),blot=(.07,.035,.018),bump=.4,val=1.5)
cloth_red=mat('red',(.27,.055,.036),'rough_linen',5,.9,blot=(.13,.03,.022),bump=.5,val=1.4,wear=(.29,.10,.065),wearr=(.55,.68))
khaki=mat('khaki',(.23,.17,.105),'rough_linen',5,.92,blot=(.09,.066,.043),bump=.5,val=1.4,wear=(.27,.21,.14),wearr=(.55,.68))
canvas=mat('canvas',(.36,.285,.19),'hessian_230',3,.95,blot=(.15,.11,.07),bump=.5,val=1.3)
wrap=mat('wrap',(.42,.33,.22),'rough_linen',7,.95,blot=(.17,.115,.07),bump=.7,val=1.3)
brass=mat('brass',(.52,.30,.125),None,4,.38,1,wear=(.95,.62,.30),wearr=(.52,.58),blot=(.17,.12,.075),dirta=.95,bump=.25,rough2=.22,noise_s=14)
steel=mat('steel',(.42,.40,.37),'rusty_metal_02',3,.42,1,wear=(.75,.72,.66),wearr=(.52,.58),blot=(.17,.10,.06),bump=.3,val=1.3,rough2=.25)
patina=mat('patina',(.13,.20,.215),None,4,.55,.35,wear=(.62,.42,.24),wearr=(.515,.565),blot=(.20,.115,.06),dirta=.95,bump=.45,rough2=.3,metalwear=1,noise_s=11)
rust=mat('rust',(.33,.17,.09),'rusty_metal_02',3,.7,.6,wear=(.6,.42,.27),wearr=(.52,.58),blot=(.10,.05,.03),bump=.5,val=1.3)
glassm=mat('glass',(.02,.028,.028),None,1,.07,.2,dirta=0,bump=0)
def ring(c,r,h,n=14,ax=(0,1,0),tw=0):
    m=frame(c,ax); return [np.array(m@Vec((r*math.cos(a),0,h*math.sin(a)))) for a in np.linspace(0,2*math.pi,n,endpoint=False)+tw]
def limb_ring(b,t,n=10,r=.12):
    a,c=J[b],J[{'uparm':'foarm','foarm':'hand','thigh':'shin','shin':'foot'}[b.split('.')[0]]+b[-2:]]; ax=c-a; return ring(a+ax*t,r,r,n,ax),ax/np.linalg.norm(ax)
def buckle(p,n,t,s,m): 
    return box((0,0,0),(s*1.25,s,.006),m,.002,frame(p,np.cross(n,t),n))
def closest(p):
    c,n,_,_=BC.find_nearest(Vec(p)); return np.array(c),np.array(n)
def rivets(pts,r,m,B):
    o=[]
    for p in pts:
        c,n,_,_=B.find_nearest(Vec(p)); o.append(lathe([(0,r*.7),(r*.6,r*.55),(r,0),(r,-r*.4)],m,10,frame(np.array(c),n)))
    return o
def wraps(b,t0,t1,turns,w,m,B,thick=.004):
    a=J[b]; c=J[{'foarm':'hand','shin':'foot'}[b.split('.')[0]]+b[-2:]]; ax=c-a; pts=[]
    fr=frame((0,0,0),ax)
    for i in range(turns*8+1): 
        q=i/(turns*8); an=2*math.pi*turns*q; pts.append(a+ax*(t0+(t1-t0)*q+.015*math.sin(an*1.7))+np.array(fr@Vec((.09*math.cos(an),0,.09*math.sin(an)))))
    return strap(pts,w,thick,m,B,n=4,off=.001)
if WHO=='player':
    skin=mat('skin',(.42,.25,.165),None,1,.5,blot=(.33,.17,.11),dirta=.5,bump=.15,pores=500,noise_s=14)
    hd,_=grab(Vm,bodyF,lambda f:isb(f,'head','neck') and ysel(f)[1]>J['neck'][1]-.02,skin,'headm'); mod(hd,'SUBSURF',levels=1); part(hd,'body',1500)
    nk=J['neck'];hj=J['head']
    # trousers
    wy=J['spine1'][1]; ky=J['shin.L'][1]; ay=J['foot.L'][1]; wr=lambda p:min(np.linalg.norm(p-J['hand.L']),np.linalg.norm(p-J['hand.R']))
    tr,_=grab(Vm,tights,lambda f:ysel(f)[1]<wy+.10 and ysel(f)[1]>ay+.13 and abs(ysel(f)[0])<.42 and isb(f,'hips','thigh','shin','spine1','spine2'),khaki,'trousers'); inflate(tr,.012)
    cloth(tr,[col],lambda p:1 if p[1]>wy+.05 or p[1]<ay+.18 else 0,-.16,26,1); mod(tr,'SUBSURF',levels=1); part(tr,'body',2000)
    # jacket
    ja,_=grab(Vm,tights,lambda f:ysel(f)[1]>wy-.07 and isb(f,'hips','spine1','spine2','spine3','shoulder','uparm','foarm','neck') and ysel(f)[1]<nk[1]+.015 and wr(ysel(f))>.035,leather,'jacket'); inflate(ja,.017)
    hem=lambda p:1 if (abs(p[0])<.25 and abs(p[1]-wy)<.03) or wr(p)<.075 or (p[1]>nk[1]-.03 and abs(p[0])<.1) else 0
    cloth(ja,[col],hem,-.13,26,1,stiff=14,bend=1.2); mod(ja,'SUBSURF',levels=1); part(ja,'body',3400)
    BC=bvh([ja,tr,hd]); O=[]
    # yoke, harness, belts
    s3=J['spine3']; zc=s3[2]; sh=J['uparm.L']; 
    for sx in(1,-1): O.append(strap([(sx*.10,wy+.02,zc+.2),(sx*.12,s3[1]+.12,zc+.25),(sx*.115,nk[1]-.03,zc+.10),(sx*.11,nk[1]-.05,zc-.12),(sx*.05,s3[1]+.13,zc-.25),(-sx*.07,wy+.03,zc-.25)],.034,.004,brown,BC))
    O.append(strap([(.0,s3[1]+.30,zc-.2),(.0,s3[1]+.15,zc-.2),(0,s3[1]-.02,zc-.2)],.028,.003,brown,BC))
    O.append(strap([(-.19,s3[1]+.24,zc-.16),(-.07,s3[1]+.245,zc-.2),(.07,s3[1]+.245,zc-.2),(.19,s3[1]+.24,zc-.16)],.05,.004,leatherD,BC))
    for y,w,m in ((wy+.005,.052,brown),(wy-.05,.03,leatherD)): O.append(strap(ring((0,y,zc+.02),.26,.24,14),w,.005,m,BC,closed=True,n=6))
    for sd in('.L','.R'):
        for t,w in((.42,.02),(.8,.024)): r,_=limb_ring('foarm'+sd,t); O.append(strap(r,w,.004,leatherD,BC,closed=True,n=5))
        r,_=limb_ring('uparm'+sd,.45); O.append(strap(r,.03,.003,brown,BC,closed=True,n=5))
        r,_=limb_ring('thigh'+sd,.42,r=.14); O.append(strap(r,.03,.004,brown,BC,closed=True,n=5))
    part(join(O,'straps'),'body',2600)
    M=[]
    for p,t in (((0,wy+.005,zc+.3),(1,0,0)),((.06,s3[1]+.14,zc-.3),(.3,1,0)),((-.06,s3[1]+.14,zc-.3),(-.3,1,0)),((.12,s3[1]+.08,zc+.3),(0,1,0)),((-.12,s3[1]+.08,zc+.3),(0,1,0))):
        c,n=closest(p); M.append(buckle(c+n*.007,n,np.array(t,float),.036,brass))
    part(join(M,'buckles'),'body',260)
    # pouches & bedroll
    c,n=closest((.2,wy-.03,zc-.05)); part(join([box((0,0,0),(.05,.10,.085),brown,.014,frame(c+n*.035,(0,1,0),(0,0,1))),box((0,0,0),(.058,.035,.09),leatherD,.01,frame(c+n*.038+np.array([0,.035,0]),(0,1,0)))]),'hips',340)
    c,n=closest((-.1,wy-.01,zc-.3)); part(join([box((0,0,0),(.095,.085,.05),leatherD,.014,frame(c+n*.034,(0,1,0),n)),box((0,0,0),(.10,.03,.056),brown,.01,frame(c+n*.036+np.array([0,.03,0]),(0,1,0),n))]),'hips',340)
    # boots, gloves
    for sd in('.L','.R'):
        s=1 if sd=='.L' else -1
        bo,_=grab(Vm,bodyF,lambda f:isb(f,'foot','toe','shin') and np.sign(ysel(f)[0])==s and ysel(f)[1]<ay+.24,leatherD,'boot'); inflate(bo,.011); act(bo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.fill_holes(sides=0); bpy.ops.object.mode_set(mode='OBJECT'); mod(bo,'REMESH',mode='VOXEL',voxel_size=.007); mod(bo,'SMOOTH',iterations=26,factor=.5); inflate(bo,.007)
        p=verts(bo); p[:,1]=np.maximum(p[:,1],.0); low=p[:,1]<.028; setv(bo,p); k=noise3(p*np.array([6,34,6]),1.,3); k[p[:,1]<ay+.02]*=.25; inflate(bo,k*.007); part(bo,'body',800)
        fc=J['foot'+sd]; tc_=J['toe'+sd]; m_=(fc+tc_)/2; q=verts(bo); q=q[q[:,1]<.03]; ce=(q.min(0)+q.max(0))/2; h=(q.max(0)-q.min(0))/2
        so=obj('sole',[(ce[0]+h[0]*1.05*np.sign(math.cos(a))*abs(math.cos(a))**.7*(1 if math.sin(a)>0 else .8),y,ce[2]+h[2]*1.05*math.sin(a)) for y in(0,.022) for a in np.linspace(0,2*math.pi,28,endpoint=False)],[(i,(i+1)%28,28+(i+1)%28,28+i) for i in range(28)]+[tuple(range(28,56))[::-1],tuple(range(28))],leatherD); part(so,'body',120)
        r,_=limb_ring('shin'+sd,.62,r=.1); BO=bvh([bo]); part(join([strap(r,.026,.004,brown,BO,closed=True,n=5),strap(limb_ring('shin'+sd,.80,r=.1)[0],.022,.004,brown,BO,closed=True,n=5)]),'body',300)
        gl,_=grab(Vm,bodyF,lambda f:isb(f,'hand','foarm') and np.sign(ysel(f)[0])==s and np.linalg.norm(ysel(f)-J['foarm'+sd])>.62*np.linalg.norm(J['hand'+sd]-J['foarm'+sd])+0 and np.dot(ysel(f)-J['foarm'+sd],J['hand'+sd]-J['foarm'+sd])>0,brown,'glove'); inflate(gl,.0045); mod(gl,'SUBSURF',levels=1); part(gl,'body',900)
        r,_=limb_ring('foarm'+sd,.93); part(strap(r,.05,.007,leatherD,bvh([gl]),closed=True,n=6),'body',180)
    # cap with ear flaps, goggles
    top=Vm[bi][:,1].max(); hc=np.array([0,hj[1]+.075,hj[2]+.005]); eye=(mh.jpos(V,'joint-l-eye') if 0 else None)
    ey=np.mean(Vm[np.unique(np.concatenate([np.array(f) for f,g in zip(F,GR) if g=='helper-l-eye']))],0)
    cap,_=grab(Vm,bodyF,lambda f:isb(f,'head') and (ysel(f)[1]>ey[1]+.035 or (ysel(f)[2]<ey[2]-.075 and ysel(f)[1]>hj[1]-.03)),leatherD,'cap')
    mod(cap,'SUBSURF',levels=1); mod(cap,'SMOOTH',iterations=14,factor=.5); inflate(cap,.014); mod(cap,'SOLIDIFY',thickness=.007,offset=0); mod(cap,'SUBSURF',levels=1); part(cap,'head',900)
    BK=bvh([cap]); Q=[strap([(0,ey[1]+.05,ey[2]+.05),(0,top+.03,hj[2]+.05),(0,top+.03,hj[2]-.04),(0,ey[1]+.02,hj[2]-.13),(0,hj[1]+.0,hj[2]-.11)],.022,.004,brown,BK)]
    for sx in(1,-1): Q.append(strap([(sx*.045,ey[1]+.05,ey[2]+.05),(sx*.055,top,hj[2]+.05),(sx*.055,top,hj[2]-.05),(sx*.05,ey[1]+.02,hj[2]-.13),(sx*.04,hj[1],hj[2]-.11)],.008,.003,brown,BK))
    Q.append(strap(ring((0,ey[1]+.012,hj[2]+.01),.13,.16,14,ax=(0,1,-.12)),.026,.005,brown,bvh([cap,hd]),closed=True,n=6,off=.004)); part(join(Q),'head',620)
    gg=[]
    for sx in(1,-1):
        c=np.array([sx*abs(ey[0])*1.05,ey[1],ey[2]+.022]); fr=frame(c,(sx*.22,0,1),(0,1,0)); gg+=[lathe([(.034,-.024),(.036,0),(.034,.012),(.030,.014),(.028,.008)],brass,24,fr),lathe([(.029,.008),(.02,.011),(0,.013)],glassm,20,fr)]
    gg.append(box((0,ey[1],ey[2]+.03),(.022,.008,.008),brass,.002)); part(join(gg),'head',520)
    # scarf coils (covers mouth line)
    sc=[]
    for i,(y,r,rr,ti) in enumerate(((nk[1]+.015,.092,.033,.15),(nk[1]+.05,.084,.029,-.12),(nk[1]-.006,.108,.028,.3))):
        pts=ring((0,y,nk[2]+.022),r*1.0,r*1.14,12,ax=(0,1,ti)); pts=[p+np.array([0,.012*math.sin(k*2.3+i),0]) for k,p in enumerate(pts)]; sc.append(tube(pts+[pts[0]],lambda t,rr=rr,i=i:rr*(1+.13*math.sin(t*23+i)),cloth_red,14,6))
    s=join(sc); mod(s,'REMESH',mode='VOXEL',voxel_size=.006); mod(s,'SMOOTH',iterations=3,factor=.5); p=verts(s); an=np.arctan2(p[:,0],p[:,2]); inflate(s,.005*np.sin(an*6+p[:,1]*95+noise3(p,10)*4)+.004*noise3(p,26)); mod(s,'SMOOTH',iterations=4,factor=.5); part(s,'body',1500)
    extra_json=dict(eye=ey.tolist())
elif WHO=='civ':
    skin=mat('skin',(.33,.20,.13),None,1,.55,blot=(.24,.13,.085),dirta=.6,bump=.2,pores=400,noise_s=14)
    wy=J['spine1'][1]; ky=J['shin.L'][1]; ay=J['foot.L'][1]; nk=J['neck']; hj=J['head']; s3=J['spine3']; zc=s3[2]; wr=lambda p:min(np.linalg.norm(p-J['hand.L']),np.linalg.norm(p-J['hand.R']))
    hd,_=grab(Vm,bodyF,lambda f:isb(f,'head','neck','hand') and (isb(f,'hand') or ysel(f)[1]>nk[1]-.02),skin,'headm'); part(hd,'body',1300,1.3)
    robe=mat('robe',(.30,.27,.23),'rough_linen',5,.95,blot=(.14,.12,.10),bump=.6,val=1.4,wear=(.40,.36,.3),wearr=(.55,.68)); dark=mat('dark',(.13,.115,.10),'hessian_230',4,.95,blot=(.06,.05,.045),bump=.6,val=1.4)
    sk,_=grab(Vm,[f for f,g in zip(F,GR) if g=='helper-skirt'],lambda f:ysel(f)[1]>ay+.16,robe,'skirt'); inflate(sk,.012); top_=verts(sk)[:,1].max(); cloth(sk,[col],lambda p:1 if p[1]>top_-.05 else 0,-.12,26,1,stiff=5,bend=.4); mod(sk,'SOLIDIFY',thickness=.01); mod(sk,'SUBSURF',levels=1); part(sk,'body',900)
    tr,_=grab(Vm,tights,lambda f:ysel(f)[1]<ky+.05 and ysel(f)[1]>ay+.03 and isb(f,'shin','thigh'),dark,'trousers'); inflate(tr,.012); part(tr,'body',260)
    ja,_=grab(Vm,tights,lambda f:ysel(f)[1]>wy-.09 and isb(f,'hips','spine1','spine2','spine3','shoulder','uparm','foarm','neck') and ysel(f)[1]<nk[1]+.015 and wr(ysel(f))>.02,robe,'jacket'); inflate(ja,.022)
    cloth(ja,[col],lambda p:1 if (abs(p[0])<.25 and abs(p[1]-wy)<.03) or wr(p)<.06 or p[1]>nk[1]-.03 else 0,-.18,26,1); mod(ja,'SUBSURF',levels=1); part(ja,'body',1300); BC=bvh([ja,sk])
    part(join([strap(ring((0,wy-.01,zc+.02),.26,.24,14),.06,.006,leather,BC,closed=True,n=6),strap([(.17,wy-.05,zc+.2),(.02,s3[1]+.1,zc+.25),(-.12,nk[1]-.03,zc+.1),(-.11,nk[1]-.05,zc-.12),(.04,s3[1]+.1,zc-.25),(.19,wy-.05,zc-.2)],.035,.005,leather,BC)]),'body',300)
    c,n=closest((.25,wy-.1,zc)); part(box((0,0,0),(.2,.2,.07),leather,.02,frame(c+n*.045,(0,1,0),n)),'hips',160)
    ey=np.mean(Vm[np.unique(np.concatenate([np.array(f) for f,g in zip(F,GR) if g=='helper-l-eye']))],0)
    ho,_=grab(Vm,bodyF,lambda f:isb(f,'head','neck') and (ysel(f)[1]>ey[1]+.03 or ysel(f)[2]<ey[2]-.055) and ysel(f)[1]>nk[1]-.01,dark,'hood'); mod(ho,'SUBSURF',levels=1); mod(ho,'SMOOTH',iterations=10,factor=.5); inflate(ho,.022); p=verts(ho); inflate(ho,.008*noise3(p,17)+.004*noise3(p,40)); mod(ho,'SOLIDIFY',thickness=.012); mod(ho,'SUBSURF',levels=1); part(ho,'head',500)
    sc=[]
    for i,(y,r,rr,ti) in enumerate(((nk[1]+.01,.095,.036,.15),(nk[1]-.015,.115,.034,.35))):
        pts=ring((0,y,nk[2]+.018),r,r*1.14,12,ax=(0,1,ti)); sc.append(tube(pts+[pts[0]],lambda t,rr=rr,i=i:rr*(1+.13*math.sin(t*23+i)),dark,14,6))
    s=join(sc); mod(s,'REMESH',mode='VOXEL',voxel_size=.008); p=verts(s); inflate(s,.007*noise3(p,20)); mod(s,'SMOOTH',iterations=3,factor=.5); part(s,'body',420)
    for sd in('.L','.R'):
        s=1 if sd=='.L' else -1
        bo,_=grab(Vm,bodyF,lambda f:isb(f,'foot','toe','shin') and np.sign(ysel(f)[0])==s and ysel(f)[1]<ay+.08,leatherD,'boot'); inflate(bo,.011); act(bo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.fill_holes(sides=0); bpy.ops.object.mode_set(mode='OBJECT'); mod(bo,'REMESH',mode='VOXEL',voxel_size=.009); mod(bo,'SMOOTH',iterations=20,factor=.5); inflate(bo,.006); part(bo,'body',220)
    extra_json=dict(eye=ey.tolist())
else:
    base={'scrapper':((.215,.185,.075),(.125,.112,.045)),'tinker':((.225,.17,.08),(.14,.098,.045)),'brute':((.17,.17,.10),(.095,.095,.055))}[WHO]
    skin=mat('gskin',base[0],None,1,.52,blot=base[1],dirt=(.035,.02,.01),dirta=.92,bump=.75,pores=150,noise_s=22,attr=[('red',(.34,.13,.06))],wear=(.33,.27,.13),wearr=(.55,.66))
    wy=J['spine1'][1]; ky=J['shin.L'][1]; ay=J['foot.L'][1]; nk=J['neck']; hj=J['head']; s3=J['spine3']; zc=s3[2]
    exposed=lambda f:isb(f,'head','neck','shoulder','uparm','foarm','hand','foot','toe','shin','spine3') and not (isb(f,'shin') and ysel(f)[1]>ky-.02)
    bd,u=grab(Vm,bodyF,exposed,skin,'skin'); W0=WB[u]; mod(bd,'SUBSURF',levels=2)
    p=verts(bd); w=wfun(p); hw=w[:,BI['head']]; 
    # sculpted wrinkles
    rid=lambda q,s,sd:1-2*np.abs(noise3(q,s,sd)); d=.0035*rid(p*np.array([.5,1.6,.5]),26,1)*(.35+.65*hw)+.0022*noise3(p,70,2)+.006*noise3(p,9,4); inflate(bd,d)
    nose=Vm[mh.target('nose/nose-scale-depth-incr')[0]]; nt=nose[nose[:,2].argmax()]; r=np.clip(1-np.linalg.norm(p-nt,axis=1)/.075,0,1)*.8+np.clip(1-np.minimum(np.linalg.norm(p-J['uparm.L'],axis=1),np.linalg.norm(p-J['uparm.R'],axis=1))/.1,0,1)*.25
    for sd in('.L','.R'): r+=np.clip(1-np.linalg.norm(p-G[sd]['pos'],axis=1)/.09,0,1)*.35
    at=bd.data.attributes.new('red','FLOAT','POINT'); at.data.foreach_set('value',np.clip(r,0,1)); part(bd,'body',5200,1.5); PARTS[-1]['cage']=.012
    # mouth: gums, teeth, fangs, tongue
    gum=mat('gum',(.16,.035,.025),None,1,.35,blot=(.09,.02,.015),bump=.4); bone=mat('bone',(.62,.5,.28),None,1,.4,blot=(.36,.25,.11),bump=.3,noise_s=60)
    to,_=grab(Vm,F,lambda f:False,None,'x') if 0 else (None,0)
    tf=[f for f,g in zip(F,GR) if g=='helper-tongue']; tg,_=grab(Vm,tf,lambda f:True,gum,'tongue'); part(tg,'head',120)
    tt=[]
    for g in('helper-upper-teeth','helper-lower-teeth'):
        t,_=grab(Vm,[f for f,q in zip(F,GR) if q==g],lambda f:True,bone,'teeth'); tt.append(t); q=verts(t); up='upper' in g; c=q.mean(0); front=q[:,2].max(); hw_=(q[:,0].max()-q[:,0].min())/2
        for sx,sc in ((-.72,1.0),(-.38,.62),(0.02,.5),(.38,.62),(.72,1.0)) if WHO!='brute' or up else ((-.75,1.9),(-.3,.6),(.3,.6),(.75,1.9)):
            x=c[0]+sx*hw_; z=front-(abs(sx)**2)*.55*(front-c[2])*1.3-.002; y=q[:,1].min()+.006 if up else q[:,1].max()-.006; L=.034*sc*(1 if up else 1.05)*(1.35 if WHO=='scrapper' else 1)
            dirn=np.array([sx*.12,(-1 if up else 1),.18]); tt.append(tube([np.array([x,y,z]),np.array([x,y,z])+dirn*L*.55+np.array([0,0,.002]),np.array([x,y,z])+dirn*L],lambda t:max(.0009,.0085*(sc**.5)*(1-t)**.75),bone,8,5))
    part(join(tt,'teeth'),'head',620)
    iris=mat('iris',(.95,.52,.05),None,1,.12,dirta=0,bump=0,blot=(.8,.28,.02),noise_s=120); pup=mat('pup',(.004,.003,.002),None,1,.08,dirta=0,bump=0); ee=[]
    for g in('helper-l-eye','helper-r-eye'):
        q=Vm[np.unique(np.concatenate([np.array(f) for f,h in zip(F,GR) if h==g]))]; c=(q.max(0)+q.min(0))/2; R=(q[:,0].max()-q[:,0].min())/2*1.0
        fr=frame(c,(0,-.12,1),(0,1,0)); o=lathe([(R*math.sin(a),R*math.cos(a)) for a in np.linspace(0,math.pi*.7,18)],iris,24,fr); ee+=[o,lathe([(0,R*1.015),(R*.2,R*.995),(R*.2,R*.9)],pup,14,fr)]
    part(join(ee),'head',260); EY=ey=c.copy(); ey[0]=0; ey=np.array([0,c[1],c[2]]); eR=R; exx=abs(c[0])
    # ears: long leaf shapes
    for sx in(1,-1):
        root=np.array([sx*(np.abs(Vm[bi][(dom[bi]==BI['head'])&(np.abs(Vm[bi][:,1]-ey[1])<.03)&(Vm[bi][:,2]<ey[2]-.06)][:,0]).max()*.86),ey[1]-.005,ey[2]-.105]); L=.27*(.8 if WHO=='brute' else 1)
        ax=np.array([sx*.93,.36 if WHO!='tinker' else .16,-.30]); ax/=np.linalg.norm(ax); up=np.array([0,1,0.1])-ax*np.dot([0,1,.1],ax); up/=np.linalg.norm(up); fw=np.cross(ax,up)*sx; fw=fw if fw[2]>0 else -fw
        VV=[];FF=[];nu,nv=36,22
        for i in range(nu+1):
            u_=i/nu; wd=.088*(math.sin(math.pi*min(1,u_*.93+.09))**.8)*(1-u_)**.38+.002
            for j in range(nv+1):
                v=j/nv*2-1; cup=-.034*(1-v*v)*(1-u_)**.5; rim=.010*math.exp(-((abs(v)-.88)/.13)**2); fold=.012*math.exp(-((v-.35+.3*u_)/.16)**2)*(1-u_)
                VV.append(root+ax*L*u_+up*(v*wd*(1 if v>0 else .8)+.035*u_*u_)+fw*(cup+rim+fold+.02*(1-u_)))
        for i in range(nu):
            for j in range(nv): a=i*(nv+1)+j; FF.append((a,a+1,a+nv+2,a+nv+1))
        e=obj('ear',VV,FF,skin); at=e.data.attributes.new('red','FLOAT','POINT'); q=[(.55*(1-abs(j/nv*2-1))**.7+.15) for i in range(nu+1) for j in range(nv+1)]; at.data.foreach_set('value',q)
        mod(e,'SOLIDIFY',thickness=.009,offset=0); mod(e,'SUBSURF',levels=1); q=verts(e); inflate(e,.0022*noise3(q,45,7)+.0012*noise3(q,110,1)); part(e,'head',420)
        rg=lathe([(.012+.0025*math.cos(a),.0025*math.sin(a)) for a in np.linspace(0,2*math.pi,9)],brass,18,frame(root+ax*L*.42-up*.07,(0,0,1))); part(rg,'head',110)
    # trousers + vest
    tr,_=grab(Vm,tights,lambda f:ysel(f)[1]<wy+.07 and ysel(f)[1]>ay+(ky-ay)*.52 and isb(f,'hips','thigh','shin','spine1','spine2'),khaki,'trousers'); inflate(tr,.02)
    cloth(tr,[col],lambda p:1 if p[1]>wy+.03 or p[1]<ay+(ky-ay)*.64 else 0,-.24,26,1); mod(tr,'SUBSURF',levels=1); part(tr,'body',1500)
    ve,_=grab(Vm,tights,lambda f:ysel(f)[1]>wy-.04 and isb(f,'hips','spine1','spine2','spine3','shoulder') and abs(ysel(f)[0])<abs(J['uparm.L'][0])*.93 and ysel(f)[1]<nk[1]-.01,leather if WHO!='tinker' else brown,'vest'); inflate(ve,.018)
    cloth(ve,[col],lambda p:1 if abs(p[1]-wy)<.03 or p[1]>nk[1]-.06 else 0,-.13,24,1,stiff=14,bend=1.); mod(ve,'SOLIDIFY',thickness=.008,offset=1); mod(ve,'SUBSURF',levels=1); part(ve,'body',1500)
    BC=bvh([ve,tr]); BA=bvh([full]); O=[]
    for y,w,m in ((wy+.0,.06,brown),(wy+.055,.03,leatherD)): O.append(strap(ring((0,y,zc+.03),.3,.27,14),w,.007,m,BC,closed=True,n=6))
    O.append(strap([(.17,wy+.03,zc+.2),(.02,s3[1]+.08,zc+.3),(-.15,nk[1]-.05,zc+.12),(-.13,nk[1]-.07,zc-.12),(.03,s3[1]+.05,zc-.3),(.17,wy+.03,zc-.2)],.045,.006,brown,BC))
    if WHO!='scrapper': O.append(strap([(-.17,wy+.03,zc+.2),(-.02,s3[1]+.08,zc+.3),(.15,nk[1]-.05,zc+.12),(.13,nk[1]-.07,zc-.12),(-.03,s3[1]+.05,zc-.3),(-.17,wy+.03,zc-.2)],.045,.006,brown,BC))
    for sd in('.L','.R'): 
        r,_=limb_ring('thigh'+sd,.5,r=.16); O.append(strap(r,.034,.005,brown,BC,closed=True,n=5))
    part(join(O,'straps'),'body',1100)
    M=[]
    for q,t in (((0,wy,zc+.4),(1,0,0)),((.02,s3[1]+.08,zc+.4),(1,-.6,0))): c,n=closest(q); M.append(buckle(c+n*.009,n,np.array(t,float),.05,brass))
    M+=rivets([(x,wy+.055,zc+.4) for x in(-.12,-.07,.07,.12)],.007,brass,BC); part(join(M),'body',300)
    for q,s in (((.24,wy-.05,zc+.06),(.06,.12,.10)),((-.24,wy-.05,zc+.02),(.06,.11,.12)),((.12,wy-.06,zc-.3),(.12,.1,.06))):
        c,n=closest(q); n=np.array([n[0],0,n[2]])/np.linalg.norm([n[0],n[2]]); fr=frame(c+n*.035,(0,1,0),n); part(join([box((0,0,0),(max(s[0],s[2]),s[1],.055),brown,.015,fr),box((0,0,0),(max(s[0],s[2])*1.06,.042,.064),leatherD,.012,frame(c+n*.036+np.array([0,.038,0]),(0,1,0),n))]),'hips',300)
    WR=[]
    for sd in('.L','.R'):
        WR+= [wraps('shin'+sd,.62,.93,4,.034,wrap,BA,.005),wraps('foarm'+sd,.70,.96,4,.03,wrap,BA,.004)]
        t0=.30; r1,_=limb_ring('foarm'+sd,t0+.12); part(join([strap(limb_ring('foarm'+sd,t)[0],w,.006,m,BA,closed=True,n=5) for t,w,m in((.36,.085,brown),(.62,.02,leatherD),(.25,.02,leatherD))]),'body',460)
    part(join(WR,'wraps'),'body',1300)
    # scarf / cowl
    sc=[]; 
    for i,(y,r,rr,ti) in enumerate(((nk[1]-.055,.150,.036,.62),(nk[1]-.03,.130,.030,.5),(nk[1]-.08,.172,.030,.7))):
        pts=ring((0,y,nk[2]+.015),r,r*1.1,12,ax=(0,1,ti)); pts=[p_+np.array([0,.014*math.sin(k*2.1+i),0]) for k,p_ in enumerate(pts)]; sc.append(tube(pts+[pts[0]],lambda t,rr=rr,i=i:rr*(1+.14*math.sin(t*21+i)),cloth_red,14,6))
    # front drape
    dv=[];df=[]
    for i in range(15):
        for j in range(13):
            t=i/14;x=(j/12-.5)*.30*(1-t*.93); y=nk[1]-.09-t*.24; c,n,_,_=BC.find_nearest(Vec((x,y,zc+.35))); dv.append(np.array([x,y,c[2]+.022+.008*math.sin(j*1.3+t*3)*(1-t)]))
    for i in range(14):
        for j in range(12): a=i*13+j; df.append((a,a+1,a+14,a+13))
    s=join(sc); mod(s,'REMESH',mode='VOXEL',voxel_size=.007); mod(s,'SMOOTH',iterations=3,factor=.5); q=verts(s); an=np.arctan2(q[:,0],q[:,2]); inflate(s,.006*np.sin(an*6+q[:,1]*90+noise3(q,10)*4)+.004*noise3(q,24)); mod(s,'SMOOTH',iterations=4,factor=.5); part(s,'body',1000)
    dr=obj('drape',dv,df,cloth_red); mod(dr,'SOLIDIFY',thickness=.008); mod(dr,'SUBSURF',levels=1); part(dr,'spine3',300)
    # headgear: dome cap w/ panels
    hv=Vm[bi][dom[bi]==BI['head']]; top=hv[:,1].max(); hw2=np.abs(hv[(np.abs(hv[:,1]-(ey[1]+.06))<.03)][:,0]).max(); bk=hv[:,2].min(); fr_=hv[(hv[:,1]>ey[1]+.075)][:,2].max(); cz=(bk+fr_)/2; ez=(fr_-bk)/2; by=ey[1]+.062; HH=(top-by)+.028
    tilt=frame((0,by,cz),(0,1,-.10)); X=Mat.Diagonal(Vec((hw2*1.10,HH,ez*1.10,1))); m=tilt@X
    dome=[(math.cos(a),math.sin(a)) for a in np.linspace(0,math.pi/2*.985,16)]
    cm=patina if WHO!='brute' else steel
    cap=[lathe([(1.03,-.10),(1.06,-.02),(1.05,.1),(1.0,.12)],brass if WHO!='brute' else rust,44,m),lathe(dome,cm,44,m),lathe([(.0,1.28),(.09,1.26),(.13,1.17),(.09,1.09),(.16,1.05),(.3,.98),(.32,.93)],brass,20,m)]
    B1=bvh([cap[1]])
    for a in np.linspace(0,math.pi,4,endpoint=False):
        pts=[np.array(m@Vec((math.cos(t)*math.cos(a)*1.1,math.sin(t)*1.1,math.cos(t)*math.sin(a)*1.1))) for t in np.linspace(.05,math.pi-.05,9)]; cap.append(strap(pts,.018,.005,brass if WHO!='brute' else rust,B1,n=4))
    cap+=rivets([np.array(m@Vec((1.2*math.cos(a),.03,1.2*math.sin(a)))) for a in np.linspace(0,2*math.pi,16,endpoint=False)],.0055,steel,bvh([cap[0]]))
    if WHO=='brute':
        for sx in(1,-1): cap.append(tube([np.array(m@Vec((sx*.95,.15,.1))),np.array(m@Vec((sx*1.5,.35,.15))),np.array(m@Vec((sx*1.75,1.0,.35)))],lambda t:.028*(1-t)**.8+.002,bone,12,7))
    part(join(cap,'cap'),'head',1500)
    BH=bvh([bd]); ch=[strap([(sx*hw2*1.1,by,cz+.03),(sx*hw2*1.0,ey[1]-.07,cz+.05),(sx*.03,hv[:,1].min()+.02,cz+.10)],.016,.004,brown,BH) for sx in(1,-1)]; part(join(ch),'head',160)
    if WHO=='tinker':
        gg=[strap(ring((0,ey[1]+.01,cz),hw2*1.25,ez*1.3,14),.03,.006,brown,BH,closed=True,n=6,off=.006)]
        for sx in(1,-1): fr=frame((sx*exx*1.12,ey[1],ey[2]+eR*.55),(sx*.16,0,1),(0,1,0)); R=eR*1.75; gg+=[lathe([(R*.95,-.045),(R,-.01),(R*1.12,.0),(R*1.14,.016),(R*.98,.03),(R*.85,.03),(R*.82,.018)],brass,28,fr),lathe([(R*.83,.018),(R*.5,.026),(0,.029)],glassm,20,fr)]
        gg.append(tube([(-exx*.4,ey[1],ey[2]+eR*.9),(exx*.4,ey[1],ey[2]+eR*.9)],.008,brass,10,1)); part(join(gg),'head',700)
    # pauldrons
    def pauldron(sd,s,lay=3,mt=patina):
        sx=1 if sd=='.L' else -1; c=J['uparm'+sd]; ax=J['foarm'+sd]-c; ax/=np.linalg.norm(ax); o=[]
        out=np.array([sx*.75,.66,0]); 
        for i in range(lay):
            R=s*(1-.10*i); y=ax*(.035+.062*i)*s/.13; fr=frame(c+y-out*.012,out*(1-.24*i)+ax*(.30*i)); fr=fr@Mat.Diagonal(Vec((1.0,.86,1.12,1)))
            o.append(lathe([(R*math.cos(a),R*math.sin(a)) for a in np.linspace(.12,math.pi/2,12)],mt,36,fr)); mod(o[-1],'SOLIDIFY',thickness=.007)
            o.append(lathe([(R*1.0,R*.06),(R*1.06,R*.10),(R*1.05,R*.22),(R*.99,R*.25)],brown,36,fr)); o+=rivets([np.array(fr@Vec((R*1.2*math.cos(a),R*.16,R*1.2*math.sin(a)))) for a in np.linspace(0,2*math.pi,14,endpoint=False)],.006,brass,bvh([o[-1]]))
        return join(o,'pauldron')
    def aw(sd):
        a=np.zeros(len(mh.BN)); a[BI['uparm'+sd]]=.62; a[BI['shoulder'+sd]]=.38; return lambda p:np.tile(a,(len(p),1))
    if WHO!='tinker': part(pauldron('.L',.150),aw('.L'),1500)
    if WHO=='brute': part(pauldron('.R',.145,3,rust),aw('.R'),1500)
    # backpack apparatus
    bp=[]; c,n=closest((0,s3[1]+.10,zc-.5)); b0=c+np.array([0,.02,-.075])
    if WHO=='tinker':
        for sx,h,r in((-.075,.27,.062),(.075,.23,.055)): bp+=[lathe([(0,-h/2-r*.5),(r*.6,-h/2-r*.42),(r,-h/2),(r,h/2),(r*.6,h/2+r*.42),(r*.25,h/2+r*.6),(r*.25,h/2+r*1.0),(r*.4,h/2+r*1.0),(0,h/2+r*1.25)],steel if sx>0 else brass,28,Mat.Translation(Vec(b0+np.array([sx,.06,-.01]))))]+[lathe([(r*1.02,y-.012),(r*1.08,y-.008),(r*1.08,y+.008),(r*1.02,y+.012)],brown,28,Mat.Translation(Vec(b0+np.array([sx,.06,-.01])))) for y in(-h*.3,h*.3)]
        bp.append(tube([b0+np.array([-.075,.28,-.01]),b0+np.array([-.02,.33,-.03]),b0+np.array([.06,.27,-.02])],.011,brass,10)); bp.append(tube([b0+np.array([.12,-.02,.0]),b0+np.array([.2,-.1,.02]),b0+np.array([.19,-.2,.08])],.012,leatherD,10))
    else:
        k=1.15 if WHO=='brute' else 1; fr=Mat.Translation(Vec(b0+np.array([.05,.07,-.02])))@Mat.Scale(k,4)
        bp+=[lathe([(0,-.13),(.05,-.125),(.095,-.08),(.108,-.01),(.098,.055),(.06,.10),(.035,.12),(.035,.15),(.05,.152),(.05,.168),(.02,.172),(.018,.2),(0,.2)],brass,36,fr),lathe([(.110,-.022),(.117,-.014),(.117,.008),(.110,.016)],steel,36,fr),
             tube([np.array(fr@Vec(q)) for q in((.0,.17,0),(.0,.235,.0),(.055,.275,0),(.115,.235,0),(.125,.14,0),(.10,.05,0))],.021*k,brass,14),lathe([(.027,-.01),(.032,-.006),(.032,.012),(.027,.016)],steel,18,fr@Mat.Translation(Vec((.0,.215,0)))),
             lathe([(0,-.09),(.04,-.085),(.05,-.06),(.05,.07),(.03,.1),(.012,.11),(.012,.14),(0,.14)],patina,26,Mat.Translation(Vec(b0+np.array([-.10,.05,0])))@Mat.Scale(k,4)),
             lathe([(0,.012),(.026,.012),(.032,.004),(.032,-.01)],brass,20,frame(np.array(fr@Vec((-.045,.03,-.095))),(-.35,.1,-1)))]
    bp.append(box(b0+np.array([0,-.02,.045]),(.26,.30,.03),leatherD,.01)); part(join(bp,'pack'),'spine3',1500)
    extra_json=dict(eye=(ey.tolist()),ex=float(exx))
import json
for p in PARTS: p.setdefault('hard',False)
if FAST:
    full.hide_render=col.hide_render=True
else:
    size={'player':2048,'civ':1024}.get(WHO,1536)
    j=finish(WHO,size,wfun,dict(nb=len(mh.BN),bn=mh.BN,json=dict(par=[mh.PAR[b] for b in mh.BN],J=[J[b].tolist() for b in mh.BN],H=float(H),grip={s[1]:{k:(v if k!='pos' else v-J['hand'+s]).tolist() for k,v in g.items()} for s,g in G.items()},**extra_json)))
    # preview with baked textures
    bpy.data.objects.remove(full); bpy.data.objects.remove(col)
    m=bpy.data.materials.new('pv'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    def im(k,cs): i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath(f'out/chars/{WHO}_{k}.webp')); i.image.colorspace_settings.name=cs; return i.outputs[0]
    L.new(im('c','sRGB'),b.inputs['Base Color']); sp=N.new('ShaderNodeSeparateColor'); L.new(im('o','Non-Color'),sp.inputs[0]); L.new(sp.outputs[1],b.inputs['Roughness']); L.new(sp.outputs[2],b.inputs['Metallic']); nm=N.new('ShaderNodeNormalMap'); L.new(im('n','Non-Color'),nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal']); j.data.materials.clear(); j.data.materials.append(m)
    for p in PARTS: bpy.data.objects.remove(p['hi'])
h=H/2; q=J['head']
prev.studio((0,h,0),H*1.95,f'pv_{WHO}_a.png',28,6); prev.studio((0,h,0),H*1.95,f'pv_{WHO}_b.png',200,10); prev.studio((q+[0,.07,.05]).tolist(),1.15 if WHO not in('player','civ') else 1.0,f'pv_{WHO}_c.png',28,2)
