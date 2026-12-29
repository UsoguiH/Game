import json
# builds sound.py: the instruments and effect tools of the last film, then this film's own score and cues
s=open('../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c]+open('src/tools.py').read(),s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «أبوي رجع مرتين»: V1 sound, the mood of «ورقة القواعد». Rain all night, thunder twice, a clock, few notes; happy in the morning until he calls, then nothing\n'+head[head.index('import studio'):]
head=r(head,'60/116/2','60/96/2');head=r(head,"'152.6'","'%.2f'%(json.load(open('audio/tl_ref.json'))['L'][61][0]+4.10)")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'HAP','HAP=[77,0,81,84, 0,82,81,0, 79,0,77,74, 0,77,79,0, 74,0,77,82, 0,81,79,0, 81,79,77,76, 0,79,77,0]')
head=line(head,'HB','HB=[(41,48),(38,45),(46,41),(48,41)];HC=[(60,65,69),(62,65,69),(62,65,70),(60,64,67)]')
head=line(head,'SNK','SNK=[74,0,77,76, 0,74,70,0, 69,0,73,76, 0,74,73,0, 70,0,74,79, 0,77,74,0, 73,74,76,73, 0,70,69,0]')
head=line(head,'NB','NB=[(38,45),(45,40),(43,38),(45,38)];NC=[(57,62,65),(57,61,64),(58,62,67),(57,61,64)]')
head=line(head,'LUL','LUL=[69,0,0,72, 0,0,77,0, 0,76,0,0, 74,0,72,0, 70,0,0,74, 0,0,72,0, 0,69,0,0, 67,0,0,0]')
head=line(head,'LCH','LCH=[(41,48,57),(41,48,57),(38,50,57),(38,45,53),(46,53,62),(41,48,57),(43,50,58),(48,52,58)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]# LULG: the lullaby must carry against the dance
tail=r(tail,"v=flt(v,85);","v=flt(v,85);v=lines(v);")
tail=r(tail,"    final(v,X,","""    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    gn=np.ones(len(q))
    for a,b,k in((.2,AT['c1'],1.7),(AT['c1'],AT['g1'],1.4),(AT['g1'],AT['i1'],1.35),(BKE,BKE+.9,1.3),(AT['i1'],AT['p1'],1.75),(AT['q1'],FL2-.1,1.7),(LMP,FRZ-.6,1.5),(FRZ,AT['ab'],1.6),(AT['ab'],AT['ca'],1.75),(AT['ca'],VC,1.5)):gn=np.maximum(gn,np.interp(q,pt(a-.02,a+.25,b-.01,b+.01),[1,k,k,1]))
    X=X*gn[:,None]
    X=dip(X,[(KNB-.14,KNB-.01,.05,.05),(AT['p1'],AT['q1']-.03,.12,.12),(FL2-.16,BKE-.01,.05,0),(FRZ-.12,FRZ-.05,.05,0),(S(40)-.1,E(40)+.35,.1,.0),(S(46)-.05,S(47)-.2,.15,.25),(VC,C['SHK']-.012,.010,0),(C['SHKE'],END_+1,.010,0)])
    SIL=[(BLACK,C['SHK']-.44,.010,0),(C['SHKE'],C['SHKE']+.02,.010,.30),(C['SHKE']+.02,END_+1,.02,.22),(KNB-.10,KNB-.01,.05,.05),(BKE-.05,BKE-.01,.03,.2)];Fx=dip(room(F,1.0,.24,.45),SIL+[(S(i)+.04,E(i),.05,k) for i,k in {0:.62,1:.8,2:.85,3:.85,21:.8,22:.7,30:.8,31:.8,32:.7,33:.75,35:.85,39:.8,40:.9}.items()]);Zx=dip(room(Z,1.0,.34,.9),SIL)
    final(v,X,""");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D");tail=r(tail,"f_under=13.5)","f_under=13,solo=Zx)")
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+tail)
# the blows: a little over the voice, less than on the road of the 100 km
open('sound.py','a').write('''
_m,_=sf.read('audio/mix.wav');_q=np.arange(len(_m))/SR;_e=np.ones(len(_m))
for _a,_d,_k in PUSH:
    _a=float(R(_a));_e=np.maximum(_e,np.interp(_q,[_a-.004,_a,_a+_d*.45,_a+_d],[1,_k,_k*.8,1]))
_y=_m*_e[:,None];_on=_e[:,None]>1;_m=np.where(_on,.70*np.tanh(_y/.70),_m);sf.write('audio/mix.wav',_m,SR)
''')
