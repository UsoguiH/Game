import re
s=open('../kamera/film.js').read();b=open('../bab/src/shots.js').read()
i=s.index('// ================= PHOTOGRAPHS');g=lambda r,q=s:re.search(r,q).group(0)
p0=s.index('// ---- people\nconst ROADC');p1=s.index('const PHC=()=>')
head=s[:i].replace("import {buildDukkan,OFF} from './dukkan.js';\n","import {buildBab,HZ} from './bab.js';\nimport {buildQatawa,gy,RY,NEST} from './qatawa.js';\nimport {kat,KATS,SUKKAR,JARA,MUDIR,ASWAD,head as katHead} from './cats.js';\n").replace("buildKamera(scene,w);buildDukkan(scene,w,R);","buildKamera(scene,w);buildBab(scene,w);buildQatawa(scene,w);").replace('«الكاميرا»','«صرت أفهم القطاوة»')
tail=s[s.index('// ---- captions: at most two words'):]
tail=tail.replace("get('end')||150.1","get('end')||152.6").replace("const FAST=[[.62,1.7,7]];","const FAST=[[1.9,4.4,6]];")
tail=tail.replace("w.cam3.visible=w.gcar.visible=w.shade.visible=false;w.duk.visible=false;w.cutOpen(false);w.lotShow(true);shiftPalms(0);w.sets.shop.position.set(0,0,0);","w.cam3.visible=w.gcar.visible=w.shade.visible=false;w.silReset();w.sets.mamar.position.set(0,0,0);w.nOut.visible=false;w.sp.forEach(m=>m.visible=false);ns=0;w.ten.visible=w.desk.visible=w.hDoor.visible=false;")
tail=tail.replace("w.sheets.forEach(m=>m.visible=true);w.shard.scale.set(1,1,1);poolsBack();if(w.ramp)w.ramp.visible=false;","poolsBack();").replace("timeCard(X,t)","cards(X,t)")
q=re.search(r'const bills=\(\)=>\{.*\};\n',tail);assert q
tail=tail.replace(q.group(0),q.group(0).rstrip()[:-2]+"for(const m of w.sp)if(m.visible)m.rotation.y=Math.atan2(cam.position.x-m.position.x,cam.position.z-m.position.z);};\n")
assert 'silReset' in tail and 'cards(X,t)' in tail and 'cutOpen' not in tail
keep=''.join(g(r+r'.*\n',b) for r in(r'const noSh=',r'function bedR\(',r'const blanket='))
looks=g(r' roomN:\{.*\n',b)+g(r' roomL:\{.*\n',b)+g(r' roomD:\{.*\n',b)
LN=g(r'const LN=.*\n',b)
open('film.js','w').write(head+g(r'const flashK=.*\n')+g(r'const white=.*\n')+s[p0:p1]+g(r'(const poolsBack=|function poolsBack).*\n')+'let ns=0;\n'+g(r'const speed=.*\n')+LN+'Object.assign(LOOK,{\n'+looks+'});\n'+keep+open('src/shots.js').read()+tail)
