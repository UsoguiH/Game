"""After align.py: shorten long inner pauses, match loudness, optional pitch per speaker (script.json "pitch": {"k": -2.2})."""
import json,glob,os,numpy as np,soundfile as sf,subprocess,speech as sp
SR=44100;P=sp.P;KEEP=float(os.environ.get('KEEP',.24))
for i,(who,_) in enumerate(sp.L):
    if os.environ.get('WHO',who)!=who or os.environ.get('LINES') and str(i) not in os.environ['LINES'].split(','):continue
    f=f'voice/{i:02d}.wav';x,_s=sf.read(f);w=json.load(open(f[:-3]+'json'));e=sp.rms(x);q=e<max(.007,np.percentile(e,95)*.05);o=[];mp=[(0,0)];n=0;k=0
    while k<len(q):
        j=k
        while j<len(q) and q[j]==q[k]:j+=1
        a,b=k*441,(j*441 if j<len(q) else len(x));K=int(KEEP*SR)
        if q[k] and k>0 and j<len(q) and b-a>K:
            h=K//2;c=220;l,r=x[a:a+h].copy(),x[b-h:b].copy();l[-c:]*=np.linspace(1,0,c);r[:c]*=np.linspace(0,1,c);o+=[l,r];mp+=[(a/SR,n/SR),((a+h)/SR,(n+h)/SR),((b-h)/SR,(n+h)/SR)];n+=2*h
        else:o.append(x[a:b]);mp.append((a/SR,n/SR));n+=b-a
        k=j
    mp.append((len(x)/SR,n/SR));y=np.concatenate(o);m=np.array(mp);w=[[round(float(np.interp(t,m[:,0],m[:,1])),3),z] for t,z in w];st=P.get('pitch',{}).get(who,0)
    if st:
        sf.write('/tmp/p.wav',y,SR);r=2**(st/12);subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/p.wav','-af',f'asetrate={int(SR*r)},aresample={SR},atempo={1/r:.5f}','/tmp/q.wav'],check=True);y=sf.read('/tmp/q.wav')[0]
    e=sp.rms(y);y=y*(.115/np.sqrt((e[e>e.max()*.12]**2).mean()));y=np.tanh(y*1.15)/1.15;sf.write(f,y,SR);json.dump(w,open(f[:-3]+'json','w'),ensure_ascii=False);print(i,who,round(len(x)/SR,2),'->',round(len(y)/SR,2))
