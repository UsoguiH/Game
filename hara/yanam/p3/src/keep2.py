"""everything up to line 67 is the sound that was already delivered (old/end_wires/mix.wav); the new ending joins it in the gap before that line, at the same voice level"""
import soundfile as sf,numpy as np,json
SR=44100;L=json.load(open('audio/tl.json'))['L'];T0=(L[66][1]+L[67][0])/2-.05;k=int(.10*SR);i=int(T0*SR)
a=sf.read('old/end_wires/mix.wav')[0];b=sf.read('audio/mix.wav')[0]
s=slice(int(L[67][0]*SR),int(L[67][1]*SR));v=sf.read('audio/voice.wav')[0];v=v[s]
g=[float((x[s].mean(1)*v).sum()/(v*v).sum()) for x in(a,b)];q=g[0]/g[1];b*=q
pk=np.abs(b).max();b=b if pk<=.84 else np.sign(b)*np.minimum(np.abs(b),.84)
r=np.linspace(0,1,k)[:,None];b[:i]=a[:i];b[i:i+k]=a[i:i+k]*(1-r)+b[i:i+k]*r;sf.write('audio/mix.wav',b,SR);print('joined at %.2f, new part x %.3f, its peak was %.3f'%(T0,q,pk))
