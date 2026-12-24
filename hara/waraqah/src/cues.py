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
# the street going dark
wind(0,ZX,.16);crick(0,2.4,.022);f(whoosh(2.4,-3,4200),.2,.30,0,.3);f(whoosh(1.2,1,5200),ZX-1.1,.28,0,.3)
_a,_b=A(0,2)-.05,A(0,4)+.55
for i in range(9):click(_a+.03+(_b-_a)*(i/9)**1.15,.30-.012*i,-3-i%4,.6*(-1)**i*(1-i/9))
powerdn(_a+.02,.26);powerdn(_b,.34);shim(ZX-.75,.06,3)
flameS(ZX-.4,S(2)-.1,.03);clk_(ZX+.1,S(2)-.1,.5,.10);[step(ZX+.2+i*.29,.11,-3,.1,i) for i in range(4)];paper(A(1,1)-.05,.16);[pop(A(1,1)+.32*i,.10,3+2*i) for i in range(3)]
# the wedding
whip(S(2)-.08,.2,.26);crick(S(2),E(2)+.2,.016);laugh(S(2)+.2,.05,3,1.2,-.1);cloth(S(2)+.3,.10);pop(A(2,6)-.05,.17,5);f(fx('Effects/paperdoor_openclose.ogg',-4,None,3800,z=.6,fade=.2),S(3)-.32,.26,.1,.2);bolt(S(3)-.05,.20)
# eleven: the power
clkin(4,A(4,2)-.36,.24,.14);bounce(A(4,2)-.25,.12,2);laugh(A(4,2)-.5,.05,9,.5);powerdn(A(4,2)-.04,.42);gasp(A(4,2)+.22,.14,6);night(A(4,2)+.2,S(11)-.2,.11,.075);bounce(A(4,2)+.5,.09,0);bounce(A(4,2)+.8,.05,1)
matchS(S(5)-.42,.36);flameS(S(5),S(7),.026);walk(A(5,2)-.1,S(6)-.2,.33,.13);paper(S(6)+.25,.10);step(S(6)+.1,.10,-3);step(S(6)+.42,.09,-3);shim(A(6,3),.05,3);paper(S(7)-.1,.20);
for i,t in enumerate((S(8),S(9),S(10))):paper(t-.08,.16,.1,3);thud(t+.05,.20,-2);pop(t+.06,.15,-2+i)
f(whoosh(.35,-1,4200),A(8,1)-.12,.16,-.2,.2);thud(A(8,1)+.03,.22,2);f(whoosh(.35,-3,3200),A(9,1)-.12,.16,.2,.2);thud(A(9,6)+.02,.20,1);wind(A(9,1),E(9)+.3,.14);f(whoosh(.35,1,4200),A(10,1)-.12,.14,0,.2);snor(A(10,1)+.15,.10,5);cloth(E(10)+.5,.10)
# twelve
clkin(11,A(11,2)-.12);night(A(11,2)-.1,S(14)-.2,.10,.07);creak(A(11,2)-.05,.13,.4);walk(A(11,2)+.2,A(11,4)-.2,.36,.10);flameS(A(11,2),E(13),.02);snor(S(12)-.35,.13,5);pop(A(12,2)-.03,.22,4);snor(E(12)+.15,.09,5);pop(S(13)+.05,.15,2);paper(S(13)+.2,.08);cloth(A(13,3)-.05,.10)
# one: her voice
clkin(14,S(15)-.15,.32,.18);gasp(S(15)+.02,.13,6);cloth(S(15)-.02,.16);walk(A(15,3)-.05,S(16)-.35,.3,.10);wind(S(15)-.1,S(16)-.2,.12);wind(S(16)-.2,S(21)-.2,.17);clk_(S(16)-.1,E(20)-.05,.5,.05)
step(S(17)-.02,.17,-4);creak(S(17)+.42,.20,.1,-2);step(S(17)+.40,.13,-5);thud(S(18)-.05,.22,-1);pop(S(18)+.02,.14,-1);creak(S(19)+.05,.12,-.2);[step(S(19)+.1+i*.36,.09,-4,0,i) for i in range(3)];hush(E(20),S(21)-.2,.06);creak(E(20)+1.05,.11,.3,-3)
# half past one: the door
clkin(21,S(22)-.25,.34,.19);wind(S(22)-.2,S(29)-.2,.15);flameS(S(24),E(26),.02)
for i in range(3):kn(A(22,i)+.02,.62+.16*i,-1-i,.45,.25+.1*i)
gasp(E(22)+.18,.11,6);[f(fx('p:Ratchet1-Fast*',2,None,4200,z=.12,fade=.05),S(23)+t,.10,.2,.2) for t in(.35,.60,.86)];kn(E(23)+.35,.34,1,.4,.2)
walk(S(24)-.05,S(24)+.8,.32,.11);cloth(A(24,3)-.35,.14);click(A(24,3)+.25,.24,-6);f(fx('p:Ratchet1-Fast*',2,None,4200,z=.12,fade=.05),A(24,3)+.33,.12,.2,.2);thud(A(25,1)-.05,.22,-1);pop(A(25,1)+.02,.14,-1);cloth(S(25)-.05,.08);cloth(S(26)-.05,.07)
clk_(S(27)-.4,S(28)-.1,.5,.09);hush(E(26)+.2,S(28)+.2,.05);creak(S(28)-.75,.07,.3,4)
[(thud(S(28)+.0+i*.42,.26*(1-.13*i),3),step(S(28)+.0+i*.42,.17*(1-.13*i),-7,.1+.12*i,i)) for i in range(6)];sob(E(28)+1.0,.10,5);f(fx('Effects/quick_exhale.ogg',2),E(28)+1.05,.12,0,.2)
# a quarter to two
clkin(29,S(30)-.12,.38,.21);wind(S(30)-.1,A(41,0)+.85,.12);clk_(S(30),A(31,0)+.1,.5,.09);creak(S(30)-.08,.12,.4);walk(S(30),S(31)-.4,.40,.10);flameS(S(30),S(41)-.1,.018)
snor(S(31)-.2,.09,5);pop(A(31,0)-.03,.20,4);f(whoosh(.5,-2,5200)[::-1],A(31,1)-.55,.22,0,.2);whip(A(31,1)-.10,.3,.30);thud(A(31,1)-.08,.46,-6);gasp(A(31,1)+.42,.20,6);[f(whoosh(.22,4,5200),S(32)+t,.10,-.2,.15) for t in(.42,.66)];heartS(A(31,1)+.55,S(34)-.2,.24);[snor(t,.08,5) for t in(S(33)+.6,S(33)+2.4)]
heartS(S(34)-.1,S(37)-.2,.24);[creak(S(34)+t,.08,-.2,k) for t,k in((.25,0),(1.0,3))];cloth(S(35)-.05,.07)
squeak(A(37,3)-.05,.05);cloth(S(37)+.2,.10);pop(A(38,1)-.1,.16,3);whip(A(38,5)-.1,.2,.18);meow(A(38,5)+.42,.13,3);laugh(A(38,5)+.05,.05,9,.7)
squeak(A(39,1)-.05,.04);hush(S(39)-.2,S(42)-.3,.05);[thud(S(39)+i*.69,.18,-9) for i in range(5)]
G_=A(41,0)-.04
[(f(whoosh(.24,3,5200),G_+d-.03,.15,.1,.2),f(grain(.05,900,5200,.012),G_+d,.10,.1,.2)) for d in(0,.36,.70)]
f(whoosh(.5,1,4200),G_+.85,.26,0,.3);hush(G_+.95,G_+1.6,.05);heartS(G_+1.02,G_+1.5,.30);tick(G_+1.36,.12,-4);tick(G_+1.50,.08,-6)# the candle is out
matchS(G_+1.50,.26);f(whoosh(.7,-4,3200),G_+1.54,.26,.2,.4);thud(G_+1.56,.40,-7);cloth(G_+1.68,.16);gasp(E(41)+2.05,.20,6);cloth(E(41)+2.1,.17);[sob(E(41)+2.4+i*.28,.05,6) for i in range(2)]
# two: the lights
clkin(42,S(43)-.12,.36,.20);wind(S(43)-.1,A(43,1),.12);powerup(A(43,1)-.10,.34)
for i in range(9):click(A(43,1)-.06+.75*(i/9)**.9,.24,1+i%4,.6*(-1)**i*(i/9))
shim(A(43,1)+.1,.12,3);chirp(A(43,1)+.6,.06,.5);crick(S(44),S(46)-.2,.014)
f(fx('Effects/paperdoor_openclose.ogg',-3,None,4200,z=.6,fade=.2),S(44)-.02,.36,.1,.2);click(S(44)-.06,.34,-5);laugh(S(44)+.6,.15,1,1.6,-.15);laugh(S(44)+.9,.12,7,1.5,.15,'2');walk(S(44)+.45,S(44)+1.4,.27,.11);walk(S(45)-.1,A(45,2)+.05,.15,.17,1);cloth(A(45,2)+.02,.28);thud(A(45,2)+.05,.16,2);sob(A(45,2)+.75,.12,3)
[pop(A(46,4)+i*.13,.15,3+2*i) for i in range(3)];smack(S(48)-.38,.26);shim(S(48)-.34,.09,3);cloth(A(49,1)-.1,.10);cloth(S(50)-.05,.06)
# and then nothing
clk_(E(53)+.6,E(53)+4.0,.5,.12);wind(E(53)+.5,E(53)+4.05,.13);paper(E(53)+1.15,.10)
