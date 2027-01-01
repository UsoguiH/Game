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
PB=[A(35,0)+.02,A(35,1)+.02];HB2=[S(47)+.02,A(47,1)+.02];Z0=4.08;HD0=A(3,2)-.05;WS1=A(4,3)+.16;TRN=A(12,2)+.02;FC1=E(12)+.30;FC2=E(14)+.16;SL1=A(16,2)-.02
OP1=A(39,2)-.02;OP2=A(42,1)-.05;ER1=A(44,3)-.55;FL=A(62,3)+.12;PG=[S(63)-.10,S(64)-.06,S(65)-.06,S(67)-.12,A(71,2)-.12];DDS=[S(45)-.16,A(45,3)-.06,A(45,4)-.06];CARD=E(75)+.72;END_=CARD+2.0;BK1=2.36;BK2=2.93
WRD=A(20,3)+.42;MIR=S(56)-.22;RNG=[]
_u=S(28)-.30
while _u<S(29)+.05:RNG.append(_u);_u+=.95
BEEP=PB+HB2# the same list as in the picture
_G=[(1.7,1.0),(S(12)-.2,99),(S(19)-.3,1.0),(S(28)-.2,99),(S(39),1.15),(S(44),1.4),(S(46)+.5,99),(S(48)+1.6,2.0),(S(49)+.7,1.35),(S(55)+.4,1.5),(S(62),1.4),(E(75)+.6,1)]
for (_a,_d),(_b,_) in zip(_G,_G[1:]):
    while _a<_b-.35:BEEP.append(_a);_a+=_d
BEEP.sort()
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

# the hook: the street from above, a man under a lamp, and he is nearer
low(.0,S(1),.13,.2);trc(.0,BK1,.07,(36,37),1.0);cold(.15,BK1,1.0);hp((A(0,3)-.05,48),(A(0,4)-.03,60),(A(0,5)-.03,59));hi_(.5,BK1,.05,(79,80),1.2)
big(BK1+.13,.36);trc(BK1+.14,BK2,.09,(37,38),.1);big(BK2+.13,.46,1);trc(BK2+.14,Z0+.3,.12,(38,39),.2);hi_(BK2+.14,Z0+.6,.08,(82,83),.3)
low(S(1),S(3),.11,.3);trc(S(1)-.1,S(2)-.1,.09,(36,37),.5);stab(A(1,4)+.62,(36,42,48),.22);tune(S(2)-.05,S(3)-.2,.6,.9,CHN,box=.8,bass=0)
# the handle
low(S(3)-.1,S(5),.12,.3);trc(S(3)-.1,HD0,.07,(36,37),1.0);trc(HD0,S(4)-.1,.12,(37,38),.9);hi_(HD0,S(4)-.1,.09,(80,81),1.2);stab(HD0-.02,(36,43,49),.22)
runD(S(4)-.12,WS1,.165,.34,(36,36,39,36,41,39,37,35));big(WS1,.60)
low(WS1+.3,S(7)-.1,.09,.5);cold(S(5)-.1,S(6),.9);hi_(S(6),S(7),.05,(79,80),1.0);trc(S(6),S(7),.07,(36,37),1.2)
# under the water: only the bottom of the orchestra
st('csus',[29,36],S(7)-.1,S(8)-.2,.22,.6);hi_(S(7),S(8)-.2,.035,(74,75),1.0)
# out by the other door
runD(S(8)-.15,S(11)-.25,.17,.36,(36,36,39,36,41,39,37,35));low(S(8)-.1,S(11)-.2,.12,.2);trc(S(8)-.1,S(10)-.1,.10,(37,38),.6);stab(A(8,2)-.03,(36,43,51),.22);big(A(9,2)-.06,.36)
# his back
low(S(11)-.2,FC1-.5,.10,.4);cold(S(11)-.1,S(12),1.0);trc(S(12)-.1,FC1-.5,.11,(36,37),1.3);hi_(S(12),FC1-.5,.08,(80,81),1.3)
big(FC1+.02,1.0,1);stab(FC1+.03,(20,27,32,38,44),.75);trc(FC1+.05,S(14)-.1,.10,(38,39),.05);hi_(FC1+.05,S(14)-.1,.09,(83,84),.1)
low(S(14)-.1,FC2-.5,.10,.3);trc(S(14),FC2-.5,.12,(37,38),1.0);hi_(S(14),FC2-.5,.09,(81,82),1.1)
big(FC2+.02,1.0,2);stab(FC2+.03,(21,28,33,39,45),.6);trc(FC2+.05,S(16),.07,(39,40),.05);hi_(FC2+.05,S(16),.07,(84,85),.1)
runD(S(16)-.12,SL1,.13,.26,(38,38,41,38,43,41,39,37));big(SL1+.02,.55)
# he has forgotten them
low(S(17)-.1,S(19)-.2,.085,.5);tune(S(17)-.1,S(18)-.1,1.05,1.35,CHN,box=.95,hum=.0,pad=.7,bass=.6);cold(S(18),S(19)-.1,1.1);stab(A(18,1)-.04,(36,42,48),.24)
trc(S(19)-.1,S(20)-.1,.09,(36,37),1.0);low(S(19)-.2,S(20),.11,.3);runD(S(20)-.12,WRD-.02,.16,.36,(36,36,39,36,41,39,37,35));trc(S(20)-.1,WRD-.02,.12,(37,38),.6)
# (inside the wardrobe there is no music at all, until the telephone)
low(S(28)-.25,S(29)-.2,.12,.05);stab(S(28)-.30,(36,42,48,54),.40);trc(S(28)-.2,S(29)-.2,.08,(37,38),.2)
low(S(29)-.2,S(30)-.1,.08,.4);hi_(S(29)-.1,A(29,2),.05,(79,80),.8);tune(A(29,2)-.05,S(31)-.1,1.1,1.3,CHW,box=.9,fl=.9,pad=1.0,bass=.7)
low(S(31),S(33)-.1,.09,.4);trc(S(31)-.1,S(32)-.1,.09,(36,37),.7);cold(S(32)-.1,S(33),1.0);tune(S(33)-.15,S(34)-.1,1.1,1.3,CHN,box=.9,fl=.9,pad=1.0,bass=.7)
low(S(34)-.1,S(35)-.05,.08,.3);hi_(S(34),S(35)-.05,.07,(80,81),1.2);low(S(35)+.02,E(35)-.1,.04,.3)
low(S(37)-.1,S(39)-.1,.10,.4);trc(S(37)-.1,A(38,3)-.05,.08,(36,37),1.4);cold(S(37),S(38),.9);big(S(38)-.10,.44);big(A(38,3)+.40,.56,1)
# the rooms that are not there
runD(S(39)-.15,OP1,.16,.36,(36,36,39,36,41,39,37,35));low(S(39)-.1,OP1,.10,.2);big(OP1+.02,.40);trc(OP1+.1,S(40)-.1,.11,(37,38),.5);big(S(40)-.12,.55,1)
low(S(40)+.1,S(42)-.1,.10,.3);cold(S(41)-.1,S(42),1.2);st('csus',[29,36],S(41)-.1,S(42),.18,.8)
runD(S(42)-.1,OP2,.15,.34,(36,36,39,36,41,39,37,35));big(OP2+.06,.66,1);trc(OP2+.1,S(43),.12,(38,39),.2);low(S(42),S(44),.10,.2)
hi_(S(43)-.1,ER1,.08,(80,81),1.0);stab(A(43,1)-.04,(36,43,49),.24);low(S(44)-.1,S(45),.10,.3);trc(ER1,S(45)-.1,.12,(37,38),.8);arp(M,[79,75,72,68,63,60,56,51,48,44],ER1+.2,.13,g=.24)
runD(DDS[0],S(46)-.15,.13,.27,(36,36,39,36,41,39,37,35));trc(DDS[0],S(46)-.12,.11,(38,39),.9);hi_(DDS[0],S(46)-.12,.07,(82,83),.9);[big(t+.02,g,s) for t,g,s in((DDS[0],.42,0),(DDS[1],.55,1),(DDS[2],.68,2))];arp(M,[84,80,75,72,68,63,60,56,51,48,44,39],DDS[0]+.3,.07,g=.26)
# slower
low(S(46),S(47)-.05,.08,.3);low(S(48)-.05,S(50),.075,.5);trc(S(49)-.1,S(50)-.1,.09,(36,37),1.8);hi_(A(49,5)-.1,S(50)-.1,.06,(79,80),1.0)
tune(S(50)-.15,S(51)-.1,.8,1.3,CHN,box=1.0,bass=0);low(S(51)-.1,S(52),.08,.4);cold(A(51,1),S(52)-.1,1.1);stab(A(51,3)-.04,(36,42,49),.20)
low(S(52)-.1,S(55),.09,.6);hi_(S(52),S(53)-.1,.05,(79,80),1.4);cold(S(53)-.1,S(54),1.0);tune(S(54)-.1,S(55)-.1,.7,1.45,CHN,box=.9,bass=0);rarp(MIR-1.15,MIR-.02,g=.50);trc(S(55)-.1,MIR-.02,.11,(36,37),.9)
# (the mirror: nothing plays)
trc(S(59)+.35,S(60)-.10,.07,(36,37),.7)
big(S(60)-.10,.62,1);trc(S(60)-.05,S(61)-.1,.12,(37,38),.3);runD(S(60)-.05,S(61)-.15,.16,.32,(36,36,39,36,41,39,37,35));low(S(60)-.1,S(62)-.1,.11,.2);big(A(60,4)-.05,.40);hi_(S(61),A(61,2)-.05,.09,(81,82),.9);big(A(61,2)-.03,.80,2);trc(A(61,2),S(62)-.1,.13,(39,40),.2)
# page after page
low(S(62)-.1,S(66)-.1,.08,.5);cold(S(62),S(63),.9);tune(S(63)-.15,S(66)-.2,1.15,1.15,CHN,box=1.05,pad=.6,bass=.7);stab(PG[1],(36,43,48),.14);stab(PG[2],(36,43,50),.18)
trc(S(66)-.1,S(67)-.15,.10,(36,37),.9);big(A(66,3)-.05,.42);low(S(66)-.1,S(68),.11,.3);big(PG[3]+.05,.46,1);trc(S(67),S(69)-.1,.11,(37,38),2.0);hi_(S(68)-.1,S(69)-.10,.10,(80,81),1.5)
big(S(69)-.10,.62,2);stab(S(69)-.09,(20,27,32,38,44),.4);trc(S(69),S(71)-.1,.14,(38,39),.2);hi_(S(69),S(71)-.1,.09,(82,83),.3);hb_=0
low(S(71)-.1,S(72),.09,.3);trc(S(71)-.1,S(72)-.1,.08,(36,37),1.4);rarp(S(72)-.95,S(72)-.05,g=.34)
tune(S(72)-.10,S(74)-.1,1.25,1.1,CHW,box=1.15,fl=.6,pad=.9);low(S(74)-.1,S(75),.09,.3);hi_(S(74)-.1,S(75)-.05,.08,(80,81),.9);trc(S(74)-.1,S(75)-.05,.10,(36,37),.9)
tune(S(75)-.05,E(75)-.1,.75,1.2,CHN,box=1.0,bass=0);low(S(75)-.05,E(75)+.1,.05,.3)
big(E(75)+.16,1.0,2);stab(E(75)+.17,(20,27,32,38,44),.8);trc(E(75)+.16,CARD+.4,.22,(40,41),.02);st('vtrem',[86,87,92,93],E(75)+.16,CARD+.3,.24,.02,.7);low(CARD-.1,END_,.12,.2);cold(CARD+.1,END_,1.3);big(CARD+.10,.30)
