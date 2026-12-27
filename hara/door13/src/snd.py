import json,subprocess
# builds sound.py: the instruments and effect tools of the earlier films, then this film's own score and cues
s=open('../yanam/p3/sound.py').read();q=open('../qatawa/sound.py').read()
i0=s.index('import studio');i1=s.index('# ================= SCORE');b=q.index('# ================= EFFECTS');c=q.index('# the morning');d=q.index("v,_=sf.read('audio/voice.wav')")
head='# «الدور ١٣»: V1 sound. A lift that says one clean note on every floor, a floor where that note is wrong, a morning with flowers, and a tune that stops dead\n'+s[i0:i1]
tools=open('src/tools.py').read();tail=q[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head=r(head,"['L'][73][1]+5.97","['L'][62][1]+.95");head=r(head,'60/100/2','60/96/2')
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    X=dip(X,[(SHUT-.02,S(20)-.25,.03,.12),(HND-.10,HND-.01,.03,0),(CLS+.02,CLS+.45,.04,.05),(S(58)-.06,END_,.015,0)])
    Fx=dip(room(F,1.0,.24,.45),[(S(58)-.05,S(58)+.02,.02,.25),(BLACK,END_,.012,0)]);Zx=dip(room(Z,1.0,.34,.9),[(BLACK,END_,.012,0)])
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13,solo=Zx)")
open('sound.py','w').write(head+open('src/score.py').read()+q[b:c]+tools+open('src/cues.py').read()+tail)
