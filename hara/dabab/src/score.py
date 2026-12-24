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
