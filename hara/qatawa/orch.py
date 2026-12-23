"""Sampler for the CC0 VSCO-2-CE orchestra: finds the nearest recorded note, aligns its attack, plays it in tune."""
import os,re,glob,json,numpy as np,soundfile as sf,librosa
from scipy.signal import resample_poly,butter,sosfilt
V=os.environ.get('VSCO','/tmp/lib/vsco')+'/';SR=44100;NN={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())};NN.update({'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10})
INS={'bass':'Strings/Solo Contrabass/Pizz','cpz':'Strings/Cello Section/pizzT','vpz':'Strings/Viola Section/pizz','pz':'Strings/Violin Section/Pizz','cspic':'Strings/Cello Section/spic','vspic':'Strings/Violin Section/Spic','ctrem':'Strings/Cello Section/trem','vtrem':'Strings/Violin Section/Trem','vatrem':'Strings/Viola Section/trem','csus':'Strings/Cello Section/susvib','vsus':'Strings/Violin Section/susVib','harp':'Strings/Harp','bsn':'Woodwinds/Bassoon/stac','clar':'Woodwinds/Clarinet/stac','flute':'Woodwinds/Flute/stac','tuba':'Brass/Tuba/stac','tbn':'Brass/Tenor Trombone/stac','glock':'Percussion/Glock','xylo':'Percussion/Xylo','mar':'Percussion/Marimba'}
def load(p):
    x,sr=sf.read(p,always_2d=True);x=x.mean(1)
    if sr!=SR:x=librosa.resample(x,orig_sr=sr,target_sr=SR)
    return x
def trim(x,th=.06):
    e=np.abs(x);k=np.argmax(e>e.max()*th);return x[max(0,k-90):]
class Orch:
    def __init__(s):
        s.m={};s.c={};s.off=json.load(open('off.json')) if os.path.exists('off.json') else {};s.rr={};s.t={}
        for k,d in INS.items():
            z={}
            for p in sorted(glob.glob(V+d+'/**/*.wav',recursive=True)):
                b=os.path.basename(p);q=re.findall(r'(?<![A-Za-z])([A-G](?:#|b)?)(-?\d)(?!\d)',b)
                if not q:continue
                n,o=q[-1] if k!='mar' else q[-1];z.setdefault(12*(int(o)+1)+NN[n],[]).append(p)
            s.m[k]=z
        if not s.off:
            for k,z in s.m.items():
                v=[]
                for n in sorted(z)[len(z)//4::max(1,len(z)//5)][:5]:
                    x=trim(load(z[n][-1]))[:SR];C=np.abs(librosa.cqt(x,sr=SR,fmin=librosa.note_to_hz('C1'),n_bins=96)).mean(1)
                    h=C.copy();                                   # harmonic sum, so the fundamental wins
                    for i in(12,19,24,28,31):h[:-i]+=.6*C[i:]
                    v.append(int(round((24+h.argmax()-n)/12))*12)
                s.off[k]=int(np.median(v))
            json.dump(s.off,open('off.json','w'))
    def cents(s,k,p,x,m):
        if p in s.t:return s.t[p]
        y=x[int(.03*SR):int(.9*SR)];y=y*np.hanning(len(y));f0=440*2**((m-69)/12);X=np.abs(np.fft.rfft(y,2**19));fr=np.fft.rfftfreq(2**19,1/SR);b=[]
        for h in((1,) if k in('glock','xylo','mar') else (1,2,3)):
            w=(fr>f0*h*2**(-.8/12))&(fr<f0*h*2**(.8/12));j=np.where(w)[0][X[w].argmax()];b.append((X[j],1200*np.log2(fr[j]/f0/h)))
        s.t[p]=float(max(b)[1]);return s.t[p]
    def note(s,k,midi,vel=.8,dur=None,rel=.12):
        z=s.m[k];w=midi-s.off[k];n=min(z,key=lambda q:(abs(q-w),q));L=z[n]
        soft=[p for p in L if re.search(r'_(v1|pp|p|mp|quiet|soft)[_.]',p)];loud=[p for p in L if p not in soft]
        L=(soft or L) if vel<.45 else (loud or L);i=s.rr[k]=s.rr.get(k,-1)+1;p=L[i%len(L)];key=(p,w-n)
        if key not in s.c:
            x=trim(load(p),.05 if k in('vsus','csus','ctrem','vtrem','vatrem') else .12);x=x/np.abs(x).max()
            c=s.cents(k,p,x,n+s.off[k]);
            if w!=n or abs(c)>3:
                r=2**((w-n)/12-c/1200);t=np.arange(0,len(x)-2,r);x=np.interp(t,np.arange(len(x)),x)
            s.c[key]=x
        x=s.c[key]
        if dur:
            m=int((dur+rel)*SR);x=x[:m].copy();q=min(len(x),int(rel*SR));x[-q:]*=np.linspace(1,0,q)**1.5
        return x*vel
