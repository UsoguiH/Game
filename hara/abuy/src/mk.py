import re,json
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y):
    assert x in a,x[:60];return a.replace(x,y)
B=['dallah','saah','makan','jihaz','waraqa','safirah','sahn','soura','radio','yanam','dabab','ghubar','abuy']
X={'jihaz':',CR,BWX,BD as BRD,NS,TOP,RDX,BX','waraqa':',STP,SW','dabab':',hands,leak,wisp,mixc,PINK,BLUE','ghubar':',GZ,GX,GY,GW,GH,HND,PLM_,kidHand','yanam':',KZ,KH','abuy':',SOF,WNW,NBD,CUP'}
head=r(head,"import {man,",''.join("import {build%s%s} from './%s.js';\n"%(n.capitalize(),X.get(n,''),n) for n in B)+"import {man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);w.RIMA_=RIMA;"+''.join('build%s(scene,w%s);'%(n.capitalize(),',sadu' if n=='radio' else '') for n in B))
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5,6,7].map(()=>new Bill())")
head=r(head,"await document.fonts.load('900 72px Cairo'","await document.fonts.load('800 72px Tifl','ريما');await document.fonts.load('700 72px Khat','ريما');await document.fonts.load('400 72px Khat','ريما');await document.fonts.load('900 72px Cairo'")
head=head.replace('«صرت أفهم القطاوة»','«أبوي رجع مرتين»')
tail=r(tail,"get('end')||152.6","get('end')||END_")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[[.25,2.78,6],[2.78,4.4,3]];",tail);assert 't>=BLACK&&t<1000' in tail;assert 'gl(s[2],t+(sub>1' in tail;tail=tail.replace('gl(s[2],t+(sub>1','SUBK=(k+.5)/sub,gl(s[2],t+(sub>1');tail=tail.replace('t>=BLACK&&t<1000','t>=BLACK&&!(t>=SHK&&t<SHKE)')
tail=r(tail,"replace(/[،.:","replace(/[«»،.:")
tail=r(tail,"w.silReset();","w.silReset();w.dalReset();w.sahReset();w.makReset();w.jihReset();w.wrqReset();w.safReset();w.sahReset2();w.surReset();w.radReset();w.yanReset();w.dabReset();w.ghbReset();w.abReset();")
tail=r(tail,'cards(X,t);X.restore();caption(RT);','cards(X,t);X.restore();if(t<E(61)+.12&&!NOCAP.some(q=>t>=q[0]-.02&&t<q[1]))caption(RT);')
tail=r(tail,' bills();\n',' bills();w.fogPlace(cam);\n')
tail=r(tail,'w.decal,w.motes]','w.decal,w.motes,w.fogG]')
R=json.load(open('audio/tl_ref.json'));ref='const RL='+json.dumps(R['L'])+',RW='+json.dumps([[q[0] for q in l] for l in R['W']])+';\n'
open('film.js','w').write(head+ref+''.join(open(f'src/shots_{q}.js').read() for q in ('lib','head','a','b','c'))+tail)
