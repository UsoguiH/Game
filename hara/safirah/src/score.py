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
# ================= SCORE   D minor, night. Low fifths a step nearer each hour; nothing under the whistles. F major for the two at the window. It stops dead when he stops waving
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
W0=.05;Wp=[A(0,6)+d for d in(0,.30,.60)];W2=S(2)-.50;W3=[S(3)+d for d in(0,.20,.40)];W6=E(6)+.12;W8=[E(8)+.12,E(8)+.86];W11=S(11)-.68;W12=S(12)-.68;W13=S(13)-.72;W42=E(42)+.10;W54=S(54)-.70;W55=S(55)-.72;BLK=S(56)-.80;STOP=S(50)-.10;OFF=A(14,1)-.02;OFFN=A(21,1)-.04
# the hook: the whistle first and alone, then a held breath under her
lowm(.35,S(1)+.1,.10,.5);bell((1.25,86),(1.95,81),(2.70,82));hi_(A(0,4),Wp[0]-.05,.04);trm(S(1)-.1,E(1)+.15,.07,(38,45),.3);drops(S(1)+.05,(86,82,81,77,74),.09,.34);stab(A(1,2)-.06,(38,44,50,56),.22);hi_(A(1,2),E(1)+.2,.05,(80,81),.2)
# what they mean: one, all is well; three, hide
lull(S(2)+.25,E(2)+.25,.7,pad=.4);trm(S(3)-.2,E(3)+.2,.075,(38,39),.2);[stab(S(3)+d,(38+k,44+k,50+k),.10+.03*k) for k,d in enumerate((0,.20,.40))]
snk(S(4)-.1,E(4)+.3,lead=.45,comp=.65,counter=.4,perco=.25)
# tonight
lowm(S(5)-.2,S(6)-.3,.08);cold(S(5),S(6)-.4,.9)
hour(S(6)-.25,(38,45,53,57),.11);lowm(S(6),W6-.05,.07);snk(S(7)-.15,E(7)+.3,lead=.45,comp=.65,counter=.4,perco=.3)
hour(S(8)-.23,(39,46,54,58),.14);lowm(S(8),W8[0]-.05,.08);trm(W8[1]+.55,E(9)+.35,.06,(39,40),.4);hi_(S(9),E(9)+.4,.05,(75,76))
hour(S(10)-.30,(40,47,55,59),.18);trm(S(10),W11-.10,.08,(40,41),.4);hi_(A(10,1),W11-.05,.05,(76,77),.4)
trm(W11+.6,W12-.12,.07,(40,41),.3);trm(W12+.6,W13-.12,.085,(41,42),.3);hi_(S(12),W13-.1,.06,(77,78),.4);stab(W13+.02,(35,41,47,53),.30);trm(W13+.6,OFF,.09,(35,36),.3)
stab(OFF,(33,39,45,51),.26);lowm(OFF+.1,S(15)-.4,.085,.3);cold(OFF+.3,S(15)-.4,.8);hi_(A(14,5),S(15)-.1,.06,(78,79),.6);stab(S(15)-.40,(38,44,50,56),.24);trm(S(15)-.35,S(16)-.35,.07,(38,39),.3)
# the long shadow: one low step after another
for k,t in enumerate(np.arange(S(16)-.30,S(18)-.3,1.21)):st('csus',[33+(k%4),40+(k%4)],t,t+1.15,.105,.25);bell((t+.62,81-(k%3)))
trm(S(16)-.2,S(18)-.3,.05,(33,34),.8);hi_(S(17),E(17)+.4,.05,(75,76),.5);stab(A(18,1)-.05,(41,47,53,59),.17);trm(S(18)-.1,S(20)-.2,.075,(41,42),.3)
[bell((t,84+i%2)) for i,t in enumerate(np.arange(S(19)-.1,E(20)+.1,.30))];trm(S(20)-.15,OFFN,.09,(42,43),.3);hi_(S(20),OFFN,.055,(78,79),.5)
stab(OFFN,(33,39,45,51),.24);hi_(OFFN+.4,S(22)-.3,.085,(83,84),.9);trm(OFFN+.3,S(22)-.2,.085,(33,34),.5);stab(E(21)+1.22,(35,41,47,54),.22)
lowm(S(22)-.1,A(22,2),.09,.4);arp(M,[74,69,65,62,57,50],A(22,2)-.03,.10,g=.20);lowm(A(22,2)+.2,S(23)-.3,.05,.8)
# him
sad(S(23)-.2,S(24)-.2,.55,flute=0);lull(S(24)-.2,S(25)-.5,.95,pad=.9,flute=.7,slow=1.35);arp(M,[53,57,60,65,69,72],A(24,5)-.05,.05,g=.18)
# the morning, and what mother says
hap(S(25)-.4,E(26)+.2,lead=.55,comp=.8,counter=.6,perco=.6);wah(A(27,1)-.02,(58,57,56),.24,.16);lowm(A(27,1),S(29),.07,.4)
stab(A(29,1)-.05,(38,45,53,57),.13);cold(S(29),S(30),.9);lowm(S(29),S(31)-.1,.075);sad(S(30)-.05,E(31)+.05,.8);stab(E(31)+.10,(38,44,50,56),.20);hi_(E(31)+.15,S(32)-.1,.045)
lowm(S(32)-.2,S(35)-.2,.07);cold(S(32),S(33),.8);bell((S(33),81),(S(33)+.7,84));drops(A(33,2),(69,72,74,77),.09,.30);rarp(A(34,2),S(35)-.25,(50,53,57,62,65,69),.28);stab(S(35)-.05,(41,48,57,60),.16);arp(M,[53,57,60,65,69,72,77,81],S(35)-.02,.055,g=.20)
# grandmother
sad(S(36)-.2,A(37,2)-.1,.85);lull(A(37,2)-.05,S(39)-.1,.9,pad=.8,slow=1.3);sad(S(39)-.05,S(40)-.4,.95,flute=1,k=8)
# the window: the warmest the film gets
lull(S(40)-.3,S(41)-.2,1.05,pad=1.,flute=.6,slow=1.35);hour(S(41)-.12,(41,48,57,60),.10);low(S(41),W42-.05,.05,.4)
lull(S(43)-.1,S(46)-.12,1.15,pad=1.2,flute=.8,slow=1.3);arp(M,[53,57,60,65,69,72],A(45,2)-.05,.05,g=.17)
lull(S(46)-.12,STOP+.4,1.45,pad=1.7,flute=1.1,k=0,slow=1.22);st('vsus' if 0 else 'csus',[53,60],S(47)-.1,STOP+.3,.09,.8);arp(M,[53,57,60,65,69,72,77,81,84],S(48)-.05,.06,g=.22)
# he looks behind them
stab(A(51,1)-.03,(33,39,45,51),.24);trm(A(51,1),S(53)-.1,.06,(33,34),1.0);hi_(S(52),S(53),.045,(75,76),.8);trm(S(53),W54-.06,.085,(34,35),.4);hi_(E(55)+.15,BLK-.05,.075,(82,83),2.0);trm(E(55)+.2,BLK-.05,.08,(33,34),2.0)
