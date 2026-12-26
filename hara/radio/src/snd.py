import json
# builds sound.py: the instruments and effect tools of the last film, then this film's own score and cues
s=open('../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «راديو جدتي»: V1 sound. One tune, from «نام يا حبيبي»: out of a loudspeaker, out of a sleeping boy, hummed at breakfast, sung by a warm room, and out of an old woman\n'+head[head.index('import studio'):]
head=r(head,"60/116/2","60/104/2");head=r(head,"'152.6'","'%.2f'%(json.load(open('audio/tl_ref.json'))['L'][52][1]+2.20)")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'SNK','SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]')
head=line(head,'NB','NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]
tail=r(tail,"v=flt(v,85)","""w=v.copy()
    for i,wet in((6,.75),(9,.7),(48,.65),(20,0)):# the song: through the loudspeaker; her brother and the end in their own rooms
        a,b=int((float(R(S(i)))-.03)*SR),int((float(R(E(i)))+.10)*SR);y=w[a:b]
        if wet:y=wet*rad(y)+(1.15-wet)*y
        else:y=flt(y,160,5200)*1.45
        q=np.arange(len(y))/SR;y=y*np.minimum(1,q/.02)*np.minimum(1,(q[-1]-q)/.05);v[a:b]=y;k=.14/np.sqrt((y[np.abs(y)>.01]**2).mean());Z.add(y*k,Real(a/SR),.05,0,(1.6 if i in(20,48) else .9)*4)
    v=flt(v,85)""")
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;at=lambda *k:[float(R(x)) for x in k];off=np.interp(q,at(BLK-.02,BLK),[1,0]);e=np.interp(q,at(PL+.02,PL+.10,X1-.03,X1-.01,X3-.12,X3-.06,X3+.35,X3+.5,OPN-.06,OPN-.03,OPN-.012,OPN-.004),[1,0,0,1,1,0,0,1,1,0,0,1])*off;X=X*e[:,None]
    Fx=room(F,1.0,.24,.45);e=np.interp(q,at(PL+.50,PL+.85,X1-.03,X1-.01),[1,0,0,1])*off;Fx=Fx*np.interp(np.arange(len(Fx))/SR,q,e)[:,None];Zx=room(Z,1.0,.30,.7);Zx=Zx*np.interp(np.arange(len(Zx))/SR,q,off)[:,None];v=v[:len(q)]*off[:len(v)] if len(v)<=len(q) else v# the plug; the warm music; the black
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13.5,solo=Zx)")
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+tail)
