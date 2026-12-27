import json,subprocess
# builds sound.py: the instruments and effect tools of the earlier films, then this film's own score and cues
s=open('../yanam/p3/sound.py').read();q=open('../qatawa/sound.py').read()
i0=s.index('import studio');i1=s.index('# ================= SCORE');b=q.index('# ================= EFFECTS');c=q.index('# the morning');d=q.index("v,_=sf.read('audio/voice.wav')")
head='# «طريق الـ١٠٠ كم»: V1 sound. A road with one tune that goes round, a clock that stops it, a warm door, and nothing at all once the light is in the window\n'+s[i0:i1]
tools=open('src/tools.py').read();tail=q[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head=r(head,"['L'][73][1]+5.97","['L'][64][1]+.95");head=r(head,'60/100/2','60/96/2')
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    X=dip(X,[(STP+.35,S(25)-.10,.10,.12),(S(33)+.45,S(34)-.2,.10,.25),(E(37)+.12,S(38)-.12,.06,0),(TN0-.10,TN0-.01,.03,.05),(CARL-.04,END_,.03,0)])
    Fx=dip(room(F,1.0,.24,.45),[(BLACK,END_,.012,0)]+[(S(i)+.04,E(i),.05,k) for i,k in {1:.6,24:.55,32:.7,33:.27,34:.7,36:.36,37:.7,39:.62,56:.6,57:.75,58:.55,59:.8,60:.7,61:.7,62:.33,63:.7,64:.8}.items()]);Zx=dip(room(Z,1.0,.34,.9),[(BLACK,END_,.012,0)])
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13,solo=Zx)")
open('sound.py','w').write(head+open('src/score.py').read()+q[b:c]+tools+open('src/cues.py').read()+tail)
