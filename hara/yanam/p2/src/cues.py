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
# ================= this film
BP=Bus(D)
def beep(t,g,lo=1500,rv=1.0,p=.25):# (a machine, somewhere. nobody in the film ever says what it is)
    x=T(.16);y=(np.sin(TA*988*x)+.25*np.sin(TA*1976*x))*np.minimum(1,x/.006)*np.minimum(1,(.16-x)/.03);BP.add(flt(y,300,lo,2),R(t),g,p,rv)
def sea(a,z,g=.2,p0=-.3,p1=.3,sw=.9,hi=2600):# waves: low body, and foam that comes and goes
    x=T(z-a);n=len(x);e=np.minimum(1,x/.25)*np.minimum(1,(x[-1]-x)/.25);q=.5+.5*np.sin(TA*x/sw/2.2-1.2)
    for s,p in((0,p0),(1.3,p1)):q=.5+.5*np.sin(TA*x/sw/2.2-1.2+s);y=flt(rng.standard_normal(n),45,420)*(.6+.4*q)*1.9+flt(rng.standard_normal(n),500,hi)*(.15+.85*q**1.6);f(nz(y*e),a,g,p,.25)
def splash(t,g=.4,p=0,d=.7):
    x=T(d);y=flt(rng.standard_normal(len(x)),350,6500)*np.minimum(1,x/.008)*np.exp(-x*5.5);f(nz(y),t,g,p,.3);pour(t+.12,t+.12+d*.8,g*.30,p);thud(t,g*.4,-6)
def drop(t,g=.12,s=0,p=0):x=T(.14);f(nz(np.sin(TA*np.cumsum((760+1500*x/.14)*2**(s/12))/SR)*np.exp(-x*26)),t,g,p,.8)
def under(a,z,g=.2):# under water: everything is far
    x=T(z-a);n=len(x);f(nz(flt(rng.standard_normal(n),40,240)*(.7+.3*np.sin(TA*.8*x))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.1)),a,g,0,.3);t=a+.05
    while t<z-.1:drop(t,g*(.15+.3*rng.random()),-10+6*rng.random(),rng.random()-.5);t+=.05+.12*rng.random()
def moan(t,d,g=.25,lo=52,hi=78):# something very big, in the water
    x=T(d);u=x/d;f0=lo+(hi-lo)*np.sin(np.pi*u)**1.4;ph=np.cumsum(f0*(1+.01*np.sin(TA*4.5*x)))/SR*TA;y=sum(np.sin(h*ph)/h**1.15 for h in range(1,9))*np.sin(np.pi*u)**.7;f(nz(flt(y,35,900)),t,g,-.2,.7)
def turn(t,g=.22,s=0,p=-.3):# a small neck of wood and cloth
    creak(t,g*.7,p,6+s);f(fx('p:Ratchet1-Slow*',4+s,700,5200,z=.12,fade=.04),t+.02,g*.55,p,.2);click(t+.17,g*.7,-1+s,p)
def scream(t,g=.3,d=.9):# a child, very short
    x=T(d);u=x/d;f0=np.interp(u,[0,.1,.6,1],[620,940,900,600])*(1+.02*np.sin(TA*8*x));ph=np.cumsum(f0)/SR*TA;y=np.zeros(len(x))
    for h in range(1,12):
        q=h*f0;A_=1/(1+((q-1050)/260)**2)+.7/(1+((q-1900)/330)**2)+.3/(1+((q-3300)/400)**2)+.03;y+=np.where(q<10500,A_,0)*np.sin(h*ph+h*h*.3)/h**.3
    y=nz(y)+.12*flt(rng.standard_normal(len(x)),1500,6500);f(nz(y*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.25)),t,g,0,.5)
def keysS(t,n=6,g=.12,p=.2):[f(fx('k:glass_001.wav',12+(i*5)%9,2200,None,z=.18,fade=.1),t+i*.055+.01*np.sin(i*7),g*(.6+.4*np.sin(i*2.3)**2),p,.12) for i in range(n)]
def lock(t,g=.6):scr(t-.13,t,g*.22);click(t,g,-7);thud(t+.005,g*.6,2);f(fx('Items/Toys/card_tube_bonk.ogg',-7,None,2600),t,g*.4,0,.3);click(t+.05,g*.4,-1)
def nothing(t,d=.5,g=.5):thud(t,g,-10);f(whoosh(.5,-8,900),t-.05,g*.35,0,.3)
def blinkOpen(t,g=.2):f(whoosh(.25,3,5200),t-.1,g,0,.3)
# the machine. always there, from the first minute: small, dull, behind a wall. nearer twice
def bg(t):
    if any(abs(t-x)<.01 for x in PB):return .26,2100,.9
    if any(abs(t-x)<.01 for x in HB2):return .25,3300,.8
    if t<S(5):return .075,1500,1.1
    if t<S(12):return .055,1400,1.1
    if S(25)-.1<=t<S(27):return .13,1900,1.0
    if S(19)-.4<=t<S(28):return .085,1500,1.1
    if t<S(46):return .085,1600,1.1
    if S(48)<=t<S(49)+.5:return .16,2300,1.
    if MIR-.1<=t<S(60):return .19,2600,.9
    if t>S(75):return .11,1900,1.
    return .10,1700,1.1
for _t in BEEP:beep(_t,*bg(_t))
# 1  the street, the lamp, the window
wind(-.1,Z0,.12);f(whoosh(1.5,-3,3000),.0,.34,0,.3);f(whoosh(.6,1,4600),.45,.30,0,.2);thud(.0,.5,-8);buzz(.9,BK1,.045);hb(.9,BK1,.20,.28,84,96)
for q,g in((BK1,.6),(BK2,.8)):nothing(q,.3,g);blinkOpen(q+.12,.22);thud(q+.13,g*.8,-9)
breath(BK1+.3,.10,.1,.45);f(whoosh(.9,-1,4200),3.12,.36,0,.3);f(whoosh(.3,4,5600),Z0-.05,.25,0,.2)
bare(Z0+.62,.12,.2);bare(Z0+1.0,.13,.25);hb(S(1)+.3,S(2)-.1,.26,.34,84,92);creak(A(1,2)+.2,.10,.3,-6);sob(E(1)+.05,.08,5)
cloth(S(2)-.05,.22);[cloth(A(2,2)+i*.16,.13,-3) for i in range(3)];gasp(E(2)+.05,.12,6)
# 3  the handle
hush(S(3)-.1,S(4)-.1,.04);creak(HD0+.02,.20,.2,8);creak(HD0+.42,.22,.2,6);creak(HD0+.84,.22,.2,4);f(fx('p:Ratchet1-Slow*',-2,500,5200,z=.5,fade=.2),HD0+.05,.18,.2,.3);click(A(3,3)-.1,.34,-7,.2);gasp(A(3,3)+.05,.14,6);hb(S(3),S(4)-.1,.28,.44,84,104)
# 4  the wardrobe
drag(S(4)-.12,WS1-.02,.46,-.1);cloth(S(4),.2);thud(WS1,1.0,-5);kn(WS1+.01,.5,-6,.3,.6);[clink(WS1+.12+i*.08,.06,3+i*3,.2) for i in range(3)];creak(WS1+.35,.12,.1,-4)
# 5  his voice
breath(S(5)-.05,.07,-.2,.7);hush(S(5),S(7),.04);hb(S(5),S(7)-.1,.24,.32,72,80);cloth(S(5)-.05,.12)
under(A(6,1)-.1,S(7)-.1,.20);under(S(7)-.12,S(8)-.12,.46);moan(S(7)-.1,2.2,.20,40,54);moan(A(7,2),1.8,.18,38,50);[drop(S(7)+.2+i*.31,.16,-4+5*np.sin(i*4),.5*(-1)**i) for i in range(11)]
f(whoosh(.5,-6,1500)[::-1].copy(),S(8)-.62,.36,0,.3)
# 8  the other door
cloth(S(8)-.1,.26);runS(S(8)+.1,A(8,2)-.05,.19,.20,.1,-3);click(A(8,2)-.15,.4,-3,.3);door(A(8,2)-.14,A(8,2)+.30,.16,.3);runS(A(8,2)+.1,S(10)-.15,.165,.22,0,-2);thud(A(9,2)-.08,.7,-9);breath(A(9,2)+.05,.09,.1,.6);hb(S(8),S(10),.30,.42,108,122)
# 10  father
f(whoosh(.35,2,4200),S(10)-.15,.22,0,.2);thud(S(10)-.05,.4,-3);[breath(S(10)+i*.95,.05,.2,.4) for i in range(2)];gasp(E(10)+.0,.12,5)
hush(S(11)-.2,FC1-.5,.05);snor(S(11)+.15,.07,-3);hb(S(11),FC1-.5,.26,.44,72,96);creak(S(11)+1.2,.07,.2,-5)
[cloth(S(12)+i*.13,.22,-3+i%2) for i in range(5)];cloth(TRN,.20,-6);creak(TRN+.1,.16,.1,-6);nothing(FC1-.5,.4,.5)
thud(FC1,1.0,-9);thud(FC1+.012,.8,-3);gasp(FC1+.06,.24,7);breath(FC1+.55,.12,0,.6)
cloth(S(14)-.05,.16,-5);creak(A(14,2)-.05,.14,-.1,-3);cloth(A(14,2)+.1,.16,-6);hb(S(14)-.1,FC2-.5,.36,.48,96,112);nothing(FC2-.5,.4,.5)
thud(FC2,1.0,-10);thud(FC2+.012,.9,-4);kn(FC2,.4,-6,.4);breath(FC2+.6,.12,-.2,.7)
scream(S(16)-.03,.30,.70);runS(S(16)+.15,SL1-.1,.12,.13,0,-1);door(SL1-.35,SL1-.03,.18,-.2);thud(SL1,1.0,-4);kn(SL1+.01,.8,-5,.4);hb(SL1+.2,S(17)+.5,.46,.36,126,110)
# 17  he cries
[sob(S(17)+.15+i*.72,.13,6+i%2) for i in range(3)];[sob(A(17,3)-.25,.12,6)];sob(E(17)+.02,.10,5)
[scr(S(18)+.05+i*.17,S(18)+.05+i*.17+.12,.15) for i in range(9)];paper(S(18)-.1,.18,0,-2)
# 19  steps
hush(S(19)-.2,S(21),.05);[(tread(t,.38+.06*i,-.1),creak(t+.35,.10,-.2,-5+i)) for i,t in enumerate((S(19)-.05,S(19)+.75,S(20)-.05))];hb(S(19),WRD,.28,.46,84,112)
creak(S(20)+.05,.14,-.3,2);cloth(S(20)+.35,.24);cloth(S(20)+.62,.20);door(A(20,3)-.12,WRD,.12,0);click(WRD,.36,-4);thud(WRD,.30,3)
# 21  the gap. nothing but wood, breath, a heart and him
hush(WRD,S(28)-.35,.06);breath(WRD+.2,.05,-.1,.5);hb(WRD+.1,S(23),.34,.42,84,92);tread(S(21)+.15,.34,.3);tread(S(21)+1.0,.42,.25)
[tread(S(22)-.05+i*.52,.34+.07*i,.2-.05*i) for i in range(4)];creak(A(22,1)+.45,.18,0,-6);gasp(A(22,2)+.1,.10,6)
creak(S(23)-.12,.22,0,-7);cloth(S(23)+.05,.22,-7);creak(S(23)+.5,.16,0,-9);breath(S(23)+.3,.13,0,.8)
thud(A(24,3)+.10,.55,-2);creak(A(24,3)+.14,.24,0,2);scr(A(24,3)+.15,A(24,3)+.40,.07);breath(E(24)-.2,.15,.05,.9)
heartS(S(25)-.1,S(27)-.3,.62);[tick(S(26)+i*.5,.17,2 if i%2 else -2) for i in range(5)];breath(A(26,2)+.4,.13,0,.8)
creak(S(27)-.05,.16,.1,-5);[tread(S(27)+.42+i*.40,.30-.08*i,-.1-.15*i) for i in range(3)];breath(E(27)-.05,.07,-.1,.4)
# 28  the telephone
def bellT(t,g=.42,d=.62):
    x=T(d);y=sum(a*np.sin(TA*q*x+i) for i,(q,a) in enumerate(((1180,1),(1490,.9),(2360,.4),(2980,.4),(4470,.2))))*(.35+.65*np.abs(np.sin(TA*11*x)))*np.minimum(1,x/.004);n=int(.5*SR);y=np.concatenate([y,y[-1]*0+np.zeros(n)]);z=T(d+.5)[:len(y)];y[int(d*SR):]=(sum(a*np.sin(TA*q*z+i)*np.exp(-(z-d)*6) for i,(q,a) in enumerate(((1180,1),(1490,.9),(2360,.4))))*.7)[int(d*SR):];f(nz(y),t,g,.1,.4);[f(grain(.012,1800,7000,.002),t+k*.045,g*.3,.1,.2) for k in range(int(d/.045))]
for i,q in enumerate(RNG):bellT(q,(.62,.19,.19)[min(i,2)],.62 if q<S(29)-.4 else .30)
thud(S(28)-.3,.7,-6);gasp(S(28)-.15,.18,6);hb(S(28)+.2,S(29),.40,.36,112,100)
runS(E(28)-.05,S(29)-.05,.15,.14,0,-2);click(A(29,0)-.02,.42,-5,.2);clink(A(29,0)+.02,.08,-4,.2);scr(A(29,0)+.3,A(29,0)+.45,.05)
for a,z in((S(30)-.1,S(31)-.1),(S(33)-.1,S(34)-.1)):crk(a,z,.075,.1)
[sob(t,.12,3) for t in(A(29,3)+.45,A(30,2)+.05,A(33,3)-.25,E(33)-.08)];[thud(A(31,k)-.02,.22,-3) for k in(1,2)]
hush(S(32)-.1,S(33)-.1,.06);breath(S(34)-.05,.05,0,.7);crk(S(34)-.1,S(36)-.02,.045,.1);hb(S(34),S(35)-.1,.20,.30,66,72)
# 36  dead
click(S(36)-.03,.6,-4,.1);x=T(.5);f(nz(np.sin(TA*425*x)*np.minimum(1,x/.01)*np.exp(-x*5)),S(36),.10,.1,.2);clink(S(36)+.05,.1,-6,.1);breath(E(36)-.2,.07,0,.5);[click(A(36,1)+.15+i*.16,.18,-3+i) for i in range(3)]
scr(S(37)-.05,S(37)+.55,.08);creak(A(37,1),.07,.2,3);thud(S(38)-.10,.7,-9);[f(grain(.03,2500,9000,.005),S(38)-.02+i*.07,.10,.1,.3) for i in range(4)];thud(A(38,3)+.40,.6,-8);gasp(A(38,3)+.55,.16,5);hb(S(38),S(39)-.1,.28,.42,84,104)
# 39  no kitchen
runS(S(39)-.12,OP1-.15,.155,.26,0,-2);door(OP1-.02,OP1+.38,.18,.2);thud(S(40)-.10,.8,-10);f(whoosh(1.2,-9,1200),S(40)-.25,.36,0,.7);wind(S(40)-.1,S(42)-.1,.13);[scr(S(40)+.1+i*.13,S(40)+.1+i*.13+.08,.05) for i in range(4)];moan(S(41)-.1,1.7,.18,34,46);gasp(S(40)+.05,.14,6)
runS(S(42)-.1,OP2-.1,.15,.22,-.1,-2);door(OP2-.02,OP2+.30,.18,-.3);thud(OP2+.10,.8,-9);f(whoosh(1.1,-9,1200),OP2+.05,.44,0,.7);wind(OP2+.2,S(43)+.2,.18);hb(S(42),S(43),.38,.46,112,120)
cloth(S(43)-.02,.14);gasp(E(43)+.0,.14,5)
rub=lambda a,z,g,d=.115:[scr(t,t+d*.72,g*(.8+.2*np.sin(i*2.1))) for i,t in enumerate(np.arange(a,z,d))]
rub(ER1,S(45)-.25,.22);[f(grain(.05,900,5200,.012),ER1+.2+i*.17,.08,.4*(-1)**i,.2) for i in range(8)];creak(ER1+.3,.10,-.3,-4)
rub(DDS[0]+.08,DDS[1],.17,.10);rub(DDS[1],DDS[2],.20,.085);rub(DDS[2],S(46)-.3,.24,.075);[thud(t,.5+.08*i,-6-i) for i,t in enumerate(DDS)];f(whoosh(.8,-2,3800),S(46)-.75,.40,0,.4);[thud(DDS[0]+.35+i*.33,.28,-7-i%3) for i in range(7)]
# 46  slower
hush(S(46)-.1,S(52),.05);buzz(S(46),S(47)-.05,.03);[powerdn(t+.20,.05) for t in HB2];hb(S(48)-.05,S(49),.26,.22,60,50);breath(S(48)+.2,.07,.1,1.0)
[cloth(S(49)+i*.18,.18,-3+i%2) for i in range(5)];hb(S(49),S(50)-.1,.30,.42,96,112);sob(E(49)-.05,.09,6)
pop(S(50)+.0,.16,3);[pop(S(50)+.15+i*.29,.06,8-i) for i in range(3)];pop(A(50,1)-.02,.16,-6);f(whoosh(.4,2,3600),A(50,1),.12,0,.3);breath(S(51)-.05,.05,.1,.6);thud(A(51,3)-.04,.4,-9)
wind(S(52)-.1,S(53),.13);[bare(S(52)+.2+i*.62,.09) for i in range(3)];shim(A(52,3)-.02,.06,3);[bare(S(53)-.1+i*.34,.10) for i in range(3)];breath(S(54),.05,-.1,.9);cloth(A(54,1),.08);hb(S(54),MIR-.05,.20,.36,60,76);shim(MIR-.9,.05,2)
# 56  the mirror. the machine, and nothing else in the world
hush(MIR,S(60)-.12,.03);nothing(MIR,.6,.55);breath(S(57)-.1,.045,.1,1.1);breath(S(58)+1.0,.045,.1,1.1);[f(grain(.02,2200,8000,.003),A(59,2)+i*.06,.05,.1,.3) for i in range(3)]
f(whoosh(.34,1,5200),S(60)-.24,.44,-.2,.15);gasp(S(60)-.02,.22,6);thud(S(60)-.08,.7,-8);hb(S(60),S(62)-.1,.42,.52,120,134);f(whoosh(.34,1,5200),S(61)-.20,.44,.2,.15);thud(A(61,2)-.03,.95,-9);gasp(E(61)+.02,.16,6)
# 62  the notebook
f(whoosh(.45,2,3600),FL-.45,.16,0,.2);thud(FL,.55,2);f(fx('Items/Toys/card_tube_bonk.ogg',-6,None,2600),FL,.24,0,.3);paper(FL+.05,.26,0,-3);thud(FL+.22,.2,3)
[paper(t+.02,.34,.1,i-1) for i,t in enumerate(PG)];[pop(S(k)+d,.09,s) for k,d,s in((63,1.45,4),(64,1.4,7),(65,.75,1))];meow(A(63,4)+.05,.06,4,.4,.3);chirp(A(64,2)+.05,.04,.4);sea(A(65,1)-.1,S(66)+.1,.10)
thud(A(66,3)-.05,.4,-7);gasp(E(66)-.02,.13,6);thud(PG[3]+.05,.45,-8);breath(S(67)+.5,.09,0,.9);hb(S(67),S(69)-.1,.28,.46,76,100)
[scr(S(69)-.10+i*.09,S(69)-.10+i*.09+.06,.13) for i in range(4)];thud(S(69)-.10,.7,-10);gasp(S(70)-.05,.24,7);hb(S(69)+.3,S(72)-.1,.50,.36,126,96)
[paper(S(71)+i*.21,.09,.1,3) for i in range(5)];cloth(A(71,1),.08)
[pop(t,.12,s) for t,s in((S(72),5),(A(72,1),7),(A(73,2)-.02,9),(A(73,2)+.14,11))];[scr(S(74)-.1+0*i,S(74),.02) for i in range(1)]
[scr(A(75,0)+i*.13,A(75,0)+i*.13+.09,.11) for i in range(6)];[scr(A(75,1)-.05+i*.11,A(75,1)-.05+i*.11+.07,.11) for i in range(9)]
thud(E(75)+.14,1.0,-9);thud(E(75)+.155,.8,-3);gasp(E(75)+.18,.24,7);rub(CARD+.02,CARD+1.0,.26,.12);breath(CARD+1.1,.10,0,.8);wind(CARD-.1,END_,.14)
