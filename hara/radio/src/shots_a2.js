Object.assign(LOOK,{
 rdN:{...LOOK.rmN,hs:'#6c84c8',hg:'#2a2c50',hi:.50,fog:'#101a36',tint:'#a8b6e4'},
 rdX:{...LOOK.rmX,hs:'#5468b4',hi:.40,fog:'#0a1026',tint:'#90a0d8'},
 rdD:{...LOOK.home,sky:'day',sun:'#ffeec4',si:2.4,sd:[-3,8,7],hs:'#fff6e8',hg:'#c89a78',hi:1.45,tint:'#fffaf2',lt:[-1,'rgba(255,240,190,.32)','rgba(100,50,90,.26)'],p:{bloom:.26,ao:.9,sat:1.14,vig:.42,...WN,expo:1.0}},
 jdN:{...LOOK.rmN,hs:'#7a84d0',hg:'#30284e',hi:.56,fog:'#16163a',tint:'#b0b8ec'},
 jdX:{...LOOK.rmX,hs:'#6a74c4',hg:'#221e44',hi:.44,fog:'#0c0c28',tint:'#98a2dc'},
 jdD:{...LOOK.home,sky:'dusk',sun:'#ffcf90',si:2.0,sd:[-3,8,7],hs:'#ffeadc',hg:'#b0808a',hi:1.35,tint:'#fff4e6',lt:[-1,'rgba(255,220,150,.36)','rgba(110,50,90,.28)'],p:{bloom:.30,ao:.9,sat:1.14,vig:.46,...WN,expo:1.0}},
 old:{...LOOK.home,sky:'day',sun:'#fff0d0',si:1.6,sd:[2,8,7],hs:'#fff4e0',hg:'#7a6a50',hi:1.05,fog:'#5a4a38',tint:'#fff8ea',lt:[1,'rgba(255,240,200,.36)','rgba(60,40,30,.36)'],p:{bloom:.34,ao:1,sat:.34,vig:.70,lo:new T.Color(1.02,.95,.86),hi:new T.Color(1.10,1.02,.86),expo:1.02}},
 oldN:{...LOOK.home,sky:'night',sun:'#e8e0ff',si:.7,sd:[-3,8,6],hs:'#d8d0e8',hg:'#4a4050',hi:.74,fog:'#3a3444',tint:'#eae2ea',lt:[-1,'rgba(240,235,255,.34)','rgba(40,30,50,.44)'],p:{bloom:.34,ao:1,sat:.40,vig:.74,lo:new T.Color(1.0,.95,.96),hi:new T.Color(1.08,1.02,.90),expo:1.02}},
 krW:{...DK,hi:.80,hs:'#d8b8c0',hg:'#5a3850',tint:'#ffeeda',lt:[1,'rgba(255,214,140,.36)','rgba(80,30,70,.34)'],p:{...DK.p,vig:.60,bloom:.36,sat:1.12}}});
// ================= what time it is, and the words of the song in a child's hand
const T3='٣:٠٠',C3='#ffd98a';
// when a voice sings: every line that is sung, and the pieces of it that go on where nobody speaks. [story time of its start, line, first word, last word, loudness on screen]
const X1=S(12)-2.06,X2=E(13)+.30,X3=S(42)-1.70,X4=E(44)-.40;// after the plug; through his door; far away, late; behind grandmother's door
const PIECE=[[X1,9,0,3,1],[X3,6,0,1,.8]];
const SONG=[],CRAY=['#ffe27a','#ff9ac4','#8fd8ff','#a8eeb0'];
const sung=(t0,i,k0,k1,al,off,pc)=>{const wd=D.W[i];let ph=[];for(let k=k0;k<=k1;k++){ph.push([t0+RW[i][k]-off,wd[k][1].replace(/[^ء-ي؟]/g,'')]);if(/…|\.|؟/.test(wd[k][1])||k===k1){SONG.push({w:ph,al,z:0,y:pc?640:1338,zz:pc?122:158});ph=[];}}};
for(const i of[6,9,20,48])sung(S(i),i,0,RW[i].length-1,1,S(i));for(const[t0,i,a,b,al]of PIECE)sung(t0,i,a,b,al,RW[i][a],1);
SONG.sort((a,b)=>a.w[0][0]-b.w[0][0]);{const q=SONG.find(q=>Math.abs(q.w[0][0]-X1)<.05);q.y=1338;q.zz=158;}// she has the plug in her hand: keep the words off her eyes
SONG.forEach((q,i)=>{const last=q.w[q.w.length-1][0],n=SONG[i+1];q.z=Math.min(last+2.3,n?n.w[0][0]-.06:1e9);});for(const i of[6,9,20,48])SONG.forEach(q=>{if(q.w[0][0]>=S(i)-.01&&q.w[0][0]<E(i))q.z=Math.min(q.z,E(i)+.25);});SONG.forEach(q=>{if(q.w[0][0]<S(12)&&q.w[0][0]>S(12)-1)q.z=E(12)+1.3;});
SONG.forEach(q=>{if(q.w[0][0]>S(41)&&q.w[0][0]<S(42))q.z=Math.min(q.z,S(42)-.12);});
for(const i of[6,9,20,48])nocap(S(i)-.05,S(i+1)-.03);
const songCard=(c,t)=>{SONG.forEach((q,n)=>{const a=q.w[0][0]-.05;if(t<a||t>q.z)return;const out=1-ss(q.z-.22,q.z,t);c.save();c.globalAlpha=out*q.al;c.direction='rtl';c.textAlign='center';c.lineJoin='round';let z=q.zz;c.font=`800 ${z}px Tifl`;const gap=46;let W0=q.w.map(x=>c.measureText(x[1]).width),tot=W0.reduce((x,y)=>x+y,0)+gap*(q.w.length-1);if(tot>930){z*=930/tot;c.font=`800 ${z}px Tifl`;W0=q.w.map(x=>c.measureText(x[1]).width);tot=W0.reduce((x,y)=>x+y,0)+gap*(q.w.length-1);}
  let x=540+tot/2;const y=q.y;q.w.forEach(([u,s],i)=>{const p=POP(t,u-.04,.2),cx=x-W0[i]/2;x-=W0[i]+gap;if(p<=0)return;const wb=Math.floor(t*7)+i*3+n,j=[Math.sin(wb*5.1)*2.4,Math.cos(wb*3.7)*2.4];c.save();c.translate(cx+j[0],y+(i%2?10:-8)+j[1]-16*Math.exp(-4*Math.max(0,t-u)));c.rotate((i%2?.045:-.055)+.012*Math.sin(wb*2.3));c.scale(p,p);const col=CRAY[(n+i)%4];
   c.shadowColor=col;c.shadowBlur=34;c.lineWidth=z*.25;c.strokeStyle='#1a1030';c.strokeText(s,0,0);c.shadowBlur=0;c.lineWidth=z*.055;c.strokeStyle='#fffdf0';c.strokeText(s,2,3);c.fillStyle=col;c.fillText(s,0,0);c.restore();});
  // two small notes, drawn by the same hand
  const u=t-a;for(let i=0;i<2;i++){const k=(u*.45+i*.5)%1;c.save();c.globalAlpha=Math.sin(k*Math.PI)*out*q.al;c.translate(i?880:200,q.y-138-k*130+(i?30:0));c.rotate(.25*Math.sin(t*3+i));nota(c,CRAY[(n+i+2)%4],.9);c.restore();}c.restore();});};
const nota=(c,col,s=1)=>{c.save();c.scale(s,s);c.lineCap=c.lineJoin='round';for(const[m,q]of[[26,'#1a1030'],[12,col]]){c.strokeStyle=c.fillStyle=q;c.lineWidth=m;c.beginPath();c.moveTo(20,20);c.lineTo(20,-60);c.quadraticCurveTo(48,-50,50,-20);c.stroke();c.beginPath();c.ellipse(4,22,16,12,-.3,0,TAU);c.fill();c.lineWidth=m*.6;c.stroke();}c.restore();};
// notes that climb out of whatever is singing
const notes=(t,p,n=5,o={})=>over.push(c=>{const[x,y]=Array.isArray(p)?p:proj(p);for(let i=0;i<n;i++){const q=(t*(o.v||.28)+i/n)%1,s=(o.s||1)*(.55+.7*q);c.save();c.globalAlpha=Math.sin(q*Math.PI)*(o.k??.9);c.translate(x+(o.dx||0)*q+Math.sin(q*6+i*2.1)*(o.w||70)+(i-(n-1)/2)*(o.sp||46)*q,y-q*(o.h||420));c.rotate(.3*Math.sin(t*2.6+i));nota(c,o.col||'#ffd98a',s);c.restore();}});
// ================= the corner of the radio
const PLG=[SK[0],SK[1],SK[2]+.075],RC=V(RP[0],RP[1]+.55,RP[2]),DLP=V(RP[0],RP[1]+.30,RP[2]+.25);
const tune=t=>.5+.30*Math.sin(t*2.1)+.12*Math.sin(t*5.3);
const fl=t=>1+.06*Math.sin(t*23)*Math.sin(t*6.1)+.05*Math.sin(t*41);
const rdS=(t,l='rdN',o={})=>{look(l,V(0,0,-1),7);inside('rdo');cnA=0;w.cn.intensity=0;const k=(o.k??0)*fl(t),d=l==='rdD';w.radTo('rdo',RP);w.radio(k,o.n??.9,o.sh||0);w.rdC.set(o.h??3,(t%60)/60);w.rdC.d.material.color.setScalar(d?1:.42+.25*k);w.rdS[0].intensity=d?2:(o.moon??7);w.rdS[1].intensity=d?15:0;w.rdS[2].intensity=7*(o.hall||0);w.rdH.material.color.setScalar(d?.9:.26+.7*(o.hall||0));w.rdD.rotation.y=o.door??0;w.rdM.material.opacity=d?.12:.26;w.web.visible=!!o.web;w.plugR.visible=true;const p=o.plug||PLG;w.plugR.position.set(...p);if(o.floor){w.plugR.rotation.set(0,.7,0);w.plugR.position.set(1.72,.10,-1.70);w.cordR([[RP[0]+.40,RP[1]+.12,RP[2]-.17],[1.20,1.0,-2.70],[1.34,.46,-2.56],[1.52,.05,-2.36],[1.95,.03,-2.05],[2.05,.04,-1.62],[1.90,.08,-1.52],[1.84,.10,-1.575]]);}else{w.plugR.rotation.set(0,o.pr||0,0);w.cordR(w.cordAt(p,{r:o.pr||0}));}};
const byRad=(x,y,r=620,k=1)=>({lw:[x,y,r],ck:k,d:{tint:'#f0e0da'}});
// ================= her in the dark
const SLO=(t,o={},hi=0)=>P('rim',t,RB,{...slpR,y:-3*Math.sin(two(t)*2.2),...o},hi);
const scared=t=>({eyes:'wide',mouth:'wavy',brow:-1,browLift:1.5,y:cold(two(t))*.9});
// ================= his bed, and him in it, singing in his sleep
const AB=V(CR[0]-.12,.64,CR[2]+.02),AH=V(AB.x,1.42,AB.z);
const sng=t=>{const e=env(t);return e>.30?'ah':e>.10?'o':'flat';};
const akS=(t,o={},hi=1)=>P('akh',t,o.at||AB,{sit:'floor',f:.03,eyes:'closed',mouth:'flat',brow:.15,head:.05*Math.sin(two(t)*1.7),lean:.03*Math.sin(two(t)*1.35),armL:[-58,-292],armR:[58,-292],front:blanket('#2f9a8a','#ffe28a',-296),d:{tint:'#c0cdf4'},...o},hi);
// ================= grandmother's room
const JP=V(JB[0],.78,JB[1]),JH=V(JB[0],1.90,JB[1]),JR0=V(JT[0],JT[1]+.55,JT[2]);
let JMAP=null;
const jdS=(t,l='jdN',o={})=>{look(l,V(0,0,-1),7);inside('jdb');cnA=0;w.cn.intensity=0;const d=l==='jdD';if(o.rad!==0){w.radTo('jdb',o.rp||JT,o.ry??-.10);w.radio((o.k??0)*fl(t),o.n??.9);}w.jP.material.map=w.jSky[d?1:0];w.jP.material.color.setScalar(d?1.0:1);w.jL[0].color.set(d?'#ffd8a0':'#9ab4ff');w.jL[0].intensity=d?10:(o.moon??13);w.jL[1].intensity=d?0:(o.fill??2.4);w.jL[2].intensity=d?14:(o.lamp||0);w.jL[3].intensity=8*(o.hall||0);w.jBm.material.color.set(d?'#ffe0a0':'#9ab8ff').multiplyScalar(.30);w.jBm.material.opacity=d?.6:(o.beam??.34);w.jdH.material.color.setScalar(d?.9:.26+.8*(o.hall||0));w.jdD.rotation.y=o.door??0;
 if(o.plug!==0){w.plugJ.visible=true;w.plugJ.position.set(JT[0]+.50,JT[1]+.105,JT[2]+.33);w.plugJ.rotation.set(0,2.3,0);w.cordJ([[.36,.12,-.16],[.52,.06,-.24],[.64,.03,-.20],[.68,.03,-.02],[.66,.06,.12],[.627,.105,.217]].map(q=>[JT[0]+q[0],JT[1]+q[1],JT[2]+q[2]]));}else w.cordJ([[0,0,-9],[0,.1,-9],[.1,.1,-9]]);if(PHO.girl&&!w.jPh.userData.ok){w.jPh.userData.ok=1;const x=new T.CanvasTexture(PHO.girl);x.colorSpace=T.SRGBColorSpace;w.jPh.material=w.jPh.material.clone();w.jPh.material.map=x;w.jPh.material.needsUpdate=true;}if(w.jPh.userData.ok)jGone(!!o.gone);};
// o.gone: the picture over the bed has nobody in it any more
const jGone=on=>{const m=w.jPh.material;if(!JMAP&&PHO.gone){const x=new T.CanvasTexture(PHO.gone);x.colorSpace=T.SRGBColorSpace;JMAP={g:m.map,e:x};}if(JMAP)m.map=on?JMAP.e:JMAP.g;};
// the shadow on the wall is not grandmother's: a small girl, two braids, singing. the light falls through her open mouth
const SHDW=(()=>{const mk=mo=>{const k=document.createElement('canvas');k.width=760;k.height=1000;const c=k.getContext('2d');c.translate(380,960);c.scale(1.28,1.28);man(c,{...full('jd8',0,{f:.25,eyes:'closed',mouth:'flat',armL:[-54,-372],armR:[54,-372],bL:.7,bR:-.7}),s:1});c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='source-in';c.fillStyle='#0c0618';c.fillRect(0,0,760,1000);c.globalCompositeOperation='destination-out';c.translate(380,960);c.scale(1.28,1.28);c.beginPath();c.ellipse(9,-508,mo*20,mo*30,0,0,TAU);c.fill();const x=new T.CanvasTexture(k);x.colorSpace=T.SRGBColorSpace;return x;};return[mk(.0),mk(.55),mk(1)];});
let SHM=null;const shadowG=(t,x,y,h,k,o={})=>{if(!SHM){const tx=SHDW();const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({transparent:true,map:tx[0],depthWrite:false,fog:false}));m.renderOrder=3;w.sets.jdb.add(m);SHM={m,tx};}const m=SHM.m;m.visible=k>.01;m.position.set(x,y,-2.955);m.scale.set(h*.76*(o.wx||1),h,1);m.rotation.z=.045*Math.sin(two(t)*2.6);m.material.map=SHM.tx[Math.sin(two(t)*8)>.25?2:Math.sin(two(t)*8)>-.4?1:0];m.material.opacity=k;restore.push(()=>m.visible=false);};
const jdB=(t,o={},hi=1)=>P('jad',t,JP,{sit:'floor',f:.02,armL:[-56,-296],armR:[56,-296],front:blanket('#a32c40','#f0c860',-300),...o},hi);
// ================= long ago
CAST.jd8={hat:'none',hairShape:'girl',tails:0,braid:1,bow:'#ffffff',hair:'#1d1210',glasses:1,dress:'jalabiya',robe:'#a8569e',robeD:'#6a2a66',skin:'#dba474',skinD:'#a5683f',s:.74};IX.jd8=4;
['k1','k2','k3','k4'].forEach((k,i)=>{CAST[k]={hat:'none',s:.66,...[{hairShape:'boy',hair:'#241512',dress:'tee',robe:'#c8a878',robeD:'#8a6a48',skin:'#d9a070',skinD:'#a0683f'},{hairShape:'girl',tails:0,braid:1,bow:'#ffffff',hair:'#2a1712',dress:'jalabiya',robe:'#d0b8c8',robeD:'#8a7088',skin:'#e9b487',skinD:'#bb7d56'},{hairShape:'curly',hair:'#1d1210',dress:'tee',robe:'#9ab0b8',robeD:'#5a7078',skin:'#c98a58',skinD:'#8a5432'},{hairShape:'bob',hair:'#2a1a14',top:'#f4e8d0',dress:'frock',robe:'#e0c890',robeD:'#a08850',skin:'#efbd92',skinD:'#c98a63'}][i]};IX[k]=5+i;});
const G8=V(-.12,.35,-.95),GH=V(G8.x,G8.y+1.36,G8.z);
const stS=(t,l='old')=>{look(l,V(0,0,-1),7);inside('std');cnA=0;w.cn.intensity=0;const f=1+.03*Math.sin(t*19);w.stL2.forEach(q=>q.intensity=q.userData.i*f);w.airG.material.opacity=.5*f;w.stBm.material.opacity=.8;};
const girl8=(t,o={},hi=1)=>P('jd8',t,G8,{f:.35,look:[.5,.1],eyes:'happy',mouth:'laugh',brow:-.4,head:.05*Math.sin(two(t)*3),lean:.03*Math.sin(two(t)*2.6),armL:[-54,-372],armR:[54,-372],bL:.7,bR:-.7,...o},hi);
// ================= pictures taken in the real places, once, before the film starts
const PHO={},PHC=(p,l,f=52,r=0)=>{setCam(V(...p),V(...l),f,r,0,0,0);F.dof=0;};
const PHF={
 win(){rdS(1,'rdN',{k:1,n:.9});PHC([RP[0],2.0,3.9],[RP[0],1.75,-2.5],37);F.expo*=1.35;},
 gone(){stS(1);PHC([.30,1.55,2.05],[.12,1.42,-1],50,.015);F.sat=0;},
 girl(){stS(1);girl8(0,{mouth:'laugh',eyes:'happy',f:.30,look:[.2,.0],head:.04});PHC([.30,1.55,2.05],[.12,1.42,-1],50,.015);F.sat=0;}};
function SNAP(){const tmp=document.createElement('canvas');tmp.width=W;tmp.height=HH;const tc=tmp.getContext('2d');RT=0;
 for(const k in PHF){reset();PHF[k]();cam.updateMatrixWorld();bills();const dir=V(0,0,-1).applyQuaternion(cam.quaternion).add(cam.position);R.shadowMap.needsUpdate=true;scene.background=null;mir.render(scene,cam,dir,[...w.floors,w.decal,w.motes]);post.render(scene,cam,{...F,whip:new T.Vector2(0,0),seed:5});tc.setTransform(1,0,0,1,0,0);tc.drawImage(gc,0,0);
  const o=PHO[k]=document.createElement('canvas');o.width=1080;o.height=1410;const c=o.getContext('2d');if(k!=='win')c.filter='grayscale(1) contrast(1.18) brightness(1.06)';c.drawImage(tmp,0,255,1080,1410,0,0,1080,1410);c.filter='none';
  if(k!=='win'){c.save();c.globalCompositeOperation='overlay';c.globalAlpha=.24;c.imageSmoothingEnabled=false;for(let x=0;x<1080;x+=512)for(let y=0;y<1410;y+=512)c.drawImage(NZ,x,y,512,512);c.restore();c.fillStyle='rgba(120,96,60,.07)';c.fillRect(0,0,1080,1410);const g=c.createRadialGradient(540,680,380,540,700,980);g.addColorStop(0,'rgba(20,14,8,0)');g.addColorStop(1,'rgba(20,14,8,.55)');c.fillStyle=g;c.fillRect(0,0,1080,1410);const q=rnd(9);c.strokeStyle='rgba(255,255,255,.5)';for(let i=0;i<14;i++){c.lineWidth=1.5+q()*2.5;const x=q()*1080,y=q()*1410;c.beginPath();c.moveTo(x,y);c.lineTo(x+(q()-.5)*50,y+80+q()*180);c.stroke();}c.strokeStyle='rgba(255,255,255,.75)';c.lineWidth=5;c.beginPath();c.moveTo(1080,190);c.lineTo(960,250);c.lineTo(900,120);c.stroke();}
 }reset();{const x=new T.CanvasTexture(PHO.win);x.colorSpace=T.SRGBColorSpace;w.rwP.material=w.rwP.material.clone();w.rwP.material.map=x;w.rwP.material.needsUpdate=true;}RT=0;}
// the photograph itself: thick white border with a cut edge, held by the corners
const photo=(t,x,y,s,r,o={})=>over.push(c=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=60;c.shadowOffsetY=24;c.fillStyle='#f6efdc';c.beginPath();const w2=600,h2=775,n=17,m=22;for(let i=0;i<=n;i++)c.lineTo(-w2+i*w2*2/n,-h2+(i%2?10:0));for(let i=0;i<=m;i++)c.lineTo(w2-(i%2?10:0),-h2+i*h2*2/m);for(let i=n;i>=0;i--)c.lineTo(-w2+i*w2*2/n,h2-(i%2?10:0));for(let i=m;i>=0;i--)c.lineTo(-w2+(i%2?10:0),-h2+i*h2*2/m);c.closePath();c.fill();c.shadowColor='transparent';c.shadowOffsetY=0;c.drawImage(PHO.girl,-540,-705);c.fillStyle='rgba(255,220,150,.10)';c.fillRect(-540,-705,1080,1410);const g=c.createLinearGradient(-600,-775,500,700);g.addColorStop(0,'rgba(255,255,255,.22)');g.addColorStop(.3,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(-600,-775,1200,1550);
 if(o.h!==0)for(const q of[-1,1]){const X=q*600,Y=460;c.lineCap='round';for(const[wd,col]of[[96,'#6a3a5a'],[74,INK]]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(q*1100,1500);c.quadraticCurveTo(q*900,860,X,Y);c.stroke();}c.beginPath();c.arc(X,Y,66,0,TAU);c.fillStyle=INK;c.fill();c.lineWidth=46;c.strokeStyle=INK;c.beginPath();c.moveTo(X,Y);c.lineTo(X-q*74,Y-70);c.stroke();}c.restore();});
const L3=x=>x*x*(3-2*x);
