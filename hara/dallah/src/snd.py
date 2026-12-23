# builds sound.py: the instruments and effect tools of the last film, then this film's own score and cues
s=open('../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «دلّة جدتي»: V1 sound. An Eid dance in G at 104 for strings, bells, clarinet and frame drum; a sly E minor for the cups of truth; one lullaby that turns sad and comes back warm\n'+head[head.index('import studio'):]
head=r(head,'60/116/2','60/104/2');head=r(head,"'152.6'","'138.49'")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'HAP','HAP=[67,0,71,74, 0,76,74,0, 72,0,76,74, 0,71,69,0, 71,0,74,79, 0,78,76,0, 74,76,74,71, 0,69,67,0]')
head=line(head,'HB','HB=[(43,38),(48,43),(43,40),(38,43)];HC=[(59,62,67),(60,64,67),(59,64,67),(57,62,66)]')
head=line(head,'SNK','SNK=[64,0,67,71, 0,70,71,0, 69,0,67,66, 0,63,64,0, 69,0,72,76, 0,75,72,0, 71,0,69,66, 0,63,64,0]')
head=line(head,'NB','NB=[(40,47),(40,47),(45,40),(47,40)];NC=[(59,64,67),(59,64,67),(60,64,69),(59,63,66)]')
head=line(head,'LUL','LUL=[71,0,0,74, 0,0,79,0, 0,78,0,0, 76,0,74,0, 72,0,0,76, 0,0,74,0, 0,71,0,0, 69,0,0,0]')
head=line(head,'LCH','LCH=[(43,50,59),(43,50,59),(40,47,55),(40,47,55),(48,55,64),(43,50,59),(45,52,60),(38,50,57)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]# LULG: the lullaby must carry against the dance
tail=r(tail,"    final(v,X,","    q=np.arange(len(X))/SR;X=X*np.interp(q,[114.50,114.60,117.68,117.76],[1,.03,.03,1])[:,None]# the stop: not even an echo after «كان لي»\n    final(v,X,")
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+tail)
