# Stand-in singing: the spoken line, resung on this film's own lullaby (WORLD vocoder). Only until the real recordings arrive.
#   python3 src/sing.py          6 = the woman, 40 and 44 = the man, 12 = a whisper, 25 26 = softer, close (the aunt), 33 = hoarse
import sys;sys.path.insert(0,'.')
import numpy as np,soundfile as sf,pyworld as pw,json,os
import speech as S
SR=44100
def ana(p):
    x=S.read(p).astype('float64');f,t=pw.harvest(x,SR,60,500);return x,f,pw.cheaptrick(x,f,t,SR),pw.d4c(x,f,t,SR)
# (syllable notes, seconds): naam yaa Ha bii bii / naam
TUNE=[(71,.95),(74,.55),(72,.32),(71,.50),(69,.85),(None,.42),(64,1.55)]
def sing(src,out,oct_,cut,slow=1.,g=1.,form=1.):
    """cut: where each syllable starts and ends in the spoken line, as shares of its voiced length"""
    x,f,sp,ap=ana(src);n=len(f);F=[];SPi=[]
    for (m,d),(a,b) in zip(TUNE,cut):
        k=int(d*slow/.005)
        if m is None:F+=[0]*k;SPi+=[-1]*k;continue
        i0,i1=a*n,b*n;u=np.linspace(0,1,k);# consonant at its own speed, the vowel carries the length
        c=min(.45,.09/(d*slow)*1.2);pos=np.where(u<c,u/c*.32,.32+(u-c)/(1-c)*.68);SPi+=list(np.clip(i0+pos*(i1-i0),0,n-1).astype(int))
        tt=np.arange(k)*.005;F+=list(440*2**((m+oct_-69)/12)*(1+.011*np.sin(2*np.pi*5.1*tt)*np.minimum(1,tt/.45)))
    F=np.array(F,float);q=np.array(SPi);v=F>0;L=F.copy();idx=np.arange(len(F));lg=np.interp(idx,idx[v],np.log(F[v]));ker=np.hanning(23);ker/=ker.sum();lg=np.convolve(np.pad(lg,11,'edge'),ker,'valid');F=np.where(v,np.exp(lg),0)
    sp2=np.where((q>=0)[:,None],sp[np.maximum(q,0)],1e-12);ap2=np.where((q>=0)[:,None],np.clip(ap[np.maximum(q,0)]*.8,0,1),1.)
    if form!=1:
        b=np.arange(sp.shape[1]);sp2=np.array([np.interp(b/form,b,r) for r in sp2])
    e=np.convolve(np.pad(v.astype(float),12,'edge'),np.hanning(25)/np.hanning(25).sum(),'valid');y=pw.synthesize(F,np.ascontiguousarray(sp2),np.ascontiguousarray(ap2),SR)
    r=S.rms(y,2205);en=np.interp(np.arange(len(y)),np.arange(len(r))*2205+1100,r);y=y/(en+.25*r.max())**.55# steady line, like a hum
    y*=np.interp(np.arange(len(y)),np.arange(len(e))*SR*.005,e);y=y/np.abs(y).max()*.8*g;sf.write(out,y,SR);print(out,round(len(y)/SR,2))
def bend(src,out,st,rate=1.,whisper=0,rough=0):
    x,f,sp,ap=ana(src);n=len(f);q=np.clip(np.arange(0,n,rate),0,n-1).astype(int);f=f[q]*2**(st/12);sp=sp[q];ap=ap[q]
    if whisper:f=f*0+ (0);ap=ap*0+1
    if rough:ap=np.clip(ap+rough*(.4+.6*np.linspace(0,1,ap.shape[1])),0,1)
    y=pw.synthesize(f,np.ascontiguousarray(sp),np.ascontiguousarray(ap),SR);y=y/np.abs(y).max()*.8;sf.write(out,y,SR);print(out,round(len(y)/SR,2))
def real():
    # the real recordings (Lina, Ali) half say the song: their own voices, put on the tune.  out/raw6.wav, out/raw40.wav are the cuts
    a=2.35;k=[(.17,.63),(.66,.99),(.99,1.20),(1.21,1.57),(1.57,2.12),(0,0),(.17,.63)];sing('out/raw6.wav','voice/06.wav',-9,[(p/a,q/a) for p,q in k],.84)
    a=2.8;k=[(.05,.50),(.55,.81),(.81,1.03),(1.04,1.43),(1.43,1.94),(0,0),(2.23,2.70)]
    for i,sl in((40,.90),(44,.94)):sing('out/raw40.wav',f'voice/{i}.wav',-24,[(p/a,q/a) for p,q in k],sl)
    for i,sl in((6,.84),(40,.90),(44,.94)):t=np.cumsum([0]+[d*sl for _,d in TUNE]);json.dump([[round(float(t[j]),3),w] for j,w in zip((0,1,2,6),S.L[i][1].replace('«','').split())],open(f'voice/{i:02d}.json','w'),ensure_ascii=False)
if __name__=='__main__':
    if 'real' in sys.argv:real();sys.exit()
    for i in(6,40,44,12,25,26,33):
        if not os.path.exists(f'out/raw{i}.wav'):x=S.read(f'voice/{i:02d}.wav');sf.write(f'out/raw{i}.wav',x,SR)
    C=json.load(open('src/syl.json'))
    sing('out/raw6.wav','voice/06.wav',-9,C['6'],.84);sing('out/raw40.wav','voice/40.wav',-24,C['40'],.90,form=.94);sing('out/raw40.wav','voice/44.wav',-24,C['40'],.94,form=.94)
    bend('out/raw12.wav','voice/12.wav',0,.88,whisper=1);bend('out/raw25.wav','voice/25.wav',.8,.90,rough=.08);bend('out/raw26.wav','voice/26.wav',.8,.88,rough=.08);bend('out/raw33.wav','voice/33.wav',-1.5,.82,rough=.30)
