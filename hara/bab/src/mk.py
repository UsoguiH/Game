import re
s=open('../kamera/film.js').read()
i=s.index('// ================= PHOTOGRAPHS');fl=re.search(r'const flashK=.*\n',s).group(0);wh=re.search(r'const white=.*\n',s).group(0)
p0=s.index('// ---- people\nconst ROADC');p1=s.index('const PHC=()=>')
alley=re.search(r'function alley\(.*\n',s).group(0);speed=re.search(r'const speed=.*\n',s).group(0)
head=s[:i].replace("import {buildDukkan,OFF} from './dukkan.js';\n","import {buildBab,HZ} from './bab.js';\n").replace("buildKamera(scene,w);buildDukkan(scene,w,R);","buildKamera(scene,w);buildBab(scene,w);").replace('«الكاميرا»','«الباب»')
# fly gives its numbers separately, so a flight can also steer by angles
a=head.index('function fly(ks,t,...r){');b=head.index('\n',a);L=head[a:b]
L2=L.replace('function fly(ks,t,...r){','function flyV(ks,t){').replace('setCam(V(o[0],o[1],o[2]),V(o[3],o[4],o[5]),o[6],...r);}','return o;}')+'\nconst fly=(ks,t,...r)=>{const o=flyV(ks,t);setCam(V(o[0],o[1],o[2]),V(o[3],o[4],o[5]),o[6],...r);};'
assert 'return o;}' in L2
head=head[:a]+L2+head[b:]
tail=s[s.index('// ---- captions: at most two words'):]
tail=tail.replace("get('end')||150.1","get('end')||150.0").replace("const FAST=[[.62,1.7,7]];","const FAST=[[.35,2.5,7]];")
tail=tail.replace("w.cam3.visible=w.gcar.visible=w.shade.visible=false;w.duk.visible=false;w.cutOpen(false);w.lotShow(true);shiftPalms(0);w.sets.shop.position.set(0,0,0);","w.cam3.visible=w.gcar.visible=w.shade.visible=false;w.silReset();w.sets.mamar.position.set(0,0,0);w.nOut.visible=false;")
tail=tail.replace("w.sheets.forEach(m=>m.visible=true);w.shard.scale.set(1,1,1);poolsBack();if(w.ramp)w.ramp.visible=false;","poolsBack();").replace("timeCard(X,t)","nightCard(X,t)")
assert 'silReset' in tail and 'nightCard' in tail and 'cutOpen' not in tail
pb=re.search(r'const poolsBack=.*\n|function poolsBack.*\n',s);print('poolsBack',pb and pb.group(0)[:300]);print(re.findall(r'.*LAMPT=.*',s)[0][:300])
body=open('src/shots.js').read()
open('film.js','w').write(head+fl+wh+s[p0:p1]+(pb.group(0) if pb else '')+'const LAMPT=[];\n'+speed+alley+body+tail)
