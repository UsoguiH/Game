# «ساعة جدي»: V1 sound. A ticking tune in F at 100 for plucked strings, bells and clarinet; a D minor tiptoe for the watch; one lullaby for grandmother that loses its notes; nothing at all after «هذا أبوك»
import studio,os
studio.E8=60/100/2
HAP=[65,0,69,72, 0,70,69,0, 67,0,70,74, 0,72,70,0, 69,0,72,77, 0,76,74,0, 72,70,69,67, 0,64,65,0]
HB=[(41,48),(43,38),(45,41),(48,41)];HC=[(57,60,65),(58,62,67),(57,60,65),(58,60,64)]
SNK=[69,0,74,73, 0,74,77,0, 76,0,74,70, 0,69,67,0, 69,0,70,74, 0,73,70,0, 69,67,65,64, 0,61,62,0]
NB=[(38,45),(43,38),(43,46),(45,38)];NC=[(62,65,69),(62,67,70),(62,67,70),(61,64,69)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','124.83'))
R,D=warp(END);M=Bus(D);F=Bus(D);G=lambda t:Real(round(R(t)/E8)*E8)
sneaky,held,arp=[onstory(q,R) for q in(sneaky,held,arp)]
def mode(m,b,c):studio.MEL,studio.BASS,studio.CH=m,b,c
def hap(a,z,**k):mode(HAP,HB,HC);sneaky(M,G(a),z,**k)
def snk(a,z,**k):mode(SNK,NB,NC);sneaky(M,G(a),z,**k)
def st(ks,ms,a,z,g=.1,f=.3,v=.4):held(M,ks,ms,a,z,v,g,fade=f)
TA=2*np.pi;T=lambda n:np.arange(int(n*SR))/SR
# a whistled note: nearly a sine, a little breath, a little wobble
def wn(m,d):
    t=T(d+.05);f0=440*2**((m-69)/12)*(1+.006*np.sin(TA*5.6*t)*np.minimum(1,t/.15))*(1-.05*np.exp(-t/.02));p=np.cumsum(f0)/SR*TA;x=np.sin(p)+.10*np.sin(2*p)+.05*flt(rng.standard_normal(len(t)),1500,6000);return x*np.minimum(1,t/.018)*np.minimum(1,(t[-1]-t)/.05)
TA=2*np.pi
def wh(a,z,g=.10,k=0):
    t=G(a)
    while t<R(z):
        m=HAP[k%32]
        if m:M.add(wn(m+12,E8*(1.7 if not HAP[(k+1)%32] else .85)),t,g,.12,.35)
        t+=E8;k+=1
def clapm(a,z,g=.12):
    t=G(a);k=0
    while t<R(z):
        if k%4==2:M.add(CL[k%5],t,g,.2,.3);M.add(perc('Tamb1-Hit*'),t,g*.45,-.3,.3)
        t+=E8;k+=1
CL=[]
for i in range(9):
    n=int(.11*SR);x=flt(rng.standard_normal(n),700+90*i,2600+260*i)*np.exp(-np.arange(n)/SR/(.012+.0012*i));CL.append(x/np.abs(x).max())
def stab(t,ms=(48,55,60,64),g=1):
    t=R(t)
    for m in ms:play(M,'tbn',m,t,.9,None,.30*g,.4,0)
    play(M,'tuba',ms[0],t,.9,None,.42*g,.3,0);M.add(perc('Timpani/Timpani1_Hit*'),t,.4*g,0,.4)
def wah(t,ms=(58,57,56,55),d=.24,g=.3):
    for i,m in enumerate(ms):play(M,'tbn',m,R(t+i*d),.6,d*(.8 if i<len(ms)-1 else 2.6),g,.3,0);play(M,'bsn',m-12 if m>50 else m,R(t+i*d),.6,d,g*.8,.3,0)
def fan(t,g=1.):
    for d,ms in((0,(60,64,67)),(.16,(60,64,67)),(.32,(60,64,67)),(.48,(65,69,72)),(.86,(67,71,74)),(1.05,(72,76,79))):
        for m in ms:play(M,'tbn',m-12,R(t+d),.85,.5 if d>=1 else .13,.24*g,.4,0)
        play(M,'glock',ms[-1]+12,R(t+d),.6,None,.14*g,.5,.002)
def drops(t,ms,g=.16,d=.34):
    for i,m in enumerate(ms):play(M,'glock',m,R(t+i*d),.45,None,g,.8,.002);play(M,'harp',m-12,R(t+i*d),.4,None,g*.9,.6,.002)
def xr(t,ms,d=.06,g=.2):
    for i,m in enumerate(ms):play(M,'xylo',m,R(t+i*d),.6,None,g,.3,.002)
LUL=[69,0,0,72, 0,0,77,0, 0,76,0,0, 74,0,72,0, 70,0,0,74, 0,0,72,0, 0,69,0,0, 67,0,0,0]
LCH=[(41,48,57),(41,48,57),(38,50,57),(38,45,53),(46,53,62),(41,48,57),(43,50,58),(48,52,58)]
def lull(a,z,g=1.,pad=0,flute=0,k=0,slow=1.25):
    g*=1.75;t=G(a)
    while t<R(z):
        m=LUL[k%32]
        if m:
            play(M,'glock',m+12,t,.5,None,.17*g,.6,.002);play(M,'harp',m,t,.5,None,.25*g,.5,.002)
            if flute:play(M,'flute',m,t,.5,None,.16*g*flute)
        if k%4==0:
            ch=LCH[(k//4)%8];[play(M,'harp',q,t+i*.07,.42,None,.17*g) for i,q in enumerate(ch)];play(M,'bass',ch[0],t,.5,None,.34*g)
        t+=E8*slow;k+=1
    if pad:st('vsus',[60,64,67],a,z,.07*pad,.5);st('csus',[48,55],a,z,.10*pad,.5)
def run(a,z,g=1,maj=0):
    t=G(a);k=0
    while t<R(z):
        q=[48,55,52,55,48,57,53,55] if maj else [45,52,48,52,44,52,47,52]
        play(M,'cpz',q[k%8],t,.7,None,.34*g);play(M,'vpz',q[(k+3)%8]+12,t,.55,None,.22*g)
        if k%4==0:play(M,'bass',([48,45,41,43] if maj else [45,45,41,40])[(k//8)%4],t,.8,None,.7*g);M.add(perc('BDrumNewhit_v2_rr1*')*.5,t,.34*g,0,.2)
        if k%4==2:M.add(perc('Snare2-taps*'),t,.09*g,.1,.2)
        if k%2:M.add(perc('Claves1_Hit_v1_rr1*'),t,.035*g,.4,.3)
        t+=E8/2;k+=1
SAD=[74,0,0,77, 0,0,76,0, 0,72,0,0, 69,0,0,0, 70,0,0,74, 0,0,72,0, 0,69,0,0, 64,0,0,0]
SCH=[(38,50,57),(38,50,57),(36,48,55),(33,45,52),(34,46,53),(41,48,53),(43,50,58),(33,45,52)]
def sad(a,z,g=1.,flute=1,k=0,slow=1.4):
    g*=1.6;t=G(a)
    while t<R(z):
        m=SAD[k%32]
        if m:
            play(M,'harp',m-12,t,.42,None,.22*g,.6,.002)
            if flute:play(M,'flute',m,t,.45,None,.17*g*flute,.5)
        if k%4==0:
            ch=SCH[(k//4)%8];[play(M,'harp',q,t+i*.09,.35,None,.15*g) for i,q in enumerate(ch)];play(M,'bass',ch[0],t,.4,None,.3*g)
        t+=E8*slow;k+=1
# frame drum: dum .. tak tak .  dum . tak .
def duff(a,z,g=.3):
    t=G(a);k=0
    while t<R(z):
        q=k%8
        if q in(0,4):M.add(perc('BDrumNewhit_v2_rr1*'),t,g,0,.2)
        if q in(2,3,6):M.add(perc('Tamb1-Hit*'),t,g*.30,.3,.3);M.add(CL[k%5],t,g*.26,-.2,.25)
        t+=E8;k+=1
def eid(a,z,g=1.,clap=0,**k):
    hap(a,z,**{**dict(lead=g,comp=1.05*g,counter=.8*g,perco=1.1*g),**k});duff(a,z,.30*g)
    if clap:clapm(a,z,clap)
def rarp(a,z,ms=(53,57,60,65,69,72,77,81),g=.5,k='harp'):# the harp played backwards: every note swells instead of dying, and stops dead at z
    d=float(R(z))-float(R(a));B=Bus(d+1);n=int(d*SR)
    for i,m in enumerate(ms):play(B,k,m,i*d/len(ms)*.8,.6,None,1,0,.002)
    x=B.b[:n][::-1].copy();x*=(np.linspace(.25,1,n)**1.5)[:,None];x[-60:]*=np.linspace(1,0,60)[:,None];i0=int(R(a)*SR);M.b[i0:i0+n]+=x*g;M.send[i0:i0+n]+=x*g*.3
# ================= SCORE
st('csus',[41,48],.0,3.0,.12,.3);st('vsus',[72,77],.05,3.0,.04,.4);rarp(.0,1.0,(65,69,72,77,81,84),.40);[play(M,'glock',m,R(t),.45,None,.12,.8,.002) for t,m in((1.0,84),(1.3,81),(1.6,77),(2.2,79),(2.5,76),(2.8,72))];[play(M,'vpz',m,R(t),.5,None,.3) for t,m in((1.2,57),(1.8,60),(2.4,58))]
hap(3.0,4.3,lead=1.1,comp=1.1,counter=.9,perco=1);rarp(4.25,6.6,(53,57,60,65,69,72,77,81,84,89),.75);st('vtrem',[77,81],4.4,6.6,.05,.3);st('csus',[41,48],4.3,6.9,.12,.3);arp(M,[65,69,72,77,81],6.85,.05,g=.3)
hap(7.1,9.4,lead=.6,comp=1,counter=.6,perco=.7);drops(9.55,(84,81,77,73),.12,.24);st('csus',[38,45],9.5,10.5,.07,.4)
# the first turn
hap(10.55,11.5,lead=.8,comp=1,perco=.9);xr(11.6,(77,76,74,73,71,70,68),.09,.16);stab(12.62,(38,44,50,56),.26);st('ctrem',[38,44],12.7,14.6,.07,.2);wah(13.95,(56,55,54),.2,.2)
snk(14.7,15.75,lead=.9,comp=1,counter=1,perco=.6);rarp(15.8,16.9,(50,57,62,65,69,74,77),.8);arp(M,[65,69,72,77,81,84],17.0,.04,g=.28);hap(17.2,19.15,lead=1,comp=1.05,counter=.8,perco=1,bars=2)
snk(19.25,21.9,lead=.35,comp=.9,counter=0,perco=.4);[play(M,'clar',m,R(t),.5,.35,.24) for t,m in((19.5,69),(19.9,70),(20.3,69),(20.9,65),(21.3,64),(21.6,62))]
hap(22.0,23.5,lead=1.1,comp=1.1,counter=1,perco=1.1);clapm(22.0,23.5,.07)
# the second
snk(23.6,24.95,lead=.8,comp=1,counter=.8,perco=.8);wah(25.0,(56,55,54),.18,.24);rarp(25.72,26.34,(57,62,65,69,74),.8);arp(M,[65,69,72,77,81,84,89],26.4,.05,g=.3);fan(26.7,.34)
hap(27.7,28.2,lead=.7,comp=.9,perco=.5);drops(28.3,(84,81,77,73),.14,.30);snk(28.6,29.9,lead=.3,comp=.9,perco=.4)
# the third
snk(30.0,31.0,lead=.9,comp=1,counter=1,perco=1);xr(31.05,(81,79,77,76,74,72,70),.05,.2);stab(31.46,(38,44,50,56),.28);st('ctrem',[38,44],31.5,32.3,.07,.1);rarp(32.36,33.1,(50,57,62,65,69,74),.85)
lull(33.5,35.0,.7,pad=.4);drops(34.4,(81,77,74),.10,.3);snk(35.1,36.1,lead=.3,comp=.8,perco=.3);play(M,'clar',69,R(36.98),.5,.3,.24);play(M,'clar',68,R(37.25),.5,.4,.24)
sad(37.6,40.4,.75,flute=.6);st('csus',[38,45],37.6,40.5,.08,.5)
# Thursday
hap(40.65,43.95,lead=1.1,comp=1.1,counter=.9,perco=1.1);wh(40.65,43.9,.06);st('ctrem',[38,45],44.1,47.0,.09,.2);[play(M,'vpz',m,R(t),.6,None,.4) for t,m in((44.5,62),(44.8,62),(45.1,63),(45.4,63))]
run(45.6,47.95,.9);st('vtrem',[69,74],46.8,48.0,.07,.05);stab(48.02,(38,44,50,56),.42)
rarp(48.6,49.55,(50,57,62,65,69,74),.9);run(49.6,51.0,.9);rarp(51.1,52.2,(50,57,62,65,69,74,77),.95);run(52.2,53.65,1.05);stab(53.6,(38,44,50,56),.26)
run(53.7,58.3,1.1);st('ctrem',[38,45],53.7,58.4,.09,.1);st('vtrem',[74,77],55.5,58.5,.07,.05)
for i,(t,m) in enumerate(((53.70,62),(54.32,63),(54.95,64),(55.58,65),(56.22,66),(56.80,67),(57.34,68),(57.92,69))):play(M,'xylo',m+12,R(t),.7,None,.26);play(M,'tbn',m-12,R(t),.7,.35,.26);play(M,'glock',m+12,R(t),.5,None,.10)
stab(58.5,(37,44,50,57),.30)
run(58.8,60.35,1.1);st('vtrem',[74,77],58.9,60.4,.08,.02);stab(60.41,(38,45,50,57),.40);play(M,'cpz',38,R(61.4),.8,None,.6);st('ctrem',[37,44],61.4,63.1,.12,.15)
st('vsus',[65,69,72],63.4,66.6,.07,.6);lull(63.9,66.5,.95,pad=1,flute=.6,slow=1.2)
# who are you
lull(66.7,68.0,.6);st('csus',[38,45],68.0,70.7,.09,.3);play(M,'harp',62,R(68.5),.4,None,.2,.7);play(M,'harp',61,R(69.4),.4,None,.2,.7);play(M,'bass',38,R(69.9),.5,None,.35)
st('csus',[38,45,53],71.7,76.4,.09,.6);sad(72.2,76.2,.9,flute=.7);st('vsus',[62,65],74.6,78.0,.055,.8);sad(76.4,78.0,.6,flute=0,k=16)
[play(M,k,m,R(78.95+i*.075),.5,None,g,.7,.002) for i,m in enumerate((89,86,84,81,77,74,72,69,65,62)) for k,g in(('glock',.10),('harp',.24))];st('csus',[38],78.2,79.8,.07,.5)
lull(79.8,83.6,.7,slow=1.35);st('vsus',[60,65],80.8,83.7,.05,.6);st('csus',[41,48],82.2,83.7,.07,.3)
arp(M,[53,57,60,65,69,72,77,81,84],83.85,.10,g=.30);st('vsus',[65,69,72],83.8,86.2,.08,.5);lull(84.8,86.2,1.1,pad=1,flute=.7,slow=1.05);arp(M,[65,69,72,77,81,84,89],86.25,.04,g=.32);hap(86.3,87.65,lead=1.05,comp=1.05,counter=1,perco=1.1)
lull(87.75,92.3,1.2,pad=1.4,flute=1,slow=1.1);st('vsus',[69,72,77],87.8,90.6,.07,.6);st('clar' if 0 else 'csus',[38,45],90.9,92.4,.08,.6);play(M,'flute',74,R(91.3),.4,None,.16,.7);play(M,'flute',73,R(91.8),.4,None,.16,.7)
# the drawer, the album
play(M,'harp',50,R(92.6),.4,None,.24,.7);lull(92.8,94.3,.55,slow=1.3);play(M,'bass',38,R(94.45),.7,None,.5);play(M,'cpz',38,R(95.2),.6,None,.4)
lull(96.1,100.4,.85,pad=.6,flute=.6,slow=1.1);arp(M,[53,60,65,69,72,77],98.7,.08,g=.24)
lull(100.6,103.8,1.0,pad=.9,flute=.8,slow=1.05);st('ctrem',[38,45],104.2,107.1,.05,.6);[play(M,k,m,R(t),.45,None,g,.7) for t,m in((104.6,81),(105.2,80),(105.8,77),(106.5,76)) for k,g in(('glock',.12),('harp',.24))]
st('csus',[38,45],107.2,111.8,.08,.8);[play(M,'harp',m,R(t),.4,None,.24,.7) for t,m in((107.3,62),(107.9,65),(108.5,69),(109.1,68),(110.3,62),(110.9,64),(111.5,61))]
sad(111.9,116.2,1.0,flute=.7);st('vsus',[62,65,69],112.4,116.35,.09,.05);st('csus',[38,45,50],111.9,116.35,.12,.05)
# (nothing at all from «هذا أبوك» to the end)
# ================= EFFECTS: CC0 recordings, and cartoon sounds and cat voices made here from scratch
f=lambda x,t,*a:F.add(x,R(t),*a)
nz=lambda x:x/np.abs(x).max()
def whip(t,p=0,g=.34):f(whoosh(.34,1,5200),t-.14,g,p,.15)
thud=lambda t,g=.6,s=-4:f(fx('Effects/Footsteps/largethud.ogg',s),t,g,0,.25)
step=lambda t,g=.2,s=-3,p=0,i=0:f(fx(f'Effects/Footsteps/heelsclack{1+i%5}.ogg',s,None,2600),t,g,p,.15)
def walk(a,z,d,g=.18,s=-3,p=0):[step(x,g,s,p,i) for i,x in enumerate(np.arange(a,z,d))]
pop=lambda t,g=.2,s=0,p=0:f(fx('Effects/pop.ogg',s),t,g,p,.2)
shim=lambda t,g=.12,n=3:f(fx(f'p:BellTree_Stroke{n}*'),t,g,.2,.5)
click=lambda t,g=.4,s=0,p=0:f(fx('k:switch_002.wav',s),t,g,p,.12)
cloth=lambda t,g=.24,s=-4:f(fx('Effects/card_drag.ogg',s,None,4200,z=.4),t,g,.1,.2)
def slide(t,a,b,d,g=.2,p=0):# slide whistle, a and b are notes
    x=T(d);m=a+(b-a)*(x/d)**(.8 if b>a else 1.4);ph=np.cumsum(440*2**((m-69)/12)*(1+.012*np.sin(TA*7*x)))/SR*TA;y=(np.sin(ph)+.22*np.sin(3*ph)*.5+.12*np.sin(2*ph)+.04*rng.standard_normal(len(x)))*np.minimum(1,x/.02)*np.minimum(1,(d-x)/.03);f(nz(y),t,g,p,.25)
def boing(t,g=.3,s=0,d=.7,p=0):# a ruler on the edge of a desk
    x=T(d);w=10+8*x/d;ph=np.cumsum(150*2**(s/12)*(1+.55*np.exp(-x*2.2)*np.sin(TA*np.cumsum(w)/SR)))/SR*TA;y=sum(np.sin(h*ph)/h**.9 for h in range(1,9))*np.exp(-x*4.6)*np.minimum(1,x/.004);f(nz(flt(y,120,3800)),t,g,p,.2)
def meow(t,g=.3,s=0,d=.62,p=0,rv=.25,kind=0):# mi-a-ow: a buzzing throat through three moving formants
    x=T(d);u=x/d;f0=np.interp(u,[0,.12,.35,.7,1],([430,610,700,560,380],[520,760,700,740,820],[360,480,520,430,300])[kind])*2**(s/12)*(1+.012*np.sin(TA*7.5*x));ph=np.cumsum(f0)/SR*TA;y=np.zeros(len(x))
    F1=np.interp(u,[0,.15,.45,.8,1],[380,520,1050,820,480]);F2=np.interp(u,[0,.15,.45,.8,1],[2100,2700,1900,1250,900]);F3=np.interp(u,[0,.5,1],[3400,3500,3000]);k=2**(s/30)
    for h in range(1,24):
        q=h*f0;A=(1/(1+((q-F1*k)/190)**2)+.75/(1+((q-F2*k)/260)**2)+.32/(1+((q-F3*k)/380)**2)+.03)/h**.35;y+=np.where(q<11000,A,0)*np.sin(h*ph+h*h*.3)
    e=np.interp(u,[0,.07,.2,.55,.85,1],[0,.45,1,.9,.4,0]);y=(nz(y)+.05*flt(rng.standard_normal(len(x)),2000,7000))*e;f(nz(y),t,g,p,rv)
def mrr(t,g=.14,s=0,p=0):# a little chirped purr
    d=.28;x=T(d);f0=np.linspace(330,560,len(x))*2**(s/12);ph=np.cumsum(f0)/SR*TA;y=sum(np.sin(h*ph)/h for h in range(1,9))*(.55+.45*np.sin(TA*27*x))*np.sin(np.pi*x/d);f(nz(flt(y,300,5000)),t,g,p,.2)
def purr(a,z,g=.10,p=0):
    x=T(z-a);y=flt(rng.standard_normal(len(x)),60,420)*np.maximum(0,np.sin(TA*24*x))**2*(.55+.45*np.sin(TA*.55*x))*np.minimum(1,x/.3)*np.minimum(1,(x[-1]-x)/.3);f(nz(y),a,g,p,.1)
def psst(a,z,g=.05,p=0):# whispering, no words
    t=a
    while t<z:
        n=.06+.09*rng.random();x=flt(rng.standard_normal(int(n*SR)),2200+1500*rng.random(),7500)*np.hanning(int(n*SR));f(nz(x),t,g*(.6+.4*rng.random()),p,.2);t+=n+.02+.05*rng.random()
def chirp(t,g=.12,p=.2):
    for i in range(5):
        d=.07;x=T(d);ph=np.cumsum(3000+1500*np.sin(np.pi*x/d)+300*(i%2))/SR*TA;f(np.sin(ph)*np.hanning(len(x)),t+i*.105,g,p,.4)
def claps(a,z,g=.05,n=34):# people clapping, each on his own beat
    for i in range(n):
        t=a+rng.random()*.3;w=.21+.12*rng.random();q=CL[i%9];p=rng.random()*1.6-.8;k=.5+.5*rng.random()
        while t<z:f(q,t,g*k*min(1,(z-t)/.5,.3+(t-a)*2),p,.25);t+=w*(1+.12*rng.standard_normal())
def crunch(t,g=.18,p=0):
    for i in range(7):n=int(.028*SR);f(nz(flt(rng.standard_normal(n),900,5200)*np.exp(-np.arange(n)/SR/.007)),t+i*.021+rng.random()*.01,g*(1-.09*i),p,.08)
def rustle(a,z,d,g=.05,p=0):[f(fx('Effects/Footsteps/snowstep%d.ogg'%(1+i%4),5,500,6000,z=.12,fade=.05),x,g*(.7+.3*(i%3)/2),p+.5*np.sin(i),.1) for i,x in enumerate(np.arange(a,z,d))]
cry=lambda n,s=0,z=1.0:fx(f'Voice/Human/{n}.ogg',s,None,7000,z=z,fade=.15)
def crowd(a,z,g=.06,s=0):# a market far off: the recorded laugh, slowed and layered until no word is left
    q=fx('Items/Toys/sitcom_laugh.ogg',-9+s,180,1700,z=5,fade=.6);q[:int(.5*SR)]*=np.linspace(0,1,int(.5*SR));t=a;i=0
    while t<z:n=int(min(len(q),(z-t)*SR));y=q[:n].copy();k=min(n//2,int(.5*SR));y[-k:]*=np.linspace(1,0,k);f(y,t,g,(-1)**i*.5,.3);t+=1.6;i+=1
crick=lambda a,z,g=.018:[f(fx('p:Sleighbells*Hit*',14,5200,None,z=.10,fade=.05),x+d,g,-.5,.4) for x in np.arange(a,z,.9) for d in(0,.11,.22)]
laugh=lambda t,g=.14,s=4,z=1.4,p=0,n='':f(fx(f'Items/Toys/sitcom_laugh{n}.ogg',s,250,6000,z=z,fade=.4),t,g,p,.2)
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
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;X=X*np.interp(q,[60.70,60.76,61.30,61.36,70.62,70.70,71.55,71.70,116.24,116.31],[1,.05,.05,1,1,.08,.08,1,1,0])[:,None]# held breath on «وقّف», on «مين أنتم», and the stop: no music from «هذا أبوك» to the end
    final(v,X,room(F,1.0,.24,.45),D,'audio/mix.wav',m_under=14.5,f_under=13.5)
