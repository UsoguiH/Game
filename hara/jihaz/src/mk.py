import re
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y,n=1):
    assert x in a,x[:60];return a.replace(x,y)
head=r(head,"import {T} from './sets.js';","import {T,ITEMS} from './sets.js';")
head=r(head,"import {man,","import {buildDallah} from './dallah.js';\nimport {buildSaah,RUG,CH,DR,LT} from './saah.js';\nimport {buildMakan} from './makan.js';\nimport {buildJihaz,WX,WY,FZ,BX,NS,TOP,MX,KX,RDX,CR,ST,PF,BD,WR,BWX} from './jihaz.js';\nimport {man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);buildDallah(scene,w);buildSaah(scene,w);buildMakan(scene,w);buildJihaz(scene,w);")
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5,6,7,8].map(()=>new Bill())")
head=head.replace('«صرت أفهم القطاوة»','«جهاز أخوي الصغير»')
tail=r(tail,"get('end')||152.6","get('end')||140.3")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[[.25,3.3,3]];",tail)
tail=r(tail,"w.silReset();","w.silReset();w.dalReset();w.sahReset();w.makReset();w.jihReset();")
tail=r(tail,".replace(/[،.:\\-–—ـ]/g,'')]",".replace(/[،.:\\-–—ـ]/g,'').replace('ثلاث','٣')]")
tail=r(tail,'cards(X,t);X.restore();caption(RT);','cards(X,t);X.restore();if(t<BLACK)caption(RT);')
import json
R=json.load(open('audio/tl_ref.json'));ref='const RL='+json.dumps(R['L'])+',RW='+json.dumps([[q[0] for q in l] for l in R['W']])+';\n'
open('film.js','w').write(head+ref+open('src/shots.js').read()+tail)
