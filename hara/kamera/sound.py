# «الكاميرا»: V1 sound. Rima's theme in E minor at 94, a tender tune for the mother, and a cold one for the shadow
import studio,os
studio.E8=60/94/2
studio.MEL=[76,0,79,83, 0,81,79,0, 78,0,76,74, 0,71,74,0, 72,0,76,79, 0,78,76,0, 75,0,78,81, 0,79,76,0]
studio.BASS=[(40,47),(38,45),(36,43),(35,47)];studio.CH=[(59,64,67),(57,62,66),(60,64,67),(59,63,66)]
from studio import *
E8=studio.E8;END=float(os.environ.get('END','150.1'))
R,D=warp(END);M=Bus(D);F=Bus(D);G=lambda t:Real(round(R(t)/E8)*E8)
sneaky,held,arp=[onstory(q,R) for q in(sneaky,held,arp)]
def sn(a,z,**k):sneaky(M,G(a),z,**k)
def st(ks,ms,a,z,g=.1,f=.3,v=.4):held(M,ks,ms,a,z,v,g,fade=f)
def stab(t,ms=(40,47,53,58),g=1):
    t=R(t)
    for m in ms:play(M,'tbn',m,t,.9,None,.34*g,.4,0)
    play(M,'tuba',ms[0],t,.9,None,.45*g,.3,0);M.add(perc('Timpani/Timpani1_Hit*'),t,.5*g,0,.4);M.add(perc('BDrumNewhit_v5_rr1*'),t,.6*g,0,.3)
hb=flt(perc('BDrumNewhit_v3_rr1*'),None,110);hb/=np.abs(hb).max()
def heart(a,z,d=.7,g=.45,d2=None):
    x=a
    while x<z:
        M.add(hb,R(x),g,0,.1);M.add(hb,R(x+.2),g*.62,0,.1);x+=d+((d2 or d)-d)*(x-a)/(z-a)
# the mother's tune
MOT=[71,0,76,79, 78,0,76,0, 74,0,79,78, 76,0,74,0, 72,0,76,81, 79,0,76,0, 78,76,75,78, 76,0,0,0]
MCH=[(40,52,59),(40,52,59),(43,55,62),(43,55,62),(36,48,60),(36,52,60),(47,51,59),(40,52,59)]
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
    if pad:st('vsus',[59,64,67],a,z,.08*pad,.4);st('csus',[40,52],a,z,.11*pad,.4)
def run(a,z,g=1):# a chase: sixteenths low in the strings
    t=G(a);k=0
    while t<R(z):
        play(M,'cpz',[40,47,40,43,40,46,47,43][k%8],t,.7,None,.36*g);
        if k%4==0:play(M,'bass',[28,28,31,30][(k//8)%4]+12,t,.8,None,.7*g);M.add(perc('BDrumNewhit_v2_rr1*')*.5,t,.34*g,0,.2)
        if k%2:M.add(perc('Claves1_Hit_v1_rr1*'),t,.04*g,.4,.3)
        t+=E8/2;k+=1
def three(t,g=.16):# the camera's own sign: three notes that never land
    for i,m in enumerate((83,82,77)):play(M,'glock',m,R(t+i*.17),.45,None,g,.8,.002)
# ---- hook and what it did to others
arp(M,[52,59,64,67,71,76,79],0,.045,g=.36);sn(.5,3.15,counter=.6,perco=1);st('ctrem',[40,41],3.1,4.4,.16,.05);st('vtrem',[75,76],3.3,4.4,.08,.05);three(3.6,.13)
stab(4.42,(40,46,52,58),.5);sn(5.0,5.5,lead=.8,counter=.5,perco=.8);st('vatrem',[63,64],5.5,7.0,.09,.1);three(5.64,.12);arp(M,[79,76,71,67,64,59],7.0,.09,g=.22);st('ctrem',[40,41],6.6,8.4,.13,.3)
sn(8.6,11.7,lead=1,counter=.6,perco=1);three(11.95);sn(12.2,15.3,lead=1,comp=1.1,counter=.8,perco=1.4,bars=2);sn(15.65,18.2,lead=.8,counter=.6,perco=1);three(18.5);st('vtrem',[74,75],18.4,19.9,.07,.3)
arp(M,[55,59,62,67,71,74,79,83],20.05,.05,g=.4);sn(20.1,23.4,lead=1,comp=1.2,counter=1,perco=1.5);st('vsus',[67,71,74],20.1,23.4,.07,.4)
# ---- the rule
st('csus',[40,47],23.7,27.0,.13,.3);st('vatrem',[59,60],24.4,25.3,.06,.2);[play(M,'bass',m,R(t),.7,None,.6) for t,m in((23.75,40),(24.5,46),(25.3,40),(26.0,35))];three(26.45,.15)
sn(27.2,31.9,lead=1,counter=.8,perco=1.1)
st('ctrem',[40,41],32.2,34.7,.15,.15);st('vtrem',[64,65],32.4,34.7,.06,.2);[play(M,'bass',40,R(t),.8,None,.6) for t in(32.4,33.2,33.9)];stab(34.0,(40,47,52,58),.16)
# ---- dinner, and the first picture
mum(34.85,41.3,g=1.1,pad=.8,flute=.5);st('ctrem',[40,47],41.95,45.6,.10,.4);heart(43.3,47.0,.9,.34,.75);st('vsus',[59,64],43.4,46.9,.06,.4)
play(M,'harp',64,R(45.75),.5,None,.3,.5);play(M,'harp',67,R(46.48),.5,None,.3,.5);st('vtrem',[75,76],47.0,48.25,.07,.04);stab(48.32,(40,46,52,57),.40);three(48.55,.14);st('ctrem',[39,40],48.35,50.5,.15,.2);heart(49.2,50.5,.55,.5)
mum(50.6,52.0,g=.8,pad=.6);st('ctrem',[40,41],52.0,54.4,.15,.1);st('vtrem',[71,72],52.8,54.4,.07,.05)
[M.add(perc('Claves1_Hit_v2_rr%d*'%(1+i%2)),R(51.9+i*.5),.07,(-1)**i*.4,.3) for i in range(5)]
# ---- ten: the car
sn(54.5,57.8,lead=.8,counter=.6,perco=1.1);st('csus',[40,41],57.6,59.5,.11,.1);run(59.55,62.4,1);st('vtrem',[76,77],59.6,62.45,.09,.05);stab(62.45,(40,46,52,58),.5);run(62.6,64.0,.8);stab(64.02,(38,45,51,57),.42)
st('ctrem',[40,41],64.5,67.8,.14,.3);three(66.35,.17);st('vtrem',[82,83],65.2,67.5,.04,.4)
# ---- four: the roof
mum(68.0,71.9,g=.8,pad=.6);stab(72.68,(40,46,52,58),.40);st('ctrem',[40,41],72.7,75.0,.15,.1);st('vtrem',[71,72],73.9,77.2,.09,.05);st('vatrem',[64,65],73.9,77.2,.09,.05);run(73.9,77.1,.9);heart(75.0,77.0,.5,.4)
stab(77.62,(40,47,52,59),.45);run(77.7,79.4,.7);arp(M,[52,59,64,68,71,76],79.2,.05,g=.3)
mum(79.6,81.9,g=.9,pad=.4)
# ---- the second picture
st('csus',[40,47],82.0,85.2,.11,.4);heart(83.4,86.4,.85,.36);st('vtrem',[75,76],85.6,86.65,.06,.04);stab(86.72,(40,46,52,57),.34);three(86.95);st('ctrem',[39,40],86.8,91.8,.13,.4);st('vtrem',[79,80],88.4,89.9,.05,.05);three(89.95,.17)
# ---- two in the night
st('csus',[40,47],92.0,96.5,.12,.4);[play(M,'flute',m,R(t),.45,.8,.26) for t,m in((92.1,71),(92.9,76),(93.6,75),(94.9,71),(95.8,69))];heart(94.8,98.9,1.0,.32,.6);st('vatrem',[59,60],96.6,99.0,.09,.1)
stab(99.88,(40,47,53,58),.42);run(100.4,101.5,1.0)
run(101.6,104.0,.9);st('vtrem',[71,72],101.6,104.1,.07,.3);st('ctrem',[40,41],104.1,108.6,.14,.4);st('vsus',[64,65],104.3,108.6,.05,.3)
for i,t in enumerate((105.98,106.42,106.80,107.35,107.95)):play(M,'tuba',[40,39,38,36,35][i],R(t),.8,None,.34,.4,0);play(M,'vpz',[71,70,69,67,66][i],R(t),.7,None,.3,.5,0)
# 108.6 to 111.7: almost nothing. Its steps, and one low note under them
st('ctrem',[40,41],109.4,111.7,.08,.3);st('ctrem',[40,41],112.3,113.6,.09,.2);heart(112.35,113.7,.42,.5);st('vtrem',[88,89],112.2,113.75,.05,.03)
# ---- the medicine, and the third picture
arp(M,[52,56,59,64,68,71,76,80],113.8,.03,g=.24);sn(114.1,116.2,lead=.55,comp=.7,perco=1);mum(116.4,118.7,g=.9,pad=.9)
heart(118.9,122.2,.75,.38);st('csus',[40,47],119.0,122.3,.11,.3);st('vtrem',[71,74],121.2,122.3,.06,.05)
arp(M,[52,59,64,68,71,76,80,83,88],122.35,.05,g=.36);mum(122.6,129.6,g=1.15,pad=1.2,flute=1)
# ---- the morning
arp(M,[55,59,62,67,71,74],129.9,.05,g=.34);sn(130.0,133.7,lead=1,comp=1.1,counter=.9,perco=1.4)
st('ctrem',[40,41],133.95,136.7,.16,.05);stab(134.88,(40,46,52,58),.45);st('vtrem',[76,77],135.4,136.72,.10,.03);heart(135.4,136.6,.4,.5)
# 136.8 to 139.4: silence, only the camera at work
heart(139.4,143.6,1.0,.38,.8);st('csus',[40,47],139.6,143.7,.10,.5)
[play(M,'harp',m,R(t),.5,None,.32,.6) for t,m in((141.25,71),(141.9,64),(142.72,67))];[play(M,'glock',m,R(t),.45,None,.13,.7) for t,m in((141.25,83),(141.9,76),(142.72,79))]
st('ctrem',[39,40],143.8,146.5,.13,.3);st('vtrem',[79,80],144.2,146.45,.05,.05)
# the last chair: the mother's tune, alone, and it does not finish
stab(147.15,(40,46,52,57),.26)
for t,m in((147.55,71),(147.88,76),(148.2,79),(148.53,78)):play(M,'glock',m+12,R(t),.5,None,.17,.8,.002);play(M,'harp',m,R(t),.45,None,.2,.6,.002)
play(M,'tuba',28,R(149.25),.7,None,.24,.4,0)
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
shutter(.26,.42);f(whoosh(1.5,-10,1600),.0,.20,-.2,.6);f(whoosh(1.0,-5,3400),.48,.50,.2,.4);f(fx('p:Sleighbells*Hit*'),1.24,.10,.1,.35);shutter(1.80,.7);whip(2.08,.34,.26);motor(2.16,.30,.65);paper(3.18,.3);click(3.64,.2,6)
creak(4.02,.14,-3);smash(4.42,.8);paper(5.12,.32);f(fx('p:Guiro-Fast*',4,None,5000,z=.25),5.62,.12,0,.2)
f(whoosh(1.0,2,5000),6.95,.24,0,.5);shim(7.1,.12,1);pop(7.32,.16,4,-.3);pop(7.38,.16,7,.3)
whip(8.55,.4);shutter(9.18,.6);paper(10.5,.3);f(fx('p:Guiro-Fast*',4,None,5000,z=.25),12.1,.12,0,.2)
f(fx('Animals/cat_hiss.ogg',7,500,5200,z=.45,fade=.2),13.12,.16,-.3,.2);walk(13.2,14.2,.1,.15,6,-.3);f(whoosh(.5,3,4500),14.12,.26,-.3,.2);step(14.68,.22,4,-.2);walk(13.35,15.4,.19,.2,-3,.2)
whip(15.55,-.4);shutter(16.25,.6);paper(17.15,.3);f(fx('p:Guiro-Fast*',4,None,5000,z=.25),18.62,.12,0,.2)
whip(20.0,.4);f(fx('Effects/Vehicle/bicyclebell.ogg',-5,None,6000,z=.5,fade=.3),20.15,.18,0,.3);f(fx('Effects/Vehicle/bicyclebell.ogg',-2,None,6000,z=.5,fade=.3),20.5,.14,0,.3);f(fx('Items/Toys/sitcom_laugh.ogg',3,300,4500,z=1.4,fade=.6),20.2,.08,.2,.3);[pop(20.1+i*.13,.12,i*2,(-1)**i*.5) for i in range(6)];shim(22.6,.12,1);f(fx('p:Sleighbells*Hit*'),23.0,.08,.2,.3)
[f(whoosh(.2,5,5000),23.8+i*.34,.10,.2,.1) for i in range(4)];f(fx('k:glass_001.wav',-12,None,2600),25.5,.24,-.2,.3);f(whoosh(.7,-3,3000),25.5,.2,0,.2);f(fx('k:glass_001.wav',-10,None,2600),26.18,.28,.2,.3)
whip(27.1,0,.3);pop(27.46,.3,3);shim(27.5,.10,3);whip(28.25,-.4,.3);paper(29.1,.22,-4);creak(29.2,.06,0);thud(29.95,.2,3);f(fx('Effects/quick_exhale.ogg',5),29.6,.12,.3,.2)
f(whoosh(.35,-1,3600),32.5,.28,0,.2);thud(32.72,.34,-3)
# dinner
f(fx('k:glass_001.wav',-3,None,5000),35.0,.12,.3,.3);f(fx('k:glass_002.wav',0,None,5000),35.7,.09,-.3,.3);f(fx('k:glass_001.wav',2,None,5000),36.6,.08,.3,.3);click(35.98,.22,-2)
f(fx('Items/Toys/sitcom_laugh.ogg',-3,250,3500,z=.8,fade=.4),37.6,.10,-.2,.2);pop(38.66,.26,5,.2);[pop(38.86+i*.15,.10,8+i,.2) for i in range(4)];paper(39.8,.12,2);paper(40.3,.10,4)
shutter(41.42,.75);motor(41.88,.34,.85);paper(43.12,.3);ink(45.55);ink(46.25);ink(47.1);f(swell(1.0,'p:susCymb1-cresc-Median*'),47.3,.22,0,.4);thud(48.32,.4,-7);f(fx('Effects/quick_exhale.ogg',3),49.75,.16,0,.3)
[tick(52.3+i*.5,.26,-5,(-1)**i*.2) for i in range(5)];click(51.72,.24,-4);thud(51.74,.2,0)
# the car
whip(54.4,.4);click(54.86,.2,-4);walk(54.6,56.3,.39,.2,-6);walk(56.4,58.4,.42,.24,-6);walk(56.5,58.3,.34,.12,-2,.3)
f(swell(1.1,'p:susCymb1-cresc-Median*'),58.5,.22,0,.4)
for i,x in enumerate(np.arange(59.5,62.35,.24)):f(whoosh(.6,-11+i*.45,1500+i*180),x,.20+.028*i,-.3+i*.05,.2)
[f(fx('p:Ratchet1-Fast*',-12,None,900,z=.5,fade=.1),x,.10+.02*i,0,.1) for i,x in enumerate(np.arange(59.55,62.3,.42))]
f(whoosh(.35,2,5000),61.78,.3,.2,.2);f(whoosh(.4,1,5200),62.42,.42,.3,.2);thud(62.98,.36,-2);step(63.05,.3,-6,.3)
f(whoosh(1.3,-4,4600),63.42,.8,0,.3);f(whoosh(.9,-9,1800),63.8,.6,.3,.3);[f(fx('p:Ratchet1-Fast*',-12,None,900,z=.5,fade=.1),x,.16,0,.1) for x in np.arange(63.6,66.9,.42)];[f(whoosh(.9,-10,1200),x,.16,0,.2) for x in np.arange(64.6,66.8,.5)]
creak(65.4,.10,-6);click(66.32,.26,-3);f(fx('Effects/quick_exhale.ogg',2),67.1,.14,.2,.2);f(fx('Effects/quick_exhale.ogg',5),67.4,.12,.3,.2)
# the roof
whip(67.95,0,.3);click(68.32,.2,-4);wind(68.1,71.9,.08);paper(69.8,.14,-3);paper(70.9,.14,-1);creak(72.05,.18,-5);door(72.45,.3);thud(72.68,.9,-4);f(fx('p:BrakeDrum1_Hammer_v1*',-8,None,3500,z=.5,fade=.3),72.69,.24,0,.3);click(72.96,.5,-7);click(73.06,.4,-3);f(fx('p:Anvil_Hit1_v1*',-3,None,5000,z=.4,fade=.3),73.0,.09,.1,.3)
wind(73.75,77.0,.30);wind(77.0,79.4,.17);[paper(x,.2,-6+i%3) for i,x in enumerate(np.arange(74.0,77.0,.37))];step(75.1,.3,-5);step(75.45,.3,-5);creak(75.7,.10,-2)
f(fx('p:BrakeDrum1_Hammer_v2*',-5,None,5000,z=.5,fade=.3),77.28,.40,0,.3);thud(77.28,.4,1);f(fx('p:BrakeDrum1_Hammer_v3*',-7,None,5500,z=.7,fade=.4),77.62,.55,0,.35);thud(77.62,.8,-3);f(fx('p:Anvil_Hit1_v2*',2,None,6000,z=.5,fade=.35),77.98,.12,.4,.3)
walk(78.15,78.95,.2,.17,-4);walk(79.0,79.4,.2,.26,-4);whip(79.5,-.4,.3);f(fx('Items/Toys/sitcom_laugh2.ogg',5,350,5200,z=.9,fade=.35),79.7,.10,.1,.2)
# the second picture
shutter(82.62,.7);motor(82.72,.24,.5);paper(83.28,.3);ink(84.9,.10);ink(85.6,.12);thud(86.72,.3,-7);f(whoosh(1.0,-2,3200),88.4,.22,0,.3);pop(89.92,.18,-4);tick(89.95,.2,-6)
# the night at home
whip(91.9,.4,.26);[tick(x,.13,-6) for x in np.arange(92.4,94.5,.6)];f(fx('Effects/quick_exhale.ogg',-1),92.6,.12,-.2,.2);f(fx('Effects/quick_exhale.ogg',-1),94.1,.10,-.2,.2)
click(94.88,.22,-6);[tick(x,.16,-7) for x in np.arange(95.1,98.6,.5)];paper(96.1,.26,-5);paper(96.4,.2,-3);pop(97.5,.14,2,.3);creak(98.2,.16,-7)
f(whoosh(.4,2,5200),99.72,.36,0,.2);thud(99.88,.5,-3);door(100.4,.4);walk(100.4,100.9,.13,.3,-3,-.2);thud(101.0,.24,1);walk(101.12,101.5,.16,.26,-4,-.3)
# the alley: her steps, the lamps, the other one
walk(101.6,104.0,.185,.26,-4,0,.5);walk(104.1,105.6,.185,.24,-4,0,.6);walk(105.65,108.5,.175,.22,-4,0,.6)
for i,x in enumerate((105.98,106.42,106.80,107.35,107.95)):
    click(x,.6,-6+i*-1,(-1)**i*.4);f(fx('k:glass_003.wav',4-i,None,6000),x+.02,.16,(-1)**i*.4,.6);thud(x+.01,.30+.06*i,-8);f(fx('p:Ratchet1-Fast*',9,3000,None,z=.09),x-.05,.10,0,.4)
wind(104.3,113.4,.07);walk(108.7,111.6,.36,.17,-4,.15,.6)
for i,x in enumerate(np.arange(108.95,113.6,.64)):q=.3 if 111.4<x<112.4 else 1;thud(x,(.40+.055*i)*q,-10);step(x+.03,(.16+.02*i)*q,-13,-.4,i,.8)
f(whoosh(1.6,-10,1300),109.6,.24,-.3,.6);f(whoosh(1.6,-12,1100),112.3,.34,-.3,.6);f(fx('Effects/quick_exhale.ogg',4),112.4,.14,0,.3);f(fx('Effects/quick_exhale.ogg',5),113.05,.16,0,.3)
whip(113.8,-.4,.36);f(fx('Effects/Vehicle/bicyclebell.ogg',-5,None,6000,z=.5,fade=.3),113.85,.09,0,.3);paper(114.1,.12,2);walk(114.65,115.6,.165,.17,-3);walk(115.65,116.2,.165,.26,-3)
f(fx('Voice/Human/snore1.ogg',7,None,2600,z=1.5,fade=.4),117.0,.06,-.2,.2);paper(117.2,.1,-2)
click(119.15,.2,-3);shutter(120.35,.8);motor(120.45,.26,.4);paper(120.95,.3);ink(122.1,.16);shim(122.5,.16,1);shim(124.0,.10,3)
paper(125.95,.2,-4);thud(126.15,.18,2);f(fx('Effects/quick_exhale.ogg',6),127.0,.10,0,.2);f(fx('Effects/quick_exhale.ogg',7),128.2,.09,0,.2)
whip(129.75,.4,.3);[f(fx('k:pluck_001.wav',-8+i),x,.18,-.1,.2) for i,x in enumerate((129.82,130.27,130.75,131.22))];[thud(x,.14,3) for x in(130.27,130.75,131.22)]
f(whoosh(.3,3,5200),132.1,.34,-.2,.2);click(132.38,.34,2);pop(132.42,.2,5,.3);walk(132.9,133.8,.17,.18,0,-.2);click(134.3,.3,3)
f(whoosh(.5,-6,2600),134.78,.4,0,.4);f(whoosh(.35,1,5200),135.42,.36,.2,.2)
shutter(136.78,1.0);f(whoosh(1.4,4,6500),136.78,.36,0,.6);motor(138.05,.36,.85);paper(139.32,.3);ink(141.05);ink(141.7);ink(142.5)
f(fx('Effects/quick_exhale.ogg',3),144.0,.16,0,.3);shim(144.6,.14,2);f(whoosh(1.8,2,5200),144.6,.24,0,.6);f(swell(1.0,'p:susCymb1-cresc-Median*'),146.0,.2,0,.4);thud(147.15,.34,-8)
f(whoosh(.8,-4,3000),148.0,.12,0,.5);click(149.24,.5,-4);click(149.30,.35,-8)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    lift=np.ones(n);a,b=int(111.7*SR),int(112.4*SR);lift[a:b]=1.6;lift=np.convolve(lift,np.ones(2205)/2205,'same');v=v*np.maximum(lift,1);v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);final(v,room(M,wet=.55),room(F,1.0,.24,.5),D,'audio/mix.wav',f_under=15)
