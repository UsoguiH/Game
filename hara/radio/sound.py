# «راديو جدتي»: V1 sound. One tune, from «نام يا حبيبي»: out of a loudspeaker, out of a sleeping boy, hummed at breakfast, sung by a warm room, and out of an old woman
import studio,os
studio.E8=60/104/2
HAP=[76,0,79,84, 0,83,84,0, 81,0,79,76, 0,74,76,0, 77,0,81,86, 0,84,83,0, 79,81,83,84, 0,79,72,0]
HB=[(48,43),(45,40),(41,43),(43,48)];HC=[(60,64,67),(60,64,69),(60,65,69),(59,62,67)]
SNK=[72,0,75,74, 0,72,68,0, 67,0,71,74, 0,72,71,0, 68,0,72,77, 0,75,72,0, 71,72,74,71, 0,68,67,0]
NB=[(36,43),(43,38),(41,36),(43,36)];NC=[(55,60,63),(55,59,62),(56,60,65),(55,59,62)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','%.2f'%(json.load(open('audio/tl_ref.json'))['L'][52][1]+2.20)))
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
# ================= SCORE   everything grows out of one tune, the one the little girl sings: a music box inside a radio, then a child's humming, then a whole warm room
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g*2,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g*2,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g*2.4,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
PL=A(10,3)+.18;X1=S(12)-2.06;X3=S(42)-1.70;X4=E(44)-.40;BLK=E(52)+.80;LIT=S(51)+.02;DRK=A(52,2)-.09;OPN=E(52)+.05;DR0=A(26,1)+.02;HIT=DR0+.62;ON=A(3,5)+.10
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs, and low strings chopping with it
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
big=lambda t,g=.3,s=0:(stab(t,(38+s,44+s,50+s,56+s),g),stab(t+.015,(26+s,33+s,39+s),g*.8))

low=lambda a,z,g=.08,f=.6:st('csus',[36,43],a,z,g*2,f)# the song is in C minor, so the house is too
trc=lambda a,z,g=.07,ms=(36,37),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
big=lambda t,g=.3,s=0:(stab(t,(36+s,42+s,48+s,54+s),g),stab(t+.015,(24+s,31+s,37+s),g*.8))
# the tune of the song. (note, seconds, chord): the girl's own notes, D F Eb D C . G
TN=[(62,.95,0),(65,.55,None),(63,.32,1),(62,.50,None),(60,.85,2),(None,.42,None),(67,1.55,3)]
CHW=[(46,53,58,62),(39,51,55,58),(41,48,53,57),(39,46,55,58)];CHN=[(43,50,55,58),(36,48,51,55),(44,51,56,60),(43,50,55,59)]
def tune(a,z,g=1.,slow=1.,ch=CHW,box=1,fl=0,hum=0,up=12,pad=0,bass=1,k0=0):
    t=float(R(a));k=0;e=float(R(z));rep=k0
    while t<e-.2:
        for m,d,c in TN:
            d*=slow
            if t>=e-.1:break
            if m:
                q=m-12 if (m==67) else m# the last note falls, as in the song
                if box:play(M,'glock',q+up+12,Real(t),.42,None,.13*g*box,.7,.004);play(M,'harp',q+up,Real(t),.45,None,.26*g*box,.6,.004)
                if fl:play(M,'flute',q+up,Real(t),.5,min(d*.98,e-t),.24*g*fl,.5,.004)
                if hum:x=T(min(d*1.02,e-t));f0=440*2**((q-69)/12)*(1+.010*np.sin(TA*5.2*x)*np.minimum(1,x/.3));p=np.cumsum(f0)/SR*TA;y=(np.sin(p)+.42*np.sin(2*p)+.10*np.sin(3*p))*np.minimum(1,x/.05)*np.minimum(1,(x[-1]-x)/.09);M.add(y*.30,Real(t),g*hum,.05,.35)
            if c is not None:
                for i,n in enumerate(ch[c][1:]):play(M,'harp',n,Real(t+i*.10*slow),.36,None,.17*g,.5,.004)
                if bass:play(M,'bass',ch[c][0] if ch[c][0]>=36 else 36,Real(t),.42,None,.30*g,.3)
                if pad:held(M,'csus',[ch[c][0]+(12 if ch[c][0]<41 else 0),ch[c][1]],Real(t),Real(min(e,t+1.75*slow)),.4,.11*g*pad,fade=.35);held(M,'vsus',[ch[c][2]+12,ch[c][3]+12],Real(t),Real(min(e,t+1.75*slow)),.4,.055*g*pad,fade=.35)
            t+=d
        t+=.28*slow;rep+=1
# the hook: low strings, and in one window a music box
low(.0,S(1)-.1,.10,.3);cold(1.2,A(0,5),.8);trc(A(0,6)-.1,S(1)+.1,.06,(36,37),.7);hp((A(0,6)-.05,48),(A(0,7)-.03,60),(A(0,8)-.03,59),(A(0,8)+.4,55))
trc(S(1)-.05,E(1)+.5,.085,(37,38),.4);big(A(1,3)-.04,.34)
# an old thing nobody has heard for years
snk(S(2)-.2,E(2)+.05,lead=.5,comp=.7,counter=.4,perco=.35)
tune(S(3)-.3,A(3,2)-.2,.5,1.25,CHN,bass=0);low(S(3)-.2,ON,.08,.4);trc(A(3,2),ON,.05,(36,37),.8);big(ON-.02,.16)
low(S(4)-.1,S(6)-.1,.09,.4);trc(S(4)-.1,S(5),.075,(36,37),.3);hi_(S(4),S(5)-.1,.045,(79,80),.4);cold(S(5)-.1,S(6)-.3,1.)
# she sings
low(S(6)-.1,S(8),.10,.5);trc(A(6,4)-.2,S(8)-.1,.055,(36,37),1.5);big(S(7)-.05,.17);trc(S(8)-.1,S(9)-.05,.10,(37,38),.5);hi_(S(8),S(9)-.05,.07,(80,81),.7)
big(S(9)-.03,.52);trc(S(9)+.1,S(10)-.1,.085,(36,37),.3);low(S(9),S(10),.11,.3);hi_(A(9,4),S(10)-.1,.055,(79,80),1.8);trc(A(9,6),S(10),.10,(37,38),1.0)
runD(S(10)-.12,PL-.02,.19,.32,(36,36,39,36,41,39,37,35));trc(S(10),PL,.12,(38,39),.7);hi_(A(10,2)-.1,PL,.08,(82,83),.5)
# nothing. and then
big(X1+.02,.66,1);trc(X1+.1,S(13)-.1,.115,(37,38),.3);low(X1,S(13),.12,.3);hi_(S(12)-.2,S(13)-.1,.06,(80,81),.5)
low(S(13)-.1,S(16),.09,.6);cold(S(13)+.3,S(15),1.);big(S(15)-.04,.26);trc(S(15)-.1,S(16)-.1,.085,(36,37),.5)
low(S(16)-.1,S(18),.09,.4);hi_(S(16),A(16,2)+.3,.045,(79,80),.9);big(S(17)-.04,.40);trc(S(17)+.1,S(20)-.1,.075,(36,37),.4);cold(S(18),S(20)-.2,1.,2);stab(A(19,0)-.04,(37,43,49),.14)
big(S(20)-.02,.40,1);low(S(20),S(21)-.1,.11,.3);trc(A(20,2)-.1,S(21)-.05,.10,(37,38),1.0);hi_(A(20,2),S(21)-.1,.055,(80,81),.9)
runD(S(21)-.12,A(21,2)-.1,.2,.26,(36,36,39,36,41,39,37,35));stab(A(21,2)-.05,(39,46,51),.16);low(A(21,2),S(24),.09,.5);trc(S(22)-.1,A(23,2),.06,(36,37),.8)
tune(S(24)-.35,S(25)-.3,.85,1.15,CHW,box=.8,pad=.8)
# morning: she has it in her mouth and does not know
st('csus',[46,53],S(25)-.25,DR0,.06,.4);tune(S(25)-.15,DR0-.05,1.05,.92,CHW,box=.55,hum=1.0,bass=.8)
big(HIT+.02,.20);trc(HIT+.2,S(28)-.1,.065,(38,39),.5);cold(S(27),S(28)-.1,1.);snk(S(28)-.15,E(28)+.1,lead=.5,comp=.7,counter=.4,perco=.4)
low(S(29)-.1,A(29,3)-.2,.07,.4)
# her song
tune(A(29,3)-.2,S(31)-.15,1.4,1.1,CHW,box=.8,fl=.7,pad=.9);tune(S(31)-.1,S(33)-.25,1.5,1.0,CHW,box=1,fl=.55,pad=1.0)
low(S(33)-.15,S(34)-.1,.08,.4);cold(S(33),S(34),1.);arp(M,[46,53,58,62,65,70,74,77],A(34,2)-.15,.06,g=.28);tune(A(34,2)-.05,S(35)-.25,1.0,1.1,CHW,box=.9,fl=.6,pad=1.0)
trc(S(35)-.1,S(36)-.15,.055,(38,39),.4);stab(A(35,3)-.04,(40,46,52),.16);snk(S(36)-.15,A(36,4)-.2,lead=.6,comp=.8,counter=.5,perco=.45);tune(A(36,4)-.15,S(37)-.25,.9,1.0,CHW,box=1.1);xr(A(36,10)-.03,(74,77,82),.07,.16)
snk(S(37)-.15,E(37)+.2,lead=.55,comp=.8,counter=.45,perco=.4)
# the best minute
arp(M,[46,53,58,62,65,70,74,77,82],S(38)-.35,.05,g=.26);tune(S(38)-.25,X3-.05,2.0,1.16,CHW,box=.85,fl=.95,pad=1.35)
# three o'clock
low(X3+.5,S(46),.075,1.4);cold(S(42),S(44),.8);trc(S(43),S(44),.05,(36,37),.7);trc(S(44)-.1,S(46)-.1,.06,(36,37),1.4);hi_(S(45),S(46)-.1,.05,(79,80),1.0)
big(A(46,3)-.05,.30);trc(A(46,3),S(48)-.1,.08,(37,38),.4);low(S(47)-.1,S(49)-.1,.10,.4);trc(A(48,3)-.1,S(49)-.05,.13,(37,38),1.8);hi_(A(48,3),S(49)-.05,.09,(81,82),1.6)
big(S(49)-.34,.62,1);trc(S(49)+.1,DRK,.085,(38,39),.4);low(S(49),DRK,.11,.4);stab(A(50,2)-.04,(38,44,50),.16)
stab(LIT+.16,(39,45,51,57),.26);hi_(LIT,DRK,.06,(82,83),1.4);trc(LIT,DRK,.10,(39,40),1.6);bell((LIT+.20,86),(LIT+.36,85))
hi_(DRK+.1,OPN-.03,.05,(87,88),.3)# a thread, and nothing under it
big(OPN,.95,2);stab(OPN+.01,(20,27,32,38,44),.8);st('vtrem',[86,87,92,93],OPN,BLK+.3,.34,.02,.9);trc(OPN,BLK+.3,.24,(40,41),.02)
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
# the hook
wind(0,2.3,.14);crick(0,2.2,.012);f(whoosh(2.3,-6,1900),.15,.34,0,.4);f(whoosh(.7,0,4200),1.68,.30,0,.3);box(.9,S(1)-.25,.050);crk(2.15,S(1)-.1,.035);thud(A(0,6)-.05,.34,-6);bong(A(0,6)-.03,.16,-2);tt(A(0,6)+.4,S(1)-.1,.5,.10)
cloth(S(1)-.06,.12);crk(A(1,3)-.15,E(1)+.6,.05);thud(A(1,3)-.03,.55,-8);hb(S(1),S(2)-.3,.24,.34);stat(A(1,2)-.2,A(1,3)-.02,.10)
[paper(S(2)-.05+i*.30,.13,(-1)**i*.2,-2) for i in range(4)];[click(A(2,3)-.12+i*.16,.24,-3+i%2) for i in range(5)];f(grain(.35,200,1600,.12),A(2,3)+.02,.14,0,.2)
# last night
wind(S(3)-.3,S(4),.10);breath(S(3),.05,-.3,.8);thud(A(3,2)-.14,.30,-6);tt(A(3,2)-.05,ON-.1,.5,.20);click(ON,.55,-5);powerup(ON+.02,.34);crk(ON+.32,S(4)-.1,.05)
stat(S(4)-.14,S(5)-.2,.24);thud(S(4)-.12,.30,-6);crk(S(5)-.2,PL,.028);cloth(S(5)+.05,.12);gasp(S(5)+.35,.09,5);[bare(A(5,1)-.05+i*.42,.12,.08*(-1)**i) for i in range(5)];hb(S(5),S(6),.18,.24)
bong(S(6)-.05,.15,-2);creak(A(6,2)-.3,.10,-.3);hb(A(6,4),S(9)-.05,.22,.42,74,88);gasp(S(7)-.05,.22,6);slide(S(8)-.05,58,66,.55,.05);stat(S(8)-.1,S(8)+.45,.09)
bong(S(9)-.04,.24,-5);thud(S(9)-.10,.75,-9);gasp(S(9)+.24,.22,7);hb(S(9)+.3,S(10),.24,.36,92,112);tt(A(9,4)-.15,A(9,6)-.15,.5,.22);[bare(A(9,6)+i*.5,.12,-.3) for i in range(5)]
runS(S(10)-.1,A(10,2)-.15,.17,.17,-.2,-3);cloth(A(10,2)-.05,.2);[scr(A(10,2)+.15+i*.2,A(10,2)+.28+i*.2,.10) for i in range(2)]
click(PL,.8,-4);pop(PL+.01,.42,-3);[f(grain(.04,1800,9000,.006),PL+.01+i*.03,.30*(1-i/5),.2*(-1)**i,.2) for i in range(5)];powerdn(PL+.03,.42)
# nothing. then the song is still there
sng(X1,9,0,4.62,.62,rv=.35,fi=.03,fo=.35,shape=([0,1.85,2.02,2.9,3.1,4.6],[1.15,1.15,.20,.20,.52,.36]));thud(X1+.02,.80,-9);gasp(X1+.30,.26,7);hb(X1+.4,S(13),.34,.36,104,112);clk_(E(13)+.1,S(16),.5,.035)
hb(S(13),S(16),.26,.24,96,84);cloth(A(13,1),.10);bare(S(14)+.2,.10);[bare(S(15)-.05+i*.45,.13,.08*(-1)**i) for i in range(4)];wind(S(14),S(17),.10)
sng(S(15)-.25,6,0,None,.34,lo=820,rv=.9,rd=0,fi=.5,fo=.2,shape=([0,2,5,9.5],[.35,.5,.62,.75]))
door(A(16,2)+.1,E(16)+.70,.20,.3);hb(S(16),S(20)-.1,.22,.32,80,92);creak(S(17)+.2,.10,-.1,-2);breath(S(18)+.1,.05,0,.7)
thud(S(20)-.12,.50,-8);bong(S(20)-.03,.13,-2);hb(S(20)+.2,S(21)-.1,.20,.28,92,108);gasp(A(20,2)+.2,.18,6)
sng(E(20)+.12,6,4.70,None,.30,lo=1500,rd=0,rv=.5,fo=.8,shape=([0,2.5,4.0,5.0],[.9,.55,.30,.0]))
runS(S(21)-.05,A(21,2)-.1,.17,.15,.2,-3);cloth(A(21,2)-.05,.34);thud(A(21,2)+.02,.30,-3);cloth(A(22,1)-.05,.16);hb(A(21,2),S(24)-.1,.26,.12,100,72);crick(S(24)-.2,S(25)-.2,.014);breath(S(24)+.2,.06,-.1,.7);breath(A(24,1)+.3,.05,.1,.7)
# morning
chirp(S(25)-.2,.12,.5);chirp(S(25)+.5,.09,-.4);chirp(A(25,2),.08,.2);[clink(S(25)+.1+i*.55,.06,(0,4,2,7)[i],.4*(-1)**i) for i in range(4)];sip(S(26)-.05,.10,2)
gasp(A(26,0)+.12,.16,5);slide(DR0,84,60,.60,.10);smash(HIT,.62);hush(HIT+.6,S(28),.03);[clink(HIT+.5+i*.13,.05*(1-.2*i),9+i,.3) for i in range(4)];cloth(S(27)-.05,.14);pop(A(27,5)-.05,.12,5)
[pop(t,.18,2+3*i) for i,t in enumerate((S(28)+.06,A(28,2)-.02,A(28,3)+.10))];stat(S(28)+.08,S(28)+.40,.06);click(A(28,2)+.02,.3,-4)
hush(S(29)-.1,A(29,3),.03);tt(S(29),A(29,3)-.3,.5,.08);laugh(A(29,3)-.05,.12,2,1.3,.1);sob(A(29,4)-.1,.12,5);sob(A(29,4)+.55,.10,6)
paper(S(30)-.10,.24,0,-2);shim(A(30,1)-.1,.10,3);f(whoosh(.7,2,5200),S(31)-.35,.20,0,.4);crk(S(31),S(33)-.2,.022);click(S(31)+.05,.2,-2);f(whoosh(1.0,-1,3000),S(32)-.3,.24,0,.4);crick(S(32)-.1,S(33)-.2,.012);[breath(A(32,3)-.1+i*.8,.05,.3*(-1)**i,.6) for i in range(3)];[pop(A(31,5+i)-.05,.13,5+3*i) for i in range(2)]
crk(S(33)-.15,S(34)-.1,.045);click(S(34)-.12,.3,-4);sng(S(33)+.1,6,0,1.75,.12,rv=.6,fo=.4);f(whoosh(.8,3,7000),A(34,2)-.35,.26,0,.5);shim(A(34,2)-.05,.16,4)
cloth(S(35)-.05,.12);pop(A(35,1)-.03,.14,4);thud(A(35,3)-.03,.24,-3);laugh(S(36)-.05,.13,3,1.5,.1);[pop(t-.04,.18,q) for t,q in((A(36,8),6),(A(36,10),9))];crk(A(36,4)-.1,E(36)+.2,.02);boing(A(36,8)-.03,.10,6,.4)
[(step(S(37)-.05+i*.45,.18,-3,.05,i),creak(S(37)+.1+i*.45,.05,.1,2)) for i in range(4)];thud(A(37,3)-.20,.42,-1);creak(A(37,3)-.15,.12,.1);[pop(A(37,3)+.12+i*.18,.08,-4+i) for i in range(2)]
crick(S(38)-.2,X3-.1,.014);cloth(S(38)+.2,.16);shim(S(39)-.1,.09,4);laugh(A(40,1),.09,5,1.6,.4);cloth(S(41),.10);breath(A(41,1),.05,0,.7)
# three o'clock
wind(X3,S(45),.12);sng(X3,6,0,None,.60,lo=1100,rv=1.1,fi=.25,fo=.5,shape=([0,1.6,4.0,9.5],[.42,.34,.40,.60]))
thud(S(42)-.03,.40,-7);bong(S(42)-.02,.17,-5);tt(S(42)+.1,S(43),.5,.14);gasp(S(43)+.10,.14,6);cloth(S(43)+.25,.14);hb(S(43),S(46),.20,.28,74,86);[bare(S(44)-.05+i*.5,.13,.08*(-1)**i) for i in range(5)]
door(A(45,2)-.1,E(45)+.85,.18,.3);sng(X3+9.55,6,0,6.4,.40,rv=.6,lo=2600,fi=.1,fo=.5,shape=([0,3,6.4],[.52,.44,.40]))
f(whoosh(.6,-2,3000),A(46,3)-.32,.26,0,.3);thud(A(46,3)-.04,.62,-8);click(A(46,3)-.02,.22,-6);hb(S(46),S(48)-.1,.24,.32,86,96);gasp(S(47)-.04,.16,6)
bong(S(48)-.04,.20,-5);thud(S(48)-.03,.42,-8);hb(S(48)+.4,S(49)-.1,.22,.42,92,112);breath(A(48,3)+.5,.07,-.3,.8)
thud(S(49)-.36,.42,-9);gasp(E(49)+.05,.16,7);hb(E(49)+.1,DRK,.24,.34,104,126);creak(S(50)+.6,.13,-.2,-4)
sng(E(49)+.10,48,0,None,.40,rv=.6,rd=0,lo=3800,fo=.05,shape=([0,.25,.4,3.6,3.9,5.3],[.5,.4,.28,.30,.18,.18]))
# the radio comes on by itself
click(LIT,.42,-5);powerup(LIT+.02,.24);crk(LIT+.1,DRK,.040);buzz(LIT,LIT+.32,.10);f(whoosh(.5,-3,3000),LIT+.02,.22,.3,.3)
[(buzz(t,t+.10,.10),click(t,.20,-2)) for t in(A(52,1)+.09,)]
click(DRK,.50,-6);powerdn(DRK+.01,.26)
# she looks at you
sng(DRK+.10,48,2.10+.0,2.10+OPN-DRK-.10,.18,rv=.5,rd=0,fi=.05,fo=.01)
thud(OPN,1.0,-9);thud(OPN+.015,.7,-3);kn(OPN,.45,-5,.4);gasp(OPN+.02,.30,7);f(grain(.5,2500,9000,.12),OPN,.20,0,.5);thud(OPN+.42,.55,-9)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    w=v.copy()
    for i,wet in((6,.75),(9,.7),(48,.65),(20,0)):# the song: through the loudspeaker; her brother and the end in their own rooms
        a,b=int((float(R(S(i)))-.03)*SR),int((float(R(E(i)))+.10)*SR);y=w[a:b]
        if wet:y=wet*rad(y)+(1.15-wet)*y
        else:y=flt(y,160,5200)*1.45
        q=np.arange(len(y))/SR;y=y*np.minimum(1,q/.02)*np.minimum(1,(q[-1]-q)/.05);v[a:b]=y;k=.14/np.sqrt((y[np.abs(y)>.01]**2).mean());Z.add(y*k,Real(a/SR),.05,0,(1.6 if i in(20,48) else .9)*4)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.5)
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    q=np.arange(len(X))/SR;at=lambda *k:[float(R(x)) for x in k];off=np.interp(q,at(BLK-.02,BLK),[1,0]);e=np.interp(q,at(PL+.02,PL+.10,X1-.03,X1-.01,X3-.12,X3-.06,X3+.35,X3+.5,OPN-.06,OPN-.03,OPN-.012,OPN-.004),[1,0,0,1,1,0,0,1,1,0,0,1])*off;X=X*e[:,None]
    Fx=room(F,1.0,.24,.45);e=np.interp(q,at(PL+.50,PL+.85,X1-.03,X1-.01),[1,0,0,1])*off;Fx=Fx*np.interp(np.arange(len(Fx))/SR,q,e)[:,None];Zx=room(Z,1.0,.30,.7);Zx=Zx*np.interp(np.arange(len(Zx))/SR,q,off)[:,None];v=v[:len(q)]*off[:len(v)] if len(v)<=len(q) else v# the plug; the warm music; the black
    final(v,X,Fx,D,'audio/mix.wav',m_under=14.5,f_under=13.5,solo=Zx)
