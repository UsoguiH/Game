"""All sound, synthesised. Whooshes, cloth and steps are driven by the animation itself; hits sit on the contact frame."""
import numpy as np,pickle,sys
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve; from scipy.io import wavfile
from util import DATA
SR=48000; NF=388; N=int(NF/24*SR); g=np.random.default_rng(11); H=pickle.load(open(DATA+'/keys.pkl','rb'))[2]
bus={k:np.zeros((N+SR*6,2)) for k in ('dry','amb','music')}; wet=np.zeros((N+SR*6,2))
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),b/(SR/2)],'band',output='sos'),x,axis=0)
def lp(x,a,o=2): return sosfilt(butter(o,a/(SR/2),output='sos'),x,axis=0)
def hp(x,a,o=2): return sosfilt(butter(o,a/(SR/2),'high',output='sos'),x,axis=0)
def noise(n): return g.normal(size=n)
def put(x,f,gain=1.,pan=0.,rev=.25,b='dry'):
    if '-v' in sys.argv and b=='dry': q=x if x.ndim==1 else x[:,0]; a_=max(0,int((360-f)/24*SR)); q=q[a_:a_+SR]*gain; r_=20*np.log10(np.sqrt((q**2).mean())+1e-9) if len(q)>200 else -99; r_>-45 and print('  late sound: start',round(float(f),1),'len',round(len(x)/SR,1),'level',round(float(r_),1))
    i=int(round(f/24*SR)); 
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(wet)-i); bus[b][i:i+n]+=x[:n]*gain; wet[i:i+n]+=x[:n]*gain*rev
def T(s): return np.arange(int(s*SR))/SR
def modes(f0,ratios,dec,s,bright=.8):
    t=T(s); o=np.zeros(len(t))
    for k,r in enumerate(ratios):
        for d in (1,1+g.uniform(.0015,.005)): o+=np.sin(2*np.pi*f0*r*d*t+g.uniform(0,6.3))*np.exp(-t*dec*(1+.35*k))*bright**k
    return o/len(ratios)
def thump(f0,f1,dec,s): t=T(s); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*28))/SR; return np.sin(ph)*np.exp(-t*dec)*np.minimum(1,t/.0015)
def click(a,b,dec,s=.25): t=T(s); return bp(noise(len(t)),a,b)*np.exp(-t*dec)
INH=(1,1.52,2.31,2.94,3.87,4.76,6.1,7.4)
def clash(p,deep=1.,big=1.):
    """steel stopped dead: crack, blade modes, body thump"""
    n=int(3*SR); o=np.zeros(n)
    def add(x,k,d=0): o[d:d+len(x)]+=x[:n-d]*k
    add(click(1800,9000,60),.55); add(click(300,1600,28),.50); add(modes(p,INH,5.5/big**.6,2.6),1.5); add(modes(p*2.63,(1,1.31,1.77,2.4),9,1.6),.55); add(thump(150*deep,48*deep,9/big,1.),.95*big); return np.tanh(o*1.1)
def scrape(p,s): t=T(s); x=bp(noise(len(t)),p,p*1.7)*(.6+.4*np.sin(2*np.pi*(38+30*t/s)*t)); return x*np.sin(np.pi*np.minimum(t/s,1))**.7
def crunch(lo=250,s=.5):
    t=T(s); x=np.zeros(len(t))
    for _ in range(26): i=int(g.beta(1,3)*s*.8*SR); c=click(g.uniform(lo,900),g.uniform(1500,6000),g.uniform(50,160),.08); n=min(len(c),len(x)-i); x[i:i+n]+=c[:n]*g.uniform(.2,1)
    return x
def debris(s,n=40,spread=1.):
    x=np.zeros(int(s*SR))
    for _ in range(n): i=int(min(g.exponential(.3*spread),.9)*(s-.1)*SR); f=g.uniform(1400,5200); t=T(.05); c=np.sin(2*np.pi*f*t)*np.exp(-t*g.uniform(70,220))*g.uniform(.05,.5)**1.5; n_=min(len(c),len(x)-i); x[i:i+n_]+=c[:n_]
    return x
# ---- pitch of every blocked blow: the third is the deepest
for f,(nm,P,d) in sorted(H.items()):
    pan=float(np.clip((P[0]-.3)*.35,-.5,.5)); f=float(f)
    if nm.startswith('blow'):
        p,dp,big,k={'blow1':(430,1.,1.,.62),'blow2':(505,1.1,1.,.62),'blow3':(262,.72,1.9,.92),'blow4':(388,1.,1.05,.64),'blow5':(330,.85,1.35,.78)}[nm]
        put(clash(p,dp,big),f,k,pan,.42); put(scrape(p*5,.13),f+.6,.11,pan,.2); x=modes(p*3.1,(1,1.49,2.2),4,1.6); put(x,f+3.2,.20,pan,.5); put(click(2500,11000,16,.4),f+3.2,.13,pan,.4); put(debris(.9,26),f+3.5,.16,pan)
        if nm=='blow3': put(thump(70,31,2.6,2.2),f,.85,0,.3); put(lp(noise(SR*2)*np.exp(-T(2)*2.4),240),f,.8,0,.5); put(debris(1.6,70),f+4,.22,pan)
    elif nm=='kick': put(thump(170,58,14,.5),f,.8,pan); put(modes(210,(1,2.4,3.9),30,.4),f,.8,pan); put(crunch(),f+.5,.30,pan)
    elif nm=='charge': put(thump(130,46,8,.9),f,.95,pan,.35); put(modes(148,(1,1.42,2.03,2.71,3.6),8,1.4),f,1.3,pan,.4); put(click(300,2200,24,.4),f,.5,pan); put(crunch(),f+1,.3,pan)
    elif nm.startswith('cut'):
        n=int(nm[3]); t=T(.4); put(bp(noise(len(t)),2600+500*n,9000)*np.exp(-t*20)*np.minimum(1,t/.002),f,.62+.09*n,pan,.3); put(modes(820*1.19**(n-1),(1,1.37,2.11,2.9),14,.9),f,1.25+.15*n,pan,.4); put(thump(190,70,18,.4),f,.95,pan); put(crunch(400,.4),f,.70,pan); put(debris(1.1,30+14*n),f+1,.26,pan)
    elif nm=='finish':
        put(thump(95,33,1.55,5.),f,1.25,0,.35); put(lp(noise(SR*5)*np.exp(-T(5)*1.35),170,3),f,2.3,0,.6); put(clash(214,.6,2.4),f,.75,pan,.6); put(click(200,7000,9,1.2),f,.55,0,.6); put(debris(3.2,170,1.5),f+3,.30,pan,.5)
    elif nm=='burst2': put(thump(80,30,2.,3.),f,.70,0,.4); put(hp(lp(noise(SR*3)*np.exp(-T(3)*2),3200),90),f,.42,0,.7); put(debris(3.5,140,1.6),f+4,.24,-.1,.5)
# ---- motion: air pushed by the weapons, cloth and mail, boots
A={k:np.load(DATA+f'/anim_{k}.npz',allow_pickle=True) for k in ('warden','reed')}; tt=np.arange(N)/SR*24
def curve(v): return np.interp(tt,np.arange(len(v))+.5,v)
for k,L,lo,hi,kk in (('warden',1.45,140,900,.95),('reed',1.05,320,1900,.62)):
    a=A[k]; b=list(a['bones']); M=a['M']; W=M[:,b.index('weapon')]; tips=[W[:,:3,3]+W[:,:3,1]*L]+([W[:,:3,3]-W[:,:3,1]*L] if k=='reed' else []); v=np.max([np.linalg.norm(np.diff(p,axis=0),axis=1)*24 for p in tips],0); e=curve(np.clip((v-6)/26,0,1.3)**1.7); n=noise(N); x=lp(bp(n,lo,hi),hi)*e+bp(noise(N),hi,hi*2.6)*np.clip(e-.25,0,2)**1.4*.55; x=np.convolve(x,np.ones(3)/3,'same'); put(x,0,kk*.85,-.15 if k=='warden' else .18,.22)
    pv=M[:,b.index('chest'),:3,3]; ac=np.linalg.norm(np.diff(pv,axis=0),axis=1)*24; e=curve(np.clip(ac/4,0,1.2)); flut=1+.6*np.sin(2*np.pi*13*tt/24+np.sin(tt*.9)*3); put(bp(noise(N),220,1500)*e*flut,0,.12,0,.12)
    if k=='warden':   # mail: many small rings
        j=np.zeros(N); 
        for i in np.where(g.random(N)<e*70/SR)[0]: t=T(.045); c=np.sin(2*np.pi*g.uniform(2400,6800)*t)*np.exp(-t*130)*g.uniform(.1,1); q=min(len(c),N-i); j[i:i+q]+=c[:q]
        put(j,0,.085,-.1,.15)
    for S in 'LR':
        z=M[:,b.index('toe.'+S)][:,2,3]; lo_=z.min()+.012; up=False
        for f in range(1,len(z)):
            if z[f]>lo_+.03: up=True
            if up and z[f]<lo_: up=False; w=1. if k=='warden' else .5; put(thump(120 if k=='warden' else 170,55 if k=='warden' else 85,26,.3),f,.34*w,0,.2); put(crunch(300,.22),f,.16*w,0,.2)
# kneeling, sword planted
put(thump(110,44,10,.8),342,.55,-.15,.4); put(modes(310,INH[:5],10,1.),342,.30,-.15,.5); put(crunch(200,.6),342.5,.30,-.15,.4); put(crunch(200,.5),334,.16,-.1,.3)
# ---- place: wind, stone, creaks
def wind(seed,a,b,sp): r=np.random.default_rng(seed); x=bp(r.normal(size=N),a,b); m=np.interp(np.arange(N)/SR,np.arange(0,40)*sp,r.uniform(.35,1,40)); return x*m
W=np.stack([wind(1,90,420,.9)+.35*wind(3,500,1400,.6),wind(2,90,420,.9)+.35*wind(4,500,1400,.6)],1); W*=(.55+.45*np.interp(tt,[0,300,330,388],[.6,.5,.38,.16]))[:,None]; bus['amb'][:N]+=W*.26
for f,p in ((8,92),(118,78),(176,105),(262,84),(352,88)):
    t=T(1.5); fr=p*(1+.16*np.sin(2*np.pi*.9*t)+.07*t); saw=np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR))*(g.random(len(t))<.5); put(bp(saw,240,900)*np.sin(np.pi*t/1.5)**2,f,.10,g.uniform(-.7,.7),.9,'amb')
# ---- drone and drums
D=np.zeros((N,2)); ts=np.arange(N)/SR
for i,f in enumerate((41.2,43.7,61.7,65.4,87.3,92.5,123.5)):
    for c in (0,1): D[:,c]+=np.sin(2*np.pi*f*(1+.0012*c)*ts+i*1.7+.7*np.sin(2*np.pi*.11*(i+1)*ts+c))*(.6+.4*np.sin(2*np.pi*(.07+.03*i)*ts+c*1.1))/(1+.42*i)
D=np.tanh(D*.8); env=np.interp(tt,[0,24,150,296,297,304,322,350,388],[0,.55,.75,1.15,0,0,.34,.10,0]); bus['music'][:N]+=D*env[:,None]*.17
def drum(k): x=thump(105,46,7.5,.9)+.25*click(90,500,30,.4)[:0].sum(); y=np.zeros(int(.9*SR)); y+=x[:len(y)]; c=lp(click(80,900,26,.4),700); y[:len(c)]+=c*.8; return y*k
beat=12.
f=96.
while f<296:
    u=(f-96)/200; put(drum(.16+.42*u**1.3),f,1.,g.uniform(-.2,.2),.45,'music')
    if u>.35: put(drum((.10+.25*u)*.7),f+beat*.5,1.,.25,.4,'music')
    if u>.7:
        for q in (.25,.75): put(drum(.24*u*.7),f+beat*q,1.,-.3,.4,'music')
    f+=beat
t=T(1.3); put(hp(noise(len(t)),900)*(t/1.3)**3*.5,296.8-1.3*24,.20,0,.4,'music')  # pull towards the silence
# ---- one breath, falling dust
t=T(1.5); br=(bp(noise(len(t)),480,1100)+.6*bp(noise(len(t)),1900,3300))*(np.exp(-((t-.32)/.17)**2)*.55+np.exp(-((t-1.)/.27)**2)); put(br,350,.11,.22,.25)
put(debris(3.,46,2.),322,.07,-.3,.5); put(bp(noise(int(2.6*SR)),2500,7000)*np.sin(np.pi*np.linspace(0,1,int(2.6*SR)))**2,316,.018,.1,.3)
# ---- room, silence before the finisher, master
tr=T(4.2); IR=np.stack([lp(np.random.default_rng(s).normal(size=len(tr)),3800)*np.exp(-tr*1.75)*np.minimum(1,tr/.012) for s in (7,8)],1); IR/=np.sqrt((IR**2).sum(0)); R=np.stack([fftconvolve(wet[:,c],IR[:,c])[:len(wet)] for c in (0,1)],1); R=hp(R,70)
ff=[f for f,v in H.items() if v[0]=='finish'][0]; tl=np.arange(len(wet))/SR*24; gate=np.interp(tl,[ff-8.2,ff-7.2,ff-.15,ff-.05],[1,.015,.015,1])[:,None]
mix=(bus['dry']+bus['amb']+bus['music']+R*.85)*gate; mix=mix[:N]; mix=hp(mix,24)
duck=np.interp(tt,[0,300,ff,330,388],[1,1,1,1,1])[:,None]; mix*=duck*np.interp(tt,[0,6,NF-22,NF-1],[0,1,1,0])[:,None]
x=mix*float(sys.argv[2] if len(sys.argv)>2 else .74); lv=np.abs(x).max(1); w=int(.004*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d
pk=uniform_filter1d(maximum_filter1d(lv,w*2+1),w); c=.84; red=np.minimum(1,c/np.maximum(pk,1e-6)); x=np.clip(x*red[:,None],-.86,.86); wavfile.write(sys.argv[1],SR,(x*32767).astype(np.int16))
db=lambda a: round(float(20*np.log10(a+1e-9)),1); rms=lambda a,b: db(np.sqrt((x[int(a/24*SR):int(b/24*SR)]**2).mean())); print('peak dBFS',db(np.abs(x).max()),'limiter max dB',db(red.min())); [print(v[0],f,'rms after',rms(f,f+4),'before',rms(f-4,f)) for f,v in sorted(H.items())]; print('gap before finisher',rms(ff-7,ff-.3),'end',rms(360,380))
for f,(nm,*_) in sorted(H.items()):   # onset against the contact frame
    a=int((f-3)/24*SR); b=int((f+3)/24*SR); e=np.abs(x[a:b]).max(1); e=maximum_filter1d(e,96); d=e[480:]-e[:-480]; print(nm,'onset off by ms',round((a+240+int(d.argmax())-f/24*SR)/SR*1000,1),end=' | ')
print()
if '-v' in sys.argv:   # level of every bus through the film
    for nm,b in list(bus.items())+[('room',R*.85),('mix',mix)]: print(nm.ljust(6),[db(np.sqrt((b[int(q/24*SR):int((q+24)/24*SR)]**2).mean())) for q in range(0,384,24)])
