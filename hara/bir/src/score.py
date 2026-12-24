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
# ================= SCORE   F major and D minor. The wish is four bells that climb a fourth; his theme is the sad one; the last time the four bells come down
low=lambda a,z,g=.08,f=.6:st('csus',[41,48],a,z,g,f)
lowm=lambda a,z,g=.08,f=.6:st('csus',[38,45],a,z,g,f)
bell=lambda *q:[play(M,'glock',m,R(t),.42,None,.14,.9,.002) for t,m in q]
hp=lambda *q:[play(M,'harp',m,R(t),.38,None,.26,.7,.002) for t,m in q]
wish=lambda t,g=1.,d=.17,ms=(77,82,84,89):[play(M,k,m-o,R(t+i*d),.42,None,.16*g,.8,.002) for i,m in enumerate(ms) for k,o in(('glock',0),('harp',12))]
# the fall
low(.0,2.9,.10,.15);[hp((.05+i*.085,m)) for i,m in enumerate((89,86,84,81,77,74,72,69,65,62))];lowm(1.0,2.9,.10,.3);bell((1.25,81),(1.80,77),(2.30,74));st('vtrem',[74,76],1.9,2.85,.05,.4)
stab(2.90,(41,53,57,60),.20);arp(M,[53,57,60,65,69,72,77,81,84,89],2.92,.05,g=.34);st('vsus',[65,69,72],2.95,4.55,.08,.25);wish(3.55,1.1)
lowm(4.6,8.35,.11,.3);st('vtrem',[74,75],4.7,6.9,.045,.7);bell((4.75,81),(5.35,77),(6.0,74));stab(6.98,(38,45,50,57),.17);hp((7.35,62),(7.62,60),(7.95,57));st('ctrem',[38,39],7.0,8.3,.06,.3)
# full marks, and right after it, him
hap(8.45,10.2,lead=.6,comp=.95,counter=.6,perco=.7);wish(9.80,1.);arp(M,[65,69,72,77,81,84],10.42,.05,g=.28);hap(10.7,14.15,lead=.9,comp=1,counter=.9,perco=1)
hap(14.25,18.35,lead=.45,comp=.8,counter=.5,perco=.5);wah(18.40,(62,60,57,50),.075,.16);stab(18.72,(38,45,50,56),.34);sad(19.35,20.9,.8,flute=.7)
# a new bicycle
wish(21.40,1.1);lull(21.0,23.1,.8,pad=.7);arp(M,[65,69,72,77,81,84,89],23.80,.05,g=.34);hap(23.2,25.35,lead=.9,comp=1,counter=.9,perco=1)
snk(25.45,27.1,lead=.5,comp=.8,counter=.6,perco=.4);lowm(27.15,29.0,.09,.3);wah(27.95,(57,56,53),.26,.13);st('vtrem',[74,75],27.2,28.9,.04,.4)
# the rain
lull(29.05,32.35,.75,pad=.7);wish(30.10,.9);arp(M,[53,60,65,69,72,77,81,84],32.42,.05,g=.34);hap(32.5,34.15,lead=.95,comp=1,counter=.9,perco=1)
lowm(34.2,38.0,.09,.3);snk(34.3,37.9,lead=.35,comp=.7,counter=.7,perco=.3,);st('vtrem',[74,75],35.4,37.9,.04,.7)
st('ctrem',[38,39],38.05,40.5,.07,.4);bell((38.32,74),(38.64,75),(38.96,77));st('vtrem',[81,82],38.9,40.5,.045,.6);stab(39.30,(38,45,51,57),.12)
# beside him
sad(40.65,45.6,.62,flute=0);low(40.6,45.6,.05,.8);st('vtrem',[74,76],45.65,46.9,.04,.5)
lull(46.95,49.0,.7,pad=.6);wish(49.25,.8,.14,(69,74,76,81));arp(M,[57,62,65,69,74,77,81],50.02,.06,g=.24);st('vsus',[62,65,69],49.2,52.4,.05,.6);lowm(49.2,52.4,.06,.6)
# thirty years ago
lull(52.5,54.45,.95,slow=1.05,flute=.5);st('ctrem',[38,39],54.5,55.05,.10,.1);stab(55.05,(33,38,45,50),.26);lowm(55.1,57.0,.10,.2);bell((55.9,69),(56.5,62))
sad(57.0,61.7,.95,flute=.8);st('csus',[38,45],57.0,61.7,.08,.5);wish(59.20,.7,.2,(69,74,76,81));st('vsus',[62,65],59.7,63.9,.055,.7);sad(61.7,63.9,.8,flute=.5,k=16);lowm(61.7,63.9,.08,.4)
arp(M,[53,60,65,69,72,77],63.95,.06,g=.24);lull(64.0,67.45,1.0,pad=1.0,flute=.8,slow=1.15)
# doors
run(67.55,72.4,.62);st('vsus',[65,69],72.5,74.6,.06,.3);hp((72.6,53),(73.1,57),(73.6,60),(74.1,65));lowm(74.65,78.45,.085,.5);bell((75.95,74),(77.2,69))
# the night without a wish
st('csus',[41,48],78.5,84.4,.075,.8);sad(78.6,80.4,.6,flute=0);wish(80.35,.9,.10,(72,77,81,84));wish(80.85,.8,.10,(74,79,82,86));arp(M,[53,60,65,69,72,77,81,84],81.0,.07,g=.24);st('vsus',[65,69,72],80.6,84.4,.075,.8);lull(82.0,84.4,.8,flute=.4)
eid(84.6,89.6,.85,.05);arp(M,[53,57,60,65,69,72,77,81,84,89],89.75,.09,g=.28);lull(89.8,93.35,1.1,pad=1.,flute=.9,slow=1.05);wish(91.7,.7);wish(92.9,.8,.14)
st('vsus',[65,69],93.4,94.6,.05,.2);hap(94.65,97.05,lead=1.,comp=1,counter=1.,perco=1.1);arp(M,[65,69,72,77,81,84],94.98,.045,g=.34)
# and yours?
lull(97.15,102.4,.85,pad=.8,flute=.5,slow=1.35);st('vsus',[62,65],102.45,106.3,.05,.8);hp((102.6,62),(103.2,65),(103.8,69),(104.5,67),(105.1,64),(105.8,62))
lowm(106.35,111.82,.085,.7);st('vtrem',[74,76],107.6,109.2,.035,.7);st('vtrem',[77,79],109.1,111.82,.05,.8);hp((107.75,57),(108.35,62),(108.95,64),(109.5,69),(110.1,74),(110.7,76),(111.2,81));st('ctrem',[38,39],110.2,111.82,.07,.8)
# nothing at all from "your mother" on, until the kitchen
lull(115.75,121.4,.72,slow=1.6);lull(121.5,127.2,.95,pad=.95,flute=.45,slow=1.5,k=16);sad(127.3,130.9,.62,flute=.35);st('vsus',[62,65],127.3,134.0,.05,.8);lowm(129.3,134.0,.07,.8)
wish(131.25,1.25,.36,(89,84,82,77));bell((133.1,74))
