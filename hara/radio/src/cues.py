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

# ================= the radio
Z=Bus(D)# what the story turns on: the song where nobody else is singing. at the level it is written here
def rad(x,k=1.):# a small loudspeaker behind cloth
    y=flt(flt(x,330,None,3),None,3300,3);y=np.tanh(y/np.abs(y).max()*2.6)/1.0;y=y+.35*flt(y,900,2000);return y*(np.sqrt((x**2).mean())/np.sqrt((y**2).mean()))*k
def sng(t,i,a=0,z=None,g=.2,lo=None,pan=0,rv=.5,fi=.02,fo=.1,shape=None,rd=1):
    x=sf.read('voice/%02d.wav'%i)[0];x=x[int(a*SR):int(z*SR) if z else None].copy();r=np.sqrt((x[np.abs(x)>.01]**2).mean());x*=.14/r
    if rd:x=rad(x)
    if lo:x=flt(x,None,lo,3)
    q=np.arange(len(x))/SR;x*=np.minimum(1,q/fi)*np.minimum(1,(q[-1]-q)/fo)
    if shape:x*=np.interp(q,*shape)
    Z.add(x,R(t),g,pan,rv)
def crk(a,z,g=.05,p=0):# dust on the line
    x=T(z-a);n=len(x);y=flt(rng.standard_normal(n),700,4200)*(.55+.45*np.sin(TA*.6*x+a))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.03)+.5*np.sin(TA*100*x)*np.minimum(1,x/.1)*np.minimum(1,(x[-1]-x)/.03);f(nz(y),a,g,p,.1);t=a
    while t<z:f(grain(.012,1200,7000,.0015),t,g*(1+3*rng.random()**2),p+rng.random()*.4-.2,.1);t+=.03+.22*rng.random()
def stat(a,z,g=.2):# between two stations
    x=T(z-a);n=len(x);y=flt(rng.standard_normal(n),500,5200)*(.35+.65*np.abs(np.sin(TA*2.7*x)*np.sin(TA*5.1*x+1)))*np.minimum(1,x/.02)*np.minimum(1,(x[-1]-x)/.05);f(nz(y),a,g,0,.1)
    w=900+700*np.sin(TA*.8*x+.6)+260*np.sin(TA*2.3*x);f(np.sin(np.cumsum(w)/SR*TA)*np.minimum(1,x/.1)*np.minimum(1,(x[-1]-x)/.1)*(.5+.5*np.sin(TA*1.3*x)),a,g*.16,.1,.2);[f(grain(.03,900,6000,.004),a+rng.random()*(z-a),g*1.1,0,.1) for _ in range(int(14*(z-a)))]
def box(a,z,g=.1,lo=None):# a music box inside that loudspeaker
    t=a
    while t<z:
        for m,d,_ in TN:
            if m and t<z:x=T(1.3);q=440*2**(((m-12 if m==67 else m)+12-69)/12);y=(np.sin(TA*q*x)+.4*np.sin(TA*q*2.98*x)*np.exp(-x*7))*np.exp(-x*3.4)*np.minimum(1,x/.002);y=rad(y);Z.add(nz(flt(y,None,lo) if lo else y),R(t),g*np.interp(t,[a,z],[.45,1]),0,.3)
            t+=d*.9
bare=lambda t,g=.12,p=0:(thud(t,g*1.2,-3),f(grain(.05,300,1500,.012),t,g*.5,p,.2))
# the hook
wind(0,2.3,.14);crick(0,2.2,.012);f(whoosh(2.3,-6,1900),.15,.34,0,.4);f(whoosh(.7,0,4200),1.68,.30,0,.3);box(.9,S(1)-.25,.050);crk(2.15,S(1)-.1,.035);thud(A(0,6)-.05,.34,-6);bong(A(0,6)-.03,.16,-2);tt(A(0,6)+.4,S(1)-.1,.5,.10)
cloth(S(1)-.06,.12);crk(A(1,3)-.15,E(1)+.6,.05);thud(A(1,3)-.03,.55,-8);hb(S(1),S(2)-.3,.24,.34);stat(A(1,2)-.2,A(1,3)-.02,.10)
[paper(S(2)-.05+i*.30,.13,(-1)**i*.2,-2) for i in range(4)];[click(A(2,3)-.12+i*.16,.24,-3+i%2) for i in range(5)];f(grain(.35,200,1600,.12),A(2,3)+.02,.14,0,.2)
# last night
wind(S(3)-.3,S(4),.10);breath(S(3),.05,-.3,.8);thud(A(3,2)-.14,.30,-6);tt(A(3,2)-.05,ON-.1,.5,.20);click(ON,.55,-5);powerup(ON+.02,.34);crk(ON+.32,S(4)-.1,.05)
stat(S(4)-.14,S(5)-.2,.24);thud(S(4)-.12,.30,-6);crk(S(5)-.2,PL,.028);cloth(S(5)+.05,.12);gasp(S(5)+.35,.09,5);[bare(A(5,1)-.05+i*.42,.12,.08*(-1)**i) for i in range(5)];hb(S(5),S(6),.18,.24)
bong(S(6)-.05,.15,-2);creak(A(6,2)-.3,.10,-.3);hb(A(6,4),S(9)-.05,.22,.42,74,88);gasp(S(7)-.05,.22,6);slide(S(8)-.05,58,66,.55,.05);stat(S(8)-.1,S(8)+.45,.09)
bong(S(9)-.04,.24,-5);thud(S(9)-.10,.75,-9);gasp(S(9)+.24,.22,7);hb(S(9)+.3,S(10),.24,.36,92,112);tt(A(9,4)-.15,A(9,6)-.15,.5,.22);[bare(A(9,6)+i*.5,.12,-.3) for i in range(5)]
runS(S(10)-.1,A(10,2)-.15,.17,.17,-.2,-3);cloth(A(10,2)-.05,.2);[scr(A(10,2)+.15+i*.2,A(10,2)+.28+i*.2,.10) for i in range(2)]
click(PL,.8,-4);pop(PL+.01,.42,-3);[f(grain(.04,1800,9000,.006),PL+.01+i*.03,.30*(1-i/5),.2*(-1)**i,.2) for i in range(5)];powerdn(PL+.03,.42)
# nothing. then the song is still there
sng(X1,9,0,4.62,.62,rv=.35,fi=.03,fo=.35,shape=([0,1.85,2.02,2.9,3.1,4.6],[1.15,1.15,.20,.20,.52,.36]));thud(X1+.02,.80,-9);gasp(X1+.30,.26,7);hb(X1+.4,S(13),.34,.36,104,112);clk_(E(13)+.1,S(16),.5,.035)
hb(S(13),S(16),.26,.24,96,84);cloth(A(13,1),.10);bare(S(14)+.2,.10);[bare(S(15)-.05+i*.45,.13,.08*(-1)**i) for i in range(4)];wind(S(14),S(17),.10)
sng(S(15)-.25,6,0,None,.34,lo=820,rv=.9,rd=0,fi=.5,fo=.2,shape=([0,2,5,9.5],[.35,.5,.62,.75]))
door(A(16,2)+.1,E(16)+.70,.20,.3);hb(S(16),S(20)-.1,.22,.32,80,92);creak(S(17)+.2,.10,-.1,-2);breath(S(18)+.1,.05,0,.7)
thud(S(20)-.12,.50,-8);bong(S(20)-.03,.13,-2);hb(S(20)+.2,S(21)-.1,.20,.28,92,108);gasp(A(20,2)+.2,.18,6)
sng(E(20)+.12,6,4.70,None,.30,lo=1500,rd=0,rv=.5,fo=.8,shape=([0,2.5,4.0,5.0],[.9,.55,.30,.0]))
runS(S(21)-.05,A(21,2)-.1,.17,.15,.2,-3);cloth(A(21,2)-.05,.34);thud(A(21,2)+.02,.30,-3);cloth(A(22,1)-.05,.16);hb(A(21,2),S(24)-.1,.26,.12,100,72);crick(S(24)-.2,S(25)-.2,.014);breath(S(24)+.2,.06,-.1,.7);breath(A(24,1)+.3,.05,.1,.7)
# morning
chirp(S(25)-.2,.12,.5);chirp(S(25)+.5,.09,-.4);chirp(A(25,2),.08,.2);[clink(S(25)+.1+i*.55,.06,(0,4,2,7)[i],.4*(-1)**i) for i in range(4)];sip(S(26)-.05,.10,2)
gasp(A(26,0)+.12,.16,5);slide(DR0,84,60,.60,.10);smash(HIT,.62);hush(HIT+.6,S(28),.03);[clink(HIT+.5+i*.13,.05*(1-.2*i),9+i,.3) for i in range(4)];cloth(S(27)-.05,.14);pop(A(27,5)-.05,.12,5)
[pop(t,.18,2+3*i) for i,t in enumerate((S(28)+.06,A(28,2)-.02,A(28,3)+.10))];stat(S(28)+.08,S(28)+.40,.06);click(A(28,2)+.02,.3,-4)
hush(S(29)-.1,A(29,3),.03);tt(S(29),A(29,3)-.3,.5,.08);laugh(A(29,3)-.05,.12,2,1.3,.1);sob(A(29,4)-.1,.12,5);sob(A(29,4)+.55,.10,6)
paper(S(30)-.10,.24,0,-2);shim(A(30,1)-.1,.10,3);f(whoosh(.7,2,5200),S(31)-.35,.20,0,.4);crk(S(31),S(33)-.2,.022);click(S(31)+.05,.2,-2);f(whoosh(1.0,-1,3000),S(32)-.3,.24,0,.4);crick(S(32)-.1,S(33)-.2,.012);[breath(A(32,3)-.1+i*.8,.05,.3*(-1)**i,.6) for i in range(3)];[pop(A(31,5+i)-.05,.13,5+3*i) for i in range(2)]
crk(S(33)-.15,S(34)-.1,.045);click(S(34)-.12,.3,-4);sng(S(33)+.1,6,0,1.75,.12,rv=.6,fo=.4);f(whoosh(.8,3,7000),A(34,2)-.35,.26,0,.5);shim(A(34,2)-.05,.16,4)
cloth(S(35)-.05,.12);pop(A(35,1)-.03,.14,4);thud(A(35,3)-.03,.24,-3);laugh(S(36)-.05,.13,3,1.5,.1);[pop(t-.04,.18,q) for t,q in((A(36,8),6),(A(36,10),9))];crk(A(36,4)-.1,E(36)+.2,.02);boing(A(36,8)-.03,.10,6,.4)
[(step(S(37)-.05+i*.45,.18,-3,.05,i),creak(S(37)+.1+i*.45,.05,.1,2)) for i in range(4)];thud(A(37,3)-.20,.42,-1);creak(A(37,3)-.15,.12,.1);[pop(A(37,3)+.12+i*.18,.08,-4+i) for i in range(2)]
crick(S(38)-.2,X3-.1,.014);cloth(S(38)+.2,.16);shim(S(39)-.1,.09,4);laugh(A(40,1),.09,5,1.6,.4);cloth(S(41),.10);breath(A(41,1),.05,0,.7)
# three o'clock
wind(X3,S(45),.12);sng(X3,6,0,None,.60,lo=1100,rv=1.1,fi=.25,fo=.5,shape=([0,1.6,4.0,9.5],[.42,.34,.40,.60]))
thud(S(42)-.03,.40,-7);bong(S(42)-.02,.17,-5);tt(S(42)+.1,S(43),.5,.14);gasp(S(43)+.10,.14,6);cloth(S(43)+.25,.14);hb(S(43),S(46),.20,.28,74,86);[bare(S(44)-.05+i*.5,.13,.08*(-1)**i) for i in range(5)]
door(A(45,2)-.1,E(45)+.85,.18,.3);sng(X3+9.55,6,0,6.4,.40,rv=.6,lo=2600,fi=.1,fo=.5,shape=([0,3,6.4],[.52,.44,.40]))
f(whoosh(.6,-2,3000),A(46,3)-.32,.26,0,.3);thud(A(46,3)-.04,.62,-8);click(A(46,3)-.02,.22,-6);hb(S(46),S(48)-.1,.24,.32,86,96);gasp(S(47)-.04,.16,6)
bong(S(48)-.04,.20,-5);thud(S(48)-.03,.42,-8);hb(S(48)+.4,S(49)-.1,.22,.42,92,112);breath(A(48,3)+.5,.07,-.3,.8)
thud(S(49)-.36,.42,-9);gasp(E(49)+.05,.16,7);hb(E(49)+.1,DRK,.24,.34,104,126);creak(S(50)+.6,.13,-.2,-4)
sng(E(49)+.10,48,0,None,.40,rv=.6,rd=0,lo=3800,fo=.05,shape=([0,.25,.4,3.6,3.9,5.3],[.5,.4,.28,.30,.18,.18]))
# the radio comes on by itself
click(LIT,.42,-5);powerup(LIT+.02,.24);crk(LIT+.1,DRK,.040);buzz(LIT,LIT+.32,.10);f(whoosh(.5,-3,3000),LIT+.02,.22,.3,.3)
[(buzz(t,t+.10,.10),click(t,.20,-2)) for t in(A(52,1)+.09,)]
click(DRK,.50,-6);powerdn(DRK+.01,.26)
# she looks at you
sng(DRK+.10,48,2.10+.0,2.10+OPN-DRK-.10,.18,rv=.5,rd=0,fi=.05,fo=.01)
thud(OPN,1.0,-9);thud(OPN+.015,.7,-3);kn(OPN,.45,-5,.4);gasp(OPN+.02,.30,7);f(grain(.5,2500,9000,.12),OPN,.20,0,.5);thud(OPN+.42,.55,-9)
