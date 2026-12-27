"""Arabic speech tools. script.json = {"lines":[["n","text"],["k","text"],...], "gaps":{"9":0.75}}
  python3 speech.py temp                      temporary voices for every line -> voice/NN.wav
  python3 speech.py cut n narrator.wav        cut a long recording of speaker n (Gemini etc.) into its lines
  python3 speech.py cut k shopkeeper.wav      ... and speaker k
  python3 speech.py cut all everyone.wav      one recording with all speakers in script order
  python3 speech.py cut 6,7,8 part.wav        a recording that holds only these lines
  python3 speech.py time                      voice/NN.wav -> audio/voice.wav + audio/tl.json (line, word and loudness times)"""
import signal,sys,glob,re,json,difflib,os,numpy as np,soundfile as sf
signal.signal(signal.SIGPIPE,signal.SIG_DFL);SR=44100;M='/tmp/ar/m/';P=json.load(open('script.json'));L=P['lines'];TEMP={'b':(3,1.0),'d':(9,1.0),'n':(1,1.12),'k':(9,.98),'f':(1,1.12),'m':(4,1.0),'g':(3,1.0),'j':(3,.95)}
nz=lambda x:re.sub(r'[^\u0621-\u064a]','',x).replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي')
sim=lambda a,b:difflib.SequenceMatcher(None,nz(a),nz(b)).ratio()
def asr():
    import sherpa_onnx as s;w=glob.glob(M+'*whisper-small')[0]+'/small-';r=s.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',language='ar',num_threads=1)
    def f(x,sr=SR):st=r.create_stream();st.accept_waveform(sr,x.astype('float32'));r.decode_stream(st);return st.result.text
    return f
def read(p):
    x,sr=sf.read(p,always_2d=True);x=x.mean(1)
    if sr!=SR:import librosa;x=librosa.resample(x,orig_sr=sr,target_sr=SR)
    return x/np.abs(x).max()*.9
def rms(x,n=441):return np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)])
def tight(x):e=np.where(rms(x)>.012)[0];return x[max(0,e[0]*441-600):e[-1]*441+3000]
def temp():
    import sherpa_onnx as s;d=glob.glob(M+'*supertonic*')[0]+'/';t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=d+'duration_predictor.int8.onnx',text_encoder=d+'text_encoder.int8.onnx',vector_estimator=d+'vector_estimator.int8.onnx',vocoder=d+'vocoder.int8.onnx',tts_json=d+'tts.json',unicode_indexer=d+'unicode_indexer.bin',voice_style=d+'voice.bin'),num_threads=1)));hear=asr()
    only=[int(q) for q in sys.argv[2:]]
    for i,(v,x) in enumerate(L):
        if only and i not in only:continue
        best=(-1,)
        for k in range(4):
            g=s.GenerationConfig();g.sid,sp=TEMP[v];g.speed=sp+.02*k;g.num_steps=14;g.extra={'lang':'ar'};w=np.array(t.generate(x,g).samples);h=hear(w);q=sim(x,h)
            if q>best[0]:best=(q,w,h)
            if q>.98:break
        sf.write(f'voice/{i:02d}.wav',tight(best[1]),SR);print(i,v,round(best[0],2),best[2],flush=True)
def cut(who,path):
    """Split on pauses, recognise each piece, then give runs of neighbouring pieces to the lines in order (dynamic programming)."""
    x=read(path);e=rms(x);q=e<max(.008,np.percentile(e,95)*.05);pc=[];a=None;run=0
    for i,s in enumerate(np.append(q,[True]*30)):
        if not s:
            if a is None:a=i
            run=0
        elif a is not None:
            run+=1
            if run>=16:pc.append((a,i-run+1));a=None
    pc=[p for p in pc if p[1]-p[0]>8];hear=asr();want=[int(q) for q in who.split(',')] if who[0].isdigit() else [i for i,l in enumerate(L) if who in('all',l[0])];T=[hear(np.pad(x[max(0,a*441-1500):b*441+2500],(0,16000))) for a,b in pc];n,m=len(pc),len(want);print(len(pc),'pieces for',m,'lines')
    S=np.full((m+1,n+1),-1e9);S[0,:]=0;B={}
    for j in range(1,m+1):
        for e_ in range(1,n+1):
            if S[j,e_-1]>S[j,e_]:S[j,e_]=S[j,e_-1];B[j,e_]=None
            for s in range(max(0,e_-7),e_):
                c=S[j-1,s]+sim(L[want[j-1]][1],' '.join(T[s:e_]))*len(nz(L[want[j-1]][1]))**.5
                if c>S[j,e_]:S[j,e_]=c;B[j,e_]=s
    j,e_=m,n;low=[]
    while j>0:
        s=B.get((j,e_))
        if s is None:e_-=1;continue
        i=want[j-1];w=x[max(0,pc[s][0]*441-900):pc[e_-1][1]*441+3500];sf.write(f'voice/{i:02d}.wav',w,SR);t=' '.join(T[s:e_]);r=sim(L[i][1],t);low+=[i] if r<.75 else [];print(i,round(r,2),t);j-=1;e_=s
    print('LISTEN TO / REDO LINES:',sorted(low) if low else 'none')
def time():
    W=lambda q:len(nz(q))+1.2;G=P.get('gaps',{});t=P.get('lead',.08);out=[];words=[];mix=[]
    for i,(v,x) in enumerate(L):
        J=f'voice/{i:02d}.json'
        if os.path.exists(J):                                  # timing measured on the recording by align.py
            w=sf.read(f'voice/{i:02d}.wav')[0];d=len(w)/SR;ws=[[round(t+a,3),q] for a,q in json.load(open(J))];out.append([round(t,3),round(t+d,3)]);words.append(ws);mix.append((t,w));t+=d+G.get(str(i),.10);continue
        w=read(f'voice/{i:02d}.wav');d=len(w)/SR-.05;e=rms(w);th=max(.006,e.max()*.045);sil=[];s=None
        for k,q in enumerate(e<th):
            if q and s is None:s=k
            if not q and s is not None:
                if k-s>=6 and s>3:sil.append((s/100,k/100))
                s=None
        cl=[c.split() for c in re.split(r'(?<=[،.:؟!])\s+',x)];tot=sum(W(q) for c in cl for q in c);voiced=d-sum(b-a for a,b in sil);acc=0;bd=[(0,0)]
        for c in cl[:-1]:
            acc+=sum(W(q) for q in c);tg=acc/tot*voiced;best=None
            for a,b in sil:
                f=a-sum(q-p for p,q in sil if q<=a);z=abs(f-tg)-.6*min(.4,b-a)
                if a>=bd[-1][1]-.01 and abs(f-tg)<.55 and(best is None or z<best[0]):best=(z,a,b)
            if best:bd.append(best[1:])
            else:p=min(d,bd[-1][1]+sum(W(q) for q in c)/tot*voiced);bd.append((p,p))
        bd.append((d,d));ws=[]
        for j,c in enumerate(cl):
            k,b=bd[j][1],bd[j+1][0];n=sum(W(q) for q in c);st=k
            for q in c:ws.append([round(t+k,3),q]);k+=W(q)/n*(b-st)
        out.append([round(t,3),round(t+d,3)]);words.append(ws);mix.append((t,w));t+=d+G.get(str(i),.10)
    E=round(t+P.get('tail',1.5),2);tr=np.zeros(int((E+1)*SR))
    for a,w in mix:s=int(a*SR);tr[s:s+len(w)]+=w
    sf.write('audio/voice.wav',tr,SR);n=SR//30;env=[float(np.sqrt((tr[i:i+n]**2).mean())) for i in range(0,len(tr)-n,n)]
    pin=[[0,0]]
    if os.path.exists('audio/tl_ref.json'):                    # real time <-> story time: line edges plus the words the picture is cued to
        r=json.load(open('audio/tl_ref.json'));K=P.get('pins',[])
        for i in range(len(L)):
            for q in [[out[i][0],r['L'][i][0]]]+[[words[i][b][0],r['W'][i][b][0]] for a,b in K if a==i]+[[out[i][1],r['L'][i][1]]]:
                if q[0]>pin[-1][0]+.06 and q[1]>pin[-1][1]+.06:pin.append(q)
    json.dump({'PIN':pin,'L':out,'W':words,'END':E,'env':[round(q/max(env),3) for q in env]},open('audio/tl.json','w'),ensure_ascii=False);print('length',E)
    for i,(o,w) in enumerate(zip(out,words)):print(i,o,' '.join(f'{q}@{a:.2f}' for a,q in w))
if __name__=='__main__':{'temp':temp,'time':time}.get(sys.argv[1],lambda:cut(sys.argv[2],sys.argv[3]))()
