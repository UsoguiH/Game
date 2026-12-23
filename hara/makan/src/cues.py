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
# midnight
[tock(t,.40) for t in(.0,.14,.28,.42,.56,.70)];bong(.84,.50);shim(.9,.10,2);whip(1.02,.2,.34);f(fx('k:glass_001.wav',5,None,9000),1.06,.10,.2,.5);gasp(1.16,.14,5)
f(whoosh(1.5,-4,4200),2.02,.28,0,.25);bong(2.45,.18);bong(4.1,.13);crick(2.4,7.0,.016);hush(2.0,7.3,.05);f(whoosh(.8,2,5600),5.35,.30,.2,.2);f(whoosh(.6,3,6000),6.75,.32,0,.2);shim(7.28,.14,3)
# Lulu
pop(7.7,.14,4);cloth(8.0,.10);whip(9.34,.3,.3);chirp(9.6,.06,.5);f(whoosh(.5,-2,4200),10.62,.26,0,.2);tock(11.0,.04);whip(11.7,-.3,.28);[pop(11.95+i*.17,.10,i*2,.4*(-1)**i) for i in range(6)];squeak(12.3,.05);shim(12.55,.08,3)
# me
whip(13.36,.3,.34);[(bounce(t,.18),squeak(t+.05,.04)) for t in np.arange(13.55,15.0,.419)];laugh(13.7,.08,9,1.1,.3);cloth(14.1,.14);cloth(14.9,.14);click(15.62,.22,6);[f(fx('k:tick_001.wav',4),t,.10,0,.1) for t in(15.72,15.8,16.5,16.58)];boing(15.64,.08,8,.4)
crick(17.0,18.9,.024);cloth(17.2,.10);clk_(18.95,20.55,.33,.30);bong(20.62,.55);bong(21.7,.22);cloth(21.4,.08);sob(23.45,.05,3);rise(23.72,1.15,.05);shim(23.76,.12,2);f(whoosh(.9,2,6500),23.8,.26,.2,.3);shim(24.92,.18,3);pop(24.93,.16,6)
# not my bed
chirp(25.5,.04,.6);cloth(26.22,.24);gasp(26.32,.14,5);hush(25.2,31.5,.03);f(whoosh(.5,-2,4200),26.78,.22,0,.2);walk(27.9,28.9,.42,.12);[f(fx('Effects/quick_exhale.ogg',9+i,None,6500,z=.16,fade=.05),t,.14,0,.1) for i,t in enumerate((29.06,29.24,29.42,29.58))];walk(29.85,31.05,.38,.17)
f(fx('k:glass_001.wav',3,None,8000),31.56,.10,0,.5);[f(grain(.05,900,7000,.02),t,.10,0,.1) for t in(32.14,32.2,32.27)];thud(32.52,.34,-2);gasp(32.55,.22,6);boing(33.05,.16,6,.5)
# the best hour
[(bounce(t,.26,-2),squeak(t+.03,.05)) for t in np.arange(34.0,37.0,.604)];laugh(34.2,.10,9,1.3);laugh(35.7,.10,8,1.2);[cloth(t,.12) for t in(35.4,36.0,36.6)];whip(37.0,.3,.34);[squeak(t,.06) for t in(37.1,37.4)];whip(37.7,-.2,.28);f(fx('Effects/paperdoor_openclose.ogg',-4,None,4200,z=.5,fade=.2),37.74,.26,0,.2);shim(38.02,.16,2);cloth(38.6,.24);[shim(38.66+i*.18,.06,2+i%2) for i in range(3)]
whip(39.32,.3,.34);click(39.36,.3,2);[slide(39.6+i*.62,72+i*2,84-i,.30,.045) for i in range(4)];[f(fx('p:Triangle6-HitM*',4),t,.03,.2,.3) for t in(39.9,40.5,41.1)];crunch(40.62,.14);crunch(41.02,.12);laugh(40.9,.06,9,1.0)
# so quiet
click(42.18,.55,-4);slide(42.22,76,58,.4,.06);hush(42.3,59.5,.035);clk_(42.7,49.2,.5,.13);[step(t,.14,-3,-.2,i) for i,t in enumerate((45.9,46.25,46.6,46.95,47.3))];walk(47.5,48.5,.36,.09);clink(47.1,.05,5)
walk(49.0,49.35,.3,.12);clink(49.5,.07,4);pop(50.55,.18,2);engine(50.6,51.9,.10,.2,-.4,.5,14);cloth(52.0,.08);cloth(54.0,.16);pop(54.85,.18,0);[pop(54.98+i*.058,.05,i//2) for i in range(20)]
clk_(56.3,62.4,.6,.10);clink(56.9,.10,3);clink(57.5,.07,6);f(fx('k:glass_001.wav',2,None,6000),57.98,.05,0,.5);clink(58.8,.08,4);f(whoosh(.5,-6,2600),60.0,.10,0,.2);sob(60.9,.05,4);shim(61.3,.04,3);sob(62.0,.06,4)
# through the window
cloth(62.6,.10);walk(62.5,62.9,.3,.10);crick(62.5,64.8,.02);f(whoosh(.7,2,5600),64.6,.26,0,.2);crowd(64.9,74.4,.035,6);laugh(65.0,.09,6,1.4,-.2);laugh(66.5,.12,8,1.5,.1);laugh(67.3,.08,3,1.1,-.3,'2');[clink(t,.05,4+i%3,.3*(-1)**i) for i,t in enumerate((65.6,66.9,68.1,69.2,70.1,72.4,73.6))];steamy(64.9,74.4,.03)
cloth(68.8,.12);pop(69.72,.14,3);[f(grain(.05,500,2600,.014),t,.08,0,.1) for t in(69.85,69.98,70.11)];whip(70.36,.3,.26);[f(CL[i%5],t,.22,.1,.2) for i,t in enumerate(np.arange(70.55,71.8,.314))];laugh(70.5,.11,10,1.2,.3);[cloth(t,.07) for t in(72.2,72.5,72.8)];laugh(73.4,.06,8,.9)
f(whoosh(.5,-5,3000),74.45,.18,0,.2);hush(74.5,79.8,.03);sob(75.9,.09,4);sob(77.0,.05,4);laugh(76.6,.05,5,1.3,.2);clk_(78.3,79.8,.6,.08);sob(79.3,.08,4)
# home
whip(79.82,0,.34);walk(79.9,80.95,.135,.17,1);gasp(80.0,.12,5);gasp(80.6,.12,4);[knock(t,.36) for t in(81.30,81.56,81.86,82.12)];crick(79.9,99.2,.012);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),82.50,.34,-.2,.2);click(82.48,.4,-5);shim(84.0,.12,2);pop(83.98,.16,4)
cloth(85.0,.14);step(85.1,.12);[cloth(t,.08) for t in(87.0,87.3,87.6)];pop(88.42,.12,5);sob(90.0,.05,4);[sob(t,.10,5-i%2) for i,t in enumerate((92.6,93.4,94.2,94.8))];cloth(95.7,.16);step(95.4,.08);shim(97.2,.10,3);crowd(97.2,99.2,.03,6);laugh(97.6,.05,7,1.2);pop(99.36,.24,5);shim(99.38,.14,2)
sob(100.42,.04,6);cloth(101.15,.10);f(whoosh(1.0,1,5000),101.2,.16,0,.3);[f(fx('k:tick_001.wav',i%5),t,.16,0,.15) for i,t in enumerate(np.arange(102.32,102.92,.055))];bong(102.95,.55);bong(103.8,.24);cloth(103.95,.16);pop(104.3,.14,-2);bong(104.9,.14)
rise(106.1,.95,.05);[shim(t,.07,2+i%2) for i,t in enumerate((105.2,105.8,106.4))];shim(107.02,.24,3);thud(107.02,.30,-2);f(whoosh(.5,4,7500),107.0,.32,0,.3);gasp(107.12,.14,6);f(whoosh(1.0,1,6500),107.9,.42,0,.25)
# my own bed
chirp(109.05,.08,.5);cloth(109.6,.24);gasp(109.62,.16,5);[snor(t,g) for t,g in((110.45,.20),(111.88,.24),(113.31,.17))];[pop(t,.05,7) for t in(111.3,112.7)];laugh(113.3,.09,9,1.2,-.2)
whip(114.83,-.3,.34);walk(114.9,115.6,.13,.22,1);cloth(115.68,.34);thud(115.7,.16,0);[pop(t,.07,6+i*2) for i,t in enumerate((116.2,116.8,117.4,118.0))];clink(114.95,.06,4)
f(whoosh(.5,-2,4200),118.35,.22,0,.2);crowd(118.4,122.8,.04,6);laugh(118.8,.10,8,1.5,.2);laugh(120.2,.13,6,1.5,-.2);laugh(121.4,.10,10,1.2,.1,'2');[clink(t,.06,3+i%4,.3*(-1)**i) for i,t in enumerate((118.9,119.6,120.5,121.3,122.0))]
# goodnight
crick(122.9,136.5,.016);cloth(123.1,.20);cloth(123.6,.16);smack(124.88,.24);cloth(125.5,.10);click(126.32,.55,-3);walk(126.95,127.75,.36,.12);clk_(126.6,136.4,.5,.10);f(fx('Effects/quick_exhale.ogg',-3,None,3800),129.6,.26,.1,.3)
[f(grain(.05,1800,8000,.012),t,.20,.1,.15) for t in(133.05,133.09,133.2,133.24,133.33)];click(133.05,.34,4);click(133.36,.30,2);bong(133.62,.34,-2);bong(135.3,.16,-2)
boing(136.62,.12,9,.35);gasp(136.64,.22,6);cloth(137.03,.34);bounce(137.08,.22,-2);thud(137.76,.34,-3)
