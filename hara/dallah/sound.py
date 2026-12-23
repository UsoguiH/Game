# «دلّة جدتي»: V1 sound. An Eid dance in G at 104 for strings, bells, clarinet and frame drum; a sly E minor for the cups of truth; one lullaby that turns sad and comes back warm
import studio,os
studio.E8=60/104/2
HAP=[67,0,71,74, 0,76,74,0, 72,0,76,74, 0,71,69,0, 71,0,74,79, 0,78,76,0, 74,76,74,71, 0,69,67,0]
HB=[(43,38),(48,43),(43,40),(38,43)];HC=[(59,62,67),(60,64,67),(59,64,67),(57,62,66)]
SNK=[64,0,67,71, 0,70,71,0, 69,0,67,66, 0,63,64,0, 69,0,72,76, 0,75,72,0, 71,0,69,66, 0,63,64,0]
NB=[(40,47),(40,47),(45,40),(47,40)];NC=[(59,64,67),(59,64,67),(60,64,69),(59,63,66)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','138.49'))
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
LUL=[71,0,0,74, 0,0,79,0, 0,78,0,0, 76,0,74,0, 72,0,0,76, 0,0,74,0, 0,71,0,0, 69,0,0,0]
LCH=[(43,50,59),(43,50,59),(40,47,55),(40,47,55),(48,55,64),(43,50,59),(45,52,60),(38,50,57)]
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
SAD=[76,0,0,79, 0,0,78,0, 0,74,0,0, 71,0,0,0, 72,0,0,76, 0,0,74,0, 0,71,0,0, 66,0,0,0]
SCH=[(40,52,59),(40,52,59),(38,50,57),(35,47,54),(36,48,55),(43,50,55),(45,52,60),(35,47,54)]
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
# ================= SCORE
arp(M,[55,59,62,67,71,74,79],.04,.10,g=.30);st('vsus',[67,74],.0,1.75,.06,.4);st('csus',[43,50],.0,1.75,.13,.3);drops(.75,(86,91),.08,.3)
eid(1.62,4.45,1.0);wh(1.62,4.4,.07,0);st('csus',[43,50],4.4,6.8,.12,.3);st('vtrem',[74,79],4.6,6.8,.05,.4);arp(M,[62,67,71,74,79,83,86,91],5.80,.045,g=.32);fan(5.9,.42)
hap(7.0,9.2,lead=.45,comp=.9,perco=.5);arp(M,[67,71,74,79,83],8.45,.07,g=.24)
eid(9.35,11.05,1.1,.10);hap(11.2,12.4,lead=.6,comp=1,counter=.8,perco=.8);arp(M,[74,79,83,86,91],12.45,.05,g=.26);st('vsus',[71,74],12.5,13.6,.05,.3)
# first cup
snk(13.8,17.2,lead=.8,comp=1,counter=.9,perco=.7);arp(M,[76,79,83,88,91,95],17.28,.035,g=.26);st('vtrem',[79,82],17.35,18.55,.04,.3)
snk(18.65,20.4,lead=.45,comp=1,counter=1,perco=.7,bars=1);xr(20.55,(71,70,69,68),.2,.12);snk(20.55,22.2,lead=0,comp=1.1,counter=1,perco=.8);stab(22.38,(40,46,52,58),.26)
eid(23.2,27.1,1.1,.10)
# second
snk(27.35,29.05,lead=.8,comp=1,counter=.9,perco=.8);arp(M,[76,79,83,88,91,95],29.12,.035,g=.26);fan(29.9,.36);st('vsus',[67,71,74],29.5,31.1,.05,.3);wah(31.25,(58,57,56,55),.24,.24);snk(32.5,33.7,lead=.5,comp=1,counter=1,perco=.9)
# third
snk(33.85,35.25,lead=.8,comp=1,counter=.9,perco=.8,bars=2);arp(M,[76,79,83,88,91,95],35.32,.035,g=.26);snk(35.8,37.0,lead=.5,comp=1.1,counter=1,perco=1)
st('csus',[40,47],37.15,40.2,.09,.4);[play(M,'clar',m,R(t),.45,.5,.24) for t,m in((37.3,71),(37.8,70),(38.3,67),(39.0,64))];drops(38.65,(83,79,76),.10,.3)
# father
snk(40.3,42.1,lead=.35,comp=.9,perco=.5);st('ctrem',[40,41],42.15,44.0,.07,.3);[play(M,'bsn',m,R(t),.5,.35,.22) for t,m in((42.3,52),(42.8,51),(43.3,52))];lull(44.1,47.0,.75,pad=.5);play(M,'bass',40,R(47.2),.6,None,.5);st('csus',[40],47.2,48.3,.08,.4)
drops(48.4,(71,),.10);play(M,'bass',40,R(49.2),.5,None,.35)
st('csus',[40,47],50.9,54.0,.10,.9);play(M,'glock',76,R(51.0),.35,None,.09,.8);sad(51.8,56.8,.85,flute=.6);st('vasus' if 0 else 'vsus',[64,67],54.0,56.9,.045,1.0)
play(M,'harp',52,R(58.0),.3,None,.2,.8);sad(58.7,62.3,.7,flute=.7,k=16);st('vsus',[64,71],60.9,62.4,.04,.6)
lull(62.45,64.2,.9,slow=1.15);st('ctrem',[35,36],63.4,64.7,.13,.1);stab(64.5,(35,42,47,50),.28);st('csus',[35,42],64.6,67.0,.12,.7);[play(M,'flute',m,R(t),.5,None,.18,.6) for t,m in((65.0,71),(65.6,74),(66.2,71))]
# giving
play(M,'vpz',55,R(67.3),.7,None,.4);st('csus',[43,50],67.4,70.5,.10,.5);st('vsus',[62,67],68.8,70.5,.05,.7);[play(M,'cpz',m,R(t),.6,None,.4) for t,m in((67.9,43),(68.5,43),(69.1,45),(69.7,47))]
arp(M,[55,59,62,67,71,74],70.5,.07,g=.3);lull(70.7,73.3,1.0,pad=1,flute=.7,slow=1.05);wah(74.3,(55,54,53),.2,.16);st('csus',[45,50],75.4,76.0,.10,.1);stab(76.08,(43,50,55,59),.30);hap(76.3,77.8,lead=.7,comp=1,counter=.8,perco=1)
st('vtrem',[74,78],77.9,78.35,.05,.05);hap(78.5,79.9,lead=.55,comp=.75,counter=.7,perco=.8);[play(M,'vpz',m,R(t),.5,None,.3) for t,m in((80.0,62),(80.35,62),(80.7,64),(81.0,66))]
eid(81.3,83.0,.9);st('csus',[45,50],83.0,85.7,.12,.2);st('vtrem',[74,78,81],83.0,85.7,.07,1.2);hap(83.1,85.6,lead=.9,comp=1.1,counter=1,perco=1.5);xr(85.2,(74,76,78,79,81,83),.07,.12)
stab(85.98,(43,50,59,62),.30);fan(86.05,.62);st('csus',[43,50],86.0,87.5,.11,.4)
lull(87.6,90.1,1.0,pad=.9,flute=.9);arp(M,[55,59,62,67,71,74,79],90.15,.06,g=.32);lull(90.2,93.2,1.25,pad=1.5,flute=1,slow=1.05);st('vsus',[71,74,79],90.2,93.2,.05,.7)
hap(93.25,94.5,lead=.5,comp=.9,perco=.6);arp(M,[67,71,74,79,83,86,91],94.5,.045,g=.3);eid(94.7,96.75,1.15,.12);wh(94.7,96.7,.08)
# one cup left
drops(97.0,(83,79),.13,.5);st('csus',[43],96.95,98.6,.08,.5);lull(98.7,102.1,.65,pad=.5);hap(102.2,103.7,lead=.5,comp=.9,perco=.4);play(M,'clar',67,R(104.0),.5,.3,.22);play(M,'clar',66,R(104.35),.5,.6,.22)
eid(105.2,107.6,1.1,.14);st('ctrem',[43,50],107.75,109.6,.08,.7);arp(M,[79,83,86,91,95],110.05,.05,g=.22)
lull(110.2,114.35,1.45,pad=1.5,flute=1,slow=1.05);st('vsus',[71,74,79],111.2,114.35,.10,.02);arp(M,[55,62,67,71,74,79],110.2,.07,g=.34)
# (nothing at all from «كان لي» until the office)
for t,m in((117.8,40),(118.35,47),(118.9,40),(119.6,47),(120.15,40),(120.7,46)):play(M,'bass',m,R(t),.7,None,.55);play(M,'cpz',m+12,R(t),.5,None,.26)
[play(M,'clar',m,R(t),.5,.35,.22) for t,m in((118.1,64),(118.45,67),(118.8,71),(119.7,70),(120.05,69),(120.5,67))];stab(119.26,(40,47,52,56),.20)
lull(121.4,124.7,1.0,pad=1.1,flute=.8,slow=1.05);snk(124.85,126.9,lead=.7,comp=1,counter=.9,perco=.6);xr(127.55,(83,81,79,78,76,74,72),.06,.12);snk(128.0,129.0,lead=0,comp=.9,perco=.5);drops(128.2,(86,91),.12,.12)
snk(129.1,131.6,lead=1,comp=1.1,counter=1,perco=1.1);wah(131.55,(55,54),.2,.2)
lull(132.1,134.6,.55);play(M,'glock',95,R(134.85),.5,None,.18,.6);[play(M,'vpz',m,R(t),.5,None,.3) for t,m in((135.5,62),(135.8,66),(136.1,67))]
stab(136.99,(40,46,52,58,64),.34);st('vtrem',[82,83],137.0,138.02,.09,.01);[play(M,k,m,R(138.03),.8,None,g,.35,0) for k,m,g in(('cpz',43,.7),('vpz',62,.5),('vpz',67,.5),('bass',43,.8),('xylo',79,.25))]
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
# the pot, the sky, the door
coals(0,1.7,.11);steamy(.05,1.6,.09);f(whoosh(1.1,2,5200),1.0,.34,0,.4)
for i,(d,p) in enumerate(((0,-.5),(.35,.5),(.8,-.1),(1.15,.6),(1.45,-.6),(1.8,.2))):rise(1.7+d,.28,.05,p);boom(1.98+d,.22,p)
crowd(1.7,4.4,.08,4);laugh(2.5,.03,6,.9,.4);f(whoosh(.9,-1,4400),3.4,.32,0,.3);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),3.85,.28,.1,.3);f(whoosh(.5,4,6500),4.28,.36,0,.2)
coals(4.6,6.8,.06);shim(5.86,.20,3);f(whoosh(.7,6,8000),5.84,.24,0,.4);pop(5.9,.2,-2)
whip(6.92,-.4,.24);clink(7.7,.07,-9,-.2);cloth(8.45,.34);shim(8.52,.14,2);whip(9.3,.3,.24);claps(9.4,11.1,.06,22);crowd(9.4,11.1,.07,5);laugh(9.9,.06,5,1.1,.3)
whip(11.1,-.3,.2);step(11.3,.12);step(11.7,.12,-3,0,1);[clink(12.52+i*.07,.06,4+i*2) for i in range(3)];pop(12.46,.2,4)
# first cup
whip(13.7,.4);pour(13.98,15.0,.20);steamy(13.9,15.0,.05);pour(15.05,15.5,.10,.2);clink(15.6,.08,2,-.2);sip(16.12,.24,-3);truthS(17.3)
slide(18.7,76,66,.35,.08);pop(18.64,.18,2,.2);boing(19.85,.16,-4,.5);cloth(20.02,.3);pop(20.52,.3,-3);[tick(20.66+i*.052,.10,i%5) for i in range(20)];gulp(21.0,.2,-5);gulp(21.5,.2,-6)
gasp(22.4,.2,3);f(whoosh(.3,2,6000),22.3,.34,0,.2);laugh(22.75,.10,4,1.0);laugh(23.3,.20,4,2.4,-.2);laugh(23.6,.14,0,2.4,.3,'2');laugh(24.9,.12,7,1.6,.2);[f(fx('Effects/pop.ogg',-8),t,.10,.2,.2) for t in(23.6,24.0,24.4,24.8)]
f(whoosh(.35,2,5200),25.4,.42,-.2,.15);thud(25.72,.6,5);boing(25.75,.22,3,.5,-.3);laugh(25.95,.12,5,1.2,.2);meow(26.4,.10,5,.35,-.4,.2)
# second
whip(27.32,.4);step(27.5,.1);pour(27.62,28.1,.12,.1);clink(28.25,.09,0,.2);sip(28.45,.22,-6);truthS(29.13)
shim(29.95,.10,1);f(fx('p:Triangle6-HitM*',3),30.4,.07,.2,.5);whip(31.16,0,.24);[f(fx('p:Ratchet1-Slow*',2+i%2,None,5200,z=.36,fade=.08),31.2+i*.37,.12,0,.15) for i in range(4)];[paper(31.4+i*.37,.18,0,1) for i in range(4)];pop(31.95,.30,-1,.3);click(31.96,.3,3)
f(fx('p:Guiro-Slow*',-4,None,3500,z=.35,fade=.1),32.72,.12,.2,.2);clink(33.0,.12,-10,.2);boing(33.02,.16,-2,.6,.2);cloth(32.76,.26);laugh(33.05,.08,4,.7,-.3)
# third
whip(33.76,.4);pour(33.95,34.35,.11,.2);sip(34.55,.22,4);truthS(35.33);f(whoosh(.3,3,5600),35.66,.22,0,.2)
smash(35.86,.30);walk(36.0,36.8,.13,.13,4,-.2);f(fx('Effects/card_drag.ogg',-7,None,3000,z=.55,fade=.1),36.15,.24,.1,.1);pop(36.5,.26,-2,-.3);boing(36.75,.12,7,.4)
meow(38.2,.20,2,.75,.1,.3,2);mrr(39.42,.10,-3,-.1);pop(38.9,.09,10);[tick(39.55,.05)]
# father's turn
walk(40.25,41.55,.24,.14,0,0);clink(41.6,.07,3);[tick(42.25+i*.45,.16,-4+(i%2)*2) for i in range(5)];cloth(42.35,.12);cloth(43.0,.12);clink(44.3,.09,1,.2);f(fx('p:Triangle6-HitM*',4),45.95,.05,.2,.4);sip(47.45,.20,-7)
coals(48.2,50.3,.09);[f(fx('p:Triangle6-HitM*',-14),t,.04,0,.6) for t in(48.95,)]
f(whoosh(1.0,-9,1400),50.7,.24,0,.5);[paper(52.4+i*.07,.13,.5*(-1)**i,-1) for i in range(8)];[tick(52.56+i*.022,.05,i%4) for i in range(28)];scr(53.34,53.66,.20);thud(53.68,.3,-6)
f(whoosh(.5,-5,2600),53.95,.20,0,.4);rain(54.0,56.95,.10);boom(54.6,.10,.5);meow(55.75,.07,3,.5,0,.4,2)
gasp(56.98,.14,2);clink(57.3,.16,-3,-.3);clink(57.6,.20,-6,-.3);[clink(57.78+i*.13,.09-.02*i,-8+i,-.3) for i in range(4)];coals(57.6,61.0,.05);cloth(59.1,.14)
f(fx('p:Triangle6-HitM*',-3),61.75,.04,.2,.6);laugh(62.5,.05,8,.8,-.3);chirp(62.7,.03,.4);f(whoosh(1.2,-8,1800),63.35,.42,0,.4);thud(64.5,.6,-9);boom(64.5,.24);f(fx('p:Guiro-Slow*',-12,None,1600,z=.9,fade=.3),64.75,.14,0,.3);[thud(64.7+i*.17,.14,-2+i) for i in range(3)]
# giving
whip(67.16,-.3,.26);cloth(67.3,.24);step(67.62,.34,-6);step(67.72,.26,-6,0,1);cloth(70.55,.10);f(whoosh(.4,1,5000),70.66,.26,0,.2);[paper(71.25+i*.13,.17,.3*(-1)**i,3) for i in range(9)];thud(71.2,.22,6);[f(fx('Effects/card_drag.ogg',5,800,6000,z=.10,fade=.04),t,.10,0,.1) for t in(72.0,72.12,72.24)];pop(72.36,.24,-2)
whip(73.4,.4);f(fx('p:Guiro-Fast*',-3,None,4000,z=.2,fade=.08),74.05,.10,.2,.2);thud(74.98,.18,6);f(whoosh(.4,2,5200),75.42,.3,.2,.15);paper(76.02,.22);thud(76.08,.55,-2);coinsS(76.1,76.5,5,.08);f(whoosh(.35,4,6000),76.58,.2,-.2,.15);paper(76.95,.12,-.2)
f(whoosh(.3,1,5000),77.92,.28,0,.15);smash(78.36,.42);coinsS(78.38,79.5,22,.09);boing(78.4,.12,6,.5);mrr(79.35,.13,3,-.2);coin(79.62,.12,3,-.1)
whip(79.94,.4);psst(80.1,80.7,.05,.2);gasp(80.66,.12,5);[pop(80.62+i*.09,.08,3+i*2,.4*(-1)**i) for i in range(4)];walk(81.35,83.0,.19,.18,-2,.3);walk(81.5,83.0,.23,.13,1,.4);crowd(81.3,85.6,.08,4);laugh(82.2,.05,1,.9,.4)
[(paper(83.1+i*.21,.20,.5*(-1)**i,i%3),f(whoosh(.22,5,6000),83.02+i*.21,.14,.5*(-1)**i,.1)) for i in range(9)];coinsS(83.2,85.0,14,.07);f(whoosh(.4,2,5000),84.98,.26,0,.2);stamp(85.98,.5);claps(86.1,87.5,.09,38);crowd(86.05,87.5,.09,6);laugh(86.3,.07,3,1.2,.3);[pop(86.05+i*.07,.10,2+(i*5)%9,.6*(-1)**i) for i in range(9)];f(cry('whistle_2',0,.7),86.7,.06,.5,.3)
cloth(88.0,.12);cloth(90.0,.26);cloth(90.2,.22,-2);mrr(91.4,.08,2,.4);laugh(91.2,.05,3,1.5)
whip(93.18,-.2,.16);shim(94.6,.18,3);f(whoosh(.5,5,7000),94.45,.26,0,.3);claps(94.8,96.8,.07,26);laugh(95.3,.06,5,1.2,.3)
# her turn
clink(97.0,.16,-2,.1);coals(96.9,98.6,.04);[f(fx('p:Triangle6-HitM*',2),t,.04,.2,.5) for t in(99.0,)];pour(102.48,103.3,.17,-.1);clink(103.5,.09,1);cloth(104.0,.10);cloth(104.35,.10);pop(105.7,.14,2,-.3);pop(106.1,.14,5,.3);pop(106.45,.14,7);claps(105.25,107.7,.09,30);meow(107.0,.09,5,.4,.4,.2)
clink(108.45,.12,0);sip(109.38,.26,2);shim(110.05,.13,2)
# silence
f(fx('p:Triangle6-HitM*',9),114.98,.05,.2,.5);boing(115.46,.07,-9,.5);f(fx('p:Guiro-Fast*',2,None,5000,z=.12,fade=.05),116.12,.06,0,.2);[f(grain(.012,900,4200,.003),116.28+i*.036,.05,.1+.02*i,.1) for i in range(15)];slide(116.82,88,86,.42,.05);mrr(117.32,.09,-2);smash(117.62,.42)
# the office
whip(117.78,-.3,.24);f(whoosh(.3,-1,4400),119.08,.22,0,.2);stamp(119.25,.45);pop(119.28,.2,-2);slide(119.55,79,69,.32,.09);boing(119.85,.10,4,.4)
click(125.3,.4,-2);cloth(125.4,.16);paper(125.7,.14,.2);shim(126.05,.07,2);paper(126.95,.24,0,-2);scr(127.55,128.02,.30);click(128.03,.2,3);pop(128.2,.18,3)
[(f(whoosh(.24,5,6400),129.13+i*.135,.13,.4*np.sin(i*2),.1),paper(129.58+i*.135,.15,0,i%3)) for i in range(13)];click(131.6,.55,-4);cloth(131.5,.2)
coals(131.9,134.0,.07);sip(132.75,.24,2);clink(133.95,.06,1);f(fx('p:Triangle6-HitM*',12),134.85,.11,.2,.5);pop(134.84,.10,9);sip(136.02,.22,2)
f(whoosh(.35,3,6500),136.84,.4,0,.2);gasp(137.05,.24,6);f(fx('p:cymbal-crash1*',0,None,8000,z=1.0,fade=.5),137.0,.07,0,.3)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;X=X*np.interp(q,[114.50,114.60,117.68,117.76],[1,.03,.03,1])[:,None]# the stop: not even an echo after «كان لي»
    final(v,X,room(F,1.0,.24,.45),D,'audio/mix.wav',m_under=14.5,f_under=13.5)
