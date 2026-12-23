# «صرت أفهم القطاوة»: V1 sound, the funny one. A skipping tune in C at 116 on plucked strings, bells and a whistle; a tiptoe in A minor for the black cat; a run; a feast; a lullaby
import studio,os
studio.E8=60/116/2
HAP=[76,0,79,84, 0,83,84,0, 81,0,79,76, 0,74,76,0, 77,0,81,86, 0,84,83,0, 79,81,83,84, 0,79,72,0]
HB=[(48,43),(45,40),(41,43),(43,48)];HC=[(60,64,67),(60,64,69),(60,65,69),(59,62,67)]
SNK=[69,0,72,76, 0,75,76,0, 72,0,71,69, 0,68,69,0, 74,0,77,81, 0,80,77,0, 76,0,74,71, 0,68,69,0]
NB=[(45,40),(45,40),(38,41),(40,45)];NC=[(60,64,69),(60,64,69),(62,65,69),(59,64,68)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','152.6'))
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
LUL=[76,0,0,79, 0,0,84,0, 0,83,0,0, 81,0,79,0, 77,0,0,81, 0,0,79,0, 0,76,0,0, 74,0,0,0]
LCH=[(48,55,64),(48,55,64),(45,52,60),(45,52,60),(41,53,60),(43,53,59),(48,55,64),(43,55,59)]
def lull(a,z,g=1.,pad=0,flute=0,k=0,slow=1.25):
    t=G(a)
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
# ================= SCORE
arp(M,[60,64,67,72,76,79,84,88],.05,.07,g=.34);st('vtrem',[72,76],.0,1.7,.05,.3);st('csus',[48,55],.0,1.7,.12,.3)
hap(1.62,5.4,lead=.9,comp=1,counter=.8,perco=1.2);wh(2.6,5.3,.09,4);arp(M,[67,72,76,79,84],4.2,.05,g=.26)
st('csus',[43,55],5.5,6.7,.12,.2);st('vtrem',[67,74],5.6,6.75,.06,.3);fan(5.98,.62);xr(7.55,(72,79),.2,.16)
hap(7.45,8.95,lead=.4,comp=1,perco=.8,bars=2);wah(9.62,(55,54,53),.2,.2)
hap(10.65,11.9,lead=1,comp=1,counter=.8,perco=1);snk(12.6,15.5,lead=.7,comp=1,counter=.8,perco=.8);xr(13.0,(84,79,76),.09,.14)
snk(16.45,18.3,lead=0,comp=1,counter=1,perco=.6);st('vtrem',[79,84],17.8,18.4,.05,.1);arp(M,[60,67,72,76,79,84,91],18.36,.05,g=.3);st('vsus',[72,79],18.4,19.65,.06,.3);snk(19.75,22.2,lead=.7,comp=1.1,counter=1,perco=.9,bars=1);wah(22.5,(55,52),.22,.22)
fan(23.28,.45);hap(23.9,26.4,lead=1.05,comp=1.1,counter=1,perco=1.5);clapm(23.9,26.4,.10)
lull(26.5,27.0,g=.8);st('vtrem',[74,79],27.0,28.4,.06,.3);arp(M,[67,71,74,79,83],27.1,.09,g=.22);wah(28.5,(58,57,56,55),.19,.26)
hap(29.45,30.55,lead=.5,comp=1.2,perco=1.4);wah(30.85,(55,54,53,52),.2,.22);st('ctrem',[44,45],32.2,33.35,.13,.1);xr(32.3,(69,70,71,72,73,74,75,76),.12,.10);snk(33.5,35.5,lead=.8,comp=1,counter=1,perco=.7);wah(35.62,(53,52),.2,.18)
st('csus',[43],36.5,38.6,.08,.4);drops(37.52,(91,88),.14,.24);st('vtrem',[83,84],37.5,38.65,.03,.4);drops(38.75,(84,88,91),.13,.3)
snk(40.5,42.6,lead=.5,comp=1,counter=.8,perco=.5);play(M,'vpz',60,R(42.25),.6,None,.3)
hap(42.75,44.5,lead=1,comp=1,counter=1,perco=1);arp(M,[72,76,79,84],43.62,.05,g=.26);snk(44.7,47.35,lead=.35,comp=1,counter=.9,perco=.8);stab(47.86,(43,50,55,59),.22)
fan(48.46,.95);st('vtrem',[72,79],48.6,49.95,.07,.2);wah(50.0,(58,57,56,55),.26,.28);xr(51.3,(67,64,60),.13,.16)
hap(51.9,54.0,lead=1,comp=1,counter=.8,perco=1);hap(54.0,56.3,lead=.5,comp=1.1,perco=1.4,bars=2);wah(55.5,(57,55,53),.22,.18);snk(56.5,61.0,lead=.75,comp=1,counter=1,perco=.8)
# what the cats tell her
snk(61.15,63.55,lead=1,comp=1.1,counter=1,perco=1);snk(63.6,65.2,lead=.8,comp=1,counter=1,perco=.8,bars=1)
lull(65.3,68.0,g=.8,flute=.7);stab(68.42,(45,51,57,60),.26);hap(68.7,70.2,lead=.6,comp=1.2,perco=1.6);snk(70.35,74.5,lead=1,comp=1,counter=1,perco=1);snk(74.6,77.9,lead=.9,comp=1,counter=1,perco=.9,bars=2);xr(75.95,(79,72,65),.06,.2)
hap(78.1,81.1,lead=1.15,comp=1.2,counter=1,perco=1.9);wh(78.1,81.1,.10);clapm(78.1,81.1,.12)
# the black one: light suspense
hap(81.25,81.95,lead=.6,comp=.8);st('ctrem',[45,46],82.05,83.3,.10,.1);st('vtrem',[76,77],82.05,83.3,.05,.1);stab(83.32,(45,51,57,60),.30);st('csus',[45,52],83.5,88.4,.11,.4)
for t,m in((83.9,45),(84.42,40),(84.94,45),(85.46,40),(85.98,41),(86.5,41),(87.02,40),(87.54,40)):play(M,'bass',m,G(t),.7,None,.6);play(M,'cpz',m+12,G(t),.6,None,.3)
[play(M,'bsn',m,R(t),.6,.4,.26) for t,m in((84.4,57),(84.9,56),(85.4,57),(86.4,60),(86.9,59),(87.9,57))];drops(86.1,(81,80),.09,.5)
hap(88.6,90.95,lead=.9,comp=1.1,counter=1,perco=1.5);snk(91.05,92.7,lead=.4,comp=.9,perco=.6);st('vtrem',[76,77],91.8,92.84,.05,.4);stab(92.84,(45,51,57,60),.34);st('ctrem',[45,46],92.9,96.4,.13,.4)
st('vatrem',[63,64],93.5,96.4,.06,.4);drops(95.42,(76,72,69),.14,.26);run(96.4,100.0,.8);st('csus',[45,52],96.4,100.0,.10,.3);st('vtrem',[80,81],98.2,100.0,.05,.4);st('vtrem',[84,88],100.1,102.9,.04,.6);st('csus',[43,50],100.2,102.9,.09,.5);drops(101.2,(84,86,88,91,93),.10,.26)
arp(M,[55,59,62,67,71,74,79,83],102.92,.05,g=.3);hap(103.4,105.5,lead=1,comp=1.2,counter=1,perco=1.6)
# the run
run(105.6,111.3,1.15,1);st('csus',[48,55],105.6,108.4,.10,.2);st('csus',[50,57],108.4,111.2,.12,.2);wh(105.65,111.2,.075);mode(HAP,HB,HC);sneaky(M,G(105.65),111.2,lead=.8,comp=0,bottom=0,counter=0,perco=0);st('vtrem',[79,83],109.6,111.3,.07,.6)
arp(M,[60,64,67,72,76,79,84,88,91],111.6,.06,g=.34);st('vsus',[72,76],111.7,113.5,.07,.5);st('csus',[48,55],111.7,113.5,.12,.5)
lull(113.5,117.3,g=1.2,pad=1.1,flute=1);drops(115.96,(96,93,96,93,91),.10,.11)
# the feast
fan(117.45,.7);hap(118.0,120.8,lead=1.2,comp=1.2,counter=1,perco=2);wh(118.0,120.8,.09);clapm(118,120.8,.14)
lull(120.9,123.0,g=1.2,pad=1.2,flute=1,slow=1.1);hap(123.1,126.0,lead=.8,comp=1,counter=1,perco=1);wah(126.16,(55,51),.18,.2)
hap(126.6,129.8,lead=1.3,comp=1.3,counter=1,perco=2.2);wh(126.6,129.7,.11);clapm(126.6,129.8,.16);fan(128.0,.8);st('csus',[48,55],126.6,129.8,.10,.3)
# night, and the truth
lull(129.95,135.3,g=1.0,pad=.7);play(M,'vpz',60,R(135.98),.6,None,.4);play(M,'glock',84,R(136.02),.5,None,.16,.5);snk(136.2,137.3,lead=0,comp=.8,counter=1)
hap(137.45,139.5,lead=.8,comp=1,counter=1,perco=.8);snk(139.55,140.65,lead=.6,comp=.9,counter=.9);lull(140.75,142.2,g=1.1,flute=.8)
snk(142.4,145.1,lead=.55,comp=.8,counter=.9);st('csus',[43],145.2,146.05,.08,.1);play(M,'bass',45,R(145.95),.7,None,.6);stab(146.52,(45,51,57,60),.20)
snk(146.2,147.9,lead=.7,comp=.9,counter=1,bars=2);st('vtrem',[80,81],147.8,149.15,.05,.5);st('ctrem',[44,45],147.9,150.95,.12,1.0);stab(149.2,(44,50,56,59),.30);st('vtrem',[83,84],149.2,150.96,.08,.05)
[play(M,k,m,R(151.68),.8,None,g,.4,0) for k,m,g in(('cpz',48,.7),('vpz',64,.5),('vpz',67,.5),('bass',48,.8),('xylo',84,.25))]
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
# the morning
f(whoosh(1.5,-5,3000),.05,.24,-.2,.4);[pop(.3+i*.22,.10,4+i*2,-.4+.2*i) for i in range(4)];chirp(.7,.05,-.5);f(whoosh(1.0,0,4800),1.95,.34,0,.3);f(fx('Machines/generator-tug-1.ogg',3,None,2600,z=.8,fade=.3),2.6,.08,-.4,.2)
f(whoosh(.6,5,7000),3.36,.42,.2,.2);boing(3.4,.10,7,.4,-.3);cloth(4.5,.16);cloth(5.0,.14,-2)
cloth(5.45,.2);slide(5.96,62,84,.85,.17);boing(5.95,.24,0);cloth(6.5,.16);[boing(t,.10,5+i%2*3,.3) for i,t in enumerate((7.5,7.95,8.4))];click(7.52,.3,3);f(fx('p:Ratchet1-Fast*',4,None,6000,z=.25,fade=.1),7.5,.12,-.3,.2);pop(7.8,.2,4,-.3)
slide(8.92,86,55,.38,.24);thud(9.30,.9,-3);f(fx('Items/Toys/card_tube_bonk.ogg',-4),9.30,.5,0,.2);boing(9.36,.30,-4,.8);[chirp(9.55+i*.55,.06,-.3+.3*i) for i in range(2)]
# Noura and her nose
whip(10.6,.4,.26);laugh(10.75,.05,6,.7);shim(11.4,.16,2);f(whoosh(.8,6,8000),11.4,.18,0,.4);pop(11.96,.34,-2);[boing(t,.08,9,.35,.3) for t in(12.7,13.75,14.75)];f(fx('Animals/mouse_squeak.ogg',-3,None,6000,z=.3),14.92,.14,.2,.2)
f(cry('female_sneeze_1',2,1.05),15.53,.40,.1,.25);f(whoosh(.5,3,7000),15.62,.36,.1,.2);laugh(15.8,.07,8,.6,-.3)
# grandfather
whip(16.42,-.3,.24);[f(fx('p:Triangle6-HitM*',-3+i),17.5+i*.22,.05,.3,.5) for i in range(4)];f(whoosh(.9,2,6000),18.28,.46,.2,.4);[chirp(18.76+i*.56,.17,.2) for i in range(2)];whip(19.68,-.3,.3)
f(fx('Items/Toys/pushHornHonk.ogg',-3),20.56,.20,-.3,.3);[f(fx('p:Cowbell1*',5,None,7000,z=.3,fade=.1),20.6+i*.143,.10,.5,.2) for i in range(7)];f(fx('Items/Toys/pushHornHonk.ogg',-1),21.1,.16,-.3,.3);boing(22.4,.16,3,.5)
# Rima is ten
pop(23.32,.34,-3);[pop(23.5+i*.17,.12,2+i*2,.3*(-1)**i) for i in range(5)];f(fx('Items/Toys/pushHornHonk.ogg',5),23.4,.12,.4,.2);claps(24.6,26.4,.05,8);laugh(25.6,.05,5,.8)
cloth(26.6,.16);shim(27.12,.13,3);slide(28.42,72,60,.4,.10);cloth(29.45,.2);boing(29.94,.28,2);slide(29.98,65,82,.42,.14);thud(30.62,.85,-2);boing(30.68,.24,-5,.8);[f(fx('p:Triangle6-HitM*',5+i*2),30.95+i*.16,.05,.2,.4) for i in range(4)]
[f(fx('p:Ratchet1-Slow*',3,None,5000,z=.5,fade=.1),t,.07,0,.2) for t in(32.25,32.8)];slide(32.3,60,71,1.0,.05);f(fx('Effects/paperdoor_openclose.ogg',-6,None,3500,z=.7,fade=.2),33.38,.32,.4,.2);f(fx('p:Guiro-Slow*',-6,None,3000,z=.5,fade=.2),33.4,.12,.4,.2);pop(35.6,.16,3,-.3)
# the voice
shim(37.52,.10,1);meow(37.6,.12,4,.35,.5,.5);mrr(38.74,.16,2,.3);cloth(39.0,.12,2);whip(40.5,.4,.3);whip(41.28,-.4,.3);whip(41.98,.2,.26);boing(42.25,.12,8,.4);pop(43.6,.24,3);mrr(43.3,.18,0);meow(44.42,.14,-1,.26,0,.2,1)
[f(fx('k:glass_001.wav',-2+i%2,None,6500),46.5+i*.157*2,.15,-.2,.2) for i in range(3)];slide(47.42,84,58,.42,.2,.2);thud(47.86,.9,-2);boing(47.9,.28,-2,.8,.3)
cloth(48.45,.3);f(swell(.8,'p:susCymb1-cresc-Short*'),48.5,.18,0,.3);f(fx('p:cymbal-crash1*',0,None,9000,z=1.6,fade=.8),49.5,.09,0,.4);slide(50.0,70,52,.7,.12);meow(51.2,.28,1,.5,.3);[f(fx('Effects/card_drag.ogg',7,900,5000,z=.12,fade=.05),t,.07,.3,.1) for t in(50.3,51.2,51.5)]
# school
[f(fx('p:Triangle6-HitM*',-5),51.88+i*.07,.07,.3,.4) for i in range(9)];pop(52.96,.2,3,.3);laugh(54.35,.08,5,1.2);laugh(55.5,.22,5,1.2);laugh(55.55,.12,8,1.0,.4,'2');[thud(55.03+i*.12,.22-.02*i,1+i) for i in range(4)];laugh(56.45,.15,6,1.6,-.2,'2')
meow(60.06,.2,7,.45,-.3,.2);meow(60.42,.16,10,.35,.3,.2);laugh(60.6,.08,6,.6,.3)
# gossip
whip(61.05,-.4);psst(61.2,63.4,.06,-.3);[mrr(t,.13,s,p) for t,s,p in((61.4,2,-.5),(61.85,5,-.2),(62.3,-1,0),(62.8,3,-.4),(63.2,6,-.1))];psst(63.8,65.2,.07,-.3);mrr(64.5,.10,3,-.3)
f(cry('snore1',-2,2.0),65.35,.30,.2,.2);f(cry('snore3',-3,1.9),66.75,.28,.2,.2);[f(fx('p:Guiro-Fast*',-9,None,1800,z=.3,fade=.1),t,.04,.2,.1) for t in(65.8,67.2)];pop(68.05,.12,8,.3)
whip(68.12,.2,.22);f(whoosh(.36,3,6000),68.76,.5,.1,.15);thud(69.15,.5,4);f(fx('Effects/balloon_hits.ogg',-5,None,3000,z=.3),69.15,.3,.1,.15);boing(69.25,.2,2,.6)
whip(70.22,.4);psst(70.5,71.6,.05,.3);meow(71.5,.10,-3,.24,.4,.2,1);f(fx('Items/toolbox_open.ogg',-3,None,4500,z=.5,fade=.15),71.82,.2,.3,.15);[crunch(t,.20,.1) for t in(72.62,72.95,73.28,73.62,73.96,74.25)];boing(73.12,.07,10,.3)
whip(74.5,-.4);mrr(75.0,.14,0,.1);click(75.95,.5,-3);f(fx('p:Ratchet1-Fast*',6,None,6000,z=.14,fade=.05),75.95,.22,0,.2);[f(fx('k:tick_001.wav',0),t,.12,.2,.2) for t in(76.2,76.5)];cloth(76.7,.22);f(cry('whistle_1',0,.9),77.2,.16,.2,.25)
whip(77.98,.4);walk(78.1,81.1,.185,.13,2);rustle(78.1,81.1,.09,.05);[meow(t,.09,s,.3,p,.3) for t,s,p in((79.0,4,-.5),(80.2,-1,.5))]
# the black cat
f(whoosh(1.0,-9,1500),82.0,.30,0,.5);f(whoosh(.3,-3,3500),83.05,.34,0,.3);thud(83.32,.62,-8);meow(84.35,.22,-7,.8,0,.5,2);[f(fx('k:tick_00%d.wav'%(1+i%2),-5,None,4200),86.15+i*.29,.17,.3,.3) for i in range(8)];[f(fx('p:Triangle6-HitM*',-12),86.2+i*.42,.09,.2,.6) for i in range(4)]
# the souq
whip(88.5,.4);crowd(88.5,92.7,.12);crowd(93.4,101.0,.10,2);walk(88.8,91.0,.21,.07);[f(fx('p:Cowbell1*',2+i*3,None,6000,z=.25,fade=.1),t,.04,.5*(-1)**i,.4) for i,t in enumerate((88.9,89.5,90.3))];f(fx('p:Sleighbells*Hit*',0),90.0,.05,-.4,.3)
f(whoosh(.5,2,5000),92.74,.4,0,.3);f(fx('Voice/Human/female_cough_1.ogg',3,400,4000,z=.2),91.8,.05,0,.3);pop(95.42,.36,-3);f(whoosh(.7,4,6500),95.4,.26,0,.4);slide(95.5,79,67,.5,.08);walk(98.15,100.1,.13,.16,-1,-.2);walk(98.2,100.1,.15,.13,-4,.3);rustle(98.1,100.1,.1,.08)
MW=[(101.0,.26,0,.6,-.5),(101.3,.22,4,.5,.5),(101.55,.22,-4,.7,-.7),(101.75,.20,7,.4,.7),(101.95,.28,2,.6,0),(102.15,.2,-2,.5,-.4),(102.3,.2,5,.5,.4),(102.5,.18,9,.35,-.2)];[meow(t,g,s,d,p,.45) for t,g,s,d,p in MW]
[pop(102.96+i*.055,.10,3+(i*5)%9,.7*(-1)**i) for i in range(16)];[meow(103.6+i*.17,.10,(i*5)%11-4,.4,.7*np.sin(i*2),.4) for i in range(5)];[meow(104.4+i*.03,.12,s,.45,p,.4) for i,(s,p) in enumerate(((0,0),(5,-.6),(-5,.6),(9,.3)))]
# the run
rustle(105.6,112.6,.042,.085);walk(105.6,112.0,.145,.18,1,-.2);[f(whoosh(.5,1,4600),t,.30,p,.2) for t,p in((105.55,-.3),(107.2,.4),(108.5,-.4),(109.7,.4),(111.15,0))];[meow(t,.13,s,.34,p,.35) for t,s,p in((106.2,3,.5),(107.5,8,-.4),(108.7,-2,.4),(109.4,6,-.5),(110.5,1,.3),(111.0,9,-.2))];[f(fx('k:glass_002.wav',-9,None,3500),t,.06,.5,.2) for t in(107.0,110.3)]
f(whoosh(2.0,-6,2400),111.8,.18,0,.5);chirp(112.6,.05,.5);purr(113.6,117.4,.13,.1);[mrr(t,.08,s,p) for t,s,p in((114.0,9,-.3),(115.0,12,.3))];meow(116.95,.07,14,.28,.3,.3);[pop(115.95+i*.2,.08,8+i*2,-.2+.1*i) for i in range(5)]
# the feast
claps(117.5,120.9,.10,44);crowd(117.5,120.9,.10,6);laugh(118.6,.08,2,1.6,.3);f(cry('whistle_3',2,.7),119.5,.14,-.4,.3);f(cry('whistle_2',0,.7),120.2,.10,.5,.3);[pop(117.6+i*.31,.10,i*2,.5*(-1)**i) for i in range(6)]
cloth(121.3,.26);claps(120.9,123.0,.028,20);claps(123.0,126.4,.018,14);cloth(123.4,.12);slide(125.9,74,60,.24,.10);thud(126.14,.44,1);boing(126.2,.15,3,.5)
claps(126.5,129.9,.10,44);crowd(126.5,129.9,.10,6);f(cry('whistle_1',1,.9),127.2,.12,.4,.3);pop(128.0,.36,-2);shim(128.05,.12,2);[meow(127.3+i*.33,.10,(i*7)%12-4,.35,.6*(-1)**i,.35) for i in range(7)];f(fx('p:cymbal-crash1*',0,None,9000,z=1.8,fade=.9),128.02,.10,0,.4)
# night
crick(129.9,137.3);rustle(130.4,131.1,.09,.04,.3);cloth(131.1,.12);purr(131.3,135.9,.13,.3);f(fx('p:Triangle6-HitM*',2),136.02,.06,.2,.4);[f(fx('k:glass_001.wav',5+i,None,7000),t,.08,-.3+.3*i,.3) for i,t in enumerate((137.6,138.3,138.9))];[mrr(t,.12,s,p) for t,s,p in((137.7,2,-.4),(138.4,-4,0),(139.0,1,.4))]
whip(139.45,.3,.26);meow(139.66,.26,-1,.6,0,.25);step(139.9,.12,-5,-.2);step(140.3,.10,-5,-.4,1);boing(140.5,.08,-3,.4);shim(140.76,.10,3);mrr(141.3,.12,0,.3)
crick(142.4,146.0);pop(144.2,.10,5);f(whoosh(.5,-7,2200),145.25,.14,0,.4);whip(146.0,-.4,.18);psst(146.2,147.7,.07,.2);[mrr(t,.08,3,.3) for t in(146.5,147.2)];f(whoosh(.8,-5,2600),147.7,.18,-.4,.3);f(whoosh(.35,-1,4200),149.06,.36,0,.3);thud(149.2,.4,-6)
boing(151.0,.30,-3,.55);pop(151.27,.30,0,-.2);pop(151.31,.26,3,.2);meow(151.62,.42,0,.6,0,.3);[f(fx('p:Claves1_Hit_v1_rr1*',6),t,.10,0,.2) for t in(151.74,)]
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    final(v,X,room(F,1.0,.24,.45),D,'audio/mix.wav',m_under=14.5,f_under=13.5)
