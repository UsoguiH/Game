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
# the watch, then everything runs back
tt(.10,3.0,.42,.20);[f(fx('p:Ratchet1-Slow*',4,1200,7000,z=.12,fade=.04),t,.12,.3,.1) for t in(.05,.72,1.4,2.1,2.75)];shim(.05,.10,3)
f(whoosh(.7,0,4600),2.8,.42,0,.2);crowd(3.0,6.4,.07,4);chirp(3.4,.05,.5);chirp(3.8,.04,-.5);rew(4.30,6.60,.34);f(whoosh(.7,3,6000),6.55,.34,0,.2);cloth(7.05,.30);bounce(7.6,.10,0,-.2);laugh(7.9,.05,5,1.0,-.3);lost(9.50,.17)
# tea
whip(10.48,.4);walk(10.6,11.45,.18,.12,0);clink(10.8,.05,6);clink(11.1,.05,8);squeak(11.5,.10);slide(11.55,84,70,.5,.12);gasp(11.56,.16,5);clink(12.60,.22,-3);clink(12.66,.18,4);f(fx('Effects/snap.ogg',-6) if 0 else grain(.12,400,3800,.03),12.60,.42,0,.2);[f(grain(.03,700,4200,.006),12.62+.03*i+rng.random()*.03,.12*rng.random(),rng.random()-.5,.2) for i in range(18)];pour(12.7,13.7,.09)
gasp(13.92,.26,3);boing(13.98,.18,4,.5);whip(14.62,-.3,.24);[f(fx('p:Ratchet1-Slow*',3,None,5600,z=.22,fade=.05),14.75+i*.25,.17,.1,.1) for i in range(4)];rew(15.80,16.92,.42)
shim(17.0,.16,2);clink(17.05,.10,3);pop(17.02,.18,2);whip(17.86,.3,.2);[shim(18.35+d,.07,2+i%2) for i,d in enumerate((0,.18,.36,.5))];[pop(18.35+i*.18,.10,5+i*3) for i in range(4)];walk(18.4,19.1,.38,.14,2)
# glasses
whip(19.2,-.3,.24);lost(19.55,.16);[cloth(t,.20) for t in(19.4,20.0,20.6,21.2)];pop(21.0,.12,-3);whip(21.96,.3,.22);laugh(22.0,.15,5,1.5,-.2);laugh(22.2,.12,2,1.3,.3,'2');[pop(22.05+i*.2,.06,i*2) for i in range(5)]
# the exam
whip(23.56,0,.38);[scr(24.0+i*.2,24.13+i*.2,.10) for i in range(3)];paper(24.62,.24);scr(24.98,25.12,.40);scr(25.13,25.28,.40);boing(25.04,.20,-5,.6);rew(25.72,26.34,.42);[scr(26.38+i*.11,26.46+i*.11,.22) for i in range(3)];scr(26.86,27.08,.32);shim(26.96,.20,3);pop(26.95,.24,2);pop(27.08,.2,6)
# the neighbour
whip(27.56,.3,.36);chirp(27.7,.05,.5);crowd(27.6,29.9,.03,4);laugh(27.7,.07,7,.8,.3);lost(28.05,.17);pop(28.62,.18,-3)
# the phone
whip(29.9,-.3,.36);bounce(30.15,.18);bounce(30.42,.16);f(whoosh(.4,2,5200),30.62,.36,.2,.1);bounce(31.02,.38,2);slide(31.06,72,84,.3,.08);smash(31.48,.34);clink(31.62,.12,6);gasp(31.55,.18,2);rew(32.36,33.12,.42)
# lunch
whip(33.44,.3,.3);clink(33.7,.10,2,.2);clink(33.9,.07,5,-.2);lost(33.95,.16);clink(35.3,.06,4);pop(36.2,.22,-1);whip(36.96,0,.2);tock(37.2,.12);boing(37.0,.07,-8,.5)
# never again
whip(37.55,.2,.18);tt(37.7,39.4,.5,.12);gasp(37.75,.10,4);cloth(39.45,.22);[f(fx('p:Triangle6-HitM*',4),t,.05,.2,.4) for t in(39.75,40.08)];tock(39.76,.18)
# Thursday
whip(40.58,0,.36);chirp(40.8,.07,.5);chirp(42.6,.05,-.5);crowd(40.6,44.4,.03,5);[bounce(t,.20) for t in np.arange(40.53,44.0,1/1.9)];laugh(41.2,.09,8,1.4,.2);laugh(42.4,.06,-1,1.0,-.1);whip(43.08,.4,.22);bounce(44.05,.42,-1);f(whoosh(.45,0,4600),44.1,.38,.2,.15);gasp(44.2,.13,6)
bounce(44.62,.2);bounce(44.95,.16);bounce(45.2,.10);bounce(45.4,.07);walk(45.6,46.9,.135,.16,2,.2);laugh(45.6,.08,9,.8,.1)
engine(46.6,48.5,.42,.6,0,.85);horn(47.2,.30,.12);horn(47.62,.42,.16);gasp(48.0,.26,6);thud(48.02,.4,-6)
rew(48.60,49.58,.42);walk(49.6,50.95,.135,.15,2,.2);engine(49.6,51.3,.30,.7,.1,.92);horn(50.5,.3,.12);rew(51.10,52.24,.44);walk(52.25,53.7,.115,.17,1,-.1);engine(52.2,53.75,.36,.7,.1,.95);horn(53.1,.4,.16);gasp(53.2,.16,5)
for i,(a,z) in enumerate(((53.68,54.32),(54.32,54.95),(54.95,55.58),(55.58,56.22),(56.22,56.80),(56.80,57.34),(57.34,57.92),(57.92,58.55))):rew(a,z,.30+.02*i);pop(a+.04,.20,i)
[lost(t,.10) for t in(55.55,57.2)];gasp(56.25,.14,4);[f(fx('p:Ratchet1-Fast*',3+i,None,6000,z=.3,fade=.05),57.95+i*.18,.16,0,.1) for i in range(3)];f(fx('p:Triangle6-HitM*',-8),58.56,.10,0,.6)
# stop
f(whoosh(.4,1,5200),58.72,.4,0,.15);walk(58.8,60.3,.115,.18,1,-.1);walk(58.85,60.3,.135,.13,4,.3);f(whoosh(.35,4,6000),60.18,.3,0,.1);thud(60.42,.34,-2);f(fx('p:Guiro-Fast*',-6,None,4200,z=.25,fade=.08),61.32,.26,0,.1);stamp(61.42,.32);bounce(61.7,.12,0,.2)
engine(61.75,63.75,.44,.9,-.9,.45);horn(62.0,.40,.12,.3);f(whoosh(.9,-6,3200),62.15,.40,0,.25);[rustle(63.0,63.7,.13,.05)]
cloth(63.95,.30);cloth(64.15,.24);[sob(t,.10,5+i%2) for i,t in enumerate((64.5,65.1,65.9,66.3))];walk(64.0,65.0,.17,.10,-3,-.3);step(65.4,.08,-4,-.3);chirp(65.6,.03,.6);rise(65.6,.8,.012,-.3)
# who are you
f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),66.56,.26,-.3,.2);walk(66.7,68.0,.27,.13,0,-.2);step(67.4,.09,-6,-.4);step(67.8,.08,-6,-.4);tt(68.2,70.6,.6,.10);gasp(71.75,.12,3)
lost(72.45,.15);step(72.3,.12);lost(73.60,.15);step(73.4,.10,2);[sob(t,.12,3) for t in(74.8,75.25,75.8)];cloth(74.95,.16)
tt(76.4,78.1,.5,.12);gasp(76.5,.12,4);[pop(78.15+i*.05,.10,i) for i in range(10)];[f(fx('k:glass_001.wav',12-i,None,9000),78.98+i*.07,.07,.5*(-1)**i,.5) for i in range(10)];f(whoosh(.8,5,7000),78.9,.20,0,.4)
cloth(79.95,.18);step(79.8,.10);cloth(81.1,.20);thud(81.3,.10,-2);shim(83.9,.09,3);rise(83.85,.85,.03);pop(84.72,.26,4);shim(84.74,.18,2)
f(whoosh(.35,3,6000),86.2,.3,0,.2);laugh(86.4,.08,7,1.2,.1);claps(86.4,87.6,.05,10);step(86.92,.16);pop(86.32,.16,3);cloth(88.0,.28);cloth(88.3,.2);[sob(t,.06,6) for t in(88.6,89.6)];step(89.2,.07)
# the drawer
crick(92.5,96.0,.016);tt(92.5,94.05,.5,.13);cloth(92.9,.10);thud(93.72,.16,4);f(fx('p:Guiro-Slow*',-10,None,2400,z=.34,fade=.1),94.06,.24,0,.1);thud(94.44,.5,-1);clink(94.80,.10,-3);key(94.95,.5);[tock(t,.03) for t in(95.5,95.9)]
# the album
cloth(96.35,.22);paper(96.5,.14);step(97.0,.08);cloth(97.6,.16);thud(98.65,.14,4);paper(98.75,.24,0,-2);paper(98.95,.18,.1,-4);crick(97.5,100.4,.012);paper(100.5,.20,0,0);[f(whoosh(.3,3,5000),t,.11,0,.1) for t in(101.85,102.55,103.2,104.7,105.75)];laugh(104.9,.035,-1,1.1,.1);tock(106.6,.05)
# mother's room
paper(106.5,.12);walk(107.35,108.8,.30,.10,0,.2);cloth(108.1,.10);cloth(109.95,.12);paper(110.05,.12);[sob(t,.09,3) for t in(113.35,114.1,114.95)];cloth(113.45,.14)
# after the word: only the watch, and then not even that
tt(117.25,122.6,.62,.13);f(fx('p:Triangle6-HitM*',-15),118.86,.035,0,.8)
