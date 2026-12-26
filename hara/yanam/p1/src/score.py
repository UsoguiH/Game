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
# ================= SCORE   the tune of the little song again, under a house where nobody may sleep
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g*2,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g*2,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g*2.4,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g*2.4,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
CUT=E(19)+.12;C2=A(49,1)+.12;D2=A(49,2)-.02;D3=E(52)-.02;WK1=A(23,2)-.02;BK=A(24,2)-.05;TRN=A(26,2)-.05;WK2=A(38,1)-.03;SG0=A(38,2)-.05;H1=A(35,1)-.03;H2=A(35,2)+.10;EYE=A(36,3);K1=A(45,1)+.18;K2=A(45,4)+.18;K3=A(45,7)+.14;KN=[A(53,i)+.02 for i in range(3)];LST=E(60)-.03;CARD=E(60)+.72;END_=CARD+2.0;HT=[A(22,4)-.12+i*.16 for i in range(5)];WSH=A(18,5)
MAN=A(6,4)+.42;FACE=A(6,5)-.05
EYES=[(A(19,3)+.30,S(20)-.10),(S(29)-.4,A(38,1)+.10),(A(49,1)+.1,A(49,3)+.15),(A(52,1)+.1,S(53)-.10)]
BEEP=[]# the same list as in the picture
_G=[(A(1,3),.80),(S(13)+.10,.80),(EYES[0][0],1.75),(EYES[0][1],.80),(EYES[1][0],2.2),(S(31)+.22,2.2),(EYES[1][1],.80),(EYES[2][0],1.7),(EYES[2][1]+.3,.80),(EYES[3][0],1.7),(EYES[3][1]+.3,.80),(E(60)+.9,1)]
for (_a,_d),(_b,_) in zip(_G,_G[1:]):
    while _a<_b-.35:BEEP.append(_a);_a+=_d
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

# the hook: the sea in the street
low(.0,S(2)-.1,.12,.2);trc(.0,1.7,.06,(36,37),.3);cold(.2,S(1)-.1,.9);hp((A(0,3)-.05,48),(A(0,4)-.03,60),(A(0,5)-.03,59));hi_(S(0)+1.6,S(1),.05,(79,80),.6)
trc(S(1)-.05,A(1,4),.08,(37,38),.4);big(A(1,5)-.02,.42);trc(A(1,5),E(1)+.35,.10,(38,39),.3)
# seven nights
snk(S(2)-.18,S(3)-.2,lead=.32,comp=.6,counter=.2,perco=.35)
# the cat, the snow: his good dreams, in the major
low(S(3)-.2,A(3,4)-.1,.06,.3);bell((A(3,2),82),(A(3,2)+.18,86));tune(A(3,4)-.1,S(4)-.15,1.4,.80,CHW,box=1.1,bass=1);xr(A(3,4)-.04,(74,77,82),.07,.16)
low(S(4)-.1,A(4,4)-.1,.06,.3);bell((A(4,2),84),(A(4,2)+.18,87),(A(4,2)+.36,91));arp(M,[46,53,58,62,65,70,74,77,82],A(4,4)-.2,.05,g=.28);tune(A(4,4)-.1,S(6)-.35,1.6,.80,CHW,box=1.0,fl=.8,pad=.8)
# the man with no face
low(S(6)-.15,S(7)-.2,.12,.2);trc(A(6,2),S(7)-.2,.085,(36,37),1.2);stab(MAN,(36,42,48),.20);big(FACE+.32,.50);hi_(FACE,S(7)-.2,.07,(80,81),.4)
# his feet
snk(S(7)-.1,A(8,3)-.2,lead=.35,comp=.8,counter=.3,perco=.45);low(S(7),S(9),.08,.5);trc(S(8),A(8,4),.08,(36,37),1.0);big(A(8,4)-.04,.40);trc(A(8,4),S(9)-.1,.07,(37,38),.3)
# what mother said
low(S(9)-.1,S(11)-.1,.10,.5);hi_(S(10)-.1,S(11)-.1,.05,(79,80),.6);trc(S(10)-.1,S(11)-.15,.06,(36,37),.8);hp((A(9,2)-.03,48),(A(10,2)-.03,47))
tune(S(11)-.15,A(11,5)-.1,1.0,1.3,CHN,box=.8,bass=.6);cold(A(11,5)-.1,S(12)-.2,1.1);low(A(11,5)-.1,S(12)-.1,.09,.3);stab(A(11,9)-.04,(36,42,48),.18)
# a sound in the house
low(S(12)-.1,S(14)-.1,.075,.6);hi_(S(12),A(12,6)-.05,.03,(79,80),.6)
snk(S(14)-.1,A(14,3)-.12,lead=.5,comp=.8,counter=.4,perco=.4);low(A(14,3)-.1,S(15)-.3,.08,.4);cold(A(14,4),S(15)-.3,.9,2)
# the seventh night
big(A(15,1)-.04,.34);trc(S(15)-.1,S(16)-.1,.07,(36,37),.4);low(S(15)-.2,S(18)-.3,.10,.4);cold(S(16),S(18)-.3,1.);stab(A(16,2)-.04,(34,41,46),.16)
# twelve: we play so that he does not sleep
runD(S(18)-.2,S(19)-.3,.165,.24,(41,41,45,41,46,48,46,45));hap(S(18)-.2,S(19)-.35,lead=1.0,comp=1.1,counter=.8,perco=1.0);xr(WSH-.03,(84,79,74,70),.05,.18)
# half past
low(S(19)-.1,CUT,.09,.4);cold(S(19),A(19,3)-.1,1.);trc(A(19,3)-.1,CUT,.08,(36,37),.8)
# the song in the wall: the band holds its breath
low(CUT+.55,S(21)-.05,.07,.4);big(CUT+.55,.26);hi_(A(20,2),S(21)-.05,.045,(79,80),.5)
low(S(21),S(22)-.1,.035,1.0);low(S(22)-.1,WK1,.09,.4);trc(HT[0]-.1,WK1,.09,(36,37),.6);big(HT[4]+.05,.36);hi_(HT[0],WK1,.07,(81,82),1.4);runD(S(23)-.1,WK1,.17,.26,(36,36,39,36,41,39,37,35))
# it stops. and one of them does not turn back
big(BK+.02,.40);low(BK+.3,S(27)-.2,.08,.4);cold(S(25)-.4,S(26)-.1,1.);hi_(S(25),TRN,.06,(80,81),1.2);trc(S(25),TRN,.07,(36,37),1.4);big(TRN+.02,.62,1);trc(TRN+.1,S(27)-.2,.10,(38,39),.3)
# one minute, no more
runD(S(27)-.15,S(29)-.25,.19,.28,(36,36,39,36,41,39,37,35));low(S(27),S(29)-.2,.08,.3);trc(S(28)-.1,S(29)-.2,.09,(37,38),1.0)
big(A(29,2)-.04,.50);low(S(29)-.1,S(31)-.05,.11,.3);trc(A(29,2),S(31)-.05,.05,(36,37),.4);hi_(S(30),S(31)-.05,.05,(79,80),.8)
low(S(31),S(32)-.1,.04,.5)
# the sea comes in under the door
low(S(32)-.1,S(34),.10,.4);trc(S(32),S(33)-.1,.07,(36,37),1.2);big(S(33)-.06,.42);trc(S(33),S(34)-.1,.10,(37,38),.6);arp(M,[36,43,48,51,55,60,63,67],S(33)-.05,.06,g=.24)
low(S(34)-.1,S(37),.13,.3);trc(S(34)-.1,H1-.05,.10,(36,37),1.6);runD(A(34,4)-.1,H1-.05,.20,.28,(36,36,37,36,39,36,37,35));big(H1,.66);trc(H1+.2,H2-.05,.10,(37,38),.4);big(H2,.74,1);trc(H2+.2,S(36)-.1,.11,(38,39),.4)
hi_(S(36)-.1,EYE-.04,.10,(81,82),1.2);trc(S(36)-.1,EYE-.05,.13,(37,38),1.2);big(EYE-.03,.95,2);trc(EYE+.1,WK2-.02,.14,(39,40),.4);hi_(EYE+.2,WK2-.02,.10,(83,84),.6);runD(S(37)-.1,WK2-.05,.15,.34,(38,38,41,38,43,41,39,37))
# and there is no sea
cold(A(38,3),S(40)-.1,1.1);low(SG0+.4,S(40)-.1,.055,.6);hp((A(39,2)-.03,55),(A(39,3)-.03,51))
# he stands under the lamp
low(S(40)-.1,S(43),.10,.6);cold(S(40),S(42)-.1,.8,4);big(A(41,3)-.05,.42);trc(A(41,3),S(43)-.1,.07,(36,37),.5);stab(A(42,1)-.04,(36,43,49),.20)
trc(S(43)-.12,S(44)-.05,.12,(37,38),.7);hi_(S(43)-.1,S(44)-.05,.09,(80,81),.7);rarp(S(44)-.85,S(44)-.02,g=.42);big(S(44)+.03,.92,1);low(S(44),S(45)-.1,.12,.2);hi_(S(44),S(45)-.12,.08,(82,83),.1)
# three locks
runD(S(45)-.1,S(46),.17,.36,(36,36,39,36,41,39,37,35));[stab(q,(36,43,48),.24) for q in(K1,K2,K3)];low(S(46)-.05,S(47)-.2,.09,.3);cold(S(46),S(47)-.2,1.);stab(A(46,3)-.03,(36,43,51),.16)
# two o'clock
low(S(47)-.1,S(49)-.1,.085,.4);cold(S(47),S(48)-.1,1.,4)
[play(M,'harp',m,R(t+i*.07),.45,None,.26,.4,.002) for t,q in((A(48,2)-.06,(63,60,55,51,48)),(A(48,3)-.05,(48,51,55,60,63)),(A(48,4)-.06,(62,59,55,50,47)),(A(48,5)-.05,(47,50,55,59,62))) for i,m in enumerate(q)]
trc(S(49)-.1,D2,.10,(36,37),.7);low(D2+.5,S(50),.08,.2);hi_(D2+.5,S(50)-.1,.06,(79,80),.8)
stab(A(50,1)-.04,(36,42,48),.24);trc(S(50)-.1,S(51)-.1,.10,(37,38),.9);hi_(S(50),S(51)-.08,.07,(80,81),.9);big(S(51)-.06,.80,1);low(S(51),S(52),.13,.2);trc(S(51)+.1,D3,.13,(38,39),.4);hi_(S(52)-.1,D3,.09,(81,82),.8);runD(S(52)-.15,D3-.03,.16,.32,(36,36,39,36,41,39,37,35))
# three knocks, and nothing under them
low(KN[2]+.15,S(54)-.1,.09,.3);big(S(54)-.04,.95,2);low(S(54),S(56),.14,.2);trc(S(54)+.1,S(55)-.05,.14,(38,39),.3);hi_(S(54),S(55)-.05,.09,(82,83),.3)
stab(A(55,2)-.04,(37,43,49),.24);trc(S(55)-.05,S(56)-.1,.09,(36,37),.5);cold(S(55),S(56)-.1,.8)
runD(S(56)-.12,S(57)-.15,.175,.32,(36,36,39,36,41,39,37,35));trc(S(56)-.1,S(57)-.12,.13,(37,38),1.6);low(S(56),S(57)-.1,.13,.3);hi_(A(56,4)-.1,S(57)-.12,.08,(81,82),.8)
# he turns. he says it very quietly
low(S(57)-.05,S(60)-.1,.075,.5);cold(S(57),S(58)-.1,.9);tune(S(58)-.1,S(59)-.1,.55,1.35,CHN,box=.9,bass=0);hi_(S(59)-.1,S(60)-.08,.07,(80,81),.8);trc(S(59)-.1,S(60)-.08,.08,(37,38),.8)
big(LST+.02,1.0,2);stab(LST+.03,(20,27,32,38,44),.8);st('vtrem',[86,87,92,93],LST,CARD+.1,.30,.02,.6);trc(LST,CARD+.2,.24,(40,41),.02);low(CARD-.1,END_,.12,.2);cold(CARD+.2,END_,1.2);big(CARD+.10,.30)
