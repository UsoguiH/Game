"""parts 2 and 3: the man under the water, the gaps between the lines, a hair faster in the last part"""
import soundfile as sf,json,numpy as np,subprocess,glob,sys
SR=44100
x,_=sf.read('p2/voice/raw/07.wav')
def low(a,b,r=.725):
    y=x[int(a*SR):int(b*SR)].copy();n=int(.018*SR);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);return np.interp(np.arange(0,len(y),r),np.arange(len(y)),y)
out=np.zeros(int(3.75*SR));W=[]
for t,(a,b),s in((0,(.19,.47),'«…حى…'),(.85,(1.15,1.44),'…حى…'),(1.75,(1.80,2.38),'…ما عندك…'),(2.95,(2.87,3.36),'أخت…»')):
    y=low(a,b);y*=.115/np.sqrt((y[np.abs(y)>.01]**2).mean());i=int(t*SR);out[i:i+len(y)]+=y
    if 'عندك' in s:W+=[[t,'…ما'],[t+.33,'عندك…']]
    else:W.append([t,s])
sf.write('p2/voice/07.wav',np.tanh(out),SR);json.dump(W,open('p2/voice/07.json','w'),ensure_ascii=False)
# the same man heard clearly, for part 3: the whole word
y=np.concatenate([low(.02,.47),np.zeros(int(.25*SR)),low(.98,1.44)]);sf.write('p3/voice/man.wav',y*.115/np.sqrt((y[np.abs(y)>.01]**2).mean()),SR)
G2=[.15,.3,.35,.35,.3,.2,.25,.45,.2,.15,.4,.3,.75,.45,.65,.35,.2,.35,.55,.15,.25,.35,.45,.45,.35,.3,.25,.45,.35,.15,.2,.3,.15,.3,.0,.05,.35,.3,.45,.35,.25,.2,.25,.2,.35,.35,.05,.1,.2,.3,.2,.55,.25,.2,.35,.55,.15,.1,.15,.5,.15,.4,.15,.12,.12,.12,.3,.2,.3,.5,.3,.3,.15,.2,.15]
G3=[.15,.35,.35,.15,.15,.2,.4,.1,.05,.2,.5,.15,.5,.35,.25,.3,.25,.15,.6,.35,.3,.4,.25,.45,.15,.15,.4,.05,.1,.35,.2,.35,.1,.1,.3,.25,.15,.3,.25,.3,.45,.2,.25,.25,.25,.3,.35,1.0,.7,.9,.7,.35,.25,.55,.45,.1,.35,.2,.15,.3,.25,.4,.3,.35,.25,.45,.3,.25,.2,.5,.4,.5]
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.
for p,g,tail in(('p2',G2,2.75),('p3',G3,2.95)):
    d=json.load(open(p+'/script.json'));assert len(g)==len(d['lines'])-1,(p,len(g));d['gaps']={str(i):v for i,v in enumerate(g)};d['tail']=tail;d['lead']=.08;json.dump(d,open(p+'/script.json','w'),ensure_ascii=False,indent=1)
