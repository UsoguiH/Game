import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/../../film/src',HERE]
from actors import *; import fastview as fv,cv2
sh=pickle.load(open(D2+'/shield_raw.pkl','rb')); I=[]
Q={'hero':[dict(px=0,py=0,pz=.92,yaw=180+0,wx=-.05,wy=-.42,wz=1.05,waz=70,wel=15,wroll=90,gR=0.,gL=-.24,tL=-1,fLx=.22,fLy=-.3,fLa=190,fRx=-.25,fRy=.25,fRa=150,eL=15,eR=20),
           dict(px=0,py=0,pz=.80,yaw=180-30,cpitch=12,wx=.05,wy=.10,wz=1.62,waz=-20,wel=70,wroll=0,gR=0.,gL=-.24,tL=-1,fLx=.35,fLy=-.45,fLa=190,fRx=-.30,fRy=.35,fRa=140,eL=15,eR=30)],
   'king':[dict(px=0,py=0,pz=.95,yaw=0,wx=-.45,wy=-.35,wz=1.05,waz=-10,wel=40,wroll=0,sx=.38,sy=-.42,sz=1.25,saz=10,fLx=.25,fLy=-.25,fLa=10,fRx=-.28,fRy=.25,fRa=-35),
           dict(px=0,py=0,pz=.86,yaw=-20,cpitch=15,wx=-.35,wy=-.1,wz=1.95,waz=10,wel=60,wroll=0,sx=.5,sy=-.2,sz=1.3,saz=50,fLx=.35,fLy=-.45,fLa=10,fRx=-.28,fRy=.35,fRa=-35)]}
for who in sys.argv[1:]:
    r,d=rigof(who); m=load(who); T=fv.tris(m); g=load('gsword'); gt=fv.tris(g)
    for i,q in enumerate([None]+Q[who]):
        S=r.skinmats(r.solve(q)) if q else np.stack([np.eye(4)]*len(BONES)); P=skinV(m,S); it=[(P,T,(150,150,160))]
        if q: print(who,i,{k:round(float(np.linalg.norm(v)),3) for k,v in r.ov.items()}); W=S[BI['weapon']]; it.append((g['P']@W[:3,:3].T+W[:3,3],gt,(90,120,200)))
        for L in ((1.2,-3.4,1.2),(-1.2,3.4,1.5)): I.append(fv.draw(it,*fv.look(L,(0,0,1.05)),820,560,700))
n=6; cv2.imwrite('/tmp/fs/v3/pose.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
