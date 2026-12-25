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
def ding(t,g=.4,p=0,s=0):# a message comes in: two clean notes and the table humming under it. always the same one
    for k,(q,d,a) in enumerate(((1174.7,.0,.8),(1760,.115,1))):
        x=T(1.1);y=sum(b*np.sin(TA*q*2**(s/12)*h*x)*np.exp(-x*e) for h,b,e in((1,1,5.2),(2,.34,8),(3.01,.20,12),(5.4,.10,24)))*np.minimum(1,x/.002);f(nz(y),t+d,g*a,p,.35)
def vib(t,d=.42,g=.16,p=0):x=T(d);y=np.sign(np.sin(TA*158*x))*.5+np.sin(TA*158*x);y=flt(y,120,1400)*np.minimum(1,x/.012)*np.minimum(1,(d-x)/.02)*(.75+.25*np.sin(TA*27*x));f(nz(y),t,g,p,.15)
def msgp(t,g=.13,p=0):x=T(.16);f(nz(np.sin(TA*np.cumsum(620+520*np.minimum(1,x/.05))/SR)*np.exp(-x*26)*np.minimum(1,x/.002)),t,g,p,.2)
def ring(t,g=.16,p=.1):# father's telephone, through a floor and a door
    for k,m in enumerate((76,79,83,79,76,83)):x=T(.30);q=440*2**((m-69)/12);f(nz((np.sin(TA*q*x)+.4*np.sin(TA*2*q*x)+.15*np.sin(TA*3*q*x))*np.exp(-x*9)*np.minimum(1,x/.003)),t+k*.115,g,p,.55)
    vib(t,.80,g*.55,p)
def shut(t,g=.3,s=0):click(t,g,3+s);f(grain(.05,900,6000,.010),t+.01,g*.7,0,.2);click(t+.07,g*.8,-2+s)# the old camera
def jin(t,g=.14,p=.2,n=7):# three small bells on a door
    for i in range(n):x=T(.7);q=(2637,3136,3520)[i%3]*(1+.01*np.sin(i*7));f(nz((np.sin(TA*q*x)+.5*np.sin(TA*q*2.76*x)*np.exp(-x*8))*np.exp(-x*9)),t+i*.075+.012*np.sin(i*5),g*(1-.09*i),p,.35)
def hb(a,z,g0,g1,bpm0=72,bpm1=84):# her heart. louder and faster with every picture
    t=a
    while t<z-.1:u=(t-a)/max(.01,z-a);g=(g0+(g1-g0)*u)*.68;thud(t,g,-9);thud(t+.21,g*.62,-7);t+=60/(bpm0+(bpm1-bpm0)*u)
# the hook
wind(0,3.0,.13);crick(0,3.2,.012);f(whoosh(2.4,-6,1900),.5,.26,0,.4)
ding(.40,.52);[ding(.40+d,.17*g,p,s) for d,g,p,s in((.10,1,-.7,0),(.17,.9,.6,0),(.26,.8,-.4,0),(.33,.7,.8,0),(.45,.55,.2,0),(.58,.4,-.8,0))];[vib(.52+i*.3,.22,.05,(-1)**i*.6) for i in range(3)];thud(.40,.30,-5)
f(whoosh(.6,-1,4200),2.75,.34,0,.3);vib(3.55,.42,.20);vib(4.02,.30,.16);vib(A(0,9),.4,.13);hush(3.2,S(2)-.2,.035);tt(A(0,8)-.05,S(1)-.2,.5,.12);thud(A(0,9)-.04,.34,-6)
cloth(S(1)-.05,.12);thud(A(1,1)-.04,.32,-6);whip(A(1,0)-.04,.2,.26);thud(A(1,2)-.04,.46,-8);hb(S(1),S(2)-.2,.22,.30)
tt(S(2)-.15,A(2,3)-.15,.30,.20);[(paper(A(2,3)-.10+i*.24,.22,(-1)**i*.2,i),thud(A(2,3)+.04+i*.24,.16,2-i)) for i in range(4)]
f(whoosh(.6,-3,3000),S(3)-.2,.26,-.3,.3);shut(S(3)-.12,.26);f(whoosh(.5,-1,3000),A(3,2)-.2,.28,.3,.3);shut(A(3,2)-.08,.28);f(whoosh(.8,1,3400),A(3,4)-.15,.34,0,.3);shut(A(3,4)-.08,.30);thud(E(3)+.05,.40,-7);hb(S(3),E(3)+.4,.24,.36,80,100)
# last night
wind(S(4)-.3,S(6),.08);clk_(np.ceil(S(4)*2)/2,A(4,3)-.1,.5,.09);[breath(S(4)-.2+i*1.9,.05,-.3,.8) for i in range(1)];ding(A(4,3)-.05,.44,.15);vib(A(4,3)+.08,.42,.20,.15);vib(A(4,3)+.62,.42,.18,.15);cloth(E(4)-.2,.14);tt(S(5)-.05,S(6)-.2,.5,.16);thud(S(5)-.05,.30,-6)
cloth(S(6)-.1,.16);msgp(A(6,3)-.05,.18);vib(A(6,3)-.02,.3,.14);pop(A(6,4)+.05,.12,5);whip(S(7)-.16,0,.18);shut(S(7)-.12,.20)
[(msgp(S(8)-.15+i*.17,.10,(-1)**i*.7)) for i in range(5)];crick(S(8)-.2,A(8,2),.012);gasp(A(8,1),.10,4);[(msgp(t,.20,q),pop(t+.02,.10,6)) for t,q in((A(8,2)-.10,-.2),(A(8,3)+.05,.2),(A(8,4)+.25,0))]
f(whoosh(.7,3,5200),S(9)+.2,.18,0,.2);cloth(S(9),.08);creak(A(10,1),.07,.1);f(whoosh(.35,2,4200),A(10,2)-.15,.22,.2,.2);cloth(A(10,3),.09)
hb(S(9),S(11),.20,.28);wind(S(11)-.2,E(11),.14);thud(A(11,1)-.05,.55,-8);gasp(E(11)+.16,.20,5);hb(E(11)+.1,S(12)-.15,.34,.38,84,90)
# every new minute rings
def minute(i,g):ding(S(i)-.06,g);vib(S(i)+.05,.40,.20);thud(S(i)-.05,.36,-6);tock(S(i)+.55,.12);tock(S(i)+1.05,.12)
minute(12,.42);hb(S(12)+.2,S(16)-.1,.28,.36,76,84);hush(S(12),S(16),.04);msgp(S(13)-.10,.12);shut(S(14)-.12,.24);step(A(14,3),.08,-6);creak(S(15)-.1,.12,.2);door(A(15,1)-.10,E(15)+.70,.26,.2);wind(S(15),S(16)-.1,.20);thud(A(15,1)-.05,.34,-8)
gasp(S(16)-.12,.12,5);[(msgp(A(16,k)-.06,.22),vib(A(16,k)-.03,.22,.12),thud(A(16,k)-.05,.28,-5)) for k in(3,4)];thud(S(17)-.04,.75,-9);thud(S(17)+.24,.42,-8);thud(A(17,1)+.55,.60,-9);thud(A(17,1)+.80,.34,-8)
minute(18,.44);hb(S(18)+.2,S(20)-.1,.34,.42,80,88);tt(S(18)+.4,S(19)-.1,.5,.14);msgp(S(19)-.16,.12);shut(A(19,1)-.06,.26);[tread(S(20)-.05+i*.40,.42+.05*i,-.3+.1*i) for i in range(5)];creak(S(20)+.3,.16,-.2,-4);creak(A(20,2)+.3,.18,.0,-2);wind(S(20)-.2,S(21),.14);gasp(A(20,3)+.2,.12,6);hb(S(20),S(21)-.1,.38,.44,86,94)
cloth(S(21)-.1,.10);click(S(21)+.2,.10,8);[f(nz(np.sin(TA*425*T(.55))*np.minimum(1,T(.55)/.01)*np.minimum(1,(T(.55)[-1]-T(.55))/.01)),t,.045,.25,.05) for t in(A(21,1)-.1,A(21,1)+.75)]
_r=A(21,3)-.05
while _r<E(21)+1.2:ring(_r,.13 if _r<A(21,5)-.2 else .24,.1);_r+=1.25
hb(S(21),S(22)-.15,.36,.44,84,92);wind(A(21,3),S(22)-.1,.12)
minute(22,.46);hb(S(22)+.2,FD-.05,.42,.62,88,112);msgp(S(23)-.12,.10);shut(S(23)-.12,.28);f(whoosh(1.0,-2,3200)[::-1],FD-1.0,.42,0,.3);thud(FD+.01,.55,-10);[tock(FD+.45+i*.5,.10) for i in range(2)]
thud(S(26)-.04,.80,-8);gasp(A(26,1)-.02,.26,6);whip(A(26,1)-.05,0,.22);hb(S(26),S(27)-.1,.50,.54,100,108);[gasp(S(27)-.05+i*.5,.10,2+i*3) for i in range(2)]
[(msgp(t,.21,(-1)**i*.35),vib(t+.02,.16,.11),thud(t,.16,-4)) for i,t in enumerate((A(27,3)-.10,A(27,4)+.02,A(27,5)-.05,A(27,6)+.05,E(27)+.10))];hb(S(27),S(28),.42,.50,100,108);cloth(S(28)-.1,.16);breath(S(28)+.1,.09,0,.4);breath(S(28)+1.1,.10,0,.4);hb(S(28),S(29)-.15,.50,.56,96,104);creak(A(28,3)+.3,.12,.5,-3)
minute(29,.48);tt(S(29)+.3,S(30)-.1,.5,.16);hb(S(29)+.2,S(31),.52,.60,100,110);msgp(S(30)-.14,.12);shut(A(30,1)-.06,.30);[tread(S(31)-.1+i*.42,.36,.4) for i in range(3)];step(E(31)+.1,.12,-7,.5);door(E(31)+.02,E(31)+.68,.28,.5);thud(E(31)+.06,.40,-7);cloth(E(31)+.66,.30);hb(S(31),S(32)-.15,.60,.68,108,118);breath(E(31)+.3,.12,.5,.5)
minute(32,.50);hb(S(32)+.2,S(34)-.1,.62,.72,112,124);breath(S(32)+.4,.12,0,.35);breath(S(33),.12,0,.35);vib(S(33)-.1,.4,.18);msgp(S(33)-.12,.14);shut(S(34)-.12,.36);thud(S(34)-.07,.58,-8);gasp(S(34)+.28,.18,7);hb(S(34)+.2,S(37)-.2,.60,.68,112,122);cloth(S(35)-.1,.14);breath(A(35,2),.11,0,.4)
f(whoosh(1.0,-3,2400),A(36,2)-.7,.30,.2,.3);thud(A(36,2)-.03,.42,-8);shut(A(36,2),.22);cloth(S(37)-.25,.16);hb(S(37)-.2,RV-.6,.62,.92,104,132);breath(A(37,2)+.3,.13,.5,.9);wind(A(37,1),RV,.16);creak(A(37,2)+1.2,.20,.5,-5);hush(S(36),S(41)-.1,.045)
f(whoosh(.7,-3,2600)[::-1],RV-.70,.42,.3,.4);thud(RV,.74,-9);thud(RV+.02,.40,-2);kn(RV,.36,-5,.5);gasp(RV+.32,.28,6);hb(RV+.5,S(39)-.1,.55,.40,110,96)
thud(S(39)-.05,.22,-4);pop(S(39)-.02,.12,3);snor(S(40)-.10,.13,3);snor(A(40,1)+.55,.12,3);click(A(40,3)-.02,.14,4);pop(A(40,4),.12,4);hb(S(40),A(40,1),.22,.12,80,72)
# everybody wakes
gasp(S(41)-.06,.40,9);squeak(S(41)-.02,.16);thud(S(41)-.03,.62,-4);[f(nz(np.sin(np.cumsum(880+520*np.sin(np.pi*T(.62)/.62)+30*np.sin(TA*7*T(.62)))/SR*TA)*np.hanning(len(T(.62)))),S(41)-.04,.10,q,.5) for q in(-.2,.2)];click(A(41,1)-.12,.3,-2);runS(A(41,1)-.08,E(41)+.05,.16,.24,-.2,-2);runS(A(41,1),E(41)+.05,.17,.18,.3,1)
gasp(S(42)-.1,.10,2);laugh(A(42,1)-.05,.20,-3,1.6,.1);laugh(A(42,1)+.55,.11,4,1.2,-.3);cloth(A(42,2)-.05,.26);thud(A(42,2)+.3,.16,3);snor(S(43)-.12,.16,4);[step(A(43,1)-.05+i*.30,.14,-1,.1*(-1)**i,i) for i in range(4)];laugh(S(43)+.1,.07,6,1.0,-.3)
bolt(S(44)-.12,.20);creak(S(44),.14,-.1);[step(S(44)+.1+i*.25,.13,-2,0,i) for i in range(3)];crick(S(44)-.1,A(44,3)-.1,.016);shut(A(44,2)+.06,.40);shim(A(44,2)+.1,.09,4);[step(A(44,3)-.05+i*.25,.12,-3,.3,i) for i in range(3)];creak(A(44,4)+.05,.12,0,2);cloth(A(44,4)+.05,.16);snor(A(44,6)-.1,.15,4)
whip(S(45)-.16,0,.20);shim(S(45)-.1,.13,3);pop(S(45)-.10,.24,2);cloth(A(45,2)-.1,.12);[click(A(45,3)+i*.12,.10,6+i) for i in range(3)];[cloth(A(45,4)+i*.4,.13) for i in range(3)];pop(A(45,4)+.02,.14,8);pop(A(45,4)+.22,.12,10);paper(A(45,8)-.12,.14);msgp(A(45,10)+.25,.22);shim(A(45,10)+.25,.14,3)
# morning
chirp(S(46)-.15,.12,.5);chirp(S(46)+.45,.09,-.4);chirp(S(46)+.9,.07,.2);[(msgp(t,.19,(-1)**i*.3),pop(t+.03,.15,3+i*2)) for i,t in enumerate((A(46,2)-.10,A(46,3)-.05,A(46,4)-.05,A(46,5)-.05,A(46,5)+.32,E(46)+.15))];laugh(A(46,3)-.05,.13,2,1.2,-.3);laugh(A(46,3)+.4,.11,8,1.2,.3);laugh(A(46,5),.09,-2,1.0,.1)
[f(fx('p:Ratchet1-Slow*',4,700,6000,z=.12,fade=.03),A(47,1)-.05+i*.16,.14,.1,.1) for i in range(3)];bolt(A(47,2)-.02,.42);shim(A(47,2)+.12,.08,4);[(squeak(A(47,5)-.05+i*.60,.07),step(A(47,5)+.28+i*.60,.18,0,.1)) for i in range(2)];thud(A(47,3),.14,4)
cloth(S(48)-.1,.10);jin(A(48,1)-.02,.20,.2,9);jin(A(48,3)+.05,.12,.2,6);pop(A(48,1)-.05,.14,6)
creak(A(49,1),.08,.1,3);thud(A(49,3)-.05,.24,2);f(fx('Effects/card_drag.ogg',-6,120,3000,z=.35,fade=.1),A(49,4)-.32,.30,0,.2);thud(A(49,4)-.04,.42,0);key(A(49,4)+.04,.46)
# it was the best sleep
crick(S(50)-.3,DG,.016);wind(S(50)-.4,DG,.06);cloth(A(50,1),.12);[breath(A(50,2)+i*1.7,.05,-.1,.7) for i in range(2)]
# 2:22
ding(DG,.62);vib(DG+.10,.45,.26);thud(DG,.40,-8);gasp(DG+.42,.13,5);vib(DG+.95,.40,.20);hush(DG+.05,BLK-.02,.045);tt(S(52)-.05,S(53)-.15,.5,.20);thud(S(52)-.05,.34,-7);vib(S(52)+.1,.4,.18);hb(S(52),S(55)-.15,.26,.36,70,80)
cloth(S(53)-.1,.10);msgp(A(53,1)-.05,.14);shut(S(54)-.12,.24);snor(A(54,1)-.05,.10,4);f(whoosh(.35,1,4000),A(54,3)-.2,.20,.3,.2);jin(A(54,3),.045,.4,2)
ding(S(55)-.06,.60);vib(S(55)+.06,.42,.24);thud(S(55)-.05,.44,-7);hb(S(55)+.2,S(57)-.1,.42,.60,84,104);msgp(S(56)-.12,.12);f(whoosh(.8,-3,2600)[::-1],S(57)-.86,.28,0,.3);shut(S(57)-.12,.40);thud(S(57)-.06,.62,-9);gasp(S(57)+.30,.16,7)
hb(S(57)+.25,E(59),.52,.70,96,112);breath(S(58)+.2,.06,-.3,.6);shut(A(58,3)-.05,.20);wind(S(58),BLK-.02,.10);breath(E(59)+.35,.20,-.55,.75);creak(E(59)+.9,.16,-.5,-5);hb(E(59)+.05,BLK-.10,.72,1.0,112,138);cloth(E(59)+.8,.12);f(whoosh(.9,-4,2400)[::-1],BLK-.92,.36,-.2,.3)
