import numpy as np, cv2
rng=np.random.default_rng(7)
def noise(h,w,cx,cy,seed,octs=5,wrap=True):
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); a=1;tot=0
    for o in range(octs):
        gx,gy=int(cx*2**o),int(cy*2**o)
        g=r.random((gy+3,gx)).astype(np.float32); g=np.concatenate([g,g[:,:3]],1)
        X=(np.arange(w)/w*gx).astype(np.float32); Y=(np.arange(h)/h*gy).astype(np.float32)
        xi=X.astype(int); yi=Y.astype(int); fx=X-xi; fy=Y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
        A=g[yi][:,xi];B=g[yi][:,xi+1];C=g[yi+1][:,xi];D=g[yi+1][:,xi+1]
        out+=a*((A*(1-fx)+B*fx)*(1-fy)[:,None]+(C*(1-fx)+D*fx)*fy[:,None]); tot+=a; a*=.5
    return out/tot
def warp(n,dx,dy): 
    h,w=n.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    return cv2.remap(n,(X+dx)%w,np.clip(Y+dy,0,h-1),cv2.INTER_LINEAR)
hexc=lambda s:np.array([int(s[i:i+2],16) for i in (1,3,5)],np.float32)
def ramp(t,stops):
    t=t[...,None]; out=np.zeros(t.shape[:-1]+(3,),np.float32)+hexc(stops[0][1])
    for (a,ca),(b,cb) in zip(stops,stops[1:]):
        k=np.clip((t-a)/(b-a),0,1); out=np.where(t>=a,hexc(ca)*(1-k)+hexc(cb)*k,out)
    return out
S=lambda x,a,b:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def save(n,im): cv2.imwrite(f'assets/{n}',cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,94])
def sky(name,grad,cl,cover,seed,moon=None,stars=False):
    h,w=1024,3072   # dome: top row = zenith, bottom = horizon
    v=np.linspace(0,1,h,dtype=np.float32)[:,None]*np.ones((1,w),np.float32)
    img=ramp(v,grad)
    a=noise(h,w,7,5,seed); b=noise(h,w,9,7,seed+1); c=noise(h,w,14,12,seed+2,4)
    n=warp(noise(h,w,8,8,seed+3,5),(a-.5)*520,(b-.5)*260)
    big=noise(h,w,5,3,seed+4,3)
    d=n+.55*(big-.5)
    if stars:
        st=np.zeros((h,w),np.float32); 
        for _ in range(700): cv2.circle(st,(int(rng.integers(w)),int(rng.integers(int(h*.8)))),int(rng.integers(1,3)),float(rng.uniform(.3,1)),-1,cv2.LINE_AA)
        img=img+st[...,None]*170
    if moon:
        X,Y=np.meshgrid(np.arange(w),np.arange(h)); r=np.hypot(X-moon[0]*w,(Y-moon[1]*h)*1.5)
        img=img+np.exp(-r/130)[...,None]*np.array([120,140,165]); img=np.where((r<52)[...,None],np.array([250,250,240.]),img)
    # layered painted clouds: soft outer body, lit rim, shaded belly
    shade=warp(d,np.zeros_like(d)+26,np.zeros_like(d)-34)     # light from upper side
    m=S(d,cover,cover+.035); lit=np.clip((d-shade)*7+.5,0,1)
    lit=np.round((lit*.8+c*.35)*5)/5; lit=cv2.GaussianBlur(lit.astype(np.float32),(0,0),2.2)
    col=ramp(np.clip(lit,0,1),cl)
    fade=1-S(v,.90,1.0)
    k=(m*fade*.96)[...,None]
    img=img*(1-k)+col*k
    st=noise(h,w,60,200,seed+9,2)-.5
    img=img*(1+st[...,None]*.05)
    save(name,img)
sky('sky_day.jpg',[(0,'#0b4fb8'),(.45,'#1f78dc'),(.75,'#6fb0ea'),(.93,'#f4dcb8'),(1,'#f6cf98')],
    [(0,'#5a5f8f'),(.3,'#8386b4'),(.55,'#b9b4d4'),(.8,'#efe6ea'),(1,'#fffaf0')],.545,11)
sky('sky_dawn.jpg',[(0,'#3c5aa8'),(.4,'#7d86c4'),(.7,'#e7a68f'),(.9,'#ffcf86'),(1,'#ffe3a4')],
    [(0,'#6a5488'),(.35,'#b0769a'),(.6,'#ee9d86'),(.85,'#ffd29a'),(1,'#fff2cf')],.55,31)
sky('sky_night.jpg',[(0,'#070d22'),(.5,'#15264a'),(.8,'#2d4a74'),(1,'#5a7894')],
    [(0,'#131d38'),(.4,'#24365a'),(.7,'#3f5a80'),(1,'#8fa9c0')],.56,51,moon=(.30,.52),stars=True)
# palm bark tile: 12 staggered leaf-base scars around, 12 rows
N=2048; R=12
Y,X=np.meshgrid(np.arange(N,dtype=np.float32)/N,np.arange(N,dtype=np.float32)/N,indexing='ij')
wob=noise(N,N,10,10,3,3); wob2=noise(N,N,12,9,4,3)
u=X*R+(wob-.5)*.34; v=(1-Y)*R+(wob2-.5)*.30      # v up
row=np.floor(v); fy=v-row; off=(row%2)*.5
cu=u+off; ci=np.floor(cu); fx=cu-ci-.5
rnd=np.random.default_rng(5).random((64,64)); rr=rnd[(row.astype(int)%12),(ci.astype(int)%12)].astype(np.float32)
edge=.5-.30*(1-fy)**1.6                       # shield: narrow foot, wide top
inside=S(edge-np.abs(fx),-.01,.05)
top=S(fy,.90,.97)
fib=noise(N,N,230,14,8,3); fib2=noise(N,N,90,8,9,3)
t=.16+.50*fy**1.1+.22*(rr-.5)+.34*(fib-.5)+.22*(fib2-.5)-.35*np.abs(fx)**2*2
t=t*inside+(-.02+.12*fib)*(1-inside)
t=t*(1-top)+(.93+.2*(fib-.5))*top*S(edge-np.abs(fx),-.01,.03)+0*top
line=np.exp(-((np.abs(fx)-edge)/.022)**2)*(1-top*.6); t=t-.45*line
lip=np.exp(-((fy-.04)/.05)**2); t=t-.30*lip
bark=ramp(np.clip(t,0,1),[(0,'#24130f'),(.18,'#4a2a1c'),(.42,'#8a5a35'),(.66,'#bd8a52'),(.85,'#e3b97c'),(1,'#fbe0ae')])
save('bark.jpg',bark)
# sand
n=2048; a=noise(n,n,6,6,21,4); X,Y=np.meshgrid(np.arange(n,dtype=np.float32)/n,np.arange(n,dtype=np.float32)/n)
ph=(Y*46+ (a-.5)*9 + np.sin(X*2*np.pi*2)*.8)*2*np.pi
rip=(np.sin(ph)*.5+.5)**1.6; brk=S(noise(n,n,9,9,22,3),.38,.62)
t=.5+.26*(rip-.5)*brk+.35*(noise(n,n,8,8,23,5)-.5)+.12*(noise(n,n,300,300,24,2)-.5)
save('sand.jpg',ramp(np.clip(t,0,1),[(0,'#a9683c'),(.35,'#d0935a'),(.55,'#e6b476'),(.78,'#f5cf93'),(1,'#ffe8b8')]))
# mud wall
t=.5+.5*(noise(n,n,10,26,41,5)-.5)+.22*(noise(n,n,120,60,42,3)-.5)+.18*(noise(n,n,4,4,43,3)-.5)
cr=np.abs(noise(n,n,9,9,44,4)-.5); t=t-.35*np.exp(-(cr/.006)**2)*S(noise(n,n,5,5,45,2),.5,.62)
save('mud.jpg',ramp(np.clip(t,0,1),[(0,'#7d4d30'),(.35,'#b57d51'),(.55,'#cf9a68'),(.75,'#e2b684'),(1,'#f4d5a6')]))
