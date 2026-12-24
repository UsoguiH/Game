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
def kn(t,g=1.,s=0,rv=.35,rat=0,lo=None):
    f(fx('p:LogDrumLo_MedM_v3_rr%d*'%(1+int(t*37)%2) if 0 else 'p:LogDrumLo_MedM_v2_rr%d*'%(1+int(t*37)%2),-5+s,None,3000,z=.3,fade=.2),t,.6*g,0,rv);f(fx('p:BDrumNewhit_v3_rr1*',9+s,None,1500,z=.22,fade=.12),t,.62*g,0,rv);f(fx('Effects/Footsteps/largethud.ogg',6+s,None,3200,z=.3,fade=.15),t,.55*g,0,rv);f(fx('p:Claves1_Hit_v1_rr1*',-14+s,None,2600,z=.12,fade=.06),t+.004,.42*g,.05,rv*.8)
    if rat:f(fx('p:Ratchet1-Fast*',-3,600,5200,z=.16,fade=.08),t+.03,.12*rat,.2,.2);f(fx('k:switch_002.wav',-6),t+.05,.18*rat,.2,.2)
def wind(a,z,g=.3):
    for i,x in enumerate(np.arange(a,z,.45)):
        q=.6+.4*np.sin(i*1.7);f(whoosh(1.2,-6+3*np.sin(i*1.1),2600),x,g*q,.6*np.sin(i*.9),.3)
def bolt(t,g=.4):click(t,g,-5);f(fx('p:Ratchet1-Fast*',-6,None,4200,z=.22,fade=.08),t+.03,g*.5,.1,.3);click(t+.22,g*1.1,-8)
def lines(v):# mother from the top of the stairs, father through the door, and the little one a bit smaller than her
    import json;L=json.load(open('audio/tl.json'))['L'];v=v.copy();n=int(1.5*SR);tt_=np.arange(n)/SR
    def room_(i,lo,hi,dry,wet,k,gain,tail,pre=.02):
        a,b=[int(q*SR) for q in L[i][:2]];b=min(len(v),b+int(.05*SR));x=v[a:b].copy();m=int(tail*SR);y=np.zeros(min(len(v)-a,len(x)+m));y[:len(x)]=x;y=flt(y,lo,hi)
        ir=rng.standard_normal(n)*np.exp(-tt_/k);ir=np.concatenate([np.zeros(int(pre*SR)),ir]);ir=flt(ir,lo,hi*.8);ir/=np.sqrt((ir**2).sum());w=fftconvolve(y,ir)[:len(y)]
        o=dry*y+wet*w;o*=np.minimum(1,np.arange(len(o))[::-1]/(.25*SR));o*=np.sqrt((x**2).mean())/np.sqrt((o[:len(x)]**2).mean()+1e-9)*gain;v[a:b]=0;v[a:a+len(o)]+=o
    room_(16,240,5200,.80,.46,.36,.78,1.0,.045)
    room_(23,120,2300,1.,.26,.12,.98,.4,.008)
    return v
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
WB=Bus(D);WG=.52# the whistles have a bus of their own, not levelled against the rest
def pea(t,d=.55,g=.6,p=0,s=0,echo=1,lo=600):# a pea whistle: two close tones, chopped by the pea going round, breath behind them, and the street answering
    x=T(d);n=len(x);r=27+5*np.sin(np.pi*x/d);tr=np.cumsum(r)/SR*TA;up=np.minimum(1,x/.035);f0=2820*2**(s/12)*(.93+.07*up)*(1+.016*np.sin(tr));ph=np.cumsum(f0)/SR*TA
    y=np.sin(ph)+.55*np.sin(ph*1.085+1)+.22*np.sin(2*ph)+.07*np.sin(3*ph);y*=.60+.40*np.sin(tr+.6);y+=.16*flt(rng.standard_normal(n),1800,7500)*(.6+.4*np.sin(tr));y*=np.minimum(1,x/.012)*np.minimum(1,(d-x)/.045);y=nz(y)
    f=lambda q,at,k,pan,rv:WB.add(q,R(at),k*WG,pan,rv)
    f(y,t,g,p,.35)
    if echo:
        e=nz(flt(y,900,3400))
        for k,(dt,a) in enumerate(((.17,.30),(.36,.19),(.61,.11),(.93,.06))):f(e,t+dt,g*a*echo,p+.6*(-1)**k,.6)
def duckW(Y):# the echo gives way to the word that counts it
    q=np.arange(len(Y))/SR;e=np.ones(len(Y))
    for i in(3,6,8,11,12,13,42,54,55,56):a,b=[float(R(k)) for k in(S(i)-.01,E(i))];e=np.minimum(e,np.interp(q,[a-.05,a+.03,b,b+.12],[1,.30,.30,1]))
    e[(q>float(R(W6))-.05)&(q<float(R(W6))+1)]=1;return Y*e[:,None]
far_=lambda t,d=.5,g=.3,p=.3,e=1.2:pea(t,d,g,p,0,e)
tread=lambda t,g=.4,p=0:(thud(t,g,-10),f(fx('Effects/Footsteps/largethud.ogg',-6,None,1500),t,g*.5,p,.7),scr(t+.32,t+.62,g*.045))
# the hook
pea(W0,.78,.95,0);wind(0,S(1),.16);crick(1.0,S(1),.018);f(whoosh(2.6,-3,4200),.5,.24,0,.3)
for i,t in enumerate(Wp):pea(t,.17,.42+.05*i,0,0,.5)
for i in range(9):click(S(1)+.06+(A(1,2)-S(1)-.2)*(i/9),.32-.012*i,-3-i%4,.6*(-1)**i*(1-i/9))
powerdn(A(1,1)-.05,.30);whip(A(1,2)-.05,.2,.24);gasp(A(1,2)+.10,.15,6);tread(A(1,3),.42,.5);tread(A(1,3)+.55,.42,-.3);wind(S(1),S(2)-.5,.18)
# one, and three
far_(W2,.62,.62,.1,1.);crick(S(2),E(2)+.3,.014);snor(A(2,2)+.05,.12,5);cloth(A(2,2),.07)
for i,t in enumerate(W3):pea(t-.10,.12,.34,.4,0,.4)
cloth(A(3,2)-.08,.30);squeak(A(3,2),.06);heartS(A(3,2)+.2,S(4)-.2,.24);pop(A(4,4)-.06,.16,5);cloth(S(4)-.1,.10)
# tonight
wind(S(5)-.3,A(5,1),.14);crick(S(5)-.2,S(6)-.3,.012);[f(grain(.05,2200,7000,.02),A(5,1)+.1+i*.13+.03*(i%3),.05,.2,.05) for i in range(9)];clk_(S(5),S(6)-.3,.5,.07);snor(A(5,5),.07,4)
clkin(6,A(6,2)+.1,.32,.18);far_(W6,.60,.56,.3);pop(S(7)+.02,.10,2);cloth(S(7),.08)
clkin(8,A(8,2),.34,.19);[far_(t,.45,.62,.25) for t in W8];gasp(E(8)+.35,.10,6)
f(fx('Effects/card_drag.ogg',5,900,7500,z=.3,fade=.1),S(9)-.15,.10,0,.1);[tick(S(9)-.1+i*.11,.09,4+i%3) for i in range(12)];tick(S(9)+1.55,.30,2);tick(S(9)+1.75,.18,4)
clkin(10,W11-.2,.42,.23);heartS(S(10)+.5,W11,.22)
pea(W11,.50,.72,.2,0,1.1);gasp(W11+.10,.12,6);heartS(S(11),W12,.26);pea(W12,.52,.84,-.15,0,1.1);heartS(S(12),W13,.32);pea(W13,.70,.98,0,.3,1.2);thud(W13+.03,.4,-6);gasp(E(13)+.05,.16,6);heartS(S(13)+.2,S(16)-.3,.32)
click(OFF-.02,.55,-4);powerdn(OFF,.32);wind(OFF,S(16)-.3,.14);walk(A(14,3),A(14,5),.30,.10);[creak(A(14,3)+k,.08,.2,2) for k in(.2,.9)];f(cloth and whoosh(.5,-2,2600),A(14,5)-.1,.14,.2,.2);cloth(A(14,5),.14);gasp(S(15)-.25,.16,6)
# it walks
wind(S(16)-.3,S(23)-.3,.22)
[tread(t,.50,.4*(-1)**i) for i,t in enumerate(np.arange(S(16)-.25,E(17)-.9,1.21))];creak(A(17,2)-.1,.16,.2,-6);f(whoosh(1.1,-7,1300),A(17,3)-.3,.30,.2,.4);[f(fx('k:glass_001.wav',-3+i,None,6000),A(17,3)+.25+i*.3,.05,-.3,.2) for i in range(2)]
tread(S(18)-.45,.5,.3);tread(E(18)+.10,.55,-.2);pop(A(18,1)-.05,.10,-3)
[tick(S(19)-.12+i*.09,.16,8+i%4) for i in range(4)];[f(nz(np.sin(TA*440*T(.32))+np.sin(TA*480*T(.32)))*.8,A(19,2)-.10,.07,.2,.15)];click(A(19,2)+.35,.2,5);cloth(S(20)-.1,.07);heartS(S(20),OFFN,.28)
click(OFFN,.5,-5);powerdn(OFFN+.02,.30);creak(E(21)+.45,.22,.1,-8);f(whoosh(1.2,-8,1100),E(21)+.40,.34,0,.4);heartS(OFFN+.4,S(22)-.2,.40);gasp(E(21)+1.26,.10,6)
[tread(t,.44-.10*i,.3*(-1)**i) for i,t in enumerate((S(22)-.05,S(22)+1.1))];f(whoosh(1.5,-5,2600)[::-1],A(22,2)-.4,.34,.1,.5);f(whoosh(1.0,2,6000),A(22,2)+.6,.14,.1,.5)
# him
[click(S(23)-.33+d,.26,2,-.3) for d in(0,.10,.18)];powerup(S(23)-.15,.22);crick(S(23),S(25)-.5,.018);squeak(S(24)+.3,.035);shim(A(24,3),.05,2);shim(A(24,5),.08,3);sob(E(24)+.5,.09,2)
# morning
chirp(S(25)-.3,.11,.5);chirp(S(25)+.9,.08,-.4);chirp(A(26,2),.06,.6);walk(S(25)-.35,S(25)+1.2,.19,.13);clink(S(25)+.8,.09,3,.3);clink(S(26)-.1,.07,6,-.2);clink(A(27,1)+.02,.20,0,.1);thud(A(27,1),.12,4)
wind(A(29,3)-.1,S(30),.18);[f(grain(.12,1500,6000,.03),A(29,3)+.2+i*.37,.05,.5-.4*i,.2) for i in range(4)];sob(S(30)-.15,.13,4);wh_=[step(S(31)-.1+i*.36,.12,-3,.1,i) for i in range(4)];squeak(S(31)+.2,.03);gasp(E(31)+.12,.16,6)
walk(S(32)-.25,S(33)-.35,.30,.16);creak(A(32,1)+.35,.16,.3);step(S(33)-.05,.11,-3);thud(S(35)-.05,.18,3);gasp(S(35)-.12,.12,6);shim(S(33)+.3,.05,2);whip(E(34)-.28,.1,.14);shim(E(35)+.32,.07,3)
# grandmother
chirp(S(36),.05,.6);sob(S(37)-.1,.14,1);sob(S(37)+.45,.10,2);laugh(A(37,2)+.35,.10,3,1.2,.1);sob(S(39)-.1,.08,2);crick(A(39,2)-.1,A(39,4),.016);far_(A(39,2)+.02,.6,.16,-.6,2.);clk_(A(39,2),A(39,4),.5,.06)
# the window
crick(S(40)-.3,STOP,.016);wind(S(40)-.3,A(40,1),.08);step(A(40,1)+.2,.09,-3);step(A(40,1)+.5,.08,-3);cloth(A(40,1)+.6,.08)
clkin(41,W42-.6,.24,.14);far_(W42,.72,.60,.3,1.1);shim(W42+.75,.06,2);cloth(S(43),.06);shim(S(44)-.05,.08,2);cloth(S(45),.07);shim(A(45,2),.09,3)
[f(whoosh(.24,3,5200),S(46)+.1+i*.314,.05,.3*(-1)**i,.2) for i in range(5)];[f(whoosh(.24,3,5200),A(47,1)+.05+i*.35,.045,.3*(-1)**i,.2) for i in range(4)];sob(A(47,3)-.1,.09,3);sob(E(47)+.2,.08,2);shim(S(48)-.1,.11,3);shim(E(48)+.5,.09,2)
# it stops
thud(STOP+.02,.34,-8);wind(STOP+.05,BLK-.05,.17);heartS(A(51,1)-.1,W54-.2,.34);creak(S(52)+.7,.17,.4,-7);cloth(S(53),.12);gasp(S(53)-.05,.14,2)
pea(W54,.66,1.05,0,0,1.1);heartS(S(54)+.2,W55-.1,.36);pea(W55,.68,1.10,0,.2,1.1);gasp(E(55)-.1,.14,6);heartS(S(55)+.4,BLK-.3,.44);creak(E(55)+1.0,.20,0,-9);hush(E(55),BLK-.03,.07)
pea(BLK,.80,1.25,0,.4,1.3)
