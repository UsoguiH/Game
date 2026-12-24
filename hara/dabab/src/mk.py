import re
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y,n=1):
    assert x in a,x[:60];return a.replace(x,y)
head=r(head,"import {T} from './sets.js';","import {T,ITEMS} from './sets.js';")
head=r(head,"import {man,","import {buildDallah} from './dallah.js';\nimport {buildSaah,RUG,CH,DR,LT} from './saah.js';\nimport {buildMakan} from './makan.js';\nimport {buildJihaz} from './jihaz.js';\nimport {buildWaraqa,NT,STP,SW} from './waraqa.js';\nimport {buildSafirah,HARIS,haris,whis,lant,cord,zill,HWP,GR} from './safirah.js';\nimport {buildDabab,NOU,UMNO,hands,leak,thread,wisp,mixc,PINK,BLUE,GREEN,PURP} from './dabab.js';\nimport {man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);buildDallah(scene,w);buildSaah(scene,w);buildMakan(scene,w);buildJihaz(scene,w);buildWaraqa(scene,w);buildSafirah(scene,w);w.RIMA_=RIMA;buildDabab(scene,w);")
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5,6,7,8].map(()=>new Bill())")
head=r(head,"await document.fonts.load('900 72px Cairo'","await document.fonts.load('700 72px Khat','ريما');await document.fonts.load('400 72px Khat','ريما');await document.fonts.load('900 72px Cairo'")
head=head.replace('«صرت أفهم القطاوة»','«ليلة الضباب»')
tail=r(tail,"get('end')||152.6","get('end')||END_")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[[.05,1.2,2]];",tail)
tail=r(tail,"w.silReset();","w.silReset();w.dalReset();w.sahReset();w.makReset();w.jihReset();w.wrqReset();w.safReset();w.dabReset();")
tail=r(tail,'cards(X,t);X.restore();caption(RT);','cards(X,t);X.restore();if(t<BLACK)caption(RT);')
tail=r(tail,' bills();\n',' bills();w.fogPlace(cam);\n')
tail=r(tail,'w.decal,w.motes]','w.decal,w.motes,w.fogG]')
import json
R=json.load(open('audio/tl_ref.json'));ref='const RL='+json.dumps(R['L'])+',RW='+json.dumps([[q[0] for q in l] for l in R['W']])+';\n'
open('film.js','w').write(head+ref+open('src/shots_head.js').read()+''.join(open(f'src/shots_{q}.js').read() for q in 'abc')+tail)
