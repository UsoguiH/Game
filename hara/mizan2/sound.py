import studio
studio.E8=60/98/2
studio.MEL=[76,0,0,72, 74,72,69,0, 71,0,0,68, 71,74,72,0, 69,0,72,77, 0,76,74,0, 76,0,71,68, 69,0,69,0]
studio.BASS=[(45,40),(40,44),(41,38),(40,45)];studio.CH=[(60,64,69),(59,64,68),(57,62,65),(59,64,68)]
import os
from studio import *
E8=studio.E8;STORY_END=float(os.environ.get('END','68.95'))
R,D=warp(STORY_END);M=Bus(D);F=Bus(D);G=lambda t:Real(round(R(t)/E8)*E8)
sneaky,held,arp=[onstory(q,R) for q in(sneaky,held,arp)]
def stab(t,ms=(38,45,51,56),g=1):
    t=R(t)
    for m in ms:play(M,'tbn',m,t,.9,None,.34*g,.4,0)
    play(M,'tuba',ms[0],t,.9,None,.45*g,.3,0);M.add(perc('Timpani/Timpani1_Hit*'),t,.5*g,0,.4);M.add(perc('BDrumNewhit_v5_rr1*'),t,.6*g,0,.3)
# ================= MUSIC: a clock-like tiptoe in A minor
arp(M,[57,60,64,69,72,76,81],0,.05,g=.36);sneaky(M,G(.5),3.9,counter=.6,perco=1)
held(M,'ctrem',[40,41],4.05,5.45,.4,.16,fade=.1);held(M,'vatrem',[64,65],4.2,5.45,.4,.09,fade=.08);held(M,'vtrem',[76,77],4.6,5.45,.4,.08,fade=.05)
stab(5.42,(40,46,52,56),.85);arp(M,[57,60,64,69,72,76],6.05,.045,g=.28)
sneaky(M,G(6.15),7.5,lead=.8,counter=.4,perco=.8)
held(M,'vtrem',[69,72],7.35,7.92,.35,.08,fade=.05);stab(7.9,(41,48,53,57),.42);arp(M,[53,57,60,65,69,72],7.9,.04,g=.3)
sneaky(M,G(8.62),11.3,lead=1,counter=.7,perco=1,bars=2)
held(M,'vtrem',[71,74],11.2,11.68,.35,.08,fade=.05);arp(M,[57,61,64,69,73,76,81,85,88],11.66,.035,g=.4);held(M,'vsus',[69,73,76],11.66,12.4,.55,.10,fade=.2)
sneaky(M,G(12.25),15.6,lead=1.,comp=1.1,bottom=1.1,counter=.8,perco=1.3)
held(M,'vsus',[72,76,81],14.62,15.7,.5,.09,fade=.3);arp(M,[60,64,69,72,76,81,84],14.70,.05,g=.32)
# the mother's motif: glockenspiel, harp and flute; returns at every clue and at the end
LUL=[72,0,76,74, 72,0,69,0, 71,0,74,72, 71,0,67,0, 69,0,72,76, 74,0,72,0, 71,72,74,71, 72,0,0,0]
LCH=[(45,52,60),(45,52,60),(43,50,59),(43,50,59),(41,48,57),(41,48,57),(43,50,59),(48,55,64)]
def lull(a,z,lead='glock',g=1.,pad=0,flute=0,k=0):
    t=G(a)
    while t<R(z):
        m=LUL[k%32]
        if m:play(M,lead,m+(12 if lead=='glock' else 0),t,.55,None,.22*g,.6,.002);play(M,'harp',m,t,.5,None,.24*g,.5,.002)
        if flute and m:play(M,'flute',m,t,.5,None,.16*g*flute)
        if k%4==0:
            ch=LCH[(k//4)%8];[play(M,'harp',q,t+i*.06,.45,None,.18*g) for i,q in enumerate(ch)];play(M,'bass',ch[0]-12 if ch[0]>42 else ch[0],t,.6,None,.45*g)
        t+=E8;k+=1
    if pad:held(M,'vsus',[60,64,69],a,z,.45,.08*pad,fade=.4);held(M,'csus',[45,52],a,z,.45,.12*pad,fade=.4)
hb=flt(perc('BDrumNewhit_v3_rr1*'),None,110);hb/=np.abs(hb).max()
def heart(a,z,d=.7,g=.45):
    for x in np.arange(a,z,d):M.add(hb,R(x),g,0,.1);M.add(hb,R(x+.2),g*.62,0,.1)
def wah(t):play(M,'tuba',45,R(t),.8,None,.42,.3,0);play(M,'tuba',40,R(t+.26),.8,None,.46,.3,0);play(M,'tbn',52,R(t),.7,None,.24,.3,0);play(M,'tbn',47,R(t+.26),.7,None,.26,.3,0)
# ================= the new middle and ending
# the condition (moved with its shots: -1.29 / -1.44)
held(M,'ctrem',[40,45],15.7,17.8,.35,.13,fade=.3);sneaky(M,G(15.7),17.1,lead=0,comp=.6,bottom=.9)
arp(M,[57,60,64,69,72,76,81,84,88],17.98,.16,g=.26);held(M,'vsus',[64,69,72],17.86,20.2,.5,.11,fade=.4);held(M,'csus',[45,52],17.86,20.2,.5,.13,fade=.4)
# ريما, the needle, two years
sneaky(M,G(20.35),21.0,counter=.7,perco=1.1)
held(M,'vtrem',[69,72],21.0,22.58,.4,.09,fade=.05);held(M,'ctrem',[40,41],21.0,22.58,.4,.14,fade=.05);held(M,'vatrem',[63,64],21.4,22.58,.4,.09,fade=.05)
stab(22.64,(38,44,50,56),.55);held(M,'vtrem',[80,81],23.2,23.68,.4,.09,fade=.1)
# the boy at the door: three quiet notes of the tune that will turn out to be his
held(M,'csus',[45,52],23.7,26.4,.45,.13,.4,.4);held(M,'vsus',[60,64],23.7,26.4,.4,.10,.4,.4)
for x,m in((24.0,76),(24.75,72),(25.55,69)):play(M,'flute',m,R(x),.5,.7,.34)
sneaky(M,G(26.45),29.35,lead=.8,comp=.9,counter=.4,perco=.9);wah(29.41);sneaky(M,G(29.76),30.88,lead=.9,comp=.9,counter=.6,perco=1);wah(30.93)
sneaky(M,G(31.6),33.1,lead=0,comp=.7,bottom=.9);stab(33.22,(41,48,53,57),.30);sneaky(M,G(33.7),34.4,lead=0,comp=.6,bottom=.6)
sneaky(M,G(34.45),36.6,lead=1,counter=.8,perco=1.4);sneaky(M,G(36.65),38.2,lead=.7,comp=1.2,perco=1.4,bars=2)
# night
sneaky(M,G(38.35),41.6,lead=.6,comp=.45,bottom=.75,counter=.7,perco=.6);held(M,'ctrem',[33,40],38.35,41.7,.35,.10,fade=.2)
held(M,'vtrem',[71,72],41.8,43.45,.35,.08,fade=.3);held(M,'csus',[41,48],42.2,45.2,.45,.12,.5,.3);stab(43.52,(41,48,53,60),.42)
lull(44.1,45.3,g=.85,pad=.8);heart(45.5,46.7,.6,.46);held(M,'vatrem',[64,65],45.3,46.75,.35,.07,fade=.2)
lull(46.75,48.75,g=1.05,pad=1.1,flute=.8)
sneaky(M,G(48.85),49.55,lead=0,comp=.8,bottom=.9,perco=.8);held(M,'csus',[41,48],49.6,50.9,.4,.11,.3,.3)
for x,m in((49.75,84),(50.2,81),(50.62,76)):play(M,'glock',m,R(x),.45,None,.13,.7,.002)
# morning
sneaky(M,G(50.95),52.35,lead=.9,counter=.8,perco=1.1);arp(M,[60,64,67,72,76],50.95,.06,g=.28)
held(M,'vtrem',[69,72,76],52.35,53.62,.4,.10,fade=.04);held(M,'ctrem',[45,52],52.35,53.62,.4,.13,fade=.04)
k=0;t=G(52.5)
while t<R(53.6):play(M,'glock',[72,76,79,84,88,91][k%6],t,.5,None,.10+.012*k);play(M,'cpz',[45,48,52,55][k%4],t,.6,None,.3);t+=E8/2;k+=1
# seventy: the same chord the boy's seventy had
arp(M,[57,61,64,69,73,76,81,85,88],53.62,.035,g=.24);held(M,'vsus',[69,73,76],53.66,55.2,.6,.08,fade=.4);stab(53.60,(45,52,57,61),.22)
lull(54.5,56.85,g=1.05,flute=1,pad=.6)
# not me
held(M,'csus',[45,52],57.0,58.3,.4,.10,.3,.3);play(M,'flute',71,R(57.35),.45,.8,.30)
lull(58.15,59.3,g=.9,pad=.9);held(M,'vatrem',[64,65],58.8,59.9,.4,.14,fade=.1);held(M,'ctrem',[40,41],58.8,59.9,.4,.18,fade=.1)
sneaky(M,G(59.95),61.8,lead=.5,comp=1.1,bottom=1.2,perco=1.5);held(M,'vtrem',[69,72],59.95,61.9,.4,.10,fade=.05)
held(M,'csus',[33,40],62.0,64.7,.4,.11,.4,.15);heart(62.45,64.5,.72,.42)
# 64.75 - 66.0: no music at all
lull(66.1,67.95,g=1.0,pad=.9,flute=1)
play(M,'tuba',33,R(68.12),.7,None,.24,.4,0);play(M,'glock',84,R(68.62),.45,None,.15,.9,.002)
# ================= EFFECTS (CC0 recordings only)
f=lambda x,t,*a:F.add(x,R(t),*a)
def whip(t,p=0,g=.34):f(whoosh(.34,1,5200),t-.14,g,p,.15)
tick=lambda t,g=.2,s=0,p=0:f(fx('k:tick_00%d.wav'%(1+int(t*50)%2),s,None,5200),t,g,p,.15)
thud=lambda t,g=.6,s=-4:f(fx('Effects/Footsteps/largethud.ogg',s),t,g,0,.3)
spring_=lambda t,g=.25:(f(fx('k:pluck_001.wav',-7),t,g,0,.25),f(fx('k:switch_002.wav',-6),t,g*1.3,0,.15))
ding=lambda t,g=.3,s=0:(f(fx('Effects/Vehicle/bicyclebell.ogg',-5+s,None,6000,z=.5,fade=.3),t,g*.5,0,.4),play(F,'glock',81+s,R(t),.8,None,g*1.1,.5,0))
def ticks(a,z,n0,n1,g=.16):
    t=a;k=0
    while t<z:
        q=(t-a)/(z-a);tick(t,g*(.7+.5*q),-3+q*5,.1 if k%2 else -.1);t+=1/(n0+(n1-n0)*q);k+=1
f(fx('p:BellTree_Stroke3*'),.05,.12,.2,.5);[tick(x,.24,-2) for x in(.02,.14,.27)];f(whoosh(.8,-4,3200),.30,.42,-.1,.4)
whip(1.24,.4);f(whoosh(.7,-7,2200),1.55,.3,.1,.4);f(fx('p:BellTree_Stroke2*'),2.12,.10,.2,.5);[tick(2.3+i*.17,.14,-2) for i in range(4)]
whip(2.98,-.4);thud(3.2,.75,-5);spring_(3.21,.3);f(fx('k:pluck_001.wav',-12),3.34,.22,.1,.2);f(fx('k:switch_002.wav',2),3.62,.35,-.3,.15);f(whoosh(.2,4,6000),3.72,.3,-.3,.1)
f(fx('k:switch_002.wav',-9),4.1,.55,0,.3);ticks(4.2,5.36,9,24,.15);f(swell(1.2,'p:susCymb1-cresc-Median*'),4.25,.26,0,.4);thud(5.42,.6,-6);ding(5.42,.34,-5)
whip(6.12,.4,.3)
for i,t in enumerate((6.32,6.5)):f(fx(f'Effects/Footsteps/heelsclack{1+i}.ogg',-5,None,2400),t,.36,-.2,.2)
thud(6.74,.45,-2);spring_(6.75,.24);ticks(6.85,7.84,12,26,.13)
ding(7.9,.42);f(fx('p:BellTree_Stroke3*'),7.92,.10,.2,.5)
f(fx('Items/Toys/sitcom_laugh.ogg',2,300,4500,z=.75,fade=.35),8.62,.10,.2,.25)
f(whoosh(.25,3,5000),9.56,.18,-.3,.1);f(whoosh(.25,3,5000),9.86,.14,.1,.1);f(fx('Effects/pop.ogg',2),9.62,.16,0,.2)
whip(10.36,-.4,.32);thud(10.72,.7,-3);spring_(10.73,.34);ticks(10.85,11.6,14,28,.13)
ding(11.66,.46,4);[f(fx('Effects/pop.ogg',i%6),11.67+i*.06,.22*(1-i*.08),(-1)**i*.5,.25) for i in range(9)];f(fx('p:BellTree_Stroke1*'),11.72,.12,-.1,.5)
whip(12.22,.4,.32);f(fx('k:switch_002.wav',4),12.70,.4,.1,.12);f(fx('k:glass_001.wav',9),12.74,.24,.1,.35)
f(whoosh(1.1,-3,2600),13.05,.34,-.1,.25);f(fx('Effects/Vehicle/bicyclebell.ogg',1),13.24,.26,-.2,.25);f(whoosh(.3,0,4000),13.42,.2,-.6,.2);f(whoosh(.3,0,4000),13.84,.2,.6,.2)
whip(14.42,-.4,.3);f(fx('k:switch_002.wav',-10),14.60,.5,-.3,.2);thud(14.66,.5,-1);f(whoosh(.9,-5,2600),14.72,.42,0,.4);f(fx('Effects/Vehicle/bicyclebell.ogg',3),15.36,.18,.3,.35)
# ================= EFFECTS after the first act
paper=lambda t,g=.3,s=0:f(fx('Effects/card_drag.ogg',s,None,6500,z=.4),t,g,.1,.2)
step=lambda t,g=.26,s=-5,p=0,i=0:f(fx(f'Effects/Footsteps/heelsclack{1+i%5}.ogg',s,None,2400),t,g,p,.2)
def walk(a,z,d,g=.24,s=-5,p=0):[step(x,g,s,p,i) for i,x in enumerate(np.arange(a,z,d))]
shim=lambda t,g=.12,n=3:f(fx(f'p:BellTree_Stroke{n}*'),t,g,.2,.5)
crick=lambda a,z,g=.03:[f(fx('k:tick_001.wav',14+(i%2),3500),x+j*.045,g,(-1)**i*.6,.4) for i,x in enumerate(np.arange(a,z,.62)) for j in range(3)]
whip(15.66,.4,.24);f(fx('k:switch_002.wav',-9),15.70,.35,0,.3)
shim(17.96,.14,2);f(whoosh(1.3,2,6000),18.06,.24,0,.5);[tick(x,.13,2) for x in np.arange(18.16,19.76,.16)];ding(19.76,.2,2)
whip(20.3,-.4,.3);walk(20.36,20.92,.262,.2);f(fx('Effects/pop.ogg',3),20.42,.26,0,.2)
whip(20.95,.4,.12);thud(21.35,.42,-1);spring_(21.36,.24);ticks(21.40,21.68,22,30,.13)
for i,x in enumerate((21.70,21.84,22.0,22.18,22.38)):tick(x,.26,-3-i)
thud(22.64,.5,-7);ding(22.64,.16,-8);f(whoosh(.35,0,4000),23.14,.3,0,.2)
f(whoosh(1.8,-10,1400),23.8,.16,0,.5);step(24.1,.12,-7,.2)
paper(26.45,.3);paper(26.80,.2,2)
for x in(27.50,27.73):f(fx('k:glass_001.wav',-14,None,2500),x,.45,0,.3);thud(x,.3,3)
whip(28.02,.4,.3);walk(28.08,28.68,.2,.3,-8);thud(28.78,.7,-5);spring_(28.79,.36);ticks(28.88,29.34,16,26,.13);thud(29.41,.42,-4);ding(29.41,.26,-8)
whip(29.73,-.4,.3);walk(29.81,30.76,.25,.3,-8);spring_(30.79,.26);thud(30.93,.42,-4);ding(30.93,.26,-8)
f(whoosh(.3,2,4500),31.80,.24,-.2,.2);f(fx('Effects/pop.ogg',-5),32.12,.22,-.2,.2);f(whoosh(.28,1,4500),32.95,.3,0,.2);thud(33.22,.75,-3);spring_(33.24,.34);f(fx('Effects/pop.ogg',-9),33.24,.3,0,.2);ticks(33.34,33.75,18,8,.12)
whip(34.42,-.4,.3);walk(34.5,35.45,.165,.26,-3);f(fx('Effects/pop.ogg',2),35.79,.2,-.2,.2);f(fx('Effects/pop.ogg',5),36.42,.16,-.2,.2)
f(fx('Effects/pop.ogg',4),36.74,.2,0,.2);f(fx('Items/Toys/sitcom_laugh2.ogg',5,350,5200,z=.95,fade=.35),36.70,.13,.1,.2);whip(37.36,.4,.16);f(fx('Effects/pop.ogg',7),37.44,.2,.2,.2);walk(37.42,38.25,.09,.2,-2);f(whoosh(.8,-1,3500),37.46,.3,.2,.3)
whip(38.3,-.4,.3);crick(38.45,45.2,.025);walk(38.48,39.95,.427,.18,-8,-.2);walk(40.06,41.65,.369,.28,-6);walk(41.72,42.2,.39,.2,-6);f(fx('k:glass_001.wav',-12,None,3000),40.06,.16,.3,.4)
f(swell(1.2,'p:susCymb1-cresc-Median*'),42.3,.18,0,.4);f(whoosh(.3,0,4000),43.44,.26,0,.2);shim(43.9,.06,1)
step(45.42,.2,-6,-.3);step(45.6,.16,-5,-.3,1);f(fx('Effects/quick_exhale.ogg',4),46.12,.13,-.2,.2);shim(46.85,.07,1);shim(48.1,.10,3)
whip(48.8,.4,.28);walk(48.86,49.58,.155,.26,-4);crick(48.9,50.8,.025);[tick(x,.12,-6) for x in(49.8,50.3,50.8)]
f(whoosh(.9,-5,2600),50.92,.2,0,.4)
for i,x in enumerate((50.98,51.12,51.24)):f(fx('k:glass_003.wav',12+i*2,2500),x,.05,.5,.5)
walk(51.24,51.98,.14,.26,-3);whip(52.0,0,.3);thud(52.30,.6,-3);spring_(52.31,.3);ticks(52.45,53.58,8,30,.17);f(swell(1.1,'p:susCymb1-cresc-Median*'),52.42,.26,0,.4)
ding(53.62,.30,4);thud(53.60,.28,-3);[f(fx('Effects/pop.ogg',i%6),53.67+i*.055,.10*(1-i*.07),(-1)**i*.5,.25) for i in range(11)];shim(54.25,.12,1)
whip(54.4,.4,.12);f(whoosh(.8,1,5000),54.75,.10,0,.4);shim(54.6,.10,3);walk(55.27,55.7,.14,.24,-3);thud(55.72,.36,1);paper(55.74,.14,-3)
f(fx('Effects/quick_exhale.ogg',2),58.0,.10,0,.2);f(whoosh(.7,-6,2600),58.0,.3,0,.5);shim(58.2,.08,1);f(hb,58.8,.5,0,.1);f(hb,59.02,.3,0,.1)
whip(59.9,-.4,.32);walk(59.95,61.55,.1745,.28,-3);f(swell(1.6,'p:susCymb1-cresc-Median*'),60.35,.26,0,.4)
f(whoosh(.3,3,5200),61.68,.28,0,.2);thud(61.95,.5,-2);f(fx('Effects/quick_exhale.ogg',4),62.08,.14,0,.2)
step(62.80,.26,-7);thud(63.12,.28,-2);step(63.28,.24,-7,-.2,2)
f(whoosh(.34,1,5200),64.74,.44,0,.2);thud(65.0,.5,-8);f(fx('k:switch_002.wav',-12),65.0,.4,0,.35)
f(whoosh(2.0,-9,1700),66.05,.20,.1,.5);step(67.52,.22,-6,-.1);step(67.80,.24,-7,-.15,2)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);final(v,room(M,wet=.55),room(F,1.0,.24,.5),D,'audio/mix.wav',f_under=15.5)

    # the first act is the first film's own sound, sample for sample, crossfaded under the whip at 15.6
    o,_=sf.read('../mizan/audio/mix.wav');x,_=sf.read('audio/mix.wav');a,b=int(15.50*SR),int(15.64*SR)
    r=lambda z:np.sqrt((z[int(1*SR):a]**2).mean());print('first act, old/new level dB %.2f'%(20*np.log10(r(o)/r(x))))
    w=np.linspace(0,1,b-a)[:,None] if x.ndim>1 else np.linspace(0,1,b-a);x[a:b]=o[a:b]*(1-w)+x[a:b]*w;x[:a]=o[:a];sf.write('audio/mix.wav',x,SR,subtype=sf.info('../mizan/audio/mix.wav').subtype)
