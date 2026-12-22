import speech as S,numpy as np,soundfile as sf,subprocess
D='/tmp/claude-0/s/696920657915/scratchpad/';SR=44100;x=S.read(D+'old.wav')
# (pieces of his take, pause after each), speed; long pauses, stray breaths and the cough-like chuckle left out
P={6:([(0,1.90,0)],1.17),7:([(2.68,3.72,.07),(4.42,5.80,0)],1.17),14:([(7.70,8.58,.05),(9.46,11.30,0)],1.17),21:([(13.64,14.92,.16),(15.29,15.60,0)],1.10)}
for i,(seg,k) in P.items():
    o=[]
    for a,b,g in seg:
        y=x[int(a*SR):int(b*SR)].copy();e=S.rms(y);f=np.where(e>max(.006,e.max()*.03))[0];y=y[max(0,f[0]*441-900):min(len(y),f[-1]*441+2200)];n=500;y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);o+=[y,np.zeros(int(g*SR))]
    sf.write(D+'t.wav',np.concatenate(o+[np.zeros(4000)]),SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i',D+'t.wav','-af',f'rubberband=tempo={k}:formant=preserved:transients=smooth:pitchq=quality',D+f'k{i}.wav'],check=True);print(i,sf.info(D+f'k{i}.wav').duration)
