# ================= CUES
def clap_(t,k=1.,far=0,d=3.4):# the bolt right over the roof: the sky tearing, the blow, and a long roll that walks away
    n=int(1.1*SR);x=np.arange(n)/SR;y=flt(rng.standard_normal(n),240,9000)*np.exp(-x*7.5)
    for q,a in((0,1.),(.035,.8),(.085,1.),(.15,.6),(.23,.7),(.34,.35)):i=int(q*SR);m=int(.10*SR);y[i:i+m]+=a*2.0*flt(rng.standard_normal(m),500,8000)*np.exp(-np.arange(m)/SR*46)
    f(nz(y),t,.95*k,.1,.35);sub(t+.01,1.35*k,1.3,120,30);thud(t,1.4*k,-8)
    n=int(d*SR);x=np.arange(n)/SR;z=flt(rng.standard_normal(n),34,230);e=sum(a*np.exp(-((x-c)/w)**2) for c,w,a in((.10,.16,1.),(.48,.22,.75),(1.0,.30,.60),(1.7,.42,.36),(2.5,.5,.2)));f(nz(z*e*np.minimum(1,(x[-1]-x)/.4)),t+.02,1.05*k,-.1,.45)
def rn(a,z,g):rain(a-.15,z+.15,g)
def drip(a,z,g=.05,r=5.):# single drops on a pane or a sill
    t=a
    while t<z:tick(t,g*(.4+.8*rng.random()),int(rng.integers(-3,7)));t+=.06+rng.random()*2/r
stp=lambda t,g=.2,i=0,p=0:(step(t,g,-3,p,i),thud(t,g*.6,-3))
wst=lambda t,g=.14,p=0,i=0:(step(t,g,-2,p,i),f(grain(.09,900,5200,.022),t+.01,g*.7,p,.25))# a shoe in water
def hall_(a,z,g=.022):# an airport: a wide murmur, wheels, a chime a long way off
    x=T(z-a);y=flt(rng.standard_normal(len(x)),180,1500)*(.7+.3*np.sin(TA*.6*x))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.1);f(nz(y),a,g,0,.7);bell_=[f(nz(np.sin(TA*q*T(.7))*np.exp(-T(.7)*5)),a+.35+i*.32,g*.55,.2,.8) for i,q in enumerate((784,659,523))]
NT=AT['ca']
# ---- the rain, all night
rn(0,1.9,.24);rn(1.9,3.3,.15);rn(3.3,AT['c1'],.055);rn(AT['c1'],AT['e1'],.095);rn(AT['e1'],AT['g1'],.065);rn(AT['g1'],AT['i1'],.05);rn(AT['i1'],AT['t1'],.055);rn(AT['t1'],AT['x1'],.075);rn(AT['x1'],AT['z1'],.05);rn(AT['z1'],AT['ab'],.085);rn(AT['ab'],AT['ac'],.19);rn(AT['ac'],AT['ae'],.10);rn(AT['ae'],AT['ag'],.115);rn(AT['ag'],AT['ah'],.17);rn(AT['ah'],AT['ba'],.115);rn(AT['ba'],NT-.2,.060)
for a,z,g in((AT['ac'],AT['ag'],.07),(AT['ah'],AT['bc'],.05),(AT['bd'],NT-.2,.05),(AT['i1'],AT['m1'],.03),(AT['p1'],AT['q1'],.05)):drip(a,z,g)
# ---- 0  the thunder, and down
clap_(.0,1.0);f(whoosh(4.4,-3,3800),.30,.46,.1,.3);f(whoosh(2.6,0,5200),.75,.24,-.15,.3);wst(1.52,.12,.1);creak(1.74,.16,-.2,-2);bolt(1.66,.22);[stp(2.1+i*.30,.15,i,.05) for i in range(4)];pass_=0
f(whoosh(.5,1,5200),A(1,2)-.38,.30,.4,.2);thud(A(1,2)-.02,.42,-7);pop(A(1,2),.10,2)
# ---- eleven, the door
bong(AT['c1']+.04,.32,-2);tt(AT['c1']+.35,AT['e1'],.5,.13);f(whoosh(.4,-1,4600),C['D3']-.10,.26,-.3,.2);bolt(C['D3']-.05,.26);creak(C['D3'],.18,-.2,-2);[wst(A(3,2)-.05+i*.27,.16,-.1,i) for i in range(3)]
f(whoosh(.35,2,5200),A(4,1)-.12,.18,.3,.2);hb(AT['e1'],KNB-.1,.24,.36,100,116)
rev(KNB-.01,.45,.32);shock(KNB,.46,-3,.34);thud(KNB,.5,-7);gasp(KNB+.38,.14,6);tt(KNB+.5,AT['g1']-.05,.5,.09)
# ---- ten
f(whoosh(.5,2,6500),AT['g1']-.22,.34,0,.3);runS(AT['g1']+.1,AT['h1']-.05,.17,.20,.1,1);laugh(A(6,2),.05,7,.7);cloth(S(7)+.02,.30);thud(S(7)+.05,.18,2);laugh(A(7,3)-.02,.10,6,1.);laugh(A(7,3)+.1,.06,1,.9)
# ---- two of them
thud(AT['i1'],.40,-8);tt(AT['i1']+.2,S(10)-.1,.5,.13);f(whoosh(.35,0,4400),AT['j1']-.15,.22,0,.2);thud(AT['j1'],.30,-8);creak(A(9,2),.08,.2,-3)
f(whoosh(.3,1,4800),A(10,2)-.28,.24,.2,.2);thud(A(10,2)-.02,.26,-3);cloth(A(10,0),.12);f(whoosh(.35,2,5200),A(10,4)-.28,.26,-.2,.2);thud(A(10,4)-.02,.34,-6)
tt(S(11)-.1,S(12)-.2,.5,.10);cloth(S(11)+.2,.16);cloth(S(11)+.23,.14);hb(S(11),S(12)-.1,.20,.34,88,104)
thud(S(12)-.04,.6,-6);sub(S(12)-.04,.4,.45);f(whoosh(.4,-3,3000),S(12)-.05,.24,0,.3);pop(S(12)-.01,.12,-3)
cloth(S(13)+.02,.32);thud(S(13)+.2,.18,0);gasp(S(13)+.35,.08,7);hb(A(13,3)-.1,S(14)-.1,.24,.30,108,112)
# ---- she calls
f(whoosh(.35,2,5200),AT['o1']-.12,.20,0,.2);click(AT['o1']+.18,.16,4);msgp(AT['o1']+.25,.10)
def tone(t,g=.10):x=T(1.0);f(nz(np.sin(TA*425*x)*np.minimum(1,x/.01)*np.minimum(1,(1.0-x)/.01)),t,g,.1,.12)
tone(A(14,2)+.05,.075);tone(S(15)-.48,.05);tone(AT['q1']+.02,.09) if A(16,2)-AT['q1']>1.2 else None
tt(AT['p1']+.1,AT['q1']-.05,.5,.17);hush(AT['p1'],AT['q1'],.03)
click(A(16,2)-.10,.30,-4);thud(A(16,2)-.10,.55,-7);[f(nz(np.sin(TA*q*T(.17))*np.minimum(1,T(.17)/.004)*np.minimum(1,(.17-T(.17)[:])/.01)),A(16,2)+.62+i*.2,.07,.1,.15) for i,q in enumerate((480,400,320))]
tt(S(17)-.1,S(18)-.1,.5,.08);cloth(S(17),.10);hb(S(18)-.1,S(19)-.1,.18,.28,84,92);tt(S(18),S(20)-.1,.5,.09);cloth(A(19,3)-.05,.14)
# ---- the bolt: second and last
hush(S(20)-.05,FL2,.03);click(FL2-.03,.12,2);clap_(FL2,.92,d=3.0);powerdn(FL2+.10,.34)
rev(BKE-.01,.40,.42);shock(BKE,.72,0,.42);thud(BKE+.01,.8,-7);gasp(BKE+.55,.20,6);hb(BKE+.8,LMP,.34,.38,120,124)
[zap(LMP+.1+q,.10) for q in(0,.22,.39,.80,1.05,1.42)];buzz(LMP,LON,.06);powerup(LON-.03,.36);tt(LON+.5,S(23),.5,.08)
hb(S(23)-.1,S(26)-.1,.28,.36,104,112);cloth(S(23)-.05,.12)
for q in STQ:thud(q+.14,.66,-6);step(q+.14,.34,-6);creak(q+.18,.10,.1,-3)
# ---- he lets go, he runs, he smells the thobe
cloth(S(26)+.1,.12);cloth(A(26,2),.24);f(whoosh(.3,3,6000),A(26,2)+.1,.16,.1,.2);runS(S(27)-.1,S(28)-.2,.165,.26,0,1);cloth(S(28)-.05,.36);thud(S(28),.22,1)
[f(fx('Effects/quick_exhale.ogg',9,1500,9000),A(28,1)+q,.10,0,.1) for q in(.0,.20)];laugh(E(29)+.02,.06,9,.5);shim(A(29,4),.05,2)
# ---- the smile
rev(FRZ-.01,.35,.24);thud(FRZ,.50,-8);ice(FRZ,S(32)-.1,.07);hb(FRZ+.1,S(32)-.1,.24,.34,76,84)
creak(ST4[0]-.55,.20,-.2,-2);[(stp(q+.24,.24,i,.1),creak(q+.26,.05,.1,2)) for i,q in enumerate(ST4)]
[wst(t,.20*(1-.6*i/12),0,i) for i,t in enumerate(np.arange(S(34),S(36)-.3,.56))];f(whoosh(1.6,-5,2200),S(35)-.1,.22,0,.5)
# ---- the window
runS(S(36)-.1,S(37)-.35,.16,.26,-.2,1);clink(S(37)-.12,.05,-5);gasp(S(37)+.02,.14,6)
[wst(t,.12,.1,i) for i,t in enumerate(np.arange(S(38),S(39)+.7,.56))]
[knock(q,.62) for q in KNK]
creak(C['NBO']-.1,.20,.3,-1);click(C['NBO']-.12,.26,-4);shim(C['NBO']+.05,.05,1);[wst(A(41,2)+i*.26,.10,.2,i) for i in range(2)];creak(C['NBC']-.1,.12,.3,1);thud(C['NBC']+.40,.44,-5);click(C['NBC']+.42,.28,-6);breath(C['NBC']+.0,.04,-.2,.7)
# ---- bed
cloth(AT['ba']+.2,.24);cloth(AT['ba']+.75,.12);cloth(S(43)-.1,.10)
bong(AT['bc']+.03,.40,-2);bong(AT['bc']+.60,.34,-2);tt(AT['bc']+.3,S(48)-.1,.5,.15);gasp(AT['bd']+.12,.09,6);cloth(AT['bd']+.1,.14);thud(S(45)-.05,.50,-8);hb(S(45)+.2,S(48)-.1,.18,.28,76,84);hush(S(46)-.05,S(47),.035)
creak(S(48)-.05,.12,.2,-3);cloth(S(48)+.1,.12);hb(S(48),S(49),.28,.34,88,92);cloth(E(49)+.2,.26);hb(E(49)+.2,NT-.15,.32,.36,104,108);breath(E(49)+.4,.05,-.2,.8)
# ---- the morning
f(whoosh(.8,3,7000),NT-.10,.30,0,.4);[chirp(t,g,p) for t,g,p in((NT+.1,.10,.5),(NT+.75,.08,-.4),(S(51)+.6,.06,.3),(S(52)+1.9,.05,-.5),(S(53)+1.,.05,.4))];drip(NT,S(51),.05,3)
flameS(S(51)-.1,S(52),.03);shim(A(51,1),.06,2);laugh(A(52,4)-.05,.10,2,1.1);laugh(A(52,4)+.25,.06,8,.9);clink(S(52)+.7,.06,4,.3);clink(S(53)+.6,.05,2,-.2);laugh(A(53,4),.05,9,.6)
for q in RNG:ring(q,.17,.1)
ring(S(55)-.02,.09,.1);click(A(55,0)-.1,.20,4);cloth(S(55)-.1,.10);msgp(VC-.08,.14)
# ---- he calls
click(VC,.45,-5);thud(VC,.36,-7);hall_(VC+.05,AT['dc'],.030);f(whoosh(.3,1,4800),A(57,1)-.18,.20,0,.2);thud(A(57,1)-.05,.34,-5)
SHK,SHKE,SLAMF=C['SHK'],C['SHKE'],C['SLAMF']
hush(AT['dc'],SLAMF,.035);tt(AT['dc']+.1,SLAMF-.05,.5,.10);thud(AT['dc']+.02,.34,-8);gasp(E(58)+.10,.10,6);hb(S(59)-.1,SLAMF-.1,.16,.34,66,88)
thud(AT['de'],.52,-8);sub(AT['de'],.34,.7);creak(AT['de']+.25,.07,-.2,-3);steamy(AT['de'],SLAMF-.05,.035);clink(S(61)+.1,.05,-3,-.1)
# ---- the last second

rev(SLAMF-.01,.30,.22);creak(SHK+.06,.05,.1,-4)
shock(SLAMF,.86,1,.62);scream(SLAMF+.06,.62,.27,5);thud(SLAMF,.95,-8);glassH(SLAMF,.42,.1);powerdn(SLAMF+.04,.26);gasp(SLAMF+.16,.34,7);ice(SLAMF,SHKE,.10)
for i_,q in enumerate((.42,.62,.86,1.04,1.24)):thud(SLAMF+q,(.62,.40)[i_%2],-9)# her heart
def lines(v):return v# one voice, clean
PUSH=[(0.004,.36,2.0),(KNB,.34,1.25),(FL2,.42,1.6),(BKE,.30,1.45),(SLAMF,.50,1.35)]
