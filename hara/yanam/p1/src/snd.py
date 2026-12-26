import json
# builds sound.py: the instruments and effect tools of the earlier films, then this film's own score and cues
s=open('../../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «أخوي ما ينام», part 1: V1 sound. A machine far away that never stops, a lullaby inside a wall that stops dead, a sea under a door, three knocks\n'+head[head.index('import studio'):]
head=r(head,"60/116/2","60/104/2");head=r(head,"'152.6'","'%.2f'%(json.load(open('audio/tl_ref.json'))['L'][60][1]+2.72)")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'SNK','SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]')
head=line(head,'NB','NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]
tail=r(tail,"v=flt(v,85)","""w=v.copy()
    a,b=int((float(R(S(21)))-.04)*SR),int((float(R(E(21)))+.05)*SR);y=w[a:b];y=.9*flt(y,190,1250,2)+.16*flt(y,1250,3000,2);k=np.arange(len(y))/SR;y=y*np.minimum(1,k/.5)*np.minimum(1,(k[-1]-k)/.05)*np.sqrt((w[a:b]**2).mean()/(y**2).mean());v[a:b]=y*.62;Z.add(y*.11/np.sqrt((y[np.abs(y)>.01]**2).mean()),Real(a/SR),.55,-.35,2.2)# the song: through a wall
    v=flt(v,85)""")
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    DR=[(CUT,CUT+.5,.02,0),(D2,D2+.44,.02,0),(D3,KN[2]+.12,.02,0),(WK1,BK-.03,.02,0),(WK2,SG0+.36,.02,0),(S(60)-.06,LST-.01,.05,0),(E(14)+.0,S(15)-.35,.2,.25)]
    X=dip(X,DR);Fx=dip(room(F,1.0,.24,.45),[(WK1+.55,BK-.04,.15,.1)]);Zx=room(Z,1.0,.34,.9);Zx=Zx*np.interp(np.arange(len(Zx))/SR,pt(WK1-.004,WK1+.018),[1,0])[:,None];Bx=room(BP,1.0,.34,.9);n2=min(len(Zx),len(Bx));Zx=Zx[:n2]+Bx[:n2]
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13,solo=Zx)")
# the song goes on under her until his eyes open
extra="sng(E(21)-.02,21,0,WK1-E(21)+.06,.42,lo=1150,pan=-.35,rd=0,rv=1.5,fi=.3,fo=.012,shape=([0,1.5,4.5],[.75,.95,1.15]));sng(S(21)-1.55,21,0,1.60,.20,lo=900,pan=-.35,rd=0,rv=1.8,fi=.5,fo=.35)\n"
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+extra+tail)
