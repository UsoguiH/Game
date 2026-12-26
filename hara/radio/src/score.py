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
