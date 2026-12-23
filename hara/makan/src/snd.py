# builds sound.py: the instruments and effect tools of the last film, then this film's own score and cues
s=open('../qatawa/sound.py').read()
a=s.index('# ================= SCORE');b=s.index('# ================= EFFECTS');c=s.index('# the morning');d=s.index("v,_=sf.read('audio/voice.wav')")
head,tools,tail=s[:a],s[b:c],s[d:]
def r(t,x,y):
    assert x in t,x[:50];return t.replace(x,y)
head='# «يا ليتني مكانها»: V1 sound. A skipping tune in G at 108 for the warm house; a few cold bells over an empty hall for the big one; a tiptoe in E minor for the wish; nothing at all after «يمّه»\n'+head[head.index('import studio'):]
head=r(head,'60/116/2','60/108/2');head=r(head,"'152.6'","'139.8'")
def line(t,n,new):
    i=t.index('\n'+n+'=')+1;j=t.index('\n',i);return t[:i]+new+t[j:]
head=line(head,'HAP','HAP=[74,0,71,74, 0,79,78,0, 76,0,72,76, 0,81,79,0, 78,0,74,78, 0,81,83,0, 79,78,76,74, 0,71,67,0]')
head=line(head,'HB','HB=[(43,50),(48,43),(50,45),(43,50)];HC=[(59,62,67),(60,64,67),(60,62,66),(59,62,67)]')
head=line(head,'SNK','SNK=[71,0,76,75, 0,76,79,0, 78,0,76,72, 0,71,69,0, 71,0,72,76, 0,75,72,0, 71,69,67,66, 0,63,64,0]')
head=line(head,'NB','NB=[(40,47),(45,40),(45,48),(47,40)];NC=[(59,64,67),(60,64,69),(60,64,69),(59,63,66)]')
head=line(head,'LUL','LUL=[71,0,0,74, 0,0,79,0, 0,78,0,0, 76,0,74,0, 72,0,0,76, 0,0,74,0, 0,71,0,0, 69,0,0,0]')
head=line(head,'LCH','LCH=[(43,50,59),(43,50,59),(40,52,59),(40,47,55),(48,55,64),(43,50,59),(45,52,60),(50,54,60)]')
i=head.index('def lull(');j=head.index('t=G(a)',i);head=head[:j]+'g*=1.75;t=G(a)'+head[j+6:]# LULG: the lullaby must carry against the dance
tail=r(tail,"    final(v,X,","    q=np.arange(len(X))/SR;X=X*np.interp(q,[42.15,42.22,133.04,133.10,133.55,133.8,138.88,138.92],[1,1,1,.05,.05,1,1,0])[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[138.88,138.92],[1,0])[:,None]# the light blinks and the lullaby loses a breath; from «يمّه» to the end there is only the voice\n    final(v,X,");tail=r(tail,"room(F,1.0,.24,.45),D","Fx,D")
open('sound.py','w').write(head+open('src/score.py').read()+tools+open('src/cues.py').read()+tail)
