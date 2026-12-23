import re
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y,n=1):
    assert x in a,x[:60];return a.replace(x,y)
head=r(head,"import {T} from './sets.js';","import {T,ITEMS} from './sets.js';")
head=r(head,"import {man,","import {buildDallah,D0,TR,certT} from './dallah.js';\nimport {man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);buildDallah(scene,w);")
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5,6,7,8].map(()=>new Bill())")
head=head.replace('«صرت أفهم القطاوة»','«دلّة جدتي»')
tail=r(tail,"get('end')||152.6","get('end')||138.4")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[[1.3,2.3,5],[3.7,4.95,6]];",tail)
tail=r(tail,"w.silReset();","w.silReset();w.dalReset();")
open('film.js','w').write(head+open('src/shots.js').read()+tail)
