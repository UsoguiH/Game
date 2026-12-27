# ================= CUES
def tin(t,g=.34,bad=0,p=.05):# the lift at a floor: one clean note. on the thirteenth it is flat, and there are two of them
    for q,d,a in(((1318.5,0,1),) if not bad else ((622.3,0,1),(659.3,.012,.8))):
        x=T(1.5);y=sum(b*np.sin(TA*q*h*x)*np.exp(-x*e) for h,b,e in((1,1,3.4),(2.0,.30,6),(3.01,.16,10),(5.4,.08,22)))*np.minimum(1,x/.002);f(nz(y),t+d,g*a,p,.45)
def lift(a,z,g=.10,u0=1.,u1=1.):# the machine that carries it: a low hum and a rope that ticks
    x=T(z-a);u=x/x[-1];ph=np.cumsum(58*(u0+(u1-u0)*u))/SR*TA;y=(sum(np.sin(h*ph+h)/h for h in(1,2,3,4,6))+.25*flt(rng.standard_normal(len(x)),80,500))*np.minimum(1,x/.12)*np.minimum(1,(x[-1]-x)/.12);f(nz(y),a,g,0,.2)
    for i,t in enumerate(np.arange(a+.2,z-.1,.31)):f(grain(.03,500,2600,.006),t,g*.35,.25*(-1)**i,.4)
def ldoor(a,z,g=.30,op=1,old=0):# two steel leaves on a rail
    x=T(z-a);y=flt(rng.standard_normal(len(x)),180,2300 if old else 1500)*np.abs(np.sin(np.pi*x/x[-1]))**.5*(.7+.3*np.sin(TA*(23 if old else 31)*x));f(nz(y),a,g*.55,0,.35)
    if old:door(a+.05,z,g*.45,0)
    if op:click(a,g*.7,-6)
    else:thud(z,g*1.5,-3);click(z,g,-7)
def lamps(a,z,g=.05):# bad light: it buzzes in pieces
    t=a
    while t<z:
        d=.06+.22*rng.random();buzz(t,min(z,t+d),g*(.6+.6*rng.random()));click(t,g*1.2,4);t+=d+.05+.30*rng.random()
def feetb(t,g=.14,p=0):f(fx('Effects/Footsteps/snowstep2.ogg',-2,120,1800,z=.14,fade=.06),t,g,p,.35);thud(t,g*.7,-2)
# 0  over the roofs, up twelve floors, and one more
wind(-.1,3.6,.26);f(whoosh(1.4,-3,3600),-.05,.40,0,.3);f(whoosh(.8,2,5200),.75,.34,0,.3);f(whoosh(2.1,-1,2600),1.15,.22,0,.3)
[(click(t-.01,.20,1),tin(t,.045+.004*i)) for i,t in enumerate(FL)];nothing(3.42,.5,.8);buzz(3.5,3.95,.06);thud(3.42,.7,-9)
# 1  she is alone in it
s4=A(1,3)-.05;lift(s4,A(1,6),.10);[lampoff(A(1,5)+.12,.30)];lamps(A(1,5)+.2,A(1,6)+.1,.05);hush(A(1,6),S(2)-.15,.05);L13=A(1,9)-.05;click(L13,.5,-3);powerup(L13,.30);buzz(L13,A(1,11)-.1,.06);tin(L13+.02,.16,1)
cloth(A(1,11)-.36,.14);gasp(A(1,11)-.10,.32,5);cloth(A(1,11)-.05,.30);buzz(A(1,11),S(2)-.2,.045);hb(A(1,11)+.1,S(2)-.15,.34,.42,96,110)
# 2  yesterday
walk(S(2)-.1,S(3)-.2,.30,.13,-3,-.2);walk(S(2)-.02,S(3)-.2,.33,.10,2,.2);smack(S(2)+.7,.08);cloth(S(2)+.8,.12);tt(S(3)-.12,A(3,3)-.1,.5,.16);bong(S(3)-.05,.16,-2)
smack(A(3,4)-.05,.20);gasp(A(3,4),.16,2);f(whoosh(.35,1,5000),A(3,3)-.2,.22,0,.2);nothing(A(3,5)+.02,.3,.25);wind(A(3,5),S(5)-.2,.13);crick(A(3,5)+.1,S(5)-.2,.022)
runS(S(4)-.1,S(5)-.2,.21,.20,.2);jin(S(4)+.5,.05);jin(S(4)+1.2,.05)
# 5  back to it
ldoor(S(5)-.2,S(5)+.45,.30);tin(S(5)-.22,.18);walk(S(5)+.25,S(6)-.2,.34,.18,-2);H=A(6,1)+.02;click(H,.55,-2);pop(H+.01,.12,3);ldoor(S(6)-.15,H-.1,.20,0);lift(H+.1,S(7)+.4,.12,.7,1.)
[(click(t,.24+.02*i,-1-i%5),f(grain(.05,1500,7000,.010),t,.09,.4*(-1)**i,.3)) for i,t in enumerate(OFFT)];lampoff(OFFT[-1],.55);powerdn(OFFT[-1],.45);hush(OFFT[-1],S(11),.05);thud(OFFT[-1]+.02,.6,-8)
L=A(8,3)-.02;[click(L-.25+i*.09,.12,3) for i in range(3)];click(L,.6,-3);powerup(L,.30);buzz(L,S(11)-.2,.05);tin(L+.02,.18,1);thud(S(9)-.03,.6,-9);gasp(S(10)-.15,.17,6);cloth(S(10)-.05,.18);hb(S(9),S(11)-.1,.30,.42,84,104);breath(S(10)+.35,.07,0,.4)
# 11  it goes by itself
thud(S(11)-.10,.8,-7);bolt(S(11)-.10,.30);creak(S(11)-.02,.16,0,-4);lift(S(11)-.05,D13,.24,.75,1.25);wind(S(11),S(12),.12);[creak(S(11)+.5+i*.62,.10,.3*(-1)**i,-3+i) for i in range(3)]
[(tin(t,.36),thud(t,.22,-5)) for t in DGT];hb(S(12)-.05,D13-.1,.20,.38,100,132);[lamps(t+.05,t+.35,.03) for t in DGT]
thud(D13,1.0,-8);creak(D13-.10,.30,0,-6);bolt(D13+.02,.35);tin(D13+.06,.42,1);powerdn(D13+.1,.30);hush(D13+.2,S(14),.07)
# 14  the thirteenth
oa,oz=A(14,0)+.05,A(14,2)+.25;ldoor(oa,oz,.34,1,1);wind(oa+.2,S(17),.15);hush(oz,S(20),.06);lamps(S(15)-.1,S(16),.045);breath(S(14)+1.1,.07,0,.7)
f(whoosh(.35,3,6000),A(15,3)-.10,.24,0,.3);shim(A(15,3)-.02,.07,2);f(whoosh(.35,-3,3000),A(15,3)+.36,.24,0,.3);nothing(A(15,3)+.42,.3,.35)
[step(S(16)-.08+i*.58,.20,-4,.1*(-1)**i,i) for i in range(3)];[scr(S(16)+.1+i*.58,S(16)+.25+i*.58,.04) for i in range(3)]
fo=A(16,6)-.03;lamps(S(16)+.9,fo,.05);[lampoff(fo+i*.11,.32) for i in range(4)];g=A(16,7)-.02;[(click(g+i*.10,.24,2),) for i in range(4)];powerup(g,.14);lamps(g+.1,S(18),.05);gasp(fo+.12,.16,6)
door(S(17)+.1,S(18)-.2,.20,-.1);[step(S(18)-.05+i*.55,.14,-5,0,i) for i in range(2)];thud(A(18,2)-.02,.45,-9);creak(A(18,2)+.1,.10,.1,-2)
ldoor(A(19,1)-.1,SHUT,.46,0,1);thud(SHUT,.9,-6);gasp(SHUT+.08,.22,6);hb(SHUT+.2,S(20),.36,.40,110,116)
# 20  the old flat
creak(S(20)-.15,.16,-.1,-2);[step(S(20)-.05+i*.5,.15,-5,0,i) for i in range(3)];hush(S(20)-.1,S(28)-.1,.06);wind(S(21)-.1,S(23),.08);creak(S(22)+.2,.10,-.3,-5);tock(A(22,2)-.02,.28);[tock(A(22,2)+.62*(i+1),.16-.03*i) for i in range(1)];f(fx('k:glass_001.wav',5,None,7000),A(22,2)+.02,.08,.1,.5)
f(whoosh(.5,-3,2600),S(23)-.2,.16,0,.3);[f(whoosh(.3,0,4200),t-.05,.16,.2,.3) for t in(A(24,1)+.32,A(24,3)+.18)];[spn(t+.15,.04) for t in(A(24,1)+.32,A(24,3)+.18)];creak(S(25)-.05,.08,.2,-6)
breath(RFL-.10,.12,.3,.9);nothing(RFL+.05,.4,.45);hb(A(25,3),S(26)-.1,.26,.44,84,112)
hb(S(26)-.1,S(28)-.15,.40,.54,112,140);breath(A(26,1)+.2,.14,.6,.6);feetb(S(27)-.25,.22,.4);feetb(S(27)+.55,.22,.35);creak(S(27)+.6,.12,.3,-1);drop(S(27)+1.2,.06,-4,.4)
f(whoosh(.35,1,6000),S(28)-.18,.44,0,.2);gasp(S(28)-.16,.20,6);cloth(S(28)-.14,.18);thud(S(28)-.14,.60,-7)
hush(S(29)-.1,S(31)-.1,.05);breath(S(29)+.4,.07,.2,1.0);cloth(A(29,2)-.05,.12,-2);sob(A(29,5)-.1,.06,7);cloth(S(30)-.05,.16);creak(A(30,1),.09,.1,2);breath(A(30,1)+.4,.09,.1,.6);nothing(A(30,4)-.05,.4,.45);hb(A(30,2),S(31)-.15,.30,.46,90,124)
# 31  she runs, and the lamps go out after her
runS(S(31)-.12,A(31,2)-.10,.165,.34);[lampoff(S(31)+.05+i*.24,.34) for i in range(4)];[(click(t,.60,-1-i%2),thud(t,.34,0),pop(t,.10,2)) for i,t in enumerate(JB)];[gasp(t,.12,6) for t in(S(31)+.35,A(31,4)+.6)];lampoff(JB[3]-.10,.40);hb(A(31,2),OPN,.26,.42,136,168)
ldoor(OPN,OPN+.42,.44);tin(OPN-.02,.34,1);runS(OPN+.32,S(33)-.1,.16,.30);f(whoosh(.6,2,6000),OPN,.26,0,.4)
Q=A(33,2)+.02;[(click(t,.50,-2),pop(t,.09,3)) for t in(Q,Q+.24,Q+.44)];step(S(33)-.02,.24,-2);gasp(S(33)+.45,.12,5)
a=A(34,0)+.15;ldoor(a,HND-.03,.26,0);hb(S(34)-.1,HND-.12,.24,.46,120,160);[lampoff(t,.34) for t in(A(34,0)+.46,A(34,1)+.21,A(34,1)+.53)];breath(A(34,1),.10,0,.4)
# 34  the hand
thud(HND,1.3,-7);thud(HND+.01,1.0,-2);kn(HND,.6,-3,.4);smack(HND+.01,.20);f(whoosh(.3,3,7000),HND-.06,.36,0,.2);gasp(HND+.18,.4,6);bolt(HND+.03,.35);ldoor(HND+.35,S(35)-.05,.11)
hb(HND+.5,CLS-.1,.24,.40,150,176);[(creak(S(35)-.05+i*.26,.18,.1,-3+i),cloth(S(35)+i*.26,.20,-5)) for i in range(2)];gasp(S(35)-.1,.18,3);smack(REL,.12);cloth(REL,.24)
ldoor(REL+.05,CLS,.36,0);thud(CLS,1.0,-6);sob(A(35,1)+.05,.07,8);breath(CLS+.18,.13,0,.5)
lift(S(36)-.1,D12-.05,.20,1.2,.8);tin(D12,.40);powerup(D12,.14);thud(D12+.02,.25,-5);ldoor(D12+.42,D12+.9,.30);runS(D12+.8,A(37,2)-.12,.175,.26)
# 37  the aunt
[sob(S(37)+.2+i*.45,.09,6) for i in range(2)];[cloth(A(37,2)+i*.22,.12,1) for i in range(4)];tt(S(38)-.1,S(40)-.2,.5,.07);gasp(S(38)-.05,.12,1);nothing(A(38,2)-.05,.4,.40);breath(S(39)-.35,.08,0,.3)
paper(S(40)-.30,.16,0,-1);chirp(S(41)+.05,.07,.4);runS(S(41)-.02,S(42)-.2,.20,.13,.1,2);[sob(S(41)+.2+i*.15,.05,9+i%2) for i in range(6)];f(whoosh(.5,2,6000),S(41)-.25,.20,0,.3)
f(whoosh(.5,-3,3000),S(42)-.3,.22,0,.3);[step(S(42)-.05+i*.42,.17,1,0,i) for i in range(2)];ldoor(A(42,2)-.15,HCL,.36,0);thud(HCL,.5,-5);lift(HCL+.1,H13,.12,.8,1.2);tin(H13,.34,1);hush(H13,S(43)-.1,.05);powerdn(E(42)+.05,.22)
[scr(S(43)-.05+i*.30,S(43)+.10+i*.30,.07) for i in range(int((SCW-S(43))/.30))];click(SCW,.45,1);[clink(SCW+.42+i*.13,.11-.03*i,-6+i) for i in range(3)]
sob(S(44)-.05,.12,1);sob(A(44,1)+.1,.11,2);drop(S(44)+.5,.08,-2,.1);hush(S(45)-.1,S(46)-.5,.055);wind(S(45)-.1,S(46)-.5,.08);sob(A(45,4),.08,8);breath(S(45)+.8,.06,.1,1.);drop(A(45,5)+.2,.07,0)
# 46  the morning
M0=S(46)-.50;f(whoosh(1.0,3,8000),M0-.1,.24,0,.5);shim(M0,.12,3);[chirp(M0+q,.09,p) for q,p in((.15,.4),(.8,-.4),(2.2,.5))];cloth(A(46,3),.16,-2);[pop(A(46,3)+.1+i*.14,.08,3+i*2) for i in range(3)];[rustle(A(46,2),A(46,4)+.3,.16,.05)]
sob(S(47)-.05,.08,1);sob(A(47,3)+.2,.08,1);chirp(S(47)+1.,.05,.5);click(A(47,4)+.32,.12,3);breath(E(47)-.2,.06,0,.5)
tin(MOP-.04,.36);ldoor(MOP,MOP+.6,.32);f(whoosh(1.0,4,8000),MOP+.05,.20,0,.5);shim(MOP+.15,.10,2);f(whoosh(.5,1,5000),S(49)-.2,.20,0,.3)
[shim(A(49,2)+i*.55,.10-.02*i,1+i) for i in range(3)];[f(fx('k:glass_001.wav',9+i*2,None,9000),A(49,2)+.05+i*.08,.05,.3*(-1)**i,.5) for i in range(5)]
cloth(S(50)-.05,.20,-3);gasp(S(50)+.15,.10,2);[sob(A(50,2)+.02+i*.16,.10,4+i%2) for i in range(4)];sob(A(50,3)+.3,.09,1);shim(S(51)-.05,.06,3);[sob(A(51,2)+i*.15,.09,5+i%2) for i in range(4)]
smack(S(52),.08);cloth(S(52)-.05,.40,-5);cloth(S(52)+.35,.22,-7);thud(S(52)-.02,.30,-6);chirp(S(52)+.4,.05,.4)
# 53  all of them
lift(S(53)-.1,S(58)-.05,.045,1.,.95);[pop(A(53,k)-.02,.10,9-k) for k in(3,4,5,6)];[cloth(A(53,k),.10,2) for k in(3,4,5,6)];[sob(A(53,6)+.2+i*.15,.05,7+i%2) for i in range(3)];pop(A(54,2),.12,8)
[(click(t-.03,.13,1),tin(t,.030 if i in(0,1,2,11) else .06)) for i,t in enumerate(CNT)];shim(CNT[-1]+.05,.10,2);shim(S(57)-.05,.10,3);[sob(S(57)+.1+i*.15,.07,6+i%3) for i in range(6)]
# 58  «بس…»
nothing(S(58)-.02,.4,.8);hush(S(58),BLACK,.045);breath(S(58)+.62,.07,0,.4);hb(S(59)-.1,S(61)-.1,.20,.44,60,84);creak(S(59)+.55,.06,.1,-6)
thud(A(60,1)-.10,.5,-9);buzz(A(60,1)+.3,S(61)-.1,.018)
V=S(61)-.04;click(V-.03,.8,-3);powerup(V+.02,.18);thud(V-.03,.7,-10);tin(V-.02,.20,1);buzz(V+.42,BLACK-.01,.09)
