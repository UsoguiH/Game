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
# ================= SCORE   D minor in the kitchen at night, F major when he sits down with them; it stops dead when she wakes
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
STOP=S(36)-.35;BLK=E(47)-.03;K1,K2=[[A(i,1)+.10,A(i,2)+.12,A(i,3)+.18,E(i)+.34,E(i)+.86,E(i)+1.52] for i in(9,38)];DO=A(13,3)-.05;RV=A(22,1)-.06;SV=A(43,0)-.02;CH7=E(45)+.75
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs, and low strings chopping with it
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
big=lambda t,g=.3,s=0:(stab(t,(38+s,44+s,50+s,56+s),g),stab(t+.015,(26+s,33+s,39+s),g*.8))
# the hook: over the roofs, down to the one lit window, and in
lowm(.0,S(1)-.1,.11,.3);bell((.10,86),(.62,81),(1.12,82));arp(M,[62,65,69,74,77,81],1.36,.05,g=.20);[bell((A(0,5)+.02+i*.13,74+(0,3,7,10,12,15)[i])) for i in range(6)];trm(A(0,5)-.1,S(1),.05,(38,39),.4)
trm(S(1)-.1,S(2)-.25,.08,(38,39),.5);hi_(A(1,2),S(2)-.22,.055,(80,81),1.0);stab(A(1,4)-.08,(38,44,50),.13);big(A(1,6)-.04,.20)
# five of them, six plates
hap(S(2)-.12,A(3,4)-.2,lead=.55,comp=.8,counter=.5,perco=.6);[bell((A(3,4)+i*.115,(77,81,84,86,89)[i])) for i in range(5)];stab(A(3,4)+.60,(40,46,53),.17);lowm(A(3,4)+.6,S(4)-.1,.09,.2)
snk(S(4)-.12,E(5)+.1,lead=.4,comp=.6,counter=.4,perco=.3);bell((S(5)-.02,81),(E(5)+.05,80))
sad(S(6)-.15,E(6)-.1,.85);cold(E(6)+.05,S(7)-.3,1.,2)
# the second night
lowm(S(7)-.2,S(8)-.1,.09,.4);cold(A(7,1),S(8)-.2,1.);trm(S(8)-.2,K1[0]-.05,.07,(38,39),.8);hi_(A(8,1),K1[0]+.1,.05,(79,80),.7);hi_(K1[2],E(9)+.75,.055,(82,83),1.0);trm(K1[1],K1[5],.075,(33,34),.8);big(K1[5]+.02,.20)
lull(S(10)-.05,A(10,2)-.1,.7,flute=.4);stab(A(10,4)-.03,(40,46,52),.17);trm(A(10,4),S(11)-.3,.07,(38,39),.3)
# the third night: she waits
lowm(S(11)-.3,S(13)-.2,.10,.5);cold(S(11)-.1,S(12)-.2,.9);trm(S(12)-.1,S(13)-.2,.07,(38,39),.5);trm(S(13)+.3,DO,.075,(39,40),.4);hi_(DO-.1,A(13,5)+.2,.06,(80,81),.6);trm(DO,S(14)-.1,.095,(40,41),.5);big(E(13)+.62,.17,1)
big(S(14)-.12,.24);trm(S(14)+.1,S(15)-.3,.10,(41,42),.3);hi_(A(14,1),S(15)-.3,.065,(82,83),.7);big(A(14,2)-.04,.30,1)
lowm(S(15)-.3,S(16)-.2,.11,.4);trm(S(15)-.2,A(15,3)-.06,.09,(42,43),.4);hi_(A(15,1),A(15,3),.055,(83,84),.8);big(A(15,3)-.02,.22,2);trm(A(15,3)+.3,S(16)-.12,.085,(33,34),.4)
big(S(16)-.08,.24);snk(A(16,1)-.1,E(16)+.1,lead=.35,comp=.55,counter=.35,perco=.25);lull(S(17)-.12,E(17)+.15,.75,pad=.5,flute=.3);trm(E(17)-.1,S(18)-.1,.08,(38,39),.5)
big(S(18)-.06,.36);trm(S(18)+.2,A(19,1)-.1,.11,(40,41),.2);hi_(S(18)+.2,A(19,1)-.1,.08,(83,84),.5);big(A(19,1)-.05,.44,1);runD(A(19,3)-.1,E(19)+.62,.17,.30);big(E(19)+.66,.20)
# the morning: what her grandmother knew
low(S(20)-.1,S(21)-.2,.07,.5);sad(S(20)-.1,S(21)-.2,.7);cold(S(21)-.1,A(21,3),.9);trm(A(21,2),RV-.02,.085,(38,39),1.0);hi_(S(22)-.4,RV,.06,(81,82),.4)
arp(M,[53,57,60,65,69,72,77,81],RV,.045,g=.28);st('csus',[41,53,60],RV,S(23)-.2,.11,.4);sad(S(23)-.25,E(23)+.15,1.05);st('csus',[38,50],S(23)-.2,S(24)-.1,.07,.5)
lull(S(24)-.1,S(25)-.1,1.,pad=.8,flute=.6);sad(S(25)-.1,E(25)+.2,.9,k=8);low(S(25)-.1,S(26)-.2,.06,.4)
sad(S(26)-.2,S(27)-.15,1.1);lull(S(27)-.15,E(27)+.15,1.,pad=.6,flute=.7);sad(S(28)-.12,E(28)+.9,1.2,k=0);low(S(28)-.1,S(29)-.4,.08,.6)
# she knocks
hap(S(29)-.3,E(29),lead=.4,comp=.6,counter=.4,perco=.35);lull(E(29)+.1,S(31)-.3,1.15,pad=1.1,flute=.8);arp(M,[60,65,69,72,77,81,84],E(30)+.15,.055,g=.24)
# the best supper
arp(M,[53,57,60,65,69,72,77,81,84],S(31)-.28,.035,g=.30);eid(S(31)-.15,STOP,1.12,clap=.12);st('csus',[41,53,60],S(31)-.1,STOP,.09,.3);wh(S(33)-.15,STOP,.075,4);fan(E(35)+.25,.45)
# she wakes. nothing, and then the same night over again
lowm(STOP+1.1,S(37)-.1,.09,.4);cold(A(36,2),S(37)-.1,1.05);trm(S(37)-.2,K2[0]-.1,.085,(39,40),.8);hi_(A(37,1),K2[0]+.1,.055,(80,81),.8);hi_(K2[2],E(38)+.75,.06,(83,84),1.0);trm(K2[1],K2[5]-.05,.085,(33,34),.8);big(K2[4]-.02,.17,1)
trm(S(39)-.3,S(40)-.3,.09,(40,41),.6);cold(S(39)-.1,S(40)-.3,.9);trm(S(40)-.2,S(41)-.1,.09,(41,42),.5);big(A(40,1)-.06,.22,1);hi_(A(40,1)+.1,S(41)-.1,.06,(81,82),.5);trm(S(41),A(42,0)-.05,.08,(38,39),.4)
for i in range(6):m=(62,63,65,66,68,69)[i];t=A(42,i)-.02;bell((t,m+12),(t+.03,m+18));hp((t,m-12));stab(t,(38+i,44+i),.09+.018*i)
trm(A(42,1),SV-.30,.115,(43,44),2.2);hi_(A(42,3),SV-.30,.085,(83,84),2.0)
big(SV,.62);stab(SV+.02,(20,27,32,38),.5);big(SV+.30,.26,1);trm(SV+.3,S(44)-.1,.11,(33,34),.4);hi_(E(43)+.5,S(44)-.05,.075,(84,85),.3)
lowm(S(44)-.1,S(46)-.2,.10,.5);hi_(A(44,2),S(45)-.2,.05,(79,80),.6);stab(A(44,2)-.03,(39,45,51),.15);trm(S(45)-.1,CH7,.08,(32,33),.8);big(CH7,.34,1);hi_(CH7,A(46,1)-.1,.075,(84,85),.4)
big(A(46,1)-.02,.36,2);lowm(A(46,2),BLK+.3,.06,.8);trm(A(47,1),BLK+.3,.07,(33,34),1.0);hi_(A(47,3),BLK+.3,.055,(80,81),.7)
