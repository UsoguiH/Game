import json
# builds sound.py: the instruments and effect tools of the earlier films, then this film's own score and cues
s=open('../../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «أخوي ما ينام», part 3: V1 sound. A machine that is a heart, a lullaby from every toy he has, a face drawn slowly, a morning, a morning with everybody in it, and one second of the truth\n'+head[head.index('import studio'):]
head=r(head,"60/116/2","60/100/2");head=r(head,"'152.6'","'%.2f'%(json.load(open('audio/tl_ref.json'))['L'][73][1]+5.97)")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'SNK','SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]')
head=line(head,'NB','NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    DR=[(2.0-.01,2.0,.01,1),(S(8)-.35,S(9)-.1,.08,0),(S(10)-.05,E(10)+.3,.2,.5),(LO,LN-.03,.02,0),(DRM-.05,DRM-.02,.01,1),(S(33)-.10,S(34)-.1,.03,0),(S(46)-.28,S(46)+.02,.05,0),(S(68)-.09,S(70)-.20,.02,0),(LST-.03,LST-.01,.05,0),(EYT-.31,EYT-.02,.02,0),(END_-.10,END_,.40,0)]
    X=dip(X,DR);LF=np.interp(q,pt(S(55)-.05,S(55)+.4,JP-.1,JP+.1,S(63)-.2,S(63)+.2,S(67)-.3,S(67)-.1,S(68)-.10,S(68)-.05),[1,1.45,1.45,2.0,2.0,1.45,1.45,2.0,2.0,1]);X=X*np.interp(np.arange(len(X))/SR,q,LF)[:,None];Fx=dip(room(F,1.0,.24,.45),[(S(33)-.02,S(34)-.2,.05,.45),(S(68)-.02,S(68)+.30,.04,.35),(EYT-.27,EYT-.03,.03,.05),(END_-.06,END_,.40,0)]);Zx=room(Z,1.0,.34,.9);Bx=room(BP,1.0,.34,.9);Bx=dip(Bx,[(BLACK+.02,END_,.03,0)]);n2=min(len(Zx),len(Bx));Zx=Zx[:n2]+Bx[:n2]
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13,solo=Zx)")
extra=''
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+extra+tail)
