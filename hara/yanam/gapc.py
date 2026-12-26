# common part of out/gap.py: voice over bed for every line, then the levels of the moments in MOM (name, start, seconds)
import json,soundfile as sf,numpy as np
t=json.load(open('audio/tl.json'));L=t['L'];W=t['W'];rd=lambda n:sf.read('audio/%s.wav'%n)[0];m=rd('mix').mean(1);b=rd('mix_bed').mean(1);u=rd('mix_mus').mean(1);sr=44100
S=lambda i:L[i][0];E=lambda i:L[i][1];A=lambda i,k:W[i][k][0];db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1);seg=lambda x,a,d:x[int(a*sr):int((a+d)*sr)]
def run(MOM,sil=()):
    G=[]
    for l in L:p,q=int(max(0,l[0]-.05)*sr),int((l[1]+.05)*sr);G.append(20*np.log10(np.sqrt((m[p:q]**2).mean())/np.sqrt((b[p:q]**2).mean()+1e-12)))
    print('len',len(m)/sr,'peak',abs(m).max(),'nan',np.isnan(m).any(),'median gap %.1f'%np.median(G),'low:',[(i,round(float(g),1)) for i,g in enumerate(G) if g<9.5 and i not in sil])
    print('bed:',[(k,db(seg(b,k,5))) for k in range(0,int(len(m)/sr)-4,5)])
    for n,a,d in MOM:print('%-22s mix %6.1f mus %6.1f fx+mus %6.1f'%(n,db(seg(m,a,d)),db(seg(u,a,d)),db(seg(b,a,d))))
