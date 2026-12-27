import re,json
s=open('../qatawa/film.js').read()
i=s.index('// ================= 1  the whole حارة');j=s.index('// ---- captions: at most two words')
head,tail=s[:i],s[j:]
def r(a,x,y):
    assert x in a,x[:60];return a.replace(x,y)
head=r(head,"import {man,","import {buildTariq,CS,MRP,CKP,GAP,WSW,WSH,carF} from './tariq.js';\nimport {SHB,JADDA,man,")
head=r(head,"buildQatawa(scene,w);","buildQatawa(scene,w);buildTariq(scene,w,sadu);")
head=r(head,"const M=[0,1,2,3].map(()=>new Bill())","const M=[0,1,2,3,4,5].map(()=>new Bill())")
head=head.replace('«صرت أفهم القطاوة»','«طريق الـ١٠٠ كم»')
tail=r(tail,"get('end')||152.6","get('end')||END_")
tail=re.sub(r"const FAST=\[\[.*?\]\];","const FAST=[[.05,1.5,2]];",tail)
# the captions show numbers as the buttons do
MRG=r"""const MRG=q=>{const o=[];for(let i=0;i<q.length;i++){const a=nzz(q[i][1]),b=q[i+1]?nzz(q[i+1][1]):'',e=k=>(q[i+k][1].match(/[،…!؟]+/)||[''])[0];if(a==='إحدعش'&&b==='وإحدعش'){o.push([q[i][0],'١١∶١١'+e(1)]);i++;}else if(a==='مية'&&b==='كيلو'){o.push([q[i][0],'١٠٠ كم'+e(1)]);i++;}else if(a==='تسعة'&&b==='وتسعين'){o.push([q[i][0],'٩٩ كم'+e(1)]);i+=2;}else if(a==='ثمانية'&&b==='وتسعين'){o.push([q[i][0],'٩٨ كم'+e(1)]);i++;}else o.push(q[i]);}return o;},nzz=s=>s.replace(/[^\u0621-\u064a]/g,'');
"""
tail=r(tail,'const caps=[];for(let i=0;i<D.W.length;i++){const q=D.W[i];',MRG+'const caps=[];for(let i=0;i<D.W.length;i++){const q=MRG(D.W[i]);')
tail=r(tail,".replace(/[،.:",".replace(/[«»،.:")
tail=r(tail,"_]/g,'')".replace('_','ـ'),"_]/g,'').replace('∶',':')".replace('_','ـ'))
tail=r(tail,"w.silReset();","w.rT();")
tail=r(tail,'cards(X,t);X.restore();caption(RT);','cards(X,t);X.restore();if(!NOCAP.some(q=>t>=q[0]-.02&&t<q[1]))caption(RT);')
R=json.load(open('audio/tl_ref.json'));ref='const RL='+json.dumps(R['L'])+',RW='+json.dumps([[q[0] for q in l] for l in R['W']])+';\n'
open('film.js','w').write(head+ref+''.join(open(f'src/shots_{q}.js').read() for q in ('head','a','b','c'))+tail)
