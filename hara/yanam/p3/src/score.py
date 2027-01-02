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
Z0=S(1)-.10;AS1=A(12,4)-.08;LO=A(13,2)+.05;LN=A(13,3)-.02;CL1=A(18,2)-.1;DRM=A(24,1)-.10;OPN=A(35,0)+.08;OFF=[A(35,3)-.05,A(35,3)+.30,A(35,5)-.10,A(35,5)+.25,A(35,6)-.02]
EY0=A(47,3)-.35;NO0=A(47,5)+.55;RS0=S(48)-.15;TE0=S(49)-.15;OFFT=A(63,7)+.10;CARD=E(75)+.88;END_=E(75)+2.93;Q1=E(72)+.10;Q2=Q1+.52;Q3=Q2+.60;HD=A(75,2)+.34;NBP=list(np.arange(S(68)-1,S(70),.92))
SB1=[S(8)+.02,A(8,1)+.02];SB2=[S(33)+.02,A(33,1)+.02];BEEP=SB1+SB2# the same list as in the picture
_G=[(1.4,1.5),(S(8)-.4,99),(S(9)+.6,1.5),(S(13),1.7),(S(24),2.0),(S(28)-.3,2.3),(S(33)-.6,99),(S(34)+.35,1.25),(S(47)-.2,1.9),(S(54)-.1,99),(S(56)+.1,.78),(OFFT+.35,99)]
for (_a,_d),(_b,_) in zip(_G,_G[1:]):
    while _a<_b-.35:
        if abs(_a-OFFT-.35)>.01:BEEP.append(_a)
        _a+=_d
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

# a page with herself on it, and the man is in the house
low(.0,Z0,.12,.2);cold(.10,2.0,1.0);trc(.0,2.0,.08,(36,37),1.2);hi_(.6,Z0,.05,(79,80),1.2);tune(2.0,Z0-.1,.75,.85,CHN,box=1.,bass=0);stab(A(0,7)+.03,(36,43,49),.24)
big(Z0+.02,.52);trc(Z0,S(2)-.1,.12,(37,38),.3);hi_(Z0,S(2)-.1,.07,(81,82),.4)
low(S(2)-.05,S(3)-.2,.08,.1);cold(S(3)-.05,S(4),1.3);low(S(3),S(6)-.1,.085,.5);tune(S(4)-.1,S(6)-.15,.9,1.25,CHN,box=1.,bass=.5,pad=.5)
arp(M,[72,68,63,60],S(6)-.05,.80,g=.26);trc(S(6)-.1,A(6,4)-.1,.10,(36,37),1.8);big(A(6,4)-.06,.44);low(A(6,4),S(8)-.3,.09,.2);hi_(A(6,4),S(8)-.4,.06,(80,81),.3)
# (the sound: nothing plays)
low(S(9),S(10)-.1,.06,.4);hi_(S(9),S(10)-.1,.04,(79,80),.8);tune(S(11)-.1,S(12)-.15,.7,1.3,CHN,box=.9,bass=0);big(AS1+.02,.62,1);st('csus',[36,43],AS1,S(13)-.1,.20,.05)
trc(S(13)-.1,LO,.09,(36,37),.6);big(LN+.01,.72,1);trc(LN,S(16)-.1,.13,(37,38),.2);hi_(LN,S(15),.08,(82,83),.2);low(LN,S(16),.12,.1);big(A(15,1)-.05,.34);big(A(15,2)-.05,.42,1)
runD(S(16)-.12,S(17)-.1,.165,.32,(36,36,39,36,41,39,37,35));low(S(17)-.1,S(18)-.1,.10,.3);trc(S(17)-.1,S(18)-.1,.08,(36,37),.5);cold(S(17),S(18),.9)
# he was never a monster
low(S(18)-.1,CL1,.10,.2);tune(CL1,S(20)-.15,1.05,1.35,CHW,box=.95,fl=.5,pad=.9,bass=.7);tune(S(20)-.12,S(22)-.1,1.15,1.35,CHW,box=.8,fl=.9,pad=1.2,bass=.8);low(S(22)-.1,S(23),.08,.5);cold(S(22),S(23),1.1)
tune(S(23)-.1,S(24)-.2,1.1,1.25,CHN,box=.8,fl=.8,pad=1.2,bass=.8)
# everything at once
rarp(DRM-.95,DRM-.02,g=.55);big(DRM+.01,.8,1);trc(DRM,S(25),.14,(38,39),.1);runD(DRM+.05,S(26)-.1,.15,.30,(36,36,39,36,41,39,37,35));hi_(DRM,S(25),.09,(82,83),.2);big(S(25)-.05,.6,2);trc(S(25),S(26),.12,(37,38),.2);arp(M,[91,87,84,79,75,72],A(25,3)-.1,.14,g=.26)
low(S(26)-.1,S(27)-.1,.13,.2);trc(S(26)-.1,A(26,1)-.03,.13,(36,37),.7);big(A(26,1)-.02,.95,2);stab(A(26,1),(20,27,32,38,44),.5);trc(A(26,1),S(27)-.1,.14,(39,40),.1);hi_(A(26,1),S(27)-.1,.10,(83,84),.2)
runD(S(27)-.1,A(27,5)-.1,.15,.30,(38,38,41,38,43,41,39,37));low(A(27,5)-.1,S(28)-.05,.10,.2);hi_(A(27,5)-.1,S(28)-.05,.07,(79,80),.8)
# (the song: the band only holds one low note under it)
st('csus',[36,43],S(28)-.05,S(29)-.15,.09,.8)
low(S(29)-.05,S(32)-.1,.10,.2);big(A(29,4)-.08,.42);hi_(A(29,4),S(31),.06,(80,81),.4);cold(S(30)-.1,S(31),1.1);tune(S(31)-.1,S(32)-.12,1.1,1.2,CHN,box=.9,fl=.6,pad=.9,bass=.6)
runD(S(32)-.12,S(33)-.2,.14,.34,(36,36,39,36,41,39,37,35));big(S(32)-.1,.55,1);big(A(32,2)-.08,.68,2);trc(S(32)-.1,S(33)-.12,.13,(38,39),.5);hi_(S(32),S(33)-.12,.09,(82,83),.8);arp(M,[84,80,75,72,68,63,60,56,51,48,44,39],A(32,2),.08,g=.26)
# her brother
low(S(34)-.05,S(35),.07,.3);tune(OPN,S(37)-.1,1.1,1.3,CHW,box=1.,fl=.4,pad=.9,bass=.6);tune(S(37)-.08,S(39)-.05,1.1,1.3,CHW,box=.7,fl=.8,pad=1.1,bass=.7);tune(S(39)-.05,S(40)-.05,1.,1.3,CHW,box=.9,fl=.5,pad=.8,bass=.4,k0=1);stab(S(40)+.05,(36,43,48,51),.24);low(S(40)-.05,S(41),.09,.1)
low(S(41)-.1,S(43),.09,.4);cold(S(41)-.05,S(42),1.1);trc(S(42)-.1,S(43)-.1,.10,(36,37),1.2);hi_(S(42),S(43)-.1,.06,(80,81),1.);low(S(43)-.1,S(45)-.1,.10,.3);trc(S(43)-.1,S(44)-.1,.07,(36,37),.8);big(A(44,2)-.05,.34);trc(S(44),S(45)-.15,.12,(37,38),.9)
runD(S(45)-.12,S(46)-.3,.15,.32,(36,36,39,36,41,39,37,35));hi_(S(45)-.1,S(46)-.3,.09,(81,82),1.4);trc(S(45)-.1,S(46)-.3,.11,(37,38),1.4)
# the hands, and then the face: the tune at last with all of the strings under it
WM=[(48,55,64,67),(41,53,60,69),(43,55,59,67),(48,55,60,64)]
st('csus',[48,55],S(46)+.08,EY0+.4,.20,.6);hp((S(46)+.10,48),(S(46)+.22,55),(S(46)+.34,64),(S(46)+.46,67),(S(46)+.58,72))
tune(EY0-.05,RS0-.05,1.05,1.05,CHW,box=.75,fl=.0,pad=1.0,bass=.7);tune(RS0,S(51)-.12,2.1,1.35,CHW,box=.9,fl=1.0,pad=2.1,bass=1.0)
st('vsus',[62,65,70],RS0,S(50)+1.0,.16,1.2);st('vsus',[74],TE0,S(50)+1.0,.10,.9);rarp(EY0-.9,EY0-.05,(58,62,65,70,74,77,82),g=.30)
low(S(51)-.12,S(52)-.05,.09,.2);trc(S(51),S(52)-.1,.06,(36,37),.9);tune(S(52)-.1,S(54)-.05,1.2,1.2,CHW,box=1.1,fl=.8,pad=1.2,bass=.7);st('vsus',[74,79,82],S(54)-.9,S(55)-.35,.15,1.0,.8);rarp(S(54)-1.0,S(54)-.05,(60,64,67,72,76,79,84,88),g=.34)
# morning, and this time everybody is in it: the little song in major, dancing by the end
GCH=[(48,55,60,64),(41,53,57,60),(43,55,59,62),(48,55,60,64)]
GT=[(64,.5,0),(67,.5,None),(72,.75,None),(71,.25,None),(69,.5,1),(72,.5,None),(69,1.0,None),(67,.5,3),(72,.5,None),(76,.75,None),(74,.25,None),(74,1.0,2),(71,1.0,None)]
def glad(a,z,g=1.,bt=.52,box=1,fl=.8,pad=1.,bass=1.,pls=0,k0=0,up=0):# pls: plucked chords and a soft drum that skip along with it
    t=float(R(a));e=float(R(z));k=k0;t0=t
    while t<e-.12:
        m,d,c=GT[k%len(GT)];d*=bt;q=m+up
        if box:play(M,'glock',q+12,Real(t),.42,None,.12*g*box,.7,.004);play(M,'harp',q+12,Real(t),.45,None,.24*g*box,.6,.004)
        if fl:play(M,'flute',q+12,Real(t),.5,min(d*.98,e-t),.23*g*fl,.5,.004)
        if c is not None:
            C=GCH[c];n=2*bt*(1 if c is not None else 1)
            for i,x in enumerate(C[1:]):play(M,'harp',x,Real(t+i*.05),.38,None,.18*g,.5,.004)
            if bass:play(M,'bass',C[0] if C[0]>=36 else C[0]+12,Real(t),.42,None,.30*g*bass,.3)
            if pad:held(M,'csus',[C[0],C[1]],Real(t),Real(min(e,t+2.1*bt)),.4,.11*g*pad,fade=.35);held(M,'vsus',[C[2]+12,C[3]+12],Real(t),Real(min(e,t+2.1*bt)),.45,.075*g*pad,fade=.35)
        t+=d;k+=1
    if pls:
        u=t0;i=0
        while u<e-.05:
            if i%2==0:M.add(perc('BDrumNewhit_v2_rr1*'),Real(u),.17*pls,0,.2)
            else:M.add(perc('Tamb1-Hit*'),Real(u),.10*pls,.3,.3)
            u+=bt/2 if 0 else bt;i+=1
        clap_=0
    return k
JP=A(60,3)-.12
rarp(S(55)-.25,A(55,1)-.03,(60,64,67,72,76,79,84,88),g=.26)
st('vsus',[72,76,79],A(55,1)-.05,S(56)+.3,.13,.5);k=glad(A(55,1)-.03,S(57)-.12,1.0,.60,box=1,fl=.5,pad=1.0,bass=.6)
hp((A(57,1)-.02,72),(A(57,1)+.08,76),(A(57,1)+.16,79),(A(57,1)+.24,84));k=glad(S(57)-.10,S(59)-.12,1.12,.54,fl=.9,pad=1.3,bass=.9,k0=0)
st('vtrem',[79,84],S(59)-.10,S(60)-.06,.14,1.6);arp(M,[60,64,67,72,76,79,84],A(59,1)-.05,.10,g=.20);st('csus',[43,50],S(59)-.1,S(60)-.04,.16,1.2)
arp(M,[67,72,76,79,84,88,91],S(60)-.03,.085,g=.24);rarp(JP-.80,JP+.05,(55,59,62,67,71,74,79,83),g=.34)
# the embrace: everything she has been waiting for
stab(JP+.10,(48,55,60,64,67),.34);k=glad(JP+.10,S(61)-.14,1.45,.52,box=1.0,fl=1.0,pad=2.0,bass=1.1,pls=.7)
st('vsus',[76,79,84],JP+.10,S(63)-.2,.17,.6);k=glad(S(61)-.12,S(63)-.16,1.6,.50,box=1.0,fl=1.1,pad=2.2,bass=1.2,pls=1.0,k0=0)
k=glad(S(63)-.14,OFFT-.05,1.0,.52,box=1.0,fl=.5,pad=.9,bass=.8,k0=0);hp((OFFT+.18,67),(OFFT+.30,71),(OFFT+.42,74),(OFFT+.54,79))
k=glad(S(64)-.05,S(65)-.14,1.05,.52,box=1,fl=.7,pad=1.1,bass=.9,k0=0);k=glad(S(65)-.12,S(67)-.16,1.15,.54,box=1,fl=.9,pad=1.5,bass=.9,k0=0)
st('vsus',[76,79,84],S(67)-.14,S(68)-.10,.19,.5);k=glad(S(67)-.14,S(68)-.10,1.7,.46,box=1.1,fl=1.1,pad=2.3,bass=1.2,pls=1.0,k0=0);arp(M,[72,76,79,84,88,91,96],A(67,3)+.05,.075,g=.24)
# seven nights beside him: the same tune, small and close, a bell for every moon; then a door of light into the dream
tune(S(68)-.06,S(70)-.18,1.0,1.18,CHW,box=.9,fl=.55,pad=1.3,bass=.5);[bell((A(68,2)-.06+i*.125,(72,74,76,79,81,84,88)[i])) for i in range(7)]
rarp(A(69,3)-.75,A(69,3)-.02,(60,64,67,72,76,79,84,88),g=.26);arp(M,[72,76,79,84,88,91],A(69,3)+.02,.07,g=.18);st('vsus',[76,79],S(69)-.1,S(70)-.1,.10,.6)
# home, at night. it gets thinner until only the box is left, and the box stops
tune(S(70)-.14,S(72)-.10,.95,1.28,CHW,box=1.,fl=.35,pad=1.0,bass=.4,k0=1);tune(S(72)-.08,Q1-.05,.55,1.5,CHN,box=1.,bass=0);hi_(A(72,1),Q1+.02,.030,(79,80),.5)
# (nothing plays. nothing at all)
hp((S(73)-.06,48),(S(73)+.04,55),(S(73)+.14,60),(S(73)+.24,64),(S(73)+.34,67),(S(73)+.44,72));st('csus',[48,55],S(73)-.06,S(74)+.1,.16,.4);st('vsus',[64,72],S(73),S(74)+.1,.13,.5)
k=glad(S(74)-.12,S(75)-.10,1.1,.56,box=1,fl=.5,pad=1.2,bass=.7);arp(M,[60,64,67,72,76,79,84],S(75)-.45,.065,g=.20)
k=glad(S(75)-.06,CARD-.04,1.6,.50,box=1.0,fl=1.1,pad=2.2,bass=1.2,pls=.9,k0=0);st('vsus',[76,79,84],S(75)-.06,CARD,.17,.5);arp(M,[72,76,79,84,88,91,96],HD+.06,.06,g=.24)
# the last chord, and let it ring
stab(CARD,(48,55,60,64,67,72),.50);arp(M,[60,64,67,72,76,79,84,88],CARD+.02,.05,g=.26);st('csus',[36,48,55],CARD-.02,END_,.20,.05);st('vsus',[64,72,76,79],CARD-.02,END_,.18,.05);bell((CARD+.55,84),(CARD+.80,88),(CARD+1.05,91))
