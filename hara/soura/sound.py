# «صورة ٢:٢٢»: V1 sound. The same two notes from every telephone, a heart that gets louder with every picture, one second of nothing at an empty bed, a kind morning, and the two notes again
import studio,os
studio.E8=60/104/2
HAP=[72,0,77,79, 81,0,79,77, 0,74,0,77, 79,0,77,74, 72,0,74,77, 0,82,81,0, 79,81,79,77, 0,76,77,0]
HB=[(41,48),(46,41),(43,46),(48,41)];HC=[(60,65,69),(58,62,65),(58,62,67),(60,64,67)]
SNK=[74,0,77,76, 0,74,70,0, 69,0,73,76, 0,74,73,0, 70,0,74,79, 0,77,74,0, 73,74,76,73, 0,70,69,0]
NB=[(38,45),(45,40),(43,38),(45,38)];NC=[(57,62,65),(57,61,64),(58,62,67),(57,61,64)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][59][1]+3.85)))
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
# ================= SCORE   D minor in a dark house, a half step higher with every picture; warm F major in the morning; it stops dead when the telephone rings again
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g*2,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g*2,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g*2.4,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
FD=S(25)-.03;DG=A(51,1)-.02;BLK=E(59)+2.35;DN=[.40]+[S(i)-.06 for i in(12,18,22,29,32)]+[DG,S(55)-.06];RV=S(38)
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs, and low strings chopping with it
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
big=lambda t,g=.3,s=0:(stab(t,(38+s,44+s,50+s,56+s),g),stab(t+.015,(26+s,33+s,39+s),g*.8))
# the hook: a storyteller's low strings, a telephone in every window
lowm(.0,S(1)-.1,.10,.3);bell((.42,86),(.56,81),(.74,89),(.95,84));arp(M,[62,65,69,74,77,81],1.5,.07,g=.18);cold(2.2,A(0,8),1.);hp((A(0,8)-.05,50),(A(0,9)-.03,62),(A(0,10)-.03,61),(A(0,11)-.03,57));trm(A(0,9)-.1,S(1)-.05,.05,(38,39),.5)
big(A(1,2)-.04,.18);trm(S(1)-.05,S(2)-.3,.07,(38,39),.4);snk(S(2)-.15,E(2)+.1,lead=.38,comp=.55,counter=.35,perco=.28);[stab(A(3,k)-.05,(38+q,44+q,50+q),.08+.03*q) for q,k in enumerate((0,2,4))];trm(S(3)-.1,E(3)+.4,.08,(39,40),.8);hi_(A(3,2),E(3)+.35,.05,(80,81),.9)
# last night
lull(S(4)-.35,A(4,3)-.12,.8,pad=.7,flute=.4);lowm(A(4,3)-.1,S(6)-.2,.09,.3);cold(S(5),S(6)-.2,1.);snk(S(6)-.15,S(7)-.15,lead=.35,comp=.5,counter=.3,perco=.22);lowm(S(7)-.2,S(8)-.2,.09,.5);cold(S(7),E(7),1.)
snk(S(8)-.2,E(8)+.15,lead=.45,comp=.65,counter=.4,perco=.4);lowm(S(9)-.2,S(11)-.1,.09,.4);cold(S(9),S(11)-.3,1.,4);trm(S(10)-.1,S(11)-.1,.06,(38,39),.7);big(A(11,1)-.05,.30);trm(A(11,1),S(12)-.1,.08,(38,39),.3)
# 2:23
def nxt(i,j,q,g=1.):# a new minute: the low note climbs, the strings tremble faster
    big(S(i)-.05,.16*g,q);lowm(S(i)-.1,S(j)-.12,.085*g,.3);trm(S(i)+.3,S(j)-.12,.060*g,(38+q,39+q),1.2)
nxt(12,15,1);cold(S(13),S(15)-.2,1.);big(A(15,1)-.05,.24,1);trm(A(15,1),S(16)-.1,.085,(39,40),.4);hi_(A(15,1),S(16)-.15,.05,(80,81),.6);snk(S(16)-.12,A(16,3)-.1,lead=.3,comp=.5,counter=.3,perco=.3);stab(A(16,3)-.04,(40,46,52),.18);stab(A(16,4)-.04,(41,47,53),.20);trm(A(16,3),S(17)-.05,.09,(40,41),.3);big(S(17)-.04,.30,1)
# 2:24
nxt(18,20,2,1.1);cold(S(19),S(20)-.1,1.,3);trm(S(20)-.1,E(20)+.2,.09,(41,42),1.0);hi_(S(20),E(20)+.3,.055,(81,82),.9);big(A(20,3)-.04,.24,2);lowm(S(21)-.15,S(22)-.15,.09,.4);trm(A(21,3),S(22)-.15,.075,(40,41),1.0);cold(A(21,5),S(22)-.2,1.)
# 2:25. it swells to the bed, and there is nothing
nxt(22,24,3,1.15);cold(S(23),S(24),1.1);trm(S(24)-.15,FD,.13,(42,43),1.0);hi_(S(24)-.1,FD,.10,(83,84),.8);trm(S(24)-.3,FD,.14,(54,55),1.0);rarp(S(24)-.1,FD,(50,56,62,65,68,74,77,80),.55)
big(S(26)-.04,.42,2);trm(S(26),S(27)-.1,.10,(42,43),.2);runD(S(27)-.1,E(27)+.5,.21,.26);hi_(A(27,3),E(27)+.45,.06,(82,83),.6);[stab(A(27,q)-.05,(41+z,47+z,53+z),.12) for z,q in enumerate((3,5,6))];lowm(S(28)-.1,S(29)-.12,.10,.4);trm(S(28),S(29)-.12,.08,(42,43),.7)
# 2:26
nxt(29,31,4,1.2);hi_(S(30),S(31),.05,(83,84),.8);trm(S(31)-.1,S(32)-.15,.12,(43,44),1.2);hi_(S(31),S(32)-.15,.075,(84,85),1.0);stab(A(31,2)-.04,(42,48,54),.17)
# 2:27
nxt(32,34,5,1.25);trm(S(33),S(34)-.05,.12,(44,45),.7);big(S(34)-.04,.50,3);trm(S(34)+.1,S(36)-.1,.095,(44,45),.4);cold(S(35),S(36)-.1,1.1);trm(S(36)-.1,S(37)-.1,.10,(44,45),.8);hi_(A(36,2),S(37)-.1,.06,(84,85),.7);big(A(36,2)-.03,.26,3)
lowm(S(37)-.1,RV-.05,.11,.6);trm(A(37,1),RV-.03,.15,(45,46),2.6);hi_(A(37,2)+.3,RV-.03,.105,(85,86),2.2);big(RV,.62,1);stab(RV+.02,(20,27,32,38),.45);trm(RV+.3,S(39)-.15,.10,(38,39),.4)
arp(M,[50,53,57,62,65,69],S(39)-.05,.07,g=.24);lowm(S(39)-.1,S(40)-.1,.08,.4);sad(S(40)-.15,E(40)+.4,.95,flute=.7)
# everybody laughs
big(S(41)-.03,.34,2);runD(A(41,1)-.08,E(41)+.15,.19,.24,(41,41,45,41,46,45,43,41));arp(M,[53,57,60,65,69,72,77,81],A(42,1)-.2,.045,g=.28);hap(A(42,1)-.1,S(43)-.15,lead=.8,comp=1.0,counter=.6,perco=.7);snk(S(43)-.15,E(44)+.2,lead=.75,comp=.95,counter=.6,perco=.5)
snk(S(45)-.15,A(45,1)-.1,lead=.5,comp=.8,counter=.4,perco=.4);arp(M,[62,65,69,74,77,81],A(45,1)-.1,.05,g=.22);lull(A(45,1)-.05,A(45,8)-.1,1.05,pad=.9,flute=.7);snk(A(45,8)-.1,E(45)+.2,lead=.6,comp=.9,counter=.5,perco=.4);arp(M,[60,65,69,72,77,81,84],A(45,11)-.05,.05,g=.24)
# morning
eid(S(46)-.25,E(49)+.15,.95,clap=.07);st('csus',[41,53,60],S(46)-.2,E(49),.075,.4);arp(M,[53,57,60,65,69,72,77,81,84],S(46)-.28,.035,g=.28)
lull(S(50)-.45,DG,1.2,pad=1.2,flute=.9);low(S(50)-.3,DG,.05,.5)
# 2:22
cold(S(53)-.1,S(55)-.3,.9);lowm(S(53)-.2,S(55)-.1,.07,.6);bell((A(54,3)-.02,88),(A(54,3)+.12,91));trm(S(55)+.2,S(57)-.05,.085,(39,40),1.4);hi_(S(56),S(57)-.05,.055,(82,83),.8);big(S(57)-.04,.46,2);trm(S(57)+.2,BLK+.3,.09,(41,42),1.2);lowm(S(58)-.1,BLK+.3,.08,.6);hi_(S(59)-.1,BLK+.3,.075,(84,85),1.6);trm(E(59)+.3,BLK+.3,.10,(44,45),2.0)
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
def steamy(a,z,g=.06):x=T(z-a);y=flt(rng.standard_normal(len(x)),1800,7500)*np.abs(np.sin(np.pi*x/x[-1]))**.7;f(nz(y),a,g,.1,.3)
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
    d=.85;x=T(d);w=flt(rng.standard_normal(len(x)),110,1500)*np.maximum(0,np.sin(TA*(27+5*x)*x))**1.5*np.abs(np.sin(np.pi*x/d))**.7;f(nz(w),t,g,-.1,.15);x=T(.55);f(nz(flt(rng.standard_normal(len(x)),700,3800)*np.sin(np.pi*x/.55)),t+1.0,g*.28,-.1,.2)
knock=lambda t,g=.5:(f(fx('Items/Toys/card_tube_bonk.ogg',-4,None,3000),t,g,.1,.25),thud(t,g*.5,5))
smack=lambda t,g=.25:(pop(t,g,7),squeak(t-.10,g*.18))
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.abs(np.sin(np.pi*x/d))**.8;f(nz(y),t,g,p,.25)
def kn(t,g=1.,s=0,rv=.35,rat=0,lo=None):
    f(fx('p:LogDrumLo_MedM_v3_rr%d*'%(1+int(t*37)%2) if 0 else 'p:LogDrumLo_MedM_v2_rr%d*'%(1+int(t*37)%2),-5+s,None,3000,z=.3,fade=.2),t,.6*g,0,rv);f(fx('p:BDrumNewhit_v3_rr1*',9+s,None,1500,z=.22,fade=.12),t,.62*g,0,rv);f(fx('Effects/Footsteps/largethud.ogg',6+s,None,3200,z=.3,fade=.15),t,.55*g,0,rv);f(fx('p:Claves1_Hit_v1_rr1*',-14+s,None,2600,z=.12,fade=.06),t+.004,.42*g,.05,rv*.8)
    if rat:f(fx('p:Ratchet1-Fast*',-3,600,5200,z=.16,fade=.08),t+.03,.12*rat,.2,.2);f(fx('k:switch_002.wav',-6),t+.05,.18*rat,.2,.2)
def wind(a,z,g=.3):
    for i,x in enumerate(np.arange(a,z,.45)):
        q=.6+.4*np.sin(i*1.7);f(whoosh(1.2,-6+3*np.sin(i*1.1),2600),x,g*q,.6*np.sin(i*.9),.3)
def bolt(t,g=.4):click(t,g,-5);f(fx('p:Ratchet1-Fast*',-6,None,4200,z=.22,fade=.08),t+.03,g*.5,.1,.3);click(t+.22,g*1.1,-8)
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
WB=Bus(D)
tread=lambda t,g=.4,p=0:(thud(t,g,-10),f(fx('Effects/Footsteps/largethud.ogg',-6,None,1500),t,g*.5,p,.7),scr(t+.32,t+.62,g*.045))
def fogS(a,z,g=.10,p=0):# the fog itself: a slow breath with no throat, wide
    x=T(z-a);n=len(x)
    for s in(-1,1):y=flt(rng.standard_normal(n),160,1500)*(.55+.45*np.sin(TA*(.33+.05*s)*x+s))*np.minimum(1,x/.5)*np.minimum(1,(x[-1]-x)/.4);f(nz(y),a,g,.7*s+p,.4)
def lampoff(t,g=.6):# a snap of current, a fizz, the filament ringing, a hum that sinks
    click(t,g,-2);f(grain(.10,1800,9000,.02),t,g*.55,.1,.35);[f(grain(.03,2500,9000,.006),t+.05+i*.045+.02*(i%2),g*.22*(1-i/7),.3*(-1)**i,.3) for i in range(6)];f(fx('k:glass_001.wav',7,None,8000),t+.02,g*.22,.1,.5);powerdn(t+.01,g*.55)
def buzz(a,z,g=.05):# it is about to go
    x=T(z-a);y=sum(np.sin(TA*100*h*x)/h for h in(1,2,3,5,7))*(np.sin(TA*13*x)>-.2)*np.minimum(1,x/.03);f(nz(flt(y,90,3500)),a,g,.1,.2)
def ice(a,z,g=.06):# frost creeping
    t=a
    while t<z:f(grain(.03,3500,10500,.004),t,g*(.3+rng.random()),rng.random()-.5,.3);t+=.03+.06*rng.random()
    f(fx('k:glass_001.wav',14,None,10000),a+.1,g*.8,.2,.6);f(fx('k:glass_001.wav',19,None,10000),(a+z)/2,g*.6,-.3,.6)
def runS(a,z,d=.20,g=.20,p=0,s=-2):[step(t,g*(1 if i%2 else .8),s+(i%3),p+.12*(-1)**i,i) for i,t in enumerate(np.arange(a,z,d))]
def many(a,z,n0,n1,g=.16):# feet, more and more of them, none of them in step
    t=a
    while t<z:
        u=(t-a)/(z-a);step(t,g*(.45+.75*u)*(.7+.5*rng.random()),-7+int(rng.integers(0,4)),rng.random()*1.6-.8,int(rng.integers(4)));t+=1/((n0+(n1-n0)*u))*(.6+.8*rng.random())
def call(t,g=.16,p=0):x=T(1.1);y=flt(rng.standard_normal(len(x)),420,2600)*np.sin(np.pi*np.minimum(1,x/1.1))**2;f(nz(y),t,g,p,.7)
def spn(t,g=.3,p=.1,s=0):# a spoon on a china plate: a hard little tick, then the plate ringing by itself in the empty kitchen
    x=T(1.5);y=sum(a*np.sin(TA*q*2**(s/12)*x+i)*np.exp(-x*k) for i,(q,a,k) in enumerate(((1480,.55,5.5),(2310,1,4.2),(2342,.6,4.0),(3890,.55,7),(5240,.38,10),(7630,.22,16))))*np.minimum(1,x/.001);f(nz(y),t,g,p,.75);f(grain(.02,2500,9500,.002),t,g*.9,p,.2);f(grain(.05,500,1900,.008),t,g*.45,p,.3)
def door(a,z,g=.2,p=-.3):# hinges, slowly
    t=a;i=0
    while t<z:creak(t,g*(.7+.3*np.sin(i*2.1)),p,-2+(i*3)%5);t+=.27;i+=1
    x=T(z-a);u=x/x[-1];ph=np.cumsum(420+260*u+60*np.sin(TA*2.3*x))/SR*TA;y=(np.sin(ph)+.5*np.sin(2.01*ph)+.3*np.sin(3.02*ph))*(.5+.5*np.sign(np.sin(TA*(38+20*u)*x)))*np.abs(np.sin(np.pi*u))**.6;f(nz(flt(y,300,4200)),a,g*.28,p,.6)
def drag(a,z,g=.3,p=-.2):# four wooden legs over tiles
    x=T(z-a);n=len(x);ph=np.cumsum(88+22*np.sin(TA*1.7*x)+9*rng.standard_normal(n).cumsum()/np.sqrt(n))/SR%1;y=np.exp(-ph*7)-.14+.35*flt(rng.standard_normal(n),700,3600);y=flt(y,150,3400)*np.minimum(1,x/.03)*np.minimum(1,(x[-1]-x)/.05)*(.75+.25*np.sin(TA*6*x));f(nz(y),a,g,p,.45);thud(z,g*.8,0)
def breath(t,g=.10,p=0,d=1.0):# somebody else in the room
    x=T(d);y=flt(rng.standard_normal(len(x)),260,1500)*np.abs(np.sin(np.pi*x/d))**1.5;f(nz(y),t,g,p,.6);x=T(d*1.1);y=flt(rng.standard_normal(len(x)),180,950)*np.abs(np.sin(np.pi*x/x[-1]))**1.3;f(nz(y),t+d*1.05,g*.9,p,.6)
def six(t0,d,g=.13):[clink(t0+i*d,g,(0,2,4,5,7,9)[i],.5*(-1)**i) for i in range(6)]
def ding(t,g=.4,p=0,s=0):# a message comes in: two clean notes and the table humming under it. always the same one
    for k,(q,d,a) in enumerate(((1174.7,.0,.8),(1760,.115,1))):
        x=T(1.1);y=sum(b*np.sin(TA*q*2**(s/12)*h*x)*np.exp(-x*e) for h,b,e in((1,1,5.2),(2,.34,8),(3.01,.20,12),(5.4,.10,24)))*np.minimum(1,x/.002);f(nz(y),t+d,g*a,p,.35)
def vib(t,d=.42,g=.16,p=0):x=T(d);y=np.sign(np.sin(TA*158*x))*.5+np.sin(TA*158*x);y=flt(y,120,1400)*np.minimum(1,x/.012)*np.minimum(1,(d-x)/.02)*(.75+.25*np.sin(TA*27*x));f(nz(y),t,g,p,.15)
def msgp(t,g=.13,p=0):x=T(.16);f(nz(np.sin(TA*np.cumsum(620+520*np.minimum(1,x/.05))/SR)*np.exp(-x*26)*np.minimum(1,x/.002)),t,g,p,.2)
def ring(t,g=.16,p=.1):# father's telephone, through a floor and a door
    for k,m in enumerate((76,79,83,79,76,83)):x=T(.30);q=440*2**((m-69)/12);f(nz((np.sin(TA*q*x)+.4*np.sin(TA*2*q*x)+.15*np.sin(TA*3*q*x))*np.exp(-x*9)*np.minimum(1,x/.003)),t+k*.115,g,p,.55)
    vib(t,.80,g*.55,p)
def shut(t,g=.3,s=0):click(t,g,3+s);f(grain(.05,900,6000,.010),t+.01,g*.7,0,.2);click(t+.07,g*.8,-2+s)# the old camera
def jin(t,g=.14,p=.2,n=7):# three small bells on a door
    for i in range(n):x=T(.7);q=(2637,3136,3520)[i%3]*(1+.01*np.sin(i*7));f(nz((np.sin(TA*q*x)+.5*np.sin(TA*q*2.76*x)*np.exp(-x*8))*np.exp(-x*9)),t+i*.075+.012*np.sin(i*5),g*(1-.09*i),p,.35)
def hb(a,z,g0,g1,bpm0=72,bpm1=84):# her heart. louder and faster with every picture
    t=a
    while t<z-.1:u=(t-a)/max(.01,z-a);g=(g0+(g1-g0)*u)*.68;thud(t,g,-9);thud(t+.21,g*.62,-7);t+=60/(bpm0+(bpm1-bpm0)*u)
# the hook
wind(0,3.0,.13);crick(0,3.2,.012);f(whoosh(2.4,-6,1900),.5,.26,0,.4)
ding(.40,.52);[ding(.40+d,.17*g,p,s) for d,g,p,s in((.10,1,-.7,0),(.17,.9,.6,0),(.26,.8,-.4,0),(.33,.7,.8,0),(.45,.55,.2,0),(.58,.4,-.8,0))];[vib(.52+i*.3,.22,.05,(-1)**i*.6) for i in range(3)];thud(.40,.30,-5)
f(whoosh(.6,-1,4200),2.75,.34,0,.3);vib(3.55,.42,.20);vib(4.02,.30,.16);vib(A(0,9),.4,.13);hush(3.2,S(2)-.2,.035);tt(A(0,8)-.05,S(1)-.2,.5,.12);thud(A(0,9)-.04,.34,-6)
cloth(S(1)-.05,.12);thud(A(1,1)-.04,.32,-6);whip(A(1,0)-.04,.2,.26);thud(A(1,2)-.04,.46,-8);hb(S(1),S(2)-.2,.22,.30)
tt(S(2)-.15,A(2,3)-.15,.30,.20);[(paper(A(2,3)-.10+i*.24,.22,(-1)**i*.2,i),thud(A(2,3)+.04+i*.24,.16,2-i)) for i in range(4)]
f(whoosh(.6,-3,3000),S(3)-.2,.26,-.3,.3);shut(S(3)-.12,.26);f(whoosh(.5,-1,3000),A(3,2)-.2,.28,.3,.3);shut(A(3,2)-.08,.28);f(whoosh(.8,1,3400),A(3,4)-.15,.34,0,.3);shut(A(3,4)-.08,.30);thud(E(3)+.05,.40,-7);hb(S(3),E(3)+.4,.24,.36,80,100)
# last night
wind(S(4)-.3,S(6),.08);clk_(np.ceil(S(4)*2)/2,A(4,3)-.1,.5,.09);[breath(S(4)-.2+i*1.9,.05,-.3,.8) for i in range(1)];ding(A(4,3)-.05,.44,.15);vib(A(4,3)+.08,.42,.20,.15);vib(A(4,3)+.62,.42,.18,.15);cloth(E(4)-.2,.14);tt(S(5)-.05,S(6)-.2,.5,.16);thud(S(5)-.05,.30,-6)
cloth(S(6)-.1,.16);msgp(A(6,3)-.05,.18);vib(A(6,3)-.02,.3,.14);pop(A(6,4)+.05,.12,5);whip(S(7)-.16,0,.18);shut(S(7)-.12,.20)
[(msgp(S(8)-.15+i*.17,.10,(-1)**i*.7)) for i in range(5)];crick(S(8)-.2,A(8,2),.012);gasp(A(8,1),.10,4);[(msgp(t,.20,q),pop(t+.02,.10,6)) for t,q in((A(8,2)-.10,-.2),(A(8,3)+.05,.2),(A(8,4)+.25,0))]
f(whoosh(.7,3,5200),S(9)+.2,.18,0,.2);cloth(S(9),.08);creak(A(10,1),.07,.1);f(whoosh(.35,2,4200),A(10,2)-.15,.22,.2,.2);cloth(A(10,3),.09)
hb(S(9),S(11),.20,.28);wind(S(11)-.2,E(11),.14);thud(A(11,1)-.05,.55,-8);gasp(E(11)+.16,.20,5);hb(E(11)+.1,S(12)-.15,.34,.38,84,90)
# every new minute rings
def minute(i,g):ding(S(i)-.06,g);vib(S(i)+.05,.40,.20);thud(S(i)-.05,.36,-6);tock(S(i)+.55,.12);tock(S(i)+1.05,.12)
minute(12,.42);hb(S(12)+.2,S(16)-.1,.28,.36,76,84);hush(S(12),S(16),.04);msgp(S(13)-.10,.12);shut(S(14)-.12,.24);step(A(14,3),.08,-6);creak(S(15)-.1,.12,.2);door(A(15,1)-.10,E(15)+.70,.26,.2);wind(S(15),S(16)-.1,.20);thud(A(15,1)-.05,.34,-8)
gasp(S(16)-.12,.12,5);[(msgp(A(16,k)-.06,.22),vib(A(16,k)-.03,.22,.12),thud(A(16,k)-.05,.28,-5)) for k in(3,4)];thud(S(17)-.04,.75,-9);thud(S(17)+.24,.42,-8);thud(A(17,1)+.55,.60,-9);thud(A(17,1)+.80,.34,-8)
minute(18,.44);hb(S(18)+.2,S(20)-.1,.34,.42,80,88);tt(S(18)+.4,S(19)-.1,.5,.14);msgp(S(19)-.16,.12);shut(A(19,1)-.06,.26);[tread(S(20)-.05+i*.40,.42+.05*i,-.3+.1*i) for i in range(5)];creak(S(20)+.3,.16,-.2,-4);creak(A(20,2)+.3,.18,.0,-2);wind(S(20)-.2,S(21),.14);gasp(A(20,3)+.2,.12,6);hb(S(20),S(21)-.1,.38,.44,86,94)
cloth(S(21)-.1,.10);click(S(21)+.2,.10,8);[f(nz(np.sin(TA*425*T(.55))*np.minimum(1,T(.55)/.01)*np.minimum(1,(T(.55)[-1]-T(.55))/.01)),t,.045,.25,.05) for t in(A(21,1)-.1,A(21,1)+.75)]
_r=A(21,3)-.05
while _r<E(21)+1.2:ring(_r,.13 if _r<A(21,5)-.2 else .24,.1);_r+=1.25
hb(S(21),S(22)-.15,.36,.44,84,92);wind(A(21,3),S(22)-.1,.12)
minute(22,.46);hb(S(22)+.2,FD-.05,.42,.62,88,112);msgp(S(23)-.12,.10);shut(S(23)-.12,.28);f(whoosh(1.0,-2,3200)[::-1],FD-1.0,.42,0,.3);thud(FD+.01,.55,-10);[tock(FD+.45+i*.5,.10) for i in range(2)]
thud(S(26)-.04,.80,-8);gasp(A(26,1)-.02,.26,6);whip(A(26,1)-.05,0,.22);hb(S(26),S(27)-.1,.50,.54,100,108);[gasp(S(27)-.05+i*.5,.10,2+i*3) for i in range(2)]
[(msgp(t,.21,(-1)**i*.35),vib(t+.02,.16,.11),thud(t,.16,-4)) for i,t in enumerate((A(27,3)-.10,A(27,4)+.02,A(27,5)-.05,A(27,6)+.05,E(27)+.10))];hb(S(27),S(28),.42,.50,100,108);cloth(S(28)-.1,.16);breath(S(28)+.1,.09,0,.4);breath(S(28)+1.1,.10,0,.4);hb(S(28),S(29)-.15,.50,.56,96,104);creak(A(28,3)+.3,.12,.5,-3)
minute(29,.48);tt(S(29)+.3,S(30)-.1,.5,.16);hb(S(29)+.2,S(31),.52,.60,100,110);msgp(S(30)-.14,.12);shut(A(30,1)-.06,.30);[tread(S(31)-.1+i*.42,.36,.4) for i in range(3)];step(E(31)+.1,.12,-7,.5);door(E(31)+.02,E(31)+.68,.28,.5);thud(E(31)+.06,.40,-7);cloth(E(31)+.66,.30);hb(S(31),S(32)-.15,.60,.68,108,118);breath(E(31)+.3,.12,.5,.5)
minute(32,.50);hb(S(32)+.2,S(34)-.1,.62,.72,112,124);breath(S(32)+.4,.12,0,.35);breath(S(33),.12,0,.35);vib(S(33)-.1,.4,.18);msgp(S(33)-.12,.14);shut(S(34)-.12,.36);thud(S(34)-.07,.58,-8);gasp(S(34)+.28,.18,7);hb(S(34)+.2,S(37)-.2,.60,.68,112,122);cloth(S(35)-.1,.14);breath(A(35,2),.11,0,.4)
f(whoosh(1.0,-3,2400),A(36,2)-.7,.30,.2,.3);thud(A(36,2)-.03,.42,-8);shut(A(36,2),.22);cloth(S(37)-.25,.16);hb(S(37)-.2,RV-.6,.62,.92,104,132);breath(A(37,2)+.3,.13,.5,.9);wind(A(37,1),RV,.16);creak(A(37,2)+1.2,.20,.5,-5);hush(S(36),S(41)-.1,.045)
f(whoosh(.7,-3,2600)[::-1],RV-.70,.42,.3,.4);thud(RV,.74,-9);thud(RV+.02,.40,-2);kn(RV,.36,-5,.5);gasp(RV+.32,.28,6);hb(RV+.5,S(39)-.1,.55,.40,110,96)
thud(S(39)-.05,.22,-4);pop(S(39)-.02,.12,3);snor(S(40)-.10,.13,3);snor(A(40,1)+.55,.12,3);click(A(40,3)-.02,.14,4);pop(A(40,4),.12,4);hb(S(40),A(40,1),.22,.12,80,72)
# everybody wakes
gasp(S(41)-.06,.40,9);squeak(S(41)-.02,.16);thud(S(41)-.03,.62,-4);[f(nz(np.sin(np.cumsum(880+520*np.sin(np.pi*T(.62)/.62)+30*np.sin(TA*7*T(.62)))/SR*TA)*np.hanning(len(T(.62)))),S(41)-.04,.10,q,.5) for q in(-.2,.2)];click(A(41,1)-.12,.3,-2);runS(A(41,1)-.08,E(41)+.05,.16,.24,-.2,-2);runS(A(41,1),E(41)+.05,.17,.18,.3,1)
gasp(S(42)-.1,.10,2);laugh(A(42,1)-.05,.20,-3,1.6,.1);laugh(A(42,1)+.55,.11,4,1.2,-.3);cloth(A(42,2)-.05,.26);thud(A(42,2)+.3,.16,3);snor(S(43)-.12,.16,4);[step(A(43,1)-.05+i*.30,.14,-1,.1*(-1)**i,i) for i in range(4)];laugh(S(43)+.1,.07,6,1.0,-.3)
bolt(S(44)-.12,.20);creak(S(44),.14,-.1);[step(S(44)+.1+i*.25,.13,-2,0,i) for i in range(3)];crick(S(44)-.1,A(44,3)-.1,.016);shut(A(44,2)+.06,.40);shim(A(44,2)+.1,.09,4);[step(A(44,3)-.05+i*.25,.12,-3,.3,i) for i in range(3)];creak(A(44,4)+.05,.12,0,2);cloth(A(44,4)+.05,.16);snor(A(44,6)-.1,.15,4)
whip(S(45)-.16,0,.20);shim(S(45)-.1,.13,3);pop(S(45)-.10,.24,2);cloth(A(45,2)-.1,.12);[click(A(45,3)+i*.12,.10,6+i) for i in range(3)];[cloth(A(45,4)+i*.4,.13) for i in range(3)];pop(A(45,4)+.02,.14,8);pop(A(45,4)+.22,.12,10);paper(A(45,8)-.12,.14);msgp(A(45,10)+.25,.22);shim(A(45,10)+.25,.14,3)
# morning
chirp(S(46)-.15,.12,.5);chirp(S(46)+.45,.09,-.4);chirp(S(46)+.9,.07,.2);[(msgp(t,.19,(-1)**i*.3),pop(t+.03,.15,3+i*2)) for i,t in enumerate((A(46,2)-.10,A(46,3)-.05,A(46,4)-.05,A(46,5)-.05,A(46,5)+.32,E(46)+.15))];laugh(A(46,3)-.05,.13,2,1.2,-.3);laugh(A(46,3)+.4,.11,8,1.2,.3);laugh(A(46,5),.09,-2,1.0,.1)
[f(fx('p:Ratchet1-Slow*',4,700,6000,z=.12,fade=.03),A(47,1)-.05+i*.16,.14,.1,.1) for i in range(3)];bolt(A(47,2)-.02,.42);shim(A(47,2)+.12,.08,4);[(squeak(A(47,5)-.05+i*.60,.07),step(A(47,5)+.28+i*.60,.18,0,.1)) for i in range(2)];thud(A(47,3),.14,4)
cloth(S(48)-.1,.10);jin(A(48,1)-.02,.20,.2,9);jin(A(48,3)+.05,.12,.2,6);pop(A(48,1)-.05,.14,6)
creak(A(49,1),.08,.1,3);thud(A(49,3)-.05,.24,2);f(fx('Effects/card_drag.ogg',-6,120,3000,z=.35,fade=.1),A(49,4)-.32,.30,0,.2);thud(A(49,4)-.04,.42,0);key(A(49,4)+.04,.46)
# it was the best sleep
crick(S(50)-.3,DG,.016);wind(S(50)-.4,DG,.06);cloth(A(50,1),.12);[breath(A(50,2)+i*1.7,.05,-.1,.7) for i in range(2)]
# 2:22
ding(DG,.62);vib(DG+.10,.45,.26);thud(DG,.40,-8);gasp(DG+.42,.13,5);vib(DG+.95,.40,.20);hush(DG+.05,BLK-.02,.045);tt(S(52)-.05,S(53)-.15,.5,.20);thud(S(52)-.05,.34,-7);vib(S(52)+.1,.4,.18);hb(S(52),S(55)-.15,.26,.36,70,80)
cloth(S(53)-.1,.10);msgp(A(53,1)-.05,.14);shut(S(54)-.12,.24);snor(A(54,1)-.05,.10,4);f(whoosh(.35,1,4000),A(54,3)-.2,.20,.3,.2);jin(A(54,3),.045,.4,2)
ding(S(55)-.06,.60);vib(S(55)+.06,.42,.24);thud(S(55)-.05,.44,-7);hb(S(55)+.2,S(57)-.1,.42,.60,84,104);msgp(S(56)-.12,.12);f(whoosh(.8,-3,2600)[::-1],S(57)-.86,.28,0,.3);shut(S(57)-.12,.40);thud(S(57)-.06,.62,-9);gasp(S(57)+.30,.16,7)
hb(S(57)+.25,E(59),.52,.70,96,112);breath(S(58)+.2,.06,-.3,.6);shut(A(58,3)-.05,.20);wind(S(58),BLK-.02,.10);breath(E(59)+.35,.20,-.55,.75);creak(E(59)+.9,.16,-.5,-5);hb(E(59)+.05,BLK-.10,.72,1.0,112,138);cloth(E(59)+.8,.12);f(whoosh(.9,-4,2400)[::-1],BLK-.92,.36,-.2,.3)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;e=np.interp(q,[float(R(k)) for k in(FD-.012,FD+.012,FD+1.0,FD+1.05,DG-.012,DG+.012,DG+1.2,DG+1.5,BLK-.03,BLK)],[1,0,0,1,1,0,0,1,1,0]);X=X*e[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[float(R(k)) for k in(BLK-.03,BLK)],[1,0])[:,None]# the empty bed; the telephone; the black
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13)
