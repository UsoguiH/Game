# builds sound.py: the instruments and effect tools of the last film, then this film's own score and cues
s=open('../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «ساعة جدي»: V1 sound. A ticking tune in F at 100 for plucked strings, bells and clarinet; a D minor tiptoe for the watch; one lullaby for grandmother that loses its notes; nothing at all after «هذا أبوك»\n'+head[head.index('import studio'):]
head=r(head,'60/116/2','60/100/2');head=r(head,"'152.6'","'124.83'")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'HAP','HAP=[65,0,69,72, 0,70,69,0, 67,0,70,74, 0,72,70,0, 69,0,72,77, 0,76,74,0, 72,70,69,67, 0,64,65,0]')
head=line(head,'HB','HB=[(41,48),(43,38),(45,41),(48,41)];HC=[(57,60,65),(58,62,67),(57,60,65),(58,60,64)]')
head=line(head,'SNK','SNK=[69,0,74,73, 0,74,77,0, 76,0,74,70, 0,69,67,0, 69,0,70,74, 0,73,70,0, 69,67,65,64, 0,61,62,0]')
head=line(head,'NB','NB=[(38,45),(43,38),(43,46),(45,38)];NC=[(62,65,69),(62,67,70),(62,67,70),(61,64,69)]')
head=line(head,'LUL','LUL=[69,0,0,72, 0,0,77,0, 0,76,0,0, 74,0,72,0, 70,0,0,74, 0,0,72,0, 0,69,0,0, 67,0,0,0]')
head=line(head,'LCH','LCH=[(41,48,57),(41,48,57),(38,50,57),(38,45,53),(46,53,62),(41,48,57),(43,50,58),(48,52,58)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]# LULG: the lullaby must carry against the dance
tail=r(tail,"    final(v,X,","    q=np.arange(len(X))/SR;X=X*np.interp(q,[60.70,60.76,61.30,61.36,70.62,70.70,71.55,71.70,116.24,116.31],[1,.05,.05,1,1,.08,.08,1,1,0])[:,None]# held breath on «وقّف», on «مين أنتم», and the stop: no music from «هذا أبوك» to the end\n    final(v,X,")
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+tail)
