"""everything up to the white is the sound that was already delivered: take it from the first cut, and join the new ending to it inside the white"""
import soundfile as sf,numpy as np
SR=44100;T0=126.08;k=int(.10*SR);i=int(T0*SR)
for n in('mix','mix_mus','mix_bed'):
    try:a=sf.read('out/v1/%s.wav'%n)[0]
    except Exception:continue
    b=sf.read('audio/%s.wav'%n)[0];r=np.linspace(0,1,k)[:,None];w=np.sqrt(r);b[:i]=a[:i];b[i:i+k]=a[i:i+k]*(1-r)+b[i:i+k]*r;sf.write('audio/%s.wav'%n,b,SR,subtype=sf.info('audio/%s.wav'%n).subtype)
print('kept to',T0)
