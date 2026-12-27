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
