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
trm(S(26)-.1,S(28)-.1,.075);hi_(S(27)-.1,S(28)-.1,.05,(78,79),.6);big(S(28)-.10,.32);low(S(29)-.15,S(31)-.1,.08);sad(S(29),S(30)-.1,.6,flute=.7,slow=1.2);lull(A(30,2)-.1,S(31)-.2,.5,k=0,slow=1.5);trm(S(30),S(31)-.05,.06,(36,37),.8);hi_(A(30,3),S(31)-.05,.07,(79,80),.7)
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
eid(S(53)-.15,S(55)-.05,.85,lead=.8);eid(S(55),S(58)-.02,.70,lead=.45);[play(M,'glock',m,R(t),.5,None,.17,.8,.002) for t,m in zip(CNT,MAJOR)]
arp(M,[60,64,67,72,76,79,84,88],S(57)+.02,.05,g=.28);st('vsus',[64,67,72],S(57)-.1,S(58)-.02,.08,.3)
# «بس…»: nothing plays from here to the end
