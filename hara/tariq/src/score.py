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
