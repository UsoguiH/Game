# ================= CUES
def dust(a,z,g=.12):# sand against a pane: wind with grains in it
    wind(a,z,g);x=T(z-a);y=flt(rng.standard_normal(len(x)),2600,9000)*(.35+.65*np.sin(TA*.37*x+a)**2)*np.minimum(1,x/.3)*np.minimum(1,(x[-1]-x)/.3);f(nz(y),a,g*.22,0,.2)
def pane(t,g=.5,s=0):# small knuckles on glass
    kn(t,g,3+s,.35,.10);clink(t+.006,g*.12,-7+s,.1);f(grain(.05,1200,5200,.010),t,g*.22,.1,.15)
def frame(t,g=.2):[f(fx('p:Ratchet1-Fast*',1+i,None,4200,z=.12,fade=.05),t+i*.07,g*(.6-.12*i),.2,.2) for i in range(3)]
stp=lambda t,g=.12,i=0,p=0:(step(t,g,3,p,i),thud(t,g*.55,4))# a small bare foot
def bub(a,z,g=.03):# the message running in her hand
    for i,t in enumerate(np.arange(a,z,.5)):pass
# 0  the hook
dust(-.1,AT['c1'],.15);msgp(.03,.10);vib(.05,.18,.05);f(whoosh(.7,-2,4200),AT['a1']-.32,.40,.3,.3);f(whoosh(.9,-6,2200),AT['a1']-.05,.34,-.3,.3);f(whoosh(.35,2,5200),AT['a2']-.12,.26,.2,.2);cloth(AT['a3'],.10)
for i in range(3):q=C['R'][i];f(whoosh(.28,1,5200),q-.18,.26,.2*(-1)**i,.2);paper(q-.05,.14,.1,3);stamp(q+.02,.34+.03*i);pop(q+.06,.15,i*2)
# 6  they go
f(fx('Effects/paperdoor_openclose.ogg',-3,None,4200,z=.5,fade=.12),AT['c1']-.05,.24,.1,.2);cdoorT=C['VD']
bolt(A(2,2)-.10,.30);thud(A(2,2)-.08,.30,-3);engine(AT['c2']-.1,AT['d1']+.5,.26,.1,.5,.25);dust(AT['c1'],AT['e1'],.10);cloth(S(3)+.1,.10);laugh(A(3,1)-.02,.03,9,.4)
# 10  eleven
clkin(4,AT['e2']-.1,.26,.15);dust(AT['e1'],AT['g1'],.17);f(whoosh(1.4,-5,2400),S(5)-.35,.46,0,.4);f(whoosh(.9,-2,3800),A(5,1)-.1,.34,.3,.3);clk_(AT['e2'],AT['f1'],.5,.06)
powerdn(C['PWO']-.02,.46);lampoff(C['PWO'],.18);gasp(C['PWO']+.18,.09,6)
# the first bang
rev(BAN-.02,.22,.22);shock(BAN,.52,-4,.4);glassH(BAN,1.25,.1);pane(BAN+.01,.7,-3);frame(BAN+.05,.22);[clink(BAN+.12+i*.06,.05,i*2,.2) for i in range(4)];gasp(BAN+.36,.20,6)
dust(BAN+.3,AT['n1'],.10);matchS(A(7,1)-.1,.18);[zap(NET-.42+i*.17,.05) for i in range(2)];tick(NET,.14,-4);ding(MSG,.20);vib(MSG+.05,.38,.12)
click(AT['h3']+.05,.16,4);msgp(S(8)-.14,.10);flameS(S(7),S(12),.02)
for i in(9,10,11):f(whoosh(.32,1,4800),S(i)-.24,.18,.2,.2);paper(S(i)-.08,.16,.1,3);thud(S(i)+.05,.22,-2);pop(S(i)+.06,.15,2*i-18)
pane(A(9,4)-.02,.16,2);pane(A(9,4)+.18,.14,2);f(whoosh(.5,-3,3000),A(10,5)-.15,.18,0,.4);creak(A(10,6),.07,.3,-2);ice(A(11,6)-.1,A(11,8)+.4,.03);msgp(E(11)+.1,.08)
cloth(S(12)+.02,.12);snor(S(13)+.1,.06,6);tt(S(13),AT['n1']-.05,.5,.07)
# twelve
clkin(14,S(15)-.15,.34,.18);dust(AT['n1'],E(20),.12)
for i,k in enumerate(KK):pane(k,.50+.12*i,i);frame(k+.05,.10+.04*i)
gasp(E(15)+.12,.11,6);hush(S(16)-.1,S(18),.05);f(whoosh(.8,-2,3200),A(17,0)-.3,.16,-.3,.4);pane(E(17)+.10,.16,3);pane(E(17)+.24,.14,3)
hb(S(16),S(19)-.1,.22,.36,84,104);cloth(S(18)-.05,.12);creak(C['HAN'],.14,.2,5);click(C['HAN']+.03,.18,-3);f(fx('p:Ratchet1-Slow*',2,None,4200,z=.4,fade=.1),A(18,2)-.05,.16,.2,.2)
thud(S(19)-.05,.40,-6);cloth(S(19),.14);gasp(S(19)+.12,.12,6);f(whoosh(1.4,-5,2600),S(20)-.1,.32,0,.4);dust(S(20)-.1,E(20)+.2,.16);hush(E(20),AT['u1'],.045)
[thud(t,.30,-9) for t in np.arange(E(21)+.12,HNDT-.2,.72)]
squeak(HNDT-.16,.05);smack(HNDT-.02,.22);thud(HNDT,.55,-5);f(grain(.25,1500,6000,.08),HNDT,.12,0,.2);sub(HNDT,.45,.7);scr(A(22,4),A(22,4)+.5,.05);dust(HNDT+.2,AT['u1'],.09);thud(S(23)-.04,.36,-8)
# half past twelve
clkin(24,S(25)-.1,.36,.19);dust(AT['u1'],AT['y1'],.10);f(whoosh(.6,-4,2600),S(25)-.2,.20,0,.4);creak(A(25,2),.08,.3,-3);cloth(S(25),.08)
hb(S(27),S(30)-.1,.22,.32,84,96);step(C['FOOT'],.26,-3);thud(C['FOOT'],.26,-1);creak(C['FOOT']+.06,.22,.1,-2);thud(A(28,2)-.05,.42,-7);gasp(E(28)+.06,.10,6);step(S(29)+.25,.16,-4);creak(S(29)+.22,.12,-.1,1)
thud(S(31)-.06,.46,-8);[f(whoosh(.5,-4,2400),q-.2,.18,0,.4) for q in(*C['RP3'],C['X4'])];hb(S(31),E(33)+.2,.26,.40,92,112);creak(E(33)-.1,.09,.2,-4)
# one
clkin(34,S(35)-.12,.40,.21);dust(AT['y1'],S(48),.075);walk(S(35)-.1,A(35,2)-.05,.36,.12);flameS(S(35),TCH-.3,.022);breath(A(35,2)+.1,.05,.2,.8);cloth(S(36)-.1,.12);hb(S(36),S(37)-.3,.22,.34,80,96)
rev(AT['y5']+.03,.4,.22);sub(AT['y5']+.03,.50,.6);thud(AT['y5']+.03,.6,-7);ice(AT['y5'],S(39)-.1,.075);f(whoosh(1.4,3,8000),AT['y5']+.2,.20,.1,.4);gasp(E(37)+.10,.18,6);f(whoosh(1.2,2,7000),S(38)+.2,.16,-.1,.4)
hb(E(38)+.05,TCH-.3,.24,.46,84,112);hush(E(38),TCH-.2,.05);stp(A(39,1),.07,0,-.4);stp(A(39,1)+.36,.09,1,-.3);creak(A(39,2)-.05,.08,-.3,3)
rev(TCH-.01,.7,.45);shock(TCH,.80,1,.42);cloth(TCH,.30,-3);thud(TCH+.01,.9,-6);gasp(TCH+1.0,.20,6)
sob(E(40)-.06,.05,8);hb(S(41),S(42)-.1,.30,.46,104,120);sub(TW,.5,.7);thud(TW,.6,-7);cloth(S(42)-.05,.28);f(whoosh(.5,0,5000),S(42)-.12,.30,.4,.2);thud(S(43)-.05,.26,-6);breath(S(43)+.1,.05,-.2,.7)
rev(AT['zc'],.5,.40);shock(AT['zc'],.62,-2,.45);thud(AT['zc']+.01,.8,-8);breath(A(44,1)+.1,.09,.2,.9);ice(S(45)+1.1,E(45)+.4,.05);hb(S(45)-.1,S(46)-.1,.32,.44,112,124);pop(A(45,2)-.02,.10,3);thud(A(45,5)-.03,.36,-7)
# the run, the door
cloth(S(46)-.02,.22);runS(A(46,2)-.10,SLM-.10,.185,.26,-.1);runS(A(46,2)-.02,SLM-.12,.150,.16,.2,3);f(whoosh(.8,0,5000),A(46,3)-.3,.30,.3,.3)
stamp(SLM,.55);thud(SLM,.62,-4);f(fx('Effects/paperdoor_openclose.ogg',-5,None,3600,z=.3,fade=.1),SLM-.12,.34,0,.3);key(SLM+.16,.34);cloth(E(47)+.05,.20,-4)
hush(S(48)-.2,AT['aa'],.05);breath(E(47)+.30,.05,-.2,.6);creak(A(48,1)-.1,.10,.3,-3)
for i,t in enumerate(C['STEPS']):stp(t,.20+.34*min(1,i/9),i,.55-.05*i)
creak(FS1+.02,.16,0,2);thud(FS1,.40,-6);gasp(FS1+.16,.06,6)
# dawn
chirp(AT['aa']+.15,.09,.5);chirp(AT['aa']+.9,.07,-.4);chirp(S(50)-.1,.07,.3);chirp(S(51)+.5,.05,-.3);f(whoosh(1.6,3,7000),AT['aa']-.05,.24,0,.4);powerup(A(50,1)-.05,.32);cloth(S(51)-.05,.14);shim(A(51,2),.05,2)
bolt(S(52)-.05,.26);f(fx('Effects/paperdoor_openclose.ogg',-3,None,4200,z=.6,fade=.2),A(52,1)-.25,.34,.1,.2);[step(A(52,3)+i*.26,.13,-2+2*(i%2),.2*(-1)**i,i) for i in range(4)];runS(S(53)-.75,S(53)-.10,.17,.18,0,2)
cloth(S(53)+.08,.30);thud(S(53)+.1,.18,2);cloth(A(53,1)+.05,.26,3);laugh(A(53,1)+.1,.07,7,.8);smack(E(53)+.35,.16)
[chirp(t,.045,p) for t,p in((S(54)+.1,.5),(S(54)+2.1,-.5),(S(55)+1.3,.4))];click(A(54,1)+.1,.18,4);msgp(A(54,2)-.05,.10);f(whoosh(.35,2,5200),A(54,3)-.12,.22,0,.2);shim(E(54)-.1,.07,3)
[(pop(q,.17,3+2*i),click(q,.12,5)) for i,q in enumerate(C['OKR'])]
# her mother
cloth(S(56)+.1,.08);thud(A(57,1)-.02,.16,-6);f(fx('p:Ratchet1-Slow*',7,900,6000,z=.25,fade=.05),A(58,3)-.12,.14,.1,.15);cloth(A(58,3),.14)
click(MSTOP,.5,-4);thud(MSTOP,.55,-6);[clink(MSTOP+.02+i*.05,.07-.012*i,3+i*3,.2*(-1)**i) for i in range(4)]
hush(MSTOP+.05,BLACK,.035);tt(MSTOP+.35,BLACK-.05,.5,.085);gasp(E(59)+.12,.07,6);hb(S(61)-.1,BLACK-.1,.16,.30,72,84)
# her father's own recording again, and again, further off
def again(t,g,n=2.55,lo=2600):
    a,z=[int(q*SR) for q in _L['L'][31][:2]];x=v0[a:a+int(n*SR)].copy();x=flt(x,240,lo);x*=np.minimum(1,np.arange(len(x))[::-1]/(.12*SR));f(nz(x),t,g,.15,.9)
v0=sf.read('audio/voice.wav')[0];v0=v0 if v0.ndim==1 else v0.mean(1)
again(C['RP3'][0]+.55,.07,.62,1500);again(C['X4']-.05,.20,1.30,2400)
def lines(v):# her father through the roof (both times the very same), and the girl through the pane
    v=v.copy();n=int(1.3*SR);tt_=np.arange(n)/SR;rg=np.random.default_rng(7);ir0=rg.standard_normal(n)
    def rm(i,lo,hi,dry,wet,k,gain,tail,pre):
        a,b=[int(q*SR) for q in _L['L'][i][:2]];b=min(len(v),b+int(.05*SR));x=v[a:b].copy();y=np.zeros(min(len(v)-a,len(x)+int(tail*SR)));y[:len(x)]=x;y=flt(y,lo,hi)
        ir=np.concatenate([np.zeros(int(pre*SR)),ir0*np.exp(-tt_/k)]);ir=flt(ir,lo,hi*.8);ir/=np.sqrt((ir**2).sum());o=dry*y+wet*fftconvolve(y,ir)[:len(y)]
        o*=np.minimum(1,np.arange(len(o))[::-1]/(.2*SR));o*=np.sqrt((x**2).mean())/np.sqrt((o[:len(x)]**2).mean()+1e-9)*gain;v[a:b]=0;v[a:a+len(o)]+=o
    for i in(26,31):rm(i,220,4200,.86,.40,.30,.98,.28,.05)
    rm(17,200,6500,.92,.28,.16,.96,.25,.012)
    return v
PUSH=[(BAN,.55,1.6),(TCH,.32,1.3),(AT['zc'],.16,1.4)]
