import studio
studio.E8=60/96/2
studio.MEL=[67,0,71,74, 0,72,71,0, 69,0,67,66, 0,64,66,0, 67,0,71,74, 0,76,74,0, 72,71,69,66, 0,62,66,0]
studio.BASS=[(43,38),(40,35),(36,43),(38,45)];studio.CH=[(59,62,67),(55,59,64),(60,64,67),(57,62,66)]
from studio import *
E8=studio.E8;STORY_END=105.16
R,D=warp(STORY_END);M=Bus(D);F=Bus(D);G=lambda t:Real(round(R(t)/E8)*E8)
sneaky,held,arp=[onstory(q,R) for q in(sneaky,held,arp)]
def stab(t,ms=(38,45,51,56),g=1):
    t=R(t)
    for m in ms:play(M,'tbn',m,t,.9,None,.34*g,.4,0)
    play(M,'tuba',ms[0],t,.9,None,.45*g,.3,0);M.add(perc('Timpani/Timpani1_Hit*'),t,.5*g,0,.4);M.add(perc('BDrumNewhit_v5_rr1*'),t,.6*g,0,.3)
# the "door is open" lullaby: music box (glock) + harp, used for mum now and mum in twenty years
LUL=[76,0,74,72, 74,0,67,0, 72,0,71,69, 71,0,0,0, 69,0,71,72, 74,0,79,0, 77,76,74,72, 74,0,0,0]
LCH=[(48,55,64),(43,50,59),(45,52,60),(43,50,59),(41,48,57),(43,50,59),(41,48,57),(43,50,55)]
def lullaby(a,z,lead='glock',g=1.,pad=0,flute=0):
    t=G(a);k=0
    while t<R(z):
        m=LUL[k%32]
        if m:play(M,lead,m,t,.55,None,.22*g,.6,.002);play(M,'harp',m-12,t,.5,None,.24*g,.5,.002)
        if flute and m:play(M,'flute',m,t,.5,None,.16*g*flute)
        if k%4==0:
            ch=LCH[(k//4)%8];[play(M,'harp',q,t+i*.06,.45,None,.18*g) for i,q in enumerate(ch)];play(M,'bass',ch[0]-12,t,.6,None,.45*g)
        t+=E8;k+=1
    if pad:held(M,'vsus',[64,67,71],a,z,.45,.08*pad,fade=.4);held(M,'csus',[48,55],a,z,.45,.12*pad,fade=.4)
# ================= MUSIC
arp(M,[55,59,62,67,71,74,79],0,.05,g=.36);sneaky(M,G(.5),5.5,counter=.6,perco=1)
stab(5.64,(43,50,55,59),.5);arp(M,[67,71,74,79,83],6.0,.06,g=.3);held(M,'vsus',[71,74,79],6.6,9.0,.5,.12,fade=.4)
sneaky(M,G(9.07),17.0,lead=.9,counter=.7,perco=1);held(M,'vtrem',[70,73],16.9,17.3,.4,.08,fade=.05)
sneaky(M,G(17.3),19.4,lead=.7,comp=.7,bottom=.8)
held(M,'ctrem',[38,39],19.5,24.6,.35,.14,fade=.2);held(M,'vatrem',[62,63],21.0,24.6,.35,.08,fade=.2);stab(23.84,(38,44,50,57),.8)
lullaby(25.1,29.9,g=.9,pad=.8)
sneaky(M,G(30.0),39.7,lead=.85,counter=.6,perco=.8)
k=0;t=G(36.95)
while t<R(39.6):play(M,'glock',[79,83,86,91][k%4],t,.5,None,.14);t+=E8;k+=1
sneaky(M,G(39.85),45.6,lead=.8,comp=.8,perco=1)
held(M,'vtrem',[67,71,74],45.8,48.5,.3,.10,fade=.1);held(M,'ctrem',[43,50],45.8,48.5,.3,.12,fade=.1);arp(M,[55,59,62,67,71,74,79,83,86],47.06,.07,g=.36)
held(M,'csus',[40,47],48.6,60.8,.45,.12,.5,.4);held(M,'vsus',[64,71],48.7,58.8,.45,.07,.5,.4)
k=0;t=G(49.0)
while t<R(58.7):
    m=[76,0,0,79,0,0,77,0,0,76,0,74][k%12]
    if m:play(M,'glock',m,t,.45,None,.16,.7,.002)
    t+=E8;k+=1
stab(58.88,(40,46,52,58),.9);held(M,'vtrem',[75,76],58.9,60.8,.35,.08,fade=.3)
arp(M,[52,56,59,64,68,71,76],60.95,.07,g=.3);held(M,'vsus',[64,68,71],61.0,67.0,.5,.12,fade=.5);held(M,'csus',[40,47,52],61.0,67.0,.5,.15,fade=.5)
for t0,m in((63.98,88),(64.25,91),(65.66,86),(66.44,95)):play(M,'glock',m,R(t0),.5,None,.18,.7,.002)
sneaky(M,G(67.1),70.2,lead=.6,comp=.7,bottom=.8,bars=0)
held(M,'vtrem',[73,74],70.2,71.2,.35,.09,fade=.05);stab(71.25,(38,45,51,56),1.0);held(M,'ctrem',[38,45],71.3,75.6,.35,.15,fade=.2);held(M,'vatrem',[62,63],72.2,75.6,.35,.08,fade=.2)
h=flt(perc('BDrumNewhit_v3_rr1*'),None,110);h/=np.abs(h).max()
for a in np.arange(73.2,78.6,.62):M.add(h,R(a),.45,0,.1);M.add(h,R(a+.2),.28,0,.1)
lullaby(78.8,85.1,g=.75,pad=.7,flute=.8)
held(M,'csus',[36],85.25,86.3,.4,.2,fade=.2);M.add(perc('gongHit_f.wav'),R(85.3),.28,0,.6)
held(M,'vtrem',[74,75],86.4,88.4,.35,.08,fade=.3);M.add(perc('Timpani/Timpani2*'),R(87.4),.4,0,.5)
lullaby(88.5,92.2,lead='flute',g=.85,pad=1.1)
lullaby(92.25,100.3,g=.75,pad=.6)
sneaky(M,G(100.45),103.3,counter=.6,perco=.7);arp(M,[67,71,74,79,83,86],103.3,.06,g=.32);held(M,'vsus',[67,71,74],103.4,105.1,.5,.1,fade=.8)
# ================= EFFECTS
f=lambda x,t,*a:F.add(x,R(t),*a)
st=lambda t,g=.3,pan=0,i=0:f(fx(f'Effects/Footsteps/heelsclack{1+i%5}.ogg',-4,None,2600),t,g,pan,.25)
jingle=lambda t,g=.3:[f(fx('k:glass_001.wav',9+i*2,1500),t+i*.05,g*(1-i*.2),.2,.3) for i in range(3)]
click=lambda t,g=.5:f(fx('k:switch_002.wav',-3),t,g,0,.15)
shimmer=lambda t,g=.12:f(fx('p:BellTree_Stroke3*'),t,g,.2,.5)
shimmer(.2);jingle(1.44,.22);jingle(2.37,.3);f(whoosh(.3,-2),2.3,.3)
click(4.29,.6);f(fx('k:switch_002.wav',-8),4.45,.4,0,.2);f(swell(.6),5.0,.35,0,.4);f(fx('Effects/Footsteps/largethud.ogg',-6),5.64,.7,0,.4)
f(fx('Effects/door_open.ogg',-2,None,5000),6.9,.4,-.3,.3);f(swell(1.4,'p:susCymb1-cresc-Median*'),7.4,.35,0,.4)
jingle(9.9,.25);click(10.38,.5);f(fx('Effects/door_open.ogg',0,None,5000),10.6,.3,.3,.3)
for i in range(3):f(fx('Voice/Human/snore%d.ogg'%(1+i%3),-1,None,4000),11.0+i*.95,.3,.1,.2)
for i in range(14):f(fx('Effects/pop.ogg',2+i%5),13.9+i*.24,.18,(-1)**i*.5,.2)
f(fx('Items/Toys/sitcom_laugh.ogg',3,300,5000,z=1.0,fade=.4),15.3,.12,0,.2);f(fx('k:question_002.wav'),15.06,.2,0,.2)
for i in range(9):st(17.3+i*.22,.3,.2,i)
f(fx('Effects/door_close.ogg',0,None,5000),18.9,.4,.3,.3)
f(whoosh(.5,-6,1500),21.7,.3,.3,.4);f(fx('Effects/door_close.ogg',-6,None,3000),22.95,.55,-.3,.5);f(fx('Effects/Footsteps/largethud.ogg',-5),23.84,.6,0,.4)
f(fx('Effects/door_open.ogg',0,None,6000),27.8,.3,-.3,.3)
for i in range(12):st(30.0+i*.22,.22,-.2,i)
f(fx('Effects/quick_exhale.ogg',-4),36.2,.2,.3,.2)
for i in range(9):st(39.85+i*.22,.24,-.2,i)
shimmer(42.0,.18);jingle(42.79,.28);f(fx('k:pluck_001.wav',3),44.17,.3,0,.2);jingle(44.3,.22)
jingle(45.9,.25);f(fx('k:switch_002.wav',-6),46.5,.6,0,.15);click(47.06,.8);f(fx('Effects/door_open.ogg',-3,None,5000),47.3,.5,-.2,.4);f(whoosh(1.0,-8,2000),47.5,.5,0,.5);f(swell(1.1,'p:susCymb1-cresc-Median*'),47.3,.4,0,.5)
for i in range(6):st(48.8+i*.25,.22,-.2,i)
f(fx('p:BellTree_Stroke2*'),53.5,.14,.2,.5);f(fx('Effects/Footsteps/largethud.ogg',-6),58.88,.7,0,.4)
f(fx('Effects/door_open.ogg',4,None,6000),61.0,.15,.3,.5);f(swell(.9),62.9,.3,0,.4)
for i in range(4):f(fx('k:tick_00%d.wav'%(1+i%2),-6),67.2+i*.6,.2,.4,.4)
for i in range(6):st(73.11+i*.14,.35,-.3,i)
f(fx('k:glass_001.wav',-2),74.42,.35,.6,.5);f(fx('k:glass_001.wav',-5),74.7,.25,.6,.5)
for i in range(6):st(75.8+i*.45,.18,.4,i)
f(fx('Effects/quick_exhale.ogg',3),83.5,.25,0,.2);f(whoosh(.9,-9,1500),86.8,.45,-.3,.5);f(fx('Effects/door_close.ogg',-8,None,2500),87.35,.6,-.3,.5)
f(fx('Effects/rustle1.ogg',0,None,5000),88.6,.25,0,.3)
f(fx('Effects/card_drag.ogg',0,None,6000),94.35,.3,0,.3)
for i in range(8):st(98.2+i*.24,.22,0,i)
shimmer(99.6,.16);jingle(99.9,.2);shimmer(104.2,.15);jingle(104.4,.25)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);final(v,room(M,wet=.55),room(F,1.0,.24,.5),D,'audio/mix.wav')
