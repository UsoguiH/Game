"""Soundtrack of the second film: recordings only, same library and tools as film/src/foley.py. usage: foley2.py out.wav [gain]"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/../../film/src',HERE]
src=open(HERE+'/../../film/src/foley.py').read(); import pickle as _p
from fight2 import NF as NF2,SHOTS,LAND,BURST,SMASH,STAB,DODGE,CONTACT
D2=HERE+'/../data'; HX=_p.load(open(D2+'/hits.pkl','rb'))['hits']
head=src.split('# ---- blocked blows')[0]; assert 'NF=388' in head; exec(head.replace('NF=388',f'NF={NF2}')); H=HX
stones=[(1.72,1.3),(3.11,1.4),(.20,1.4),(5.2,1.6),(8.3,1.5),(11.0,1.8),(14.2,1.8)]; tom=['2338','2339','2340','2341','2342']
def rubble(k,st=0,d=None): a,l=stones[k%len(stones)]; return S('1022',a,d or l,st,hp=120,fade=.4)
def turn(pool,last=[None]): c=[p for p in pool if p!=last[0]]; last[0]=c[g.integers(len(c))]; return last[0]
def clash(f,steel,shaft,an,ast,w,k,pan,q): put(fat(S(*steel,hp=110),4),f,.62*k,pan,.45); put(fat(S(*shaft,hp=50),3),f,.50*k,pan,.3); put(S('3590',an-.03,.8,ast,hp=140,lp=5000,fade=.7),f,.18*k,pan,.6); put(S(tom[q%5],0,2.4,-9,lp=900,fade=1.),f,.85*w,pan*.4,.3)
CUT=[((AB,4.051,.62,-2),(SN,2.116,.9,-3),'1771','2460'),((AB,2.091,.65,-1),(SS,14.641,.85,-3),'1773','2462'),((AB,5.866,.37,-2),(SN,8.496,.75,-4),'1774','2465'),((AB,4.051,.62,-4),(SS,.301,.76,-4),'1771','2462'),((AB,2.091,.65,-3),(SN,9.291,.73,-3),'1773','2465')]
for f,(nm,P,d) in sorted(H.items()):
    pan=float(np.clip((P[0]+.1)*.35,-.4,.4)); f=float(f)
    if nm.startswith('cut'):
        n=int(nm[3])-1; a,b,c,e=CUT[n]; put(S(*a,hp=140),f,.70,pan,.42); put(S(*b,hp=200),f,.38,pan,.5); put(S(c,0,1.4,-3+n%3,fade=.7),f,.36,pan,.45); put(S(e,0,None,-6),f,.48,pan); put(S(tom[n%5],0,1.6,-6,lp=700,fade=.8),f,.56,pan*.4,.25); put(S('1778',.4+.3*(n%4),1.6,-1,hp=300,fade=.8),f+5,.10,pan+.1,.5)
    elif nm=='block': clash(f,(SP,3.611,1.45,-6),(AN,1.856,.7,-6),3.24,-12,.95,1.0,pan,2); put(S('1807',0,None,-10,lp=1400),f,.40,0,.55); put(rubble(3,-3),f+4,.14,pan,.4)
    elif nm=='lock':
        clash(f,(SN,5.391,1.6,-4),(SPH,4.076,.8,-3),1.21,-9,.75,.95,pan,1)
        for i,(h,a) in enumerate(((270,1.111),(277,6.651),(284,17.136),(291,14.641),(297,1.111))): put(S(SS,a,.7,-3-i%2,hp=900,fade=.45),h,.13+.02*i,pan,.55)      # steel slides on steel
        put(S('0580',3.18,1.2,-1,fade=.6),300,.30,pan,.5)
    elif nm=='parry1': clash(f,(SS,.301,.76,-3),(SSH,3.636,.75,-3),2.25,-7,.60,.92,pan,3)
    elif nm=='parry2': clash(f,(SN,9.291,.73,-3),(SPH,6.546,.7,-4),4.30,-8,.65,.95,pan,4)
    elif nm=='smash':
        put(S(SP,10.541,.64,-7,hp=90),f,.60,pan,.6); put(S(AN,1.041,.75,-9),f,.50,pan,.5); put(S('1808',0,None,-9),f,.95,0,.75); put(S('1807',0,None,-14,lp=900),f,.95,0,.8); put(S('2341',0,3.9,-13,lp=600,fade=2.),f,1.25,0,.35); put(S('1023',0,1.9,-6,lp=2200,fade=1.5),f+.4,.85,0,.45); put(S('3590',6.32,.72,-15,lp=4000,fade=.65),f,.18,pan,.7); put(S('1341',0,3.5,-5,hp=60,fade=2.),f+1.5,.30,0,.4,at='peak'); put(S('3113',1.10,2.2,-5,fade=1.6),f+3,.62,.1,.4); put(S('1634',2.1,1.9,-3,hp=90,fade=1.4),f+5,.24,pan,.5); put(S('1022',16.,2.2,-1,hp=150,fade=1.6),f+10,.12,-.2,.4)
# the king lands
put(S('2360',.2,2.4,-7,hp=45,fade=1.4),LAND,.78,.1,.5); put(S('2341',0,2.8,-10,lp=700,fade=1.4),LAND,1.0,0,.3); put(S('1778',.4,1.8,-4,hp=250,fade=.9),LAND+.5,.26,.1,.45); put(S('step_metal',0,None,-6),LAND,.40,.1,.4); put(rubble(1,-3),LAND+2,.30,.1,.45); put(S('1796',0,None,-7,hp=50),27,.34,.1,.3,'move','peak'); put(S('1789',0,1.4,-5,fade=.5),21,.22,.1,.3,'move','peak')
# his sword wakes: a real fire catching, and burning
put(S('1342',0,2.4,-4,hp=70,fade=1.2),68,.42,-.1,.45,at='peak'); put(S('2342',0,2.6,-8,lp=500,fade=1.4),68,.55,0,.35); put(S('3115',.40,3.0,-3,lp=3500,fade=1.2),70,.26,-.1,.35); put(S('0330',.10,None,-7,hp=120),72,.16,-.1,.5)
# the white eyes
c=S('2313',0,2.0,-5,hp=250,fade=.3,rev=True); put(c,118-len(c)/SR*24,.13,0,.5,'music','start'); put(S('2340',0,3.4,-13,lp=420,fade=2.),118,.95,0,.4); put(S('1807',0,None,-15,lp=600),118,.35,0,.7)
# the burst from his fist
c=S('1342',0,1.6,-7,hp=60,fade=.2,rev=True); put(c,163.5-len(c)/SR*24,.24,0,.4,'hit','start'); put(S('1806',0,None,-8),BURST,.92,.05,.75); put(S('2360',.2,2.4,-5,hp=60,fade=1.2),BURST,.62,0,.45); put(S('2339',0,3.2,-11,lp=520,fade=1.8),BURST,.95,0,.35); put(S('1776',.05,2.2,-6,fade=1.),BURST,.30,.1,.4); put(rubble(3,-2),BURST+3,.22,0,.4)
# the two dodges: the blade goes past the ear
put(S('1800',0,None,-6,hp=50),DODGE+1,.72,.25,.3,'move','peak'); put(S('0572',3.44,1.0,-5,hp=60),DODGE+2.5,.55,-.35,.3,'move','peak'); put(S('1795',0,None,-3,hp=60),STAB-2,.62,.1,.3,'move','peak'); put(S('0573',1.30,1.0,-4),STAB,.42,-.2,.3,'move','peak'); put(S('0085',.09,.6,-5,hp=60),STAB+1,.22,-.2,.3,'move')
put(S('1796',0,None,-7,hp=45),440,.52,-.1,.3,'move','peak')
# he falls to his knee, his sword finds the stone
put(S('2338',0,1.4,-8,lp=350,fade=.8),459,.42,.15,.3,'move'); put(S('step_metal',0,None,-6),459,.30,.15,.4,'move'); put(S('1778',.7,1.6,-4,hp=250,fade=.8),460,.16,.15,.45,'move')
# ---- swings, plates, feet: from the bodies themselves
AN2={k:np.load(D2+f'/anim_{k}.npz') for k in('king','hero')}; cuts=[a for _,a,_ in SHOTS]
def peaks(v,lo,gap):
    o=[]
    for i in np.argsort(-v):
        if v[i]<lo: break
        if all(abs(i-j)>=gap for j in o): o.append(int(i))
    return sorted(i for i in o if 3<i<478)
big=[('1795',),('1796',),('1800',),('0572',1.10,1.0),('0572',3.44,1.0),('0572',5.52,.95),('0572',7.5,.95)]; light=[('1801',),('1802',),('1798',),('0573',1.30,1.0),('0573',3.55,1.0),('0573',5.8,1.0),('0573',8.15,1.0)]
for k,L,lo,st,kk,pn in(('king',.9,8,-2,.20,.16),('hero',1.1,9,-5,.27,-.16)):
    z=AN2[k]; b=list(z['bones']); ix=[int(np.argmin(np.abs(z['t']-f))) for f in range(NF)]; M=z['M'][ix]; W=M[:,b.index('weapon')]; v=np.linalg.norm(np.diff(W[:,:3,3]+W[:,:3,1]*L,axis=0),axis=1)*24
    for c_ in cuts: v[max(c_-1,0)]=0
    for i in peaks(v,lo,6): e=np.clip((v[i]-6)/24,0,1.2); put(S(*turn(big if k=='hero' else light),st=st+3*e+g.uniform(-1.5,1.5),hp=60),i+.5,kk*(.25+.85*e),pn,.22,'move','peak')
    C=M[:,b.index('chest'),:3,3]; c=np.linalg.norm(np.diff(C,axis=0),axis=1)*24
    for c_ in cuts: c[max(c_-1,0)]=0
    for i in peaks(c,.9,7):
        e=float(np.clip(c[i]/4.5,.15,1.2)); put(S(turn(['1789','1788','1792','1790']),0,1.3,-3,hp=90,fade=.4),i+.5,.17*e,pn,.2,'move','peak'); put(S('0619',turn([.09,.74,1.6,3.2,6.1,9.4,14.]),.6,-6 if k=='king' else -8,hp=500,fade=.25),i+.5,.075*e,pn,.2,'move','peak')
        if k=='hero': put(S('quiver-leather-squeeze-%02d'%g.integers(1,15),0,.8,-2,hp=150),i+.5,.08*e,pn,.15,'move','peak')
    for Q in 'LR':
        q=M[:,b.index('foot.'+Q),:3,3]; sp=np.linalg.norm(np.diff(q,axis=0),axis=1)*24
        for c_ in cuts: sp[max(c_-1,0)]=0
        for i in range(2,min(NF-2,477)):
            if sp[i-1]>1.0 and sp[i]<.55 and q[i,2]<.35: put(S('0085',turn([.09,.52,1.05,1.61,2.12]),.36,-4,hp=70),i,.15,pn,.25,'move'); put(S('0606',turn([.36,1.14,1.91]),.3,-6),i,.18,pn,.3,'move'); put(S('step_metal (%d)'%g.integers(2,5),0,None,-3),i,.10,pn,.2,'move')
# ---- the place, the drums
tt=np.arange(N)/SR*24
def bed(n,a,**k): x=S(n,a,N/SR/2**(-k.get('st',0)/12)+.1,fade=.5,norm=False,**k); x=x[:N]; x=np.pad(x,(0,N-len(x))); x=x/(np.sqrt((x**2).mean())+1e-9); return 3*np.tanh(x/3)
wd=np.stack([.8*bed('0153',20,hp=45)+.35*bed('0152',4,hp=60,lp=3000),.8*bed('0153',74,hp=45)+.35*bed('0152',25,hp=60,lp=3000)],1); bus['amb'][:N]+=wd*np.interp(tt,[0,60,110,160,440,480,NF],[.032,.024,.030,.026,.024,.020,.013])[:,None]; bus['amb'][:N]+=np.stack([bed('0989',30,hp=500),bed('0989',70,hp=500)],1)*.0045
def drum(k,i): return S(tom[i%5],0,1.5,-9+(i%3),lp=1100,fade=.9)*k
f=174.; i=0
while f<438:
    u=(f-174)/264; lock=258<=f<308
    if not lock or i%2==0: put(drum(.18+.38*u**1.2,i),f,1.,g.uniform(-.2,.2),.45,'music')
    if u>.30 and not lock: put(drum((.10+.24*u)*.7,i),f+6,1.,.25,.4,'music')
    if u>.70: [put(drum(.17*u,i+int(4*q)),f+12*q,1.,-.3,.4,'music') for q in(.25,.75)]
    i+=1; f+=12
for a,f0,k in((.6,2,.24),(5.8,104,.24),(.6,300,.22)): x=S('2718',a,7.,-5,lp=420,fade=4.); x[:SR]*=np.linspace(0,1,SR)**2; put(x,f0,k,0,.3,'music','start')
c=S('2313',0,2.2,-3,hp=250,fade=.3,rev=True); put(c,442.6-len(c)/SR*24,.14,0,.35,'music','start'); put(S('1405',1.70,1.9,-3,hp=120,lp=6500,fade=.5),496,.34,-.1,.25,'move','start')
ir=[]
for n in('ML_5','MR_5'): x,r=sf.read(SND+f'ir/{n}.wav',dtype='float64',always_2d=True); x=resample(x[:,0],int(len(x)*SR/r)); k=int(np.abs(x).argmax()); x=x[k+int(.006*SR):k+int(4.5*SR)]; x[-SR:]*=np.linspace(1,0,SR); ir.append(flt(x,60,7000)/np.sqrt((x**2).sum()))
R=np.stack([fftconvolve(wet[:,c],ir[c])[:len(wet)] for c in(0,1)],1); ff=450; tl=np.arange(len(wet))/SR*24; gate=np.interp(tl,[ff-8.2,ff-7.2,ff-.15,ff-.05],[1,.015,.015,1])[:,None]
mix=(bus['hit']+bus['move']+bus['amb']+bus['music']+R*.62)*gate; mix=flt(mix[:N],26); mix*=np.interp(tt,[0,6,NF-22,NF-1],[0,1,1,0])[:,None]; mix*=np.interp(tt,[0,28,34,60,160,166,180,440,452,474,505,NF],[.80,.80,.95,.80,.80,.98,.78,.88,1,1,.55,.48])[:,None]
x=mix*float(sys.argv[2] if len(sys.argv)>2 else 1.); lv=np.abs(x).max(1); w=int(.004*SR); c=.84; red=np.minimum(1,c/np.maximum(uniform_filter1d(maximum_filter1d(lv,w*2+1),w),1e-6)); x=np.clip(x*red[:,None],-.86,.86); sf.write(sys.argv[1],x,SR,subtype='PCM_24')
db=lambda a: round(float(20*np.log10(a+1e-9)),1); rms=lambda a,b: db(np.sqrt((x[int(a/24*SR):int(b/24*SR)]**2).mean())); print('length s',len(x)/SR,'peak dBFS',db(np.abs(x).max()),'limiter',db(red.min())); print(' | '.join(f'{v[0]} {rms(f-4,f)}>{rms(f,f+4)}' for f,v in sorted(H.items()))); print('gap',rms(ff-7,ff-.3),'end',rms(520,536),'start',rms(4,14))
for f,(nm,*_) in sorted(H.items()): h=flt(mix[int((f-3)/24*SR):int((f+3)/24*SR)],900); e=maximum_filter1d(np.abs(h).max(1),96); d=e[240:]-e[:-240]; print(nm,round((120+int(d.argmax())+48)/SR*1000-125,1),end='ms | ')
print()
