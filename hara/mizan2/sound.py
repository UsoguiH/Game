import studio
studio.E8=60/98/2
studio.MEL=[76,0,0,72, 74,72,69,0, 71,0,0,68, 71,74,72,0, 69,0,72,77, 0,76,74,0, 76,0,71,68, 69,0,69,0]
studio.BASS=[(45,40),(40,44),(41,38),(40,45)];studio.CH=[(60,64,69),(59,64,68),(57,62,65),(59,64,68)]
import os
from studio import *
E8=studio.E8;STORY_END=float(os.environ.get('END','80.3'))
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
# the condition
held(M,'ctrem',[40,45],15.8,19.2,.35,.13,fade=.3);sneaky(M,G(15.75),16.9,lead=0,comp=.6,bottom=.9)
for i,(x,m) in enumerate(((17.1,76),(17.7,72),(18.3,69))):play(M,'glock',m,R(x),.45,None,.16,.7,.002)
arp(M,[57,60,64,69,72,76,81,84,88],19.42,.16,g=.26);held(M,'vsus',[64,69,72],19.3,21.7,.5,.11,fade=.4);held(M,'csus',[45,52],19.3,21.7,.5,.13,fade=.4)
# ريما
sneaky(M,G(21.9),25.3,counter=.7,perco=1.1);arp(M,[60,64,67,72,76,79,84],24.68,.04,g=.32)
sneaky(M,G(25.4),26.6,lead=.6,comp=.8,perco=.6)
held(M,'vtrem',[69,72],26.6,28.8,.4,.09,fade=.05);held(M,'ctrem',[40,41],26.6,28.8,.4,.14,fade=.05);held(M,'vatrem',[63,64],27.4,28.8,.4,.09,fade=.05)
stab(28.86,(38,44,50,56),.55);held(M,'vtrem',[80,81],29.42,29.9,.4,.09,fade=.1)
sneaky(M,G(30.0),34.2,lead=.8,comp=.9,counter=.4,perco=.9)
def wah(t):play(M,'tuba',45,R(t),.8,None,.42,.3,0);play(M,'tuba',40,R(t+.26),.8,None,.46,.3,0);play(M,'tbn',52,R(t),.7,None,.24,.3,0);play(M,'tbn',47,R(t+.26),.7,None,.26,.3,0)
wah(34.28);sneaky(M,G(34.95),36.1,lead=.9,comp=.9,counter=.6,perco=1);wah(36.12)
held(M,'csus',[45,52],36.8,38.6,.45,.13,fade=.4);play(M,'harp',57,R(36.9),.5,None,.2);play(M,'harp',64,R(37.4),.5,None,.2)
sneaky(M,G(38.65),41.5,lead=1,counter=.8,perco=1.4);sneaky(M,G(41.55),43.1,lead=.6,comp=1.2,perco=1.4,bars=2)
held(M,'csus',[45,52],43.2,47.6,.45,.13,.5,.5);held(M,'vsus',[60,64],43.2,47.6,.4,.07,.5,.5)
for x,m in((43.35,76),(43.95,72),(44.5,69)):play(M,'flute',m,R(x),.5,.6,.22)
lull(45.3,47.6,g=.7)
# night plan
held(M,'ctrem',[40,41],47.8,49.3,.35,.12,fade=.3);sneaky(M,G(48.9),49.5,lead=0,bottom=1)
stab(49.6,(45,52,57,64),.5);sneaky(M,G(49.9),51.2,lead=.8,comp=.9,perco=1)
sneaky(M,G(51.3),54.1,lead=.75,comp=.6,bottom=1.2,counter=.9,perco=1.1);held(M,'ctrem',[33,40],51.3,54.1,.35,.10,fade=.2)
held(M,'vtrem',[71,72],54.3,56.4,.35,.08,fade=.3);held(M,'csus',[41,48],54.9,57.1,.45,.12,.5,.3);stab(57.22,(41,48,53,60),.42)
sneaky(M,G(57.9),59.3,lead=0,comp=.7,bottom=.7)
lull(59.6,61.2,g=.62,pad=.5);held(M,'csus',[41,48],61.3,62.6,.4,.10,fade=.4)
lull(62.75,65.3,g=.95,pad=.9,flute=.8)
# morning
sneaky(M,G(65.45),67.4,lead=.9,counter=.8,perco=1.1);arp(M,[60,64,67,72,76],65.35,.06,g=.28)
held(M,'vtrem',[69,72,76],67.45,69.28,.4,.10,fade=.04);held(M,'ctrem',[45,52],67.45,69.28,.4,.13,fade=.04)
k=0;t=G(67.7)
while t<R(69.25):play(M,'glock',[72,76,79,84,88,91][k%6],t,.5,None,.10+.012*k);play(M,'cpz',[45,48,52,55][k%4],t,.6,None,.3);t+=E8/2;k+=1
stab(69.3,(48,52,55,60),.55);arp(M,[60,64,67,72,76,79,84,88,91],69.3,.035,g=.42);held(M,'vsus',[72,76,79,84],69.3,72.5,.6,.10,fade=.4);held(M,'csus',[48,55],69.3,72.5,.5,.14,fade=.4)
lull(70.0,72.4,g=1.1,flute=1);M.add(perc('Tamb1-Hit*') if 0 else perc('Triangle6-HitM*'),R(69.32),.05,-.4,.4)
lull(72.75,75.6,g=.68,pad=.8);lull(75.75,76.9,g=.7,pad=.5,k=24)
# the last weighing: only a heart
heart(77.2,78.8,.72,.42);held(M,'csus',[33,40],77.0,78.9,.4,.10,.5,.3)
M.add(perc('gongHit_f.wav'),R(78.97),.24,0,.6);play(M,'tuba',33,R(78.97),.8,None,.4,.4,0);M.add(perc('Timpani/Timpani1_Hit*'),R(78.97),.4,0,.5)
play(M,'glock',84,Real(R(79.42)),.45,None,.16,.9,.002)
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
whip(15.66,.4,.3);f(fx('Effects/pop.ogg',-4),16.25,.14,.1,.2);f(fx('k:switch_002.wav',-9),16.95,.4,0,.3)
shim(19.4,.14,2);f(whoosh(1.3,2,6000),19.5,.24,0,.5);[tick(x,.13,2) for x in np.arange(19.6,21.2,.16)];ding(21.2,.2,2)
whip(21.85,-.4,.3);walk(21.95,23.3,.262,.2);f(fx('Effects/pop.ogg',3),22.18,.26,0,.2);f(fx('Effects/pop.ogg',6),23.0,.2,0,.2)
whip(23.35,.4,.3);f(fx('Effects/pop.ogg',-1),24.43,.22,-.3,.2);ding(24.7,.24,7)
step(25.55,.3);thud(25.95,.42,-1);spring_(25.96,.24);ticks(26.05,27.8,12,30,.13);f(whoosh(.6,-3,3000),26.65,.24,.4,.3)
for i,x in enumerate((27.92,28.06,28.22,28.40,28.60)):tick(x,.26,-3-i)
thud(28.86,.5,-7);ding(28.86,.16,-8);f(whoosh(.35,0,4000),29.36,.3,0,.2)
paper(30.0,.3);paper(30.35,.2,2)
for x in(31.05,31.28):f(fx('k:glass_001.wav',-14,None,2500),x,.45,0,.3);thud(x,.3,3)
whip(31.45,.4,.3);walk(31.6,32.2,.2,.3,-8);thud(32.32,.7,-5);spring_(32.33,.36);ticks(32.45,34.2,12,28,.13);f(fx('Effects/quick_exhale.ogg',4),33.35,.14,.2,.2);thud(34.28,.42,-4);ding(34.28,.26,-8)
whip(34.92,-.4,.3);walk(35.0,35.95,.25,.3,-8);spring_(35.98,.26);thud(36.12,.42,-4);ding(36.12,.26,-8)
whip(38.6,-.4,.3);walk(38.7,40.0,.165,.26,-3);f(fx('Effects/pop.ogg',2),40.29,.2,-.2,.2);f(fx('Effects/pop.ogg',5),40.92,.16,-.2,.2)
f(fx('Items/Toys/sitcom_laugh2.ogg',5,350,5200,z=.95,fade=.35),41.56,.13,.1,.2);whip(42.2,.4,.34);walk(42.25,43.1,.09,.2,-2);f(whoosh(.8,-1,3500),42.3,.3,.2,.3)
f(whoosh(1.6,-10,1400),43.5,.2,0,.5)
walk(45.15,46.4,.39,.16,-7,-.2);f(whoosh(.4,4,4000),46.5,.10,0,.2);paper(46.92,.34);paper(47.38,.36,3)
crick(47.8,49.1);f(whoosh(.4,-1,4000),49.30,.34,.2,.2);thud(49.6,.7,-3)
for i in range(6):f(fx('k:glass_00%d.wav'%(1+i%3),-3+i*2),49.6+i*.05,.30*(1-i*.1),(-1)**i*.4,.35)
f(fx('Effects/fence_rattle1.ogg',2,None,5500,z=.5,fade=.3),49.62,.22,0,.3);f(fx('k:glass_002.wav',-9),50.45,.34,0,.3);thud(50.98,.3,0)
whip(51.25,-.4,.3);crick(51.4,56.2,.025);walk(51.4,52.6,.35,.18,-8,-.2);walk(52.7,54.1,.314,.28,-6);walk(54.15,54.7,.39,.2,-6);f(fx('k:glass_001.wav',-12,None,3000),52.7,.16,.3,.4)
f(swell(1.2,'p:susCymb1-cresc-Median*'),55.2,.18,0,.4);walk(56.4,57.1,.35,.2,-4);f(whoosh(.3,0,4000),57.12,.26,0,.2)
f(whoosh(.25,3,5000),57.95,.28,-.3,.15);f(fx('k:glass_001.wav',-10,None,3000),58.06,.2,-.3,.3);paper(59.7,.34,1);f(whoosh(.2,4,4500),59.68,.14,.2,.1)
shim(60.5,.06,1);walk(62.75,64.0,.436,.16,-6,.1);walk(62.9,64.0,.436,.12,-3,-.1);f(hb,64.4,.5,0,.1);f(hb,64.62,.32,0,.1);crick(62.8,65.2,.02)
f(whoosh(.9,-5,2600),65.4,.24,0,.4)
for i,x in enumerate((65.45,65.6,65.72)):f(fx('k:glass_003.wav',12+i*2,2500),x,.05,.5,.5)
walk(65.8,66.7,.155,.26,-3);whip(66.72,0,.3);thud(67.02,.6,-3);spring_(67.03,.3);ticks(67.5,69.24,8,30,.17);f(swell(1.5,'p:susCymb1-cresc-Median*'),67.8,.34,0,.4)
ding(69.3,.5,7);thud(69.3,.5,-3);[f(fx('Effects/pop.ogg',i%6),69.31+i*.055,.22*(1-i*.07),(-1)**i*.5,.25) for i in range(11)];shim(69.36,.16,1)
whip(70.66,.4,.3);f(whoosh(1.1,1,5000),70.7,.15,0,.4);shim(70.8,.12,3);[f(fx('Effects/pop.ogg',3+i%5),70.7+i*.09,.10,(-1)**i*.5,.25) for i in range(8)]
f(fx('Effects/quick_exhale.ogg',4),71.9,.16,0,.2)
walk(75.65,76.3,.2,.2,-4,-.2);f(fx('Effects/quick_exhale.ogg',2),76.42,.12,0,.2)
step(77.36,.3,-7);thud(77.78,.34,-4);spring_(77.79,.16)
for i,x in enumerate((78.02,78.16,78.30,78.44,78.58,78.72,78.86)):tick(x,.24,-2-i*.6)
thud(78.97,.6,-7);ding(78.97,.2,-13)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);final(v,room(M,wet=.55),room(F,1.0,.24,.5),D,'audio/mix.wav',f_under=15.5)
