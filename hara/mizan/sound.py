import studio
studio.E8=60/98/2
studio.MEL=[76,0,0,72, 74,72,69,0, 71,0,0,68, 71,74,72,0, 69,0,72,77, 0,76,74,0, 76,0,71,68, 69,0,69,0]
studio.BASS=[(45,40),(40,44),(41,38),(40,45)];studio.CH=[(60,64,69),(59,64,68),(57,62,65),(59,64,68)]
import os
from studio import *
E8=studio.E8;STORY_END=float(os.environ.get('END','15.66'))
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
held(M,'vsus',[72,76,81],14.62,15.8,.5,.09,fade=.3);arp(M,[60,64,69,72,76,81,84],14.70,.05,g=.32)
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
if STORY_END<16:f(swell(.5),15.35,.2,0,.4)
v,_=sf.read('audio/voice.wav')
if __name__=='__main__':
    n=int(D*SR);v=v[:n].copy();q=int(.05*SR);v[-q:]*=np.linspace(1,0,q)
    v=flt(v,85);v=v/np.abs(v).max();v=np.tanh(v*1.7)/np.tanh(1.7);final(v,room(M,wet=.55),room(F,1.0,.24,.5),D,'audio/mix.wav',f_under=15.5)
