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
# ================= SCORE   the house of «ورقة القواعد» again: D minor, a clock, long low fifths and bells far apart. F major when he came at ten and again in the morning, and a dead stop when he calls
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
C=_j.load(open('src/cue.json'));AT=C['AT'];KNB,FL2,BKE,LMP,LON,STQ,FRZ,ST4,KNK,RNG,VC,BLACK,END_=[C[k] for k in 'KNB FL2 BKE LMP LON STP FRZ ST4 KNK RNG VC BLACK END_'.split()]
big=lambda t,g=.3,s=0:(stab(t,(36+s,42+s,48+s,54+s),g),stab(t+.015,(24+s,31+s,37+s),g*.8))
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
# the hook: out of the thunder a drone, a bell on every turn of the flight, and two stabs: his face, and his face again
lowm(.25,AT['c1']-.05,.11,.25);bell((.62,86),(1.10,81),(1.72,82),(2.22,77));hi_(1.2,AT['c1']-.05,.05,(80,81),.8);trm(1.6,AT['c1']-.05,.075,(38,39),.6);stab(S(1)-.03,(38,44,50,56),.18);stab(A(1,2)-.03,(39,45,51,57),.24);hi_(A(1,2),AT['c1']-.05,.055,(83,84),.1)
# eleven
hour(AT['c1']+.02,(38,45,53,57),.14);lowm(S(2),AT['e1'],.09,.3);trm(S(3)-.05,AT['e1'],.07,(38,39),.8);stab(A(3,2)-.03,(38,44,50,56),.15)
trm(AT['e1'],KNB-.03,.09,(39,40),.5);hi_(AT['e1'],KNB-.03,.07,(77,78),.8);big(KNB,.48);hi_(KNB+.05,AT['g1']-.05,.055,(83,84),.05)
# at ten he had come home
arp(M,[53,57,60,65,69,72,77],AT['g1'],.045,g=.22);hap(AT['g1']-.02,E(7)+.15,lead=.8,comp=1.,counter=.7,perco=.85)
# and now there are two
stab(S(8)-.05,(36,42,48,54),.20);lowm(S(8)-.05,S(10)-.1,.09,.2);hi_(S(9)-.1,S(10)-.1,.05,(76,77),1.);cold(S(9),S(10)-.1,.8);trm(A(9,2),S(10)-.05,.06,(38,39),.8)
for i,(w,m) in enumerate(((0,38),(2,39),(4,41))):q=A(10,w);stab(q-.03,(m,m+7,m+12,m+15),.15+.02*i);bell((q+.03,m+43));st('csus',[m,m+7],q,(A(10,w+2) if w<4 else S(11))-.05,.085,.2)
trm(S(11)-.1,S(12)-.08,.095,(41,42),1.6);hi_(A(11,2),S(12)-.08,.065,(79,80),1.);big(S(12)-.05,.24);hi_(S(12),E(12)+.3,.06,(84,85),.05)
# she calls him
trm(S(13)-.1,S(14)-.1,.07,(38,39),.4);lowm(S(13)-.1,S(15)-.5,.075,.4);cold(S(14)+.2,S(15)-.5,.75);hi_(S(14)+1.,S(15)-.45,.045,(77,78),1.6)
bell((A(15,0)+1.2,81));lowm(S(16)-.1,A(16,2)-.05,.075,.4);stab(A(16,2)-.10,(38,44,50,56),.25);hi_(A(16,2),S(17)-.1,.05,(80,81),.1)
# her question
lowm(S(17)-.1,S(18)-.1,.08,.4);bell((A(17,1),81),(A(17,4),82));trm(A(17,4),S(18)-.05,.055,(39,40),1.);hi_(S(18)-.05,S(19)-.05,.055,(78,79),.9);trm(S(18),S(19)-.05,.07,(39,40),1.2)
stab(S(19)-.04,(38,45,50,57),.16);sad(S(19),E(19)+.2,.75,flute=0);hi_(A(19,3),E(19)+.35,.05,(81,82),.8)
# the bolt
hi_(S(20)-.05,FL2-.03,.06,(76,77),.9);trm(S(20),FL2-.03,.08,(38,39),.9);big(BKE,.62);big(BKE+.05,.40,1);hi_(BKE,LMP,.095,(85,86),.05);trm(BKE+.2,LMP,.08,(35,36),.3)
trm(LMP,LON,.055,(36,37),.3);stab(LON-.02,(38,44,50,56),.15);lowm(LON,S(23)-.1,.075,.2);hi_(S(23)-.15,STQ[0]-.03,.065,(81,82),.5)
stab(STQ[0]+.12,(36,42,48,54),.30);trm(STQ[0]+.2,S(26)-.1,.075,(37,38),.3);stab(STQ[1]+.12,(37,43,49,55),.28);hi_(STQ[1]+.15,S(26)-.1,.05,(82,83),.1)
# he lets go
lowm(S(26)-.1,S(27)-.05,.08,.3);hi_(A(26,2),S(27)-.05,.06,(78,79),.6);runD(S(27)-.1,S(28)-.15,.235,.24)
lull(S(28)-.1,FRZ-.55,1.2,pad=1.3,flute=.9,slow=1.15);arp(M,[53,57,60,65,69,72,77],A(29,4)-.05,.05,g=.20)
# the smile that stays
stab(FRZ-.03,(38,44,50,56),.26);hi_(FRZ,S(32)-.1,.075,(83,84),.08);trm(FRZ+.2,S(32)-.1,.06,(35,36),1.)
for i,q in enumerate(ST4):stab(q+.10,(41-i,47-i,53-i),.09);bell((q+.14,82-i))
lowm(S(32)-.1,S(34)-.1,.085,.4);hi_(S(33)-.1,S(34)-.1,.05,(80,81),.8)
cold(S(34)-.1,S(36)-.15,1.05);lowm(S(34)-.1,S(36)-.15,.10,.4);hi_(S(35)-.1,S(36)-.15,.055,(84,85),1.)
# the window
trm(S(36)-.1,S(38)-.1,.085,(38,39),.4);stab(S(37)-.04,(38,44,50,56),.20);hi_(S(37),S(38)-.1,.06,(81,82),.1)
cold(S(38)-.1,S(40)-.1,1.05,8);lowm(S(38)-.1,S(40)-.1,.095,.4);hi_(S(39)-.1,S(40)-.12,.045,(79,80),1.4)
stab(S(41)-.05,(39,46,51,58),.17);lowm(S(41)-.05,AT['ba']-.1,.085,.3);hi_(S(41),C['NBC'],.055,(82,83),.7);stab(C['NBC']+.40,(36,42,48,54),.20)
# to bed. the lullaby, with a wrong note under it
lull(S(42)-.15,E(43)+.2,1.,pad=.8,flute=.4,slow=1.4);hi_(S(43),S(44)-.15,.030,(78,79),1.2)
# three
hour(AT['bc']+.02,(38,45,53,57),.20);trm(AT['bd'],S(45)-.05,.07,(38,39),.3);hi_(AT['bd'],S(45)-.1,.055,(76,77),.6);stab(S(45)-.06,(38,44,50,56),.24)
lowm(S(45)-.05,S(48)-.1,.095,.3);cold(S(45),S(48)-.1,.95,2);trm(S(47)-.1,S(48)-.1,.06,(39,40),1.4);stab(A(47,2)-.03,(39,45,51,57),.17)
hi_(S(48)-.1,S(49)-.05,.065,(80,81),1.2);trm(S(48),S(49)-.05,.075,(38,39),1.2);stab(S(49)-.04,(38,45,50,57),.14);lowm(S(49),S(50)-.2,.09,.3);hi_(E(49),S(50)-.18,.055,(83,84),.2)
# the morning, as if nothing
arp(M,[53,57,60,65,69,72,77,81,84],AT['ca']+.02,.045,g=.28);hap(AT['ca'],S(52)-.05,lead=.9,comp=1.05,counter=.8,perco=.9);eid(S(52)-.05,VC+.05,.9,lead=.85)
# nothing plays from here to the last second
big(C['SHK'],.40);big(C['SLAMF'],.60,1);big(C['SLAMF']+.04,.36,2)
