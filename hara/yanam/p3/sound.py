# «أخوي ما ينام», part 3: V1 sound. A machine that is a heart, a lullaby from every toy he has, a face drawn slowly, a morning, a morning with everybody in it, and one second of the truth
import studio,os
studio.E8=60/100/2
HAP=[76,0,79,84, 0,83,84,0, 81,0,79,76, 0,74,76,0, 77,0,81,86, 0,84,83,0, 79,81,83,84, 0,79,72,0]
HB=[(48,43),(45,40),(41,43),(43,48)];HC=[(60,64,67),(60,64,69),(60,65,69),(59,62,67)]
SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]
NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][75][1]+2.93)))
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
# ================= SCORE   the tune of the little song again, under a house where nobody may sleep
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g*2,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g*2,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g*2.4,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
Z0=S(1)-.10;AS1=A(12,4)-.08;LO=A(13,2)+.05;LN=A(13,3)-.02;CL1=A(18,2)-.1;DRM=A(24,1)-.10;OPN=A(35,0)+.08;OFF=[A(35,3)-.05,A(35,3)+.30,A(35,5)-.10,A(35,5)+.25,A(35,6)-.02]
EY0=A(47,3)-.35;NO0=A(47,5)+.55;RS0=S(48)-.15;TE0=S(49)-.15;OFFT=A(63,7)+.10;CARD=E(75)+.88;END_=E(75)+2.93;Q1=E(72)+.10;Q2=Q1+.52;Q3=Q2+.60;HD=A(75,2)+.34;NBP=list(np.arange(S(68)-1,S(70),.92))
SB1=[S(8)+.02,A(8,1)+.02];SB2=[S(33)+.02,A(33,1)+.02];BEEP=SB1+SB2# the same list as in the picture
_G=[(1.4,1.5),(S(8)-.4,99),(S(9)+.6,1.5),(S(13),1.7),(S(24),2.0),(S(28)-.3,2.3),(S(33)-.6,99),(S(34)+.35,1.25),(S(47)-.2,1.9),(S(54)-.1,99),(S(56)+.1,.78),(OFFT+.35,99)]
for (_a,_d),(_b,_) in zip(_G,_G[1:]):
    while _a<_b-.35:
        if abs(_a-OFFT-.35)>.01:BEEP.append(_a)
        _a+=_d
BEEP.sort()
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs, and low strings chopping with it
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
big=lambda t,g=.3,s=0:(stab(t,(38+s,44+s,50+s,56+s),g),stab(t+.015,(26+s,33+s,39+s),g*.8))

low=lambda a,z,g=.08,f=.6:st('csus',[36,43],a,z,g*2,f)# the song is in C minor, so the house is too
trc=lambda a,z,g=.07,ms=(36,37),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
big=lambda t,g=.3,s=0:(stab(t,(36+s,42+s,48+s,54+s),g),stab(t+.015,(24+s,31+s,37+s),g*.8))
# the tune of the song. (note, seconds, chord): the girl's own notes, D F Eb D C . G
TN=[(62,.95,0),(65,.55,None),(63,.32,1),(62,.50,None),(60,.85,2),(None,.42,None),(67,1.55,3)]
CHW=[(46,53,58,62),(39,51,55,58),(41,48,53,57),(39,46,55,58)];CHN=[(43,50,55,58),(36,48,51,55),(44,51,56,60),(43,50,55,59)]
def tune(a,z,g=1.,slow=1.,ch=CHW,box=1,fl=0,hum=0,up=12,pad=0,bass=1,k0=0):
    t=float(R(a));k=0;e=float(R(z));rep=k0
    while t<e-.2:
        for m,d,c in TN:
            d*=slow
            if t>=e-.1:break
            if m:
                q=m-12 if (m==67) else m# the last note falls, as in the song
                if box:play(M,'glock',q+up+12,Real(t),.42,None,.13*g*box,.7,.004);play(M,'harp',q+up,Real(t),.45,None,.26*g*box,.6,.004)
                if fl:play(M,'flute',q+up,Real(t),.5,min(d*.98,e-t),.24*g*fl,.5,.004)
                if hum:x=T(min(d*1.02,e-t));f0=440*2**((q-69)/12)*(1+.010*np.sin(TA*5.2*x)*np.minimum(1,x/.3));p=np.cumsum(f0)/SR*TA;y=(np.sin(p)+.42*np.sin(2*p)+.10*np.sin(3*p))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.09);M.add(y*.30,Real(t),g*hum,.05,.35)
            if c is not None:
                for i,n in enumerate(ch[c][1:]):play(M,'harp',n,Real(t+i*.10*slow),.36,None,.17*g,.5,.004)
                if bass:play(M,'bass',ch[c][0] if ch[c][0]>=36 else 36,Real(t),.42,None,.30*g,.3)
                if pad:held(M,'csus',[ch[c][0]+(12 if ch[c][0]<41 else 0),ch[c][1]],Real(t),Real(min(e,t+1.75*slow)),.4,.11*g*pad,fade=.35);held(M,'vsus',[ch[c][2]+12,ch[c][3]+12],Real(t),Real(min(e,t+1.75*slow)),.4,.055*g*pad,fade=.35)
            t+=d
        t+=.28*slow;rep+=1

# a page with herself on it, and the man is in the house
low(.0,Z0,.12,.2);cold(.10,2.0,1.0);trc(.0,2.0,.08,(36,37),1.2);hi_(.6,Z0,.05,(79,80),1.2);tune(2.0,Z0-.1,.75,.85,CHN,box=1.,bass=0);stab(A(0,7)+.03,(36,43,49),.24)
big(Z0+.02,.52);trc(Z0,S(2)-.1,.12,(37,38),.3);hi_(Z0,S(2)-.1,.07,(81,82),.4)
low(S(2)-.05,S(3)-.2,.08,.1);cold(S(3)-.05,S(4),1.3);low(S(3),S(6)-.1,.085,.5);tune(S(4)-.1,S(6)-.15,.9,1.25,CHN,box=1.,bass=.5,pad=.5)
arp(M,[72,68,63,60],S(6)-.05,.80,g=.26);trc(S(6)-.1,A(6,4)-.1,.10,(36,37),1.8);big(A(6,4)-.06,.44);low(A(6,4),S(8)-.3,.09,.2);hi_(A(6,4),S(8)-.4,.06,(80,81),.3)
# (the sound: nothing plays)
low(S(9),S(10)-.1,.06,.4);hi_(S(9),S(10)-.1,.04,(79,80),.8);tune(S(11)-.1,S(12)-.15,.7,1.3,CHN,box=.9,bass=0);big(AS1+.02,.62,1);st('csus',[36,43],AS1,S(13)-.1,.20,.05)
trc(S(13)-.1,LO,.09,(36,37),.6);big(LN+.01,.72,1);trc(LN,S(16)-.1,.13,(37,38),.2);hi_(LN,S(15),.08,(82,83),.2);low(LN,S(16),.12,.1);big(A(15,1)-.05,.34);big(A(15,2)-.05,.42,1)
runD(S(16)-.12,S(17)-.1,.165,.32,(36,36,39,36,41,39,37,35));low(S(17)-.1,S(18)-.1,.10,.3);trc(S(17)-.1,S(18)-.1,.08,(36,37),.5);cold(S(17),S(18),.9)
# he was never a monster
low(S(18)-.1,CL1,.10,.2);tune(CL1,S(20)-.15,1.05,1.35,CHW,box=.95,fl=.5,pad=.9,bass=.7);tune(S(20)-.12,S(22)-.1,1.15,1.35,CHW,box=.8,fl=.9,pad=1.2,bass=.8);low(S(22)-.1,S(23),.08,.5);cold(S(22),S(23),1.1)
tune(S(23)-.1,S(24)-.2,1.1,1.25,CHN,box=.8,fl=.8,pad=1.2,bass=.8)
# everything at once
rarp(DRM-.95,DRM-.02,g=.55);big(DRM+.01,.8,1);trc(DRM,S(25),.14,(38,39),.1);runD(DRM+.05,S(26)-.1,.15,.30,(36,36,39,36,41,39,37,35));hi_(DRM,S(25),.09,(82,83),.2);big(S(25)-.05,.6,2);trc(S(25),S(26),.12,(37,38),.2);arp(M,[91,87,84,79,75,72],A(25,3)-.1,.14,g=.26)
low(S(26)-.1,S(27)-.1,.13,.2);trc(S(26)-.1,A(26,1)-.03,.13,(36,37),.7);big(A(26,1)-.02,.95,2);stab(A(26,1),(20,27,32,38,44),.5);trc(A(26,1),S(27)-.1,.14,(39,40),.1);hi_(A(26,1),S(27)-.1,.10,(83,84),.2)
runD(S(27)-.1,A(27,5)-.1,.15,.30,(38,38,41,38,43,41,39,37));low(A(27,5)-.1,S(28)-.05,.10,.2);hi_(A(27,5)-.1,S(28)-.05,.07,(79,80),.8)
# (the song: the band only holds one low note under it)
st('csus',[36,43],S(28)-.05,S(29)-.15,.09,.8)
low(S(29)-.05,S(32)-.1,.10,.2);big(A(29,4)-.08,.42);hi_(A(29,4),S(31),.06,(80,81),.4);cold(S(30)-.1,S(31),1.1);tune(S(31)-.1,S(32)-.12,1.1,1.2,CHN,box=.9,fl=.6,pad=.9,bass=.6)
runD(S(32)-.12,S(33)-.2,.14,.34,(36,36,39,36,41,39,37,35));big(S(32)-.1,.55,1);big(A(32,2)-.08,.68,2);trc(S(32)-.1,S(33)-.12,.13,(38,39),.5);hi_(S(32),S(33)-.12,.09,(82,83),.8);arp(M,[84,80,75,72,68,63,60,56,51,48,44,39],A(32,2),.08,g=.26)
# her brother
low(S(34)-.05,S(35),.07,.3);tune(OPN,S(37)-.1,1.1,1.3,CHW,box=1.,fl=.4,pad=.9,bass=.6);tune(S(37)-.08,S(39)-.05,1.1,1.3,CHW,box=.7,fl=.8,pad=1.1,bass=.7);tune(S(39)-.05,S(40)-.05,1.,1.3,CHW,box=.9,fl=.5,pad=.8,bass=.4,k0=1);stab(S(40)+.05,(36,43,48,51),.24);low(S(40)-.05,S(41),.09,.1)
low(S(41)-.1,S(43),.09,.4);cold(S(41)-.05,S(42),1.1);trc(S(42)-.1,S(43)-.1,.10,(36,37),1.2);hi_(S(42),S(43)-.1,.06,(80,81),1.);low(S(43)-.1,S(45)-.1,.10,.3);trc(S(43)-.1,S(44)-.1,.07,(36,37),.8);big(A(44,2)-.05,.34);trc(S(44),S(45)-.15,.12,(37,38),.9)
runD(S(45)-.12,S(46)-.3,.15,.32,(36,36,39,36,41,39,37,35));hi_(S(45)-.1,S(46)-.3,.09,(81,82),1.4);trc(S(45)-.1,S(46)-.3,.11,(37,38),1.4)
# the hands, and then the face: the tune at last with all of the strings under it
WM=[(48,55,64,67),(41,53,60,69),(43,55,59,67),(48,55,60,64)]
st('csus',[48,55],S(46)+.08,EY0+.4,.20,.6);hp((S(46)+.10,48),(S(46)+.22,55),(S(46)+.34,64),(S(46)+.46,67),(S(46)+.58,72))
tune(EY0-.05,RS0-.05,1.05,1.05,CHW,box=.75,fl=.0,pad=1.0,bass=.7);tune(RS0,S(51)-.12,2.1,1.35,CHW,box=.9,fl=1.0,pad=2.1,bass=1.0)
st('vsus',[62,65,70],RS0,S(50)+1.0,.16,1.2);st('vsus',[74],TE0,S(50)+1.0,.10,.9);rarp(EY0-.9,EY0-.05,(58,62,65,70,74,77,82),g=.30)
low(S(51)-.12,S(52)-.05,.09,.2);trc(S(51),S(52)-.1,.06,(36,37),.9);tune(S(52)-.1,S(54)-.05,1.2,1.2,CHW,box=1.1,fl=.8,pad=1.2,bass=.7);st('vsus',[74,79,82],S(54)-.9,S(55)-.35,.15,1.0,.8);rarp(S(54)-1.0,S(54)-.05,(60,64,67,72,76,79,84,88),g=.34)
# morning, and this time everybody is in it: the little song in major, dancing by the end
GCH=[(48,55,60,64),(41,53,57,60),(43,55,59,62),(48,55,60,64)]
GT=[(64,.5,0),(67,.5,None),(72,.75,None),(71,.25,None),(69,.5,1),(72,.5,None),(69,1.0,None),(67,.5,3),(72,.5,None),(76,.75,None),(74,.25,None),(74,1.0,2),(71,1.0,None)]
def glad(a,z,g=1.,bt=.52,box=1,fl=.8,pad=1.,bass=1.,pls=0,k0=0,up=0):# pls: plucked chords and a soft drum that skip along with it
    t=float(R(a));e=float(R(z));k=k0;t0=t
    while t<e-.12:
        m,d,c=GT[k%len(GT)];d*=bt;q=m+up
        if box:play(M,'glock',q+12,Real(t),.42,None,.12*g*box,.7,.004);play(M,'harp',q+12,Real(t),.45,None,.24*g*box,.6,.004)
        if fl:play(M,'flute',q+12,Real(t),.5,min(d*.98,e-t),.23*g*fl,.5,.004)
        if c is not None:
            C=GCH[c];n=2*bt*(1 if c is not None else 1)
            for i,x in enumerate(C[1:]):play(M,'harp',x,Real(t+i*.05),.38,None,.18*g,.5,.004)
            if bass:play(M,'bass',C[0] if C[0]>=36 else C[0]+12,Real(t),.42,None,.30*g*bass,.3)
            if pad:held(M,'csus',[C[0],C[1]],Real(t),Real(min(e,t+2.1*bt)),.4,.11*g*pad,fade=.35);held(M,'vsus',[C[2]+12,C[3]+12],Real(t),Real(min(e,t+2.1*bt)),.45,.075*g*pad,fade=.35)
        t+=d;k+=1
    if pls:
        u=t0;i=0
        while u<e-.05:
            if i%2==0:M.add(perc('BDrumNewhit_v2_rr1*'),Real(u),.17*pls,0,.2)
            else:M.add(perc('Tamb1-Hit*'),Real(u),.10*pls,.3,.3)
            u+=bt/2 if 0 else bt;i+=1
        clap_=0
    return k
JP=A(60,3)-.12
rarp(S(55)-.25,A(55,1)-.03,(60,64,67,72,76,79,84,88),g=.26)
st('vsus',[72,76,79],A(55,1)-.05,S(56)+.3,.13,.5);k=glad(A(55,1)-.03,S(57)-.12,1.0,.60,box=1,fl=.5,pad=1.0,bass=.6)
hp((A(57,1)-.02,72),(A(57,1)+.08,76),(A(57,1)+.16,79),(A(57,1)+.24,84));k=glad(S(57)-.10,S(59)-.12,1.12,.54,fl=.9,pad=1.3,bass=.9,k0=0)
st('vtrem',[79,84],S(59)-.10,S(60)-.06,.14,1.6);arp(M,[60,64,67,72,76,79,84],A(59,1)-.05,.10,g=.20);st('csus',[43,50],S(59)-.1,S(60)-.04,.16,1.2)
arp(M,[67,72,76,79,84,88,91],S(60)-.03,.085,g=.24);rarp(JP-.80,JP+.05,(55,59,62,67,71,74,79,83),g=.34)
# the embrace: everything she has been waiting for
stab(JP+.10,(48,55,60,64,67),.34);k=glad(JP+.10,S(61)-.14,1.45,.52,box=1.0,fl=1.0,pad=2.0,bass=1.1,pls=.7)
st('vsus',[76,79,84],JP+.10,S(63)-.2,.17,.6);k=glad(S(61)-.12,S(63)-.16,1.6,.50,box=1.0,fl=1.1,pad=2.2,bass=1.2,pls=1.0,k0=0)
k=glad(S(63)-.14,OFFT-.05,1.0,.52,box=1.0,fl=.5,pad=.9,bass=.8,k0=0);hp((OFFT+.18,67),(OFFT+.30,71),(OFFT+.42,74),(OFFT+.54,79))
k=glad(S(64)-.05,S(65)-.14,1.05,.52,box=1,fl=.7,pad=1.1,bass=.9,k0=0);k=glad(S(65)-.12,S(67)-.16,1.15,.54,box=1,fl=.9,pad=1.5,bass=.9,k0=0)
st('vsus',[76,79,84],S(67)-.14,S(68)-.10,.19,.5);k=glad(S(67)-.14,S(68)-.10,1.7,.46,box=1.1,fl=1.1,pad=2.3,bass=1.2,pls=1.0,k0=0);arp(M,[72,76,79,84,88,91,96],A(67,3)+.05,.075,g=.24)
# seven nights beside him: the same tune, small and close, a bell for every moon; then a door of light into the dream
tune(S(68)-.06,S(70)-.18,1.0,1.18,CHW,box=.9,fl=.55,pad=1.3,bass=.5);[bell((A(68,2)-.06+i*.125,(72,74,76,79,81,84,88)[i])) for i in range(7)]
rarp(A(69,3)-.75,A(69,3)-.02,(60,64,67,72,76,79,84,88),g=.26);arp(M,[72,76,79,84,88,91],A(69,3)+.02,.07,g=.18);st('vsus',[76,79],S(69)-.1,S(70)-.1,.10,.6)
# home, at night. it gets thinner until only the box is left, and the box stops
tune(S(70)-.14,S(72)-.10,.95,1.28,CHW,box=1.,fl=.35,pad=1.0,bass=.4,k0=1);tune(S(72)-.08,Q1-.05,.55,1.5,CHN,box=1.,bass=0);hi_(A(72,1),Q1+.02,.030,(79,80),.5)
# (nothing plays. nothing at all)
hp((S(73)-.06,48),(S(73)+.04,55),(S(73)+.14,60),(S(73)+.24,64),(S(73)+.34,67),(S(73)+.44,72));st('csus',[48,55],S(73)-.06,S(74)+.1,.16,.4);st('vsus',[64,72],S(73),S(74)+.1,.13,.5)
k=glad(S(74)-.12,S(75)-.10,1.1,.56,box=1,fl=.5,pad=1.2,bass=.7);arp(M,[60,64,67,72,76,79,84],S(75)-.45,.065,g=.20)
k=glad(S(75)-.06,CARD-.04,1.6,.50,box=1.0,fl=1.1,pad=2.2,bass=1.2,pls=.9,k0=0);st('vsus',[76,79,84],S(75)-.06,CARD,.17,.5);arp(M,[72,76,79,84,88,91,96],HD+.06,.06,g=.24)
# the last chord, and let it ring
stab(CARD,(48,55,60,64,67,72),.50);arp(M,[60,64,67,72,76,79,84,88],CARD+.02,.05,g=.26);st('csus',[36,48,55],CARD-.02,END_,.20,.05);st('vsus',[64,72,76,79],CARD-.02,END_,.18,.05);bell((CARD+.55,84),(CARD+.80,88),(CARD+1.05,91))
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

# ================= the radio
Z=Bus(D)# what the story turns on: the song where nobody else is singing. at the level it is written here
def rad(x,k=1.):# a small loudspeaker behind cloth
    y=flt(flt(x,330,None,3),None,3300,3);y=np.tanh(y/np.abs(y).max()*2.6)/1.0;y=y+.35*flt(y,900,2000);return y*(np.sqrt((x**2).mean())/np.sqrt((y**2).mean()))*k
def sng(t,i,a=0,z=None,g=.2,lo=None,pan=0,rv=.5,fi=.02,fo=.1,shape=None,rd=1):
    x=sf.read('voice/%02d.wav'%i)[0];x=x[int(a*SR):int(z*SR) if z else None].copy();r=np.sqrt((x[np.abs(x)>.01]**2).mean());x*=.14/r
    if rd:x=rad(x)
    if lo:x=flt(x,None,lo,3)
    q=np.arange(len(x))/SR;x*=np.minimum(1,q/fi)*np.minimum(1,(q[-1]-q)/fo)
    if shape:x*=np.interp(q,*shape)
    Z.add(x,R(t),g,pan,rv)
def crk(a,z,g=.05,p=0):# dust on the line
    x=T(z-a);n=len(x);y=flt(rng.standard_normal(n),700,4200)*(.55+.45*np.sin(TA*.6*x+a))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.03)+.5*np.sin(TA*100*x)*np.minimum(1,x/.1)*np.minimum(1,(x[-1]-x)/.03);f(nz(y),a,g,p,.1);t=a
    while t<z:f(grain(.012,1200,7000,.0015),t,g*(1+3*rng.random()**2),p+rng.random()*.4-.2,.1);t+=.03+.22*rng.random()
def stat(a,z,g=.2):# between two stations
    x=T(z-a);n=len(x);y=flt(rng.standard_normal(n),500,5200)*(.35+.65*np.abs(np.sin(TA*2.7*x)*np.sin(TA*5.1*x+1)))*np.minimum(1,x/.02)*np.minimum(1,(x[-1]-x)/.05);f(nz(y),a,g,0,.1)
    w=900+700*np.sin(TA*.8*x+.6)+260*np.sin(TA*2.3*x);f(np.sin(np.cumsum(w)/SR*TA)*np.minimum(1,x/.1)*np.minimum(1,(x[-1]-x)/.1)*(.5+.5*np.sin(TA*1.3*x)),a,g*.16,.1,.2);[f(grain(.03,900,6000,.004),a+rng.random()*(z-a),g*1.1,0,.1) for _ in range(int(14*(z-a)))]
def box(a,z,g=.1,lo=None):# a music box inside that loudspeaker
    t=a
    while t<z:
        for m,d,_ in TN:
            if m and t<z:x=T(1.3);q=440*2**(((m-12 if m==67 else m)+12-69)/12);y=(np.sin(TA*q*x)+.4*np.sin(TA*q*2.98*x)*np.exp(-x*7))*np.exp(-x*3.4)*np.minimum(1,x/.002);y=rad(y);Z.add(nz(flt(y,None,lo) if lo else y),R(t),g*np.interp(t,[a,z],[.45,1]),0,.3)
            t+=d*.9
bare=lambda t,g=.12,p=0:(thud(t,g*1.2,-3),f(grain(.05,300,1500,.012),t,g*.5,p,.2))
# ================= this film
BP=Bus(D)
def beep(t,g,lo=1500,rv=1.0,p=.25):# (a machine, somewhere. nobody in the film ever says what it is)
    x=T(.16);y=(np.sin(TA*988*x)+.25*np.sin(TA*1976*x))*np.minimum(1,x/.006)*np.minimum(1,(.16-x)/.03);BP.add(flt(y,300,lo,2),R(t),g,p,rv)
def sea(a,z,g=.2,p0=-.3,p1=.3,sw=.9,hi=2600):# waves: low body, and foam that comes and goes
    x=T(z-a);n=len(x);e=np.minimum(1,x/.25)*np.minimum(1,(x[-1]-x)/.25);q=.5+.5*np.sin(TA*x/sw/2.2-1.2)
    for s,p in((0,p0),(1.3,p1)):q=.5+.5*np.sin(TA*x/sw/2.2-1.2+s);y=flt(rng.standard_normal(n),45,420)*(.6+.4*q)*1.9+flt(rng.standard_normal(n),500,hi)*(.15+.85*q**1.6);f(nz(y*e),a,g,p,.25)
def splash(t,g=.4,p=0,d=.7):
    x=T(d);y=flt(rng.standard_normal(len(x)),350,6500)*np.minimum(1,x/.008)*np.exp(-x*5.5);f(nz(y),t,g,p,.3);pour(t+.12,t+.12+d*.8,g*.30,p);thud(t,g*.4,-6)
def drop(t,g=.12,s=0,p=0):x=T(.14);f(nz(np.sin(TA*np.cumsum((760+1500*x/.14)*2**(s/12))/SR)*np.exp(-x*26)),t,g,p,.8)
def under(a,z,g=.2):# under water: everything is far
    x=T(z-a);n=len(x);f(nz(flt(rng.standard_normal(n),40,240)*(.7+.3*np.sin(TA*.8*x))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.1)),a,g,0,.3);t=a+.05
    while t<z-.1:drop(t,g*(.15+.3*rng.random()),-10+6*rng.random(),rng.random()-.5);t+=.05+.12*rng.random()
def moan(t,d,g=.25,lo=52,hi=78):# something very big, in the water
    x=T(d);u=x/d;f0=lo+(hi-lo)*np.sin(np.pi*u)**1.4;ph=np.cumsum(f0*(1+.01*np.sin(TA*4.5*x)))/SR*TA;y=sum(np.sin(h*ph)/h**1.15 for h in range(1,9))*np.sin(np.pi*u)**.7;f(nz(flt(y,35,900)),t,g,-.2,.7)
def turn(t,g=.22,s=0,p=-.3):# a small neck of wood and cloth
    creak(t,g*.7,p,6+s);f(fx('p:Ratchet1-Slow*',4+s,700,5200,z=.12,fade=.04),t+.02,g*.55,p,.2);click(t+.17,g*.7,-1+s,p)
def scream(t,g=.3,d=.9):# a child, very short
    x=T(d);u=x/d;f0=np.interp(u,[0,.1,.6,1],[620,940,900,600])*(1+.02*np.sin(TA*8*x));ph=np.cumsum(f0)/SR*TA;y=np.zeros(len(x))
    for h in range(1,12):
        q=h*f0;A_=1/(1+((q-1050)/260)**2)+.7/(1+((q-1900)/330)**2)+.3/(1+((q-3300)/400)**2)+.03;y+=np.where(q<10500,A_,0)*np.sin(h*ph+h*h*.3)/h**.3
    y=nz(y)+.12*flt(rng.standard_normal(len(x)),1500,6500);f(nz(y*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.25)),t,g,0,.5)
def keysS(t,n=6,g=.12,p=.2):[f(fx('k:glass_001.wav',12+(i*5)%9,2200,None,z=.18,fade=.1),t+i*.055+.01*np.sin(i*7),g*(.6+.4*np.sin(i*2.3)**2),p,.12) for i in range(n)]
def lock(t,g=.6):scr(t-.13,t,g*.22);click(t,g,-7);thud(t+.005,g*.6,2);f(fx('Items/Toys/card_tube_bonk.ogg',-7,None,2600),t,g*.4,0,.3);click(t+.05,g*.4,-1)
def nothing(t,d=.5,g=.5):thud(t,g,-10);f(whoosh(.5,-8,900),t-.05,g*.35,0,.3)
def blinkOpen(t,g=.2):f(whoosh(.25,3,5200),t-.1,g,0,.3)
# the machine: behind a wall at first; then it is her brother's own heart; at the end it stands beside his bed
def bg(t):
    n=lambda L:any(abs(t-x)<.01 for x in L)
    if n(SB1):return .27,3000,.8
    if n(SB2):return .30,2600,1.0
    if t<S(8):return .06,1500,1.1
    if t<S(12)-.1:return .15,2000,1.
    if t<S(13)-.1:return .20,5000,.4
    if t<S(33):return .075,1600,1.1
    if t<S(47):return .15,2100,1.
    if t<S(55):return .10,1900,1.1
    if t<OFFT+.1:return .040,6000,.2# beside his bed, in the sun
    return .030,2600,.6
for _t in BEEP:beep(_t,*bg(_t))
# 0  the street, the window, the pages
wind(-.1,Z0,.12);f(whoosh(1.3,-2,3400),.0,.34,0,.3);f(whoosh(.8,1,4600),.95,.26,0,.2);thud(.0,.5,-8);[scr(.05+i*.09,.05+i*.09+.06,.05) for i in range(8)]
[paper(q+.02,.24,.1*(-1)**i,i-1) for i,q in enumerate((2.10,A(0,4),A(0,4)+.22,A(0,5),A(0,6)-.04,A(0,7)+.03))];shim(A(0,7)+.05,.05,3);thud(S(0)+4.42,.35,-7)
click(Z0+.02,.34,-6);door(Z0+.05,Z0+.95,.20,.1);[tread(A(1,5)-.05+i*.44,.36+.06*i) for i in range(3)];hb(S(1),S(2)-.1,.26,.42,84,104)
cloth(S(2)-.05,.18);gasp(A(2,1)-.12,.20,6);breath(E(2)+.0,.09,0,.6);nothing(S(3)-.12,.5,.5);hush(S(3)-.1,S(4)-.1,.06);[pop(A(3,2)-.1+i*(A(3,6)+.3-A(3,2))/7,.09,9-i*2,.5-i*.14) for i in range(7)]
rub=lambda a,z,g,d=.115:[scr(t,t+d*.72,g*(.8+.2*np.sin(i*2.1))) for i,t in enumerate(np.arange(a,z,d))]
paper(S(4)-.1,.18,0,-1);rub(A(4,1)-.10,S(5)-.22,.17,.14);cloth(S(5)-.02,.12);f(whoosh(.9,-3,3000),A(5,4)-.15,.18,0,.4)
[paper(q-.10,.26,.15*(-1)**i,i) for i,q in enumerate((S(6),A(6,1),A(6,2),A(6,3)))];meow(S(6)+.10,.05,3,.4,.3);sea(A(6,1)-.05,A(6,2),.10);thud(A(6,4)-.08,.42,-8);gasp(A(6,4)+.2,.10,6);breath(S(7)+.05,.05,0,.5)
# 8  the sound
hush(S(8)-.4,S(13)-.3,.05);gasp(S(8)+.35,.08,6);cloth(A(8,1)-.1,.08);cloth(A(9,3),.10);cloth(S(10)-.05,.18,-3);heartS(S(10)+.05,S(12)-.25,.40);nothing(AS1-.02,.5,.55);breath(S(12)-.05,.05,0,1.0);breath(AS1+.25,.09,0,.7)
# 13  the light
buzz(S(13)-.1,LO,.03);lampoff(LO,.5);thud(LO+.02,.35,-9);hush(LO,LN,.05);breath(LO+.12,.10,-.1,.5);click(LN-.01,.6,-3);powerup(LN,.24);thud(LN,.9,-9);gasp(LN+.10,.18,6);hb(LN+.2,S(16)-.1,.32,.48,88,112)
[tread(q-.06,g,p) for q,g,p in((A(15,1),.27,.1),(A(15,2),.32,0),(A(15,2)+.55,.34,0),(A(15,2)+.98,.36,0))];creak(A(15,2)+.3,.12,.1,-5)
cloth(A(16,1)-.1,.30);runS(S(16)-.1,A(16,1),.14,.2,.3,-1);sob(A(16,2)-.1,.09,7);hb(S(16),S(17)-.1,.34,.34,120,118)
cloth(S(17)-.05,.24);cloth(S(17)+.35,.18,-4);night(S(17)-.1,S(18)-.1,.07,.09);breath(E(17),.07,.1,.5)
under(S(18)-.12,CL1+.35,.42);[drop(CL1+.1+i*.13,.12,2+i*2,.3*(-1)**i) for i in range(5)];f(whoosh(.7,-5,1800),CL1-.05,.24,0,.4)
# 19  his voice; no fear in it now
clk_(S(19),S(20)-.1,.5,.08);cloth(A(19,3)-.05,.10,-4);breath(S(20)-.05,.06,0,.7);sob(E(20)-.05,.09,6)
hush(S(21)-.2,S(22)-.1,.05);paper(S(22)-.1,.14,0,-2);breath(A(22,5),.07,0,.8);sob(S(23)-.05,.11,6);sob(A(23,2)-.25,.11,5);thud(A(23,3)-.08,.5,-7);cloth(A(23,3),.10,-5)
# 24  everything at once
nothing(S(24)-.10,.4,.5);f(whoosh(.5,-2,4200),DRM-.42,.30,0,.3);thud(DRM,.75,-8);kn(DRM,.32,-6,.4);[paper(DRM+.02+i*.10,.15,.6*np.sin(i*2.3),-2+i%5) for i in range(17)];wind(DRM,S(25),.12)
f(whoosh(.6,-6,2600),S(25)-.35,.34,0,.4);sea(S(25)-.15,A(25,3)-.05,.42);splash(S(25)-.05,.55,-.1,1.1);splash(A(25,2),.40,.3,.8);thud(S(25)-.05,.9,-9)
sea(A(25,3)-.1,S(27)+.2,.15);wind(A(25,3)-.1,S(27),.14);ice(A(25,3)-.05,S(26),.08);gasp(A(25,3)+.05,.12,6)
moan(S(26)-.15,2.3,.26,44,72);splash(A(26,1)-.05,.36,0,1.0);thud(A(26,1),.75,-10);[drop(A(26,1)+.3+i*.12,.12,-3+i%5,.4*(-1)**i) for i in range(8)];hb(A(26,1),S(27)-.1,.42,.48,120,128)
# 27  small feet, small hands
[[step(A(27,2)-.55+i*.13+k*.11,.13,6+i%3,.4*(-1)**i,k) for k in range(4)] for i in range(5)];[(cloth(A(27,2)-.20+i*.13,.22,2),pop(A(27,2)-.18+i*.13,.09,4+i)) for i in range(5)];turn(A(27,5)-.15,.12,2);turn(A(27,5)+.15,.10,5,.3);[creak(A(27,7)-.2+i*.2,.07,.3*(-1)**i,8) for i in range(3)]
# 28  one voice, and all of them in it
import pyworld as pw
_x=sf.read('voice/28.wav')[0].astype('float64');_f,_q=pw.harvest(_x,SR,70,600);_sp=pw.cheaptrick(_x,_f,_q,SR);_ap=pw.d4c(_x,_f,_q,SR)
def choir(k,dl,pan,g,fm=1.):
    sp=_sp
    if fm!=1.:n=sp.shape[1];ix=np.clip(np.arange(n)/fm,0,n-1);i0=ix.astype(int);i1=np.minimum(i0+1,n-1);w=ix-i0;sp=np.ascontiguousarray(sp[:,i0]*(1-w)+sp[:,i1]*w)
    y=pw.synthesize(_f*2**(k/12),sp,_ap,SR);y*=.14/np.sqrt((y[np.abs(y)>.01]**2).mean());n=int(.15*SR);y[-n:]*=np.linspace(1,0,n);Z.add(y,Real(float(R(S(28)))+dl),g,pan,.6)
for q in((.10,.030,-.6,.30,1.12),(-.12,.045,.6,.30,1.16),(12.05,.022,-.3,.13,1.30),(12.-.06,.050,.35,.13,1.24),(-12,.035,.1,.16,.92)):choir(*q)
tt(S(28)+.2,S(29)-.3,.5,.03)
# 29  the doll
nothing(S(29)-.10,.4,.4);turn(S(29)-.02,.13,1);rub(A(29,4)-.08,S(30)-.2,.20,.12);breath(S(30)-.05,.07,0,.7);creak(S(30)+.35,.08,0,9);cloth(S(30)+.1,.14,-2);sob(S(31)+.55,.10,6)
# 32  the house
rub(S(32)-.08,A(32,2)-.10,.26,.09);rub(A(32,2)-.10,S(33)-.15,.30,.08);[thud(q,.6,-7) for q in(S(32)-.1,A(32,2)-.1)];f(whoosh(1.0,-3,3600),A(32,2)-.05,.36,0,.4);[thud(S(32)+.2+i*.3,.26,-7-i%3) for i in range(7)]
nothing(S(33)-.10,.5,.6);hush(S(33)-.1,S(41),.04);[powerdn(q+.2,.05) for q in SB2];heartS(S(34),S(35)-.2,.34);breath(S(34)+.5,.07,0,.7)
cloth(OPN,.24,-2);creak(OPN+.05,.06,0,8);[(pop(q+.02,.13,4+i*2,.3*(-1)**i),shim(q+.12,.05,2+i*2),f(whoosh(.4,5,8000),q+.18,.12,.3*(-1)**i,.4)) for i,q in enumerate(OFF)]
cloth(S(36)-.02,.16,-3);cloth(S(36)+.30,.12);sob(S(36)-.15,.08,5);sob(E(37)+.02,.08,5);sob(S(38)-.12,.11,8);sob(E(38)+.02,.10,7);breath(S(39)-.15,.05,0,.4);rub(S(40)-.02,S(41)-.25,.10,.15)
# 41  he walks, and it is a long way
[step(S(41)-.05+i*.30,.24,-1+i%2,.1*(-1)**i,i) for i in range(2)];[step(A(41,k)-.04,.36,-2,.05,k) for k in(1,2)];step(A(41,2)+.42,.26,-2,0,1)
rub(S(42),S(43)-.25,.13,.13);[thud(S(42)+.15+i*.42,.32,-8-i) for i in range(4)];f(whoosh(1.3,-7,1500),S(42)+.3,.20,.3,.6);wind(S(42),S(47)-.4,.09)
cloth(A(43,1)-.08,.14,-5);creak(A(43,2)-.05,.06,-.1,-4);step(S(44)-.02,.32,-3);gasp(A(44,2)-.06,.15,7);hb(S(44),S(46)-.15,.36,.50,104,128)
f(whoosh(.35,2,5000),S(45)-.18,.26,0,.4);rub(A(45,3)-.05,S(46)-.25,.12,.12)
# 46  two hands
smack(S(46)+.08,.12);thud(S(46)+.08,.45,-7);cloth(S(46)+.02,.20,-4);tt(S(46)+.35,S(47)+.8,.5,.09)
# 47  a pencil, slowly
pc=lambda a,z,g,d=.21:[scr(q,q+d*.62,g*(.7+.3*np.sin(i*2.6))) for i,q in enumerate(np.arange(a,z,d))]
pc(EY0,EY0+1.35,.060);pc(NO0,NO0+.55,.050,.24);pc(RS0,RS0+1.2,.052,.17);[shim(q,.045,k) for q,k in((EY0+1.2,0),(NO0+.5,3),(RS0+1.1,5),(TE0+.2,8))];drop(TE0+.45,.10,2,-.1);drop(TE0+1.05,.08,4,.1);breath(EY0-.1,.05,0,1.2);sob(S(50)-.25,.07,-2)
cloth(S(50)-.02,.16,-4);cloth(A(51,1)-.05,.14);step(A(51,3)-.05,.22,-1);rub(S(52)-.1,S(53)-.25,.09,.15);sob(S(52)-.05,.07,5);rub(S(53)+.75,S(54)-.2,.11,.12)
f(whoosh(1.6,3,8000),S(54)-1.0,.26,0,.6);shim(S(54)-.05,.10,5);[f(fx('k:glass_001.wav',9+i*2,None,9000),S(54)+.2+i*.17,.05,.4*(-1)**i,.6) for i in range(6)]
# 55  she opens her eyes: a real morning
f(whoosh(.9,4,8000),S(55)-.20,.12,0,.6);breath(A(55,1)-.05,.08,0,.8);chirp(S(56)-.05,.08,.4);chirp(S(56)+.85,.06,-.4);chirp(S(58)+1.2,.035,.5);f(whoosh(.7,2,6000),S(56)-.12,.10,-.3,.5)
gasp(A(57,1)-.12,.15,6);cloth(A(57,1),.14,2);pop(A(57,1)-.05,.08,7);sob(S(58)-.1,.08,4);sob(E(58)-.1,.07,-2);[pop(A(58,1)+.05+i*.42,.10,9) for i in range(2)];cloth(A(58,4)-.05,.24,-3);cloth(A(58,6),.16,-4)
# 59  he sees her, and jumps
gasp(A(59,1)-.08,.20,7);cloth(A(59,2)-.05,.14,3);f(whoosh(.35,2,6000),A(59,3)-.22,.20,0,.3)
creak(S(60)-.10,.12,-.1,5);boing(S(60)-.02,.16,6,.4);cloth(S(60),.30);f(whoosh(.85,3,6500),S(60)+.02,.32,-.1,.3);JP=A(60,3)-.12;step(JP-.10,.30,2,.1,0);step(JP-.02,.26,3,.1,1)
smack(JP+.10,.10);thud(JP+.10,.55,-4);cloth(JP+.08,.40,-4);cloth(JP+.45,.18,-6);shim(JP+.12,.09,2);[f(fx('k:glass_001.wav',9+i*2,None,9000),JP+.16+i*.07,.05,.3*(-1)**i,.5) for i in range(5)]
runS(S(61)-.10,A(61,2)-.05,.19,.13,-.3,-3);runS(S(61)-.02,A(61,2),.21,.13,.4,-5);cloth(A(61,2)-.05,.36,-5);cloth(A(61,2)+.35,.22,-7);thud(A(61,2),.32,-8);shim(A(61,2)+.05,.08,3)
[sob(q,.10,k) for q,k in((S(62)-.18,4),(A(62,1)+.15,6),(A(62,1)+.45,2))];[sob(A(62,2)+.05+i*.15,.07,7+i%2) for i in range(4)]
# 63  one, two, three: the wires come off
for i in range(3):q=A(63,2)-.12+i*(A(63,5)+.1-A(63,2))/3;pop(q+.04,.30,3+i*3,.1);scr(q-.04,q+.04,.08);cloth(q+.10,.06,5)
click(OFFT-.02,.75,-2);f(np.sin(np.cumsum(1500*np.exp(-T(.34)*9)+60)/SR*TA)*np.exp(-T(.34)*7),OFFT,.12,.1,.2);powerdn(OFFT,.20);thud(OFFT,.22,-4)
cloth(S(64)+.15,.10,-2);[cloth(A(64,1)+i*.22,.06,4) for i in range(3)];chirp(S(65)+.2,.04,-.3);chirp(S(66)+.5,.04,.4);[sob(A(66,1)+.1+i*.16,.05,8) for i in range(3)]
[shim(S(67)-.05+i*.62,.07,1+i) for i in range(3)];[sob(A(67,2)+.05+i*.15,.05,7+i%3) for i in range(4)];chirp(A(67,1),.05,-.4)
# 68  seven nights
cloth(S(68)+.2,.10,-3);sob(A(68,1)+.25,.05,5);[pop(A(68,2)-.06+i*.125,.10,6+i) for i in range(7)];hush(A(68,2)-.1,S(70)-.1,.03);[beep(t,.030,2600,.6) for t in NBP if A(68,2)-.1<t<A(69,4)]
cloth(A(68,4)-.05,.12,-5);breath(A(68,5),.035,-.2,1.2);breath(S(69)+.25,.05,-.2,1.1);f(whoosh(.8,2,6000),A(69,3)-.55,.16,0,.4);shim(A(69,3)-.05,.09,2);pop(A(69,3)-.08,.14,4);walk(A(69,4)-.25,S(70)-.3,.16,.05,6)
# 70  the night outside, and his bed
wind(S(70)-.15,A(70,1),.10);crick(S(70)-.1,A(70,1)+.3,.016);cloth(A(70,1)+.05,.12,-4);cloth(A(71,3)+.1,.16,-5);breath(A(71,4)+.2,.03,.2,.8)
# 72  he shuts his eyes. a clock, the air, one small creak from the door; and that is all
cloth(S(72)-.05,.10,-5);hush(S(72),S(73)-.05,.05);[tock(t,.17,.15*(-1)**i) for i,t in enumerate(np.arange(A(72,1)+.10,S(73)-.15,.44))];creak(Q1+.10,.10,.3,-4);hb(A(72,1)+.1,S(73)-.35,.10,.26,62,84);wind(Q2-.03,Q3+.02,.12);buzz(Q2,Q3,.03);breath(Q3+.02,.07,0,.55)
# 73  nothing
sob(S(73)-.30+.25,.06,2);breath(S(73)+.55,.08,0,1.0);chirp(E(73)+.02,.03,-.4)
# 74  his notebook: the page, the rubber, the red crayon
paper(S(74)-.16,.26);f(whoosh(.35,2,6000),S(74)-.20,.14,0,.2);[scr(A(74,2)-.06+i*.095,A(74,2)-.06+i*.095+.085,.075) for i in range(int((S(75)-A(74,2))/.095))]
[scr(A(75,1)-.04+i*.085,A(75,1)-.04+i*.085+.07,.10) for i in range(int((HD-A(75,1))/.085))];pop(HD+.04,.16,3);[scr(HD+.08+i*.09,HD+.08+i*.09+.07,.07) for i in range(5)];pop(HD+.30,.26,9);shim(HD+.30,.11,3);chirp(HD+.35,.04,.4)
shim(CARD,.10,2);f(whoosh(.5,2,7000),CARD-.28,.20,0,.3);pop(CARD+.12,.22,2)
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
    DR=[(2.0-.01,2.0,.01,1),(S(8)-.35,S(9)-.1,.08,0),(S(10)-.05,E(10)+.3,.2,.5),(LO,LN-.03,.02,0),(DRM-.05,DRM-.02,.01,1),(S(33)-.10,S(34)-.1,.03,0),(S(46)-.28,S(46)+.02,.05,0),(Q1-.02,S(73)-.10,.30,0),(END_-.06,END_,.55,0)]
    X=dip(X,DR);LF=np.interp(q,pt(S(55)-.05,S(55)+.4,JP-.1,JP+.1,S(63)-.2,S(63)+.2,S(67)-.3,S(67)-.1,S(68)-.20,S(68)+.10,S(73)-.1,S(73),S(74)-.2,S(75),E(75),E(75)+.3),[1,1.45,1.45,2.0,2.0,1.45,1.45,2.0,2.0,1.35,1.35,1.5,1.5,1.9,1.9,2.2]);X=X*np.interp(np.arange(len(X))/SR,q,LF)[:,None];Fx=dip(room(F,1.0,.24,.45),[(S(33)-.02,S(34)-.2,.05,.45),(END_-.06,END_,.55,0)]);Zx=room(Z,1.0,.34,.9);Bx=room(BP,1.0,.34,.9);Bx=dip(Bx,[(END_-.02,END_,.03,0)]);n2=min(len(Zx),len(Bx));Zx=Zx[:n2]+Bx[:n2]
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13,solo=Zx)
