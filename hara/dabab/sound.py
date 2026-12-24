# «ليلة الضباب»: V1 sound. Far bells over a drone, lamps that snap off, feet that nobody has, a dead stop when he walks out, and one word over the black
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
# ================= SCORE   D minor and fog: far bells over a low fifth, one semitone tighter for every lamp that dies. A drum that runs. F major at the door. Then he walks out and it stops dead
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
T5=A(11,1)-.02;T6=A(15,1)-.04;T4=A(28,0)-.02;STOP=S(51)-.35;BLK=A(56,2)+.02;KK=[A(44,k)-.04 for k in(0,2,3)]
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs, and low strings chopping with it
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
# the hook: a drone out of nothing, bells a long way off, and it closes over him
lowm(.0,S(1)+.1,.12,.3);bell((.10,86),(.75,81),(1.45,82),(2.15,77));trm(.6,A(0,5)+.1,.075,(38,39),1.2);hi_(1.2,A(0,5)+.35,.05,(80,81),1.2);stab(A(0,5)-.02,(38,44,50,56),.22)
[bell((A(1,1)-.04+.17*i,74+i*4)) for i in range(3)];lowm(S(1),S(2)-.1,.09,.3);[stab(A(1,3)-.02+.2*k,(38+k,44+k,50+k),.12+.05*k) for k in range(3)];hi_(A(1,3),S(2)-.05,.05,(80,81),.2)
# the three of them
snk(S(2)-.15,E(4)+.2,lead=.45,comp=.65,counter=.45,perco=.3);[bell((S(i)-.04,m)) for i,m in((2,77),(3,81),(4,84))];stab(S(3)-.05,(39,46,54),.08);stab(S(4)-.05,(40,47,55),.10)
# a year ago
lull(S(5)-.2,A(5,3)-.05,.8,pad=.6,flute=.5);stab(A(5,3)-.03,(38,44,50,56),.15);trm(A(5,3),S(6)-.1,.075,(38,39),.3);hi_(A(5,6)-.1,S(6)-.1,.055,(79,80),.4);sad(S(6)-.1,S(7)-.3,.85)
# tonight
lowm(S(7)-.2,S(8)-.1,.08);cold(S(7),S(8)-.2,.9);hap(S(8)-.15,S(9)-.25,lead=.45,comp=.6,counter=.4,perco=.3);lowm(S(9)-.2,S(10)-.1,.08);[bell((A(9,2)-.05+.21*k,86-4*k)) for k in range(3)]
low(S(10)-.1,S(11)-.1,.07);arp(M,[57,62,65,69],S(10)+.55,.06,g=.16);trm(S(11)-.1,T5,.075,(38,39),.5);hi_(A(11,0)+.4,T5,.05,(76,77),.4)
stab(T5+.30,(38,44,50,56),.24);trm(T5+.3,S(12)-.1,.06,(39,40),.4);stab(S(12)-.04,(39,45,51,57),.22);rarp(A(12,1)-.05,S(13)-.1,(50,53,57,62,65,69),.26);trm(S(13)-.1,A(13,3),.09,(39,40),.2);hi_(S(13),A(13,3),.06,(78,79),.3);stab(A(13,4)+.1,(38,45,53),.10)
cold(S(14)-.1,S(15)-.4,1.1,2);lowm(S(14),S(15)-.4,.09,.5);hi_(A(14,3),S(15)-.35,.055,(74,75),.8)
trm(S(15)-.3,T6,.08,(39,40),.3);stab(T6,(39,45,51,57),.26);lowm(T6+.2,S(16)-.2,.09,.5);cold(T6+.5,S(16)-.2,.9)
stab(A(16,1)-.03,(40,46,52,58),.17);trm(S(16),S(17)-.1,.07,(39,40),.4);hi_(A(17,0)-.05,S(18)-.3,.06,(81,82),.3);lowm(S(17)-.1,S(18)-.3,.09,.3)
trm(S(18)-.3,S(20)-.2,.07,(40,41),.6);bell((A(18,2),82),(A(18,4),81));hi_(S(19),E(19)+.3,.045,(76,77),.6);snk(S(20)-.2,S(21)-.15,lead=.4,comp=.6,counter=.4,perco=.3)
sad(S(21)-.1,E(21)+.25,.95,k=8);lowm(E(21)+.2,E(22)-.3,.06,.5)
# nothing at all, and then the other voice
hi_(E(22)+.3,S(24)-.1,.06,(83,84),1.0);trm(S(23)-.3,S(24)-.1,.07,(33,34),.6);stab(S(24)-.08,(38,44,50,56),.24);lull(S(25)-.15,S(26)-.1,.9,pad=.8,flute=.6);trm(S(26)-.1,A(27,2)-.1,.085,(40,41),.3);hi_(S(26),A(27,2)-.08,.055,(77,78),.5)
stab(A(27,2)-.04,(39,45,51,57),.26);trm(A(27,2)+.2,T4-.04,.09,(41,42),.3);stab(T4+.34,(33,39,45,51),.30)
for t in np.arange(A(28,1)+.2,S(30)-.2,1.15):bell((t,81))
lowm(S(29)-.2,S(30)-.15,.07,.4);trm(S(30)-.1,A(30,2)-.08,.09,(33,34),.4);stab(A(30,2)-.04,(38,44,50,56),.32)
arp(M,[53,57,60,65,69],S(31)-.05,.06,g=.2);low(S(31)-.1,S(33)-.2,.09,.3);lull(S(32)-.1,S(33)-.1,1.,pad=.9,flute=.6);sad(S(33)-.1,S(34)-.1,.95);wah(A(34,0)-.02,(57,58),.2,.14);stab(A(34,3)-.05,(38,44,50,56),.24)
trm(A(34,3)+.2,S(36)-.2,.08,(33,34),.5);hi_(S(35)+.4,S(36)-.1,.07,(82,83),1.2);trm(S(36)-.1,A(36,3)-.08,.09,(34,35),.3);stab(A(36,3)-.05,(38,44,50,56),.34)
# run
runD(A(36,3),S(39)-.05);runD(S(39)-.05,S(41)-.1,.215,.38,(39,39,42,39,44,42,40,38));runD(S(41)-.1,A(43,1)-.10,.20,.40,(41,41,44,41,46,44,42,40))
trm(S(37),S(39),.085,(50,51),.3);trm(S(39),S(41),.095,(51,52),.3);trm(S(41),A(43,1)-.1,.10,(53,54),.3);hi_(A(38,4)-.1,S(39),.06,(80,81),.2);hi_(A(39,4),A(43,1)-.1,.065,(81,82),.5);[stab(q,(38+i,44+i,50+i),.20) for i,q in enumerate((A(38,4)-.05,A(39,4)-.05,S(40)-.05,S(42)-.05))]
# they stop: everything stops
hi_(A(43,1)+.5,KK[0]-.05,.05,(83,84),1.4);trm(A(43,1)+.4,KK[0]-.05,.06,(33,34),1.4)
[stab(k,(38+2*i,44+2*i,50+2*i),.24) for i,k in enumerate(KK)];trm(KK[2]+.1,S(45)-.05,.10,(42,43),.2)
# dawn
arp(M,[53,57,60,65,69,72,77,81,84],S(45)-.02,.05,g=.26);st('csus',[41,53,60],S(45)-.05,S(47),.11,.4);lull(A(45,2)-.05,S(47)-.1,1.25,pad=1.5,flute=1.,slow=1.3)
sad(S(47)-.1,S(48)-.15,1.,k=0);hap(S(48)-.15,A(49,5)-.1,lead=.75,comp=1.,counter=.8,perco=.7);low(S(47),S(50)-.2,.07,.6)
# her mother looks. it thins out, and it goes wrong
low(A(49,5)-.1,A(50,1),.05,.5);bell((S(50),81),(A(50,1),77),(A(50,2),74));trm(A(50,3)-.1,STOP+.2,.07,(38,39),.9);hi_(A(50,3),STOP+.2,.06,(74,75),1.2)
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
def lines(v):# her own voice when it is only the fog that is speaking: further off, with the street round it
    import json;L=json.load(open('audio/tl.json'));Wd=L['W'];L=L['L'];v=v.copy();n=int(1.5*SR);tt_=np.arange(n)/SR
    def room_(a,b,lo,hi,dry,wet,k,gain,tail,pre=.03):
        a,b=int((a-.02)*SR),min(len(v),int((b+.05)*SR));x=v[a:b].copy();m=int(tail*SR);y=np.zeros(min(len(v)-a,len(x)+m));y[:len(x)]=x;keep=v[b:a+len(y)].copy();y=flt(y,lo,hi)
        ir=rng.standard_normal(n)*np.exp(-tt_/k);ir=np.concatenate([np.zeros(int(pre*SR)),ir]);ir=flt(ir,lo,hi*.8);ir/=np.sqrt((ir**2).sum());w=fftconvolve(y,ir)[:len(y)]
        o=dry*y+wet*w;o*=np.minimum(1,np.arange(len(o))[::-1]/(.25*SR));o*=np.sqrt((x**2).mean())/np.sqrt((o[:len(x)]**2).mean()+1e-9)*gain;v[a:a+len(o)]=o;v[b:b+len(keep)]+=keep
    room_(S(17),E(17),170,6500,.86,.40,.34,.95,.75);room_(A(21,4),E(21),170,6500,.86,.38,.34,.95,.7);room_(A(23,3),E(23),170,6500,.80,.46,.38,.95,.5)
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
# the hook: it comes down the street
wind(0,S(1),.20);fogS(0,S(1)+.2,.17);f(whoosh(2.4,-7,1600),.35,.40,0,.4);crick(0,1.5,.012);thud(.03,.45,-8);bounce(1.65,.10,3,-.3);bounce(2.05,.09,3,-.2);f(whoosh(.8,-3,2600),A(0,5)-.35,.42,0,.4);thud(A(0,5),.40,-7);bounce(E(0)+.02,.07,3,0)
[pop(A(1,1)-.04+i*.17,.15,2+i*3,.4*(1-i)) for i in range(3)];fogS(S(1),S(2),.08);[(thud(A(1,3)-.02+i*.2,.36,1-i),whip(A(1,3)-.06+i*.2,.10,.16)) for i in range(3)];gasp(A(1,3)-.1,.12,6)
# the rules
wind(S(2)-.2,S(5)-.2,.12);pop(S(2)-.04,.15,3);walk(S(2)-.1,E(2)+.2,.34,.12);pop(S(3)-.04,.15,5);call(A(3,1)-.1,.15,-.5);call(A(3,1)+.25,.12,.5);cloth(A(3,3)-.05,.12);pop(S(4)-.04,.15,7);cloth(A(4,2)-.06,.16)
# a year ago
f(whoosh(.5,2,5200),S(5)-.35,.16,0,.4);shim(S(5)-.15,.06,2);walk(S(5)-.1,A(5,3)-.1,.36,.12);cloth(A(5,3)-.02,.22);f(whoosh(.6,1,4200),A(5,3),.14,0,.3);f(whoosh(1.5,-6,1500),A(5,6)-.15,.44,.2,.5);fogS(A(5,6)-.1,S(6),.16);gasp(A(5,6)+.35,.14,3);paper(S(6)+.05,.16);wind(S(6)-.1,S(7)-.2,.18);sob(E(6)+.05,.06,1)
# tonight
creak(S(7)-.2,.16,.3);fogS(S(7),S(11),.09);step(S(7)+.35,.14,-3);step(S(7)+.75,.12,-2);laugh(S(8)-.05,.10,9,.9,.2);[tick(A(8,2)-.05+i*.09,.10,6+i%3) for i in range(6)];cloth(A(8,4)-.05,.10);walk(S(9)-.1,S(10)-.1,.36,.13);[(tick(A(9,2)-.05+.21*k,.2,5-k),pop(A(9,2)-.05+.21*k,.13,6-2*k)) for k in range(3)]
walk(S(10)-.1,S(10)+.6,.33,.14);shim(A(10,1)-.05,.06,2);buzz(S(11)-.1,T5,.06);lampoff(T5-.05,.36);wind(T5,S(15),.16);gasp(S(12)-.06,.18,5);cloth(S(12),.16);thud(S(12)+.30,.2,2);f(whoosh(.45,2,5200),A(12,1)-.05,.18,.2,.2)
heartS(S(13)-.1,S(15)-.3,.30);tock(S(13)-.04,.30);tock(S(13)+.42,.24);cloth(A(13,3)-.05,.18);f(whoosh(.3,3,5200),A(13,3)-.1,.12,0,.2)
ice(A(14,2)-.1,S(15)-.4,.11);call(A(14,2),.12);f(whoosh(1.0,-4,2000)[::-1],S(14)-.2,.16,0,.4)
buzz(S(15)-.3,T6,.07);lampoff(T6,.72);wind(S(15),S(17),.18);hush(T6+.3,S(16),.05)
# the voice in front
heartS(S(16)-.1,S(18),.34);gasp(A(16,1)-.02,.13,6);call(S(17)-.25,.24);call(A(17,3)-.15,.16,.3);fogS(S(17)-.2,S(20),.13);cloth(S(18)-.35,.08);heartS(S(18),S(20)-.2,.36);ice(A(18,2)-.1,A(18,2)+.7,.05);creak(S(19)-.1,.06,.3,4);call(S(19)-.1,.08,.4)
[call(S(20)-.1+.35*i,.17,(-.6,.6,0)[i]) for i in range(3)];fogS(S(20)-.2,E(22),.12);sob(S(21)+.3,.12,4);call(A(21,4)-.2,.18);sob(E(21)+.05,.13,8);sob(E(21)+.5,.09,8)
f(whoosh(1.0,-6,1500)[::-1],S(22)+.05,.20,0,.5);hush(E(22)-.2,S(23)-.1,.05)
# the other one
call(A(23,3)-.25,.22,.6);heartS(S(23)-.2,A(27,2)-.1,.36);paper(S(24)-.08,.22,-.3);wind(S(23),S(25)-.2,.15);matchS(S(25)-.12,.12);crick(S(25),S(26),.014);laugh(A(25,1)+.5,.05,6,.8,.2);cloth(S(26)-.1,.14);sob(S(26)+.1,.08,4)
cloth(A(27,2)-.10,.16);thud(A(27,2)-.02,.4,-3);thud(A(27,2)+.22,.34,0);whip(A(27,2)+.18,.10,.16);buzz(S(28)-.40,T4,.10);lampoff(T4-.06,.40);thud(T4+.34,.40,-8)
hush(T4+.3,S(30),.06);heartS(A(28,1)+.1,A(30,2)-.1,.42);[(thud(A(29,0)-.02+i*.22,.26,1-i),whip(A(29,0)-.06+i*.22,.08,.12)) for i in range(2)];bell_=pop(A(29,2)-.05,.10,9)
f(whoosh(.45,-1,3200),A(30,1)-.1,.22,-.4,.2);thud(A(30,2)-.04,.52,-4);cloth(A(30,2)-.04,.30);gasp(A(30,2)+.05,.20,6);shim(S(31)-.02,.08,3)
wind(S(32)-.2,S(36),.13);cloth(S(32)-.05,.08);sob(S(33)-.12,.13,3);sob(E(33)+.02,.10,3);tock(A(34,0),.22);thud(A(34,3)-.05,.42,-3);heartS(S(35)-.1,A(36,3)-.1,.42);call(E(35)+.1,.10,.6);thud(A(36,3)-.05,.5,-4);whip(A(36,3)-.08,.2,.26)
# run
runS(A(36,3)+.1,A(38,1)+.2,.168,.24);runS(A(36,3)+.17,A(38,1)+.2,.180,.17,.3,1);[gasp(t,.10,5+i%2) for i,t in enumerate(np.arange(S(37)-.3,S(41),.62))];wind(S(37)-.2,A(43,1)-.1,.30)
tread(A(38,2)-.02,.42,0);tread(A(38,2)+.26,.42,.1);tread(A(38,3)-.02,.46,-.4);tread(A(38,3)+.14,.40,.4);many(A(38,4)-.15,A(43,1)-.06,9,24,.24)
runS(S(39)-.1,S(43)-.05,.160,.20,-.1);cloth(A(39,4)-.05,.30);creak(A(39,3),.12,.3,-3);scr(A(39,4)-.05,A(39,5)+.3,.10);cloth(S(40)-.05,.28);thud(S(40)-.05,.34,-2);f(whoosh(.9,0,4200),S(41)-.2,.34,0,.3);step(S(42)-.1,.2,-4);step(S(42)+.05,.2,-3);cloth(S(42)+.3,.2);cloth(S(42)+.8,.16)
# and stop
tread(A(43,1)-.06,.60,.1);hush(A(43,1),S(44)-.1,.05);heartS(A(43,1)+.35,KK[0]-.1,.46);call(E(43)+.35,.17,.2);creak(E(43)+.75,.10,.2,-6)
[kn(k,1.0,-1,.3,1) for k in KK];gasp(KK[2]+.45,.14,5);[kn(E(44)+.06+i*.17,.6,0,.3) for i in range(3)]
bolt(S(45)-.12,.34);creak(S(45)-.02,.22,0,0);f(whoosh(1.1,2,6500),S(45),.26,0,.4);shim(S(45)+.15,.10,3);chirp(A(45,2),.10,.5);chirp(A(45,2)+.9,.08,-.4);f(whoosh(2.2,-4,2600)[::-1],A(45,2)+.1,.24,0,.5);chirp(A(46,1)-.2,.10,.2)
gasp(S(47)-.12,.12,4);cloth(S(47)+.15,.24);sob(A(47,2),.11,1);sob(A(47,3)+.5,.09,1);chirp(S(48)-.3,.06,.6);runS(S(48)-.2,A(48,2),.17,.12,.2,2);thud(S(48)+.1,.18,3);cloth(A(48,3)-.02,.24);sob(E(48)+.05,.09,0);laugh(S(49)-.1,.09,8,.8,-.1);chirp(A(49,3)-.1,.05,.5);ice(A(49,5)-.05,S(50)-.05,.05);call(A(49,5),.10)
heartS(A(50,2)-.1,STOP+.1,.32);gasp(A(50,4)-.05,.12,1)
# he comes out
hush(STOP+.02,BLK-.02,.05);clk_(STOP+.35,S(54)-.3,.5,.11);[step(STOP+.45+i*.50,.20,-4,.05,i) for i in range(5)];creak(A(51,3)+.4,.12,-.1);tick(S(52)+.05,.2,0);scr(S(52)+.1,S(52)+.45,.05);thud(A(52,1)-.05,.22,0);sob(S(53)-.3,.06,5);paper(A(53,3)-.08,.26);thud(A(53,3)-.06,.40,-4)
call(S(54)-.2,.26);fogS(S(54)-.1,A(54,1)-.1,.16);heartS(A(54,1)-.1,BLK-.05,.46);gasp(A(54,1)+.1,.12,6);thud(A(55,1)-.02,.50,-5);whip(A(55,1)-.06,.12,.18);call(S(56)-.15,.20);ice(S(56),BLK-.05,.05)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;e=np.interp(q,[float(R(k)) for k in(STOP-.015,STOP+.015)],[1,0]);X=X*e[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[float(R(k)) for k in(BLK-.03,BLK)],[1,0])[:,None]# he walks out: no more music. at the black there is only her last word
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=16)
