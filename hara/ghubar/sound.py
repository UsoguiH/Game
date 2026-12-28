# «ليلة الغبار»: V1 sound, the mood of «ورقة القواعد». Wind with sand in it, a clock, few notes; happy from dawn until the broken phone, then nothing
import studio,os
studio.E8=60/96/2
HAP=[77,0,81,84, 0,82,81,0, 79,0,77,74, 0,77,79,0, 74,0,77,82, 0,81,79,0, 81,79,77,76, 0,79,77,0]
HB=[(41,48),(38,45),(46,41),(48,41)];HC=[(60,65,69),(62,65,69),(62,65,70),(60,64,67)]
SNK=[74,0,77,76, 0,74,70,0, 69,0,73,76, 0,74,73,0, 70,0,74,79, 0,77,74,0, 73,74,76,73, 0,70,69,0]
NB=[(38,45),(45,40),(43,38),(45,38)];NC=[(57,62,65),(57,61,64),(58,62,67),(57,61,64)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][62][0]+3.0)))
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
# ================= SCORE   the house of «ورقة القواعد» again: D minor, a clock, long low fifths and bells far apart; each hour the low note comes a step nearer. F major at dawn, and a dead stop on the broken phone
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
C=_j.load(open('src/cue.json'));AT=C['AT'];BAN,TCH,TW,SLM,FS0,FS1,MSTOP,BLACK,END_,HNDT,KK,NET,MSG=[C[k] for k in 'BAN TCH TW SLM FS0 FS1 MSTOP BLACK END_ HNDT KK NET MSG'.split()]
big=lambda t,g=.3,s=0:(stab(t,(36+s,42+s,48+s,54+s),g),stab(t+.015,(24+s,31+s,37+s),g*.8))
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
# the hook: a bell with the first word, a drone out of nothing, a held breath when the dust comes over the roofs
lowm(.0,AT['b1']-.05,.11,.12);bell((.05,86),(.55,81),(1.10,82),(1.75,77),(2.36,74));hi_(.9,AT['b1']-.05,.055,(80,81),.6);trm(1.1,AT['b1']-.05,.08,(38,39),.4);stab(AT['a1']-.02,(38,44,50,56),.20)
for i,m in enumerate((38,39,41)):q=C['R'][i];stab(q-.02,(m,m+7,m+12,m+15),.16+.02*i);bell((q+.03,m+43),(q+.16,m+48));st('csus',[m,m+7],q,C['R'][i+1]-.03,.09,.1)
# they go, and the two of them are left
snk(S(2)-.1,S(3)-.05,lead=.45,comp=.65,counter=.4,perco=.4);lull(S(3)-.05,E(3)+.05,.8,pad=.7,flute=.5)
# eleven
hour(AT['e1']+.02,(38,45,53,57),.13);trm(S(4)+.6,AT['g1'],.075,(38,39),1.);hi_(AT['e2'],AT['g1']-.02,.06,(77,78),1.);lowm(S(5)-.1,AT['g1'],.10,.3);stab(AT['f1']-.03,(38,44,50,56),.16)
big(BAN,.46);hi_(BAN+.05,S(7)-.05,.05,(83,84),.05)
# her mother's message: the note under it climbs with every rule, as it did on the paper
lowm(S(7)-.1,S(8)-.1,.075,.4);hi_(A(7,4),MSG-.1,.04,(76,77),.6);bell((MSG+.02,81),(MSG+.14,86));cold(S(8)-.1,S(9)-.15,.8);low(S(8)-.1,S(9)-.1,.07,.4)
for i,m,z in((9,38,S(10)-.1),(10,39,S(11)-.1),(11,41,S(12)-.15)):stab(S(i)-.05,(m,m+7,m+12,m+15),.14);st('csus',[m,m+7],S(i),z,.085,.4);bell((S(i)+.02,m+43));trm(S(i)+1.5,z,.045+.01*(i-9),(m,m+1),.8)
hi_(S(12)-.1,E(13)+.1,.055,(79,80),.4);wah(E(13)-.15,(57,56),.22,.13)
# twelve: the knocks have it to themselves
hour(AT['n1']+.02,(38,45,53,57),.15);trm(S(15)-.1,E(15)+.2,.055,(38,39),.8);[stab(k-.01,(38+i,44+i,50+i),.13+.04*i) for i,k in enumerate(KK)]
hi_(S(16)-.05,S(18)-.1,.06,(81,82),.8);lowm(S(16)-.1,S(18)-.1,.07,.4);bell((A(17,0)-.02,88),(A(17,1)-.02,87),(A(17,3)-.02,83))
trm(S(18)-.1,S(19)-.06,.10,(39,40),.4);hi_(S(18),S(19)-.06,.065,(76,77),.9);stab(S(19)-.05,(38,44,50,56),.24);cold(S(20)-.1,E(20)+.2,1.,2);lowm(S(20)-.1,S(21)-.1,.09,.4)
hi_(E(21)+.2,HNDT-.03,.05,(83,84),1.1);big(HNDT,.34);trm(HNDT+.1,S(23)-.05,.07,(38,39),.2);lowm(S(23)-.05,AT['u1']-.1,.10,.1);big(S(23)-.04,.30,-1)
# half past twelve: the roof
hour(AT['u1']+.02,(39,46,54,58),.17);trm(S(25)-.1,S(26)-.05,.06,(39,40),.5);hi_(A(25,2),S(26)-.05,.05,(75,76),.6);stab(S(26)-.05,(39,45,51,57),.20)
lowm(S(27)-.1,S(28)-.1,.085,.3);trm(S(27),A(28,2)-.05,.06,(40,41),1.);sad(S(28)-.05,E(28)+.1,.7);stab(A(28,2)-.03,(38,44,50,56),.24);hi_(A(28,2),S(29),.055,(78,79),.2);hp((S(29)+.05,57),(S(29)+.3,53),(S(29)+.55,50))
trm(S(30)-.1,S(31)-.05,.07,(40,41),.8);hi_(A(30,3),S(31)-.05,.05,(77,78),.8);stab(S(31)-.05,(39,45,51,57),.20);lowm(S(32)-.1,S(33)-.1,.08,.4);[stab(q-.02,(40+i,46+i,52+i),.12+.04*i) for i,q in enumerate((*C['RP3'],C['X4']))];hi_(S(32),E(33)+.2,.07,(80,81),1.8);trm(S(33)-.1,E(33)+.3,.06,(41,42),.3)
# one: the hand
hour(AT['y1']+.02,(41,48,56,60),.22);cold(S(35)-.1,S(36)-.1,.9);lowm(S(35)-.1,S(37)-.3,.09,.5);hi_(S(36)-.1,S(37)-.25,.065,(79,80),.8);trm(S(36),S(37)-.25,.06,(35,36),.6)
big(AT['y5']+.03,.46,-1);trm(S(37)+.1,S(38)-.05,.08,(35,36),.2);cold(S(38)-.05,E(38)+.3,1.1,0);bell((S(38),88),(A(38,2),87));hi_(S(38),E(38)+.3,.05,(85,86),.3)
hi_(S(39)+.1,TCH-.22,.09,(77,78),1.5);trm(S(39)+.1,TCH-.22,.09,(35,36),1.6);big(TCH,.62);big(TCH+.05,.42,1);hi_(TCH,TCH+.7,.12,(85,86),.05)
lowm(S(40)-.1,S(41)-.1,.06,.3);hi_(S(41),TW-.03,.055,(79,80),.6);big(TW,.34);trm(TW+.1,S(42)-.05,.09,(38,39),.3);hi_(TW+.2,S(42)-.05,.07,(82,83),.7)
stab(S(42)-.04,(38,44,50,56),.18);lowm(S(43)-.1,S(44)-.25,.08,.2);big(AT['zc']+.0,.52);trm(AT['zc']+.1,S(45)-.1,.09,(35,36),.2);hi_(AT['zc'],S(45)-.1,.075,(83,84),.1)
stab(A(45,0)-.02,(41,48,53),.13);stab(A(45,3)-.02,(35,41,47,53),.22);trm(S(45),S(46)-.05,.075,(39,40),.4)
runD(S(46)-.05,SLM-.06,.205,.36);trm(S(46),SLM-.06,.09,(50,51),.5);hi_(A(46,1),SLM-.06,.06,(80,81),.8)
# the steps have the house. then they stop
trm(S(48)-.1,FS1-.05,.05,(38,39),1.2);hi_(A(48,3),FS1-.04,.05,(74,75),2.)
# dawn
arp(M,[53,57,60,65,69,72,77,81,84],AT['aa']+.02,.05,g=.26);st('csus',[41,53,60],AT['aa'],S(51),.10,.5);lull(S(49)-.1,S(51)-.1,1.15,pad=1.3,flute=1.,slow=1.25);bell((A(50,1),84),(A(50,1)+.2,89));low(S(51)-.05,AT['ae']-.05,.06,.3);hp((S(51),65),(A(51,2),62),(A(51,3),57))
hap(AT['ae']-.05,S(53)-.15,lead=.85,comp=1.,counter=.8,perco=.9);arp(M,[53,57,60,65,69,72,77,81],A(52,1)-.05,.05,g=.22);lull(S(53)-.15,AT['ah']-.1,1.35,pad=1.6,flute=1.1,slow=1.1)
# morning. happy, and it goes on being happy after it should have stopped
hap(AT['ah']-.05,S(55)-.05,lead=.7,comp=.95,counter=.75,perco=.85);eid(S(55)-.05,MSTOP+.05,.85,lead=.8)
# nothing plays from here to the end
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
def dust(a,z,g=.12):# sand against a pane: wind with grains in it
    wind(a,z,g);x=T(z-a);y=flt(rng.standard_normal(len(x)),2600,9000)*(.35+.65*np.sin(TA*.37*x+a)**2)*np.minimum(1,x/.3)*np.minimum(1,(x[-1]-x)/.3);f(nz(y),a,g*.22,0,.2)
def pane(t,g=.5,s=0):# small knuckles on glass
    kn(t,g,3+s,.35,.10);clink(t+.006,g*.12,-7+s,.1);f(grain(.05,1200,5200,.010),t,g*.22,.1,.15)
def frame(t,g=.2):[f(fx('p:Ratchet1-Fast*',1+i,None,4200,z=.12,fade=.05),t+i*.07,g*(.6-.12*i),.2,.2) for i in range(3)]
stp=lambda t,g=.12,i=0,p=0:(step(t,g,3,p,i),thud(t,g*.55,4))# a small bare foot
def bub(a,z,g=.03):# the message running in her hand
    for i,t in enumerate(np.arange(a,z,.5)):pass
# 0  the hook
dust(-.1,AT['c1'],.15);msgp(.03,.10);vib(.05,.18,.05);f(whoosh(.7,-2,4200),AT['a1']-.32,.40,.3,.3);f(whoosh(.9,-6,2200),AT['a1']-.05,.34,-.3,.3);f(whoosh(.35,2,5200),AT['a2']-.12,.26,.2,.2);cloth(AT['a3'],.10)
for i in range(3):q=C['R'][i];f(whoosh(.28,1,5200),q-.18,.26,.2*(-1)**i,.2);paper(q-.05,.14,.1,3);stamp(q+.02,.34+.03*i);pop(q+.06,.15,i*2)
# 6  they go
f(fx('Effects/paperdoor_openclose.ogg',-3,None,4200,z=.5,fade=.12),AT['c1']-.05,.24,.1,.2);cdoorT=C['VD']
bolt(A(2,2)-.10,.30);thud(A(2,2)-.08,.30,-3);engine(AT['c2']-.1,AT['d1']+.5,.26,.1,.5,.25);dust(AT['c1'],AT['e1'],.10);cloth(S(3)+.1,.10);laugh(A(3,1)-.02,.03,9,.4)
# 10  eleven
clkin(4,AT['e2']-.1,.26,.15);dust(AT['e1'],AT['g1'],.17);f(whoosh(1.4,-5,2400),S(5)-.35,.46,0,.4);f(whoosh(.9,-2,3800),A(5,1)-.1,.34,.3,.3);clk_(AT['e2'],AT['f1'],.5,.06)
powerdn(C['PWO']-.02,.46);lampoff(C['PWO'],.18);gasp(C['PWO']+.18,.09,6)
# the first bang
rev(BAN-.02,.22,.22);shock(BAN,.52,-4,.4);glassH(BAN,1.25,.1);pane(BAN+.01,.7,-3);frame(BAN+.05,.22);[clink(BAN+.12+i*.06,.05,i*2,.2) for i in range(4)];gasp(BAN+.36,.20,6)
dust(BAN+.3,AT['n1'],.10);matchS(A(7,1)-.1,.18);[zap(NET-.42+i*.17,.05) for i in range(2)];tick(NET,.14,-4);ding(MSG,.20);vib(MSG+.05,.38,.12)
click(AT['h3']+.05,.16,4);msgp(S(8)-.14,.10);flameS(S(7),S(12),.02)
for i in(9,10,11):f(whoosh(.32,1,4800),S(i)-.24,.18,.2,.2);paper(S(i)-.08,.16,.1,3);thud(S(i)+.05,.22,-2);pop(S(i)+.06,.15,2*i-18)
pane(A(9,4)-.02,.16,2);pane(A(9,4)+.18,.14,2);f(whoosh(.5,-3,3000),A(10,5)-.15,.18,0,.4);creak(A(10,6),.07,.3,-2);ice(A(11,6)-.1,A(11,8)+.4,.03);msgp(E(11)+.1,.08)
cloth(S(12)+.02,.12);snor(S(13)+.1,.06,6);tt(S(13),AT['n1']-.05,.5,.07)
# twelve
clkin(14,S(15)-.15,.34,.18);dust(AT['n1'],E(20),.12)
for i,k in enumerate(KK):pane(k,.50+.12*i,i);frame(k+.05,.10+.04*i)
gasp(E(15)+.12,.11,6);hush(S(16)-.1,S(18),.05);f(whoosh(.8,-2,3200),A(17,0)-.3,.16,-.3,.4);pane(E(17)+.10,.16,3);pane(E(17)+.24,.14,3)
hb(S(16),S(19)-.1,.22,.36,84,104);cloth(S(18)-.05,.12);creak(C['HAN'],.14,.2,5);click(C['HAN']+.03,.18,-3);f(fx('p:Ratchet1-Slow*',2,None,4200,z=.4,fade=.1),A(18,2)-.05,.16,.2,.2)
thud(S(19)-.05,.40,-6);cloth(S(19),.14);gasp(S(19)+.12,.12,6);f(whoosh(1.4,-5,2600),S(20)-.1,.32,0,.4);dust(S(20)-.1,E(20)+.2,.16);hush(E(20),AT['u1'],.045)
[thud(t,.30,-9) for t in np.arange(E(21)+.12,HNDT-.2,.72)]
squeak(HNDT-.16,.05);smack(HNDT-.02,.22);thud(HNDT,.55,-5);f(grain(.25,1500,6000,.08),HNDT,.12,0,.2);sub(HNDT,.45,.7);scr(A(22,4),A(22,4)+.5,.05);dust(HNDT+.2,AT['u1'],.09);thud(S(23)-.04,.36,-8)
# half past twelve
clkin(24,S(25)-.1,.36,.19);dust(AT['u1'],AT['y1'],.10);f(whoosh(.6,-4,2600),S(25)-.2,.20,0,.4);creak(A(25,2),.08,.3,-3);cloth(S(25),.08)
hb(S(27),S(30)-.1,.22,.32,84,96);step(C['FOOT'],.26,-3);thud(C['FOOT'],.26,-1);creak(C['FOOT']+.06,.22,.1,-2);thud(A(28,2)-.05,.42,-7);gasp(E(28)+.06,.10,6);step(S(29)+.25,.16,-4);creak(S(29)+.22,.12,-.1,1)
thud(S(31)-.06,.46,-8);[f(whoosh(.5,-4,2400),q-.2,.18,0,.4) for q in(*C['RP3'],C['X4'])];hb(S(31),E(33)+.2,.26,.40,92,112);creak(E(33)-.1,.09,.2,-4)
# one
clkin(34,S(35)-.12,.40,.21);dust(AT['y1'],S(48),.075);walk(S(35)-.1,A(35,2)-.05,.36,.12);flameS(S(35),TCH-.3,.022);breath(A(35,2)+.1,.05,.2,.8);cloth(S(36)-.1,.12);hb(S(36),S(37)-.3,.22,.34,80,96)
rev(AT['y5']+.03,.4,.22);sub(AT['y5']+.03,.50,.6);thud(AT['y5']+.03,.6,-7);ice(AT['y5'],S(39)-.1,.075);f(whoosh(1.4,3,8000),AT['y5']+.2,.20,.1,.4);gasp(E(37)+.10,.18,6);f(whoosh(1.2,2,7000),S(38)+.2,.16,-.1,.4)
hb(E(38)+.05,TCH-.3,.24,.46,84,112);hush(E(38),TCH-.2,.05);stp(A(39,1),.07,0,-.4);stp(A(39,1)+.36,.09,1,-.3);creak(A(39,2)-.05,.08,-.3,3)
rev(TCH-.01,.7,.45);shock(TCH,.80,1,.42);cloth(TCH,.30,-3);thud(TCH+.01,.9,-6);gasp(TCH+1.0,.20,6)
sob(E(40)-.06,.05,8);hb(S(41),S(42)-.1,.30,.46,104,120);sub(TW,.5,.7);thud(TW,.6,-7);cloth(S(42)-.05,.28);f(whoosh(.5,0,5000),S(42)-.12,.30,.4,.2);thud(S(43)-.05,.26,-6);breath(S(43)+.1,.05,-.2,.7)
rev(AT['zc'],.5,.40);shock(AT['zc'],.62,-2,.45);thud(AT['zc']+.01,.8,-8);breath(A(44,1)+.1,.09,.2,.9);ice(S(45)+1.1,E(45)+.4,.05);hb(S(45)-.1,S(46)-.1,.32,.44,112,124);pop(A(45,2)-.02,.10,3);thud(A(45,5)-.03,.36,-7)
# the run, the door
cloth(S(46)-.02,.22);runS(A(46,2)-.10,SLM-.10,.185,.26,-.1);runS(A(46,2)-.02,SLM-.12,.150,.16,.2,3);f(whoosh(.8,0,5000),A(46,3)-.3,.30,.3,.3)
stamp(SLM,.55);thud(SLM,.62,-4);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3600,z=.3,fade=.1),SLM-.12,.34,0,.3);key(SLM+.16,.34);cloth(E(47)+.05,.20,-4)
hush(S(48)-.2,AT['aa'],.05);breath(E(47)+.30,.05,-.2,.6);creak(A(48,1)-.1,.10,.3,-3)
for i,t in enumerate(C['STEPS']):stp(t,.20+.34*min(1,i/9),i,.55-.05*i)
creak(FS1+.02,.16,0,2);thud(FS1,.40,-6);gasp(FS1+.16,.06,6)
# dawn
chirp(AT['aa']+.15,.09,.5);chirp(AT['aa']+.9,.07,-.4);chirp(S(50)-.1,.07,.3);chirp(S(51)+.5,.05,-.3);f(whoosh(1.6,3,7000),AT['aa']-.05,.24,0,.4);powerup(A(50,1)-.05,.32);cloth(S(51)-.05,.14);shim(A(51,2),.05,2)
bolt(S(52)-.05,.26);f(fx('Effects/paperdoor_openclose.ogg',-3,None,4200,z=.6,fade=.2),A(52,1)-.25,.34,.1,.2);[step(A(52,3)+i*.26,.13,-2+2*(i%2),.2*(-1)**i,i) for i in range(4)];runS(S(53)-.75,S(53)-.10,.17,.18,0,2)
cloth(S(53)+.08,.30);thud(S(53)+.1,.18,2);cloth(A(53,1)+.05,.26,3);laugh(A(53,1)+.1,.07,7,.8);smack(E(53)+.35,.16)
[chirp(t,.045,p) for t,p in((S(54)+.1,.5),(S(54)+2.1,-.5),(S(55)+1.3,.4))];click(A(54,1)+.1,.18,4);msgp(A(54,2)-.05,.10);f(whoosh(.35,2,5200),A(54,3)-.12,.22,0,.2);shim(E(54)-.1,.07,3)
[(pop(q,.17,3+2*i),click(q,.12,5)) for i,q in enumerate(C['OKR'])]
# her mother
cloth(S(56)+.1,.08);thud(A(57,1)-.02,.16,-6);f(fx('p:Ratchet1-Slow*',7,900,6000,z=.25,fade=.05),A(58,3)-.12,.14,.1,.15);cloth(A(58,3),.14)
click(MSTOP,.5,-4);thud(MSTOP,.55,-6);[clink(MSTOP+.02+i*.05,.07-.012*i,3+i*3,.2*(-1)**i) for i in range(4)]
hush(MSTOP+.05,BLACK,.035);tt(MSTOP+.35,BLACK-.05,.5,.085);gasp(E(59)+.12,.07,6);hb(S(61)-.1,BLACK-.1,.16,.30,72,84)
# her father's own recording again, and again, further off
def again(t,g,n=2.55,lo=2600):
    a,z=[int(q*SR) for q in _L['L'][31][:2]];x=v0[a:a+int(n*SR)].copy();x=flt(x,240,lo);x*=np.minimum(1,np.arange(len(x))[::-1]/(.12*SR));f(nz(x),t,g,.15,.9)
v0=sf.read('audio/voice.wav')[0];v0=v0 if v0.ndim==1 else v0.mean(1)
again(C['RP3'][0]+.55,.07,.62,1500);again(C['X4']-.05,.20,1.30,2400)
def lines(v):# her father through the roof (both times the very same), and the girl through the pane
    v=v.copy();n=int(1.3*SR);tt_=np.arange(n)/SR;rg=np.random.default_rng(7);ir0=rg.standard_normal(n)
    def rm(i,lo,hi,dry,wet,k,gain,tail,pre):
        a,b=[int(q*SR) for q in _L['L'][i][:2]];b=min(len(v),b+int(.05*SR));x=v[a:b].copy();y=np.zeros(min(len(v)-a,len(x)+int(tail*SR)));y[:len(x)]=x;y=flt(y,lo,hi)
        ir=np.concatenate([np.zeros(int(pre*SR)),ir0*np.exp(-tt_/k)]);ir=flt(ir,lo,hi*.8);ir/=np.sqrt((ir**2).sum());o=dry*y+wet*fftconvolve(y,ir)[:len(y)]
        o*=np.minimum(1,np.arange(len(o))[::-1]/(.2*SR));o*=np.sqrt((x**2).mean())/np.sqrt((o[:len(x)]**2).mean()+1e-9)*gain;v[a:b]=0;v[a:a+len(o)]+=o
    for i in(26,31):rm(i,220,4200,.86,.40,.30,.98,.28,.05)
    rm(17,200,6500,.92,.28,.16,.96,.25,.012)
    return v
PUSH=[(BAN,.55,1.6),(TCH,.32,1.3),(AT['zc'],.16,1.4)]
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=lines(v);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;pt=lambda *k:[float(R(x)) for x in k]
    def dip(x,L):
        e=np.ones(len(q))
        for a,b,fi,lv in L:e=np.minimum(e,np.interp(q,pt(a-fi,a,b,b+.03),[1,lv,lv,1]))
        return x*np.interp(np.arange(len(x))/SR,q,e)[:,None]
    gn=np.ones(len(q))
    for a,b,k in((-.1,AT['c1'],2.2),(AT['ae'],AT['ah'],1.45),(S(56)-.1,MSTOP,1.5),(AT['e1'],C['PWO'],1.4),(TCH,TCH+.8,1.3)):gn=np.maximum(gn,np.interp(q,pt(a-.02,a+.25,b-.01,b+.01),[1,k,k,1]))
    X=X*gn[:,None]
    X=dip(X,[(C['PWO']+.05,BAN-.01,.10,.05),(E(20)+.25,E(21)+.15,.15,.15),(E(33)+.35,AT['y1']-.02,.10,.2),(TCH-.20,TCH-.01,.04,0),(AT['zc']-.16,AT['zc']-.01,.04,0),(SLM+.25,S(48)-.1,.1,.1),(FS1-.02,AT['aa']-.01,.03,0),(MSTOP,END_,.010,0)])
    SIL=[(BLACK,END_,.010,0),(BAN-.12,BAN-.01,.05,.05),(TCH-.16,TCH-.01,.05,.0),(AT['zc']-.12,AT['zc']-.01,.05,0)];Fx=dip(room(F,1.0,.24,.45),SIL+[(S(i)+.04,E(i),.05,k) for i,k in {0:.8,1:.8,4:.8,5:.7,27:.8,37:.7,41:.8,46:.7,48:.85}.items()]);Zx=dip(room(Z,1.0,.34,.9),SIL)
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13,solo=Zx)

_m,_=sf.read('audio/mix.wav');_q=np.arange(len(_m))/SR;_e=np.ones(len(_m))
for _a,_d,_k in PUSH:
    _a=float(R(_a));_e=np.maximum(_e,np.interp(_q,[_a-.004,_a,_a+_d*.45,_a+_d],[1,_k,_k*.8,1]))
_y=_m*_e[:,None];_on=_e[:,None]>1;_m=np.where(_on,.70*np.tanh(_y/.70),_m);sf.write('audio/mix.wav',_m,SR)
