import sys,time; t0=time.time()
from stagekit import *; import grade; from mats import setv
WH=dict(px=0,py=0,pz=1.045,yaw=-6,cyaw=-12,cpitch=2,hy=6,hp=9,wx=-.56,wy=-.10,wz=.96,waz=-22,wel=-37,wroll=0,sx=.66,sy=.02,sz=1.06,saz=58,sel=2,sroll=10,fLx=.24,fLy=-.26,fLa=14,fRx=-.27,fRy=.14,fRa=-30,eL=30,eR=25)
RH=dict(px=0,py=0,pz=.845,yaw=180+34,cyaw=10,cpitch=8,hy=184,hp=6,wx=-.02,wy=-.30,wz=1.00,waz=80,wel=24,wroll=90,gR=-.30,gL=.24,fLx=.27,fLy=-.34,fLa=168+20,fRx=-.30,fRy=.20,fRa=180-46,eL=25,eR=40)
def go(view,out,res=(960,402),spp=16):
    sc,R=start(); cycles(sc,res,spp); 
    who='warden' if view[0]=='w' else 'reed'; a=Actor(who,R); hall(R); a.objects(); a.q=WH if who=='warden' else RH; a.pose(a.q); a.push(); pn=panels(who,a.b); print('build',time.time()-t0)
    setv('gain',1.18); settle(a,pn,(2.6,-1.6,.4),T=2.0); cloth_objects(pn,R); key_light(sc); rims(sc,k=.50 if who=='warden' else 1.15); print('cloth',time.time()-t0,'over',{k:round(float(np.linalg.norm(v)),3) for k,v in a.rig.ov.items()})
    C={'w0':((-.55,-3.3,.40),(.06,0,1.23),30,2.8,(0,-.2,1.2)),'w1':((-.30,-1.75,1.62),(.02,0,1.80),70,2.2,(0,-.17,1.82)),'r0':((.40,-3.0,.36),(.02,0,1.04),30,2.8,(0,-.2,1.1)),'r1':((.30,-1.65,1.42),(.0,0,1.53),70,2.2,(0,-.14,1.52))}[view]
    ash(R,C[0],C[1])
    [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.users==0]; sc.render.threads_mode='FIXED'; sc.render.threads=2
    camera(sc,C[0],C[1],C[2],C[3],C[4]); sc.render.filepath=out+'.exr'; bpy.ops.render.render(write_still=True); grade.save(out+'.jpg',grade.finish(grade.load(out+'.exr'))); print('done',time.time()-t0)
if __name__=='__main__': go(sys.argv[1],'/tmp/fs/hero_'+sys.argv[1],res=(1280,536) if 'final' in sys.argv else (800,335),spp=int(sys.argv[2]) if len(sys.argv)>2 else 10)
