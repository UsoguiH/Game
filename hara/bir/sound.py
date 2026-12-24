# «بير الأمنيات»: V1 sound. four climbing bells for every wish, a slow theme for the man who pays, a dead stop when he answers, and the four bells coming down at the end
import studio,os
studio.E8=60/112/2
HAP=[77,0,81,84, 0,82,81,0, 79,0,77,74, 0,77,79,0, 74,0,77,82, 0,81,79,0, 81,79,77,76, 0,79,77,0]
HB=[(41,48),(38,45),(46,41),(48,41)];HC=[(60,65,69),(62,65,69),(62,65,70),(60,64,67)]
SNK=[74,0,77,76, 0,74,70,0, 69,0,73,76, 0,74,73,0, 70,0,74,79, 0,77,74,0, 73,74,76,73, 0,70,69,0]
NB=[(38,45),(45,40),(43,38),(45,38)];NC=[(57,62,65),(57,61,64),(58,62,67),(57,61,64)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','135.21'))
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
COLD=[83,0,0,0, 0,0,79,0, 0,0,0,0, 78,0,0,0, 0,0,0,0, 76,0,0,0, 0,0,71,0, 0,0,0,0]
def cold(a,z,g=1.,k=0):# a few bells a long way from each other
    t=G(a)
    while t<R(z):
        m=COLD[k%32]
        if m:play(M,'glock',m,t,.4,None,.17*g,.9,.002);play(M,'harp',m-24,t,.32,None,.20*g,.9,.002)
        t+=E8;k+=1
# ================= SCORE   F major and D minor. The wish is four bells that climb a fourth; his theme is the sad one; the last time the four bells come down
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
wish=lambda t,g=1.,d=.17,ms=(77,82,84,89):[play(M,k,m-o,R(t+i*d),.42,None,.16*g,.8,.002) for i,m in enumerate(ms) for k,o in(('glock',0),('harp',12))]
# the fall
low(.0,2.9,.10,.15);[hp((.05+i*.085,m)) for i,m in enumerate((89,86,84,81,77,74,72,69,65,62))];lowm(1.0,2.9,.10,.3);bell((1.25,81),(1.80,77),(2.30,74));st('vtrem',[74,76],1.9,2.85,.05,.4)
stab(2.90,(41,53,57,60),.20);arp(M,[53,57,60,65,69,72,77,81,84,89],2.92,.05,g=.34);st('vsus',[65,69,72],2.95,4.55,.08,.25);wish(3.55,1.1)
lowm(4.6,8.35,.11,.3);st('vtrem',[74,75],4.7,6.9,.045,.7);bell((4.75,81),(5.35,77),(6.0,74));stab(6.98,(38,45,50,57),.17);hp((7.35,62),(7.62,60),(7.95,57));st('ctrem',[38,39],7.0,8.3,.06,.3)
# full marks, and right after it, him
hap(8.45,10.2,lead=.6,comp=.95,counter=.6,perco=.7);wish(9.80,1.);arp(M,[65,69,72,77,81,84],10.42,.05,g=.28);hap(10.7,14.15,lead=.9,comp=1,counter=.9,perco=1)
hap(14.25,18.35,lead=.45,comp=.8,counter=.5,perco=.5);wah(18.40,(62,60,57,50),.075,.16);stab(18.72,(38,45,50,56),.34);sad(19.35,20.9,.8,flute=.7)
# a new bicycle
wish(21.40,1.1);lull(21.0,23.1,.8,pad=.7);arp(M,[65,69,72,77,81,84,89],23.80,.05,g=.34);hap(23.2,25.35,lead=.9,comp=1,counter=.9,perco=1)
snk(25.45,27.1,lead=.5,comp=.8,counter=.6,perco=.4);lowm(27.15,29.0,.09,.3);wah(27.95,(57,56,53),.26,.13);st('vtrem',[74,75],27.2,28.9,.04,.4)
# the rain
lull(29.05,32.35,.75,pad=.7);wish(30.10,.9);arp(M,[53,60,65,69,72,77,81,84],32.42,.05,g=.34);hap(32.5,34.15,lead=.95,comp=1,counter=.9,perco=1)
lowm(34.2,38.0,.09,.3);snk(34.3,37.9,lead=.35,comp=.7,counter=.7,perco=.3,);st('vtrem',[74,75],35.4,37.9,.04,.7)
st('ctrem',[38,39],38.05,40.5,.07,.4);bell((38.32,74),(38.64,75),(38.96,77));st('vtrem',[81,82],38.9,40.5,.045,.6);stab(39.30,(38,45,51,57),.12)
# beside him
sad(40.65,45.6,.62,flute=0);low(40.6,45.6,.05,.8);st('vtrem',[74,76],45.65,46.9,.04,.5)
lull(46.95,49.0,.7,pad=.6);wish(49.25,.8,.14,(69,74,76,81));arp(M,[57,62,65,69,74,77,81],50.02,.06,g=.24);st('vsus',[62,65,69],49.2,52.4,.05,.6);lowm(49.2,52.4,.06,.6)
# thirty years ago
lull(52.5,54.45,.95,slow=1.05,flute=.5);st('ctrem',[38,39],54.5,55.05,.10,.1);stab(55.05,(33,38,45,50),.26);lowm(55.1,57.0,.10,.2);bell((55.9,69),(56.5,62))
sad(57.0,61.7,.95,flute=.8);st('csus',[38,45],57.0,61.7,.08,.5);wish(59.20,.7,.2,(69,74,76,81));st('vsus',[62,65],59.7,63.9,.055,.7);sad(61.7,63.9,.8,flute=.5,k=16);lowm(61.7,63.9,.08,.4)
arp(M,[53,60,65,69,72,77],63.95,.06,g=.24);lull(64.0,67.45,1.0,pad=1.0,flute=.8,slow=1.15)
# doors
run(67.55,72.4,.62);st('vsus',[65,69],72.5,74.6,.06,.3);hp((72.6,53),(73.1,57),(73.6,60),(74.1,65));lowm(74.65,78.45,.085,.5);bell((75.95,74),(77.2,69))
# the night without a wish
st('csus',[41,48],78.5,84.4,.075,.8);sad(78.6,80.4,.6,flute=0);wish(80.35,.9,.10,(72,77,81,84));wish(80.85,.8,.10,(74,79,82,86));arp(M,[53,60,65,69,72,77,81,84],81.0,.07,g=.24);st('vsus',[65,69,72],80.6,84.4,.075,.8);lull(82.0,84.4,.8,flute=.4)
eid(84.6,89.6,.85,.05);arp(M,[53,57,60,65,69,72,77,81,84,89],89.75,.09,g=.28);lull(89.8,93.35,1.1,pad=1.,flute=.9,slow=1.05);wish(91.7,.7);wish(92.9,.8,.14)
st('vsus',[65,69],93.4,94.6,.05,.2);hap(94.65,97.05,lead=1.,comp=1,counter=1.,perco=1.1);arp(M,[65,69,72,77,81,84],94.98,.045,g=.34)
# and yours?
lull(97.15,102.4,.85,pad=.8,flute=.5,slow=1.35);st('vsus',[62,65],102.45,106.3,.05,.8);hp((102.6,62),(103.2,65),(103.8,69),(104.5,67),(105.1,64),(105.8,62))
lowm(106.35,111.82,.085,.7);st('vtrem',[74,76],107.6,109.2,.035,.7);st('vtrem',[77,79],109.1,111.82,.05,.8);hp((107.75,57),(108.35,62),(108.95,64),(109.5,69),(110.1,74),(110.7,76),(111.2,81));st('ctrem',[38,39],110.2,111.82,.07,.8)
# nothing at all from "your mother" on, until the kitchen
lull(115.75,121.4,.72,slow=1.6);lull(121.5,127.2,.95,pad=.95,flute=.45,slow=1.5,k=16);sad(127.3,130.9,.62,flute=.35);st('vsus',[62,65],127.3,134.0,.05,.8);lowm(129.3,134.0,.07,.8)
wish(131.25,1.25,.36,(89,84,82,77));bell((133.1,74))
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
def creak(t,g=.12,p=-.2,s=0):# old wood taking weight
    d=.42;x=T(d);f0=(58+34*np.sin(np.pi*x/d))*2**(s/12);ph=np.cumsum(f0)/SR%1;y=np.exp(-ph*9)*(1+.4*rng.standard_normal(len(x)));y=flt(y-y.mean(),380,2300)*np.sin(np.pi*x/d)**.8;f(nz(y),t,g,p,.25)
def drip(t,g=.12,s=0):x=T(.16);f(np.sin(TA*np.cumsum((700+900*(x/.16)**2)*2**(s/12))/SR)*np.exp(-x*26),t,g,0,.8)
def plunge(t,g=.4,rv=.7):# a coin going into deep water, a long echo in stone
    x=T(.5);y=flt(rng.standard_normal(len(x)),300,3800)*np.exp(-x*11)*np.minimum(1,x/.004);f(nz(y),t,g*.8,0,rv);y=np.sin(TA*np.cumsum(260+500*np.exp(-x*20)+300*x)/SR)*np.exp(-x*13);f(nz(y),t+.03,g*.6,0,rv);[drip(t+d,g*q,k) for d,q,k in((.22,.30,3),(.36,.2,7),(.62,.13,1),(.95,.08,5))]
ting=lambda t,g=.12,s=0,p=0:(coin(t,g,s,p),f(fx('k:glass_001.wav',12+s,None,12000),t,g*.35,p,.6))
def wellair(a,z,g=.05):x=T(z-a);y=flt(rng.standard_normal(len(x)),60,420)*(.7+.3*np.sin(TA*.4*x))*np.minimum(1,x/.25)*np.minimum(1,(x[-1]-x)/.12);f(nz(y),a,g,0,.6)
def door(t,g=.3):f(fx('Effects/paperdoor_openclose.ogg',-4,None,3800,z=.6,fade=.2),t,g,.1,.2);click(t-.02,g*.7,-5)
bellb=lambda t,g=.12:[f(fx('k:glass_001.wav',5,1200,9000),t+i*.09,g*(1-.12*i),.2,.3) for i in range(4)]
# the fall: wind, the mouth of the well, then only stone and one coin
f(whoosh(1.25,1,6000),-.05,.40,0,.2);chirp(.12,.05,.5);ting(.02,.15,3);f(whoosh(.5,-4,2600),.80,.34,0,.6);wellair(.9,2.9,.10);[ting(t,.11,s,p) for t,s,p in((1.22,2,-.3),(1.78,5,.3),(2.32,0,-.2))];[shim(t,.05,2) for t in(1.4,2.2)]
plunge(2.90,.52);shim(2.96,.20,3);wellair(2.95,4.6,.05);rise(3.0,1.3,.05);[pop(3.50+d*.62,.15,3+2*i,.4*(-1)**i) for i,d in enumerate((.05,.30,.55,.78,1.02))]
f(whoosh(1.5,2,6000),4.72,.24,.2,.3);[shim(t,.06,2) for t in(4.8,5.5)];crick(4.6,8.4,.014);f(whoosh(.7,0,5200),6.35,.26,0,.2);thud(6.98,.34,-3);shim(7.0,.09,2);tt(7.0,8.35,.22,.13);gasp(7.35,.08,-3)
# full marks
[chirp(t,.05,.5) for t in(8.6,9.5)];cloth(9.62,.10);ting(9.74,.15,4,.2);f(whoosh(.5,3,6000),9.78,.12,0,.2);plunge(10.12,.16,.5);f(whoosh(.5,2,6000),10.26,.26,0,.2);paper(10.62,.24);[pop(t,.09,6+i) for i,t in enumerate((11.2,11.3,11.4))];shim(11.22,.10,3);claps(12.3,14.1,.07,30);laugh(12.35,.13,8,1.4)
whip(14.2,.2,.24);[step(t,.10,2,.3,i) for i,t in enumerate(np.arange(14.3,15.9,.2))];chirp(15.1,.05,-.4);chirp(16.6,.05,.4);sip(17.05,.13,-4);crowd(18.3,20.9,.045,2)
f(fx('Items/Toys/card_tube_bonk.ogg',2),18.46,.18,0,.1);gasp(18.50,.16,-2);thud(18.72,.62,-4);cloth(18.74,.30);[bounce(18.82+i*.13,.13*(1-.08*i),2+i%3,(-1)**i*.4) for i in range(8)];gasp(19.0,.12,5);walk(19.4,20.3,.21,.12);[bounce(t,.05,4,.3) for t in(19.7,19.95)]
# a new bicycle
wellair(20.95,22.05,.06);ting(21.36,.17,4);f(whoosh(.6,-2,4200),21.45,.22,0,.5);[ting(t,.07,6) for t in(21.6,21.8)];plunge(22.02,.16,.8);pop(22.10,.18,4);chirp(22.6,.05,.4)
door(23.20,.34);shim(23.86,.20,3);bellb(23.95,.15);gasp(23.75,.10,7);laugh(24.1,.13,9,1.2);[thud(t,.09,3) for t in(24.36,24.9)]
whip(25.4,-.2,.24);[cry_ for cry_ in[]];crowd(25.45,27.1,.05,5);horn(25.75,.30,.10,.6);horn(26.15,.42,.10,.6);bellb(26.6,.10)
wellair(27.15,29.0,.045);x=T(1.7);f(np.sin(TA*3100*x)*np.minimum(1,x/.3)*np.minimum(1,(1.7-x)/.5),27.25,.018,0,.1);pop(28.0,.14,-2);cloth(26.95,.12)
# the rain
rain(29.0,32.5,.17);boom(29.35,.13,.4);cloth(29.95,.08);ting(30.04,.15,4);plunge(30.50,.16,.6);boom(31.6,.10,-.4)
shim(32.44,.24,3);f(whoosh(.7,3,6500),32.36,.24,0,.3);[chirp(t,.10,p) for t,p in((32.75,.4),(33.2,-.4),(33.7,.3))];laugh(32.8,.13,9,1.2);claps(32.9,34.1,.05,16);[drip(t,.08,i*2) for i,t in enumerate((32.9,33.4,33.9))]
for i,t in enumerate(np.arange(34.40,37.9,.61)):tock(t,.24,.1);step(t+.12,.13,-5,0,i);step(t+.42,.10,-6,0,i);drip(t+.14,.05,i%4)
gasp(35.7,.09,-4);gasp(37.1,.09,-5)
# I began to suspect
[(pop(t,.17,1+2*i),ting(t+.08,.08,-2)) for i,t in enumerate((38.30,38.62,38.94))];gasp(38.62,.06,5)
walk(40.6,41.35,.2,.15,0);cloth(41.5,.16);creak(41.72,.12);[chirp(t,.05,.5) for t in(42.2,43.0,44.9,47.1)];gasp(45.8,.08,-3)
cloth(48.15,.16);f(whoosh(.4,0,4200),48.6,.12,0,.2);cloth(49.15,.22);coinsS(49.2,50.2,16,.13);[ting(t,.10,-3) for t in(49.35,49.6)];rise(49.95,.6,.05);shim(50.45,.14,2);ting(50.6,.10,-5);coinsS(51.35,51.8,4,.06)
# thirty years ago
rew(52.10,52.44,.26);x=T(4.5);f(nz(flt(rng.standard_normal(len(x)),900,5200)*(.6+.4*np.sin(TA*1.3*x))),52.45,.020,0,.1);laugh(52.7,.09,9,1.3,.2);[bounce(t,.10,3) for t in(53.3,53.75,54.12)];f(whoosh(.5,2,5200),54.08,.14,0,.2);[step(t,.10,3,.2,i) for i,t in enumerate(np.arange(54.25,54.95,.13))]
plunge(55.04,.42,.95);wellair(55.0,57.0,.11);[drip(t,.09,i*2) for i,t in enumerate((55.9,56.35,56.75))]
crick(57.0,59.6,.02);sob(57.3,.07,-4);sob(58.3,.06,-4);ting(59.07,.14,-4);plunge(59.62,.13,.8);coinsS(59.7,61.6,26,.12);wellair(59.65,61.75,.05);[plunge(t,.06,.9) for t in(60.3,60.9,61.4)]
rise(62.0,1.0,.04);shim(62.1,.10,2);[shim(t,.04,2+i%2) for i,t in enumerate((62.6,63.2))]
laugh(63.95,.11,9,1.4,-.2);laugh(65.2,.09,8,1.4,.2);[step(t,.08,3,.3*np.sin(i),i) for i,t in enumerate(np.arange(64.0,67.4,.17))];chirp(64.8,.06,.4);chirp(66.5,.06,-.4)
# doors
whip(67.5,.2,.26);walk(67.55,69.9,.15,.17,1);gasp(68.4,.08,6);gasp(69.4,.08,6)
for a in(70.10,70.70,71.20,71.66):knock(a,.42);knock(a+.11,.34);door(a+.16,.20)
crowd(72.5,74.5,.022,-2);gasp(74.35,.10,2);hush(74.6,78.5,.05);tt(75.0,78.4,1.0,.05);gasp(76.9,.08,-2);chirp(77.9,.03,.5)
# the night without a wish
crick(78.5,84.4,.022);cloth(80.0,.12);[ting(80.27+i*.05,.09,i%5,.5*np.sin(i)) for i in range(9)];coinsS(80.5,82.0,30,.11);[plunge(t,.09,.9) for t in(80.95,81.2,81.5,81.8)];wellair(80.75,81.92,.05);shim(82.0,.09,2);cloth(82.3,.08)
walk(84.5,86.0,.2,.12);clink(85.7,.10,2);clink(85.95,.08,5);steamy(85.2,86.9,.04);laugh(86.0,.09,1,1.3,-.2);pour(86.2,86.9,.09);laugh(86.95,.15,9,1.4,-.3);laugh(87.7,.13,8,1.4,.3);laugh(88.6,.12,9,1.1,0);claps(87.2,89.6,.04,24)
for i,t in enumerate((89.7,90.93,92.17)):f(whoosh(.9,1+i,6000),t,.15,.4*(-1)**i,.3);shim(t+.45,.07,2+i%2);chirp(t+.2,.07,.4)
[chirp(t,.17,.4) for t in(93.45,93.72,94.0,94.32,94.55)];gasp(94.0,.09,-2);f(whoosh(.35,3,6500),94.95,.36,.2,.2);[f(whoosh(.18,5,6500),95.1+i*.16,.14*(1-.12*i),.3,.2) for i in range(5)];tock(95.98,.30,.5);[bounce(96.08+i*.13,.09*(1-.25*i),5,.5) for i in range(3)];laugh(95.2,.10,1,1.3);walk(95.4,97.0,.225,.13)
# and yours?
crick(97.1,111.8,.013);[chirp(t,.04,.5) for t in(97.6,98.9,101.2,103.4)];cloth(97.3,.08);gasp(106.6,.07,-4);hush(106.3,111.84,.04);f(whoosh(1.2,-3,3000),108.2,.12,0,.3)
# (nothing between "your mother" and the kitchen)
steamy(115.6,134.0,.030);walk(115.55,117.1,.39,.09,0);[f(fx('k:glass_001.wav',-3+i%2*2,None,5000),t,.045,-.2,.2) for i,t in enumerate((116.0,116.5,117.0,117.5,118.0,118.5,119.0))];f(fx('k:glass_003.wav',-5,None,4000),117.75,.05,-.2,.2);x=T(6.);f(nz(flt(rng.standard_normal(len(x)),160,1100)*np.minimum(1,x/.4)*np.minimum(1,(6-x)/.8)),115.6,.018,-.2,.1)
gasp(119.35,.13,2);cloth(119.8,.08);click(121.9,.12,-6);cloth(122.5,.12);shim(123.3,.05,2);sob(128.6,.05,6)
cloth(130.95,.14);coin(131.05,.13,-4);shim(131.35,.13,3);ting(131.55,.07,-3)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;X=X*np.interp(q,[float(R(k)) for k in(111.80,111.86,115.62,115.75,133.97,134.02)],[1,0,0,1,1,0])[:,None];Fx=room(F,1.0,.24,.45);Fx=Fx*np.interp(np.arange(len(Fx))/SR,[float(R(k)) for k in(111.80,111.90,115.45,115.6,133.97,134.02)],[1,0,0,1,1,0])[:,None]# his answer stops everything; the cut to black too
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13.5)
