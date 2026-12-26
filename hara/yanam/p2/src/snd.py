import json
# builds sound.py: the instruments and effect tools of the earlier films, then this film's own score and cues
s=open('../../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «أخوي ما ينام», part 2: V1 sound. A voice under water, two faces that are not there, a wardrobe with no music in it, a telephone, a house rubbed out\n'+head[head.index('import studio'):]
head=r(head,"60/116/2","60/104/2");head=r(head,"'152.6'","'%.2f'%(json.load(open('audio/tl_ref.json'))['L'][75][1]+2.72)")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'SNK','SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]')
head=line(head,'NB','NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]
tail=r(tail,"v=flt(v,85)","""x=v.copy()
    a,b=int((float(R(S(7)))-.05)*SR),int((float(R(E(7)))+.08)*SR);y=x[a:b];k=np.arange(len(y))/SR;l0=np.sqrt((y**2).mean())
    lp=flt(y,None,620,3);op=flt(y,None,1500,3);m=.5+.5*np.sin(TA*.9*k+.6);y=lp*(1-.55*m)+op*.55*m
    dl=(.010+.0042*np.sin(TA*1.7*k)+.0016*np.sin(TA*4.3*k))*SR;y=np.interp(np.arange(len(y))-dl,np.arange(len(y)),y)
    y*=l0/np.sqrt((y**2).mean());v[a:b]=y*1.12;Z.add(y*.085/np.sqrt((y[np.abs(y)>.01]**2).mean()),Real(a/SR),.55,-.1,2.6)# his voice: far away, under water
    v=flt(v,85)""")
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    DR=[(BK1,BK1+.12,.02,0),(BK2,BK2+.12,.02,0),(S(7)-.12,S(8)-.2,.15,.5),(FC1-.5,FC1-.01,.03,0),(FC2-.5,FC2-.01,.03,0),(WRD,S(28)-.32,.10,0),(S(35)-.02,E(35)-.05,.25,.45),(S(36)-.03,S(37)-.15,.02,0),(S(46)+.3,E(47),.4,.6),(MIR,S(59)+.3,.03,0),(E(75)-.10,E(75)+.13,.04,0)]
    X=dip(X,DR);Fx=dip(room(F,1.0,.24,.45),[(FC1-.42,FC1-.012,.10,.15),(FC2-.42,FC2-.012,.10,.15),(E(75)-.05,E(75)+.13,.04,.1)]);Zx=room(Z,1.0,.34,.9);Bx=room(BP,1.0,.34,.9);n2=min(len(Zx),len(Bx));Zx=Zx[:n2]+Bx[:n2]
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13,solo=Zx)")
extra=''
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+extra+tail)
