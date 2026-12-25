"""Score + effects + mix for a narrated short. Real recordings only (CC0): VSCO-2-CE orchestra, field recordings, Kenney."""
import numpy as np,soundfile as sf,glob,os,re,json,librosa
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from orch import Orch,load,trim,SR,V
O=Orch();rng=np.random.default_rng(11)
SS=os.environ.get('FOLEY','/tmp/lib/ss14/Resources/Audio')+'/';KN=os.environ.get('KENNEY','/tmp/lib/kint/addons/kenney_interface_sounds')+'/';PC=V+'Percussion/'
E8=60/92/2                      # one eighth note at 92 bpm
def flt(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def pitch(x,semi):t=np.arange(0,len(x)-2,2**(semi/12));return np.interp(t,np.arange(len(x)),x)
class Bus:
    def __init__(s,D):s.b=np.zeros((int((D+4)*SR),2));s.send=np.zeros_like(s.b)
    def add(s,x,t,g=1,pan=0,rev=.0):
        i=int(t*SR);
        if i<0:x=x[-i:];i=0
        x=x[:len(s.b)-i];L=x*g*np.cos((pan+1)*np.pi/4)*1.2;R=x*g*np.sin((pan+1)*np.pi/4)*1.2;s.b[i:i+len(x),0]+=L;s.b[i:i+len(x),1]+=R
        if rev:s.send[i:i+len(x),0]+=L*rev;s.send[i:i+len(x),1]+=R*rev
class Real(float):pass
def warp(story_end,new='audio/tl.json',ref='audio/tl_ref.json'):
    from scipy.interpolate import PchipInterpolator
    j=json.load(open(new));p=np.array((j.get('PIN') if len(j.get('PIN') or [])>1 else 0) or [[0,0]]+[[u,v] for a,b in zip(j['L'],json.load(open(ref))['L']) for u,v in zip(a,b)]);D=p[-1,0]+story_end-p[-1,1];f=PchipInterpolator(p[:,0],p[:,1]);g=np.arange(0,p[-1,0],.002);s=f(g)
    return (lambda t:t if isinstance(t,Real) else Real(np.interp(t,s,g) if t<p[-1,1] else p[-1,0]+t-p[-1,1])),D
def onstory(fn,R):
    n=2 if fn.__name__ in('sneaky','held') else 1;at={'sneaky':1,'held':3,'arp':2}[fn.__name__]
    def g(*a,**k):a=list(a);a[at:at+n]=[R(t) for t in a[at:at+n]];return fn(*a,**k)
    return g
PAN=dict(bass=.25,cpz=.3,vpz=.1,pz=-.3,cspic=.3,vspic=-.3,ctrem=.3,vtrem=-.35,vatrem=.1,csus=.3,vsus=-.3,harp=-.45,bsn=.15,clar=-.1,flute=-.15,tuba=.35,tbn=.3,glock=-.35,xylo=.3,mar=-.05)
def perc(p,vel=1):x=trim(load(glob.glob(PC+p)[0]),.08);return x/np.abs(x).max()*vel
def play(B,k,m,t,vel=.7,dur=None,g=1,rev=.28,hum=.006):B.add(O.note(k,m,np.clip(vel+rng.normal(0,.05),.1,1),dur),t+rng.normal(0,hum),g,PAN[k],rev)
# ---- original sneaky theme in D minor: 32 eighths, 0 = rest
MEL=[74,0,77,81, 0,80,81,0,  77,0,76,74, 0,73,74,0,  82,0,81,79, 0,78,79,0,  81,79,76,73, 0,76,74,0]
BASS=[(38,45),(38,45),(43,38),(45,40)];CH=[(62,65,69),(62,65,69),(62,67,70),(61,64,69)]
def sneaky(B,a,z,lead=1,comp=1,bottom=1,bars=0,counter=0,perco=0,oct=0):
    k=bars*8;t=a
    while t<z-.05:
        bar=(k//8)%4;e=k%8;m=MEL[k%32]
        if lead and m:
            play(B,'pz',m+oct-12,t,.72,None,.62*lead);play(B,'mar',m+oct-12,t,.6,None,.34*lead)
            if counter:play(B,'glock',m+oct+12,t,.5,None,.10*lead,.4)
        if bottom and e in(0,4):play(B,'bass',BASS[bar][e//4],t,.8,None,.85*bottom);play(B,'cpz',BASS[bar][e//4]+12,t,.6,None,.38*bottom)
        if comp and e in(2,6):
            for q in CH[bar]:play(B,'vpz',q-(12 if q>66 else 0),t,.45,None,.26*comp)
        if counter and e in(3,7):play(B,'bsn',CH[bar][e%3]-12,t,.55,None,.26*counter)
        if perco:
            if e in(0,4):B.add(perc('BDrumNewhit_v2_rr1*')*.5,t,.30*perco,0,.2)
            if e in(2,6):B.add(perc('Claves1_Hit_v1_rr%d*'%(1+k%2)),t,.05*perco,.4,.3)
            if e%2==1:B.add(perc('Tamb1-Shake*' if 0 else 'Triangle6-HitM*'),t,.014*perco,-.5,.3)
        t+=E8;k+=1
def held(B,k,ms,a,z,vel=.5,g=.3,rev=.4,fade=.5):
    for m in ms:
        x=O.note(k,m,vel,None);d=z-a;n=int(d*SR)
        if len(x)<n:                                                   # loop the steady middle with a long crossfade
            c=int(.35*SR);b,e=int(.6*SR),min(len(x)-int(.25*SR),int(3*SR));e=max(e,b+c*2);e=min(e,len(x));y=x[:e].copy()
            while len(y)<n+c and e-b>c:
                s=x[b:e].copy();w=np.linspace(0,1,c);y[-c:]=y[-c:]*np.sqrt(1-w)+s[:c]*np.sqrt(w);y=np.concatenate([y,s[c:]])
            x=y
        x=x[:n].copy();f=min(len(x)//2,int(fade*SR));x[-f:]*=np.linspace(1,0,f);r=min(len(x)//3,int(min(.25,fade)*SR));x[:r]*=np.linspace(0,1,r);B.add(x,a,g,PAN[k],rev)
def arp(B,ms,t,dt=.055,k='harp',vel=.6,g=.4):
    for i,m in enumerate(ms):play(B,k,m,t+i*dt,vel,None,g,.45,.002)
_f={}
def fx(name,semi=0,lo=None,hi=None,a=0,z=None,fade=.04):
    key=(name,semi,lo,hi,a,z)
    if key not in _f:
        p=(KN+name[2:] if name[:2]=='k:' else PC+name[2:] if name[:2]=='p:' else V+'Miscellania Raw/Misc 2/'+name[2:] if name[:2]=='m:' else SS+name);p=glob.glob(p)[0];x=load(p);x=x[int(a*SR):int(z*SR) if z else None]
        if not a:x=trim(x,.05)
        if semi:x=pitch(x,semi)
        x=flt(x,lo,hi);n=min(len(x),int(fade*SR));x[-n:]*=np.linspace(1,0,n);_f[key]=x/np.abs(x).max()
    return _f[key].copy()
def whoosh(d=.5,semi=-3,hi=3800):x=fx('Weapons/Guns/Gunshots/rocket1.ogg',semi,120,hi);n=int(d*SR);x=x[:n];w=np.sin(np.linspace(0,np.pi,len(x)))**1.3;return x*w
def swell(d=1.2,name='p:susCymb1-cresc-Short*'):x=fx(name);k=np.argmax(np.convolve(np.abs(x),np.ones(2000)/2000,'same'));x=x[max(0,k-int(d*SR)):k];x[:len(x)//4]*=np.linspace(0,1,len(x)//4);x[-600:]*=np.linspace(1,0,600);return x
def lufs(x):
    import subprocess,tempfile;f=tempfile.mktemp('.wav');sf.write(f,x,SR);o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;os.remove(f);return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1])
def room(B,d=1.5,dec=.38,wet=.5):
    n=int(d*SR);t=np.arange(n)/SR;ir=np.stack([flt(rng.standard_normal(n)*np.exp(-t/dec),250,5200) for _ in(0,1)],1);ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0));return B.b+np.stack([fftconvolve(B.send[:,c],ir[:,c])[:len(B.b)] for c in(0,1)],1)*wet
def duckmap(v,dB,att=.05,rel=.30,th=-34):
    e=np.sqrt(np.convolve(v**2,np.ones(1323)/1323,'same'));on=(20*np.log10(e+1e-9)>th).astype(float);a,r=np.exp(-1/(att*SR/64)),np.exp(-1/(rel*SR/64));y=0;o=[]
    for q in on[::64]:y=q+(y-q)*(a if q>y else r);o.append(y)
    return 10**(-dB*np.interp(np.arange(len(v)),np.arange(len(o))*64,o)/20)
def final(voice,mus,fxs,D,out,m_under=17,f_under=13,duck=5,solo=None):
    """voice -15.5 LUFS; music sits m_under LU below while he speaks and lifts by `duck` dB in the gaps."""
    n=int(D*SR);voice=np.pad(voice[:n],(0,max(0,n-len(voice))));voice=voice*10**((-15.5-lufs(voice))/20);M=mus[:n]*duckmap(voice,duck)[:,None];F=fxs[:n]*duckmap(voice,2.5)[:,None]
    M*=10**((-15.5-m_under-lufs(M))/20);F*=10**((-15.5-f_under-lufs(F))/20);F=F if solo is None else F+solo[:n];x=voice[:,None]+M+F# solo: sounds the story turns on, at the level they were written
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    x*=10**(( -14-lufs(x))/20);pk=np.abs(x).max(1);g=np.minimum(1,.84/np.maximum(pk,1e-6));w=int(.004*SR);g=uniform_filter1d(minimum_filter1d(g,2*w+1),w);x*=g[:,None];x[-int(.015*SR):]*=np.linspace(1,0,int(.015*SR))[:,None]
    sf.write(out,x,SR);sf.write(out.replace('.wav','_bed.wav'),(M+F),SR);sf.write(out.replace('.wav','_mus.wav'),M,SR);print('mix',lufs(x),'music',lufs(M),'fx',lufs(F),'peak',np.abs(x).max().round(3));return x
