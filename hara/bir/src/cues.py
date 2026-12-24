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
tock=lambda t,g=.12,p=0:(f(fx('k:tick_001.wav',-5),t,g,p,.2),f(grain(.018,1500,5200,.0025),t,g*.8,p,.2))
def tt(a,z,d=.5,g=.10):# the watch: tick higher than tock
    for i,t in enumerate(np.arange(a,z,d)):f(fx('k:tick_001.wav',-2 if i%2 else 2),t,g,.05,.18);f(grain(.014,2400 if i%2 else 3400,8000,.0018),t,g*.7,.05,.15)
def rew(a,z,g=.30):# time going back: a swell of air that is cut off, a falling whirr, ticks that crowd together
    d=z-a;x=T(d);u=x/d;y=flt(rng.standard_normal(len(x)),500,6200)*(u**1.8)*np.minimum(1,(d-x)/.015);f(nz(y),a,g*.62,0,.1)
    q=(62+20*np.sin(np.pi*u)-10*u);ph=np.cumsum(440*2**((q-69)/12)*(1+.03*np.sin(TA*17*x)))/SR*TA;f(nz((np.sin(ph)+.4*np.sin(2*ph))*np.sin(np.pi*np.minimum(1,u))**.6),a,g*.30,.2*np.sin(a),.25)
    t=a;s=.10
    while t<z:f(fx('k:tick_001.wav',int(6*(t-a)/d)),t,g*.42,.3*np.sin(t*30),.1);t+=s;s=max(.028,s*.90)
    click(z,g*1.1,2);shim(z-.02,g*.25,2)
def lost(t,g=.13):# a memory climbs out of her head and goes to dust
    pop(t+.02,g*1.2,5);rise(t+.05,.95,g*.30);[f(fx('k:glass_001.wav',9+i*2,None,9000),t+1.16+i*.045,g*(.6-.08*i),.4*(-1)**i,.5) for i in range(6)];f(whoosh(.5,6,8000),t+1.05,g*.9,0,.4)
def engine(a,z,g=.3,p0=.8,p1=-.8,near=.5,s=0):# a car: low growl and tyres, loudest at `near`
    d=z-a;x=T(d);u=x/d;e=np.exp(-((u-near)/.28)**2);f0=(74-16*np.clip((u-near)*4,-1,1))*2**(s/12);ph=np.cumsum(f0)/SR*TA;y=(sum(np.sin(h*ph+h)/h for h in range(1,12))*.5+flt(rng.standard_normal(len(x)),200,2600)*1.1)*e*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.05);y=nz(y);m=len(x)//2;n=8
    for i in range(n):
        i0,i1=int(i*len(x)/n),int((i+1)*len(x)/n);k=int(.01*SR);seg=y[i0:min(len(y),i1+k)].copy();seg[:k]*=np.linspace(0,1,k) if i else 1
        if i<n-1:seg[-k:]*=np.linspace(1,0,k)
        f(seg,a+i0/SR,g,p0+(p1-p0)*i/(n-1),.12)
def horn(t,d=.5,g=.16,p=.5):
    x=T(d);y=sum(np.sign(np.sin(TA*q*x))*.5+np.sin(TA*q*x) for q in(392,494))*np.minimum(1,x/.01)*np.minimum(1,(d-x)/.04);f(nz(flt(y,300,3200)),t,g,p,.3)
bounce=lambda t,g=.2,s=0,p=0:(f(fx('Items/Toys/card_tube_bonk.ogg',-9+s,None,1800),t,g,p,.15),thud(t,g*.45,3+s))
sob=lambda t,g=.10,s=5:f(fx('Effects/quick_exhale.ogg',s,None,5000),t,g,0,.35)
def squeak(t,g=.08):x=T(.16);f(nz(np.sin(np.cumsum(1500+900*np.sin(np.pi*x/.16))/SR*TA)*np.hanning(len(x))),t,g,.1,.2)
def key(t,g=.4):[f(fx('p:Ratchet1-Slow*',6,900,6000,z=.10,fade=.03),t+i*.09,g*.35,.1,.1) for i in range(3)];click(t+.30,g,-6);thud(t+.31,g*.35,8)
def bong(t,g=.3,s=0,d=2.6,p=0):# a wall clock striking, deep in its case
    x=T(d);f0=233*2**(s/12);y=sum(a*np.sin(TA*f0*q*x+i)*np.exp(-x*k) for i,(q,a,k) in enumerate(((.5,.55,1.1),(1,1,1.5),(1.19,.5,2.0),(1.5,.35,2.4),(2,.55,2.8),(2.74,.3,4.2),(3.76,.16,6.5),(5.1,.09,10))))*np.minimum(1,x/.003);f(nz(y),t,g,p,.45);thud(t,g*.35,2)
def clk_(a,z,d=.5,g=.12):[tock(t,g*(1 if i%2 else .75),.1) for i,t in enumerate(np.arange(a,z,d))]
def hush(a,z,g=.03):# the air of a very big room
    x=T(z-a);y=flt(rng.standard_normal(len(x)),70,520)*np.minimum(1,x/.4)*np.minimum(1,(x[-1]-x)/.4);f(nz(y),a,g,0,.3)
def snor(t,g=.16,s=0):# in through the nose, out through the lips
    d=.85;x=T(d);w=flt(rng.standard_normal(len(x)),110,1500)*np.maximum(0,np.sin(TA*(27+5*x)*x))**1.5*np.sin(np.pi*x/d)**.7;f(nz(w),t,g,-.1,.15);x=T(.55);f(nz(flt(rng.standard_normal(len(x)),700,3800)*np.sin(np.pi*x/.55)),t+1.0,g*.28,-.1,.2)
knock=lambda t,g=.5:(f(fx('Items/Toys/card_tube_bonk.ogg',-4,None,3000),t,g,.1,.25),thud(t,g*.5,5))
smack=lambda t,g=.25:(pop(t,g,7),squeak(t-.10,g*.18))
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.sin(np.pi*x/d)**.8;f(nz(y),t,g,p,.25)
def drip(t,g=.12,s=0):x=T(.16);f(np.sin(TA*np.cumsum((700+900*(x/.16)**2)*2**(s/12))/SR)*np.exp(-x*26),t,g,0,.8)
def plunge(t,g=.4,rv=.7):# a coin going into deep water, a long echo in stone
    x=T(.5);y=flt(rng.standard_normal(len(x)),300,3800)*np.exp(-x*11)*np.minimum(1,x/.004);f(nz(y),t,g*.8,0,rv);y=np.sin(TA*np.cumsum(260+500*np.exp(-x*20)+300*x)/SR)*np.exp(-x*13);f(nz(y),t+.03,g*.6,0,rv);[drip(t+d,g*q,k) for d,q,k in((.22,.30,3),(.36,.2,7),(.62,.13,1),(.95,.08,5))]
ting=lambda t,g=.12,s=0,p=0:(coin(t,g,s,p),f(fx('k:glass_001.wav',12+s,None,12000),t,g*.35,p,.6))
def wellair(a,z,g=.05):x=T(z-a);y=flt(rng.standard_normal(len(x)),60,420)*(.7+.3*np.sin(TA*.4*x))*np.minimum(1,x/.25)*np.minimum(1,(x[-1]-x)/.12);f(nz(y),a,g,0,.6)
def door(t,g=.3):f(fx('Effects/paperdoor_openclose.ogg',-4,None,3800,z=.6,fade=.2),t,g,.1,.2);click(t-.02,g*.7,-5)
bellb=lambda t,g=.12:[f(fx('k:glass_001.wav',5,1200,9000),t+i*.09,g*(1-.12*i),.2,.3) for i in range(4)]
# the fall: wind, the mouth of the well, then only stone and one coin
f(whoosh(1.25,1,6000),-.05,.40,0,.2);chirp(.12,.05,.5);ting(.02,.15,3);f(whoosh(.5,-4,2600),.80,.34,0,.6);wellair(.9,2.9,.10);[ting(t,.11,s,p) for t,s,p in((1.22,2,-.3),(1.78,5,.3),(2.32,0,-.2))];[shim(t,.05,2) for t in(1.4,2.2)]
plunge(2.90,.52);shim(2.96,.20,3);wellair(2.95,4.6,.05);rise(3.0,1.3,.05);[pop(3.50+d*.62,.15,3+2*i,.4*(-1)**i) for i,d in enumerate((.05,.30,.55,.78,1.02))]
f(whoosh(1.5,2,6000),4.72,.24,.2,.3);[shim(t,.06,2) for t in(4.8,5.5)];crick(4.6,8.4,.014);f(whoosh(.7,0,5200),6.35,.26,0,.2);thud(6.98,.34,-3);shim(7.0,.09,2);tt(7.0,8.35,.22,.13);gasp(7.35,.08,-3)
# full marks
[chirp(t,.05,.5) for t in(8.6,9.5)];cloth(9.62,.10);ting(9.74,.15,4,.2);f(whoosh(.5,3,6000),9.78,.12,0,.2);plunge(10.12,.16,.5);f(whoosh(.5,2,6000),10.26,.26,0,.2);paper(10.62,.24);[pop(t,.09,6+i) for i,t in enumerate((11.2,11.3,11.4))];shim(11.22,.10,3);claps(12.3,14.1,.07,30);laugh(12.35,.13,8,1.4)
whip(14.2,.2,.24);[step(t,.10,2,.3,i) for i,t in enumerate(np.arange(14.3,15.9,.2))];chirp(15.1,.05,-.4);chirp(16.6,.05,.4);sip(17.05,.13,-4);crowd(18.3,20.9,.045,2)
f(fx('Items/Toys/card_tube_bonk.ogg',2),18.46,.18,0,.1);gasp(18.50,.16,-2);thud(18.72,.62,-4);cloth(18.74,.30);[bounce(18.82+i*.13,.13*(1-.08*i),2+i%3,(-1)**i*.4) for i in range(8)];gasp(19.0,.12,5);walk(19.4,20.3,.21,.12);[bounce(t,.05,4,.3) for t in(19.7,19.95)]
# a new bicycle
wellair(20.95,22.05,.06);ting(21.36,.17,4);f(whoosh(.6,-2,4200),21.45,.22,0,.5);[ting(t,.07,6) for t in(21.6,21.8)];plunge(22.02,.16,.8);pop(22.10,.18,4);chirp(22.6,.05,.4)
door(23.20,.34);shim(23.86,.20,3);bellb(23.95,.15);gasp(23.75,.10,7);laugh(24.1,.13,9,1.2);[thud(t,.09,3) for t in(24.36,24.9)]
whip(25.4,-.2,.24);crowd(25.45,27.1,.05,5);horn(25.75,.30,.10,.6);horn(26.15,.42,.10,.6);bellb(26.6,.10)
wellair(27.15,29.0,.045);x=T(1.7);f(np.sin(TA*3100*x)*np.minimum(1,x/.3)*np.minimum(1,(1.7-x)/.5),27.25,.018,0,.1);pop(28.0,.14,-2);cloth(26.95,.12)
# the rain
rain(29.0,32.5,.17);boom(29.35,.13,.4);cloth(29.95,.08);ting(30.04,.15,4);plunge(30.50,.16,.6);boom(31.6,.10,-.4)
shim(32.44,.24,3);f(whoosh(.7,3,6500),32.36,.24,0,.3);[chirp(t,.10,p) for t,p in((32.75,.4),(33.2,-.4),(33.7,.3))];laugh(32.8,.13,9,1.2);claps(32.9,34.1,.05,16);[drip(t,.08,i*2) for i,t in enumerate((32.9,33.4,33.9))]
for i,t in enumerate(np.arange(34.40,37.9,.61)):tock(t,.24,.1);step(t+.12,.13,-5,0,i);step(t+.42,.10,-6,0,i);drip(t+.14,.05,i%4)
gasp(35.7,.09,-4);gasp(37.1,.09,-5)
# I began to suspect
[(pop(t,.17,1+2*i),ting(t+.08,.08,-2)) for i,t in enumerate((38.30,38.62,38.94))];gasp(38.62,.06,5)
walk(40.6,41.35,.2,.15,0);cloth(41.5,.16);creak(41.72,.12);[chirp(t,.05,.5) for t in(42.2,43.0,44.9,47.1)];gasp(45.8,.08,-3)
cloth(48.15,.16);f(whoosh(.4,0,4200),48.6,.12,0,.2);cloth(49.15,.22);coinsS(49.2,50.2,16,.13);[ting(t,.10,-3) for t in(49.35,49.6)];rise(49.95,.6,.05);shim(50.45,.14,2);ting(50.6,.10,-5);coinsS(51.35,51.8,4,.06)
# thirty years ago
rew(52.10,52.44,.26);x=T(4.5);f(nz(flt(rng.standard_normal(len(x)),900,5200)*(.6+.4*np.sin(TA*1.3*x))),52.45,.020,0,.1);laugh(52.7,.09,9,1.3,.2);[bounce(t,.10,3) for t in(53.3,53.75,54.12)];f(whoosh(.5,2,5200),54.08,.14,0,.2);[step(t,.10,3,.2,i) for i,t in enumerate(np.arange(54.25,54.95,.13))]
plunge(55.04,.42,.95);wellair(55.0,57.0,.11);[drip(t,.09,i*2) for i,t in enumerate((55.9,56.35,56.75))]
crick(57.0,59.6,.02);sob(57.3,.07,-4);sob(58.3,.06,-4);ting(59.07,.14,-4);plunge(59.62,.13,.8);coinsS(59.7,61.6,26,.12);wellair(59.65,61.75,.05);[plunge(t,.06,.9) for t in(60.3,60.9,61.4)]
rise(62.0,1.0,.04);shim(62.1,.10,2);[shim(t,.04,2+i%2) for i,t in enumerate((62.6,63.2))]
laugh(63.95,.11,9,1.4,-.2);laugh(65.2,.09,8,1.4,.2);[step(t,.08,3,.3*np.sin(i),i) for i,t in enumerate(np.arange(64.0,67.4,.17))];chirp(64.8,.06,.4);chirp(66.5,.06,-.4)
# doors
whip(67.5,.2,.26);walk(67.55,69.9,.15,.17,1);gasp(68.4,.08,6);gasp(69.4,.08,6)
for a in(70.10,70.70,71.20,71.66):knock(a,.42);knock(a+.11,.34);door(a+.16,.20)
crowd(72.5,74.5,.022,-2);gasp(74.35,.10,2);hush(74.6,78.5,.05);tt(75.0,78.4,1.0,.05);gasp(76.9,.08,-2);chirp(77.9,.03,.5)
# the night without a wish
crick(78.5,84.4,.022);cloth(80.0,.12);[ting(80.27+i*.05,.09,i%5,.5*np.sin(i)) for i in range(9)];coinsS(80.5,82.0,30,.11);[plunge(t,.09,.9) for t in(80.95,81.2,81.5,81.8)];wellair(80.75,81.92,.05);shim(82.0,.09,2);cloth(82.3,.08)
walk(84.5,86.0,.2,.12);clink(85.7,.10,2);clink(85.95,.08,5);steamy(85.2,86.9,.04);laugh(86.0,.09,1,1.3,-.2);pour(86.2,86.9,.09);laugh(86.95,.15,9,1.4,-.3);laugh(87.7,.13,8,1.4,.3);laugh(88.6,.12,9,1.1,0);claps(87.2,89.6,.04,24)
for i,t in enumerate((89.7,90.93,92.17)):f(whoosh(.9,1+i,6000),t,.15,.4*(-1)**i,.3);shim(t+.45,.07,2+i%2);chirp(t+.2,.07,.4)
[chirp(t,.17,.4) for t in(93.45,93.72,94.0,94.32,94.55)];gasp(94.0,.09,-2);f(whoosh(.35,3,6500),94.95,.36,.2,.2);[f(whoosh(.18,5,6500),95.1+i*.16,.14*(1-.12*i),.3,.2) for i in range(5)];tock(95.98,.30,.5);[bounce(96.08+i*.13,.09*(1-.25*i),5,.5) for i in range(3)];laugh(95.2,.10,1,1.3);walk(95.4,97.0,.225,.13)
# and yours?
crick(97.1,111.8,.013);[chirp(t,.04,.5) for t in(97.6,98.9,101.2,103.4)];cloth(97.3,.08);gasp(106.6,.07,-4);hush(106.3,111.84,.04);f(whoosh(1.2,-3,3000),108.2,.12,0,.3)
# (nothing between "your mother" and the kitchen)
steamy(115.6,134.0,.030);walk(115.55,117.1,.39,.09,0);[f(fx('k:glass_001.wav',-3+i%2*2,None,5000),t,.045,-.2,.2) for i,t in enumerate((116.0,116.5,117.0,117.5,118.0,118.5,119.0))];f(fx('k:glass_003.wav',-5,None,4000),117.75,.05,-.2,.2);x=T(6.);f(nz(flt(rng.standard_normal(len(x)),160,1100)*np.minimum(1,x/.4)*np.minimum(1,(6-x)/.8)),115.6,.018,-.2,.1)
gasp(119.35,.13,2);cloth(119.8,.08);click(121.9,.12,-6);cloth(122.5,.12);shim(123.3,.05,2);sob(128.6,.05,6)
cloth(130.95,.14);coin(131.05,.13,-4);shim(131.35,.13,3);ting(131.55,.07,-3)
