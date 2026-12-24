import time,sys; t=time.time()
from preview import *; import warden
b,m=warden.build(); r=m.done(); print('verts',len(r['P']),'faces',len(r['F']),time.time()-t)
sc=clear(); studio(sc); mats=simple_mats(list(r['mats'])); mesh_obj('w',r['P'],r['F'],r['M'],mats)
v=sys.argv[1] if len(sys.argv)>1 else 'all'
T='/tmp/fs/pv_'
S=[((0,-4.2,1.2),(0,0,1.0),60),((3.4,-2.4,1.3),(0,0,1.0),60),((0.6,4.2,1.5),(0,0,1.0),60),((.5,-1.3,1.85),(0,0,1.62),60)]
i=int(v); shoot(sc,T+f'w{i}.png',*S[i][:2],lens=S[i][2],res=(480,720),spp=8); print(time.time()-t)
