"""Clay preview of the baked motion through the real cameras.  python clay.py sheet out.jpg a b step | movie out.mp4"""
import sys,multiprocessing as mp; from cams import *; import fastview as fv,cv2
from actors import load,rigof,skinV,BI,D2,BONES; from show import swordgeo
X={}
def prep():
    for w in('hero','king'):
        z=np.load(f'{D2}/anim_{w}.npz'); r,_=rigof(w); m=load(w); g=swordgeo(load('gsword'),w=='king'); X[w]=dict(M=z['M'],B=list(z['bones']),t=z['t'],si=z['si'],r=r,m=m,T=fv.tris(m),g=g['P'],gT=fv.tris(g))
    a=np.linspace(0,2*np.pi,33)[:-1]; X['disc']=np.r_[[[0,0,.05]],np.stack([.37*np.cos(a),.37*np.sin(a),0*a],1)],np.array([[0,i+1,(i+1)%32+1] for i in range(32)])
def frame(f,W=480,H=201):
    it=[]; F={}
    for w,c in(('hero',(70,70,78)),('king',(60,150,200))):
        x=X[w]; i=int(np.argmin(np.abs(x['t']-f)+(x['t']>f+.1)*9)); M={b:x['M'][i,j] for j,b in enumerate(x['B'])}; S=x['r'].skinmats(M); it.append((skinV(x['m'],S),x['T'],c)); G=M['weapon']; it.append((x['g']@G[:3,:3].T+G[:3,3],x['gT'],(60,60,235) if w=='hero' else (235,235,240))); F[w]=M['head'][:3,3]
        if w=='king': G=M['shield']; it.append((X['disc'][0]@G[:3,:3].T+G[:3,3],X['disc'][1],(60,190,90)))
        si=int(x['si'][i])
    g=np.array([[a,b,0] for a in np.linspace(-6,6,25) for b in np.linspace(-4,9,27)]); q=[(i*27+j,i*27+j+1,(i+1)*27+j) for i in range(24) for j in range(26) if (i+j)%2==0]+[((i+1)*27+j+1,i*27+j+1,(i+1)*27+j) for i in range(24) for j in range(26) if (i+j)%2==0]; it.insert(0,(g,np.array(q),(140,165,150)))
    F['mid']=(F['hero']+F['king'])/2; L,T,lens,roll,fs,fo=camera(si,f,F); im=fv.draw(it,*fv.look(L,T,roll),lens/36*W,W,H); cv2.putText(im,f'{f} {SHOTS[si][0]}',(4,14),0,.45,(0,0,200),1,cv2.LINE_AA); return im
if __name__=='__main__':
    prep(); 
    if sys.argv[1]=='sheet':
        a,b,s=map(int,sys.argv[3:6]); n=int(sys.argv[6]) if len(sys.argv)>6 else 6
        with mp.get_context('fork').Pool(4) as p: I=p.map(frame,range(a,b,s))
        while len(I)%n: I.append(I[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
    else:
        import subprocess; W,H=960,402
        import functools
        with mp.get_context('fork').Pool(4) as p:
            q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-crf','20','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
            for im in p.imap(functools.partial(frame,W=W,H=H),range(NF),chunksize=4): q.stdin.write(im.tobytes())
            q.stdin.close(); q.wait()
