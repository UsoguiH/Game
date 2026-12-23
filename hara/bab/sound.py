# «الباب»: V1 sound. A creeping theme in A minor at 88, three low knocks that grow every night, a lullaby for the mother and the two girls
import studio,os
studio.E8=60/88/2
studio.MEL=[69,0,72,76, 0,77,76,0, 74,0,72,71, 0,68,71,0, 69,0,76,81, 0,80,77,0, 76,0,74,72, 0,71,69,0]
studio.BASS=[(45,40),(40,44),(41,45),(40,45)];studio.CH=[(60,64,69),(59,64,68),(60,65,69),(59,64,68)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','150.0'))
R,D=warp(END);M=Bus(D);F=Bus(D);G=lambda t:Real(round(R(t)/E8)*E8)
sneaky,held,arp=[onstory(q,R) for q in(sneaky,held,arp)]
def sn(a,z,**k):sneaky(M,G(a),z,**k)
def st(ks,ms,a,z,g=.1,f=.3,v=.4):held(M,ks,ms,a,z,v,g,fade=f)
def stab(t,ms=(45,51,57,60),g=1):
    t=R(t)
    for m in ms:play(M,'tbn',m,t,.9,None,.34*g,.4,0)
    play(M,'tuba',ms[0],t,.9,None,.45*g,.3,0);M.add(perc('Timpani/Timpani1_Hit*'),t,.5*g,0,.4);M.add(perc('BDrumNewhit_v5_rr1*'),t,.6*g,0,.3)
hb=flt(perc('BDrumNewhit_v3_rr1*'),None,110);hb/=np.abs(hb).max()
def heart(a,z,d=.7,g=.45,d2=None):
    x=a
    while x<z:
        M.add(hb,R(x),g,0,.1);M.add(hb,R(x+.2),g*.62,0,.1);x+=d+((d2 or d)-d)*(x-a)/(z-a)
# the mother's tune
MOT=[72,0,76,79, 0,77,76,0, 74,0,77,81, 0,79,77,0, 76,0,79,84, 0,83,79,0, 77,0,76,74, 72,0,0,0]
MCH=[(48,55,64),(48,55,64),(41,53,60),(41,57,60),(45,52,60),(43,55,59),(43,53,59),(48,55,64)]
def mum(a,z,g=1.,pad=0,flute=0,k=0,slow=1):
    t=G(a)
    while t<R(z):
        m=MOT[k%32]
        if m:
            play(M,'glock',m+12,t,.55,None,.20*g,.6,.002);play(M,'harp',m,t,.5,None,.26*g,.5,.002)
            if flute:play(M,'flute',m,t,.5,None,.17*g*flute)
        if k%4==0:
            ch=MCH[(k//4)%8];[play(M,'harp',q,t+i*.06,.45,None,.18*g) for i,q in enumerate(ch)];play(M,'bass',ch[0],t,.6,None,.42*g)
        t+=E8*slow;k+=1
    if pad:st('vsus',[60,64,67],a,z,.08*pad,.4);st('csus',[48,55],a,z,.11*pad,.4)
def run(a,z,g=1):# a chase: sixteenths low in the strings
    t=G(a);k=0
    while t<R(z):
        play(M,'cpz',[45,52,45,48,45,51,52,48][k%8],t,.7,None,.36*g);
        if k%4==0:play(M,'bass',[33,33,29,32][(k//8)%4]+12,t,.8,None,.7*g);M.add(perc('BDrumNewhit_v2_rr1*')*.5,t,.34*g,0,.2)
        if k%2:M.add(perc('Claves1_Hit_v1_rr1*'),t,.04*g,.4,.3)
        t+=E8/2;k+=1
def low(t,g=.5):# the door's own sign: one low note under a knock
    play(M,'bass',33+12,R(t),.8,None,g);play(M,'tuba',33,R(t),.5,None,.16*g,.4,0)
def drops(t,ms,g=.16,d=.34):# single glockenspiel notes, like something small walking
    for i,m in enumerate(ms):play(M,'glock',m,R(t+i*d),.45,None,g,.8,.002);play(M,'harp',m-12,R(t+i*d),.4,None,g*.9,.6,.002)
# ---- the hook: the door, and what waits behind it
st('ctrem',[45,46],.0,3.3,.13,.05);st('vtrem',[81,82],1.0,3.3,.05,.3);[low(t,g) for t,g in((.0,.7),(.72,.6),(1.21,.9),(2.42,.6))];arp(M,[57,60,64,68,72,76,80],1.5,.05,g=.26)
st('csus',[45,46],3.45,5.2,.12,.1);drops(3.5,(81,80,77),.13,.3);stab(4.60,(45,51,57,60),.34);st('ctrem',[44,45],5.2,6.6,.16,.1);st('vatrem',[63,64],5.2,6.6,.07,.1);low(5.28,.7)
sn(6.75,9.2,lead=.55,comp=.7,counter=.5,perco=.8,bars=1);st('vtrem',[76,77],7.7,9.2,.05,.2);stab(8.27,(45,51,56,60),.20)
# ---- Saad: the light one, on plucked strings
sn(9.35,11.3,lead=.8,counter=.6,perco=1);st('vtrem',[75,76],10.2,11.3,.06,.2)
sn(11.4,15.6,lead=1.05,comp=1.2,counter=1,perco=1.7);arp(M,[57,60,64,69,72,76],13.36,.04,g=.24)
# ---- Noura
st('ctrem',[45,46],15.75,18.3,.13,.2);heart(16.5,18.2,.62,.34);drops(17.7,(77,76),.10,.4)
arp(M,[60,64,67,72,76,79,84],18.95,.05,g=.34);mum(19.05,20.0,g=.8,pad=.6);st('vtrem',[80,81],20.1,21.9,.06,.4);drops(20.2,(84,83,80,79),.11,.36);st('ctrem',[44,45],21.9,23.4,.14,.05);stab(22.05,(44,50,56,59),.30)
# ---- the old man's one sign
st('csus',[45,52],23.6,28.3,.10,.4);[play(M,'bass',m,R(t),.7,None,.55) for t,m in((23.7,45),(24.6,40),(25.4,45),(26.2,41))];st('vatrem',[59,60],25.4,27.1,.05,.3);stab(27.18,(45,51,57,60),.22);drops(27.6,(81,80),.12,.36)
# ---- Rima, and the first night
sn(28.5,31.0,lead=1,comp=1,counter=.9,perco=1.2);[low(t,.6) for t in(31.04,31.32,31.6)];st('ctrem',[45,46],31.1,32.4,.10,.2)
drops(32.55,(81,),.2);st('csus',[45,52],32.5,35.8,.10,.4);st('ctrem',[45,46],35.9,38.0,.12,.05);[low(t,.8) for t in(35.97,36.57,37.21)];heart(38.1,41.3,.95,.32,.7);st('vtrem',[76,77],38.4,41.6,.05,.4);st('ctrem',[44,45],39.7,42.4,.11,.4)
heart(41.6,44.9,.7,.36,.5);st('vatrem',[63,64],42.4,45.0,.07,.3);stab(44.07,(44,50,56,59),.22);st('csus',[45,46],45.1,46.6,.12,.2)
# ---- the second
drops(48.15,(81,80),.17,.3);st('ctrem',[45,46],48.2,51.7,.17,.2);run(49.72,51.6,.75);[low(t,1) for t in(49.72,50.3,50.86,51.4)];st('vtrem',[79,80],49.8,51.7,.07,.1)
st('csus',[44,51],51.8,55.1,.13,.3);st('vtrem',[84,85],52.9,55.1,.045,.4);heart(52.0,55.0,.8,.34,.6);run(55.2,56.35,.85);mum(56.45,57.8,g=.6,pad=.6)
arp(M,[60,64,67,72,76],57.85,.05,g=.3);mum(57.95,61.0,g=1.05,pad=.8,flute=.5)
# ---- the third: it does not knock
drops(61.1,(81,80,77),.17,.3);st('csus',[33,45],61.2,64.9,.10,.6);st('vsus',[76],63.4,65.0,.022,.6);heart(63.4,65.3,.95,.30)
st('ctrem',[45,46],65.1,67.2,.11,.4);st('vtrem',[75,76],66.2,67.25,.06,.05);stab(67.28,(45,51,57,60),.26);st('csus',[45,52],67.4,72.3,.09,.4)
[play(M,'flute',m,R(t),.45,.9,.22) for t,m in((68.9,69),(69.8,72),(70.9,76),(71.8,75))];st('vatrem',[63,64],70.2,73.9,.06,.4);heart(72.4,74.0,.75,.36)
[play(M,'flute',m,R(t),.45,.9,.24) for t,m in((74.1,72),(74.9,76),(75.8,71))];st('csus',[41,48],74.0,76.5,.09,.4);stab(77.25,(45,51,57,60),.22);st('ctrem',[45,46],77.4,81.0,.10,.6);heart(78.2,80.8,.6,.34,.42);drops(80.2,(76,72),.10,.4)
# ---- the fourth: words through the wood
drops(80.95,(81,80,77,75),.18,.26);st('csus',[33,45],81.0,82.5,.14,.2);[low(t,1.3) for t in(82.56,83.17,83.80)];st('ctrem',[44,45],83.8,86.0,.12,.4)
heart(85.2,88.3,.9,.30);[play(M,'bass',m,R(t),.7,None,.5) for t,m in((85.9,45),(87.3,40),(88.5,41))];drops(87.4,(76,79),.11,.3);st('vsus',[64,69],88.4,90.1,.05,.3);drops(89.3,(84,88),.15,.2);stab(90.35,(45,51,57,60),.26);st('vatrem',[63,64],90.4,91.4,.07,.2)
heart(91.5,93.8,.9,.32);st('csus',[45,46],91.5,94.0,.11,.4);st('csus',[41,48],94.1,97.0,.11,.5);[play(M,'flute',m,R(t),.45,.9,.2) for t,m in((94.9,72),(95.8,71),(96.6,69))];st('vtrem',[80,81],96.4,98.7,.06,.5);drops(97.2,(81,77,76,72),.13,.3)
# ---- the light, the glass eye, the shadow
arp(M,[57,64,69,72],99.36,.05,g=.22);st('csus',[45,52],99.5,102.2,.10,.4);heart(100.2,104.3,.85,.32,.6);st('vtrem',[75,76],101.2,102.15,.05,.05);st('vatrem',[59,60],102.4,105.0,.05,.6)
drops(103.4,(81,80),.09,.4);stab(104.95,(45,51,57,60),.28);st('ctrem',[45,46],105.0,107.9,.10,.7);heart(106.4,108.0,.6,.36,.5)
# 108.0 to 112.9: nothing at all. Her four words stand alone
play(M,'harp',57,R(111.55),.5,None,.26,.6);play(M,'glock',81,R(111.55),.4,None,.08,.8)
stab(113.26,(45,52,57,60),.18);st('csus',[45,52],113.4,119.0,.10,.6);[play(M,'flute',m,R(t),.45,1.0,.24) for t,m in((114.2,76),(115.3,72),(116.4,74),(117.5,71),(118.4,69))];st('vsus',[60,64],115.4,119.2,.05,.6);drops(116.0,(76,72,71,69),.07,.8)
# ---- the door opens: warm, at last
st('vtrem',[72,76],119.3,120.8,.05,.5);arp(M,[48,55,60,64,67,72,76,79,84],119.75,.07,g=.34);st('csus',[48,55],119.8,121.8,.12,.6);st('vsus',[64,67],120.0,121.8,.07,.6)
mum(121.8,133.4,g=1.15,pad=1.15,flute=.9);st('vsus',[72,76],126.2,131.0,.05,.8)
mum(133.5,139.0,g=1.2,pad=1.3,flute=1.1,k=16,slow=1.12);arp(M,[60,64,67,72,76,79,84,88],136.7,.09,g=.26);play(M,'glock',96,R(138.3),.4,None,.10,.9)
# ---- the last turn: the same tune, slower, and it stops on her two words
st('csus',[45,52],139.4,143.0,.07,.8);[(play(M,'glock',m+12,R(t),.5,None,.15,.8,.002),play(M,'harp',m,R(t),.45,None,.2,.6,.002)) for t,m in((139.6,72),(140.6,76),(141.5,79),(142.6,77),(144.2,76))];st('vsus',[76],143.0,145.6,.03,.8);heart(144.3,147.6,1.0,.30,.8)
st('ctrem',[45,46],146.5,148.16,.15,.03);st('vtrem',[80,81],146.8,148.16,.07,.03);stab(148.20,(33,45,51,56),.42)
# ================= EFFECTS: recordings, all CC0
f=lambda x,t,*a:F.add(x,R(t),*a);W=.33
def whip(t,p=0,g=.34):f(whoosh(.34,1,5200),t-.14,g,p,.15)
thud=lambda t,g=.6,s=-4:f(fx('Effects/Footsteps/largethud.ogg',s),t,g,0,.3)
step=lambda t,g=.26,s=-5,p=0,i=0,rv=.2:f(fx(f'Effects/Footsteps/heelsclack{1+i%5}.ogg',s,None,2400),t,g,p,rv)
def walk(a,z,d,g=.24,s=-5,p=0,rv=.2):[step(x,g,s,p,i,rv) for i,x in enumerate(np.arange(a,z,d))]
pop=lambda t,g=.2,s=0,p=0:f(fx('Effects/pop.ogg',s),t,g,p,.2)
shim=lambda t,g=.12,n=3:f(fx(f'p:BellTree_Stroke{n}*'),t,g,.2,.5)
click=lambda t,g=.4,s=0,p=0:f(fx('k:switch_002.wav',s),t,g,p,.12)
tick=lambda t,g=.2,s=0,p=0:f(fx('k:tick_00%d.wav'%(1+int(t*50)%2),s,None,5200),t,g,p,.15)
paper=lambda t,g=.3,s=0:f(fx('Effects/card_drag.ogg',s,None,6500,z=.4),t,g,.1,.2)
creak=lambda t,g=.2,s=-9:f(fx('p:Guiro-Slow*',s,None,3000,z=1.1,fade=.2),t,g,0,.3)
door=lambda t,g=.4,s=-8:f(fx('Effects/paperdoor_openclose.ogg',s,None,3500,z=.7,fade=.2),t,g,0,.25)
def shutter(t,g=.6):click(t,g*.8,4);click(t+.055,g*.6,-3);f(fx('p:Ratchet1-Fast*',5,None,7000,z=.13),t+.02,g*.3,0,.2);f(whoosh(.5,7,8000),t,g*.35,0,.4);f(fx('k:glass_001.wav',12,2500),t+.02,g*.14,0,.5)
def motor(t,g=.26,d=.9):f(fx('Machines/diagnoser_printing.ogg',2,200,4800,z=d+.1,fade=.15),t+.1,g,0,.15);click(t+.1+d,g*1.1,-6);paper(t+.1+d,g*.7,3)
def smash(t,g=.6):
    thud(t,g*.6,2)
    for i,(d,s) in enumerate(((0,2),(.03,7),(.06,-1),(.10,11),(.16,5),(.22,14),(.31,9),(.42,12))):f(fx(f'k:glass_00{1+i%6}.wav',s),t+d,g*(.55-.05*i),(-1)**i*.4,.3)
def wind(a,z,g=.3):
    for i,x in enumerate(np.arange(a,z,.45)):
        q=.6+.4*np.sin(i*1.7);f(whoosh(1.2,-6+3*np.sin(i*1.1),2600),x,g*q,.6*np.sin(i*.9),.3)
def ink(t,g=.12):shim(t,g*.7,2);f(whoosh(.9,3,5000),t-.1,g,0,.4)
# a knock: knuckles, the plank, the room behind it, and the iron of the bolt
def kn(t,g=1.,s=0,rv=.35,rat=0,lo=None):
    f(fx('p:LogDrumLo_MedM_v3_rr%d*'%(1+int(t*37)%2) if 0 else 'p:LogDrumLo_MedM_v2_rr%d*'%(1+int(t*37)%2),-5+s,None,3000,z=.3,fade=.2),t,.6*g,0,rv);f(fx('p:BDrumNewhit_v3_rr1*',9+s,None,1500,z=.22,fade=.12),t,.62*g,0,rv);f(fx('Effects/Footsteps/largethud.ogg',6+s,None,3200,z=.3,fade=.15),t,.55*g,0,rv);f(fx('p:Claves1_Hit_v1_rr1*',-14+s,None,2600,z=.12,fade=.06),t+.004,.42*g,.05,rv*.8)
    if rat:f(fx('p:Ratchet1-Fast*',-3,600,5200,z=.16,fade=.08),t+.03,.12*rat,.2,.2);f(fx('k:switch_002.wav',-6),t+.05,.18*rat,.2,.2)
def cold(a,z,g=.14):
    for i,x in enumerate(np.arange(a,z,.5)):f(whoosh(1.4,-9+2*np.sin(i*1.3),1500),x,g*(.7+.3*np.sin(i*2.1)),.5*np.sin(i),.5)
gasp=lambda t,g=.15,s=4:f(fx('Effects/quick_exhale.ogg',s),t,g,0,.3)
def clock(a,z,g=.14):
    for i,x in enumerate(np.arange(a,z,.5)):f(fx('k:tick_00%d.wav'%(1+i%2),-7,None,3600),x,g,.35,.35)
def cloth(t,g=.24,s=-4):f(fx('Effects/card_drag.ogg',s,None,4200,z=.4),t,g,.1,.2);f(whoosh(.4,0,3600),t,g*.6,0,.2)
def bolt(t,g=.4):click(t,g,-5);f(fx('p:Ratchet1-Fast*',-6,None,4200,z=.22,fade=.08),t+.03,g*.5,.1,.3);click(t+.22,g*1.1,-8)
cricket=lambda a,z,g=.02:[f(fx('p:Sleighbells*Hit*',14,5200,None,z=.10,fade=.05),x+d,g,-.5,.4) for x in np.arange(a,z,.9) for d in(0,.11,.22)]
# hook
[kn(t,g,s,.6,r) for t,g,s,r in((.0,.62,0,0),(.30,.5,1,0),(.72,.6,0,0),(1.21,1.05,-2,.6),(1.52,.8,-1,.5),(2.42,.62,-2,.6),(2.78,.55,-1,.4),(3.12,.6,-2,.5))]
f(whoosh(1.6,-9,1700),.15,.22,-.2,.5);f(whoosh(.8,-2,3800),1.25,.42,0,.4);f(whoosh(.6,-6,2400),1.85,.36,.3,.4);clock(2.4,3.4,.22)
cold(3.45,4.4,.12);gasp(4.66,.13);[f(fx('p:Ratchet1-Fast*',2,None,4200,z=.12,fade=.05),t,.13,.2,.2) for t in(5.22,5.46,5.72,5.96)];click(5.30,.26,-7);click(5.72,.22,-7);step(5.4,.12,5)
[kn(t,g,0,.4,.3) for t,g in((6.9,.6),(7.25,.5),(8.05,.62))];shim(8.0,.06,2)
# Saad
whip(9.25,.4,.26);creak(9.78,.22,-6);door(9.8,.3);cold(10.3,11.2,.14);shim(10.95,.06,3)
for i,t in enumerate((11.75,12.2,12.62,13.0)):f(fx('Effects/card_drag.ogg',6+i%2*3,300,5200,z=.12,fade=.05),t,.13,.2,.1);pop(t+.12,.12,6+i*2,.2)
f(fx('k:glass_001.wav',3,None,4600),12.0,.07,-.2,.2);pop(13.36,.24,4);f(fx('Items/Toys/sitcom_laugh.ogg',4,300,4200,z=.8,fade=.4),13.98,.07,.2,.2);f(fx('k:glass_002.wav',-2,None,4600),14.9,.07,-.3,.3)
# Noura
whip(15.65,-.4,.26);[f(fx('k:glass_003.wav',-9,None,3000,z=.2,fade=.1),t,.30,.3,.4) or kn(t,.45,4,.4) for t in(16.45,16.72,16.98)];cloth(17.12,.22);gasp(17.6,.09,6)
cloth(18.95,.34,2);f(fx('p:Triangle6-HitM*'),19.3,.05,.2,.5);[f(fx('Effects/pop.ogg',12+i*2,1500,None),t,.05,.3,.4) for i,t in enumerate((19.45,19.6,19.85))]
f(fx('p:Guiro-Slow*',9,1500,6000,z=.5,fade=.2),20.62,.055,.2,.3);gasp(20.15,.10,6);f(whoosh(.9,-4,3000),21.95,.4,0,.5);f(whoosh(1.2,-8,2000),22.4,.24,0,.5)
# the shop
whip(23.36,.4,.26);[tick(x,.12,-6) for x in np.arange(23.6,28.3,.5)];thud(24.12,.18,4);thud(24.46,.22,3);f(whoosh(.35,1,4200),26.0,.22,.1,.2);creak(26.5,.08,-4);f(whoosh(.9,-9,1500),27.0,.24,0,.5)
# Rima; the first night
pop(28.84,.24,4);shim(28.9,.09,3);cricket(30.0,34.0,.018);[kn(t,.52,1,.5) for t in(31.04,31.32,31.6)]
pop(32.78,.14,2);cold(32.5,34.0,.09);clock(34.0,35.9,.26);f(fx('p:Triangle6-HitM*',-17),35.0,.07,.3,.6)
[kn(t,g,0,.5,r) for t,g,r in((35.97,.66,.3),(36.57,.74,.3),(37.21,.88,.5))];cloth(38.36,.14);clock(39.7,42.3,.10);cold(39.8,42.2,.08);gasp(43.75,.13)
cloth(45.42,.34);cloth(45.6,.22,-7);[f(fx('Effects/quick_exhale.ogg',1),t,.06,0,.1) for t in(47.2,47.75)]
# the second
pop(48.4,.15,1);pop(48.55,.13,3);wind(48.2,49.6,.24);[kn(t,g,-2,.5,.9) for t,g in((49.72,.8),(50.02,.42),(50.30,.5),(50.60,.4),(50.98,1.05),(51.2,.95),(51.45,1.15))]
cold(51.8,55.1,.20);step(52.3,.10,4);f(fx('p:Guiro-Slow*',-4,400,3400,z=.5,fade=.2),53.45,.09,-.2,.4);[f(fx('p:Claves1_Hit_v1_rr1*',5,1500,None,z=.05,fade=.03),53.9+i*.075,.04,-.1,.2) for i in range(12)]
walk(55.2,56.35,.18,.26,-1);gasp(55.6,.12,6);f(fx('Voice/Human/snore1.ogg',7,None,2600,z=1.3,fade=.4),56.6,.045,-.2,.2);[f(fx('Effects/quick_exhale.ogg',7),t,.07,.3,.1) for t in(56.6,57.0,57.45)]
whip(57.8,.4,.26);f(fx('k:glass_001.wav',-3,None,5000),58.1,.10,.3,.3);f(fx('k:glass_002.wav',0,None,5000),58.8,.08,-.3,.3);f(fx('Items/Toys/sitcom_laugh.ogg',5,300,4200,z=.7,fade=.35),58.35,.06,-.2,.2);[f(fx('Effects/pop.ogg',12+i*2,1500,None),t,.05,.3,.4) for i,t in enumerate((57.95,58.1,59.4))]
# the third
[pop(61.3+i*.12,.13,i*2) for i in range(3)];wind(61.1,62.6,.13);clock(62.7,65.0,.26);cloth(65.5,.30,1);wind(67.2,70.2,.09);f(fx('p:Ratchet1-Fast*',9,3000,None,z=.09),67.7,.06,.3,.4)
[f(fx('Effects/quick_exhale.ogg',6),t,.09,.1,.3) for t in(70.4,71.3,72.0)];gasp(72.6,.12);[f(fx('Effects/quick_exhale.ogg',7),t,.08,.1,.3) for t in(74.4,75.6,76.2)];[f(whoosh(.2,4,4200),t,.08,.2,.2) for t in(74.8,75.08,75.36,75.64,75.92)]
cloth(77.0,.42,0);thud(77.25,.26,1);[f(fx('p:Claves1_Hit_v1_rr1*',5,1500,None,z=.05,fade=.03),78.1+i*.08,.032,0,.2) for i in range(30)];cloth(78.3,.12)
# the fourth
[pop(81.15+i*.1,.14,i*2-3) for i in range(4)];wind(80.9,82.4,.14);[kn(t,g,-5,.8,r) for t,g,r in((82.56,.9,.5),(83.17,.95,.5),(83.92,1.4,1.3))];cold(83.9,84.9,.12)
pop(86.95,.18,5,-.3);pop(89.22,.18,7,.3);f(fx('p:Sleighbells*Hit*',4),89.3,.06,.3,.4);gasp(90.3,.14);step(91.6,.13,4);step(92.0,.13,3)
[f(fx('Effects/quick_exhale.ogg',6),t,.08,.3,.3) for t in(94.0,95.9)];shim(96.5,.12,1);f(whoosh(1.6,-2,4200),96.5,.20,-.3,.6);cold(96.4,98.7,.08)
click(99.34,.55,0);f(fx('k:glass_003.wav',4,None,6000),99.38,.08,0,.5);[f(fx('p:Ratchet1-Fast*',9,3000,None,z=.05),t,.05,0,.4) for t in(99.42,99.5)]
step(100.25,.16,3);cloth(100.35,.12);f(whoosh(.9,-6,2200),101.3,.30,0,.4);wind(102.3,106.2,.07);[f(fx('Effects/quick_exhale.ogg',6),t,.06,.1,.4) for t in(102.7,)];f(whoosh(1.0,-9,1500),104.2,.2,-.2,.5)
f(whoosh(1.8,-10,1200),107.0,.20,0,.6);clock(108.4,110.1,.12)
f(whoosh(1.0,-9,1500),111.5,.18,0,.6);clock(111.6,112.9,.12);gasp(113.9,.09);cricket(115.4,119.0,.016);wind(115.4,119.0,.10);[f(fx('Effects/quick_exhale.ogg',6),t,.06,.1,.3) for t in(118.4,)]
# the door opens
bolt(119.2,.46);creak(119.62,.24,-7);door(119.7,.36);cold(120.0,121.6,.12);[step(t,.15,2,.1,i) for i,t in enumerate((121.8,122.1,122.4,122.7))]
cloth(123.15,.22,-3);[f(fx('Effects/quick_exhale.ogg',5),t,.07,0,.2) for t in(125.6,)];whip(126.1,-.4,.26);walk(126.25,128.2,.19,.28,-5);gasp(126.3,.10,1);cloth(128.5,.24,-5);[f(fx('Effects/quick_exhale.ogg',4),t,.07,.2,.2) for t in(130.2,130.8)]
shim(133.7,.10,2);shim(135.4,.09,1);shim(136.8,.12,3);shim(138.2,.10,1);f(whoosh(2.2,4,6000),136.6,.14,0,.7)
f(whoosh(.8,-7,2000),139.5,.12,0,.4);clock(141.4,145.7,.07);step(145.3,.10,-4);f(whoosh(1.7,-10,1200),146.35,.24,0,.6);f(swell(1.0,'p:susCymb1-cresc-Median*'),147.2,.2,0,.4);thud(148.2,.6,-8);bolt(148.2,.4)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);X=room(M,wet=.55)
    # lift the quiet passages toward the loud ones (up to 5 dB), and leave the silence before her four words alone
    h=int(.1*SR);e=np.sqrt(np.array([(X[max(0,i-15*h):i+15*h]**2).mean() for i in range(0,len(X),h)])+1e-12);r=np.percentile(e,80);g=np.clip((r/e)**.45,.8,1.8);g[int(107.8/.1):int(113/.1)]=1;g=np.convolve(np.pad(g,10,'edge'),np.ones(21)/21,'valid');X=X*np.interp(np.arange(len(X)),np.arange(len(g))*h,g)[:,None]
    final(v,X,room(F,1.0,.24,.5),D,'audio/mix.wav',m_under=14.5,f_under=15)
