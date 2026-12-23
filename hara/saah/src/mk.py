import re
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y,n=1):
    assert x in a,x[:60];return a.replace(x,y)
head=r(head,"import {T} from './sets.js';","import {T,ITEMS} from './sets.js';")
head=r(head,"import {man,","import {buildDallah} from './dallah.js';\nimport {buildSaah,RUG,CH,DR,LT} from './saah.js';\nimport {man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);buildDallah(scene,w);buildSaah(scene,w);")
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5,6,7,8].map(()=>new Bill())")
head=head.replace('«صرت أفهم القطاوة»','«ساعة جدي»')
tail=r(tail,"get('end')||152.6","get('end')||124.8")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[];",tail)
tail=r(tail,"w.silReset();","w.silReset();w.dalReset();w.sahReset();")
open('film.js','w').write(head+open('src/shots.js').read()+tail)
