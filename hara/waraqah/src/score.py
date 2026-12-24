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
