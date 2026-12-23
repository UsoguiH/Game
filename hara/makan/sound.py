# «يا ليتني مكانها»: V1 sound. A skipping tune in G at 108 for the warm house; a few cold bells over an empty hall for the big one; a tiptoe in E minor for the wish; nothing at all after «يمّه»
import studio,os
studio.E8=60/108/2
HAP=[74,0,71,74, 0,79,78,0, 76,0,72,76, 0,81,79,0, 78,0,74,78, 0,81,83,0, 79,78,76,74, 0,71,67,0]
HB=[(43,50),(48,43),(50,45),(43,50)];HC=[(59,62,67),(60,64,67),(60,62,66),(59,62,67)]
SNK=[71,0,76,75, 0,76,79,0, 78,0,76,72, 0,71,69,0, 71,0,72,76, 0,75,72,0, 71,69,67,66, 0,63,64,0]
NB=[(40,47),(45,40),(45,48),(47,40)];NC=[(59,64,67),(60,64,69),(60,64,69),(59,63,66)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','139.8'))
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
st('ctrem',[40,47],.0,.84,.12,.1);st('vtrem',[71,76],.2,.84,.05,.1);stab(.86,(40,47,52,59),.30);st('vtrem',[75,76],1.02,2.0,.07,.15);xr(1.10,(83,82,79),.12,.18)
snk(2.05,6.9,lead=.75,comp=.85,counter=.9,perco=.8);st('csus',[40,47],2.0,7.2,.10,.6);rarp(5.6,7.34,(52,59,64,67,71,76,79,83,88),.75)
arp(M,[67,71,74,79,83],7.38,.06,g=.30);hap(7.6,13.3,lead=.9,comp=1,counter=.8,perco=.8);wh(9.4,13.2,.05,8);drops(12.4,(95,91,86,83),.09,.20)
# me
hap(13.4,15.4,lead=.8,comp=1.1,counter=.6,perco=1.3);wah(15.62,(59,58,57,55),.24,.24);lull(17.0,18.9,.8,pad=.6);st('csus',[40,47],18.9,20.6,.10,.2);st('ctrem',[40,41],19.6,20.62,.08,.1);stab(20.62,(40,47,52,59),.20)
st('vsus',[64,67],21.0,23.9,.05,.5);[play(M,'glock',m,R(t),.42,None,.13,.9,.002) for t,m in((21.4,83),(21.9,79),(22.9,78),(23.4,76))];rarp(23.6,24.92,(52,59,64,67,71,76,79,83),.8);arp(M,[64,67,71,76,79,83,88,91],24.92,.045,g=.32)
# not my bed
cold(25.4,26.3,.8);snk(26.4,31.4,lead=.8,comp=1,counter=.9,perco=.6);wah(29.1,(56,57,56),.2,.18);st('vtrem',[75,76],30.6,32.5,.06,.6);st('ctrem',[40,41],31.5,32.52,.10,.3);stab(32.54,(39,45,51,57),.36);run(33.0,33.9,.9)
# the best hour
arp(M,[67,71,74,79,83,86],33.92,.045,g=.32);hap(34.0,37.0,lead=1.15,comp=1.1,counter=1,perco=1.3);clapm(34.0,37.0,.10);wh(34.0,39.3,.08);hap(37.0,39.3,lead=1,comp=1.1,counter=.9,perco=1.2);drops(38.62,(83,86,91),.08,.22);hap(39.4,42.2,lead=.6,comp=1,counter=.6,perco=1)
# so quiet
cold(43.3,45.6,.8);cold(45.8,49.1,.9,8);st('csus',[40,47],46.7,49.2,.05,.8)
snk(49.3,51.8,lead=.3,comp=.8,counter=0,perco=.3);drops(50.6,(79,83),.12,.20);play(M,'clar',76,R(53.05),.45,.3,.20);play(M,'clar',75,R(53.32),.45,.4,.20);snk(53.6,56.1,lead=0,comp=.8,counter=.7,perco=.3);wah(55.5,(55,54,52),.22,.16)
sad(56.4,62.3,.85,flute=.7);st('csus',[40,47],57.9,62.4,.07,.6)
# through the window
lull(62.5,64.8,.8,pad=.6);arp(M,[55,59,62,67,71,74,79,83],64.75,.05,g=.30);hap(64.95,68.7,lead=1,comp=1.05,counter=1,perco=1);clapm(66.4,68.7,.06);lull(68.75,70.3,1.1,pad=.8,flute=.7,slow=1.05);hap(70.36,71.8,lead=1.1,comp=1.1,counter=1,perco=1.4);clapm(70.36,71.8,.08);lull(71.9,74.4,1.15,pad=1.1,flute=.8,slow=1.1)
sad(74.6,79.7,.95,flute=.8);st('vsus',[64,67,71],75.6,79.7,.06,.7);st('csus',[40,47],74.6,79.8,.09,.5)
# home
run(79.85,82.3,.68);st('ctrem',[40,47],80.9,82.5,.08,.2);arp(M,[59,62,67,71,74,79],82.55,.05,g=.28);wah(83.95,(62,59),.2,.20)
snk(85.0,86.6,lead=.7,comp=1,counter=.8,perco=.7);lull(86.8,89.6,.75,slow=1.3);sad(89.65,95.1,.9,flute=.8);st('vsus',[64,67],92.3,95.2,.06,.7)
lull(95.25,99.2,1.1,pad=1,flute=.7,slow=1.1);arp(M,[67,71,74,79,83,86],99.36,.045,g=.32);lull(100.4,102.2,.9,pad=.7,slow=1.15)
st('csus',[40,47],102.3,103.6,.12,.15);st('ctrem',[40,41],102.3,102.95,.09,.05);stab(102.95,(40,47,52,59),.24);st('csus',[43,50],103.8,107.0,.12,.4);st('vsus',[67,71,74],104.4,107.0,.07,.8);[play(M,'glock',m,R(103.95+i*.25),.45,None,.12,.8,.002) for i,m in enumerate((74,79,83,86,83,79,83,86,91))]
arp(M,[55,59,62,67,71,74,79,83,86,91],107.02,.04,g=.36);rarp(107.6,108.95,(55,62,67,71,74,79,83,86,91),.85)
# my own bed
lull(109.0,110.3,.9,slow=1.2);hap(110.5,114.7,lead=.9,comp=1,counter=.8,perco=.9);[play(M,'bsn',m,R(t),.6,.5,.28) for t,m in((110.7,43),(112.1,43),(113.5,43))];hap(114.85,115.6,lead=1,comp=1.1,perco=1.4);lull(115.7,118.3,1.3,pad=1.3,flute=1,slow=1.05)
eid(118.45,122.4,1.1,.11);wh(118.5,122.4,.07);arp(M,[67,71,74,79,83,86],122.35,.06,g=.24)
# goodnight
lull(123.0,128.4,1.0,pad=.7,slow=1.3);lull(128.6,133.0,.62,slow=1.5,k=8);st('csus',[43,50],128.6,133.0,.05,.8)
[play(M,'glock',m,R(t),.42,None,.13,.9,.002) for t,m in((134.0,83),(134.9,79),(135.7,78),(136.2,75))];st('csus',[40,47],133.9,136.5,.05,.5)
xr(136.62,(76,88),.05,.24);st('vtrem',[75,76],136.7,138.9,.09,.02);st('ctrem',[40,41],137.0,138.9,.11,.02);run(137.75,138.9,1.1);xr(137.9,tuple(range(71,84)),.075,.18)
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
# midnight
[tock(t,.40) for t in(.0,.14,.28,.42,.56,.70)];bong(.84,.50);shim(.9,.10,2);whip(1.02,.2,.34);f(fx('k:glass_001.wav',5,None,9000),1.06,.10,.2,.5);gasp(1.16,.14,5)
f(whoosh(1.5,-4,4200),2.02,.28,0,.25);bong(2.45,.18);bong(4.1,.13);crick(2.4,7.0,.016);hush(2.0,7.3,.05);f(whoosh(.8,2,5600),5.35,.30,.2,.2);f(whoosh(.6,3,6000),6.75,.32,0,.2);shim(7.28,.14,3)
# Lulu
pop(7.7,.14,4);cloth(8.0,.10);whip(9.34,.3,.3);chirp(9.6,.06,.5);f(whoosh(.5,-2,4200),10.62,.26,0,.2);tock(11.0,.04);whip(11.7,-.3,.28);[pop(11.95+i*.17,.10,i*2,.4*(-1)**i) for i in range(6)];squeak(12.3,.05);shim(12.55,.08,3)
# me
whip(13.36,.3,.34);[(bounce(t,.18),squeak(t+.05,.04)) for t in np.arange(13.55,15.0,.419)];laugh(13.7,.08,9,1.1,.3);cloth(14.1,.14);cloth(14.9,.14);click(15.62,.22,6);[f(fx('k:tick_001.wav',4),t,.10,0,.1) for t in(15.72,15.8,16.5,16.58)];boing(15.64,.08,8,.4)
crick(17.0,18.9,.024);cloth(17.2,.10);clk_(18.95,20.55,.33,.30);bong(20.62,.55);bong(21.7,.22);cloth(21.4,.08);sob(23.45,.05,3);rise(23.72,1.15,.05);shim(23.76,.12,2);f(whoosh(.9,2,6500),23.8,.26,.2,.3);shim(24.92,.18,3);pop(24.93,.16,6)
# not my bed
chirp(25.5,.04,.6);cloth(26.22,.24);gasp(26.32,.14,5);hush(25.2,31.5,.03);f(whoosh(.5,-2,4200),26.78,.22,0,.2);walk(27.9,28.9,.42,.12);[f(fx('Effects/quick_exhale.ogg',9+i,None,6500,z=.16,fade=.05),t,.14,0,.1) for i,t in enumerate((29.06,29.24,29.42,29.58))];walk(29.85,31.05,.38,.17)
f(fx('k:glass_001.wav',3,None,8000),31.56,.10,0,.5);[f(grain(.05,900,7000,.02),t,.10,0,.1) for t in(32.14,32.2,32.27)];thud(32.52,.34,-2);gasp(32.55,.22,6);boing(33.05,.16,6,.5)
# the best hour
[(bounce(t,.26,-2),squeak(t+.03,.05)) for t in np.arange(34.0,37.0,.604)];laugh(34.2,.10,9,1.3);laugh(35.7,.10,8,1.2);[cloth(t,.12) for t in(35.4,36.0,36.6)];whip(37.0,.3,.34);[squeak(t,.06) for t in(37.1,37.4)];whip(37.7,-.2,.28);f(fx('Effects/paperdoor_openclose.ogg',-4,None,4200,z=.5,fade=.2),37.74,.26,0,.2);shim(38.02,.16,2);cloth(38.6,.24);[shim(38.66+i*.18,.06,2+i%2) for i in range(3)]
whip(39.32,.3,.34);click(39.36,.3,2);[slide(39.6+i*.62,72+i*2,84-i,.30,.045) for i in range(4)];[f(fx('p:Triangle6-HitM*',4),t,.03,.2,.3) for t in(39.9,40.5,41.1)];crunch(40.62,.14);crunch(41.02,.12);laugh(40.9,.06,9,1.0)
# so quiet
click(42.18,.55,-4);slide(42.22,76,58,.4,.06);hush(42.3,59.5,.035);clk_(42.7,49.2,.5,.13);[step(t,.14,-3,-.2,i) for i,t in enumerate((45.9,46.25,46.6,46.95,47.3))];walk(47.5,48.5,.36,.09);clink(47.1,.05,5)
walk(49.0,49.35,.3,.12);clink(49.5,.07,4);pop(50.55,.18,2);engine(50.6,51.9,.10,.2,-.4,.5,14);cloth(52.0,.08);cloth(54.0,.16);pop(54.85,.18,0);[pop(54.98+i*.058,.05,i//2) for i in range(20)]
clk_(56.3,62.4,.6,.10);clink(56.9,.10,3);clink(57.5,.07,6);f(fx('k:glass_001.wav',2,None,6000),57.98,.05,0,.5);clink(58.8,.08,4);f(whoosh(.5,-6,2600),60.0,.10,0,.2);sob(60.9,.05,4);shim(61.3,.04,3);sob(62.0,.06,4)
# through the window
cloth(62.6,.10);walk(62.5,62.9,.3,.10);crick(62.5,64.8,.02);f(whoosh(.7,2,5600),64.6,.26,0,.2);crowd(64.9,74.4,.035,6);laugh(65.0,.09,6,1.4,-.2);laugh(66.5,.12,8,1.5,.1);laugh(67.3,.08,3,1.1,-.3,'2');[clink(t,.05,4+i%3,.3*(-1)**i) for i,t in enumerate((65.6,66.9,68.1,69.2,70.1,72.4,73.6))];steamy(64.9,74.4,.03)
cloth(68.8,.12);pop(69.72,.14,3);[f(grain(.05,500,2600,.014),t,.08,0,.1) for t in(69.85,69.98,70.11)];whip(70.36,.3,.26);[f(CL[i%5],t,.22,.1,.2) for i,t in enumerate(np.arange(70.55,71.8,.314))];laugh(70.5,.11,10,1.2,.3);[cloth(t,.07) for t in(72.2,72.5,72.8)];laugh(73.4,.06,8,.9)
f(whoosh(.5,-5,3000),74.45,.18,0,.2);hush(74.5,79.8,.03);sob(75.9,.09,4);sob(77.0,.05,4);laugh(76.6,.05,5,1.3,.2);clk_(78.3,79.8,.6,.08);sob(79.3,.08,4)
# home
whip(79.82,0,.34);walk(79.9,80.95,.135,.17,1);gasp(80.0,.12,5);gasp(80.6,.12,4);[knock(t,.36) for t in(81.30,81.56,81.86,82.12)];crick(79.9,99.2,.012);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3800,z=.6,fade=.2),82.50,.34,-.2,.2);click(82.48,.4,-5);shim(84.0,.12,2);pop(83.98,.16,4)
cloth(85.0,.14);step(85.1,.12);[cloth(t,.08) for t in(87.0,87.3,87.6)];pop(88.42,.12,5);sob(90.0,.05,4);[sob(t,.10,5-i%2) for i,t in enumerate((92.6,93.4,94.2,94.8))];cloth(95.7,.16);step(95.4,.08);shim(97.2,.10,3);crowd(97.2,99.2,.03,6);laugh(97.6,.05,7,1.2);pop(99.36,.24,5);shim(99.38,.14,2)
sob(100.42,.04,6);cloth(101.15,.10);f(whoosh(1.0,1,5000),101.2,.16,0,.3);[f(fx('k:tick_001.wav',i%5),t,.16,0,.15) for i,t in enumerate(np.arange(102.32,102.92,.055))];bong(102.95,.55);bong(103.8,.24);cloth(103.95,.16);pop(104.3,.14,-2);bong(104.9,.14)
rise(106.1,.95,.05);[shim(t,.07,2+i%2) for i,t in enumerate((105.2,105.8,106.4))];shim(107.02,.24,3);thud(107.02,.30,-2);f(whoosh(.5,4,7500),107.0,.32,0,.3);gasp(107.12,.14,6);f(whoosh(1.0,1,6500),107.9,.42,0,.25)
# my own bed
chirp(109.05,.08,.5);cloth(109.6,.24);gasp(109.62,.16,5);[snor(t,g) for t,g in((110.45,.20),(111.88,.24),(113.31,.17))];[pop(t,.05,7) for t in(111.3,112.7)];laugh(113.3,.09,9,1.2,-.2)
whip(114.83,-.3,.34);walk(114.9,115.6,.13,.22,1);cloth(115.68,.34);thud(115.7,.16,0);[pop(t,.07,6+i*2) for i,t in enumerate((116.2,116.8,117.4,118.0))];clink(114.95,.06,4)
f(whoosh(.5,-2,4200),118.35,.22,0,.2);crowd(118.4,122.8,.04,6);laugh(118.8,.10,8,1.5,.2);laugh(120.2,.13,6,1.5,-.2);laugh(121.4,.10,10,1.2,.1,'2');[clink(t,.06,3+i%4,.3*(-1)**i) for i,t in enumerate((118.9,119.6,120.5,121.3,122.0))]
# goodnight
crick(122.9,136.5,.016);cloth(123.1,.20);cloth(123.6,.16);smack(124.88,.24);cloth(125.5,.10);click(126.32,.55,-3);walk(126.95,127.75,.36,.12);clk_(126.6,136.4,.5,.10);f(fx('Effects/quick_exhale.ogg',-3,None,3800),129.6,.26,.1,.3)
[f(grain(.05,1800,8000,.012),t,.20,.1,.15) for t in(133.05,133.09,133.2,133.24,133.33)];click(133.05,.34,4);click(133.36,.30,2);bong(133.62,.34,-2);bong(135.3,.16,-2)
boing(136.62,.12,9,.35);gasp(136.64,.22,6);cloth(137.03,.34);bounce(137.08,.22,-2);thud(137.76,.34,-3)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;X=X*np.interp(q,[42.15,42.22,133.04,133.10,133.55,133.8,138.88,138.92],[1,1,1,.05,.05,1,1,0])[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[138.88,138.92],[1,0])[:,None]# the light blinks and the lullaby loses a breath; from «يمّه» to the end there is only the voice
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13.5)
