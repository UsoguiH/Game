# «الدور ١٣»: V1 sound. A lift that says one clean note on every floor, a floor where that note is wrong, a morning with flowers, and a tune that stops dead
import studio,os
studio.E8=60/96/2
HAP=[76,0,79,84, 0,83,84,0, 81,0,79,76, 0,74,76,0, 77,0,81,86, 0,84,83,0, 79,81,83,84, 0,79,72,0]
HB=[(48,43),(45,40),(41,43),(43,48)];HC=[(60,64,67),(60,64,69),(60,65,69),(59,62,67)]
SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]
NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][62][1]+.95)))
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
LUL=[76,0,0,79, 0,0,84,0, 0,83,0,0, 81,0,79,0, 77,0,0,81, 0,0,79,0, 0,76,0,0, 74,0,0,0]
LCH=[(48,55,64),(48,55,64),(45,52,60),(45,52,60),(41,53,60),(43,53,59),(48,55,64),(43,55,59)]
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
# ================= SCORE
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[36,43],a,z,g*2,f)
trm=lambda a,z,g=.07,ms=(36,37),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g*2.4,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
big=lambda t,g=.3,s=0:(stab(t,(36+s,42+s,48+s,54+s),g),stab(t+.015,(24+s,31+s,37+s),g*.8))
def runD(a,z,d=.235,g=.34,ms=(36,36,39,36,41,39,37,35)):# the drum that runs, and low strings chopping with it
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
# ---- the same moments as in the picture
UP0=1.30;UP1=3.12;FL=[UP0+(UP1-UP0)*(i/12)**(1/.92) for i in range(1,13)]
_a,_b=S(7)+.05,A(7,2)+.28;OFFT=[_a+(_b-_a)*(i/11)**.8 for i in range(12)]
DGT=[A(12,0)+.02,A(12,1)+.02,A(12,2)+.02];D13=A(13,1)+.55;SHUT=A(19,2)+.12;RFL=E(25)+.16;JB=[A(31,2)+.10,A(31,4)+.10,A(31,4)+.42,A(31,5)+.08,A(31,5)+.30]
OPN=A(32,1)-.05;HND=A(34,2)+.10;REL=A(35,0)+.55;CLS=A(35,2)+.02;D12=A(36,2);HCL=A(42,2)+.45;H13=A(42,5)-.08;SCW=A(43,2)+.12;MOP=A(48,0)+.10
CNT=[A(55,0),A(55,1),A(55,2)];_c,_d=CNT[2]+.32,A(55,3)+.12;CNT+=[_c+(_d-_c)*(i-4)/8 for i in range(4,13)]
BLACK=A(62,0)-.03;END_=E(62)+.95
MINOR=(48,51,55,60,63,67,72,75,79,84,87,91);MAJOR=(60,64,67,72,74,76,79,81,84,86,88,91)
# the hook: a string held over the roofs, one harp note for each floor, and then the floor that has none
low(.0,3.4,.09,.3);hi_(.0,3.35,.045,(74,75),.3);[(play(M,'harp',m,R(t),.45,None,.30,.7,.002),play(M,'glock',m+12,R(t),.34,None,.09,.9,.002)) for t,m in zip(FL,MINOR)]
big(3.42,.24);trm(3.45,5.6,.06);low(3.5,8.6,.07);bell((4.55,79),(4.95,78));trm(5.5,7.5,.09,(36,37),.3);hi_(5.6,7.5,.06,(78,79),.5);big(A(1,11)-.05,.32);hp((8.15,60),(8.35,54))
# yesterday: small and cosy, with something under it
lull(S(2)-.14,S(3)-.1,.95,pad=.9);snk(S(3)-.1,S(4)-.1,lead=.55,comp=.7,counter=.4,perco=.7);wah(A(3,4)-.05,(60,59,55),.12,.12)
snk(S(4)-.1,S(5)-.15,lead=.5,comp=.6,counter=.6,perco=.9);trm(S(4),S(5),.05);low(S(5)-.1,S(7),.07);hp((S(5)+.05,60),(S(5)+.55,63),(S(6)-.05,67));bell((A(6,1)+.05,79))
# the lights go
[play(M,'harp',m,R(t),.42,None,.24,.6,.002) for t,m in zip(OFFT,MINOR[::-1])];trm(S(7)+.5,S(11)-.1,.07);hi_(S(8)-.1,S(9)+.8,.05,(78,79),.6);big(S(9)-.03,.22);hp((S(10)+.05,51),(S(10)+.45,48))
# it goes up by itself
runD(S(11)-.1,DGT[0]-.1,.30,.20);trm(S(11)-.1,D13,.08);hi_(S(12)-.1,D13,.06,(79,80),1.4);runD(DGT[0],D13-.1,.24,.24);big(D13,.40)
# the thirteenth
low(S(14)-.2,S(19),.08,.5);cold(S(14)+.1,S(16)-.1,1.);trm(S(15),S(17),.045);cold(S(16),S(19)-.2,.9,16);hi_(A(16,5)-.1,S(18),.035,(75,76),.7);hp((S(18)+.05,51),(A(18,2)-.02,42));big(SHUT,.26)
low(S(20)-.2,S(26)-.1,.075,.5);cold(S(20),S(23)-.1,.9,8);lull(S(23)-.05,S(25)-.2,.45,k=8,slow=1.7);hp((S(24)+.9,54));cold(S(25),RFL-.1,.8);trm(S(25)+.6,RFL+.5,.05);hi_(A(25,3),S(26)+1.4,.07,(80,81),1.2);big(RFL+.10,.16)
trm(S(26)-.1,S(28)-.1,.075);hi_(S(27)-.1,S(28)-.1,.05,(78,79),.6);big(S(28)-.14,.26);low(S(29)-.15,S(31)-.1,.08);sad(S(29),S(30)-.1,.6,flute=.7,slow=1.2);lull(A(30,2)-.1,S(31)-.2,.5,k=0,slow=1.5);trm(S(30),S(31)-.05,.06,(36,37),.8);hi_(A(30,3),S(31)-.05,.07,(79,80),.7)
# she runs
runD(S(31)-.12,OPN-.05,.205,.34);trm(S(31)-.1,OPN,.09);hi_(A(31,2),OPN,.06,(80,81),1.);big(OPN,.26);runD(OPN+.25,S(34)-.15,.205,.30);trm(OPN+.2,HND-.12,.09);runD(S(34)-.12,HND-.12,.25,.24);hi_(S(34),HND-.12,.09,(81,82),1.2)
big(HND,.62);stab(HND+.03,(37,43,49,55),.5);runD(HND+.55,CLS-.05,.185,.24);trm(HND+.5,CLS-.05,.11);hi_(HND+.4,CLS-.05,.08,(82,83),.5);play(M,'harp',48,R(CLS+.35),.4,None,.3,.8,.002)
low(S(36)-.1,S(37),.06);rarp(S(36)+.1,D12-.05,(48,52,55,60,64,67,72,76),.40);lull(D12+.05,S(37)-.1,.7,k=0)
# what the aunt knew
runD(S(37)-.1,A(37,2)-.1,.23,.20);low(A(37,2),S(40),.075);hp((A(37,2),60),(A(37,2)+.5,63),(S(38)-.05,59));hi_(S(38),S(39)+.6,.035,(74,75),.8);sad(S(39)-.05,S(40)-.15,.7)
lull(S(40)-.05,S(42)-.2,1.05,pad=.9,flute=.7,slow=1.2);sad(S(42)-.1,H13-.1,.9);trm(A(42,2),H13+.4,.06);big(H13,.18);low(H13,S(44),.08);cold(S(43)-.05,S(44)-.1,.8)
sad(S(44)-.1,S(46)-.55,1.35,flute=1.2,slow=1.35);st('vsus',[62,69],S(44),S(46)-.5,.055,.8)
# the morning
arp(M,[48,55,60,64,67,72,76,79,84],S(46)-.45,.06,g=.34);lull(S(46)+.05,S(48)-.1,1.15,pad=1.1,flute=.8,slow=1.15);arp(M,[53,57,60,65,69,72,77,81],MOP-.02,.055,g=.30);lull(MOP+.45,S(50)-.1,.9,pad=.9,k=16,slow=1.2)
shimT=A(49,2);arp(M,[60,64,67,72,76,79,84,88],shimT-.05,.05,g=.26)
lull(S(50)-.05,S(53)-.2,1.35,pad=1.5,flute=1.2,slow=1.05);st('vsus',[72,76],S(51),S(53)-.2,.06,.7);arp(M,[48,55,60,64,67,72,76,79,84,88],S(52)-.02,.06,g=.32)
eid(S(53)-.15,S(55)-.05,.85,lead=.8);eid(S(55),S(58)-.02,.70,lead=.45);[play(M,'glock',m,R(t),.5,None,.10,.8,.002) for t,m in zip(CNT,MAJOR)]
arp(M,[60,64,67,72,76,79,84,88],S(57)+.02,.05,g=.28);st('vsus',[64,67,72],S(57)-.1,S(58)-.02,.08,.3)
# «بس…»: nothing plays from here to the end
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
_sh=shim
shim=lambda t,g=.12,n=3:_sh(t,g,1+(int(n)-1)%3)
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

def nothing(t,d=.5,g=.5):thud(t,g,-10);f(whoosh(.5,-8,900),t-.05,g*.35,0,.3)
def drop(t,g=.12,s=0,p=0):x=T(.14);f(nz(np.sin(TA*np.cumsum((760+1500*x/.14)*2**(s/12))/SR)*np.exp(-x*26)),t,g,p,.8)
Z=Bus(D)
# ================= CUES
def tin(t,g=.34,bad=0,p=.05):# the lift at a floor: one clean note. on the thirteenth it is flat, and there are two of them
    for q,d,a in(((1318.5,0,1),) if not bad else ((622.3,0,1),(659.3,.012,.8))):
        x=T(1.5);y=sum(b*np.sin(TA*q*h*x)*np.exp(-x*e) for h,b,e in((1,1,3.4),(2.0,.30,6),(3.01,.16,10),(5.4,.08,22)))*np.minimum(1,x/.002);f(nz(y),t+d,g*a,p,.45)
def lift(a,z,g=.10,u0=1.,u1=1.):# the machine that carries it: a low hum and a rope that ticks
    x=T(z-a);u=x/x[-1];ph=np.cumsum(58*(u0+(u1-u0)*u))/SR*TA;y=(sum(np.sin(h*ph+h)/h for h in(1,2,3,4,6))+.25*flt(rng.standard_normal(len(x)),80,500))*np.minimum(1,x/.12)*np.minimum(1,(x[-1]-x)/.12);f(nz(y),a,g,0,.2)
    for i,t in enumerate(np.arange(a+.2,z-.1,.31)):f(grain(.03,500,2600,.006),t,g*.35,.25*(-1)**i,.4)
def ldoor(a,z,g=.30,op=1,old=0):# two steel leaves on a rail
    x=T(z-a);y=flt(rng.standard_normal(len(x)),180,2300 if old else 1500)*np.abs(np.sin(np.pi*x/x[-1]))**.5*(.7+.3*np.sin(TA*(23 if old else 31)*x));f(nz(y),a,g*.55,0,.35)
    if old:door(a+.05,z,g*.45,0)
    if op:click(a,g*.7,-6)
    else:thud(z,g*1.5,-3);click(z,g,-7)
def lamps(a,z,g=.05):# bad light: it buzzes in pieces
    t=a
    while t<z:
        d=.06+.22*rng.random();buzz(t,min(z,t+d),g*(.6+.6*rng.random()));click(t,g*1.2,4);t+=d+.05+.30*rng.random()
def feetb(t,g=.14,p=0):f(fx('Effects/Footsteps/snowstep2.ogg',-2,120,1800,z=.14,fade=.06),t,g,p,.35);thud(t,g*.7,-2)
# 0  over the roofs, up twelve floors, and one more
wind(-.1,3.6,.26);f(whoosh(1.4,-3,3600),-.05,.40,0,.3);f(whoosh(.8,2,5200),.75,.34,0,.3);f(whoosh(2.1,-1,2600),1.15,.22,0,.3)
[(click(t-.01,.20,1),tin(t,.045+.004*i)) for i,t in enumerate(FL)];nothing(3.42,.5,.8);buzz(3.5,3.95,.06);thud(3.42,.7,-9)
# 1  she is alone in it
s4=A(1,3)-.05;lift(s4,A(1,6),.10);[lampoff(A(1,5)+.12,.30)];lamps(A(1,5)+.2,A(1,6)+.1,.05);hush(A(1,6),S(2)-.15,.05);L13=A(1,9)-.05;click(L13,.5,-3);powerup(L13,.30);buzz(L13,A(1,11)-.1,.06);tin(L13+.02,.16,1)
cloth(A(1,11)-.36,.14);gasp(A(1,11)-.10,.32,5);cloth(A(1,11)-.05,.30);buzz(A(1,11),S(2)-.2,.045);hb(A(1,11)+.1,S(2)-.15,.34,.42,96,110)
# 2  yesterday
walk(S(2)-.1,S(3)-.2,.30,.13,-3,-.2);walk(S(2)-.02,S(3)-.2,.33,.10,2,.2);smack(S(2)+.7,.08);cloth(S(2)+.8,.12);tt(S(3)-.12,A(3,3)-.1,.5,.16);bong(S(3)-.05,.16,-2)
smack(A(3,4)-.05,.20);gasp(A(3,4),.16,2);f(whoosh(.35,1,5000),A(3,3)-.2,.22,0,.2);nothing(A(3,5)+.02,.3,.25);wind(A(3,5),S(5)-.2,.13);crick(A(3,5)+.1,S(5)-.2,.022)
runS(S(4)-.1,S(5)-.2,.21,.20,.2);jin(S(4)+.5,.05);jin(S(4)+1.2,.05)
# 5  back to it
ldoor(S(5)-.2,S(5)+.45,.30);tin(S(5)-.22,.18);walk(S(5)+.25,S(6)-.2,.34,.18,-2);H=A(6,1)+.02;click(H,.55,-2);pop(H+.01,.12,3);ldoor(S(6)-.15,H-.1,.20,0);lift(H+.1,S(7)+.4,.12,.7,1.)
[(click(t,.24+.02*i,-1-i%5),f(grain(.05,1500,7000,.010),t,.09,.4*(-1)**i,.3)) for i,t in enumerate(OFFT)];lampoff(OFFT[-1],.55);powerdn(OFFT[-1],.45);hush(OFFT[-1],S(11),.05);thud(OFFT[-1]+.02,.6,-8)
L=A(8,3)-.02;[click(L-.25+i*.09,.12,3) for i in range(3)];click(L,.6,-3);powerup(L,.30);buzz(L,S(11)-.2,.05);tin(L+.02,.18,1);thud(S(9)-.03,.6,-9);gasp(S(10)-.15,.17,6);cloth(S(10)-.05,.18);hb(S(9),S(11)-.1,.30,.42,84,104);breath(S(10)+.35,.07,0,.4)
# 11  it goes by itself
thud(S(11)-.10,.8,-7);bolt(S(11)-.10,.30);creak(S(11)-.02,.16,0,-4);lift(S(11)-.05,D13,.24,.75,1.25);wind(S(11),S(12),.12);[creak(S(11)+.5+i*.62,.10,.3*(-1)**i,-3+i) for i in range(3)]
[(tin(t,.36),thud(t,.22,-5)) for t in DGT];hb(S(12)-.05,D13-.1,.20,.38,100,132);[lamps(t+.05,t+.35,.03) for t in DGT]
thud(D13,1.0,-8);creak(D13-.10,.30,0,-6);bolt(D13+.02,.35);tin(D13+.06,.42,1);powerdn(D13+.1,.30);hush(D13+.2,S(14),.07)
# 14  the thirteenth
oa,oz=A(14,0)+.05,A(14,2)+.25;ldoor(oa,oz,.34,1,1);wind(oa+.2,S(17),.15);hush(oz,S(20),.06);lamps(S(15)-.1,S(16),.045);breath(S(14)+1.1,.07,0,.7)
f(whoosh(.35,3,6000),A(15,3)-.10,.24,0,.3);shim(A(15,3)-.02,.07,2);f(whoosh(.35,-3,3000),A(15,3)+.36,.24,0,.3);nothing(A(15,3)+.42,.3,.35)
[step(S(16)-.08+i*.58,.20,-4,.1*(-1)**i,i) for i in range(3)];[scr(S(16)+.1+i*.58,S(16)+.25+i*.58,.04) for i in range(3)]
fo=A(16,6)-.03;lamps(S(16)+.9,fo,.05);[lampoff(fo+i*.11,.32) for i in range(4)];g=A(16,7)-.02;[(click(g+i*.10,.24,2),) for i in range(4)];powerup(g,.14);lamps(g+.1,S(18),.05);gasp(fo+.12,.16,6)
door(S(17)+.1,S(18)-.2,.20,-.1);[step(S(18)-.05+i*.55,.14,-5,0,i) for i in range(2)];thud(A(18,2)-.02,.45,-9);creak(A(18,2)+.1,.10,.1,-2)
ldoor(A(19,1)-.1,SHUT,.46,0,1);thud(SHUT,.9,-6);gasp(SHUT+.08,.22,6);hb(SHUT+.2,S(20),.36,.40,110,116)
# 20  the old flat
creak(S(20)-.15,.16,-.1,-2);[step(S(20)-.05+i*.5,.15,-5,0,i) for i in range(3)];hush(S(20)-.1,S(28)-.1,.06);wind(S(21)-.1,S(23),.08);creak(S(22)+.2,.10,-.3,-5);tock(A(22,2)-.02,.28);[tock(A(22,2)+.62*(i+1),.16-.03*i) for i in range(1)];f(fx('k:glass_001.wav',5,None,7000),A(22,2)+.02,.08,.1,.5)
f(whoosh(.5,-3,2600),S(23)-.2,.16,0,.3);[f(whoosh(.3,0,4200),t-.05,.16,.2,.3) for t in(A(24,1)+.32,A(24,3)+.18)];[spn(t+.15,.04) for t in(A(24,1)+.32,A(24,3)+.18)];creak(S(25)-.05,.08,.2,-6)
breath(RFL-.10,.12,.3,.9);nothing(RFL+.05,.4,.45);hb(A(25,3),S(26)-.1,.26,.44,84,112)
hb(S(26)-.1,S(28)-.15,.40,.54,112,140);breath(A(26,1)+.2,.14,.6,.6);feetb(S(27)-.25,.22,.4);feetb(S(27)+.55,.22,.35);creak(S(27)+.6,.12,.3,-1);drop(S(27)+1.2,.06,-4,.4)
f(whoosh(.35,1,6000),S(28)-.18,.44,0,.2);gasp(S(28)-.16,.20,6);cloth(S(28)-.14,.18);thud(S(28)-.14,.60,-7)
hush(S(29)-.1,S(31)-.1,.05);breath(S(29)+.4,.07,.2,1.0);cloth(A(29,2)-.05,.12,-2);sob(A(29,5)-.1,.06,7);cloth(S(30)-.05,.16);creak(A(30,1),.09,.1,2);breath(A(30,1)+.4,.09,.1,.6);nothing(A(30,4)-.05,.4,.45);hb(A(30,2),S(31)-.15,.30,.46,90,124)
# 31  she runs, and the lamps go out after her
runS(S(31)-.12,A(31,2)-.10,.165,.34);[lampoff(S(31)+.05+i*.24,.34) for i in range(4)];[(click(t,.60,-1-i%2),thud(t,.34,0),pop(t,.10,2)) for i,t in enumerate(JB)];[gasp(t,.12,6) for t in(S(31)+.35,A(31,4)+.6)];lampoff(JB[3]-.10,.40);hb(A(31,2),OPN,.26,.42,136,168)
ldoor(OPN,OPN+.42,.44);tin(OPN-.02,.34,1);runS(OPN+.32,S(33)-.1,.16,.30);f(whoosh(.6,2,6000),OPN,.26,0,.4)
Q=A(33,2)+.02;[(click(t,.50,-2),pop(t,.09,3)) for t in(Q,Q+.24,Q+.44)];step(S(33)-.02,.24,-2);gasp(S(33)+.45,.12,5)
a=A(34,0)+.15;ldoor(a,HND-.03,.26,0);hb(S(34)-.1,HND-.12,.24,.46,120,160);[lampoff(t,.34) for t in(A(34,0)+.46,A(34,1)+.21,A(34,1)+.53)];breath(A(34,1),.10,0,.4)
# 34  the hand
thud(HND,1.3,-7);thud(HND+.01,1.0,-2);kn(HND,.6,-3,.4);smack(HND+.01,.20);f(whoosh(.3,3,7000),HND-.06,.36,0,.2);gasp(HND+.18,.4,6);bolt(HND+.03,.35);ldoor(HND+.35,S(35)-.05,.11)
hb(HND+.5,CLS-.1,.24,.40,150,176);[(creak(S(35)-.05+i*.26,.18,.1,-3+i),cloth(S(35)+i*.26,.20,-5)) for i in range(2)];gasp(S(35)-.1,.18,3);smack(REL,.12);cloth(REL,.24)
ldoor(REL+.05,CLS,.36,0);thud(CLS,1.0,-6);sob(A(35,1)+.05,.07,8);breath(CLS+.18,.13,0,.5)
lift(S(36)-.1,D12-.05,.20,1.2,.8);tin(D12,.40);powerup(D12,.14);thud(D12+.02,.25,-5);ldoor(D12+.42,D12+.9,.30);runS(D12+.8,A(37,2)-.12,.175,.26)
# 37  the aunt
[sob(S(37)+.2+i*.45,.09,6) for i in range(2)];[cloth(A(37,2)+i*.22,.12,1) for i in range(4)];tt(S(38)-.1,S(40)-.2,.5,.07);gasp(S(38)-.05,.12,1);nothing(A(38,2)-.05,.4,.40);breath(S(39)-.35,.08,0,.3)
paper(S(40)-.30,.16,0,-1);chirp(S(41)+.05,.07,.4);runS(S(41)-.02,S(42)-.2,.20,.13,.1,2);[sob(S(41)+.2+i*.15,.05,9+i%2) for i in range(6)];f(whoosh(.5,2,6000),S(41)-.25,.20,0,.3)
f(whoosh(.5,-3,3000),S(42)-.3,.22,0,.3);[step(S(42)-.05+i*.42,.17,1,0,i) for i in range(2)];ldoor(A(42,2)-.15,HCL,.36,0);thud(HCL,.5,-5);lift(HCL+.1,H13,.12,.8,1.2);tin(H13,.34,1);hush(H13,S(43)-.1,.05);powerdn(E(42)+.05,.22)
[scr(S(43)-.05+i*.30,S(43)+.10+i*.30,.07) for i in range(int((SCW-S(43))/.30))];click(SCW,.45,1);[clink(SCW+.42+i*.13,.11-.03*i,-6+i) for i in range(3)]
sob(S(44)-.05,.12,1);sob(A(44,1)+.1,.11,2);drop(S(44)+.5,.08,-2,.1);hush(S(45)-.1,S(46)-.5,.055);wind(S(45)-.1,S(46)-.5,.08);sob(A(45,4),.08,8);breath(S(45)+.8,.06,.1,1.);drop(A(45,5)+.2,.07,0)
# 46  the morning
M0=S(46)-.50;f(whoosh(1.0,3,8000),M0-.1,.24,0,.5);shim(M0,.12,3);[chirp(M0+q,.09,p) for q,p in((.15,.4),(.8,-.4),(2.2,.5))];cloth(A(46,3),.16,-2);[pop(A(46,3)+.1+i*.14,.08,3+i*2) for i in range(3)];[rustle(A(46,2),A(46,4)+.3,.16,.05)]
sob(S(47)-.05,.08,1);sob(A(47,3)+.2,.08,1);chirp(S(47)+1.,.05,.5);click(A(47,4)+.32,.12,3);breath(E(47)-.2,.06,0,.5)
tin(MOP-.04,.36);ldoor(MOP,MOP+.6,.32);f(whoosh(1.0,4,8000),MOP+.05,.20,0,.5);shim(MOP+.15,.10,2);f(whoosh(.5,1,5000),S(49)-.2,.20,0,.3)
[shim(A(49,2)+i*.55,.10-.02*i,1+i) for i in range(3)];[f(fx('k:glass_001.wav',9+i*2,None,9000),A(49,2)+.05+i*.08,.05,.3*(-1)**i,.5) for i in range(5)]
cloth(S(50)-.05,.20,-3);gasp(S(50)+.15,.10,2);[sob(A(50,2)+.02+i*.16,.10,4+i%2) for i in range(4)];sob(A(50,3)+.3,.09,1);shim(S(51)-.05,.06,3);[sob(A(51,2)+i*.15,.09,5+i%2) for i in range(4)]
smack(S(52),.08);cloth(S(52)-.05,.40,-5);cloth(S(52)+.35,.22,-7);thud(S(52)-.02,.30,-6);chirp(S(52)+.4,.05,.4)
# 53  all of them
lift(S(53)-.1,S(58)-.05,.045,1.,.95);[pop(A(53,k)-.02,.10,9-k) for k in(3,4,5,6)];[cloth(A(53,k),.10,2) for k in(3,4,5,6)];[sob(A(53,6)+.2+i*.15,.05,7+i%2) for i in range(3)];pop(A(54,2),.12,8)
[(click(t-.03,.13,1),tin(t,.030 if i in(0,1,2,11) else .06)) for i,t in enumerate(CNT)];shim(CNT[-1]+.05,.10,2);shim(S(57)-.05,.10,3);[sob(S(57)+.1+i*.15,.07,6+i%3) for i in range(6)]
# 58  «بس…»
nothing(S(58)-.02,.4,.8);hush(S(58),BLACK,.045);breath(S(58)+.62,.07,0,.4);hb(S(59)-.1,S(61)-.1,.20,.44,60,84);creak(S(59)+.55,.06,.1,-6)
thud(A(60,1)-.10,.5,-9);buzz(A(60,1)+.3,S(61)-.1,.018)
V=S(61)-.04;click(V-.03,.8,-3);powerup(V+.02,.18);thud(V-.03,.7,-10);tin(V-.02,.20,1);buzz(V+.42,BLACK-.01,.09)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    X=dip(X,[(SHUT-.02,S(20)-.25,.03,.12),(HND-.10,HND-.01,.03,0),(CLS+.02,CLS+.45,.04,.05),(S(58)-.06,END_,.015,0)])
    Fx=dip(room(F,1.0,.24,.45),[(S(58)-.05,S(58)+.02,.02,.25),(BLACK,END_,.012,0)]);Zx=dip(room(Z,1.0,.34,.9),[(BLACK,END_,.012,0)])
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13,solo=Zx)
