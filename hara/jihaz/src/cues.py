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
# ---- the box
def mon(x):return np.tanh(nz(flt(flt(x,430),None,2900))*1.8)/np.tanh(1.8)
def crk(a,z,g=.05):# a bad line: thin hiss, small ticks, now and then a longer scratch
    x=T(float(R(z))-float(R(a)));y=flt(rng.standard_normal(len(x)),1500,5200)*(.7+.3*np.sin(TA*.9*x))*np.minimum(1,x/.03)*np.minimum(1,(x[-1]-x)/.03);f(nz(y),a,g*.42,.1,.05);t=a
    while t<z-.05:f(grain(.012 if rng.random()<.8 else .05,900,5200,.002 if rng.random()<.8 else .012),t,g*(.5+1.5*rng.random()**2),.1,.05);t+=.02+.16*rng.random()
def burstc(t,g=.4):# it comes on by itself
    click(t,g,3);[f(grain(.05,900,5200,.010),t+d,g*q,.1,.1) for d,q in((.0,.5),(.05,.7),(.09,.35),(.17,.5),(.24,.25))]
def loadv(i):x,_=sf.read(f'voice/{i:02d}.wav');x=x if x.ndim==1 else x.mean(1);return nz(x)
WOM,MAN=loadv(6),loadv(40)
def loop(x,a,z,ph,g,box=1,fi=.05,fo=.05,rev=.15,per=4.3):# the song going round, from the moment ph on
    ra,rz,rp=float(R(a)),float(R(z)),float(R(ph));per=4.78 if x is MAN else per;n=int((rz-ra)*SR);P_=int(per*SR);c=np.zeros(P_);m=min(P_,len(x));c[:m]=x[:m];k=(np.arange(n)+int((ra-rp)*SR))%P_;y=c[k]
    if box:y=mon(y)
    t=np.arange(n)/SR;y=y*np.minimum(1,t/fi)*np.minimum(1,(t[-1]-t)/fo+1e-4);f(y,a,g,.08,rev)
def lines(v):# the spoken lines that come out of the box, and the aunt in the room
    import json;L=json.load(open('audio/tl.json'))['L'];v=v.copy()
    for i in(6,12,40,44):
        a,b=[int(q*SR) for q in L[i]];b=min(b+int(.1*SR),len(v));x=v[a:b];y=mon(x)*np.abs(x).max();y*=np.sqrt((x**2).mean()/((y**2).mean()+1e-9));v[a:b]=y*(1.12 if i!=12 else 1.3)
    ir=rng.standard_normal(int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR/.17);ir=flt(ir,350,4200);ir/=np.sqrt((ir**2).sum())
    for i in(25,26):
        a,b=[int(q*SR) for q in L[i]];x=np.zeros(min(len(v)-a,b-a+int(.6*SR)));x[:b-a]=v[a:b];w=fftconvolve(x,ir)[:len(x)];e=np.minimum(1,np.arange(len(x))[::-1]/(.25*SR));v[a:a+len(x)]+=w*.30*e
    return v
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.sin(np.pi*x/d)**.8;f(nz(y),t,g,p,.25)
def rockS(a,z,ph,g=.12,p=-.2):
    k=int(np.ceil((a-ph)/1.083))
    while ph+k*1.083<z:t=ph+k*1.083;creak(t,g*(1 if k%2 else .75),p,2 if k%2 else -1);f(fx('Items/Toys/card_tube_bonk.ogg',-12,None,900),t+.40,g*.5,p,.2);k+=1
# the whole street at three
hush(0,6.2,.05);crick(0,2.3,.03);loop(WOM,0,4.75,-1.2,.17,1,.05,.3,.4);loop(WOM,4.6,6.05,-1.2,.08,1,.2,.4,.4);crk(2.35,6.1,.04);f(whoosh(1.7,-3,4200),.55,.30,0,.3);f(whoosh(.6,3,6000),2.05,.26,0,.2);cloth(2.45,.14);shim(2.32,.08,3);tt(3.0,6.0,.5,.06)
# my brother
whip(6.06,.2,.30);chirp(6.4,.05,.5);laugh(6.3,.09,9,1.2,0);[bounce(t,.12,2) for t in(6.6,7.3,8.0)];pop(7.36,.18,5);shim(7.4,.09,3);cloth(8.45,.12);crick(8.4,11.8,.02);cloth(10.5,.20);squeak(10.6,.04);sob(10.9,.06,8);creak(10.55,.08,.3)
f(whoosh(.5,-2,4200),11.75,.18,0,.2);step(12.0,.12);click(12.55,.35,2);shim(12.8,.12,3);cloth(12.2,.10);pop(14.5,.10,4);click(16.36,.30,3);crk(16.4,18.6,.03);pop(17.5,.18,5);[sob(t,.16,8+i%2) for i,t in enumerate((17.55,17.95,18.3))]
# every night: the clock, then the box
for a,on in((18.7,21.54),(36.3,37.88),(49.75,50.88),(61.41,62.29)):
    f(whoosh(.45,-4,3000),a-.10,.20,0,.2);bong(a+.02,.34);tt(a+.3,on,.5,.12);crick(a,on,.018);burstc(on,.42);rise(on-.35,.4,.03)
crk(21.6,29.9,.035);loop(WOM,21.54,25.3,21.54,.17,1,.02,.3);gasp(22.7,.10,6);cloth(22.9,.10);loop(WOM,29.7,30.6,29.7,.08,1,.02,.7);cloth(29.75,.26);walk(29.95,31.6,.135,.20,1);gasp(30.3,.10,5);gasp(31.1,.10,4)
click(31.72,.22,-4);[snor(t,.17) for t in(31.95,33.0)];crick(31.7,33.8,.015);cloth(33.85,.24);creak(34.0,.08,.2);loop(WOM,33.8,35.45,33.5,.15,1,.05,.25);crk(33.8,35.45,.04);click(35.46,.40,-3);f(grain(.09,900,4200,.02),35.46,.16,0,.1);hush(35.4,36.3,.03);gasp(35.6,.08,5)
loop(WOM,37.88,38.9,37.88,.20,1,.02,.3);loop(WOM,38.7,40.6,37.88,.08,1,.2,.1);loop(WOM,40.55,41.97,37.88,.11,1,.1,.012);crk(37.9,44.4,.04);cloth(39.4,.24);sob(39.9,.05,7);click(41.98,.22,-6);hush(41.9,46.8,.035);rise(43.2,1.1,.03)
crk(44.35,46.6,.07);gasp(44.9,.08,6);cloth(46.95,.20);thud(47.3,.16,0);[f(CL[i%5],t,.025,.1,.1) for i,t in enumerate(np.arange(47.4,48.1,.07))];crick(48.1,48.8,.02);[chirp(t,.07,.5) for t in(48.8,49.1,49.45)]
loop(WOM,50.88,52.3,50.88,.14,1,.02,.2);crk(50.9,52.3,.04);cloth(51.9,.24);whip(52.28,-.3,.32);walk(52.3,53.35,.125,.15,1);click(53.4,.42,-4);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),53.42,.36,.2,.25);thud(53.72,.28,0);gasp(53.75,.14,6)
hush(53.4,61.4,.035);crick(53.6,61.4,.012);shim(56.2,.05,3);rockS(57.0,61.3,57.0,.21,-.1);gasp(57.5,.10,6);sob(60.0,.04,7)
cloth(63.1,.16);creak(63.3,.13,.4);creak(64.0,.11,.4,3);click(64.45,.26,-5);f(whoosh(.4,-5,2400),64.8,.12,0,.2);hush(64.8,71,.04);loop(WOM,66.51,67.55,62.29,.17,1,.03,.05);crk(66.5,67.5,.05);tt(66.6,67.5,.5,.10)
loop(WOM,67.6,70.9,62.29,.11,0,.8,.3,.6);rockS(67.65,70.95,67.65,.20,-.2);[thud(t,.10,-6) for t in(69.85,69.98,70.45,70.58)];gasp(70.1,.13,6)
# my aunt
shim(71.55,.15,2);rise(70.5,.5,.03);loop(WOM,70.9,72.1,62.29,.08,0,.1,.3,.6);rockS(71.1,72.1,67.65,.10);f(whoosh(.7,1,5000),72.0,.16,0,.3);tt(72.3,73.9,.5,.04);loop(WOM,74.0,78.1,62.29,.21,0,.3,.5,.6);rockS(74.0,79.0,67.65,.12);[cloth(t,.05) for t in(74.8,76.3,77.8)]
creak(78.6,.14);cloth(78.5,.12);sob(81.15,.05,4);creak(82.4,.14,.5);walk(82.4,83.0,.3,.10);cloth(83.9,.08);sob(87.5,.07,5);pop(85.95,.14,1);crick(78,89.4,.012)
# the secret
whip(89.45,.2,.24);thud(90.42,.42,-3);f(fx('k:glass_001.wav',-4,None,7000),90.42,.16,0,.5);clk_(91.7,96.8,.6,.09);f(whoosh(.9,1,5200),92.2,.16,.2,.3);shim(92.9,.08,2);cloth(93.2,.08);sob(94.0,.05,4);cloth(95.1,.16);click(95.55,.14,-4)
chirp(97.0,.06,.5);chirp(98.2,.05,.4);[sob(t,.10,4) for t in(99.95,100.45,100.9)]
f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),101.3,.28,.2,.2);click(101.28,.3,-5);[step(t,.10,-3,.2,i) for i,t in enumerate((101.9,102.3,102.7,103.1))];cloth(103.6,.20);crick(101.2,116.1,.014);sob(105.6,.07,4);sob(106.45,.08,4);sob(107.95,.06,4)
# once, over and back
creak(109.58,.26,0,-1);f(fx('Items/Toys/card_tube_bonk.ogg',-12,None,900),109.95,.12,0,.2);creak(110.42,.22,0,2);f(fx('Items/Toys/card_tube_bonk.ogg',-12,None,900),111.0,.10,0,.2);gasp(109.8,.10,4);hush(108,112,.035)
f(whoosh(1.5,-1,4200),111.9,.18,0,.4);[shim(t,.06,2+i%2) for i,t in enumerate((112.6,113.4,114.2))];f(whoosh(1.1,2,6000),114.4,.20,0,.4)
crowd(116.2,118.1,.03,4);laugh(116.3,.12,8,1.4,-.2);laugh(117.2,.10,9,1.2,.2);laugh(116.8,.07,3,1.1,.1,'2');f(whoosh(.7,0,5200),118.0,.16,0,.3);[shim(118.38+i*.22,.07,2+i%2) for i in range(3)]
# a week later
f(whoosh(.45,-4,3000),119.48,.22,0,.2);bong(119.62,.30);tt(119.9,123.5,.5,.12);crick(119.6,123.4,.018)
burstc(123.50,.62);crk(123.55,124.35,.15);[f(grain(.05,900,5200,.010),t,.26,.1,.1) for t in(123.72,123.80,123.95,124.02,124.2)];crk(124.35,139.9,.04);cloth(125.8,.10)
loop(MAN,130.2,135.05,130.2,.19,1,.05,.25);gasp(129.0,.09,5);cloth(128.9,.08);pop(131.72,.16,-3);thud(131.76,.18,-4);gasp(132.95,.16,6);cloth(133.0,.16);whip(133.36,.3,.30);[snor(t,.20) for t in(133.55,)];gasp(135.12,.18,6)
