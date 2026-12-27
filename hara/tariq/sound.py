# «طريق الـ١٠٠ كم»: V1 sound. A road with one tune that goes round, a clock that stops it, a warm door, and nothing at all once the light is in the window
import studio,os
studio.E8=60/96/2
HAP=[76,0,79,84, 0,83,84,0, 81,0,79,76, 0,74,76,0, 77,0,81,86, 0,84,83,0, 79,81,83,84, 0,79,72,0]
HB=[(48,43),(45,40),(41,43),(43,48)];HC=[(60,64,67),(60,64,69),(60,65,69),(59,62,67)]
SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]
NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['W'][64][1][0]+3.0)))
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
HK=A(1,3)-.06;STP=A(24,2)-.02;TN0=A(39,1)-.16;TN1=A(39,3)+.42;CKR=A(47,1)-.04;GON=A(49,3)-.02;CARL=A(56,2)-.10;UP=A(63,2)-.05;Z0=A(64,1)-.03;Z1=Z0+.16;Z2=Z0+1.02;BLACK=Z2+.86;END_=BLACK+1.15
KS=E(22)+.46;MR=E(31)+.62;RS=E(37)+1.40;HP=E(27)+.16;G0=A(1,7)-.02;JN=A(20,4)-.06;SGT=E(13)+.30;S3=A(39,4)-.05;X3=S(40)-.44;V5=E(5)+.05;V6=A(6,12)-.03;SN=E(63)-.34
HPS=[HP+.14+.17*i-.008*i*i for i in range(8)]
SG100=lambda t:hp((t,60),(t+.16,67),(t+.32,63))# the board has its own three notes. every time the same, until the road lets them go
def roadM(a,z,g=1.,d=.62,ms=(48,55,51,55,48,56,51,55)):# the road: one plucked line that goes round and never arrives
    for i,t in enumerate(np.arange(a,z,d)):play(M,'harp',ms[i%8],R(t),.5,None,.20*g,.8,.002);(i%8==0 and play(M,'bass',36,R(t),.7,None,.26*g,.2))
# the hook, over the dark road
low(.0,HK,.09,.3);hi_(.0,HK,.05,(74,75),.3);SG100(1.30);hp((2.25,55),(2.55,56),(2.9,60));big(HK+.04,.30);trm(HK+.1,5.55,.08);hi_(4.4,5.55,.06,(78,79),.5);big(A(1,7)-.04,.34)
# at the door: warm, with something under it
lull(S(2)-.12,S(3)-.12,1.,pad=.9);low(S(3)-.1,S(4)-.1,.06);snk(S(3)-.05,S(4)-.1,lead=.4,comp=.5,counter=.3,perco=.5)
for i,(q,z) in enumerate(((S(4),S(5)-.1),(S(5),S(6)-.1),(S(6),S(7)-.15))):hp((q-.04,60+i),(q+.10,63+i),(q+.24,67+i));low(q,z,.06+.012*i);trm(q+.4,z,.035+.012*i,(36+i,37+i))
hi_(A(6,3),S(7)-.2,.05,(77,78),.7);bell((A(6,5)+.02,83),(A(6,6)+.02,83))
snk(S(7)-.1,S(8)-.2,lead=.55,comp=.7,counter=.4,perco=.8)
# the road
roadM(S(8)-.1,S(11)-.1,1.);low(S(8)-.1,S(10),.06);SG100(S(11)+.0);roadM(S(11)+.7,S(12)-.1,.9);low(S(12)-.1,S(13),.07);tk=.0
SG100(S(13)+.0);bell((S(13)+.35,75));trm(S(13)+.4,S(14)-.1,.07);hi_(S(13)+.6,S(14)-.1,.05,(75,76),.6);big(S(14)-.08,.24);trm(S(14),S(15)-.1,.06)
snk(S(15)-.05,A(15,4)-.1,lead=.55,comp=.6,counter=.4,perco=.8);snk(A(15,4),S(16)-.1,lead=.4,comp=.5,counter=.2,perco=.7);low(S(16)-.1,S(17)-.1,.07)
# the station, three times: the same tune, each time lower, slower and nearer
cold(S(17)-.05,S(18)-.1,1.);low(S(17)-.1,S(18),.07);hp((A(17,5),48));trm(A(17,8),S(18)-.1,.05);low(S(18)-.1,S(19),.06);roadM(S(18),S(19)-.2,.8)
big(S(19)-.05,.20,-1);cold(S(19),S(20)-.1,.9,8);low(S(19)-.1,S(21),.08);trm(S(20)-.1,S(21)-.1,.07);hi_(A(20,2),S(21)-.1,.05,(76,77),.8)
big(S(21)-.04,.26,-1);trm(S(21)-.1,A(21,6)-.05,.09);hi_(A(21,3),S(22),.07,(78,79),1.);runD(A(21,6)-.08,S(22)+.0,.225,.30);big(A(22,1)-.03,.26);low(S(22),S(23)-.1,.08)
# the clock stops: so does nearly everything
hi_(S(23)-.05,STP-.03,.08,(80,81),.8);trm(S(23)-.05,STP-.03,.09);big(STP,.50);low(S(25)-.05,S(26)-.1,.07);bell((A(25,0)+.02,71),(A(25,1)+.02,71))
trm(S(26)-.1,S(28)-.1,.075);hp((S(26),51),(A(26,1)+.0,48),(S(27),47),(A(27,1),42));hi_(S(27),S(28)-.1,.05,(77,78),1.);roadM(S(26),S(28)-.2,.5,.62,(36,43,39,43,36,44,39,43))
# the blows
big(KS,.62);big(KS+.05,.40,1);big(MR,.62);big(MR+.05,.42,2);big(RS,.70);big(RS+.05,.46,1);big(X3,.40,-1);big(HPS[7]+.24,.46);hi_(MR,MR+.85,.13,(85,86),.05);hi_(RS,RS+.85,.14,(86,87),.05);hi_(KS,KS+.7,.12,(84,85),.05);hi_(HP,HPS[7]+.2,.07,(80,81),1.2);trm(HP,HPS[7]+.2,.09,(36,37),1.);big(V5,.30,3);big(SGT,.38);big(JN+.09,.36,1);big(G0+.10,.30)
# the mirror
low(S(28)-.1,S(30),.07);cold(S(28),A(28,2)-.1,.7);hi_(A(28,2)-.05,S(29)-.05,.06,(79,80),.6);big(S(29)-.06,.26);trm(S(29),S(30)-.05,.08)
low(S(30),S(32),.055);cold(S(31),A(31,2)-.1,.6,16);hi_(A(31,2),S(32)-.1,.075,(80,81),1.8);trm(A(31,4),S(32)-.1,.07,(36,37),1.)
trm(S(32)-.1,S(33)-.12,.10);hi_(S(32)-.1,S(33)-.12,.08,(81,82),.5);big(S(33)-.10,.52)
low(S(34)-.15,S(37),.085);SG100(A(34,2)-.02);lull(S(35)-.1,S(36)-.2,.55,k=8,slow=1.8);hi_(A(35,3),S(37)-.05,.055,(75,76),1.6);big(S(36)-.06,.30);bell((S(36)+.02,75));trm(S(36),S(38)-.35,.09,(36,37),.8);hi_(S(37),S(38)-.35,.09,(82,83),.7)
# round, and back
big(S(38)-.10,.34);runD(S(38)-.05,TN0-.05,.20,.32);trm(S(38),TN0,.09);big(TN0,.50);runD(TN0+.1,S(40)-.1,.185,.36);hi_(TN0,TN1,.08,(82,83),.4);trm(TN0,S(40)-.1,.10)
# the old man was a friend
low(S(40)-.1,S(41),.07);cold(S(40)-.05,S(41)-.1,.9);sad(S(41)-.05,A(41,5)-.1,.8,flute=.8,slow=1.3);lull(A(41,5)-.1,S(42)-.15,1.05,pad=1.,flute=.8)
[big(S(42)-.10+i*.58,.14) for i in range(3)];sad(S(42)-.05,S(43)-.2,.9,flute=.9,slow=1.2)
arp(M,[48,55,60,63,67,72,75,79],A(43,1)-.2,.07,g=.30);st('vsus',[60,67],S(43),S(44)-.1,.06,.8);lull(A(43,2),S(44)-.1,.8,pad=1.)
hp((S(45)-.02,60),(S(45)+.14,67),(S(45)+.30,64));arp(M,[60,64,67,72,76],A(45,1)-.04,.06,g=.28);lull(A(45,2),S(46)-.1,.9,pad=1.);hp((S(46)-.02,62),(S(46)+.12,69),(S(46)+.26,66));arp(M,[62,66,69,74,78],A(46,1)-.04,.06,g=.28)
low(S(47)-.1,CKR,.05);arp(M,[60,64,67,72,76,79],CKR,.06,g=.34);lull(CKR+.3,S(49)-.1,.95,pad=1.,flute=.7,slow=1.1);hi_(S(49),GON-.02,.05,(76,77),.8);trm(S(49),GON-.02,.05);arp(M,[60,64,67,72,76,79,84],GON+.02,.05,g=.32)
# home
st('vsus',[64,67,72],S(50)-.15,S(51)-.1,.08,.6);lull(S(50)-.1,S(52)-.1,1.35,pad=1.5,flute=1.2,slow=1.05);lull(S(52)-.05,S(53)-.1,1.05,pad=1.2,k=16,slow=1.05)
eid(S(53)-.12,S(54)-.15,.85,lead=.8);lull(S(54)-.1,CARL-.35,1.0,pad=1.2,flute=.7,slow=1.4)
# the light in the window. nothing plays from here to the end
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

# ---- fright
def sub(t,g=.6,d=1.1,a0=96,a1=30):x=T(d);ph=np.cumsum(a1+(a0-a1)*np.exp(-x*5))/SR*TA;f(nz((np.sin(ph)+.35*np.sin(2*ph)+.15*np.sin(3*ph))*np.minimum(1,x/.004)*np.exp(-x*2.6)),t,g,0,.05)
def scream(t,d=.8,g=.30,s=0):# a dozen bows dragged up the string at once, none of them agreeing
    x=T(d);y=np.zeros(len(x))
    for i in range(12):
        q=(900+137*i)*2**(s/12);u=q*(1+.22*np.minimum(1,x/(.10+.02*i)))*(1+.012*np.sin(TA*(7+i*.6)*x+i));ph=np.cumsum(u)/SR*TA;y+=sum(np.sin(h*ph)/h for h in(1,2,3))*(1-.04*i)
    y=y*(.75+.25*np.sin(TA*23*x));y+=6*flt(rng.standard_normal(len(x)),1800,7000);f(nz(flt(y,600,7500)*np.minimum(1,x/.006)*np.exp(-x*2.4/d)*np.minimum(1,(d-x)/.05)),t,g,0,.35)
def rev(t,d=.8,g=.3):# a sound played backwards that stops dead at t
    x=T(d);y=flt(rng.standard_normal(len(x)),300,5200)+2.2*flt(rng.standard_normal(len(x)),60,260);f(nz(y*np.exp((x-d)*5.5/d)*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.006)),t-d,g,0,.05)
def glassH(t,g=.8,p=0):# a flat hand on a pane
    smack(t,g*.55);thud(t,g,-3);kn(t+.004,g*.6,-7);f(grain(.09,900,5200,.018),t,g*.5,p,.15);f(fx('Items/Toys/card_tube_bonk.ogg',-9,None,1500),t+.005,g*.8,p,.2);[clink(t+.03+i*.035,g*.05,-6+i,p) for i in range(4)]
def zap(t,g=.3):click(t,g*1.2,-3);x=T(.14);f(nz(np.sign(np.sin(TA*100*x))*np.exp(-x*16)+.8*flt(rng.standard_normal(len(x)),1500,8000)*np.exp(-x*30)),t,g*.6,.1,.2)
def shock(t,k=1.,s=0,d=.8):sub(t,1.25*k);scream(t,d,.62*k,s);thud(t,1.3*k,-6);f(whoosh(.5,-6,1800),t,.4*k,0,.3)
# ================= CUES
def drv(a,z,g=.10,s=0,on=0):# inside the car: the engine a floor below, the tyres, a small rattle
    x=T(z-a);n=len(x);w=np.minimum(1,x/.12)*np.minimum(1,(x[-1]-x)/.12);ph=np.cumsum((46+1.5*np.sin(TA*.31*x))*2**(s/12))/SR*TA
    y=sum(np.sin(h*ph+h*h)/h for h in(1,2,3,4,5,6))*.45+flt(rng.standard_normal(n),70,520)*(.8+.2*np.sin(TA*.23*x));f(nz(y*w),a,g,0,.06)
    for i,t in enumerate(np.arange(a+.4,z-.2,1.13)):f(fx('Effects/Footsteps/largethud.ogg',2,None,900,z=.12,fade=.06),t,g*.45,.3*(-1)**i,.05);f(fx('Effects/Footsteps/largethud.ogg',1,None,900,z=.12,fade=.06),t+.13,g*.35,.3*(-1)**i,.05)
def sgnW(t,g=.26):f(whoosh(.55,-3,3400),t-.30,g,.4,.2);f(grain(.10,300,1500,.03),t,g*.4,.5,.2)
def cdoor(t,g=.4,p=0):click(t,g*.7,-6);thud(t+.02,g,-1);f(fx('Items/Toys/card_tube_bonk.ogg',-8,None,1800),t+.01,g*.6,p,.2)
def fluo(a,z,g=.03):x=T(z-a);y=sum(np.sin(TA*100*h*x)/h for h in(1,2,3,5))*np.minimum(1,x/.1)*np.minimum(1,(x[-1]-x)/.1);f(nz(flt(y,90,2600)),a,g,.3,.3);[click(a+q,g*1.8,5) for q in np.arange(.35,z-a-.1,.83)]
def lantS(a,z,g=.05,p=.2):# an old lantern swinging on its handle
    for i,t in enumerate(np.arange(a,z,.42)):creak(t,g,p,5+(i%2)*2)
def skid(a,z,g=.4):# four tyres sideways
    x=T(z-a);n=len(x);u=x/x[-1];q=780+190*np.sin(np.pi*u)+25*np.sin(TA*21*x);ph=np.cumsum(q)/SR*TA;y=(np.sin(ph)+.6*np.sin(1.52*ph)+.35*np.sin(2.03*ph))*(.6+.4*np.sin(TA*37*x))+.8*flt(rng.standard_normal(n),900,5200);y*=np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.22);f(nz(flt(y,300,6000)),a,g,-.1,.25)
carP=lambda a,z,g,p0,p1,near=.5,s=0:engine(a,z,g,p0,p1,near,s)
# 0  the road from above
wind(-.1,HK,.24);carP(-.05,HK+.05,.26,.1,.3,.85);f(whoosh(1.9,-3,3000),.9,.26,0,.3);[tock(t,.05,.3*(-1)**i) for i,t in enumerate(np.arange(.5,2.6,.35))];thud(HK+.02,.8,-8);nothing(HK+.02,.5,.6)
f(whoosh(.5,-4,2600),HK-.28,.34,0,.3);carP(HK,S(2)-.15,.24,0,0,.3,-2);wind(HK,S(2)-.15,.14);lampoff(A(1,7)+.05,.30);hb(A(1,4),S(2)-.2,.22,.38,80,96)
# 2  the door
walk(S(2)-.1,A(2,5)-.05,.31,.14,-2,-.2);walk(S(2),A(2,5)-.1,.24,.08,2,.2);crick(S(2),S(7),.018);door(A(2,5)-.15,A(2,6)+.05,.16,-.1);cloth(A(2,5)+.1,.14);step(A(2,7),.12,-3)
hush(S(3)-.1,S(7)-.2,.045);f(whoosh(.4,-3,3000),S(3)-.25,.20,0,.2);cloth(S(3)+.7,.12)
for i,t in enumerate((S(4),S(5),S(6))):f(whoosh(.32,1,5200),t-.22,.26,.2,.2);stamp(t-.04,.34);pop(t+.04,.16,2+i*2);bong(t-.02,.10,-3+i)
tt(A(6,2),S(7)-.2,.5,.13);thud(A(6,7)-.05,.35,-8);gasp(A(6,8)+.02,.10,6)
smack(S(7)-.06,.10);[sob(A(7,1)+i*.14,.09,1) for i in range(4)];pop(A(7,3),.14,6);step(A(7,2)-.1,.12,2)
# 8  driving
nt=[(S(8)-.14,S(9)-.1,.26,.8,-.9,.45,0)];[carP(*q) for q in nt];wind(S(8)-.1,S(9),.10);crick(S(8),S(9),.016)
drv(S(9)-.1,S(17)-.16,.11);snor(S(9)+.95,.07,1);snor(A(9,5)+.1,.06,8);cloth(A(9,4),.08);jin(S(9)-.05,.025);[tock(A(10,1)+i*.34,.07,.3) for i in range(3)]
sgnW(S(12)-.22,.30);tt(S(12)-.1,S(13)-.1,.5,.18);sgnW(S(14)-.24,.34);thud(S(13)-.12,.5,-8);gasp(S(14)-.10,.18,7);cloth(S(14),.14)
[sob(A(15,1)+i*.15,.08,0) for i in range(5)];sgnW(S(17)-.55,.20);carP(S(16)-.1,S(17)-.1,.18,-.2,.6,.4)
# 17  the station
wind(S(17)-.1,S(18),.16);fluo(S(17),S(18)-.1,.030);creak(S(17)+.5,.07,.4,3);lantS(A(17,5),S(18)-.05,.07);carP(S(18)-.25,S(19)-.2,.30,.6,-.6,.35);f(whoosh(.5,-1,4000),S(18)-.05,.24,-.3,.2)
drv(S(19)-.12,S(21)-.1,.11);jin(S(19)-.02,.03);fluo(A(20,0),S(21)-.1,.030);lantS(S(20),S(21)-.1,.06);f(whoosh(.8,-3,3000),A(20,2)-.1,.22,-.3,.3);hb(S(20),S(21)-.1,.22,.34,84,96)
drv(S(21)-.1,A(21,6)-.1,.13,2);wind(S(21),S(22),.18);fluo(A(21,3),S(22),.03);[(lantS(A(21,6)+i*.21,A(21,6)+i*.21+.1,.11),cloth(A(21,6)+i*.21,.13,1)) for i in range(5)];stamp(A(21,6)-.02,.30);f(whoosh(.5,1,6000),S(22)-.18,.44,.6,.2)
drv(S(22)-.05,STP,.12);hb(S(22),S(23)-.1,.24,.36,92,104)
# 23  eleven past eleven
gasp(S(23)-.05,.16,6);tt(S(23)-.05,STP-.05,.25,.26);click(STP,.8,-5);thud(STP,.9,-9);powerdn(STP+.02,.34);nothing(STP+.05,.5,.35);drv(STP+.2,S(28)-.1,.08,-3);buzz(S(25)-.05,S(26)-.15,.05);[click(q,.34,-2) for q in(A(25,0),A(25,1))]
click(S(26)-.05,.24,3);[msgp(A(26,1)+i*.20,.07,.1) for i in range(3)];f(grain(.12,300,2200,.05),A(26,3),.14,0,.2);creak(S(27)+.1,.10,.1,3);[tock(A(27,1)+i*.17,.12-.01*i) for i in range(5)];hb(S(26),S(28)-.1,.24,.40,92,108)
# 28  the mirror
drv(S(28)-.1,S(32)-.1,.09,-2);cloth(S(28),.14);squeak(A(28,1),.03);cloth(A(28,2)-.05,.12);f(whoosh(.5,-4,2600),A(28,2)-.25,.24,0,.3);nothing(A(28,3)+.05,.4,.40);carP(A(28,3),S(29)+.1,.12,0,0,.9,-3)
gasp(S(29)-.08,.18,6);cloth(S(29)+.4,.16,-1);[thud(A(29,4)-.02,.30,-6)];breath(S(30)+.1,.08,0,.5);hb(S(30),S(32)-.15,.30,.50,100,126);carP(A(31,2),S(32)+.1,.24,0,0,.95,-3);hush(S(30),S(32)-.1,.06)
f(whoosh(.45,1,6000),S(32)-.20,.40,0,.2);cloth(S(32)-.10,.24);gasp(S(32)+.10,.20,6)
thud(S(33)-.10,1.2,-7);nothing(S(33)-.08,.6,.8);buzz(S(33),S(34)-.2,.05);carP(S(33)-.1,S(34)+.5,.26,.1,-.1,.4,-3);hb(S(33)+.4,S(35)-.1,.34,.44,96,104)
f(whoosh(.4,-2,3400),S(34)-.22,.22,.3,.2);click(A(34,2)-.03,.50,-4);thud(A(34,2)-.03,.4,-6);drv(S(34),S(38)-.1,.07,-3)
hush(S(35)-.1,S(38)-.15,.07);f(whoosh(.8,-5,2200),S(35)-.2,.20,0,.4);snor(A(35,3)+.05,.05,1);thud(S(36)-.05,.7,-9);nothing(S(36)-.03,.5,.6);breath(S(36)+.15,.10,0,.6);hb(S(36),S(38)-.35,.40,.56,104,132);gasp(E(37)+.18,.24,6)
# 38  back
f(whoosh(.4,2,6000),S(38)-.20,.36,0,.2);gasp(S(38)-.04,.22,5);drv(S(38)-.1,TN0,.13,1);hb(S(38),TN0,.24,.40,130,150);cloth(A(38,1)-.05,.20)
thud(TN0,.9,-5);skid(TN0+.02,TN1+.05,.50);carP(TN0-.2,S(40)+.3,.44,-.4,.6,.55,4);[cloth(TN0+.2+i*.2,.16,-3) for i in range(4)];f(whoosh(.8,-1,4200),TN1-.3,.34,.3,.3)
drv(S(40)-.1,S(41)-.1,.13,1);fluo(S(40),S(41),.03);carP(S(41)-.35,A(41,2)+.2,.36,-.7,.7,.55);wind(S(41),S(43)-.1,.13);lantS(A(41,2),S(42)-.15,.06);shim(A(41,5)-.02,.08,2)
for i in range(3):t=S(42)-.10+i*.59;shut(t,.20);f(whoosh(.3,0,5000),t-.10,.24,.3*(-1)**i,.3)
f(whoosh(.9,2,7000),A(43,1)-.35,.24,.3,.4);shim(A(43,1)-.05,.10,2);carP(S(43)-.1,S(44)+.1,.30,-.3,.5,.4);drv(S(44)-.1,S(46)-.1,.10);pop(A(45,1)-.02,.20,5);shim(A(45,1),.09,1);sgnW(S(46)-.2,.24);pop(A(46,0)+.0,.18,7);carP(S(46)-.1,S(47),.24,-.2,.5,.4)
drv(S(47)-.1,S(50)-.15,.08);click(CKR,.6,2);powerup(CKR,.22);tt(CKR+.05,S(48)+.2,.5,.26);ding(A(48,1)-.03,.16);vib(A(48,1)+.25,.2,.06)
carP(S(49)-.1,GON+.02,.16,0,0,.6,-3);buzz(GON-.32,GON,.05);lampoff(GON,.44);nothing(GON+.02,.4,.4);sob(GON+.42,.14,1);breath(GON+.35,.07,0,.4)
# 50  home
f(whoosh(1.2,2,6000),S(50)-.3,.26,0,.4);carP(S(50)-.1,S(51)+.1,.30,-.5,.2,.75);crick(S(50),S(54)-.2,.020);[click(S(50)+.12+i*.07,.10,4) for i in range(3)];bong(A(50,3)-.02,.24,-2)
cdoor(S(51)-.12,.34,.4);cdoor(S(51)+.12,.28,.5);walk(S(51)+.1,S(52)-.2,.33,.14,-2,.1);walk(S(51)+.2,S(52)-.2,.25,.09,2,-.1);clink(A(51,5),.10,3);pour(A(51,6)-.1,A(51,6)+.5,.05);steamy(A(51,5),S(52),.03)
f(whoosh(.35,0,4600),S(52)-.2,.18,0,.2);pop(A(52,1)-.02,.16,5);jin(A(52,3)-.03,.04)
[[sob(A(53,1)+.05+j*.13+i*.15,.085,(0,3,6,9)[j]+i%2) for i in range(7)] for j in range(4)];laugh(A(53,1)+.1,.05,3,1.4);clink(A(53,3)+.2,.08,5)
# 54  in bed
crick(S(54)-.1,CARL-.05,.016);cloth(S(54)-.05,.26,-6);cloth(A(54,2),.12,-7);breath(E(54)-.2,.07,0,.9);thud(S(55)-.30,.25,-9);cloth(S(55)-.02,.14)
# 56  the light. from here on, only what is there
nothing(CARL+.02,.6,.8);f(whoosh(1.4,-2,3600),CARL-.12,.40,.4,.3);engine(CARL-.5,S(58)+.35,.34,.7,-.1,.72,-1);hush(CARL,Z0,.05);buzz(CARL,CARL+.5,.03)
gasp(CARL+.30,.14,6);cloth(S(57)-.15,.22,-3);[step(S(57)+.02+i*.42,.12,1,0,i) for i in range(4)];hb(S(57),S(59)-.1,.30,.44,88,104)
f(whoosh(.5,-5,2200),S(58)-.2,.26,0,.3);thud(S(58)-.08,.8,-9);[creak(A(58,1),.09,.1,2)];powerdn(E(58)-.05,.26);click(E(58)+.02,.40,-6)
for i,(a,p) in enumerate(((A(59,2),.3),(S(60),-.3),(S(61),.2),(S(62),-.1))):buzz(a-.42,a-.10,.09);zap(a-.10,.55);sub(a+.01,.55+.10*i,.8,80,34);thud(a+.01,.55,-5-i);creak(a+.22,.10,p,-4+i)
hb(S(59),S(62)-.1,.32,.50,96,112);thud(S(62)-.10,.9,-9);nothing(S(62)-.06,.6,.6);breath(E(62)+.44,.16,0,.35);thud(S(63)-.04,.6,-9);hb(S(63),Z0-.04,.44,.76,80,70);creak(UP,.08,0,-7);creak(UP+.6,.07,0,-5);cloth(E(63)+.08,.16,-3)

# ================= THE BLOWS
rev(G0+.10,.45,.30);shock(G0+.10,.34);rev(V5,.30,.40);shock(V5,.55,3,.32);zap(V6,.35);sub(V6,.5,.4);zap(V6+.24,.35)
buzz(SGT-.5,SGT-.14,.08);zap(SGT-.14,.5);shock(SGT,.50,-2,.45);zap(SGT+.42,.45);zap(SGT+.60,.40);powerup(SGT+.62,.14)
zap(JN,.4);glassH(JN+.09,.55,.3);sub(JN+.09,.6,.7)
# the old man on the glass
rev(KS-.27,.75,.55);zap(KS-.26,.5);shock(KS,1.,0,.75);glassH(KS,1.5,-.4);glassH(KS+.09,1.3,.4);[glassH(KS+.32+i*.15,.7-.1*i,-.4 if i%2 else .4) for i in range(3)];zap(KS+.80,.6);zap(KS+.98,.45)
zap(STP+.03,.5);sub(STP,1.1,1.4,80,26);powerup(STP+.46,.16)
# small hands
[(glassH(t,.34+.05*i,(-.6,.5,-.2,.6,-.6,.1,-.4,.7)[i]),squeak(t+.07,.035)) for i,t in enumerate(HPS)];rev(HPS[7]+.24,.35,.35);shock(HPS[7]+.24,.72,1,.5);glassH(HPS[7]+.24,1.4,0)
# it comes on whenever the light goes
for t in(A(28,3)+.10,A(28,5)-.03):zap(t-.07,.40);sub(t,.55,.6)
for i,t in enumerate((A(31,3)-.03,A(31,4)+.02,A(31,5)-.03,A(31,6)-.03)):zap(t-.05,.32);sub(t,.40+.08*i,.5)
zap(E(31)+.20,.5);zap(E(31)+.32,.6);shock(MR,1.05,2,1.0);scream(MR+.50,.42,.30,6);thud(MR+.86,1.,-8)
# her head goes over; then she is on the glass behind
zap(E(37)+.35,.35);[(creak(E(37)+.42+i*.16,.22,0,-6+i),kn(E(37)+.44+i*.16,.22,6-i)) for i in range(4)];rev(E(37)+1.14,.8,.55);zap(E(37)+1.06,.4);zap(E(37)+1.14,.6)
shock(RS,1.12,1,1.0);glassH(RS,1.6,-.4);glassH(RS+.13,1.4,.4);[squeak(RS+.45+i*.2,.10) for i in range(3)]
# the other one, head on
engine(S3-.2,X3+.05,.70,0,0,.95,3);horn(X3-.62,.60,.34,0);rev(X3,.7,.45);shock(X3,.75,-3,.5);f(whoosh(.7,2,7000),X3-.1,.6,-.6,.3)
shock(S(42)-.10+.59,.36,-5,.4)
# the wall, and the street
sub(CARL,1.0,1.6,70,28);rev(A(62,0)+.02,.5,.35);sub(A(62,0)+.02,1.0,1.3);scream(A(62,0)+.02,.35,.12,-8)
shock(SN,.46,-4,.45);[kn(SN+i*.045,.45,3-i) for i in range(4)];zap(A(64,0)-.06,.3);sub(A(64,0),.6,.5)
# nobody. then her
zap(Z0,.8);lampoff(Z0+.01,.5);creak(Z0+.42,.05,.3,-3);shock(Z2,1.35,0,1.0);scream(Z2+.02,.9,.45,7);glassH(Z2,1.8,-.4);glassH(Z2+.10,1.6,.4);[glassH(Z2+.38+i*.14,.9,(-1)**i*.4) for i in range(3)]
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
    X=dip(X,[(STP+.35,S(25)-.10,.10,.12),(S(33)+.45,S(34)-.2,.10,.25),(E(37)+.12,S(38)-.12,.06,0),(TN0-.10,TN0-.01,.03,.05),(KS-.24,KS-.01,.03,0),(MR-.29,MR-.01,.03,0),(RS-.25,RS-.01,.03,0),(X3+.08,S(40)-.14,.03,.1),(CARL-.04,END_,.03,0)])
    SIL=[(BLACK,END_,.012,0),(KS-.20,KS-.01,.05,.04),(MR-.24,MR-.01,.05,.0),(RS-.20,RS-.01,.05,.0),(Z0+.30,Z2-.01,.12,.10)];Fx=dip(room(F,1.0,.24,.45),SIL+[(S(i)+.04,E(i),.05,k) for i,k in {1:.6,24:.55,32:.7,33:.27,34:.7,36:.36,37:.7,39:.62,56:.6,57:.75,58:.55,59:.8,60:.7,61:.7,62:.33,63:.7,64:.8}.items()]);Zx=dip(room(Z,1.0,.34,.9),SIL)
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13,solo=Zx)

_m,_=sf.read('audio/mix.wav');_q=np.arange(len(_m))/SR;_e=np.ones(len(_m))
for _a,_d,_k in((KS,.80,2.3),(HPS[7]+.24,.35,1.9),(MR,.95,2.5),(X3,.30,2.2),(RS,1.0,2.2),(Z2,.86,2.2)):
    _a=float(R(_a));_e=np.maximum(_e,np.interp(_q,[_a-.004,_a,_a+_d*.45,_a+_d],[1,_k,_k*.8,1]))
_y=_m*_e[:,None];_on=_e[:,None]>1;_m=np.where(_on,.70*np.tanh(_y/.70),_m);sf.write('audio/mix.wav',_m,SR)
