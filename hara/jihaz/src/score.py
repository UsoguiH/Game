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
# the woman's lullaby sits on G and D, the man's on E and B: only open fifths under them
low=lambda a,z,g=.08,f=.6:st('csus',[43,50],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[40,47],a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
low(.0,6.2,.10,.3);st('vtrem',[79,81],1.4,2.5,.03,.5);bell((.10,86),(2.4,79),(3.55,74),(4.95,82));st('ctrem',[43,44],4.7,6.05,.07,.4)
# my brother
hap(6.15,8.4,lead=.8,comp=1,counter=.8,perco=.9);drops(7.36,(83,86,91),.08,.16);lull(8.45,10.45,.8,pad=.5);st('ctrem',[40,41],10.5,11.75,.09,.15);wah(11.0,(56,55),.24,.14);hap(11.85,16.3,lead=.6,comp=.95,counter=.7,perco=.7);snk(16.4,18.6,lead=.4,comp=.8,counter=.6,perco=.4)
# the first night
cold(18.75,21.4,.9);lowm(18.8,21.5,.07);xr(21.56,(83,82),.09,.10);low(21.9,29.8,.075);st('vsus',[74,79],23.0,29.7,.035,1.2);run(29.9,31.65,.75);lowm(31.7,33.8,.07);cold(31.9,33.6,.8,8);low(33.85,35.4,.06,.2);bell((35.75,71))
# the second night
cold(36.35,37.8,.9,4);st('ctrem',[43,50],36.4,41.9,.06,.8);low(37.9,41.95,.08);st('vtrem',[75,76],42.75,44.3,.06,.5);st('ctrem',[40,41],44.3,46.6,.055,.6);st('ctrem',[40,41],46.6,47.3,.13,.1);stab(46.90,(40,46,52,58),.13);run(47.35,48.0,.6);lull(48.2,49.6,.8,pad=.5)
# the third
cold(49.8,52.2,1.,8);lowm(49.8,52.2,.08,.3);st('vtrem',[71,72],50.9,52.3,.05,.5);run(52.3,53.3,.75);stab(54.05,(39,45,51,57),.18);cold(54.6,56.9,.8,16);lull(55.5,56.8,.5);st('ctrem',[40,41],57.05,61.2,.09,.6);snk(57.6,61.2,lead=.35,comp=.7,counter=.5,perco=.3);st('vtrem',[75,76],59.2,61.3,.05,.8)
# the fourth
stab(61.44,(40,47,52,59),.20);cold(61.5,62.9,1.);snk(63.0,66.4,lead=.5,comp=.8,counter=.6,perco=.35);low(66.5,71.0,.09);st('ctrem',[43,44],67.6,70.0,.07,.8);st('vtrem',[82,83],69.0,70.0,.05,.3)
arp(M,[55,62,67,70,74,79,82],71.52,.05,g=.30);st('vsus',[67,70,74],71.05,78.0,.075,.6);low(71.0,78.0,.10);bell((72.3,86),(73.7,82),(75.0,79),(76.4,74))
sad(78.1,82.2,.85,flute=.5);st('vsus',[64,67,71],78.2,82.3,.06,.8);sad(82.35,88.2,.75,flute=.6,k=4);st('csus',[40,47],82.4,88.3,.09,.5);st('vsus',[64,71],85.4,88.3,.06,.8)
# the secret
arp(M,[59,64,67,71,76],88.42,.06,g=.28);wah(89.55,(59,58,57,55),.20,.16);stab(90.42,(39,45,51,57),.28);sad(91.6,96.8,.95,flute=.8);st('vsus',[64,67],93.8,96.9,.06,.7)
lull(97.0,99.0,.8,slow=1.3);sad(99.1,101.1,.8,flute=.7);st('vsus',[64,67,71],99.9,103.3,.065,.7)
sad(101.3,106.3,.7,flute=0,k=8);st('csus',[43,50],101.3,106.5,.08,.6)
st('vsus',[62,67,71],107.75,111.9,.05,.9);[play(M,'harp',m,R(t),.36,None,.24,.7,.002) for t,m in((109.6,55),(109.9,62),(110.35,67),(110.9,71))]
arp(M,[55,59,62,67,71,74,79,83,86,91],112.0,.06,g=.32);lull(112.2,116.0,1.15,pad=1.2,flute=.9,slow=1.15);drops(114.5,(91,86,83,79),.08,.28)
hap(116.2,119.3,lead=.6,comp=1,counter=.8,perco=.8);arp(M,[67,71,74,79,83,86],118.4,.07,g=.24)
# a week later
cold(119.8,122.4,.8);lowm(120.6,123.4,.05,.6);lowm(124.4,133.3,.085,1.0);bell((127.5,71),(129.4,76));st('ctrem',[40,41],130.6,133.3,.07,.8);st('vtrem',[75,76],131.6,133.35,.05,.5)
stab(133.42,(40,46,52,58),.26);lowm(133.5,138.7,.10,.2);st('ctrem',[40,41],134.0,138.7,.10,.8);st('vtrem',[82,83],135.2,138.7,.065,1.6);xr(135.1,(88,87),.07,.14)
