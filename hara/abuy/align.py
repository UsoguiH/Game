"""Cut recordings into script lines with letter-accurate timing.
  python3 align.py 0-5 a.wav   6-12 b.wav   13,20,22 old.wav ...     -> voice/NN.wav + voice/NN.json (word times)"""
import sys,glob,re,json,difflib,numpy as np,soundfile as sf,sherpa_onnx as so,speech as sp
SR=44100;d=glob.glob('/tmp/ar/m/*omnilingual*')[0]+'/';R=so.OfflineRecognizer.from_omnilingual_asr_ctc(model=d+'model.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
L=sp.L;nz=lambda x:re.sub(r'[^\u0621-\u064a]','',x).translate(str.maketrans('أإآةىؤئظصقط','اااهيويضسكت'))
def letters(x,a):
    st=R.create_stream();st.accept_waveform(SR,np.pad(x,(4410,8820)).astype('float32'));R.decode_stream(st);q=st.result;return [(nz(c),t-.1+a) for c,t in zip(q.tokens,q.timestamps) if nz(c)]
def hear(x):
    e=sp.rms(x);q=e<max(.006,np.percentile(e,95)*.04);P=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]:j+=1
        if q[i] and j-i>=12:P.append((i+j)/200)
        i=j
    best=None
    for tgt in(3.0,4.5,6.5):                                        # three ways to chunk; keep, per stretch of time, the one that hears most
        c=[0]
        for p in P:
            if p-c[-1]>tgt:c.append(p)
        c.append(len(x)/SR);o=[]
        for a,b in zip(c,c[1:]):o+=letters(x[int(a*SR):int(b*SR)],a)
        yield o,P
def match(T,O):
    n,m=len(T),len(O);D=np.zeros((n+1,m+1));D[:,0]=-np.arange(n+1)*.6;D[0]=-np.arange(m+1)*.5
    for i in range(1,n+1):
        for j in range(1,m+1):D[i,j]=max(D[i-1,j-1]+(1.2 if T[i-1]==O[j-1][0] else -.35),D[i-1,j]-.6,D[i,j-1]-.5)
    i,j=n,m;w=[None]*n
    while i>0 and j>0:
        if abs(D[i,j]-(D[i-1,j-1]+(1.2 if T[i-1]==O[j-1][0] else -.35)))<1e-6:
            w[i-1]=(O[j-1][1],T[i-1]==O[j-1][0]);i-=1;j-=1
        elif abs(D[i,j]-(D[i-1,j]-.6))<1e-6:i-=1
        else:j-=1
    return w,D[n,m]
def ids(s):
    o=[]
    for q in s.split(','):a,*b=q.split('-');o+=range(int(a),int((b or [a])[0])+1)
    return o
def go(want,path):
    x=sp.read(path);W=[(i,k,q) for i in want for k,q in enumerate(L[i][1].split())];T=''.join(nz(q) for *_,q in W);best=None
    for O,P in hear(x):
        w,s=match(T,O)
        if best is None or s>best[1]:best=(w,s,O)
    w=best[0];good=[t for t in w];t=np.array([q[0] if q else np.nan for q in w]);ok=~np.isnan(t);t=np.maximum.accumulate(np.interp(np.arange(len(t)),np.where(ok)[0],t[ok]));e=sp.rms(x);k=0;st=[]
    for i,j,q in W:n=len(nz(q));st.append((i,j,q,t[k],t[k+n-1],np.mean([bool(g and g[1]) for g in w[k:k+n]])));k+=n
    edge=[0.]
    for a,b in zip(st,st[1:]):
        if a[0]!=b[0]:
            lo,hi=int((a[4]+.02)*100),int((b[3]+.02)*100);hi=max(hi,lo+3);seg=np.convolve(e,np.ones(3)/3,'same')[lo:hi];mn=seg.min();run=np.where(seg<=max(mn*1.6,.006))[0];edge.append((lo+np.median(run))/100)
    edge.append(len(x)/SR)
    for z,i in enumerate(want):
        a,b=edge[z],edge[z+1];y=x[int(a*SR):int(b*SR)].copy();_e=sp.rms(y);f=np.where(_e>min(.012,.12*_e.max()))[0];s0=max(0,f[0]/100-.03);s1=min(len(y)/SR,f[-1]/100+.09)
        y=y[int(s0*SR):int(s1*SR)];r=int(.012*SR);y[:r]*=np.linspace(0,1,r);y[-r:]*=np.linspace(1,0,r);sf.write(f'voice/{i:02d}.wav',y,SR);ww=[[round(max(0,q[3]-a-s0-.03),3),q[2]] for q in st if q[0]==i];ww[0][0]=0 if ww[0][0]<.45 else ww[0][0];json.dump(ww,open(f'voice/{i:02d}.json','w'),ensure_ascii=False)
        sc=np.mean([q[5] for q in st if q[0]==i]);print(f"{i:2d} {len(y)/SR:5.2f}s fit {sc:.2f}{'  <- check' if sc<.55 else ''}",' '.join(f'{q}@{u:.2f}' for u,q in ww),flush=True)
if __name__=='__main__':
    A=sys.argv[1:]
    for q,p in zip(A[::2],A[1::2]):go(ids(q),p)
