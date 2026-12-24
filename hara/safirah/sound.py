# «صافرة الحارس»: V1 sound. A pea whistle and the street answering it; low notes at night, a lullaby at the window, a dead stop when he stops waving, and nothing but the third whistle over the black
import studio,os
studio.E8=60/96/2
HAP=[77,0,81,84, 0,82,81,0, 79,0,77,74, 0,77,79,0, 74,0,77,82, 0,81,79,0, 81,79,77,76, 0,79,77,0]
HB=[(41,48),(38,45),(46,41),(48,41)];HC=[(60,65,69),(62,65,69),(62,65,70),(60,64,67)]
SNK=[74,0,77,76, 0,74,70,0, 69,0,73,76, 0,74,73,0, 70,0,74,79, 0,77,74,0, 73,74,76,73, 0,70,69,0]
NB=[(38,45),(45,40),(43,38),(45,38)];NC=[(57,62,65),(57,61,64),(58,62,67),(57,61,64)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][56][1]+1.6)))
R,D=warp(END);M=Bus(D);F=Bus(D);G=lambda t:Real(round(R(t)/E8)*E8)
sneaky,held,arp=[onstory(q,R) for q in(sneaky,held,arp)]
def mode(m,b,c):studio.MEL,studio.BASS,studio.CH=m,b,c
def hap(a,z,**k):mode(HAP,HB,HC);sneaky(M,G(a),z,**k)
def snk(a,z,**k):mode(SNK,NB,NC);sneaky(M,G(a),z,**k)
def st(ks,ms,a,z,g=.1,f=.3,v=.4):held(M,ks,ms,a,z,v,g,fade=f)
TA=2*np.pi;T=lambda n:np.arange(int(n*SR))/SR
# a whistled note: nearly a sine, a little breath, a little wobble
def wn(m,d):
    t=T(d+.05);f0=440*2**((m-69)/12)*(1+.006*np.sin(TA*5.6*t)*np.minimum(1,t/.15))*(1-.05*np.exp(-t/.02));p=np.cumsum(f0)/SR*TA;x=np.sin(p)+.10*np.sin(2*p)+.05*flt(rng.standard_normal(len(t)),1500,6000);return x*np.minimum(1,t/.018)*np.minimum(1,(t[-1]-t)/.05)
TA=2*np.pi
def wh(a,z,g=.10,k=0):
    t=G(a)
    while t<R(z):
        m=HAP[k%32]
        if m:M.add(wn(m+12,E8*(1.7 if not HAP[(k+1)%32] else .85)),t,g,.12,.35)
        t+=E8;k+=1
def clapm(a,z,g=.12):
    t=G(a);k=0
    while t<R(z):
        if k%4==2:M.add(CL[k%5],t,g,.2,.3);M.add(perc('Tamb1-Hit*'),t,g*.45,-.3,.3)
        t+=E8;k+=1
CL=[]
for i in range(9):
    n=int(.11*SR);x=flt(rng.standard_normal(n),700+90*i,2600+260*i)*np.exp(-np.arange(n)/SR/(.012+.0012*i));CL.append(x/np.abs(x).max())
def stab(t,ms=(48,55,60,64),g=1):
    t=R(t)
    for m in ms:play(M,'tbn',m,t,.9,None,.30*g,.4,0)
    play(M,'tuba',ms[0],t,.9,None,.42*g,.3,0);M.add(perc('Timpani/Timpani1_Hit*'),t,.4*g,0,.4)
def wah(t,ms=(58,57,56,55),d=.24,g=.3):
    for i,m in enumerate(ms):play(M,'tbn',m,R(t+i*d),.6,d*(.8 if i<len(ms)-1 else 2.6),g,.3,0);play(M,'bsn',m-12 if m>50 else m,R(t+i*d),.6,d,g*.8,.3,0)
def fan(t,g=1.):
    for d,ms in((0,(60,64,67)),(.16,(60,64,67)),(.32,(60,64,67)),(.48,(65,69,72)),(.86,(67,71,74)),(1.05,(72,76,79))):
        for m in ms:play(M,'tbn',m-12,R(t+d),.85,.5 if d>=1 else .13,.24*g,.4,0)
        play(M,'glock',ms[-1]+12,R(t+d),.6,None,.14*g,.5,.002)
def drops(t,ms,g=.16,d=.34):
    for i,m in enumerate(ms):play(M,'glock',m,R(t+i*d),.45,None,g,.8,.002);play(M,'harp',m-12,R(t+i*d),.4,None,g*.9,.6,.002)
def xr(t,ms,d=.06,g=.2):
    for i,m in enumerate(ms):play(M,'xylo',m,R(t+i*d),.6,None,g,.3,.002)
LUL=[69,0,0,72, 0,0,77,0, 0,76,0,0, 74,0,72,0, 70,0,0,74, 0,0,72,0, 0,69,0,0, 67,0,0,0]
LCH=[(41,48,57),(41,48,57),(38,50,57),(38,45,53),(46,53,62),(41,48,57),(43,50,58),(48,52,58)]
def lull(a,z,g=1.,pad=0,flute=0,k=0,slow=1.25):
    g*=1.75;t=G(a)
    while t<R(z):
        m=LUL[k%32]
        if m:
            play(M,'glock',m+12,t,.5,None,.17*g,.6,.002);play(M,'harp',m,t,.5,None,.25*g,.5,.002)
            if flute:play(M,'flute',m,t,.5,None,.16*g*flute)
        if k%4==0:
            ch=LCH[(k//4)%8];[play(M,'harp',q,t+i*.07,.42,None,.17*g) for i,q in enumerate(ch)];play(M,'bass',ch[0],t,.5,None,.34*g)
        t+=E8*slow;k+=1
    if pad:st('vsus',[60,64,67],a,z,.07*pad,.5);st('csus',[48,55],a,z,.10*pad,.5)
def run(a,z,g=1,maj=0):
    t=G(a);k=0
    while t<R(z):
        q=[48,55,52,55,48,57,53,55] if maj else [45,52,48,52,44,52,47,52]
        play(M,'cpz',q[k%8],t,.7,None,.34*g);play(M,'vpz',q[(k+3)%8]+12,t,.55,None,.22*g)
        if k%4==0:play(M,'bass',([48,45,41,43] if maj else [45,45,41,40])[(k//8)%4],t,.8,None,.7*g);M.add(perc('BDrumNewhit_v2_rr1*')*.5,t,.34*g,0,.2)
        if k%4==2:M.add(perc('Snare2-taps*'),t,.09*g,.1,.2)
        if k%2:M.add(perc('Claves1_Hit_v1_rr1*'),t,.035*g,.4,.3)
        t+=E8/2;k+=1
SAD=[74,0,0,77, 0,0,76,0, 0,72,0,0, 69,0,0,0, 70,0,0,74, 0,0,72,0, 0,69,0,0, 64,0,0,0]
SCH=[(38,50,57),(38,50,57),(36,48,55),(33,45,52),(34,46,53),(41,48,53),(43,50,58),(33,45,52)]
def sad(a,z,g=1.,flute=1,k=0,slow=1.4):
    g*=1.6;t=G(a)
    while t<R(z):
        m=SAD[k%32]
        if m:
            play(M,'harp',m-12,t,.42,None,.22*g,.6,.002)
            if flute:play(M,'flute',m,t,.45,None,.17*g*flute,.5)
        if k%4==0:
            ch=SCH[(k//4)%8];[play(M,'harp',q,t+i*.09,.35,None,.15*g) for i,q in enumerate(ch)];play(M,'bass',ch[0],t,.4,None,.3*g)
        t+=E8*slow;k+=1
# frame drum: dum .. tak tak .  dum . tak .
def duff(a,z,g=.3):
    t=G(a);k=0
    while t<R(z):
        q=k%8
        if q in(0,4):M.add(perc('BDrumNewhit_v2_rr1*'),t,g,0,.2)
        if q in(2,3,6):M.add(perc('Tamb1-Hit*'),t,g*.30,.3,.3);M.add(CL[k%5],t,g*.26,-.2,.25)
        t+=E8;k+=1
def eid(a,z,g=1.,clap=0,**k):
    hap(a,z,**{**dict(lead=g,comp=1.05*g,counter=.8*g,perco=1.1*g),**k});duff(a,z,.30*g)
    if clap:clapm(a,z,clap)
def rarp(a,z,ms=(53,57,60,65,69,72,77,81),g=.5,k='harp'):# the harp played backwards: every note swells instead of dying, and stops dead at z
    d=float(R(z))-float(R(a));B=Bus(d+1);n=int(d*SR)
    for i,m in enumerate(ms):play(B,k,m,i*d/len(ms)*.8,.6,None,1,0,.002)
    x=B.b[:n][::-1].copy();x*=(np.linspace(.25,1,n)**1.5)[:,None];x[-60:]*=np.linspace(1,0,60)[:,None];i0=int(R(a)*SR);M.b[i0:i0+n]+=x*g;M.send[i0:i0+n]+=x*g*.3
COLD=[83,0,0,0, 0,0,79,0, 0,0,0,0, 78,0,0,0, 0,0,0,0, 76,0,0,0, 0,0,71,0, 0,0,0,0]
def cold(a,z,g=1.,k=0):# a few bells a long way from each other
    t=G(a)
    while t<R(z):
        m=COLD[k%32]
        if m:play(M,'glock',m,t,.4,None,.17*g,.9,.002);play(M,'harp',m-24,t,.32,None,.20*g,.9,.002)
        t+=E8;k+=1
# ================= SCORE   D minor, night. Low fifths a step nearer each hour; nothing under the whistles. F major for the two at the window. It stops dead when he stops waving
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
W0=.05;Wp=[A(0,6)+d for d in(0,.30,.60)];W2=S(2)-.50;W3=[S(3)+d for d in(0,.20,.40)];W6=E(6)+.12;W8=[E(8)+.12,E(8)+.86];W11=S(11)-.68;W12=S(12)-.68;W13=S(13)-.72;W42=E(42)+.10;W54=S(54)-.70;W55=S(55)-.72;BLK=S(56)-.80;STOP=S(50)-.10;OFF=A(14,1)-.02;OFFN=A(21,1)-.04
# the hook: the whistle first and alone, then a held breath under her
lowm(.35,S(1)+.1,.10,.5);bell((1.25,86),(1.95,81),(2.70,82));hi_(A(0,4),Wp[0]-.05,.04);trm(S(1)-.1,E(1)+.15,.07,(38,45),.3);drops(S(1)+.05,(86,82,81,77,74),.09,.34);stab(A(1,2)-.06,(38,44,50,56),.22);hi_(A(1,2),E(1)+.2,.05,(80,81),.2)
# what they mean: one, all is well; three, hide
lull(S(2)+.25,E(2)+.25,.7,pad=.4);trm(S(3)-.2,E(3)+.2,.075,(38,39),.2);[stab(S(3)+d,(38+k,44+k,50+k),.10+.03*k) for k,d in enumerate((0,.20,.40))]
snk(S(4)-.1,E(4)+.3,lead=.45,comp=.65,counter=.4,perco=.25)
# tonight
lowm(S(5)-.2,S(6)-.3,.08);cold(S(5),S(6)-.4,.9)
hour(S(6)-.25,(38,45,53,57),.11);lowm(S(6),W6-.05,.07);snk(S(7)-.15,E(7)+.3,lead=.45,comp=.65,counter=.4,perco=.3)
hour(S(8)-.23,(39,46,54,58),.14);lowm(S(8),W8[0]-.05,.08);trm(W8[1]+.55,E(9)+.35,.06,(39,40),.4);hi_(S(9),E(9)+.4,.05,(75,76))
hour(S(10)-.30,(40,47,55,59),.18);trm(S(10),W11-.10,.08,(40,41),.4);hi_(A(10,1),W11-.05,.05,(76,77),.4)
trm(W11+.6,W12-.12,.07,(40,41),.3);trm(W12+.6,W13-.12,.085,(41,42),.3);hi_(S(12),W13-.1,.06,(77,78),.4);stab(W13+.02,(35,41,47,53),.30);trm(W13+.6,OFF,.09,(35,36),.3)
stab(OFF,(33,39,45,51),.26);lowm(OFF+.1,S(15)-.4,.085,.3);cold(OFF+.3,S(15)-.4,.8);hi_(A(14,5),S(15)-.1,.06,(78,79),.6);stab(S(15)-.40,(38,44,50,56),.24);trm(S(15)-.35,S(16)-.35,.07,(38,39),.3)
# the long shadow: one low step after another
for k,t in enumerate(np.arange(S(16)-.30,S(18)-.3,1.21)):st('csus',[33+(k%4),40+(k%4)],t,t+1.15,.105,.25);bell((t+.62,81-(k%3)))
trm(S(16)-.2,S(18)-.3,.05,(33,34),.8);hi_(S(17),E(17)+.4,.05,(75,76),.5);stab(A(18,1)-.05,(41,47,53,59),.17);trm(S(18)-.1,S(20)-.2,.075,(41,42),.3)
[bell((t,84+i%2)) for i,t in enumerate(np.arange(S(19)-.1,E(20)+.1,.30))];trm(S(20)-.15,OFFN,.09,(42,43),.3);hi_(S(20),OFFN,.055,(78,79),.5)
stab(OFFN,(33,39,45,51),.24);hi_(OFFN+.4,S(22)-.3,.085,(83,84),.9);trm(OFFN+.3,S(22)-.2,.085,(33,34),.5);stab(E(21)+1.22,(35,41,47,54),.22)
lowm(S(22)-.1,A(22,2),.09,.4);arp(M,[74,69,65,62,57,50],A(22,2)-.03,.10,g=.20);lowm(A(22,2)+.2,S(23)-.3,.05,.8)
# him
sad(S(23)-.2,S(24)-.2,.55,flute=0);lull(S(24)-.2,S(25)-.5,.95,pad=.9,flute=.7,slow=1.35);arp(M,[53,57,60,65,69,72],A(24,5)-.05,.05,g=.18)
# the morning, and what mother says
hap(S(25)-.4,E(26)+.2,lead=.55,comp=.8,counter=.6,perco=.6);wah(A(27,1)-.02,(58,57,56),.24,.16);lowm(A(27,1),S(29),.07,.4)
stab(A(29,1)-.05,(38,45,53,57),.13);cold(S(29),S(30),.9);lowm(S(29),S(31)-.1,.075);sad(S(30)-.05,E(31)+.05,.8);stab(E(31)+.10,(38,44,50,56),.20);hi_(E(31)+.15,S(32)-.1,.045)
lowm(S(32)-.2,S(35)-.2,.07);cold(S(32),S(33),.8);bell((S(33),81),(S(33)+.7,84));drops(A(33,2),(69,72,74,77),.09,.30);rarp(A(34,2),S(35)-.25,(50,53,57,62,65,69),.28);stab(S(35)-.05,(41,48,57,60),.16);arp(M,[53,57,60,65,69,72,77,81],S(35)-.02,.055,g=.20)
# grandmother
sad(S(36)-.2,A(37,2)-.1,.85);lull(A(37,2)-.05,S(39)-.1,.9,pad=.8,slow=1.3);sad(S(39)-.05,S(40)-.4,.95,flute=1,k=8)
# the window: the warmest the film gets
lull(S(40)-.3,S(41)-.2,1.05,pad=1.,flute=.6,slow=1.35);hour(S(41)-.12,(41,48,57,60),.10);low(S(41),W42-.05,.05,.4)
lull(S(43)-.1,S(46)-.12,1.15,pad=1.2,flute=.8,slow=1.3);arp(M,[53,57,60,65,69,72],A(45,2)-.05,.05,g=.17)
lull(S(46)-.12,STOP+.4,1.45,pad=1.7,flute=1.1,k=0,slow=1.22);st('vsus' if 0 else 'csus',[53,60],S(47)-.1,STOP+.3,.09,.8);arp(M,[53,57,60,65,69,72,77,81,84],S(48)-.05,.06,g=.22)
# he looks behind them
stab(A(51,1)-.03,(33,39,45,51),.24);trm(A(51,1),S(53)-.1,.06,(33,34),1.0);hi_(S(52),S(53),.045,(75,76),.8);trm(S(53),W54-.06,.085,(34,35),.4);hi_(E(55)+.15,BLK-.05,.075,(82,83),2.0);trm(E(55)+.2,BLK-.05,.08,(33,34),2.0)
# ================= EFFECTS: CC0 recordings, and cartoon sounds and cat voices made here from scratch
f=lambda x,t,*a:F.add(x,R(t),*a)
nz=lambda x:x/np.abs(x).max()
def whip(t,p=0,g=.34):f(whoosh(.34,1,5200),t-.14,g,p,.15)
thud=lambda t,g=.6,s=-4:f(fx('Effects/Footsteps/largethud.ogg',s),t,g,0,.25)
step=lambda t,g=.2,s=-3,p=0,i=0:f(fx(f'Effects/Footsteps/heelsclack{1+i%5}.ogg',s,None,2600),t,g,p,.15)
def walk(a,z,d,g=.18,s=-3,p=0):[step(x,g,s,p,i) for i,x in enumerate(np.arange(a,z,d))]
pop=lambda t,g=.2,s=0,p=0:f(fx('Effects/pop.ogg',s),t,g,p,.2)
shim=lambda t,g=.12,n=3:f(fx(f'p:BellTree_Stroke{n}*'),t,g,.2,.5)
click=lambda t,g=.4,s=0,p=0:f(fx('k:switch_002.wav',s),t,g,p,.12)
cloth=lambda t,g=.24,s=-4:f(fx('Effects/card_drag.ogg',s,None,4200,z=.4),t,g,.1,.2)
def slide(t,a,b,d,g=.2,p=0):# slide whistle, a and b are notes
    x=T(d);m=a+(b-a)*(x/d)**(.8 if b>a else 1.4);ph=np.cumsum(440*2**((m-69)/12)*(1+.012*np.sin(TA*7*x)))/SR*TA;y=(np.sin(ph)+.22*np.sin(3*ph)*.5+.12*np.sin(2*ph)+.04*rng.standard_normal(len(x)))*np.minimum(1,x/.02)*np.minimum(1,(d-x)/.03);f(nz(y),t,g,p,.25)
def boing(t,g=.3,s=0,d=.7,p=0):# a ruler on the edge of a desk
    x=T(d);w=10+8*x/d;ph=np.cumsum(150*2**(s/12)*(1+.55*np.exp(-x*2.2)*np.sin(TA*np.cumsum(w)/SR)))/SR*TA;y=sum(np.sin(h*ph)/h**.9 for h in range(1,9))*np.exp(-x*4.6)*np.minimum(1,x/.004);f(nz(flt(y,120,3800)),t,g,p,.2)
def meow(t,g=.3,s=0,d=.62,p=0,rv=.25,kind=0):# mi-a-ow: a buzzing throat through three moving formants
    x=T(d);u=x/d;f0=np.interp(u,[0,.12,.35,.7,1],([430,610,700,560,380],[520,760,700,740,820],[360,480,520,430,300])[kind])*2**(s/12)*(1+.012*np.sin(TA*7.5*x));ph=np.cumsum(f0)/SR*TA;y=np.zeros(len(x))
    F1=np.interp(u,[0,.15,.45,.8,1],[380,520,1050,820,480]);F2=np.interp(u,[0,.15,.45,.8,1],[2100,2700,1900,1250,900]);F3=np.interp(u,[0,.5,1],[3400,3500,3000]);k=2**(s/30)
    for h in range(1,24):
        q=h*f0;A=(1/(1+((q-F1*k)/190)**2)+.75/(1+((q-F2*k)/260)**2)+.32/(1+((q-F3*k)/380)**2)+.03)/h**.35;y+=np.where(q<11000,A,0)*np.sin(h*ph+h*h*.3)
    e=np.interp(u,[0,.07,.2,.55,.85,1],[0,.45,1,.9,.4,0]);y=(nz(y)+.05*flt(rng.standard_normal(len(x)),2000,7000))*e;f(nz(y),t,g,p,rv)
def mrr(t,g=.14,s=0,p=0):# a little chirped purr
    d=.28;x=T(d);f0=np.linspace(330,560,len(x))*2**(s/12);ph=np.cumsum(f0)/SR*TA;y=sum(np.sin(h*ph)/h for h in range(1,9))*(.55+.45*np.sin(TA*27*x))*np.sin(np.pi*x/d);f(nz(flt(y,300,5000)),t,g,p,.2)
def purr(a,z,g=.10,p=0):
    x=T(z-a);y=flt(rng.standard_normal(len(x)),60,420)*np.maximum(0,np.sin(TA*24*x))**2*(.55+.45*np.sin(TA*.55*x))*np.minimum(1,x/.3)*np.minimum(1,(x[-1]-x)/.3);f(nz(y),a,g,p,.1)
def psst(a,z,g=.05,p=0):# whispering, no words
    t=a
    while t<z:
        n=.06+.09*rng.random();x=flt(rng.standard_normal(int(n*SR)),2200+1500*rng.random(),7500)*np.hanning(int(n*SR));f(nz(x),t,g*(.6+.4*rng.random()),p,.2);t+=n+.02+.05*rng.random()
def chirp(t,g=.12,p=.2):
    for i in range(5):
        d=.07;x=T(d);ph=np.cumsum(3000+1500*np.sin(np.pi*x/d)+300*(i%2))/SR*TA;f(np.sin(ph)*np.hanning(len(x)),t+i*.105,g,p,.4)
def claps(a,z,g=.05,n=34):# people clapping, each on his own beat
    for i in range(n):
        t=a+rng.random()*.3;w=.21+.12*rng.random();q=CL[i%9];p=rng.random()*1.6-.8;k=.5+.5*rng.random()
        while t<z:f(q,t,g*k*min(1,(z-t)/.5,.3+(t-a)*2),p,.25);t+=w*(1+.12*rng.standard_normal())
def crunch(t,g=.18,p=0):
    for i in range(7):n=int(.028*SR);f(nz(flt(rng.standard_normal(n),900,5200)*np.exp(-np.arange(n)/SR/.007)),t+i*.021+rng.random()*.01,g*(1-.09*i),p,.08)
def rustle(a,z,d,g=.05,p=0):[f(fx('Effects/Footsteps/snowstep%d.ogg'%(1+i%4),5,500,6000,z=.12,fade=.05),x,g*(.7+.3*(i%3)/2),p+.5*np.sin(i),.1) for i,x in enumerate(np.arange(a,z,d))]
cry=lambda n,s=0,z=1.0:fx(f'Voice/Human/{n}.ogg',s,None,7000,z=z,fade=.15)
def crowd(a,z,g=.06,s=0):# a market far off: the recorded laugh, slowed and layered until no word is left
    q=fx('Items/Toys/sitcom_laugh.ogg',-9+s,180,1700,z=5,fade=.6);q[:int(.5*SR)]*=np.linspace(0,1,int(.5*SR));t=a;i=0
    while t<z:n=int(min(len(q),(z-t)*SR));y=q[:n].copy();k=min(n//2,int(.5*SR));y[-k:]*=np.linspace(1,0,k);f(y,t,g,(-1)**i*.5,.3);t+=1.6;i+=1
crick=lambda a,z,g=.018:[f(fx('p:Sleighbells*Hit*',14,5200,None,z=.10,fade=.05),x+d,g,-.5,.4) for x in np.arange(a,z,.9) for d in(0,.11,.22)]
laugh=lambda t,g=.14,s=4,z=1.4,p=0,n='':f(fx(f'Items/Toys/sitcom_laugh{n}.ogg',s,250,6000,z=z,fade=.4),t,g,p,.2)
def grain(d,lo,hi,k):n=int(d*SR);return nz(flt(rng.standard_normal(n),lo,hi)*np.exp(-np.arange(n)/SR/k))
def coals(a,z,g=.05):# embers: tiny ticks over a low breath
    x=T(z-a);y=flt(rng.standard_normal(len(x)),90,480)*(.6+.4*np.sin(TA*.7*x))*np.minimum(1,x/.2)*np.minimum(1,(x[-1]-x)/.2);f(nz(y),a,g*.45,0,.1);t=a
    while t<z:f(grain(.02,1200+2500*rng.random(),7500,.0022),t,g*(.4+1.4*rng.random()**2),rng.random()*.8-.4,.15);t+=.03+.17*rng.random()
def steamy(a,z,g=.06):x=T(z-a);y=flt(rng.standard_normal(len(x)),1800,7500)*np.sin(np.pi*x/x[-1])**.7;f(nz(y),a,g,.1,.3)
def pour(a,z,g=.16,p=0):# a thin stream: many small bubbles, the note climbs as the cup fills
    t=a;L=z-a
    while t<z:
        u=(t-a)/L;d=.022+.03*rng.random();x=T(d);f0=(520+900*u)*(1+.5*rng.random());y=np.sin(TA*(f0*x+f0*2.2*x*x))*np.exp(-x/(d*.32));f(y,t,g*(.35+.65*rng.random()),p+.2*rng.random()-.1,.12);t+=.008+.014*rng.random()
    x=T(L);y=flt(rng.standard_normal(len(x)),900,5200)*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.05);f(nz(y),a,g*.35,p,.12)
def sip(t,g=.2,s=0):# a small noisy slurp and a gulp
    d=.34;x=T(d);w=flt(rng.standard_normal(len(x)),900*2**(s/12),4200*2**(s/12))*(.55+.45*np.sign(np.sin(TA*(26+30*x)*x)))*np.sin(np.pi*np.minimum(1,x/d))**.8*(.4+x/d);f(nz(w),t,g,0,.12);gulp(t+.42,g*1.2,s)
def gulp(t,g=.2,s=0):
    for i in range(2):d=.075;x=T(d);f(np.sin(TA*np.cumsum((210+i*70)*2**(s/12)*(1+1.2*(x/d)**2))/SR)*np.sin(np.pi*x/d),t+i*.085,g*(1-.3*i),0,.12)
def truthS(t,g=.11):shim(t,g,2);boing(t+.02,g*1.7,5,.55);[pop(t+.03+i*.05,g*.6,8+i*3,.3*(-1)**i) for i in range(4)]
coin=lambda t,g=.12,s=0,p=0:f(fx(f'Items/Dice/coin{1+int(rng.integers(3))}.ogg',s,None,9000),t,g,p,.25)
def coinsS(a,z,n,g=.10):[coin(a+(z-a)*rng.random()**1.6,g*(.5+.6*rng.random()),int(rng.integers(-2,6)),rng.random()*1.2-.6) for _ in range(n)]
def smash(t,g=.6):
    thud(t,g*.6,2)
    for i,(d,s) in enumerate(((0,2),(.03,7),(.06,-1),(.10,11),(.16,5),(.22,14),(.31,9),(.42,12))):f(fx(f'k:glass_00{1+i%6}.wav',s),t+d,g*(.55-.05*i),(-1)**i*.4,.3)
clink=lambda t,g=.12,s=0,p=0:f(fx('k:glass_001.wav',s,None,7000),t,g,p,.3)
def paper(t,g=.16,p=0,s=2):f(fx('Effects/card_drag.ogg',s,500,7500,z=.22,fade=.08),t,g,p,.15)
def boom(t,g=.3,p=0):# a firework far over the roofs
    x=T(.9);y=np.sin(TA*np.cumsum(38+70*np.exp(-x*16))/SR)*np.exp(-x*5)+.35*flt(rng.standard_normal(len(x)),60,900)*np.exp(-x*7);f(nz(y),t,g,p,.6)
    for i in range(26):f(grain(.02,1800,8000,.002),t+.12+rng.random()*.9,g*.16*rng.random(),p+rng.random()*.6-.3,.5)
def rise(t,d,g=.05,p=0):x=T(d);ph=np.cumsum(900+1500*(x/d))/SR*TA;f(np.sin(ph)*np.sin(np.pi*x/d)*(1+.3*np.sin(TA*30*x)),t,g,p,.6)
def rain(a,z,g=.10):
    x=T(z-a);y=flt(rng.standard_normal(len(x)),700,6500)*np.minimum(1,x/.4)*np.minimum(1,(x[-1]-x)/.35);f(nz(y),a,g,0,.2);t=a
    while t<z:f(grain(.015,1500,6000,.002),t,g*.7*rng.random(),rng.random()*1.6-.8,.2);t+=.02+.05*rng.random()
def scr(a,z,g=.12):x=T(z-a);y=flt(rng.standard_normal(len(x)),1500,6200)*(.5+.5*np.abs(np.sin(TA*7*x)))*np.minimum(1,x/.02)*np.minimum(1,(x[-1]-x)/.03);f(nz(y),a,g,.1,.1)
tick=lambda t,g=.12,s=0:f(fx('k:tick_001.wav',s),t,g,.1,.25)
gasp=lambda t,g=.15,s=4:f(fx('Effects/quick_exhale.ogg',s),t,g,0,.3)
def stamp(t,g=.8):thud(t,g,0);click(t,.4,-7);f(fx('Items/Toys/card_tube_bonk.ogg',-6),t,g*.4,0,.2)
tock=lambda t,g=.12,p=0:(f(fx('k:tick_001.wav',-5),t,g,p,.2),f(grain(.018,1500,5200,.0025),t,g*.8,p,.2))
def tt(a,z,d=.5,g=.10):# the watch: tick higher than tock
    for i,t in enumerate(np.arange(a,z,d)):f(fx('k:tick_001.wav',-2 if i%2 else 2),t,g,.05,.18);f(grain(.014,2400 if i%2 else 3400,8000,.0018),t,g*.7,.05,.15)
def rew(a,z,g=.30):# time going back: a swell of air that is cut off, a falling whirr, ticks that crowd together
    d=z-a;x=T(d);u=x/d;y=flt(rng.standard_normal(len(x)),500,6200)*(u**1.8)*np.minimum(1,(d-x)/.015);f(nz(y),a,g*.62,0,.1)
    q=(62+20*np.sin(np.pi*u)-10*u);ph=np.cumsum(440*2**((q-69)/12)*(1+.03*np.sin(TA*17*x)))/SR*TA;f(nz((np.sin(ph)+.4*np.sin(2*ph))*np.sin(np.pi*np.minimum(1,u))**.6),a,g*.30,.2*np.sin(a),.25)
    t=a;s=.10
    while t<z:f(fx('k:tick_001.wav',int(6*(t-a)/d)),t,g*.42,.3*np.sin(t*30),.1);t+=s;s=max(.028,s*.90)
    click(z,g*1.1,2);shim(z-.02,g*.25,2)
def lost(t,g=.13):# a memory climbs out of her head and goes to dust
    pop(t+.02,g*1.2,5);rise(t+.05,.95,g*.30);[f(fx('k:glass_001.wav',9+i*2,None,9000),t+1.16+i*.045,g*(.6-.08*i),.4*(-1)**i,.5) for i in range(6)];f(whoosh(.5,6,8000),t+1.05,g*.9,0,.4)
def engine(a,z,g=.3,p0=.8,p1=-.8,near=.5,s=0):# a car: low growl and tyres, loudest at `near`
    d=z-a;x=T(d);u=x/d;e=np.exp(-((u-near)/.28)**2);f0=(74-16*np.clip((u-near)*4,-1,1))*2**(s/12);ph=np.cumsum(f0)/SR*TA;y=(sum(np.sin(h*ph+h)/h for h in range(1,12))*.5+flt(rng.standard_normal(len(x)),200,2600)*1.1)*e*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.05);y=nz(y);m=len(x)//2;n=8
    for i in range(n):
        i0,i1=int(i*len(x)/n),int((i+1)*len(x)/n);k=int(.01*SR);seg=y[i0:min(len(y),i1+k)].copy();seg[:k]*=np.linspace(0,1,k) if i else 1
        if i<n-1:seg[-k:]*=np.linspace(1,0,k)
        f(seg,a+i0/SR,g,p0+(p1-p0)*i/(n-1),.12)
def horn(t,d=.5,g=.16,p=.5):
    x=T(d);y=sum(np.sign(np.sin(TA*q*x))*.5+np.sin(TA*q*x) for q in(392,494))*np.minimum(1,x/.01)*np.minimum(1,(d-x)/.04);f(nz(flt(y,300,3200)),t,g,p,.3)
bounce=lambda t,g=.2,s=0,p=0:(f(fx('Items/Toys/card_tube_bonk.ogg',-9+s,None,1800),t,g,p,.15),thud(t,g*.45,3+s))
sob=lambda t,g=.10,s=5:f(fx('Effects/quick_exhale.ogg',s,None,5000),t,g,0,.35)
def squeak(t,g=.08):x=T(.16);f(nz(np.sin(np.cumsum(1500+900*np.sin(np.pi*x/.16))/SR*TA)*np.hanning(len(x))),t,g,.1,.2)
def key(t,g=.4):[f(fx('p:Ratchet1-Slow*',6,900,6000,z=.10,fade=.03),t+i*.09,g*.35,.1,.1) for i in range(3)];click(t+.30,g,-6);thud(t+.31,g*.35,8)
def bong(t,g=.3,s=0,d=2.6,p=0):# a wall clock striking, deep in its case
    x=T(d);f0=233*2**(s/12);y=sum(a*np.sin(TA*f0*q*x+i)*np.exp(-x*k) for i,(q,a,k) in enumerate(((.5,.55,1.1),(1,1,1.5),(1.19,.5,2.0),(1.5,.35,2.4),(2,.55,2.8),(2.74,.3,4.2),(3.76,.16,6.5),(5.1,.09,10))))*np.minimum(1,x/.003);f(nz(y),t,g,p,.45);thud(t,g*.35,2)
def clk_(a,z,d=.5,g=.12):[tock(t,g*(1 if i%2 else .75),.1) for i,t in enumerate(np.arange(a,z,d))]
def hush(a,z,g=.03):# the air of a very big room
    x=T(z-a);y=flt(rng.standard_normal(len(x)),70,520)*np.minimum(1,x/.4)*np.minimum(1,(x[-1]-x)/.4);f(nz(y),a,g,0,.3)
def snor(t,g=.16,s=0):# in through the nose, out through the lips
    d=.85;x=T(d);w=flt(rng.standard_normal(len(x)),110,1500)*np.maximum(0,np.sin(TA*(27+5*x)*x))**1.5*np.sin(np.pi*x/d)**.7;f(nz(w),t,g,-.1,.15);x=T(.55);f(nz(flt(rng.standard_normal(len(x)),700,3800)*np.sin(np.pi*x/.55)),t+1.0,g*.28,-.1,.2)
knock=lambda t,g=.5:(f(fx('Items/Toys/card_tube_bonk.ogg',-4,None,3000),t,g,.1,.25),thud(t,g*.5,5))
smack=lambda t,g=.25:(pop(t,g,7),squeak(t-.10,g*.18))
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.sin(np.pi*x/d)**.8;f(nz(y),t,g,p,.25)
def kn(t,g=1.,s=0,rv=.35,rat=0,lo=None):
    f(fx('p:LogDrumLo_MedM_v3_rr%d*'%(1+int(t*37)%2) if 0 else 'p:LogDrumLo_MedM_v2_rr%d*'%(1+int(t*37)%2),-5+s,None,3000,z=.3,fade=.2),t,.6*g,0,rv);f(fx('p:BDrumNewhit_v3_rr1*',9+s,None,1500,z=.22,fade=.12),t,.62*g,0,rv);f(fx('Effects/Footsteps/largethud.ogg',6+s,None,3200,z=.3,fade=.15),t,.55*g,0,rv);f(fx('p:Claves1_Hit_v1_rr1*',-14+s,None,2600,z=.12,fade=.06),t+.004,.42*g,.05,rv*.8)
    if rat:f(fx('p:Ratchet1-Fast*',-3,600,5200,z=.16,fade=.08),t+.03,.12*rat,.2,.2);f(fx('k:switch_002.wav',-6),t+.05,.18*rat,.2,.2)
def wind(a,z,g=.3):
    for i,x in enumerate(np.arange(a,z,.45)):
        q=.6+.4*np.sin(i*1.7);f(whoosh(1.2,-6+3*np.sin(i*1.1),2600),x,g*q,.6*np.sin(i*.9),.3)
def bolt(t,g=.4):click(t,g,-5);f(fx('p:Ratchet1-Fast*',-6,None,4200,z=.22,fade=.08),t+.03,g*.5,.1,.3);click(t+.22,g*1.1,-8)
def lines(v):# mother from the top of the stairs, father through the door, and the little one a bit smaller than her
    import json;L=json.load(open('audio/tl.json'))['L'];v=v.copy();n=int(1.5*SR);tt_=np.arange(n)/SR
    def room_(i,lo,hi,dry,wet,k,gain,tail,pre=.02):
        a,b=[int(q*SR) for q in L[i][:2]];b=min(len(v),b+int(.05*SR));x=v[a:b].copy();m=int(tail*SR);y=np.zeros(min(len(v)-a,len(x)+m));y[:len(x)]=x;y=flt(y,lo,hi)
        ir=rng.standard_normal(n)*np.exp(-tt_/k);ir=np.concatenate([np.zeros(int(pre*SR)),ir]);ir=flt(ir,lo,hi*.8);ir/=np.sqrt((ir**2).sum());w=fftconvolve(y,ir)[:len(y)]
        o=dry*y+wet*w;o*=np.minimum(1,np.arange(len(o))[::-1]/(.25*SR));o*=np.sqrt((x**2).mean())/np.sqrt((o[:len(x)]**2).mean()+1e-9)*gain;v[a:b]=0;v[a:a+len(o)]+=o
    room_(16,240,5200,.80,.46,.36,.78,1.0,.045)
    room_(23,120,2300,1.,.26,.12,.98,.4,.008)
    return v
def far(a,z,x,g):pass
def heartS(a,z,g=.35):
    t=a
    while t<z:u=.55+.45*(t-a)/(z-a);thud(t,g*u,-9);thud(t+.24,g*.6*u,-8);t+=.69
def powerdn(t,g=.3):# the mains going: a hum that sinks, and a clack
    click(t,g*1.2,-6);x=T(.7);ph=np.cumsum(100*2**(-1.6*x/.7))/SR*TA;f(nz(sum(np.sin(h*ph)/h for h in(1,2,3,5)))*np.exp(-x*4),t,g*.5,0,.2)
def powerup(t,g=.3):click(t,g*1.3,-3);x=T(.9);ph=np.cumsum(50*2**(1.0*np.minimum(1,x/.35)))/SR*TA;f(nz(sum(np.sin(h*ph)/h for h in(1,2,3,5)))*np.minimum(1,x/.1)*np.exp(-np.maximum(0,x-.3)*5),t,g*.42,0,.2)
def matchS(t,g=.3):x=T(.55);f(nz(flt(rng.standard_normal(len(x)),1500,8500)*np.where(x<.16,.55*(x/.16),np.exp(-(x-.16)*7))),t,g,.1,.15)
def flameS(a,z,g=.02):coals(a,z,g)
night=lambda a,z,w=.10,k=.10:(wind(a,z,w),clk_(np.ceil(a*2)/2,z,.5,k))
def clkin(i,on,g=.30,k=.17):# the wall clock, close: the cut, one stroke, its tick
    t=S(i)-.15;f(whoosh(.4,-4,3000),t-.06,.20,0,.2);bong(t+.05,g,-2);tt(t+.35,on,.5,k)
WB=Bus(D);WG=.52# the whistles have a bus of their own, not levelled against the rest
def pea(t,d=.55,g=.6,p=0,s=0,echo=1,lo=600):# a pea whistle: two close tones, chopped by the pea going round, breath behind them, and the street answering
    x=T(d);n=len(x);r=27+5*np.sin(np.pi*x/d);tr=np.cumsum(r)/SR*TA;up=np.minimum(1,x/.035);f0=2820*2**(s/12)*(.93+.07*up)*(1+.016*np.sin(tr));ph=np.cumsum(f0)/SR*TA
    y=np.sin(ph)+.55*np.sin(ph*1.085+1)+.22*np.sin(2*ph)+.07*np.sin(3*ph);y*=.60+.40*np.sin(tr+.6);y+=.16*flt(rng.standard_normal(n),1800,7500)*(.6+.4*np.sin(tr));y*=np.minimum(1,x/.012)*np.minimum(1,(d-x)/.045);y=nz(y)
    f=lambda q,at,k,pan,rv:WB.add(q,R(at),k*WG,pan,rv)
    f(y,t,g,p,.35)
    if echo:
        e=nz(flt(y,900,3400))
        for k,(dt,a) in enumerate(((.17,.30),(.36,.19),(.61,.11),(.93,.06))):f(e,t+dt,g*a*echo,p+.6*(-1)**k,.6)
def duckW(Y):# the echo gives way to the word that counts it
    q=np.arange(len(Y))/SR;e=np.ones(len(Y))
    for i in(3,6,8,11,12,13,42,54,55,56):a,b=[float(R(k)) for k in(S(i)-.01,E(i))];e=np.minimum(e,np.interp(q,[a-.05,a+.03,b,b+.12],[1,.30,.30,1]))
    e[(q>float(R(W6))-.05)&(q<float(R(W6))+1)]=1;return Y*e[:,None]
far_=lambda t,d=.5,g=.3,p=.3,e=1.2:pea(t,d,g,p,0,e)
tread=lambda t,g=.4,p=0:(thud(t,g,-10),f(fx('Effects/Footsteps/largethud.ogg',-6,None,1500),t,g*.5,p,.7),scr(t+.32,t+.62,g*.045))
# the hook
pea(W0,.78,.95,0);wind(0,S(1),.16);crick(1.0,S(1),.018);f(whoosh(2.6,-3,4200),.5,.24,0,.3)
for i,t in enumerate(Wp):pea(t,.17,.42+.05*i,0,0,.5)
for i in range(9):click(S(1)+.06+(A(1,2)-S(1)-.2)*(i/9),.32-.012*i,-3-i%4,.6*(-1)**i*(1-i/9))
powerdn(A(1,1)-.05,.30);whip(A(1,2)-.05,.2,.24);gasp(A(1,2)+.10,.15,6);tread(A(1,3),.42,.5);tread(A(1,3)+.55,.42,-.3);wind(S(1),S(2)-.5,.18)
# one, and three
far_(W2,.62,.62,.1,1.);crick(S(2),E(2)+.3,.014);snor(A(2,2)+.05,.12,5);cloth(A(2,2),.07)
for i,t in enumerate(W3):pea(t-.10,.12,.34,.4,0,.4)
cloth(A(3,2)-.08,.30);squeak(A(3,2),.06);heartS(A(3,2)+.2,S(4)-.2,.24);pop(A(4,4)-.06,.16,5);cloth(S(4)-.1,.10)
# tonight
wind(S(5)-.3,A(5,1),.14);crick(S(5)-.2,S(6)-.3,.012);[f(grain(.05,2200,7000,.02),A(5,1)+.1+i*.13+.03*(i%3),.05,.2,.05) for i in range(9)];clk_(S(5),S(6)-.3,.5,.07);snor(A(5,5),.07,4)
clkin(6,A(6,2)+.1,.32,.18);far_(W6,.60,.56,.3);pop(S(7)+.02,.10,2);cloth(S(7),.08)
clkin(8,A(8,2),.34,.19);[far_(t,.45,.62,.25) for t in W8];gasp(E(8)+.35,.10,6)
f(fx('Effects/card_drag.ogg',5,900,7500,z=.3,fade=.1),S(9)-.15,.10,0,.1);[tick(S(9)-.1+i*.11,.09,4+i%3) for i in range(12)];tick(S(9)+1.55,.30,2);tick(S(9)+1.75,.18,4)
clkin(10,W11-.2,.42,.23);heartS(S(10)+.5,W11,.22)
pea(W11,.50,.72,.2,0,1.1);gasp(W11+.10,.12,6);heartS(S(11),W12,.26);pea(W12,.52,.84,-.15,0,1.1);heartS(S(12),W13,.32);pea(W13,.70,.98,0,.3,1.2);thud(W13+.03,.4,-6);gasp(E(13)+.05,.16,6);heartS(S(13)+.2,S(16)-.3,.32)
click(OFF-.02,.55,-4);powerdn(OFF,.32);wind(OFF,S(16)-.3,.14);walk(A(14,3),A(14,5),.30,.10);[creak(A(14,3)+k,.08,.2,2) for k in(.2,.9)];f(cloth and whoosh(.5,-2,2600),A(14,5)-.1,.14,.2,.2);cloth(A(14,5),.14);gasp(S(15)-.25,.16,6)
# it walks
wind(S(16)-.3,S(23)-.3,.22)
[tread(t,.50,.4*(-1)**i) for i,t in enumerate(np.arange(S(16)-.25,E(17)-.9,1.21))];creak(A(17,2)-.1,.16,.2,-6);f(whoosh(1.1,-7,1300),A(17,3)-.3,.30,.2,.4);[f(fx('k:glass_001.wav',-3+i,None,6000),A(17,3)+.25+i*.3,.05,-.3,.2) for i in range(2)]
tread(S(18)-.45,.5,.3);tread(E(18)+.10,.55,-.2);pop(A(18,1)-.05,.10,-3)
[tick(S(19)-.12+i*.09,.16,8+i%4) for i in range(4)];[f(nz(np.sin(TA*440*T(.32))+np.sin(TA*480*T(.32)))*.8,A(19,2)-.10,.07,.2,.15)];click(A(19,2)+.35,.2,5);cloth(S(20)-.1,.07);heartS(S(20),OFFN,.28)
click(OFFN,.5,-5);powerdn(OFFN+.02,.30);creak(E(21)+.45,.22,.1,-8);f(whoosh(1.2,-8,1100),E(21)+.40,.34,0,.4);heartS(OFFN+.4,S(22)-.2,.40);gasp(E(21)+1.26,.10,6)
[tread(t,.44-.10*i,.3*(-1)**i) for i,t in enumerate((S(22)-.05,S(22)+1.1))];f(whoosh(1.5,-5,2600)[::-1],A(22,2)-.4,.34,.1,.5);f(whoosh(1.0,2,6000),A(22,2)+.6,.14,.1,.5)
# him
[click(S(23)-.33+d,.26,2,-.3) for d in(0,.10,.18)];powerup(S(23)-.15,.22);crick(S(23),S(25)-.5,.018);squeak(S(24)+.3,.035);shim(A(24,3),.05,2);shim(A(24,5),.08,3);sob(E(24)+.5,.09,2)
# morning
chirp(S(25)-.3,.11,.5);chirp(S(25)+.9,.08,-.4);chirp(A(26,2),.06,.6);walk(S(25)-.35,S(25)+1.2,.19,.13);clink(S(25)+.8,.09,3,.3);clink(S(26)-.1,.07,6,-.2);clink(A(27,1)+.02,.20,0,.1);thud(A(27,1),.12,4)
wind(A(29,3)-.1,S(30),.18);[f(grain(.12,1500,6000,.03),A(29,3)+.2+i*.37,.05,.5-.4*i,.2) for i in range(4)];sob(S(30)-.15,.13,4);wh_=[step(S(31)-.1+i*.36,.12,-3,.1,i) for i in range(4)];squeak(S(31)+.2,.03);gasp(E(31)+.12,.16,6)
walk(S(32)-.25,S(33)-.35,.30,.16);creak(A(32,1)+.35,.16,.3);step(S(33)-.05,.11,-3);thud(S(35)-.05,.18,3);gasp(S(35)-.12,.12,6);shim(S(33)+.3,.05,2);whip(E(34)-.28,.1,.14);shim(E(35)+.32,.07,3)
# grandmother
chirp(S(36),.05,.6);sob(S(37)-.1,.14,1);sob(S(37)+.45,.10,2);laugh(A(37,2)+.35,.10,3,1.2,.1);sob(S(39)-.1,.08,2);crick(A(39,2)-.1,A(39,4),.016);far_(A(39,2)+.02,.6,.16,-.6,2.);clk_(A(39,2),A(39,4),.5,.06)
# the window
crick(S(40)-.3,STOP,.016);wind(S(40)-.3,A(40,1),.08);step(A(40,1)+.2,.09,-3);step(A(40,1)+.5,.08,-3);cloth(A(40,1)+.6,.08)
clkin(41,W42-.6,.24,.14);far_(W42,.72,.60,.3,1.1);shim(W42+.75,.06,2);cloth(S(43),.06);shim(S(44)-.05,.08,2);cloth(S(45),.07);shim(A(45,2),.09,3)
[f(whoosh(.24,3,5200),S(46)+.1+i*.314,.05,.3*(-1)**i,.2) for i in range(5)];[f(whoosh(.24,3,5200),A(47,1)+.05+i*.35,.045,.3*(-1)**i,.2) for i in range(4)];sob(A(47,3)-.1,.09,3);sob(E(47)+.2,.08,2);shim(S(48)-.1,.11,3);shim(E(48)+.5,.09,2)
# it stops
thud(STOP+.02,.34,-8);wind(STOP+.05,BLK-.05,.17);heartS(A(51,1)-.1,W54-.2,.34);creak(S(52)+.7,.17,.4,-7);cloth(S(53),.12);gasp(S(53)-.05,.14,2)
pea(W54,.66,1.05,0,0,1.1);heartS(S(54)+.2,W55-.1,.36);pea(W55,.68,1.10,0,.2,1.1);gasp(E(55)-.1,.14,6);heartS(S(55)+.4,BLK-.3,.44);creak(E(55)+1.0,.20,0,-9);hush(E(55),BLK-.03,.07)
pea(BLK,.80,1.25,0,.4,1.3)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;e=np.interp(q,[float(R(k)) for k in(STOP-.015,STOP+.015,STOP+.5,STOP+.55,BLK-.03,BLK-.005)],[1,0,0,1,1,0]);X=X*e[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[float(R(k)) for k in(STOP-.02,STOP+.0,STOP+.02,BLK-.03,BLK-.005)],[1,.2,1,1,0])[:,None]# he stops: so does the music; at the black there is only the whistle
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=17,solo=duckW(room(WB,1.0,.24,.45)))
