import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
def get(u): return json.loads(subprocess.run(['curl','-sS','-A','asset-fetch',u],capture_output=True).stdout)
jobs=[]
def tex(n,res='2k'):
    j=get(f'https://api.polyhaven.com/files/{n}')
    for k,o in [('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('Displacement','disp')]:
        if k in j: jobs.append((j[k][res]['jpg']['url'],f'tex/{n}_{o}.jpg'))
        else: print(n,'missing',k,list(j))
def mod(n):
    j=get(f'https://api.polyhaven.com/files/{n}')['gltf']['1k']['gltf']
    os.makedirs(f'mod/{n}/textures',exist_ok=True)
    jobs.append((j['url'],f'mod/{n}/{n}.gltf'))
    for p,v in j['include'].items():
        os.makedirs(os.path.dirname(f'mod/{n}/{p}'),exist_ok=True); jobs.append((v['url'],f'mod/{n}/{p}'))
T=['rock_boulder_dry','dirty_concrete','quarry_wall','concrete_debris','rusty_metal_04','rusty_metal_02','green_metal_rust','brown_leather','rough_linen','dark_wood','cracked_concrete']
M=['stone_01','moon_rock_01','rock_09','rock_moss_set_01','rock_07','moon_rock_04']
with ThreadPoolExecutor(8) as ex: list(ex.map(tex,T)); list(ex.map(mod,M))
def dl(a):
    r=subprocess.run(['curl','-sSL','-A','asset-fetch','-w','%{http_code}',a[0],'-o',a[1]],capture_output=True,text=True); return a[1],r.stdout,os.path.getsize(a[1])
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(dl,jobs): print(*r)
