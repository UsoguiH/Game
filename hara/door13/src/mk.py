import re,json
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y):
    assert x in a,x[:60];return a.replace(x,y)
head=r(head,"import {man,","import {build13,BP,PW,CLK,PHZ,PHX,PHY,PZ,PXW,TWZ,FY,FH} from './door13.js';\nimport {AMMA,HAYA,SGHR,clip13,man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);build13(scene,w,sadu);")
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5].map(()=>new Bill())")
head=head.replace('«صرت أفهم القطاوة»','«الدور ١٣»')
tail=r(tail,"get('end')||152.6","get('end')||END_")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[[.05,1.5,2]];",tail)
# the captions show numbers as the buttons do
tail=r(tail,".replace(/[،.:",".replace(/اثنعش/g,'١٢').replace(/ثلاثطعش/g,'١٣').replace(/إحدعش/g,'١١').replace(/عشرة/g,'١٠').replace(/^(واحد|اثنين|ثلاثة)…$/,m=>i===55?{'واحد…':'١','اثنين…':'٢','ثلاثة…':'٣'}[m]:m).replace(/[«»،.:")
tail=r(tail,"w.silReset();","w.r13();")
tail=r(tail,'cards(X,t);X.restore();caption(RT);','cards(X,t);X.restore();if(!NOCAP.some(q=>t>=q[0]-.02&&t<q[1]))caption(RT);')
R=json.load(open('audio/tl_ref.json'));ref='const RL='+json.dumps(R['L'])+',RW='+json.dumps([[q[0] for q in l] for l in R['W']])+';\n'
open('film.js','w').write(head+ref+''.join(open(f'src/shots_{q}.js').read() for q in ('head','a','b','c'))+tail)
