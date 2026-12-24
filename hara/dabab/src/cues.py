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
def lines(v):# her own voice when it is only the fog that is speaking: further off, with the street round it
    import json;L=json.load(open('audio/tl.json'));Wd=L['W'];L=L['L'];v=v.copy();n=int(1.5*SR);tt_=np.arange(n)/SR
    def room_(a,b,lo,hi,dry,wet,k,gain,tail,pre=.03):
        a,b=int((a-.02)*SR),min(len(v),int((b+.05)*SR));x=v[a:b].copy();m=int(tail*SR);y=np.zeros(min(len(v)-a,len(x)+m));y[:len(x)]=x;keep=v[b:a+len(y)].copy();y=flt(y,lo,hi)
        ir=rng.standard_normal(n)*np.exp(-tt_/k);ir=np.concatenate([np.zeros(int(pre*SR)),ir]);ir=flt(ir,lo,hi*.8);ir/=np.sqrt((ir**2).sum());w=fftconvolve(y,ir)[:len(y)]
        o=dry*y+wet*w;o*=np.minimum(1,np.arange(len(o))[::-1]/(.25*SR));o*=np.sqrt((x**2).mean())/np.sqrt((o[:len(x)]**2).mean()+1e-9)*gain;v[a:a+len(o)]=o;v[b:b+len(keep)]+=keep
    room_(S(17),E(17),170,6500,.86,.40,.34,.95,.75);room_(A(21,4),E(21),170,6500,.86,.38,.34,.95,.7);room_(A(23,3),E(23),170,6500,.80,.46,.38,.95,.5)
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
# the hook: it comes down the street
wind(0,S(1),.20);fogS(0,S(1)+.2,.17);f(whoosh(2.4,-7,1600),.35,.40,0,.4);crick(0,1.5,.012);thud(.03,.45,-8);bounce(1.65,.10,3,-.3);bounce(2.05,.09,3,-.2);f(whoosh(.8,-3,2600),A(0,5)-.35,.42,0,.4);thud(A(0,5),.40,-7);bounce(E(0)+.02,.07,3,0)
[pop(A(1,1)-.04+i*.17,.15,2+i*3,.4*(1-i)) for i in range(3)];fogS(S(1),S(2),.08);[(thud(A(1,3)-.02+i*.2,.36,1-i),whip(A(1,3)-.06+i*.2,.10,.16)) for i in range(3)];gasp(A(1,3)-.1,.12,6)
# the rules
wind(S(2)-.2,S(5)-.2,.12);pop(S(2)-.04,.15,3);walk(S(2)-.1,E(2)+.2,.34,.12);pop(S(3)-.04,.15,5);call(A(3,1)-.1,.15,-.5);call(A(3,1)+.25,.12,.5);cloth(A(3,3)-.05,.12);pop(S(4)-.04,.15,7);cloth(A(4,2)-.06,.16)
# a year ago
f(whoosh(.5,2,5200),S(5)-.35,.16,0,.4);shim(S(5)-.15,.06,2);walk(S(5)-.1,A(5,3)-.1,.36,.12);cloth(A(5,3)-.02,.22);f(whoosh(.6,1,4200),A(5,3),.14,0,.3);f(whoosh(1.5,-6,1500),A(5,6)-.15,.44,.2,.5);fogS(A(5,6)-.1,S(6),.16);gasp(A(5,6)+.35,.14,3);paper(S(6)+.05,.16);wind(S(6)-.1,S(7)-.2,.18);sob(E(6)+.05,.06,1)
# tonight
creak(S(7)-.2,.16,.3);fogS(S(7),S(11),.09);step(S(7)+.35,.14,-3);step(S(7)+.75,.12,-2);laugh(S(8)-.05,.10,9,.9,.2);[tick(A(8,2)-.05+i*.09,.10,6+i%3) for i in range(6)];cloth(A(8,4)-.05,.10);walk(S(9)-.1,S(10)-.1,.36,.13);[(tick(A(9,2)-.05+.21*k,.2,5-k),pop(A(9,2)-.05+.21*k,.13,6-2*k)) for k in range(3)]
walk(S(10)-.1,S(10)+.6,.33,.14);shim(A(10,1)-.05,.06,2);buzz(S(11)-.1,T5,.06);lampoff(T5-.05,.36);wind(T5,S(15),.16);gasp(S(12)-.06,.18,5);cloth(S(12),.16);thud(S(12)+.30,.2,2);f(whoosh(.45,2,5200),A(12,1)-.05,.18,.2,.2)
heartS(S(13)-.1,S(15)-.3,.30);tock(S(13)-.04,.30);tock(S(13)+.42,.24);cloth(A(13,3)-.05,.18);f(whoosh(.3,3,5200),A(13,3)-.1,.12,0,.2)
ice(A(14,2)-.1,S(15)-.4,.11);call(A(14,2),.12);f(whoosh(1.0,-4,2000)[::-1],S(14)-.2,.16,0,.4)
buzz(S(15)-.3,T6,.07);lampoff(T6,.72);wind(S(15),S(17),.18);hush(T6+.3,S(16),.05)
# the voice in front
heartS(S(16)-.1,S(18),.34);gasp(A(16,1)-.02,.13,6);call(S(17)-.25,.24);call(A(17,3)-.15,.16,.3);fogS(S(17)-.2,S(20),.13);cloth(S(18)-.35,.08);heartS(S(18),S(20)-.2,.36);ice(A(18,2)-.1,A(18,2)+.7,.05);creak(S(19)-.1,.06,.3,4);call(S(19)-.1,.08,.4)
[call(S(20)-.1+.35*i,.17,(-.6,.6,0)[i]) for i in range(3)];fogS(S(20)-.2,E(22),.12);sob(S(21)+.3,.12,4);call(A(21,4)-.2,.18);sob(E(21)+.05,.13,8);sob(E(21)+.5,.09,8)
f(whoosh(1.0,-6,1500)[::-1],S(22)+.05,.20,0,.5);hush(E(22)-.2,S(23)-.1,.05)
# the other one
call(A(23,3)-.25,.22,.6);heartS(S(23)-.2,A(27,2)-.1,.36);paper(S(24)-.08,.22,-.3);wind(S(23),S(25)-.2,.15);matchS(S(25)-.12,.12);crick(S(25),S(26),.014);laugh(A(25,1)+.5,.05,6,.8,.2);cloth(S(26)-.1,.14);sob(S(26)+.1,.08,4)
cloth(A(27,2)-.10,.16);thud(A(27,2)-.02,.4,-3);thud(A(27,2)+.22,.34,0);whip(A(27,2)+.18,.10,.16);buzz(S(28)-.40,T4,.10);lampoff(T4-.06,.40);thud(T4+.34,.40,-8)
hush(T4+.3,S(30),.06);heartS(A(28,1)+.1,A(30,2)-.1,.42);[(thud(A(29,0)-.02+i*.22,.26,1-i),whip(A(29,0)-.06+i*.22,.08,.12)) for i in range(2)];bell_=pop(A(29,2)-.05,.10,9)
f(whoosh(.45,-1,3200),A(30,1)-.1,.22,-.4,.2);thud(A(30,2)-.04,.52,-4);cloth(A(30,2)-.04,.30);gasp(A(30,2)+.05,.20,6);shim(S(31)-.02,.08,3)
wind(S(32)-.2,S(36),.13);cloth(S(32)-.05,.08);sob(S(33)-.12,.13,3);sob(E(33)+.02,.10,3);tock(A(34,0),.22);thud(A(34,3)-.05,.42,-3);heartS(S(35)-.1,A(36,3)-.1,.42);call(E(35)+.1,.10,.6);thud(A(36,3)-.05,.5,-4);whip(A(36,3)-.08,.2,.26)
# run
runS(A(36,3)+.1,A(38,1)+.2,.168,.24);runS(A(36,3)+.17,A(38,1)+.2,.180,.17,.3,1);[gasp(t,.10,5+i%2) for i,t in enumerate(np.arange(S(37)-.3,S(41),.62))];wind(S(37)-.2,A(43,1)-.1,.30)
tread(A(38,2)-.02,.42,0);tread(A(38,2)+.26,.42,.1);tread(A(38,3)-.02,.46,-.4);tread(A(38,3)+.14,.40,.4);many(A(38,4)-.15,A(43,1)-.06,9,24,.24)
runS(S(39)-.1,S(43)-.05,.160,.20,-.1);cloth(A(39,4)-.05,.30);creak(A(39,3),.12,.3,-3);scr(A(39,4)-.05,A(39,5)+.3,.10);cloth(S(40)-.05,.28);thud(S(40)-.05,.34,-2);f(whoosh(.9,0,4200),S(41)-.2,.34,0,.3);step(S(42)-.1,.2,-4);step(S(42)+.05,.2,-3);cloth(S(42)+.3,.2);cloth(S(42)+.8,.16)
# and stop
tread(A(43,1)-.06,.60,.1);hush(A(43,1),S(44)-.1,.05);heartS(A(43,1)+.35,KK[0]-.1,.46);call(E(43)+.35,.17,.2);creak(E(43)+.75,.10,.2,-6)
[kn(k,1.0,-1,.3,1) for k in KK];gasp(KK[2]+.45,.14,5);[kn(E(44)+.06+i*.17,.6,0,.3) for i in range(3)]
bolt(S(45)-.12,.34);creak(S(45)-.02,.22,0,0);f(whoosh(1.1,2,6500),S(45),.26,0,.4);shim(S(45)+.15,.10,3);chirp(A(45,2),.10,.5);chirp(A(45,2)+.9,.08,-.4);f(whoosh(2.2,-4,2600)[::-1],A(45,2)+.1,.24,0,.5);chirp(A(46,1)-.2,.10,.2)
gasp(S(47)-.12,.12,4);cloth(S(47)+.15,.24);sob(A(47,2),.11,1);sob(A(47,3)+.5,.09,1);chirp(S(48)-.3,.06,.6);runS(S(48)-.2,A(48,2),.17,.12,.2,2);thud(S(48)+.1,.18,3);cloth(A(48,3)-.02,.24);sob(E(48)+.05,.09,0);laugh(S(49)-.1,.09,8,.8,-.1);chirp(A(49,3)-.1,.05,.5);ice(A(49,5)-.05,S(50)-.05,.05);call(A(49,5),.10)
heartS(A(50,2)-.1,STOP+.1,.32);gasp(A(50,4)-.05,.12,1)
# he comes out
hush(STOP+.02,BLK-.02,.05);clk_(STOP+.35,S(54)-.3,.5,.11);[step(STOP+.45+i*.50,.20,-4,.05,i) for i in range(5)];creak(A(51,3)+.4,.12,-.1);tick(S(52)+.05,.2,0);scr(S(52)+.1,S(52)+.45,.05);thud(A(52,1)-.05,.22,0);sob(S(53)-.3,.06,5);paper(A(53,3)-.08,.26);thud(A(53,3)-.06,.40,-4)
call(S(54)-.2,.26);fogS(S(54)-.1,A(54,1)-.1,.16);heartS(A(54,1)-.1,BLK-.05,.46);gasp(A(54,1)+.1,.12,6);thud(A(55,1)-.02,.50,-5);whip(A(55,1)-.06,.12,.18);call(S(56)-.15,.20);ice(S(56),BLK-.05,.05)
