import sys,time; t0=time.time()
from show import *; import OpenEXR,cv2
which=sys.argv[1]; w=int(sys.argv[2]); spp=int(sys.argv[3]); th=int(sys.argv[4]); s=Show(w,spp,th); print('built',time.time()-t0)
H=dict(px=-.55,py=-.75,pz=.88,yaw=-14,cyaw=-14,cpitch=-9,wx=-.10,wy=-.42,wz=1.12,waz=108,wel=14,wroll=90,gR=0.,gL=-.24,tL=-1,fLx=-.85,fLy=-.42,fLa=-10,fRx=-.22,fRy=-1.18,fRa=48,eL=18,eR=30,hy=-22)
K=dict(px=.62,py=1.35,pz=.92,yaw=-14,cyaw=-14,cpitch=10,wx=.02,wy=1.12,wz=1.52,waz=-38,wel=58,wroll=0,sx=.98,sy=.86,sz=1.22,saz=-14,fLx=.92,fLy=1.02,fLa=0,fRx=.30,fRy=1.66,fRa=-48,hy=-12,hp=6)
M={}
for who,q in(('hero',H),('king',K)): M[who]=s.F[who]['rig'].solve(q); print(who,{k:round(float(np.linalg.norm(v)),3) for k,v in s.F[who]['rig'].ov.items()}); s.put(who,M[who]); s.settle(who,M[who],(-2.6,-1.6,.5))
C={'wide':((-1.25,-4.1,.62),(.18,.4,1.18),32,-2,2.0,(.4,1.2,1.4)),'ots':((-1.75,-2.35,1.62),(.45,1.3,1.38),42,2,1.8,(.62,1.35,1.8)),'king':((-.05,-.95,.95),(.62,1.35,1.50),38,-4,1.8,(.62,1.2,1.7)),'hero':((.35,1.35,1.30),(-.52,-.75,1.52),50,3,1.6,(-.5,-.85,1.6)),'low':((-2.3,-1.9,.22),(.1,.6,1.25),26,-5,2.2,(-.4,-.5,1.2))}[which]
s.glow({'hero':(-.35,-1,.12)}.get(which,(.10,1.,.155)))
s.cam(C[0],C[1],C[2],C[3],C[4],C[5]); t=time.time(); out=f'/tmp/fs/v3/lt_{which}'; s.render(out+'.exr'); print('render',time.time()-t); import grade2; grade2.main(out+'.exr',out+'.png')
