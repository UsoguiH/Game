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
# ================= SCORE   the house of «ورقة القواعد» again: D minor, a clock, long low fifths and bells far apart; each hour the low note comes a step nearer. F major at dawn, and a dead stop on the broken phone
import json as _j
_L=_j.load(open('audio/tl_ref.json'));S=lambda i:_L['L'][i][0];E=lambda i:_L['L'][i][1];A=lambda i,k:_L["W"][i][k][0]
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
trm=lambda a,z,g=.07,ms=(38,39),f=.6:st('ctrem',list(ms),a,z,g,f)
hi_=lambda a,z,g=.04,ms=(74,75),f=.8:st('vtrem',list(ms),a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
hour=lambda t,ms=(38,45,53,57),g=.12:(stab(t,ms,g),bell((t+.02,ms[-1]+24),(t+.55,ms[-1]+20)))
C=_j.load(open('src/cue.json'));AT=C['AT'];BAN,TCH,TW,SLM,FS0,FS1,MSTOP,BLACK,END_,HNDT,KK,NET,MSG=[C[k] for k in 'BAN TCH TW SLM FS0 FS1 MSTOP BLACK END_ HNDT KK NET MSG'.split()]
big=lambda t,g=.3,s=0:(stab(t,(36+s,42+s,48+s,54+s),g),stab(t+.015,(24+s,31+s,37+s),g*.8))
def runD(a,z,d=.235,g=.34,ms=(38,38,41,38,43,41,39,37)):# the drum that runs
    for i,t in enumerate(np.arange(a,z,d)):
        u=(t-a)/(z-a);M.add(perc('BDrumNewhit_v2_rr1*'),R(t),g*(1 if i%4==0 else .62)*(.75+.35*u),0,.15)
        if i%2:M.add(perc('Tamb1-Hit*'),R(t),g*.20,.3,.2)
        play(M,'bass',ms[(i//2)%8],R(t),.22,None,.36*(.8+.3*u),.1);play(M,'harp',ms[(i//2)%8]+(24 if i%2 else 12),R(t),.2,None,.20,.2,.002)
# the hook: a bell with the first word, a drone out of nothing, a held breath when the dust comes over the roofs
lowm(.0,AT['b1']-.05,.11,.12);bell((.05,86),(.55,81),(1.10,82),(1.75,77),(2.36,74));hi_(.9,AT['b1']-.05,.055,(80,81),.6);trm(1.1,AT['b1']-.05,.08,(38,39),.4);stab(AT['a1']-.02,(38,44,50,56),.20)
for i,m in enumerate((38,39,41)):q=C['R'][i];stab(q-.02,(m,m+7,m+12,m+15),.16+.02*i);bell((q+.03,m+43),(q+.16,m+48));st('csus',[m,m+7],q,C['R'][i+1]-.03,.09,.1)
# they go, and the two of them are left
snk(S(2)-.1,S(3)-.05,lead=.45,comp=.65,counter=.4,perco=.4);lull(S(3)-.05,E(3)+.05,.8,pad=.7,flute=.5)
# eleven
hour(AT['e1']+.02,(38,45,53,57),.13);trm(S(4)+.6,AT['g1'],.075,(38,39),1.);hi_(AT['e2'],AT['g1']-.02,.06,(77,78),1.);lowm(S(5)-.1,AT['g1'],.10,.3);stab(AT['f1']-.03,(38,44,50,56),.16)
big(BAN,.46);hi_(BAN+.05,S(7)-.05,.05,(83,84),.05)
# her mother's message: the note under it climbs with every rule, as it did on the paper
lowm(S(7)-.1,S(8)-.1,.075,.4);hi_(A(7,4),MSG-.1,.04,(76,77),.6);bell((MSG+.02,81),(MSG+.14,86));cold(S(8)-.1,S(9)-.15,.8);low(S(8)-.1,S(9)-.1,.07,.4)
for i,m,z in((9,38,S(10)-.1),(10,39,S(11)-.1),(11,41,S(12)-.15)):stab(S(i)-.05,(m,m+7,m+12,m+15),.14);st('csus',[m,m+7],S(i),z,.085,.4);bell((S(i)+.02,m+43));trm(S(i)+1.5,z,.045+.01*(i-9),(m,m+1),.8)
hi_(S(12)-.1,E(13)+.1,.055,(79,80),.4);wah(E(13)-.15,(57,56),.22,.13)
# twelve: the knocks have it to themselves
hour(AT['n1']+.02,(38,45,53,57),.15);trm(S(15)-.1,E(15)+.2,.055,(38,39),.8);[stab(k-.01,(38+i,44+i,50+i),.13+.04*i) for i,k in enumerate(KK)]
hi_(S(16)-.05,S(18)-.1,.06,(81,82),.8);lowm(S(16)-.1,S(18)-.1,.07,.4);bell((A(17,0)-.02,88),(A(17,1)-.02,87),(A(17,3)-.02,83))
trm(S(18)-.1,S(19)-.06,.10,(39,40),.4);hi_(S(18),S(19)-.06,.065,(76,77),.9);stab(S(19)-.05,(38,44,50,56),.24);cold(S(20)-.1,E(20)+.2,1.,2);lowm(S(20)-.1,S(21)-.1,.09,.4)
hi_(E(21)+.2,HNDT-.03,.05,(83,84),1.1);big(HNDT,.34);trm(HNDT+.1,S(23)-.05,.07,(38,39),.2);lowm(S(23)-.05,AT['u1']-.1,.10,.1);big(S(23)-.04,.30,-1)
# half past twelve: the roof
hour(AT['u1']+.02,(39,46,54,58),.17);trm(S(25)-.1,S(26)-.05,.06,(39,40),.5);hi_(A(25,2),S(26)-.05,.05,(75,76),.6);stab(S(26)-.05,(39,45,51,57),.20)
lowm(S(27)-.1,S(28)-.1,.085,.3);trm(S(27),A(28,2)-.05,.06,(40,41),1.);sad(S(28)-.05,E(28)+.1,.7);stab(A(28,2)-.03,(38,44,50,56),.24);hi_(A(28,2),S(29),.055,(78,79),.2);hp((S(29)+.05,57),(S(29)+.3,53),(S(29)+.55,50))
trm(S(30)-.1,S(31)-.05,.07,(40,41),.8);hi_(A(30,3),S(31)-.05,.05,(77,78),.8);stab(S(31)-.05,(39,45,51,57),.20);lowm(S(32)-.1,S(33)-.1,.08,.4);[stab(q-.02,(40+i,46+i,52+i),.12+.04*i) for i,q in enumerate((*C['RP3'],C['X4']))];hi_(S(32),E(33)+.2,.07,(80,81),1.8);trm(S(33)-.1,E(33)+.3,.06,(41,42),.3)
# one: the hand
hour(AT['y1']+.02,(41,48,56,60),.22);cold(S(35)-.1,S(36)-.1,.9);lowm(S(35)-.1,S(37)-.3,.09,.5);hi_(S(36)-.1,S(37)-.25,.065,(79,80),.8);trm(S(36),S(37)-.25,.06,(35,36),.6)
big(AT['y5']+.03,.46,-1);trm(S(37)+.1,S(38)-.05,.08,(35,36),.2);cold(S(38)-.05,E(38)+.3,1.1,0);bell((S(38),88),(A(38,2),87));hi_(S(38),E(38)+.3,.05,(85,86),.3)
hi_(S(39)+.1,TCH-.22,.09,(77,78),1.5);trm(S(39)+.1,TCH-.22,.09,(35,36),1.6);big(TCH,.62);big(TCH+.05,.42,1);hi_(TCH,TCH+.7,.12,(85,86),.05)
lowm(S(40)-.1,S(41)-.1,.06,.3);hi_(S(41),TW-.03,.055,(79,80),.6);big(TW,.34);trm(TW+.1,S(42)-.05,.09,(38,39),.3);hi_(TW+.2,S(42)-.05,.07,(82,83),.7)
stab(S(42)-.04,(38,44,50,56),.18);lowm(S(43)-.1,S(44)-.25,.08,.2);big(AT['zc']+.0,.52);trm(AT['zc']+.1,S(45)-.1,.09,(35,36),.2);hi_(AT['zc'],S(45)-.1,.075,(83,84),.1)
stab(A(45,0)-.02,(41,48,53),.13);stab(A(45,3)-.02,(35,41,47,53),.22);trm(S(45),S(46)-.05,.075,(39,40),.4)
runD(S(46)-.05,SLM-.06,.205,.36);trm(S(46),SLM-.06,.09,(50,51),.5);hi_(A(46,1),SLM-.06,.06,(80,81),.8)
# the steps have the house. then they stop
trm(S(48)-.1,FS1-.05,.05,(38,39),1.2);hi_(A(48,3),FS1-.04,.05,(74,75),2.)
# dawn
arp(M,[53,57,60,65,69,72,77,81,84],AT['aa']+.02,.05,g=.26);st('csus',[41,53,60],AT['aa'],S(51),.10,.5);lull(S(49)-.1,S(51)-.1,1.15,pad=1.3,flute=1.,slow=1.25);bell((A(50,1),84),(A(50,1)+.2,89));low(S(51)-.05,AT['ae']-.05,.06,.3);hp((S(51),65),(A(51,2),62),(A(51,3),57))
hap(AT['ae']-.05,S(53)-.15,lead=.85,comp=1.,counter=.8,perco=.9);arp(M,[53,57,60,65,69,72,77,81],A(52,1)-.05,.05,g=.22);lull(S(53)-.15,AT['ah']-.1,1.35,pad=1.6,flute=1.1,slow=1.1)
# morning. happy, and it goes on being happy after it should have stopped
hap(AT['ah']-.05,S(55)-.05,lead=.7,comp=.95,counter=.75,perco=.85);eid(S(55)-.05,MSTOP+.05,.85,lead=.8)
# nothing plays from here to the end
