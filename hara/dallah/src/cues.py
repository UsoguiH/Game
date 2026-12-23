def grain(d,lo,hi,k):n=int(d*SR);return nz(flt(rng.standard_normal(n),lo,hi)*np.exp(-np.arange(n)/SR/k))
def coals(a,z,g=.05):# embers: tiny ticks over a low breath
    x=T(z-a);y=flt(rng.standard_normal(len(x)),90,480)*(.6+.4*np.sin(TA*.7*x))*np.minimum(1,x/.2)*np.minimum(1,(x[-1]-x)/.2);f(nz(y),a,g*.45,0,.1);t=a
    while t<z:f(grain(.02,1200+2500*rng.random(),7500,.0022),t,g*(.4+1.4*rng.random()**2),rng.random()*.8-.4,.15);t+=.03+.17*rng.random()
def steamy(a,z,g=.06):x=T(z-a);y=flt(rng.standard_normal(len(x)),1800,7500)*np.sin(np.pi*x/x[-1])**.7;f(nz(y),a,g,.1,.3)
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
# the pot, the sky, the door
coals(0,1.7,.11);steamy(.05,1.6,.09);f(whoosh(1.1,2,5200),1.0,.34,0,.4)
for i,(d,p) in enumerate(((0,-.5),(.3,.5),(.6,-.1),(.9,.6),(1.15,-.6),(1.4,.2))):rise(1.7+d,.28,.05,p);boom(1.98+d,.22,p)
crowd(1.7,4.4,.08,4);laugh(2.5,.03,6,.9,.4);f(whoosh(.9,-1,4400),3.4,.32,0,.3);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),3.85,.28,.1,.3);f(whoosh(.5,4,6500),4.28,.36,0,.2)
coals(4.6,6.8,.06);shim(5.86,.20,3);f(whoosh(.7,6,8000),5.84,.24,0,.4);pop(5.9,.2,-2)
whip(6.92,-.4,.24);clink(7.7,.07,-9,-.2);cloth(8.45,.34);shim(8.52,.14,2);whip(9.3,.3,.24);claps(9.4,11.1,.06,22);crowd(9.4,11.1,.07,5);laugh(9.9,.06,5,1.1,.3)
whip(11.1,-.3,.2);step(11.3,.12);step(11.7,.12,-3,0,1);[clink(12.52+i*.07,.06,4+i*2) for i in range(3)];pop(12.46,.2,4)
# first cup
whip(13.7,.4);pour(13.98,15.0,.20);steamy(13.9,15.0,.05);pour(15.05,15.5,.10,.2);clink(15.6,.08,2,-.2);sip(16.12,.24,-3);truthS(17.3)
slide(18.7,76,66,.35,.08);pop(18.64,.18,2,.2);boing(19.85,.16,-4,.5);cloth(20.02,.3);pop(20.52,.3,-3);[tick(20.66+i*.052,.10,i%5) for i in range(20)];gulp(21.0,.2,-5);gulp(21.5,.2,-6)
gasp(22.4,.2,3);f(whoosh(.3,2,6000),22.3,.34,0,.2);laugh(22.75,.10,4,1.0);laugh(23.3,.20,4,2.4,-.2);laugh(23.6,.14,0,2.4,.3,'2');laugh(24.9,.12,7,1.6,.2);[f(fx('Effects/pop.ogg',-8),t,.10,.2,.2) for t in(23.6,24.0,24.4,24.8)]
f(whoosh(.35,2,5200),25.4,.42,-.2,.15);thud(25.72,.6,5);boing(25.75,.22,3,.5,-.3);laugh(25.95,.12,5,1.2,.2);meow(26.4,.10,5,.35,-.4,.2)
# second
whip(27.32,.4);step(27.5,.1);pour(27.62,28.1,.12,.1);clink(28.25,.09,0,.2);sip(28.45,.22,-6);truthS(29.13)
shim(29.95,.10,1);f(fx('p:Triangle6-HitM*',3),30.4,.07,.2,.5);whip(31.16,0,.24);[f(fx('p:Ratchet1-Slow*',2+i%2,None,5200,z=.36,fade=.08),31.2+i*.37,.12,0,.15) for i in range(4)];[paper(31.4+i*.37,.18,0,1) for i in range(4)];pop(31.95,.30,-1,.3);click(31.96,.3,3)
f(fx('p:Guiro-Slow*',-4,None,3500,z=.35,fade=.1),32.72,.12,.2,.2);clink(33.0,.12,-10,.2);boing(33.02,.16,-2,.6,.2);cloth(32.76,.26);laugh(33.05,.08,4,.7,-.3)
# third
whip(33.76,.4);pour(33.95,34.35,.11,.2);sip(34.55,.22,4);truthS(35.33);f(whoosh(.3,3,5600),35.66,.22,0,.2)
smash(35.86,.30);walk(36.0,36.8,.13,.13,4,-.2);f(fx('Effects/card_drag.ogg',-7,None,3000,z=.55,fade=.1),36.15,.24,.1,.1);pop(36.5,.26,-2,-.3);boing(36.75,.12,7,.4)
meow(38.2,.20,2,.75,.1,.3,2);mrr(39.42,.10,-3,-.1);pop(38.9,.09,10);[tick(39.55,.05)]
# father's turn
walk(40.25,41.55,.24,.14,0,0);clink(41.6,.07,3);[tick(42.25+i*.45,.16,-4+(i%2)*2) for i in range(5)];cloth(42.35,.12);cloth(43.0,.12);clink(44.3,.09,1,.2);f(fx('p:Triangle6-HitM*',4),45.95,.05,.2,.4);sip(47.45,.20,-7)
coals(48.2,50.3,.09);[f(fx('p:Triangle6-HitM*',-14),t,.04,0,.6) for t in(48.95,)]
f(whoosh(1.0,-9,1400),50.7,.24,0,.5);[paper(52.4+i*.07,.13,.5*(-1)**i,-1) for i in range(8)];[tick(52.56+i*.022,.05,i%4) for i in range(28)];scr(53.34,53.66,.20);thud(53.68,.3,-6)
f(whoosh(.5,-5,2600),53.95,.20,0,.4);rain(54.0,56.95,.10);boom(54.6,.10,.5);meow(55.75,.07,3,.5,0,.4,2)
gasp(56.98,.14,2);clink(57.3,.16,-3,-.3);clink(57.6,.20,-6,-.3);[clink(57.78+i*.13,.09-.02*i,-8+i,-.3) for i in range(4)];coals(57.6,61.0,.05);cloth(59.1,.14)
f(fx('p:Triangle6-HitM*',-3),61.75,.04,.2,.6);laugh(62.5,.05,8,.8,-.3);chirp(62.7,.03,.4);f(whoosh(1.2,-8,1800),63.35,.42,0,.4);thud(64.5,.6,-9);boom(64.5,.24);f(fx('p:Guiro-Slow*',-12,None,1600,z=.9,fade=.3),64.75,.14,0,.3);[thud(64.7+i*.17,.14,-2+i) for i in range(3)]
# giving
whip(67.16,-.3,.26);cloth(67.3,.24);step(67.62,.34,-6);step(67.72,.26,-6,0,1);cloth(70.55,.10);f(whoosh(.4,1,5000),70.66,.26,0,.2);[paper(71.25+i*.13,.17,.3*(-1)**i,3) for i in range(9)];thud(71.2,.22,6);[f(fx('Effects/card_drag.ogg',5,800,6000,z=.10,fade=.04),t,.10,0,.1) for t in(72.0,72.12,72.24)];pop(72.36,.24,-2)
whip(73.4,.4);f(fx('p:Guiro-Fast*',-3,None,4000,z=.2,fade=.08),74.05,.10,.2,.2);thud(74.98,.18,6);f(whoosh(.4,2,5200),75.42,.3,.2,.15);paper(76.02,.22);thud(76.08,.55,-2);coinsS(76.1,76.5,5,.08);f(whoosh(.35,4,6000),76.58,.2,-.2,.15);paper(76.95,.12,-.2)
f(whoosh(.3,1,5000),77.92,.28,0,.15);smash(78.36,.42);coinsS(78.38,79.5,22,.09);boing(78.4,.12,6,.5);mrr(79.35,.13,3,-.2);coin(79.62,.12,3,-.1)
whip(79.94,.4);psst(80.1,80.7,.05,.2);gasp(80.66,.12,5);[pop(80.62+i*.09,.08,3+i*2,.4*(-1)**i) for i in range(4)];walk(81.35,83.0,.19,.18,-2,.3);walk(81.5,83.0,.23,.13,1,.4);crowd(81.3,85.6,.08,4);laugh(82.2,.05,1,.9,.4)
[(paper(83.1+i*.21,.20,.5*(-1)**i,i%3),f(whoosh(.22,5,6000),83.02+i*.21,.14,.5*(-1)**i,.1)) for i in range(9)];coinsS(83.2,85.0,14,.07);f(whoosh(.4,2,5000),84.98,.26,0,.2);stamp(85.98,.5);claps(86.1,87.5,.09,38);crowd(86.05,87.5,.09,6);laugh(86.3,.07,3,1.2,.3);[pop(86.05+i*.07,.10,2+(i*5)%9,.6*(-1)**i) for i in range(9)];f(cry('whistle_2',0,.7),86.7,.06,.5,.3)
cloth(88.0,.12);cloth(90.0,.26);cloth(90.2,.22,-2);mrr(91.4,.08,2,.4);laugh(91.2,.05,3,1.5)
whip(93.18,-.2,.16);shim(94.6,.18,3);f(whoosh(.5,5,7000),94.45,.26,0,.3);claps(94.8,96.8,.07,26);laugh(95.3,.06,5,1.2,.3)
# her turn
clink(97.0,.16,-2,.1);coals(96.9,98.6,.04);[f(fx('p:Triangle6-HitM*',2),t,.04,.2,.5) for t in(99.0,)];pour(102.48,103.3,.17,-.1);clink(103.5,.09,1);cloth(104.0,.10);cloth(104.35,.10);pop(105.7,.14,2,-.3);pop(106.1,.14,5,.3);pop(106.45,.14,7);claps(105.25,107.7,.09,30);meow(107.0,.09,5,.4,.4,.2)
clink(108.45,.12,0);sip(109.38,.26,2);shim(110.05,.13,2)
# silence
f(fx('p:Triangle6-HitM*',9),114.98,.05,.2,.5);boing(115.46,.07,-9,.5);f(fx('p:Guiro-Fast*',2,None,5000,z=.12,fade=.05),116.12,.06,0,.2);[f(grain(.012,900,4200,.003),116.28+i*.036,.05,.1+.02*i,.1) for i in range(15)];slide(116.82,88,86,.42,.05);mrr(117.32,.09,-2);smash(117.62,.42)
# the office
whip(117.78,-.3,.24);f(whoosh(.3,-1,4400),119.08,.22,0,.2);stamp(119.25,.45);pop(119.28,.2,-2);slide(119.55,79,69,.32,.09);boing(119.85,.10,4,.4)
click(125.3,.4,-2);cloth(125.4,.16);paper(125.7,.14,.2);shim(126.05,.07,2);paper(126.95,.24,0,-2);scr(127.55,128.02,.30);click(128.03,.2,3);pop(128.2,.18,3)
[(f(whoosh(.24,5,6400),129.13+i*.135,.13,.4*np.sin(i*2),.1),paper(129.58+i*.135,.15,0,i%3)) for i in range(13)];click(131.6,.55,-4);cloth(131.5,.2)
coals(131.9,134.0,.07);sip(132.75,.24,2);clink(133.95,.06,1);f(fx('p:Triangle6-HitM*',12),134.85,.11,.2,.5);pop(134.84,.10,9);sip(136.02,.22,2)
f(whoosh(.35,3,6500),136.84,.4,0,.2);gasp(137.05,.24,6);f(fx('p:cymbal-crash1*',0,None,8000,z=1.0,fade=.5),137.0,.07,0,.3)
