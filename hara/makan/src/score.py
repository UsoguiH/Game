SAD=[76,0,0,79, 0,0,78,0, 0,74,0,0, 71,0,0,0, 72,0,0,76, 0,0,74,0, 0,71,0,0, 66,0,0,0]
SCH=[(40,52,59),(40,52,59),(38,50,57),(35,47,54),(36,48,55),(43,50,55),(45,52,60),(35,47,54)]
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
# ================= SCORE
st('ctrem',[40,47],.0,.84,.12,.1);st('vtrem',[71,76],.2,.84,.05,.1);stab(.86,(40,47,52,59),.30);st('vtrem',[75,76],1.02,2.0,.07,.15);xr(1.10,(83,82,79),.12,.18)
snk(2.05,6.9,lead=.75,comp=.85,counter=.9,perco=.8);st('csus',[40,47],2.0,7.2,.10,.6);rarp(5.6,7.34,(52,59,64,67,71,76,79,83,88),.75)
arp(M,[67,71,74,79,83],7.38,.06,g=.30);hap(7.6,13.3,lead=.9,comp=1,counter=.8,perco=.8);wh(9.4,13.2,.05,8);drops(12.4,(95,91,86,83),.09,.20)
# me
hap(13.4,15.4,lead=.8,comp=1.1,counter=.6,perco=1.3);wah(15.62,(59,58,57,55),.24,.24);lull(17.0,18.9,.8,pad=.6);st('csus',[40,47],18.9,20.6,.10,.2);st('ctrem',[40,41],19.6,20.62,.08,.1);stab(20.62,(40,47,52,59),.20)
st('vsus',[64,67],21.0,23.9,.05,.5);[play(M,'glock',m,R(t),.42,None,.13,.9,.002) for t,m in((21.4,83),(21.9,79),(22.9,78),(23.4,76))];rarp(23.6,24.92,(52,59,64,67,71,76,79,83),.8);arp(M,[64,67,71,76,79,83,88,91],24.92,.045,g=.32)
# not my bed
cold(25.4,26.3,.8);snk(26.4,31.4,lead=.8,comp=1,counter=.9,perco=.6);wah(29.1,(56,57,56),.2,.18);st('vtrem',[75,76],30.6,32.5,.06,.6);st('ctrem',[40,41],31.5,32.52,.10,.3);stab(32.54,(39,45,51,57),.36);run(33.0,33.9,.9)
# the best hour
arp(M,[67,71,74,79,83,86],33.92,.045,g=.32);hap(34.0,37.0,lead=1.15,comp=1.1,counter=1,perco=1.3);clapm(34.0,37.0,.10);wh(34.0,39.3,.08);hap(37.0,39.3,lead=1,comp=1.1,counter=.9,perco=1.2);drops(38.62,(83,86,91),.08,.22);hap(39.4,42.2,lead=.6,comp=1,counter=.6,perco=1)
# so quiet
cold(43.3,45.6,.8);cold(45.8,49.1,.9,8);st('csus',[40,47],46.7,49.2,.05,.8)
snk(49.3,51.8,lead=.3,comp=.8,counter=0,perco=.3);drops(50.6,(79,83),.12,.20);play(M,'clar',76,R(53.05),.45,.3,.20);play(M,'clar',75,R(53.32),.45,.4,.20);snk(53.6,56.1,lead=0,comp=.8,counter=.7,perco=.3);wah(55.5,(55,54,52),.22,.16)
sad(56.4,62.3,.85,flute=.7);st('csus',[40,47],57.9,62.4,.07,.6)
# through the window
lull(62.5,64.8,.8,pad=.6);arp(M,[55,59,62,67,71,74,79,83],64.75,.05,g=.30);hap(64.95,68.7,lead=1,comp=1.05,counter=1,perco=1);clapm(66.4,68.7,.06);lull(68.75,70.3,1.1,pad=.8,flute=.7,slow=1.05);hap(70.36,71.8,lead=1.1,comp=1.1,counter=1,perco=1.4);clapm(70.36,71.8,.08);lull(71.9,74.4,1.15,pad=1.1,flute=.8,slow=1.1)
sad(74.6,79.7,.95,flute=.8);st('vsus',[64,67,71],75.6,79.7,.06,.7);st('csus',[40,47],74.6,79.8,.09,.5)
# home
run(79.85,82.3,.68);st('ctrem',[40,47],80.9,82.5,.08,.2);arp(M,[59,62,67,71,74,79],82.55,.05,g=.28);wah(83.95,(62,59),.2,.20)
snk(85.0,86.6,lead=.7,comp=1,counter=.8,perco=.7);lull(86.8,89.6,.75,slow=1.3);sad(89.65,95.1,.9,flute=.8);st('vsus',[64,67],92.3,95.2,.06,.7)
lull(95.25,99.2,1.1,pad=1,flute=.7,slow=1.1);arp(M,[67,71,74,79,83,86],99.36,.045,g=.32);lull(100.4,102.2,.9,pad=.7,slow=1.15)
st('csus',[40,47],102.3,103.6,.12,.15);st('ctrem',[40,41],102.3,102.95,.09,.05);stab(102.95,(40,47,52,59),.24);st('csus',[43,50],103.8,107.0,.12,.4);st('vsus',[67,71,74],104.4,107.0,.07,.8);[play(M,'glock',m,R(103.95+i*.25),.45,None,.12,.8,.002) for i,m in enumerate((74,79,83,86,83,79,83,86,91))]
arp(M,[55,59,62,67,71,74,79,83,86,91],107.02,.04,g=.36);rarp(107.6,108.95,(55,62,67,71,74,79,83,86,91),.85)
# my own bed
lull(109.0,110.3,.9,slow=1.2);hap(110.5,114.7,lead=.9,comp=1,counter=.8,perco=.9);[play(M,'bsn',m,R(t),.6,.5,.28) for t,m in((110.7,43),(112.1,43),(113.5,43))];hap(114.85,115.6,lead=1,comp=1.1,perco=1.4);lull(115.7,118.3,1.3,pad=1.3,flute=1,slow=1.05)
eid(118.45,122.4,1.1,.11);wh(118.5,122.4,.07);arp(M,[67,71,74,79,83,86],122.35,.06,g=.24)
# goodnight
lull(123.0,128.4,1.0,pad=.7,slow=1.3);lull(128.6,133.0,.62,slow=1.5,k=8);st('csus',[43,50],128.6,133.0,.05,.8)
[play(M,'glock',m,R(t),.42,None,.13,.9,.002) for t,m in((134.0,83),(134.9,79),(135.7,78),(136.2,75))];st('csus',[40,47],133.9,136.5,.05,.5)
xr(136.62,(76,88),.05,.24);st('vtrem',[75,76],136.7,138.9,.09,.02);st('ctrem',[40,41],137.0,138.9,.11,.02);run(137.75,138.9,1.1);xr(137.9,tuple(range(71,84)),.075,.18)
