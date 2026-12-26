# The girl in the radio: the spoken lines (Lina's voice), put note by note on the very tune of «نام يا حبيبي» from «جهاز أخوي الصغير».
#   python3 src/sing.py     reads rec/song_NN.wav (spoken), writes voice/NN.wav + .json. The cuts come from the letters the recogniser hears.
import sys;sys.path.insert(0,'.')
import numpy as np,soundfile as sf,pyworld as pw,json,os
import speech as S,align as AL
SR=44100;OCT=-9;SLOW=.84
# (letters, note, seconds). the tune: 71 74 72 71 69 . 64
A_=lambda a,b,c:[(a,71,.90),(b,74,.62),(c,72,.62),(None,None,.12),(a,71,.58),(b,69,.95),(c,64,1.45)]
MEEN=A_('مين','صا','حي')
RIMA=[('ري',71,.55),('ما',71,.40),('صاح',74,.62),('ية',72,.58),(None,None,.12),('ري',71,.38),('ما',71,.32),('صاح',69,.92),('ية',64,1.35)]
THREE=[('السا',71,.70),('عة',74,.36),('ثل',72,.36),('اث',71,.85),(None,None,.40)]
SONG={6:MEEN+[(None,None,.40)]+THREE+[('ومين',71,.55),('صا',69,.92),('حي',64,1.60)],
 9:RIMA+[(None,None,.40)]+THREE+[('وري',71,.42),('ما',71,.34),('صاح',69,.90),('ية',64,1.60)],
 48:[('جد',71,.42),('ة',71,.26),('ري',74,.42),('ما',74,.32),('صاح',72,.55),('ية',71,.55),(None,None,.14),('جد',71,.38),('ة',71,.24),('ري',71,.36),('ما',71,.30),('صاح',69,.95),('ية',64,1.50)]}
def cuts(x,syl):
    T=''.join(AL.nz(s) for s,*_ in syl if s);best=None
    for O,P in AL.hear(x):
        q,s=AL.match(T,O)
        if best is None or s>best[1]:best=(q,s,O)
    w=best[0];ok=np.array([bool(q and q[1]) for q in w]);t=np.array([q[0] if q else np.nan for q in w]);g=~np.isnan(t);t=np.maximum.accumulate(np.interp(np.arange(len(t)),np.where(g)[0],t[g]));k=0;st=[]
    for s,*_ in syl:
        if s:st.append(t[k]);k+=len(AL.nz(s))
    e=S.rms(x);loud=np.where(e>max(.008,np.percentile(e,95)*.06))[0];st=[max(0,q-.035) for q in st]+[loud[-1]/100+.05];st[0]=max(0,loud[0]/100-.01);out=[]
    for a,b in zip(st,st[1:]):
        b=max(b,a+.07);seg=e[int(a*100)+5:int(b*100)];q=np.where(seg<max(.008,np.percentile(e,95)*.06))[0]# a pause belongs to nobody
        if len(q)>7:b=a+.05+q[0]/100+.02
        out.append((a,max(b,a+.07)))
    return out,ok.mean(),''.join(c for c,_ in best[2])
def sing(src,i,oct_=OCT,slow=SLOW,out=None):
    x=S.read(src).astype('float64');C,fit,hd=cuts(x,SONG[i]);f,t=pw.harvest(x,SR,70,520);sp=pw.cheaptrick(x,f,t,SR);ap=pw.d4c(x,f,t,SR);n=len(f);F=[];Q=[];C=iter(C);T=0;ts=[]
    for s,m,d in SONG[i]:
        k=int(d*slow/.005)
        if s is None:F+=[0]*k;Q+=[-1]*k;T+=k*.005;continue
        a,b=next(C);i0,i1=a/.005,b/.005;u=np.linspace(0,1,k);c=min(.42,.105/(k*.005));h=min(.40,.085/(b-a));pos=np.where(u<c,u/c*h,h+(u-c)/(1-c)*(1-h));Q+=list(np.clip(i0+pos*(i1-i0),0,n-1).astype(int));tt=np.arange(k)*.005
        F+=list(440*2**((m+oct_-69)/12)*(1+.011*np.sin(2*np.pi*5.1*tt)*np.minimum(1,tt/.45)));ts.append(T);T+=k*.005
    F=np.array(F,float);q=np.array(Q);v=F>0;ix=np.arange(len(F));lg=np.interp(ix,ix[v],np.log(F[v]));ker=np.hanning(23);ker/=ker.sum();lg=np.convolve(np.pad(lg,11,'edge'),ker,'valid')
    un=(f[np.maximum(q,0)]<=0);F2=np.where(v&~un,np.exp(lg),0);S2=np.where((q>=0)[:,None],sp[np.maximum(q,0)],1e-12);A2=np.where((q>=0)[:,None],np.clip(ap[np.maximum(q,0)]*.85,0,1),1.)# s, h, th stay breath
    e=np.convolve(np.pad(v.astype(float),12,'edge'),np.hanning(25)/np.hanning(25).sum(),'valid');y=pw.synthesize(F2,np.ascontiguousarray(S2),np.ascontiguousarray(A2),SR)
    r=S.rms(y,2205);en=np.interp(np.arange(len(y)),np.arange(len(r))*2205+1100,r);y=y/(en+.25*r.max())**.55;y*=np.interp(np.arange(len(y)),np.arange(len(e))*SR*.005,e);z=int(.12*SR);y[-z:]*=np.linspace(1,0,z)**1.5;r=S.rms(y);y=y*(.115/np.sqrt((r[r>r.max()*.12]**2).mean()));y=np.tanh(y*1.1)/1.1
    out=out or f'voice/{i:02d}.wav';sf.write(out,y,SR)
    # when each word begins
    W=S.L[i][1].split();sy=[s for s,*_ in SONG[i] if s];w=[];k=0
    for q0 in W:
        L=len(AL.nz(q0));w.append([round(ts[k],3),q0]);n0=0
        while n0<L and k<len(sy):n0+=len(AL.nz(sy[k]));k+=1
    if out.startswith('voice/'):json.dump(w,open(f'voice/{i:02d}.json','w'),ensure_ascii=False)
    print(i,round(len(y)/SR,2),'fit',round(float(fit),2),hd,w)
if __name__=='__main__':
    for i in SONG:sing(f'rec/song_{i:02d}.wav',i)
    # line 20 is the opening of line 6, note for note: her brother sings the very same thing
    x=sf.read('voice/06.wav')[0];w=json.load(open('voice/06.json'))[:4];n=int((sum(d for *_,d in MEEN)*SLOW+.05)*SR);x=x[:n].copy();x[-3000:]*=np.linspace(1,0,3000);sf.write('voice/20.wav',x,SR);json.dump(w,open('voice/20.json','w'),ensure_ascii=False)
