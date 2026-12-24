# «ورقة القواعد»: V1 sound. A clock, a little wind, and few notes; mother is far up the stairs, father behind the door; warm when the light is back, and the music stops dead on «أي ورقة؟»
import studio,os
studio.E8=60/96/2
HAP=[77,0,81,84, 0,82,81,0, 79,0,77,74, 0,77,79,0, 74,0,77,82, 0,81,79,0, 81,79,77,76, 0,79,77,0]
HB=[(41,48),(38,45),(46,41),(48,41)];HC=[(60,65,69),(62,65,69),(62,65,70),(60,64,67)]
SNK=[74,0,77,76, 0,74,70,0, 69,0,73,76, 0,74,73,0, 70,0,74,79, 0,77,74,0, 73,74,76,73, 0,70,69,0]
NB=[(38,45),(45,40),(43,38),(45,38)];NC=[(57,62,65),(57,61,64),(58,62,67),(57,61,64)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][53][1]+4.6)))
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
# ================= SCORE   D minor. Little of it: a clock, long low fifths and bells far apart. Each hour the low note comes a step nearer. Then F major, and a dead stop
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
ZX=S(1)-.42
# the hook: a held breath, the lights going down with the harp, then the note
lowm(.0,ZX+.1,.10,.25);bell((.08,86),(.62,81));drops(A(0,2)+.1,(86,82,81,77,74,69),.09,.42);hi_(A(0,3),ZX,.035);arp(M,[50,57,62,65,69,74],ZX-.02,.05,g=.22);lowm(ZX,S(2)-.1,.085,.2);trm(S(1),S(2)-.05,.06,(38,45),.5);bell((A(1,1),81),(A(1,1)+.32,82),(A(1,1)+.64,86));stab(E(1)+.10,(38,45,50,57),.15)
# before: the wedding
hap(S(2)-.06,E(3)+.30,lead=.55,comp=.85,counter=.6,perco=.6)
# eleven
hour(S(4)-.10,(38,45,53,57),.10);lull(S(4)+.2,A(4,2)-.06,.6);wah(A(4,2)+.05,(57,56),.22,.13);lowm(A(4,2),S(6),.075,.4)
snk(S(5)-.1,S(6)-.15,lead=.42,comp=.6,counter=.4,perco=.15);cold(S(6),S(7)-.1,.8);lowm(S(6),S(8)-.1,.08);hi_(A(6,3),S(7),.035)
for i,m in((8,38),(9,39),(10,41)):stab(S(i)-.05,(m,m+7,m+12,m+15),.12);st('csus',[m,m+7],S(i),S(i)+(3.6 if i==9 else 2.2),.085,.5);bell((S(i)+.02,m+43))
trm(A(9,1),E(9)+.3,.05,(39,40),.8);wah(E(10)+.45,(58,57),.24,.12)
# twelve
hour(S(11)-.15,(38,45,53,57),.13);snk(A(11,2)-.1,S(12)-.1,lead=.35,comp=.5,counter=.3,perco=.1);lull(S(12)-.05,E(12)+.7,.75,pad=.5);snk(S(13)-.1,E(13)+.4,lead=.45,comp=.7,counter=.5,perco=.35)
# one
hour(S(14)-.15,(39,46,54,58),.15);lowm(S(14),S(16)-.3,.075);hi_(S(15),S(16)-.35,.05)
low(S(16)-.2,E(16)+.3,.045,.5);trm(S(17)-.1,S(18)-.2,.07,(39,40),.4);cold(S(17),S(18),.7,8);bell((S(18),81),(S(18)+.3,82));lowm(S(18)-.1,E(20)+.1,.075,.5)
# half past one: the knocks have it to themselves
hour(S(21)-.15,(40,47,55,59),.17);trm(S(23),S(25)-.3,.055,(40,41),.8);hi_(S(24),A(24,3)+.4,.05,(76,77));stab(S(25)-.1,(40,46,52,58),.20);lowm(S(25),S(27)-.1,.07);snk(S(26)-.1,E(26)+.2,lead=.4,comp=.5,counter=.35,perco=.15);trm(S(28)-.1,E(28)+1.0,.05,(40,41),.7);hp((E(28)+1.3,57),(E(28)+1.6,53),(E(28)+1.9,50))
# a quarter to two
hour(S(29)-.15,(41,48,56,60),.20);cold(S(30)-.1,S(31)-.2,.9);lowm(S(30)-.1,S(31)-.1,.08);bell((A(31,0),81));rarp(A(31,0)+.10,A(31,1)-.12,(41,47,53,59,65,71),.30);stab(A(31,1)-.08,(35,41,47,53,54),.30);stab(A(31,1)-.08,(65,66,71,72),.13);trm(A(31,1),S(33)-.2,.075,(35,36),.25);hi_(A(31,1)+.05,S(32)-.08,.06,(83,84),.2);hi_(E(32)+.1,S(33)-.1,.085,(77,78),.3);wah(E(32)+.25,(52,51),.30,.14)
cold(S(33)-.1,S(34)-.3,1.);lowm(S(33)-.1,S(34),.09);trm(S(34)-.1,E(36)+.2,.05,(38,39),1.2);hi_(S(35),E(36)+.2,.05,(74,75),1.4)
lowm(S(37)-.1,S(38),.06);hap(A(38,1)-.1,E(38)+.15,lead=.4,comp=.6,counter=.4,perco=.3)
lowm(S(39)-.1,S(41)-.1,.09);bell((A(39,1),86),(A(39,1)+.5,85));bell((S(40)+.05,89),(S(40)+.60,88),(S(40)+1.15,83));hi_(S(40)+.3,S(41)-.05,.05,(82,83),1.0);trm(S(40)+.5,S(41)+.9,.075,(38,39),1.2)
G_=A(41,0)-.04
[stab(G_+d,(38+k,44+k,50+k,56+k),.12+.05*k) for k,d in enumerate((0,.36,.70))];bell((G_+1.08,86),(G_+1.32,85));stab(G_+1.56,(33,39,45,51),.36);trm(G_+1.6,S(42)-.25,.055,(33,34),1.0);hp((E(41)+2.15,50),(E(41)+2.55,49))
# two: the light, and them
hour(S(42)-.15,(41,48,57,60),.16);arp(M,[53,57,60,65,69,72,77,81,84,89],A(43,1)-.08,.055,g=.23)
hap(A(43,1)+.55,S(45)-.15,lead=.8,comp=1.,counter=.8,perco=.9);lull(S(45)-.1,S(46)-.2,1.15,pad=1.2,flute=.9,slow=1.15);hap(S(46)-.1,E(47)+.05,lead=.42,comp=.7,counter=.7,perco=.6);lull(S(48)-.2,S(49)-.1,1.,pad=1.,flute=.6,slow=1.2)
hap(S(49)-.05,S(52)+.2,lead=.42,comp=.68,counter=.5,perco=.35)# it goes on as if nothing were wrong, until she asks
# the note
Z=E(53)+4.05
lowm(E(53)+.55,Z+.1,.10,1.4);trm(E(53)+1.2,Z+.1,.11,(38,39),2.2);hi_(E(53)+2.0,Z+.1,.075,(74,75),1.6);bell((E(53)+.70,81),(E(53)+1.50,82),(E(53)+2.30,86));xr(E(53)+3.0,(86,85),.07,.10)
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
# the street going dark
wind(0,ZX,.16);crick(0,2.4,.022);f(whoosh(2.4,-3,4200),.2,.30,0,.3);f(whoosh(1.2,1,5200),ZX-1.1,.28,0,.3)
_a,_b=A(0,2)-.05,A(0,4)+.55
for i in range(9):click(_a+.03+(_b-_a)*(i/9)**1.15,.30-.012*i,-3-i%4,.6*(-1)**i*(1-i/9))
powerdn(_a+.02,.26);powerdn(_b,.34);shim(ZX-.75,.06,3)
flameS(ZX-.4,S(2)-.1,.03);clk_(ZX+.1,S(2)-.1,.5,.10);[step(ZX+.2+i*.29,.11,-3,.1,i) for i in range(4)];paper(A(1,1)-.05,.16);[pop(A(1,1)+.32*i,.10,3+2*i) for i in range(3)]
# the wedding
whip(S(2)-.08,.2,.26);crick(S(2),E(2)+.2,.016);laugh(S(2)+.2,.05,3,1.2,-.1);cloth(S(2)+.3,.10);pop(A(2,6)-.05,.17,5);f(fx('Effects/paperdoor_openclose.ogg',-4,None,3800,z=.6,fade=.2),S(3)-.32,.26,.1,.2);bolt(S(3)-.05,.20)
# eleven: the power
clkin(4,A(4,2)-.36,.24,.14);bounce(A(4,2)-.25,.12,2);laugh(A(4,2)-.5,.05,9,.5);powerdn(A(4,2)-.04,.42);gasp(A(4,2)+.22,.14,6);night(A(4,2)+.2,S(11)-.2,.11,.075);bounce(A(4,2)+.5,.09,0);bounce(A(4,2)+.8,.05,1)
matchS(S(5)-.42,.36);flameS(S(5),S(7),.026);walk(A(5,2)-.1,S(6)-.2,.33,.13);paper(S(6)+.25,.10);step(S(6)+.1,.10,-3);step(S(6)+.42,.09,-3);shim(A(6,3),.05,3);paper(S(7)-.1,.20);
for i,t in enumerate((S(8),S(9),S(10))):paper(t-.08,.16,.1,3);thud(t+.05,.20,-2);pop(t+.06,.15,-2+i)
f(whoosh(.35,-1,4200),A(8,1)-.12,.16,-.2,.2);thud(A(8,1)+.03,.22,2);f(whoosh(.35,-3,3200),A(9,1)-.12,.16,.2,.2);thud(A(9,6)+.02,.20,1);wind(A(9,1),E(9)+.3,.14);f(whoosh(.35,1,4200),A(10,1)-.12,.14,0,.2);snor(A(10,1)+.15,.10,5);cloth(E(10)+.5,.10)
# twelve
clkin(11,A(11,2)-.12);night(A(11,2)-.1,S(14)-.2,.10,.07);creak(A(11,2)-.05,.13,.4);walk(A(11,2)+.2,A(11,4)-.2,.36,.10);flameS(A(11,2),E(13),.02);snor(S(12)-.35,.13,5);pop(A(12,2)-.03,.22,4);snor(E(12)+.15,.09,5);pop(S(13)+.05,.15,2);paper(S(13)+.2,.08);cloth(A(13,3)-.05,.10)
# one: her voice
clkin(14,S(15)-.15,.32,.18);gasp(S(15)+.02,.13,6);cloth(S(15)-.02,.16);walk(A(15,3)-.05,S(16)-.35,.3,.10);wind(S(15)-.1,S(16)-.2,.12);wind(S(16)-.2,S(21)-.2,.17);clk_(S(16)-.1,E(20)-.05,.5,.05)
step(S(17)-.02,.17,-4);creak(S(17)+.42,.20,.1,-2);step(S(17)+.40,.13,-5);thud(S(18)-.05,.22,-1);pop(S(18)+.02,.14,-1);creak(S(19)+.05,.12,-.2);[step(S(19)+.1+i*.36,.09,-4,0,i) for i in range(3)];hush(E(20),S(21)-.2,.06);creak(E(20)+1.05,.11,.3,-3)
# half past one: the door
clkin(21,S(22)-.25,.34,.19);wind(S(22)-.2,S(29)-.2,.15);flameS(S(24),E(26),.02)
for i in range(3):kn(A(22,i)+.02,.62+.16*i,-1-i,.45,.25+.1*i)
gasp(E(22)+.18,.11,6);[f(fx('p:Ratchet1-Fast*',2,None,4200,z=.12,fade=.05),S(23)+t,.10,.2,.2) for t in(.35,.60,.86)];kn(E(23)+.35,.34,1,.4,.2)
walk(S(24)-.05,S(24)+.8,.32,.11);cloth(A(24,3)-.35,.14);click(A(24,3)+.25,.24,-6);f(fx('p:Ratchet1-Fast*',2,None,4200,z=.12,fade=.05),A(24,3)+.33,.12,.2,.2);thud(A(25,1)-.05,.22,-1);pop(A(25,1)+.02,.14,-1);cloth(S(25)-.05,.08);cloth(S(26)-.05,.07)
clk_(S(27)-.4,S(28)-.1,.5,.09);hush(E(26)+.2,S(28)+.2,.05);creak(S(28)-.75,.07,.3,4)
[(thud(S(28)+.0+i*.42,.26*(1-.13*i),3),step(S(28)+.0+i*.42,.17*(1-.13*i),-7,.1+.12*i,i)) for i in range(6)];sob(E(28)+1.0,.10,5);f(fx('Effects/quick_exhale.ogg',2),E(28)+1.05,.12,0,.2)
# a quarter to two
clkin(29,S(30)-.12,.38,.21);wind(S(30)-.1,A(41,0)+.85,.12);clk_(S(30),A(31,0)+.1,.5,.09);creak(S(30)-.08,.12,.4);walk(S(30),S(31)-.4,.40,.10);flameS(S(30),S(41)-.1,.018)
snor(S(31)-.2,.09,5);pop(A(31,0)-.03,.20,4);f(whoosh(.5,-2,5200)[::-1],A(31,1)-.55,.22,0,.2);whip(A(31,1)-.10,.3,.30);thud(A(31,1)-.08,.46,-6);gasp(A(31,1)+.42,.20,6);[f(whoosh(.22,4,5200),S(32)+t,.10,-.2,.15) for t in(.42,.66)];heartS(A(31,1)+.55,S(34)-.2,.24);[snor(t,.08,5) for t in(S(33)+.6,S(33)+2.4)]
heartS(S(34)-.1,S(37)-.2,.24);[creak(S(34)+t,.08,-.2,k) for t,k in((.25,0),(1.0,3))];cloth(S(35)-.05,.07)
squeak(A(37,3)-.05,.05);cloth(S(37)+.2,.10);pop(A(38,1)-.1,.16,3);whip(A(38,5)-.1,.2,.18);meow(A(38,5)+.42,.13,3);laugh(A(38,5)+.05,.05,9,.7)
squeak(A(39,1)-.05,.04);hush(S(39)-.2,S(42)-.3,.05);[thud(S(39)+i*.69,.18,-9) for i in range(5)]
G_=A(41,0)-.04
[(f(whoosh(.24,3,5200),G_+d-.03,.15,.1,.2),f(grain(.05,900,5200,.012),G_+d,.10,.1,.2)) for d in(0,.36,.70)]
f(whoosh(.5,1,4200),G_+.85,.26,0,.3);hush(G_+.95,G_+1.6,.05);heartS(G_+1.02,G_+1.5,.30);tick(G_+1.36,.12,-4);tick(G_+1.50,.08,-6)# the candle is out
matchS(G_+1.50,.26);f(whoosh(.7,-4,3200),G_+1.54,.26,.2,.4);thud(G_+1.56,.40,-7);cloth(G_+1.68,.16);gasp(E(41)+2.05,.20,6);cloth(E(41)+2.1,.17);[sob(E(41)+2.4+i*.28,.05,6) for i in range(2)]
# two: the lights
clkin(42,S(43)-.12,.36,.20);wind(S(43)-.1,A(43,1),.12);powerup(A(43,1)-.10,.34)
for i in range(9):click(A(43,1)-.06+.75*(i/9)**.9,.24,1+i%4,.6*(-1)**i*(i/9))
shim(A(43,1)+.1,.12,3);chirp(A(43,1)+.6,.06,.5);crick(S(44),S(46)-.2,.014)
f(fx('Effects/paperdoor_openclose.ogg',-3,None,4200,z=.6,fade=.2),S(44)-.02,.36,.1,.2);click(S(44)-.06,.34,-5);laugh(S(44)+.6,.15,1,1.6,-.15);laugh(S(44)+.9,.12,7,1.5,.15,'2');walk(S(44)+.45,S(44)+1.4,.27,.11);walk(S(45)-.1,A(45,2)+.05,.15,.17,1);cloth(A(45,2)+.02,.28);thud(A(45,2)+.05,.16,2);sob(A(45,2)+.75,.12,3)
[pop(A(46,4)+i*.13,.15,3+2*i) for i in range(3)];smack(S(48)-.38,.26);shim(S(48)-.34,.09,3);cloth(A(49,1)-.1,.10);cloth(S(50)-.05,.06)
# and then nothing
clk_(E(53)+.6,E(53)+4.0,.5,.12);wind(E(53)+.5,E(53)+4.05,.13);paper(E(53)+1.15,.10)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=lines(v);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;e=np.interp(q,[float(R(k)) for k in(S(52)-.02,S(52)+.015,E(53)+.45,E(53)+.55,E(53)+4.03,E(53)+4.08)],[1,0,0,1,1,0]);X=X*e[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[float(R(k)) for k in(S(52)-.02,S(52)+.03,E(53)+.40,E(53)+.5,E(53)+4.03,E(53)+4.09)],[1,0,0,1,1,0])[:,None]# «which note?»: everything stops
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13.5)
