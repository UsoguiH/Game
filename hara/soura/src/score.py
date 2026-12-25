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
