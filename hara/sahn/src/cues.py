def grain(d,lo,hi,k):n=int(d*SR);return nz(flt(rng.standard_normal(n),lo,hi)*np.exp(-np.arange(n)/SR/k))
def coals(a,z,g=.05):# embers: tiny ticks over a low breath
    x=T(z-a);y=flt(rng.standard_normal(len(x)),90,480)*(.6+.4*np.sin(TA*.7*x))*np.minimum(1,x/.2)*np.minimum(1,(x[-1]-x)/.2);f(nz(y),a,g*.45,0,.1);t=a
    while t<z:f(grain(.02,1200+2500*rng.random(),7500,.0022),t,g*(.4+1.4*rng.random()**2),rng.random()*.8-.4,.15);t+=.03+.17*rng.random()
def steamy(a,z,g=.06):x=T(z-a);y=flt(rng.standard_normal(len(x)),1800,7500)*np.abs(np.sin(np.pi*x/x[-1]))**.7;f(nz(y),a,g,.1,.3)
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
    d=.85;x=T(d);w=flt(rng.standard_normal(len(x)),110,1500)*np.maximum(0,np.sin(TA*(27+5*x)*x))**1.5*np.abs(np.sin(np.pi*x/d))**.7;f(nz(w),t,g,-.1,.15);x=T(.55);f(nz(flt(rng.standard_normal(len(x)),700,3800)*np.sin(np.pi*x/.55)),t+1.0,g*.28,-.1,.2)
knock=lambda t,g=.5:(f(fx('Items/Toys/card_tube_bonk.ogg',-4,None,3000),t,g,.1,.25),thud(t,g*.5,5))
smack=lambda t,g=.25:(pop(t,g,7),squeak(t-.10,g*.18))
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.abs(np.sin(np.pi*x/d))**.8;f(nz(y),t,g,p,.25)
def kn(t,g=1.,s=0,rv=.35,rat=0,lo=None):
    f(fx('p:LogDrumLo_MedM_v3_rr%d*'%(1+int(t*37)%2) if 0 else 'p:LogDrumLo_MedM_v2_rr%d*'%(1+int(t*37)%2),-5+s,None,3000,z=.3,fade=.2),t,.6*g,0,rv);f(fx('p:BDrumNewhit_v3_rr1*',9+s,None,1500,z=.22,fade=.12),t,.62*g,0,rv);f(fx('Effects/Footsteps/largethud.ogg',6+s,None,3200,z=.3,fade=.15),t,.55*g,0,rv);f(fx('p:Claves1_Hit_v1_rr1*',-14+s,None,2600,z=.12,fade=.06),t+.004,.42*g,.05,rv*.8)
    if rat:f(fx('p:Ratchet1-Fast*',-3,600,5200,z=.16,fade=.08),t+.03,.12*rat,.2,.2);f(fx('k:switch_002.wav',-6),t+.05,.18*rat,.2,.2)
def wind(a,z,g=.3):
    for i,x in enumerate(np.arange(a,z,.45)):
        q=.6+.4*np.sin(i*1.7);f(whoosh(1.2,-6+3*np.sin(i*1.1),2600),x,g*q,.6*np.sin(i*.9),.3)
def bolt(t,g=.4):click(t,g,-5);f(fx('p:Ratchet1-Fast*',-6,None,4200,z=.22,fade=.08),t+.03,g*.5,.1,.3);click(t+.22,g*1.1,-8)
def far(a,z,x,g):pass
def heartS(a,z,g=.35):
    t=a
    while t<z:u=.55+.45*(t-a)/(z-a);thud(t,g*u,-9);thud(t+.24,g*.6*u,-8);t+=.69
def powerdn(t,g=.3):# the mains going: a hum that sinks, and a clack
    click(t,g*1.2,-6);x=T(.7);ph=np.cumsum(100*2**(-1.6*x/.7))/SR*TA;f(nz(sum(np.sin(h*ph)/h for h in(1,2,3,5)))*np.exp(-x*4),t,g*.5,0,.2)
def powerup(t,g=.3):click(t,g*1.3,-3);x=T(.9);ph=np.cumsum(50*2**(1.0*np.minimum(1,x/.35)))/SR*TA;f(nz(sum(np.sin(h*ph)/h for h in(1,2,3,5)))*np.minimum(1,x/.1)*np.exp(-np.maximum(0,x-.3)*5),t,g*.42,0,.2)
def matchS(t,g=.3):x=T(.55);f(nz(flt(rng.standard_normal(len(x)),1500,8500)*np.where(x<.16,.55*(x/.16),np.exp(-(x-.16)*7))),t,g,.1,.15)
def flameS(a,z,g=.02):coals(a,z,g)
night=lambda a,z,w=.10,k=.10:(wind(a,z,w),clk_(np.ceil(a*2)/2,z,.5,k))
def clkin(i,on,g=.30,k=.17):# the wall clock, close: the cut, one stroke, its tick
    t=S(i)-.15;f(whoosh(.4,-4,3000),t-.06,.20,0,.2);bong(t+.05,g,-2);tt(t+.35,on,.5,k)
WB=Bus(D)
tread=lambda t,g=.4,p=0:(thud(t,g,-10),f(fx('Effects/Footsteps/largethud.ogg',-6,None,1500),t,g*.5,p,.7),scr(t+.32,t+.62,g*.045))
def fogS(a,z,g=.10,p=0):# the fog itself: a slow breath with no throat, wide
    x=T(z-a);n=len(x)
    for s in(-1,1):y=flt(rng.standard_normal(n),160,1500)*(.55+.45*np.sin(TA*(.33+.05*s)*x+s))*np.minimum(1,x/.5)*np.minimum(1,(x[-1]-x)/.4);f(nz(y),a,g,.7*s+p,.4)
def lampoff(t,g=.6):# a snap of current, a fizz, the filament ringing, a hum that sinks
    click(t,g,-2);f(grain(.10,1800,9000,.02),t,g*.55,.1,.35);[f(grain(.03,2500,9000,.006),t+.05+i*.045+.02*(i%2),g*.22*(1-i/7),.3*(-1)**i,.3) for i in range(6)];f(fx('k:glass_001.wav',7,None,8000),t+.02,g*.22,.1,.5);powerdn(t+.01,g*.55)
def buzz(a,z,g=.05):# it is about to go
    x=T(z-a);y=sum(np.sin(TA*100*h*x)/h for h in(1,2,3,5,7))*(np.sin(TA*13*x)>-.2)*np.minimum(1,x/.03);f(nz(flt(y,90,3500)),a,g,.1,.2)
def ice(a,z,g=.06):# frost creeping
    t=a
    while t<z:f(grain(.03,3500,10500,.004),t,g*(.3+rng.random()),rng.random()-.5,.3);t+=.03+.06*rng.random()
    f(fx('k:glass_001.wav',14,None,10000),a+.1,g*.8,.2,.6);f(fx('k:glass_001.wav',19,None,10000),(a+z)/2,g*.6,-.3,.6)
def runS(a,z,d=.20,g=.20,p=0,s=-2):[step(t,g*(1 if i%2 else .8),s+(i%3),p+.12*(-1)**i,i) for i,t in enumerate(np.arange(a,z,d))]
def many(a,z,n0,n1,g=.16):# feet, more and more of them, none of them in step
    t=a
    while t<z:
        u=(t-a)/(z-a);step(t,g*(.45+.75*u)*(.7+.5*rng.random()),-7+int(rng.integers(0,4)),rng.random()*1.6-.8,int(rng.integers(4)));t+=1/((n0+(n1-n0)*u))*(.6+.8*rng.random())
def call(t,g=.16,p=0):x=T(1.1);y=flt(rng.standard_normal(len(x)),420,2600)*np.sin(np.pi*np.minimum(1,x/1.1))**2;f(nz(y),t,g,p,.7)
def spn(t,g=.3,p=.1,s=0):# a spoon on a china plate: a hard little tick, then the plate ringing by itself in the empty kitchen
    x=T(1.5);y=sum(a*np.sin(TA*q*2**(s/12)*x+i)*np.exp(-x*k) for i,(q,a,k) in enumerate(((1480,.55,5.5),(2310,1,4.2),(2342,.6,4.0),(3890,.55,7),(5240,.38,10),(7630,.22,16))))*np.minimum(1,x/.001);f(nz(y),t,g,p,.75);f(grain(.02,2500,9500,.002),t,g*.9,p,.2);f(grain(.05,500,1900,.008),t,g*.45,p,.3)
def door(a,z,g=.2,p=-.3):# hinges, slowly
    t=a;i=0
    while t<z:creak(t,g*(.7+.3*np.sin(i*2.1)),p,-2+(i*3)%5);t+=.27;i+=1
    x=T(z-a);u=x/x[-1];ph=np.cumsum(420+260*u+60*np.sin(TA*2.3*x))/SR*TA;y=(np.sin(ph)+.5*np.sin(2.01*ph)+.3*np.sin(3.02*ph))*(.5+.5*np.sign(np.sin(TA*(38+20*u)*x)))*np.abs(np.sin(np.pi*u))**.6;f(nz(flt(y,300,4200)),a,g*.28,p,.6)
def drag(a,z,g=.3,p=-.2):# four wooden legs over tiles
    x=T(z-a);n=len(x);ph=np.cumsum(88+22*np.sin(TA*1.7*x)+9*rng.standard_normal(n).cumsum()/np.sqrt(n))/SR%1;y=np.exp(-ph*7)-.14+.35*flt(rng.standard_normal(n),700,3600);y=flt(y,150,3400)*np.minimum(1,x/.03)*np.minimum(1,(x[-1]-x)/.05)*(.75+.25*np.sin(TA*6*x));f(nz(y),a,g,p,.45);thud(z,g*.8,0)
def breath(t,g=.10,p=0,d=1.0):# somebody else in the room
    x=T(d);y=flt(rng.standard_normal(len(x)),260,1500)*np.abs(np.sin(np.pi*x/d))**1.5;f(nz(y),t,g,p,.6);x=T(d*1.1);y=flt(rng.standard_normal(len(x)),180,950)*np.abs(np.sin(np.pi*x/x[-1]))**1.3;f(nz(y),t+d*1.05,g*.9,p,.6)
def six(t0,d,g=.13):[clink(t0+i*d,g,(0,2,4,5,7,9)[i],.5*(-1)**i) for i in range(6)]
# the hook
wind(0,1.4,.16);f(whoosh(1.5,-5,2200),.05,.34,0,.4);crick(0,1.4,.012);f(whoosh(.7,0,4200),A(0,4)-.40,.40,0,.3);six(A(0,5)+.02,.13);hush(1.6,S(2)-.2,.03)
thud(A(1,4)-.08,.30,-6);steamy(S(1),S(2)-.3,.03);heartS(A(1,3),S(2)-.3,.26);breath(E(1)-.55,.12,-.2,.5);thud(A(1,6)-.04,.42,-9)
# five
pop(S(2)-.02,.16,3);[(whip(A(2,k)-.04,(-1)**k*.3,.20),pop(A(2,k)+.02,.18,s)) for k,s in((2,5),(3,3),(4,0),(5,9),(7,2))];laugh(A(2,5)-.05,.07,8,.8,.2);pot=thud(A(2,3)+.1,.12,6);bounce(A(2,5)+.35,.08,3,.4)
cloth(S(3)-.1,.14);[clink(S(3)+.15+i*.21,.05,3+i) for i in range(4)];[clink(A(3,4)+i*.115,.15,(0,2,4,5,7,12)[i],.4*(-1)**i) for i in range(6)];spn(A(3,4)+.6,.16)
walk(S(4)-.1,S(4)+.9,.36,.12);pop(A(4,3)-.05,.14,6);cloth(S(5)-.1,.14);clink(E(5)+.05,.10,-2);creak(A(6,1)-.1,.08,.2);sob(A(6,2)+.1,.07,1);steamy(E(6),S(7)-.3,.05);thud(E(6)+.14,.22,-7)
# two in the morning
bong(S(7)-.26,.34,-2);bong(S(7)+.62,.26,-2);tt(S(7)+.1,A(7,2)-.2,.5,.17);f(whoosh(.5,-4,3000),S(7)-.42,.20,0,.3);gasp(A(7,2)-.1,.13,5);cloth(A(7,2),.20);clk_(np.ceil(S(8)*2)/2,K1[0]-.1,.5,.10);hush(S(7),S(10)-.1,.045);wind(S(8)-.2,S(9)-.1,.09)
[step(S(8)+.05+i*.46,.09,-5,0,i) for i in range(4)];creak(A(8,1)+.3,.09,.3);buzz(S(8),S(9)-.1,.018)
[spn(t,(.24,.24,.28,.85,.85,1.05)[i],.15) for i,t in enumerate(K1)];heartS(K1[2]+.1,S(10)-.15,.40);gasp(K1[5]+.10,.16,6);thud(K1[5]+.02,.34,-9)
chirp(S(10)-.1,.09,.5);chirp(S(10)+.8,.06,-.4);step(A(10,1)-.05,.10);clink(A(10,3)-.02,.10,-3);spn(A(10,4)-.03,.20,.1,-3);gasp(A(10,4)+.15,.09,5)
# the third night
wind(S(11)-.3,S(13)-.2,.14);clk_(np.ceil(S(11)*2)/2,S(12)-.2,.5,.12);cloth(S(11)+.1,.12);heartS(A(11,2),S(13)-.3,.30);[step(S(12)-.1+i*.24,.10,-4,.1,i) for i in range(5)];door(A(12,2)-.05,A(12,3)+.25,.10,.3);breath(E(12)+.1,.06,.3,.4)
bong(S(13)-.18,.44,-4);bong(S(13)+.60,.34,-4);tt(S(13)+.1,A(13,2)-.15,.5,.20);hush(S(13),S(16)-.2,.055);click(A(13,2)+.05,.26,-9);f(fx('p:Ratchet1-Slow*',-6,None,3200,z=.3,fade=.1),A(13,2)+.10,.12,-.3,.5)
door(DO,A(14,0)+.35,.30);heartS(DO,S(15)-.2,.46);gasp(E(13)+.66,.18,6);thud(E(13)+.62,.55,-7);wind(DO,S(15)-.2,.24);tread(S(14)-.06,.75,-.3);tread(A(14,1)+.05,.52,-.25);tread(A(14,2)-.04,.64,-.2);tread(A(14,2)+.62,.85,-.1);breath(E(14)+.1,.15,-.2,.8)
drag(A(15,0)+.05,A(15,1)+.45,.55);heartS(S(15)-.1,S(16)-.2,.48);creak(A(15,3)-.02,.26,-.1,-4);thud(A(15,3),.50,-8);spn(E(15)+.42,.60);breath(E(15)+.75,.11,.2,.6);gasp(E(15)+1.05,.08,6)
click(S(16)-.10,.34,-3);thud(S(16)-.08,.40,-3);[step(A(16,1)-.1+i*.34,.13,-5,.2,i) for i in range(3)];steamy(A(16,3),S(17),.06);thud(A(16,4)-.02,.20,5);cloth(A(16,5)-.08,.12);call(A(16,5),.09,.2);[call(A(17,k)-.05,.06,.2) for k in(0,3)];spn(E(17)+.12,.20);hush(S(17),S(18),.04)
gasp(S(18)-.06,.34,6);thud(S(18)-.05,.50,-3);whip(S(18)-.06,0,.28);heartS(S(18)+.2,A(19,3),.62);creak(S(19)-.05,.26,-.2,-6);whip(A(19,1)-.05,-.2,.34);thud(A(19,1)-.05,.70,-8);breath(A(19,1)+.10,.20,-.1,.4);fogS(S(19)-.1,A(19,3),.14)
runS(A(19,3)-.08,E(19)+.55,.15,.34,-.4,-6);thud(A(19,3)+.02,.55,-1);drag(A(19,3)-.05,A(19,3)+.12,.28);clink(A(19,3)+.05,.16,-4);thud(E(19)+.64,1.1,-2);f(fx('k:glass_001.wav',-7,None,7000),E(19)+.66,.16,-.4,.5);door(E(19)+.85,S(20)-.15,.13);wind(A(19,3),S(20)-.2,.24)
# the morning
chirp(S(20)-.15,.10,.5);chirp(S(20)+1.0,.07,-.4);[cloth(S(20)+.2+i*.45,.11) for i in range(4)];cloth(S(21)+.1,.10);tock(A(21,1)+.1,.16);tock(A(21,1)+.6,.16);tock(A(21,2)+.2,.12);sob(A(21,2)+.3,.07,0)
heartS(S(22)-.35,RV,.46);f(whoosh(.7,-5,1800)[::-1],RV-.55,.24,0,.4);whip(RV,0,.28);shim(RV,.16,3);thud(RV,.32,-2)
wind(S(23)-.3,A(23,6)-.15,.09);clk_(np.ceil(S(23)*2)/2,A(23,6)-.2,1.0,.12);shim(A(23,3)-.05,.05,2);chirp(A(23,6),.06,.5);cloth(A(23,7),.12)
cloth(S(24)-.1,.12);clink(A(24,3)-.02,.17,-2);steamy(A(24,2),S(25)-.2,.05);thud(A(24,3)-.02,.12,5);crick(S(25)-.1,S(26)-.2,.014);[step(S(25)+i*.52,.11,-7,.5-.25*i,i) for i in range(4)];creak(A(25,3),.09,-.2);cloth(A(25,5)-.05,.12);step(A(25,7),.10,-6)
sob(S(26)-.12,.14,4);sob(E(26)+.08,.12,4);[pop(A(26,1)+.1+i*.33,.05,12) for i in range(2)]
chirp(S(27)-.1,.08,.5);bounce(A(27,3),.07,3,.5);cloth(A(27,6)-.1,.12);laugh(A(27,7)-.05,.07,8,1.0,.3);walk(A(27,6),E(27),.24,.10);wind(S(28)-.1,S(29)-.4,.13);sob(E(28)+.2,.07,0)
# she knocks
[kn(A(29,1)+.22*i,.55,2,.2) for i in range(3)];walk(S(29)-.35,A(29,1)-.2,.3,.12);chirp(S(29)-.2,.06,.6);bolt(E(29)-.02,.16);creak(E(29)+.05,.16,-.1,2);pop(A(30,2)-.06,.14,7);cloth(A(30,6)-.1,.16);shim(A(30,6)-.05,.07,2);sob(E(30)+.2,.08,1)
# the supper
laugh(S(31)-.1,.12,3,1.4,-.2);laugh(S(31)+.7,.09,8,1.2,.3);[clink(S(31)+.1+i*.43,.09,(0,4,7,2,5)[i%5],.4*(-1)**i) for i in range(5)];crowd(S(31)-.2,STOP,.05,3)
laugh(A(32,1)-.05,.15,-1,1.2,-.2);laugh(A(32,1)+.35,.11,1,1.0,.2);laugh(A(32,4)-.05,.14,9,1.1,.1);pop(A(32,3)-.05,.14,8);cloth(A(32,3)-.1,.14)
[(clink(A(33,1)+i*.24,.10,i,.2),cloth(A(33,1)+i*.24,.09)) for i in range(6)];pop(A(33,5)-.04,.20,2);laugh(A(33,5)+.1,.13,2,1.0,0);six(A(34,0)-.05,.08,.10);whip(A(34,0)-.1,0,.14);pop(A(34,0)-.02,.18,5);pop(A(34,3)-.05,.20,9);laugh(A(34,3),.10,5,1.2,.2)
shim(S(35)-.1,.10,3);laugh(E(35)+.05,.17,3,1.3,-.2);laugh(E(35)+.3,.13,8,1.1,.3);clink(E(35)+.4,.12,4)
# and it stops
hush(STOP+.03,S(38),.05);thud(STOP+.02,.26,-9);gasp(STOP+.10,.16,6);wind(A(36,1),S(38)-.1,.13);bong(A(36,2)-.10,.44,-4);bong(A(36,2)+.72,.32,-4);tt(A(36,2)+.15,S(37)-.25,.5,.20)
[step(S(37)+i*.5,.09,-5,0,i) for i in range(4)];creak(A(37,1)+.2,.12,.3,-2);heartS(S(37),S(39)-.3,.40);buzz(S(37),S(38)-.1,.018)
[spn(t,(.24,.24,.28,.92,.95,1.15)[i],.15) for i,t in enumerate(K2)];gasp(K2[4]+.10,.15,6);heartS(E(38)+.1,S(39)-.2,.50)
[(step(S(39)-.05+i*.46,.10,-6,0,i),creak(S(39)+.05+i*.46,.09,.1,-4+i)) for i in range(5)];wind(S(39)-.2,S(41),.14);heartS(S(39)-.1,S(42)-.2,.42);door(S(40)-.26,S(40)+.6,.26,.3);door(A(40,1)+.2,S(41)-.1,.10,-.5);thud(A(40,1)-.06,.30,-8);steamy(A(40,1),S(43),.03)
for i in range(6):t=A(42,i)-.03;whip(t,.3*(-1)**i,.16);thud(t,.26+.05*i,-5-i%2);spn(t,.16,.2*(-1)**i,-5+i)
heartS(A(42,2),SV-.25,.52);f(whoosh(.55,-3,2600)[::-1],SV-.58,.34,0,.4)
thud(SV,1.0,-9);thud(SV+.02,.8,-2);bong(SV,.60,-9,3.2);kn(SV,.7,-5,.5);spn(SV+.02,.44);lampoff(SV+.10,.34);gasp(E(43)+.60,.24,6);heartS(SV+.55,S(44)-.1,.62)
heartS(S(44),CH7-.1,.46);hush(SV+.5,BLK-.02,.055);steamy(S(44)-.1,S(45),.03);breath(E(44)+.05,.10,.3,.55)
_t=SV+.02+1.5*np.pi/7.2
while _t<BLK-.15:# it goes on rocking by itself, at the same pace, to the very end
    if _t>S(44)-.4:
        on=any(S(i)-.03<_t<E(i)+.05 for i in range(44,48));spn(_t,(.17 if _t<S(45)-.3 else .28) if on else .85,.1)
    _t+=2*np.pi/7.2
drag(CH7,CH7+.50,1.0,0);thud(CH7+.02,.95,-9);gasp(CH7+.55,.14,7);creak(CH7+.5,.18,0,-5);lampoff(CH7+.06,.24)
thud(A(46,1)-.02,.66,-6);whip(A(46,1)-.03,.2,.24);gasp(A(46,1)+.12,.16,6);cloth(A(46,1)+.05,.2);heartS(A(46,2),BLK,.50);thud(BLK-.32,.34,-9)
