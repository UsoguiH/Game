# «جهاز أخوي الصغير»: V1 sound. Few notes at night so that the singing in the box is what one hears; low open fifths under it; a warm lullaby when mother forgives; nothing but his voice at the end
import studio,os
studio.E8=60/108/2
HAP=[74,0,71,74, 0,79,78,0, 76,0,72,76, 0,81,79,0, 78,0,74,78, 0,81,83,0, 79,78,76,74, 0,71,67,0]
HB=[(43,50),(48,43),(50,45),(43,50)];HC=[(59,62,67),(60,64,67),(60,62,66),(59,62,67)]
SNK=[71,0,76,75, 0,76,79,0, 78,0,76,72, 0,71,69,0, 71,0,72,76, 0,75,72,0, 71,69,67,66, 0,63,64,0]
NB=[(40,47),(45,40),(45,48),(47,40)];NC=[(59,64,67),(60,64,69),(60,64,69),(59,63,66)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','140.34'))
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
LCH=[(43,50,59),(43,50,59),(40,52,59),(40,47,55),(48,55,64),(43,50,59),(45,52,60),(50,54,60)]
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
def rarp(a,z,ms=(53,57,60,65,69,72,77,81),g=.5,k='harp'):# the harp played backwards: every note swells instead of dying, and stops dead at z
    d=float(R(z))-float(R(a));B=Bus(d+1);n=int(d*SR)
    for i,m in enumerate(ms):play(B,k,m,i*d/len(ms)*.8,.6,None,1,0,.002)
    x=B.b[:n][::-1].copy();x*=(np.linspace(.25,1,n)**1.5)[:,None];x[-60:]*=np.linspace(1,0,60)[:,None];i0=int(R(a)*SR);M.b[i0:i0+n]+=x*g;M.send[i0:i0+n]+=x*g*.3
COLD=[83,0,0,0, 0,0,79,0, 0,0,0,0, 78,0,0,0, 0,0,0,0, 76,0,0,0, 0,0,71,0, 0,0,0,0]
def cold(a,z,g=1.,k=0):# a few bells a long way from each other
    t=G(a)
    while t<R(z):
        m=COLD[k%32]
        if m:play(M,'glock',m,t,.4,None,.17*g,.9,.002);play(M,'harp',m-24,t,.32,None,.20*g,.9,.002)
        t+=E8;k+=1
# ================= SCORE
# the woman's lullaby sits on G and D, the man's on E and B: only open fifths under them
low=lambda a,z,g=.08,f=.6:st('csus',[43,50],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[40,47],a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
low(.0,6.2,.10,.3);st('vtrem',[79,81],1.4,2.5,.03,.5);bell((.10,86),(2.4,79),(3.55,74),(4.95,82));st('ctrem',[43,44],4.7,6.05,.07,.4)
# my brother
hap(6.15,8.4,lead=.8,comp=1,counter=.8,perco=.9);drops(7.36,(83,86,91),.08,.16);lull(8.45,10.45,.8,pad=.5);st('ctrem',[40,41],10.5,11.75,.09,.15);wah(11.0,(56,55),.24,.14);hap(11.85,16.3,lead=.6,comp=.95,counter=.7,perco=.7);snk(16.4,18.6,lead=.4,comp=.8,counter=.6,perco=.4)
# the first night
cold(18.75,21.4,.9);lowm(18.8,21.5,.07);xr(21.56,(83,82),.09,.10);low(21.9,29.8,.075);st('vsus',[74,79],23.0,29.7,.035,1.2);run(29.9,31.65,.75);lowm(31.7,33.8,.07);cold(31.9,33.6,.8,8);low(33.85,35.4,.06,.2);bell((35.75,71))
# the second night
cold(36.35,37.8,.9,4);st('ctrem',[43,50],36.4,41.9,.06,.8);low(37.9,41.95,.08);st('vtrem',[75,76],42.75,44.3,.06,.5);st('ctrem',[40,41],44.3,46.6,.055,.6);st('ctrem',[40,41],46.6,47.3,.13,.1);stab(46.90,(40,46,52,58),.13);run(47.35,48.0,.6);lull(48.2,49.6,.8,pad=.5)
# the third
cold(49.8,52.2,1.,8);lowm(49.8,52.2,.08,.3);st('vtrem',[71,72],50.9,52.3,.05,.5);run(52.3,53.3,.75);stab(54.05,(39,45,51,57),.18);cold(54.6,56.9,.8,16);lull(55.5,56.8,.5);st('ctrem',[40,41],57.05,61.2,.09,.6);snk(57.6,61.2,lead=.35,comp=.7,counter=.5,perco=.3);st('vtrem',[75,76],59.2,61.3,.05,.8)
# the fourth
stab(61.44,(40,47,52,59),.20);cold(61.5,62.9,1.);snk(63.0,66.4,lead=.5,comp=.8,counter=.6,perco=.35);low(66.5,71.0,.09);st('ctrem',[43,44],67.6,70.0,.07,.8);st('vtrem',[82,83],69.0,70.0,.05,.3)
arp(M,[55,62,67,70,74,79,82],71.52,.05,g=.30);st('vsus',[67,70,74],71.05,78.0,.075,.6);low(71.0,78.0,.10);bell((72.3,86),(73.7,82),(75.0,79),(76.4,74))
sad(78.1,82.2,.85,flute=.5);st('vsus',[64,67,71],78.2,82.3,.06,.8);sad(82.35,88.2,.75,flute=.6,k=4);st('csus',[40,47],82.4,88.3,.09,.5);st('vsus',[64,71],85.4,88.3,.06,.8)
# the secret
arp(M,[59,64,67,71,76],88.42,.06,g=.28);wah(89.55,(59,58,57,55),.20,.16);stab(90.42,(39,45,51,57),.28);sad(91.6,96.8,.95,flute=.8);st('vsus',[64,67],93.8,96.9,.06,.7)
lull(97.0,99.0,.8,slow=1.3);sad(99.1,101.1,.8,flute=.7);st('vsus',[64,67,71],99.9,103.3,.065,.7)
sad(101.3,106.3,.7,flute=0,k=8);st('csus',[43,50],101.3,106.5,.08,.6)
st('vsus',[62,67,71],107.75,111.9,.05,.9);[play(M,'harp',m,R(t),.36,None,.24,.7,.002) for t,m in((109.6,55),(109.9,62),(110.35,67),(110.9,71))]
arp(M,[55,59,62,67,71,74,79,83,86,91],112.0,.06,g=.32);lull(112.2,116.0,1.15,pad=1.2,flute=.9,slow=1.15);drops(114.5,(91,86,83,79),.08,.28)
hap(116.2,119.3,lead=.6,comp=1,counter=.8,perco=.8);arp(M,[67,71,74,79,83,86],118.4,.07,g=.24)
# a week later
cold(119.8,122.4,.8);lowm(120.6,123.4,.05,.6);lowm(124.4,133.3,.085,1.0);bell((127.5,71),(129.4,76));st('ctrem',[40,41],130.6,133.3,.07,.8);st('vtrem',[75,76],131.6,133.35,.05,.5)
stab(133.42,(40,46,52,58),.26);lowm(133.5,138.7,.10,.2);st('ctrem',[40,41],134.0,138.7,.10,.8);st('vtrem',[82,83],135.2,138.7,.065,1.6);xr(135.1,(88,87),.07,.14)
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
def bong(t,g=.3,s=0,d=2.6,p=0):# a wall clock striking, deep in its case
    x=T(d);f0=233*2**(s/12);y=sum(a*np.sin(TA*f0*q*x+i)*np.exp(-x*k) for i,(q,a,k) in enumerate(((.5,.55,1.1),(1,1,1.5),(1.19,.5,2.0),(1.5,.35,2.4),(2,.55,2.8),(2.74,.3,4.2),(3.76,.16,6.5),(5.1,.09,10))))*np.minimum(1,x/.003);f(nz(y),t,g,p,.45);thud(t,g*.35,2)
def clk_(a,z,d=.5,g=.12):[tock(t,g*(1 if i%2 else .75),.1) for i,t in enumerate(np.arange(a,z,d))]
def hush(a,z,g=.03):# the air of a very big room
    x=T(z-a);y=flt(rng.standard_normal(len(x)),70,520)*np.minimum(1,x/.4)*np.minimum(1,(x[-1]-x)/.4);f(nz(y),a,g,0,.3)
def snor(t,g=.16,s=0):# in through the nose, out through the lips
    d=.85;x=T(d);w=flt(rng.standard_normal(len(x)),110,1500)*np.maximum(0,np.sin(TA*(27+5*x)*x))**1.5*np.sin(np.pi*x/d)**.7;f(nz(w),t,g,-.1,.15);x=T(.55);f(nz(flt(rng.standard_normal(len(x)),700,3800)*np.sin(np.pi*x/.55)),t+1.0,g*.28,-.1,.2)
knock=lambda t,g=.5:(f(fx('Items/Toys/card_tube_bonk.ogg',-4,None,3000),t,g,.1,.25),thud(t,g*.5,5))
smack=lambda t,g=.25:(pop(t,g,7),squeak(t-.10,g*.18))
# ---- the box
def mon(x):return np.tanh(nz(flt(flt(x,430),None,2900))*1.8)/np.tanh(1.8)
def crk(a,z,g=.05):# a bad line: thin hiss, small ticks, now and then a longer scratch
    x=T(float(R(z))-float(R(a)));y=flt(rng.standard_normal(len(x)),1500,5200)*(.7+.3*np.sin(TA*.9*x))*np.minimum(1,x/.03)*np.minimum(1,(x[-1]-x)/.03);f(nz(y),a,g*.42,.1,.05);t=a
    while t<z-.05:f(grain(.012 if rng.random()<.8 else .05,900,5200,.002 if rng.random()<.8 else .012),t,g*(.5+1.5*rng.random()**2),.1,.05);t+=.02+.16*rng.random()
def burstc(t,g=.4):# it comes on by itself
    click(t,g,3);[f(grain(.05,900,5200,.010),t+d,g*q,.1,.1) for d,q in((.0,.5),(.05,.7),(.09,.35),(.17,.5),(.24,.25))]
def loadv(i):x,_=sf.read(f'voice/{i:02d}.wav');x=x if x.ndim==1 else x.mean(1);return nz(x)
WOM,MAN=loadv(6),loadv(40)
def loop(x,a,z,ph,g,box=1,fi=.05,fo=.05,rev=.15,per=4.3):# the song going round, from the moment ph on
    ra,rz,rp=float(R(a)),float(R(z)),float(R(ph));per=4.78 if x is MAN else per;n=int((rz-ra)*SR);P_=int(per*SR);c=np.zeros(P_);m=min(P_,len(x));c[:m]=x[:m];k=(np.arange(n)+int((ra-rp)*SR))%P_;y=c[k]
    if box:y=mon(y)
    t=np.arange(n)/SR;y=y*np.minimum(1,t/fi)*np.minimum(1,(t[-1]-t)/fo+1e-4);f(y,a,g,.08,rev)
def lines(v):# the spoken lines that come out of the box, and the aunt in the room
    import json;L=json.load(open('audio/tl.json'))['L'];v=v.copy()
    for i in(6,12,40,44):
        a,b=[int(q*SR) for q in L[i]];b=min(b+int(.1*SR),len(v));x=v[a:b];y=mon(x)*np.abs(x).max();y*=np.sqrt((x**2).mean()/((y**2).mean()+1e-9));v[a:b]=y*(1.12 if i!=12 else 1.3)
    ir=rng.standard_normal(int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR/.17);ir=flt(ir,350,4200);ir/=np.sqrt((ir**2).sum())
    for i in(25,26):
        a,b=[int(q*SR) for q in L[i]];x=np.zeros(min(len(v)-a,b-a+int(.6*SR)));x[:b-a]=v[a:b];w=fftconvolve(x,ir)[:len(x)];e=np.minimum(1,np.arange(len(x))[::-1]/(.25*SR));v[a:a+len(x)]+=w*.30*e
    return v
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.sin(np.pi*x/d)**.8;f(nz(y),t,g,p,.25)
def rockS(a,z,ph,g=.12,p=-.2):
    k=int(np.ceil((a-ph)/1.083))
    while ph+k*1.083<z:t=ph+k*1.083;creak(t,g*(1 if k%2 else .75),p,2 if k%2 else -1);f(fx('Items/Toys/card_tube_bonk.ogg',-12,None,900),t+.40,g*.5,p,.2);k+=1
# the whole street at three
hush(0,6.2,.05);crick(0,2.3,.03);loop(WOM,0,4.75,-1.2,.17,1,.05,.3,.4);loop(WOM,4.6,6.05,-1.2,.08,1,.2,.4,.4);crk(2.35,6.1,.04);f(whoosh(1.7,-3,4200),.55,.30,0,.3);f(whoosh(.6,3,6000),2.05,.26,0,.2);cloth(2.45,.14);shim(2.32,.08,3);tt(3.0,6.0,.5,.06)
# my brother
whip(6.06,.2,.30);chirp(6.4,.05,.5);laugh(6.3,.09,9,1.2,0);[bounce(t,.12,2) for t in(6.6,7.3,8.0)];pop(7.36,.18,5);shim(7.4,.09,3);cloth(8.45,.12);crick(8.4,11.8,.02);cloth(10.5,.20);squeak(10.6,.04);sob(10.9,.06,8);creak(10.55,.08,.3)
f(whoosh(.5,-2,4200),11.75,.18,0,.2);step(12.0,.12);click(12.55,.35,2);shim(12.8,.12,3);cloth(12.2,.10);pop(14.5,.10,4);click(16.36,.30,3);crk(16.4,18.6,.03);pop(17.5,.18,5);[sob(t,.16,8+i%2) for i,t in enumerate((17.55,17.95,18.3))]
# every night: the clock, then the box
for a,on in((18.7,21.54),(36.3,37.88),(49.75,50.88),(61.41,62.29)):
    f(whoosh(.45,-4,3000),a-.10,.20,0,.2);bong(a+.02,.34);tt(a+.3,on,.5,.12);crick(a,on,.018);burstc(on,.42);rise(on-.35,.4,.03)
crk(21.6,29.9,.035);loop(WOM,21.54,25.3,21.54,.17,1,.02,.3);gasp(22.7,.10,6);cloth(22.9,.10);loop(WOM,29.7,30.6,29.7,.08,1,.02,.7);cloth(29.75,.26);walk(29.95,31.6,.135,.20,1);gasp(30.3,.10,5);gasp(31.1,.10,4)
click(31.72,.22,-4);[snor(t,.17) for t in(31.95,33.0)];crick(31.7,33.8,.015);cloth(33.85,.24);creak(34.0,.08,.2);loop(WOM,33.8,35.45,33.5,.15,1,.05,.25);crk(33.8,35.45,.04);click(35.46,.40,-3);f(grain(.09,900,4200,.02),35.46,.16,0,.1);hush(35.4,36.3,.03);gasp(35.6,.08,5)
loop(WOM,37.88,38.9,37.88,.20,1,.02,.3);loop(WOM,38.7,40.6,37.88,.08,1,.2,.1);loop(WOM,40.55,41.97,37.88,.11,1,.1,.012);crk(37.9,44.4,.04);cloth(39.4,.24);sob(39.9,.05,7);click(41.98,.22,-6);hush(41.9,46.8,.035);rise(43.2,1.1,.03)
crk(44.35,46.6,.07);gasp(44.9,.08,6);cloth(46.95,.20);thud(47.3,.16,0);[f(CL[i%5],t,.025,.1,.1) for i,t in enumerate(np.arange(47.4,48.1,.07))];crick(48.1,48.8,.02);[chirp(t,.07,.5) for t in(48.8,49.1,49.45)]
loop(WOM,50.88,52.3,50.88,.14,1,.02,.2);crk(50.9,52.3,.04);cloth(51.9,.24);whip(52.28,-.3,.32);walk(52.3,53.35,.125,.15,1);click(53.4,.42,-4);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),53.42,.36,.2,.25);thud(53.72,.28,0);gasp(53.75,.14,6)
hush(53.4,61.4,.035);crick(53.6,61.4,.012);shim(56.2,.05,3);rockS(57.0,61.3,57.0,.21,-.1);gasp(57.5,.10,6);sob(60.0,.04,7)
cloth(63.1,.16);creak(63.3,.13,.4);creak(64.0,.11,.4,3);click(64.45,.26,-5);f(whoosh(.4,-5,2400),64.8,.12,0,.2);hush(64.8,71,.04);loop(WOM,66.51,67.55,62.29,.17,1,.03,.05);crk(66.5,67.5,.05);tt(66.6,67.5,.5,.10)
loop(WOM,67.6,70.9,62.29,.11,0,.8,.3,.6);rockS(67.65,70.95,67.65,.20,-.2);[thud(t,.10,-6) for t in(69.85,69.98,70.45,70.58)];gasp(70.1,.13,6)
# my aunt
shim(71.55,.15,2);rise(70.5,.5,.03);loop(WOM,70.9,72.1,62.29,.08,0,.1,.3,.6);rockS(71.1,72.1,67.65,.10);f(whoosh(.7,1,5000),72.0,.16,0,.3);tt(72.3,73.9,.5,.04);loop(WOM,74.0,78.1,62.29,.21,0,.3,.5,.6);rockS(74.0,79.0,67.65,.12);[cloth(t,.05) for t in(74.8,76.3,77.8)]
creak(78.6,.14);cloth(78.5,.12);sob(81.15,.05,4);creak(82.4,.14,.5);walk(82.4,83.0,.3,.10);cloth(83.9,.08);sob(87.5,.07,5);pop(85.95,.14,1);crick(78,89.4,.012)
# the secret
whip(89.45,.2,.24);thud(90.42,.42,-3);f(fx('k:glass_001.wav',-4,None,7000),90.42,.16,0,.5);clk_(91.7,96.8,.6,.09);f(whoosh(.9,1,5200),92.2,.16,.2,.3);shim(92.9,.08,2);cloth(93.2,.08);sob(94.0,.05,4);cloth(95.1,.16);click(95.55,.14,-4)
chirp(97.0,.06,.5);chirp(98.2,.05,.4);[sob(t,.10,4) for t in(99.95,100.45,100.9)]
f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),101.3,.28,.2,.2);click(101.28,.3,-5);[step(t,.10,-3,.2,i) for i,t in enumerate((101.9,102.3,102.7,103.1))];cloth(103.6,.20);crick(101.2,116.1,.014);sob(105.6,.07,4);sob(106.45,.08,4);sob(107.95,.06,4)
# once, over and back
creak(109.58,.26,0,-1);f(fx('Items/Toys/card_tube_bonk.ogg',-12,None,900),109.95,.12,0,.2);creak(110.42,.22,0,2);f(fx('Items/Toys/card_tube_bonk.ogg',-12,None,900),111.0,.10,0,.2);gasp(109.8,.10,4);hush(108,112,.035)
f(whoosh(1.5,-1,4200),111.9,.18,0,.4);[shim(t,.06,2+i%2) for i,t in enumerate((112.6,113.4,114.2))];f(whoosh(1.1,2,6000),114.4,.20,0,.4)
crowd(116.2,118.1,.03,4);laugh(116.3,.12,8,1.4,-.2);laugh(117.2,.10,9,1.2,.2);laugh(116.8,.07,3,1.1,.1,'2');f(whoosh(.7,0,5200),118.0,.16,0,.3);[shim(118.38+i*.22,.07,2+i%2) for i in range(3)]
# a week later
f(whoosh(.45,-4,3000),119.48,.22,0,.2);bong(119.62,.30);tt(119.9,123.5,.5,.12);crick(119.6,123.4,.018)
burstc(123.50,.62);crk(123.55,124.35,.15);[f(grain(.05,900,5200,.010),t,.26,.1,.1) for t in(123.72,123.80,123.95,124.02,124.2)];crk(124.35,139.9,.04);cloth(125.8,.10)
loop(MAN,130.2,135.05,130.2,.19,1,.05,.25);gasp(129.0,.09,5);cloth(128.9,.08);pop(131.72,.16,-3);thud(131.76,.18,-4);gasp(132.95,.16,6);cloth(133.0,.16);whip(133.36,.3,.30);[snor(t,.20) for t in(133.55,)];gasp(135.12,.18,6)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=lines(v);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;X=X*np.interp(q,[float(R(k)) for k in(41.94,42.0,42.7,42.8,138.64,138.70)],[1,.05,.05,1,1,0])[:,None];Fx=room(F,1.0,.24,.45)# when the singing breaks off, everything does; after the cut to black only the voice
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13.5)
