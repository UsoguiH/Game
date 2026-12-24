import json
# builds sound.py: the instruments and effect tools of the last film, then this film's own score and cues
s=open('../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «ورقة القواعد»: V1 sound. A clock, a little wind, and few notes; mother is far up the stairs, father behind the door; warm when the light is back, and the music stops dead on «أي ورقة؟»\n'+head[head.index('import studio'):]
head=r(head,'60/116/2','60/96/2');head=r(head,"'152.6'","'%.2f'%(json.load(open('audio/tl_ref.json'))['L'][53][1]+4.6)")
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
tail=r(tail,"    final(v,X,","    q=np.arange(len(X))/SR;e=np.interp(q,[float(R(k)) for k in(S(52)-.02,S(52)+.015,E(53)+.45,E(53)+.55,E(53)+4.03,E(53)+4.08)],[1,0,0,1,1,0]);X=X*e[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[float(R(k)) for k in(S(52)-.02,S(52)+.03,E(53)+.40,E(53)+.5,E(53)+4.03,E(53)+4.09)],[1,0,0,1,1,0])[:,None]# «which note?»: everything stops\n    final(v,X,");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D")
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+tail)
