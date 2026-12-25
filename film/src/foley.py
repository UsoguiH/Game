"""The soundtrack, made only of recordings (see SOUNDS.md for sources). Nothing here generates a tone or a noise: recordings are cut, pitched, filtered,
layered and placed; the room is the measured echo of a real church. usage: foley.py out.wav [gain] [-v]"""
import numpy as np,pickle,sys,os,glob,soundfile as sf,subprocess,io
from scipy.signal import butter,sosfilt,fftconvolve,resample; from scipy.ndimage import maximum_filter1d,uniform_filter1d
from util import DATA
SND=os.environ.get('SND','/tmp/fs/snd/'); SR=48000; NF=388; N=int(NF/24*SR); g=np.random.default_rng(5); H=pickle.load(open(DATA+'/keys.pkl','rb'))[2]
bus={k:np.zeros((N+SR*8,2)) for k in('hit','move','amb','music')}; wet=np.zeros((N+SR*8,2)); used=set()
def flt(x,hp=0,lp=0,o=2):
    if hp: x=sosfilt(butter(o,hp/(SR/2),'high',output='sos'),x,axis=0)
    if lp: x=sosfilt(butter(o,lp/(SR/2),output='sos'),x,axis=0)
    return x
_c={}
def load(n):
    if n not in _c:
        if n.isdigit(): p=(glob.glob(SND+f'bsb/{n}.flac')+glob.glob(SND+f'bsb/{n}.mp3'))[0]
        else: p=[q for q in glob.glob(SND+'x/**/*.*',recursive=True) if os.path.basename(q).rsplit('.',1)[0]==n and '__MACOSX' not in q][0]
        try: x,r=sf.read(p,dtype='float32',always_2d=True)
        except Exception:
            b=subprocess.run(['ffmpeg','-v','quiet','-i',p,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout; x,r=np.frombuffer(b,np.float32).reshape(-1,1),48000
        _c[n]=(x,r); used.add(n)
    return _c[n]
def S(n,a=0.,d=None,st=0.,hp=0,lp=0,fade=.08,norm=True,mono=True,rev=False):
    """a piece of a recording: from a, d seconds long, shifted st semitones by speed (a slower tape is a bigger thing)"""
    x,r=load(n); x=x[int(a*r):int((a+d)*r) if d else None]; x=x.mean(1,keepdims=True) if mono else x; m=int(len(x)*SR/r*2**(-st/12)); x=resample(np.pad(x,((0,256),(0,0))),m+int(256*SR/r)).astype(np.float64)[:m]
    x=flt(x,hp,lp); q=min(int(.002*SR),len(x)//4); x[:q]*=np.linspace(0,1,q)[:,None]; q=min(int(fade*SR),len(x)//2); x[-q:]*=(np.linspace(1,0,q)**1.5)[:,None]; x=x[::-1] if rev else x
    x=x/(np.abs(x).max()+1e-9) if norm else x; return x[:,0] if x.shape[1]==1 else x
def fat(x,k=3.): return np.tanh(k*x)/np.tanh(k)      # the body of the hit brought up to its edge
def attack(x):   # where the ear hears it start: first sample over a third of the peak
    m=np.abs(x) if x.ndim==1 else np.abs(x).max(1); return int(np.argmax(m>.33*m.max()))
def put(x,f,gain=1.,pan=0.,rev=.25,b='hit',at='attack'):
    i=int(round(f/24*SR)); i-=attack(x) if at=='attack' else int(np.argmax(uniform_filter1d(np.abs(x) if x.ndim==1 else np.abs(x).max(1),1200))) if at=='peak' else 0
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(wet)-i); bus[b][i:i+n]+=x[:n]*gain; wet[i:i+n]+=x[:n]*gain*rev
SN='Spear Norse Sword Blade on Blade'; SNH='Spear Norse Sword Haft on Blade'; SS='Spear Sabre Blade on Blade'; SSH='Spear Sabre Haft on Blade'; SP='Spear Spear Blade on Blade'; SPH='Spear Spear Blade on Haft'; AN='Axe Norse Sword Haft on Blade'; AB='Axe Norse Sword Blade on Blade'
# ---- blocked blows: the edge, the shaft that takes it, an anvil for the length of the steel, a skin drum for the weight
B={ # steel (file, from, length, semitones), shaft, anvil hit, pitch of the anvil, weight, level
 'blow1':((SN,5.391,1.6,-4),(SPH,4.076,.8,-3),1.21,-9,.55,.80),
 'blow2':((SS,.301,.76,-3),(SSH,3.636,.75,-3),2.25,-7,.55,.80),
 'blow3':((SP,3.611,1.45,-8),(AN,1.856,.7,-7),3.24,-14,1.15,1.10),
 'blow4':((SN,9.291,.73,-3),(SPH,6.546,.7,-4),4.30,-8,.60,.82),
 'blow5':((SP,.206,1.0,-6),(AN,4.941,.72,-5),5.65,-11,.90,1.0)}
stones=[(1.72,1.3),(3.11,1.4),(.20,1.4),(5.2,1.6),(8.3,1.5),(11.0,1.8),(14.2,1.8)]; tom=['2338','2339','2340','2341','2342']
def rubble(k,st=0,d=None): a,l=stones[k%len(stones)]; return S('1022',a,d or l,st,hp=120,fade=.4)
for f,(nm,P,d) in sorted(H.items()):
    pan=float(np.clip((P[0]-.3)*.35,-.5,.5)); f=float(f)
    if nm in B:
        s,h,an,ast,w,k=B[nm]; q=int(nm[4]); put(fat(S(*s,hp=110),4),f,.62*k,pan,.42); put(fat(S(*h,hp=50),3),f,.60*k,pan,.30); put(S('3590',an-.03,.8,ast,hp=140,lp=5000,fade=.7),f,.17*k,pan,.6); put(S(tom[q%5],0,2.4,-7 if w<1 else -11,lp=900,fade=1.),f,.85*w,pan*.4,.30)
        put(S(SS,(1.111,17.136,14.641,6.651,1.111)[q-1],.7,-1,hp=1500,fade=.4),f+3.4,.15,pan,.6)     # edges part
        put(S(('0331','0328','0332','0327','0331')[q-1],.08,None,-2,hp=700),f+1.2,.13*k,pan,.35); put(rubble(q,2),f+4.5,.09*k,pan,.4)
        if nm in('blow3','blow5'): put(S('1807',0,None,-10,lp=1400),f,.55*w,0,.55); put(rubble(q+1,-4),f+3,.24*w,pan,.45)
    elif nm=='kick':
        put(S('2459',0,None,-5),f,.62,pan,.25); put(S('2461',0,None,-8,lp=2500),f,.5,pan); put(S(SPH,7.346,.36,-6),f,.42,pan,.3); put(S('2340',0,1.6,-6,lp=700,fade=.8),f,.62,pan,.25); put(S('1104',.33,.7,-2,hp=250),f,.13,pan); put(rubble(2,-1),f+1.5,.20,pan,.35)
    elif nm=='charge':
        put(S('2360',.2,2.4,-5,hp=60,fade=1.2),f,.72,pan,.45); put(S('1776',.05,2.2,-6,fade=1.),f,.34,pan,.4); put(S('2463',0,None,-7),f,.45,pan); put(S('2341',0,2.6,-8,lp=800,fade=1.2),f,.85,pan*.4,.3); put(S('0359',.45,1.2,-9,hp=500),f+.6,.10,pan,.3); put(rubble(3,-2),f+2,.24,pan,.4)
    elif nm.startswith('cut'):
        n=int(nm[3]); put(S(*((AB,4.051,.62,-2),(AB,2.091,.65,-1),(AB,5.866,.37,-2))[n-1],hp=140),f,.66+.07*n,pan,.42); put(S(*((SN,2.116,.9,-3),(SS,14.641,.85,-3),(SN,8.496,.75,-4))[n-1],hp=200),f,.36,pan,.5)
        put(S(('1771','1773','1774')[n-1],0,1.4,-3+n,fade=.7),f,.34+.04*n,pan,.45); put(S(('2460','2462','2465')[n-1],0,None,-6),f,.46,pan); put(S(tom[n],0,1.6,-6,lp=700,fade=.8),f,.50+.06*n,pan*.4,.25)
        put(S('0359',(1.36,1.8,2.5)[n-1],.8,-7,hp=600),f+1.5,.09,pan,.35); put(S('1778',.4+.3*n,1.6,-1,hp=300,fade=.8),f+5,.10,pan+.1,.5)       # plates and rings shaken loose
    elif nm=='finish':
        put(S(SP,10.541,.64,-7,hp=90),f,.60,pan,.6); put(S(AN,1.041,.75,-9),f,.50,pan,.5); put(S('1808',0,None,-9),f,.95,0,.75); put(S('1807',0,None,-14,lp=900),f,.95,0,.8); put(S('2341',0,3.9,-13,lp=600,fade=2.),f,1.25,0,.35)
        put(S('1023',0,1.9,-6,lp=2200,fade=1.5),f+.4,.85,0,.45); put(S('3590',6.32,.72,-15,lp=4000,fade=.65),f,.18,pan,.7); put(S('1341',0,3.5,-5,hp=60,fade=2.),f+1.5,.30,0,.4,at='peak'); put(S('3113',1.10,2.2,-5,fade=1.6),f+3,.62,.1,.4)
        put(S('1634',2.1,1.9,-3,hp=90,fade=1.4),f+5,.24,pan,.5)
    elif nm=='burst2':
        put(S('1806',0,None,-8),f,.80,.1,.75); put(S('2339',0,3.6,-12,lp=500,fade=2.),f,.80,0,.35); put(S('1342',0,2.2,-3,hp=80,fade=1.6),f+2,.24,-.1,.4,at='peak'); put(S('3115',.40,2.6,-4,lp=2500,fade=2.),f+2,.42,0,.30); put(S('1022',16.,2.2,-1,hp=150,fade=1.6),f+8,.10,-.2,.4)
# ---- movement: every swing, step and turn of the bodies picks its own recording
A={k:np.load(DATA+f'/anim_{k}.npz',allow_pickle=True) for k in('warden','reed')}
def peaks(v,lo,gap):
    o=[]
    for i in np.argsort(-v):
        if v[i]<lo: break
        if all(abs(i-j)>=gap for j in o): o.append(int(i))
    return sorted(i for i in o if 3<i<348)     # once they are still, they are still
def turn(pool,last=[None]):
    c=[p for p in pool if p!=last[0]]; last[0]=c[g.integers(len(c))]; return last[0]
big=[('1795',),('1796',),('1800',),('0572',1.10,1.0),('0572',3.44,1.0),('0572',5.52,.95),('0572',7.5,.95)]; light=[('1801',),('1802',),('1798',),('0573',1.30,1.0),('0573',3.55,1.0),('0573',5.8,1.0),('0573',8.15,1.0)]
for k,L,lo,st,kk,pn in(('warden',1.45,10,-5,.27,-.15),('reed',1.05,10,1,.17,.18)):
    b=list(A[k]['bones']); M=A[k]['M']; W=M[:,b.index('weapon')]; t=[W[:,:3,3]+W[:,:3,1]*L]+([W[:,:3,3]-W[:,:3,1]*L] if k=='reed' else []); v=np.max([np.linalg.norm(np.diff(p,axis=0),axis=1)*24 for p in t],0)
    for i in peaks(v,lo,6): e=np.clip((v[i]-6)/24,0,1.2); s=turn(big if k=='warden' else light); put(S(*s,st=st+3*e+g.uniform(-1.5,1.5),hp=60),i+.5,kk*(.25+.85*e),pn,.22,'move','peak')
    C=M[:,b.index('chest'),:3,3]; c=np.linalg.norm(np.diff(C,axis=0),axis=1)*24
    for i in peaks(c,.9,7):
        e=float(np.clip(c[i]/4.5,.15,1.2)); put(S(turn(['1789','1788','1792','1790']),0,1.3,-4 if k=='warden' else 1,hp=90,fade=.4),i+.5,(.20 if k=='warden' else .10)*e,pn,.2,'move','peak')
        if k=='warden': j=turn([.09,.74,1.6,3.2,6.1,9.4,14.]); put(S('0619',j,.6,-8,hp=500,fade=.25),i+.5,.085*e,pn,.2,'move','peak'); put(S('step_metal (%d)'%g.integers(2,5),0,None,-3),i+.8,.10*e,pn,.2,'move')
        else: put(S('quiver-leather-squeeze-%02d'%g.integers(1,15),0,.8,-1,hp=150),i+.5,.09*e,pn,.15,'move','peak')
    for Q in 'LR':
        z=M[:,b.index('toe.'+Q)][:,2,3]; fl=z.min()+.012; up=False
        for f in range(1,len(z)):
            if z[f]>fl+.03: up=True
            if up and z[f]<fl and f<348:
                up=False; h=1. if k=='warden' else .5; put(S('0085',turn([.09,.52,1.05,1.61,2.12]),.36,-5 if k=='warden' else -1,hp=70),f,.17*h,pn,.25,'move'); put(S('0606',turn([.36,1.14,1.91]),.3,-7 if k=='warden' else -2),f,.22*h,pn,.3,'move')
                if k=='warden': put(S('2342',0,.9,-5,lp=300,fade=.5),f,.26,pn,.2,'move')
# he goes down on his knee; the point of the sword finds the stone
put(S('2338',0,1.4,-8,lp=350,fade=.8),334,.36,-.12,.3,'move'); put(S('step_metal',0,None,-6),334,.26,-.12,.4,'move'); put(rubble(1,-3),334.5,.12,-.1,.4,'move')
put(S('0330',.10,None,-7,hp=120),342,.30,-.15,.6,'move'); put(S(SNH,.216,.8,-8,hp=100,fade=.5),342,.34,-.15,.7,'move'); put(S('0580',3.18,1.2,-2,fade=.6),342.5,.20,-.15,.4,'move'); put(S('2342',0,1.2,-7,lp=300,fade=.6),342,.32,-.1,.3,'move')
# ---- the place: wind heard from inside old walls, a different minute of it in each ear; embers
tt=np.arange(N)/SR*24
def bed(n,a,**k): x=S(n,a,N/SR/2**(-k.get('st',0)/12)+.1,fade=.5,norm=False,**k); x=x[:N]; x=np.pad(x,(0,N-len(x))); x=x/(np.sqrt((x**2).mean())+1e-9); return 3*np.tanh(x/3)      # no single gust or pop stands out
wd=np.stack([.8*bed('0153',20,hp=45)+.35*bed('0152',4,hp=60,lp=3000),.8*bed('0153',74,hp=45)+.35*bed('0152',25,hp=60,lp=3000)],1); bus['amb'][:N]+=wd*np.interp(tt,[0,96,300,330,388],[.030,.026,.024,.020,.015])[:,None]
bus['amb'][:N]+=np.stack([bed('0989',30,hp=500),bed('0989',70,hp=500)],1)*.0045
# ---- drums, played on skins; far thunder under them
def drum(k,i): return S(tom[i%5],0,1.5,-9+(i%3),lp=1100,fade=.9)*k
beat=12.; f=96.; i=0
while f<296:
    u=(f-96)/200; put(drum(.16+.40*u**1.3,i),f,1.,g.uniform(-.2,.2),.45,'music'); i+=1
    if u>.35: put(drum((.10+.25*u)*.7,i),f+beat*.5,1.,.25,.4,'music')
    if u>.7:
        for q in(.25,.75): put(drum(.24*u*.7,i+int(4*q)),f+beat*q,1.,-.3,.4,'music')
    f+=beat
for a,f0,k in((.6,2,.20),(5.8,150,.24)): x=S('2718',a,7.,-5,lp=420,fade=4.); x[:SR]*=np.linspace(0,1,SR)**2; put(x,f0,k,0,.3,'music','start')
c=S('2313',0,2.2,-3,hp=250,fade=.3,rev=True); put(c,296.8-len(c)/SR*24,.13,0,.35,'music','start')   # a cymbal played backwards, sucked into the silence
# ---- one breath
put(S('1405',1.70,1.9,-1,hp=120,lp=6500,fade=.5),352,.42,.2,.25,'move','start')
# ---- the room: the echo of a church, measured; silence before the finisher; master
ir=[]
for n in('ML_5','MR_5'):
    x,r=sf.read(SND+f'ir/{n}.wav',dtype='float64',always_2d=True); x=resample(x[:,0],int(len(x)*SR/r)); k=int(np.abs(x).argmax()); x=x[k+int(.006*SR):k+int(4.5*SR)]; x[-SR:]*=np.linspace(1,0,SR); ir.append(flt(x,60,7000)/np.sqrt((x**2).sum()))
R=np.stack([fftconvolve(wet[:,c],ir[c])[:len(wet)] for c in(0,1)],1)
ff=[f for f,v in H.items() if v[0]=='finish'][0]; tl=np.arange(len(wet))/SR*24; gate=np.interp(tl,[ff-8.2,ff-7.2,ff-.15,ff-.05],[1,.015,.015,1])[:,None]
mix=(bus['hit']+bus['move']+bus['amb']+bus['music']+R*.62)*gate; mix=flt(mix[:N],26); mix*=np.interp(tt,[0,6,NF-22,NF-1],[0,1,1,0])[:,None]
hush=np.interp(tt,[0,92,97,110,228,300,303,326,352,NF],[.72,.72,.92,.74,.76,.88,1,1,.40,.30])[:,None]; mix=mix*hush
x=mix*float(sys.argv[2] if len(sys.argv)>2 and sys.argv[2][0]!='-' else 1.); lv=np.abs(x).max(1); w=int(.004*SR); c=.84; red=np.minimum(1,c/np.maximum(uniform_filter1d(maximum_filter1d(lv,w*2+1),w),1e-6)); x=np.clip(x*red[:,None],-.86,.86); sf.write(sys.argv[1],x,SR,subtype='PCM_24')
db=lambda a: round(float(20*np.log10(a+1e-9)),1); rms=lambda a,b: db(np.sqrt((x[int(a/24*SR):int(b/24*SR)]**2).mean())); print('peak dBFS',db(np.abs(x).max()),'limiter max dB',db(red.min())); print(' | '.join(f'{v[0]} {rms(f-4,f)}>{rms(f,f+4)}' for f,v in sorted(H.items()))); print('gap before finisher',rms(ff-7,ff-.3),'end',rms(362,376),'start',rms(4,14))
if '-v' in sys.argv:
    for n,b in list(bus.items())+[('room',R*.62)]: print(n.ljust(6),[db(np.sqrt((b[int(q/24*SR):int((q+24)/24*SR)]**2).mean())) for q in range(0,384,24)])
    for f,(nm,*_) in sorted(H.items()): h=flt(mix[int((f-3)/24*SR):int((f+3)/24*SR)],900); e=maximum_filter1d(np.abs(h).max(1),96); d=e[240:]-e[:-240]; print(nm,round((120+int(d.argmax())+48)/SR*1000-125,1),end='ms | ')
    print('\nrecordings used',len(used),sorted(used))
