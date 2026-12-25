// ================= looks: supper is orange, two in the morning is blue with one lamp in it
Object.assign(LOOK,{
 sfW:{...LOOK.matN,sun:'#ffcf96',si:.8,hi:.92,p:{...LOOK.matN.p,vig:.52,bloom:.34}},
 sfN:{...LOOK.home,sky:'night',sun:'#8c9cff',si:.22,sd:[-3,8,7],hs:'#5c68c4',hg:'#2c1c4a',hi:.42,fog:'#0c0d28',fn:8,ff:30,tint:'#d9c4c4',lt:[1,'rgba(255,190,110,.30)','rgba(14,10,66,.52)'],p:{bloom:.48,ao:1,sat:1.12,vig:.86,...BLU,expo:1.04}},
 sfD:{...DK,hi:.36,tint:'#a8a8dc',p:{...DK.p,vig:.92}},
 sfB:{...DK,hi:.42,hs:'#6076d8',tint:'#b8c0f0',lt:[-1,'rgba(150,180,255,.34)','rgba(8,6,48,.50)'],p:{...DK.p,vig:.90,bloom:.52}},
 sfM:{...LOOK.matM},
 krd:{...DK,hi:.50,hs:'#7a80dc',hg:'#3a2a5c',tint:'#c4bce6',lt:[1,'rgba(255,190,110,.22)','rgba(12,10,60,.46)'],p:{...DK.p,vig:.88,bloom:.50}},
 byt:{...DK,hi:.62,hs:'#8a94d0',hg:'#4a3444',tint:'#d8ccd8',lt:[1,'rgba(255,200,130,.32)','rgba(20,14,70,.42)'],p:{...DK.p,vig:.80,sat:.92,bloom:.42}},
 salaM:{...LOOK.home,sun:'#ffe6bc',si:2.0,sd:[4,9,8],hs:'#fff0e2',hg:'#a87a6a',hi:1.35,tint:'#fff8ee',lt:[1,'rgba(255,230,165,.32)','rgba(100,44,80,.28)'],p:{...LOOK.home.p,vig:.50,bloom:.26,sat:1.10}},
 zuq:{...LOOK.day,sun:'#fff0c0',si:5.4,sd:[-3.2,11,6],hs:'#dfeaff',hg:'#dba878',hi:2.6,fog:'#ffe8cc',fn:34,ff:140,tint:'#fffdf4',dry:0,pud:0},
 aft:{...LOOK.day,sun:'#ffdca0',si:5.2,sd:[-5,8,6],hs:'#e8e4ff',hg:'#dba070',hi:2.3,fog:'#ffe2b8',fn:30,ff:120,tint:'#fff6e6',dry:0,pud:0,p:{...LOOK.day.p,sat:1.14,vig:.44}},
 jid:{...LOOK.day,sun:'#fff0c0',si:5.2,sd:[7,10,-5],hs:'#dfeaff',hg:'#dba878',hi:2.5,lt:[1,'rgba(255,240,190,.32)','rgba(90,50,120,.28)'],fog:'#ffe6c8',fn:30,ff:130,dry:0,pud:0,p:{...LOOK.day.p,sat:1.12,vig:.44}},
 evC:{...LOOK.dusk,sun:'#e08a70',si:2.0,sd:[7,4.2,-6],hs:'#8a86d8',hg:'#7a4a72',hi:1.45,fog:'#8a5a90',fn:16,ff:80,tint:'#e4d0e2',lt:[1,'rgba(255,186,120,.40)','rgba(40,24,110,.46)'],dry:0,pud:0,p:{bloom:.32,ao:1,sat:.92,vig:.80,lo:new T.Color(.9,.88,1.18),hi:new T.Color(1.08,1,.93),expo:.98}},
 lanN:{...LOOK.alley,si:.9,hi:1.0,fn:10,ff:50,tint:'#b4bcf0',dry:0,pud:0,p:{...LOOK.alley.p,vig:.84}}});
const dim=(k,col='4,4,24')=>{if(k>.004)over.push(c=>{c.fillStyle=`rgba(${col},${k})`;c.fillRect(0,0,W,HH);});};
const wist=(t,p,Ts,o={})=>over.push(c=>{const[x,y]=Array.isArray(p)?p:proj(p),col=o.col||'#fff0a8';c.lineCap='round';for(const a of Ts){for(let i=0;i<4;i++){const q=(t-a-i*.10)/(o.d||.85);if(q<=0||q>=1)continue;const r=(o.r||60)+eo(q)*(o.R||620),k=(1-q)*(o.k||1);c.globalAlpha=k;for(const[m,cc]of[[2.0,'rgba(14,8,40,.75)'],[1,col]]){c.lineWidth=(o.w||13)*(1-q*.55)*m;c.strokeStyle=cc;for(let j=0;j<3;j++){const b=j*TAU/3+.2+i*.35+q*.25;c.beginPath();c.arc(x,y,r,b,b+1.35);c.stroke();}}}}c.globalAlpha=1;});
const jumpK=(t,a,k=30)=>t<a||t>a+.35?0:-Math.sin((t-a)/.35*Math.PI)*k;
const shk=(t,a,k=.05,d=.5)=>t<a?0:k*Math.exp(-(t-a)/d*4);
const tr=(t,k=1)=>c=>tearsC(c,t,k);
// the edges close in
const near=(t,k)=>over.push(c=>{const g=c.createRadialGradient(540,900,300,540,900,1080);g.addColorStop(0,'rgba(4,3,18,0)');g.addColorStop(1,`rgba(4,3,18,${k})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});
// ---- when the spoon hits the plate: the same six beats every night
const kn9=i=>[A(i,1)+.10,A(i,2)+.12,A(i,3)+.18,E(i)+.34,E(i)+.86,E(i)+1.52];
const K1=kn9(9),K2=kn9(38);
const knE=(t,T0)=>{let s=0;for(const a of T0)if(t>=a&&t<a+.6)s+=Math.exp(-9*(t-a));return Math.min(1.3,s);};
// ---- what is said, written in a bubble while it is said (no caption under it then)
const NOCAP=[];
const BB=[];
const bub=(i,k0,k1,x,y,o={})=>{const w0=D.W[i].slice(k0,k1).map((q,j)=>[A(i,k0+j),q[1]]),b=o.b??E(i)+.55;NOCAP.push([D.W[i][k0][0],D.L[i][1]+.25]);BB.push({w0,x,y,b,o});};
const bubs=(c,t)=>{for(const{w0,x,y,b,o}of BB){const a=w0[0][0]-.05;if(t<a||t>=b)continue;const z=o.z||104,p=POP(t,a,.18)*(1-ss(b-.10,b,t));if(p<=.01)continue;c.save();c.translate(x,y+Math.sin(t*2.2)*5);c.scale(p,p);c.rotate(o.r||0);c.font=`900 ${z}px Cairo`;c.direction='rtl';c.textAlign='right';
  const br=o.br||99,Ls=[w0.slice(0,br),w0.slice(br)].filter(q=>q.length),sp=z*.26,wd=Ls.map(L=>L.reduce((s,q)=>s+c.measureText(q[1]).width+sp,-sp)),W2=Math.max(...wd)+z*1.1,H2=Ls.length*z*1.22+z*.62,tx=(o.tx??0)*W2*.34,dn=o.up?-1:1,fk=Math.min(1,960/W2);c.scale(fk,fk);
  const body=()=>{c.beginPath();c.roundRect(-W2/2,-H2/2,W2,H2,z*.55);},tail=()=>{c.beginPath();c.moveTo(tx-34,dn*(H2/2-6));c.lineTo(tx+(o.tx??0)*46,dn*(H2/2+76));c.lineTo(tx+34,dn*(H2/2-6));c.closePath();};
  c.lineJoin='round';c.shadowColor='rgba(0,0,0,.45)';c.shadowBlur=26;c.shadowOffsetY=12;c.strokeStyle=INK;c.lineWidth=22;body();c.stroke();tail();c.stroke();c.shadowColor='transparent';c.fillStyle=o.col||'#fffaf0';tail();c.fill();body();c.fill();
  Ls.forEach((L,j)=>{let X0=wd[j]/2;const yy=-H2/2+z*.31+z*1.22*(j+.5)+z*.33;for(const[u,s]of L){const m=c.measureText(s).width,q=t<u-.03?0:POP(t,u-.03,.13);if(q>0){c.save();c.translate(X0-m/2,yy-z*.33);c.scale(q,q);c.textAlign='center';c.fillStyle=o.ink||'#241310';c.fillText(s,0,z*.33);c.restore();}X0-=m+sp;}});c.restore();}};
// ================= the kitchen. st: one letter a plate, - none, e clean, c eaten, f full, h half eaten
const SPT={e:[.210,.056,.22],c:[.210,.056,.22],f:[.215,.088,.0],h:[.210,.060,.20]};
const spoon=(i,a,tilt,r,y)=>{const s=w.pt[i].userData.s;s.rotation.set(0,a,tilt,'YXZ');s.position.set(Math.cos(a)*r,y,-Math.sin(a)*r);};
const sfS=(t,l='sfW',o={})=>{look(l,V(0,0,0),9);inside('mat');cnA=0;const n=l!=='sfM',k=(o.lamp??(l==='sfM'?.12:1))*(o.fk?1-.75*o.fk:1),hum=1+.02*Math.sin(t*23)*Math.sin(t*6.1),q=k*hum;
 w.kP.material.map=w.jSky[n?0:1];w.kP.material.color.setScalar(n?.8:1.05);w.kF.material.opacity=0;w.mL.forEach(x=>x.intensity=0);
 const W0=l==='sfW',M0=l==='sfM',L=w.sfL;L[0].intensity=(W0?7.4:M0?0:8.5)*q;L[1].intensity=W0?11*q:M0?9:0;L[2].intensity=o.blue??(o.bd?16*Math.min(1,o.bd):0);L[3].intensity=o.pas??0;L[4].intensity=M0||W0?0:o.moon??2.6;
 w.kGl.material.opacity=(W0?.62:.80)*q;w.lmB.material.color.set('#ffdf9a').multiplyScalar(.10+4.2*q);const sw=o.sw||0;w.lmp.rotation.z=sw;L[0].position.set(Math.sin(sw)*2.0,2.35+.3*(1-Math.cos(sw)),TZ);w.kGl.position.set(Math.sin(sw)*1.85,2.60,TZ+.1);
 w.bD.rotation.y=-Math.PI/2+(o.bd||0);w.hD.rotation.y=Math.PI/2+(o.hd||0);w.bF.material.opacity=o.bf??Math.min(1,(o.bd||0)*1.1);w.bF.visible=w.bF.material.opacity>.01;w.bG.material.color.setScalar(M0?1.5:W0?.55:o.gl??.95);
 w.nt.visible=false;w.bkW.visible=!!o.bw;restore.push(()=>w.nt.visible=true);w.lmp.visible=o.top?false:true;w.mid.visible=o.mid??true;const st=o.st||'eeeeee-';[...st].forEach((c,i)=>{const g=w.pt[i];g.visible=c!=='-';g.userData.f.forEach((f,j)=>f.visible=(c==='f'&&j===0)||(c==='h'&&j===1)||(c==='c'&&j===2));const s=SPT[c]||SPT.e;if(c!=='-')spoon(i,g.userData.s.userData.a,s[2],s[0],s[1]);});w.ch[6].visible=!!o.ch7||st[6]!=='-';};
const steam=(t,i,k=1)=>{const g=w.pt[i].position;for(let j=0;j<5;j++){const q=(t*.42+j/5+i*.13)%1;part(V(g.x+Math.sin(q*5+j*2+i)*.05,g.y+.12+q*.62,g.z+Math.cos(q*4+j)*.03),.10+q*.22,'#fff2e0',Math.sin(q*Math.PI)*.20*k,1,0,j);}};
// where people sit
const CP_=(i,k=0)=>V(CT_[i][0]*(CT_[i][2]===0?1:1.0),.06+k,CT_[i][1]);
const SIT={sit:'box',armL:[-66,-338],armR:[66,-338],bL:.9,bR:-.9};
const fam=(t,o={})=>{const g=(n,i,k,f)=>{if(o[n]===0)return;P(n,t,CP_(i,k),{...SIT,f,look:[f>0?.5:-.5,.15],...(o.all||{}),...(o[n]||{})});};g('mom',2,0,-.3);g('dad',1,0,.3);g('akh',3,.26,.3);g('rim',0,.12,-.3);g('jad',4,.02,-.3);};
// ================= the one who comes at night: tall, black, no face
const BLK=(c,f,col='#04030c')=>{f(c);};
const RIMB=[-1,'rgba(110,140,255,.17)','rgba(0,0,0,.0)'];
const tall_=(t,p,o={})=>{const m=M[6];noSh(m,()=>m.draw(p,c=>{c.save();c.scale((o.s||.88)*(o.fl||1),o.s||.88);zill(c,{t,...o});c.restore();},{sh:.8,lt:o.lt||RIMB,tint:'#fff'}));if(o.al!=null)m.m.material.opacity=o.al;return m;};
// sitting: far too long above the chair. turn -1..1, eat 0..1, gl: two glints where a face should be
const zsit=(c,t,o={})=>{const j=Math.sin(t*1.7)*3,ln=o.lean||0,hd=o.turn||0,sx=ln*120+j,sy=-690,col='#04030c';c.save();c.fillStyle=c.strokeStyle=col;c.lineCap=c.lineJoin='round';
 for(const s of[-1,1]){c.lineWidth=34;c.beginPath();c.moveTo(s*20,-150);c.quadraticCurveTo(s*64,-190,s*62,-90);c.lineTo(s*56,-8);c.stroke();}
 c.beginPath();c.moveTo(-36,-130);c.quadraticCurveTo(-34,-420,sx-66,sy+24);c.quadraticCurveTo(sx,sy-40,sx+66,sy+24);c.quadraticCurveTo(34,-420,36,-130);c.closePath();c.fill();
 const e=o.eat||0;for(const s of[-1,1]){const hx=s>0?lerp(92,30,e)+sx*.4:-84,hy=s>0?lerp(-300,-760,e):-300;c.lineWidth=27;c.beginPath();c.moveTo(sx+s*56,sy+24);c.quadraticCurveTo(sx+s*lerp(128,150,s>0?e:0),lerp(-470,-560,s>0?e:0),hx,hy);c.stroke();if(s>0&&o.sp!==0){c.lineWidth=7;c.strokeStyle='#8f9cc8';c.beginPath();c.moveTo(hx,hy);c.lineTo(hx+lerp(26,-20,e),hy+lerp(56,-34,e));c.stroke();c.strokeStyle=col;}}
 c.lineWidth=30;c.beginPath();c.moveTo(sx,sy);c.lineTo(sx+hd*20,sy-56);c.stroke();c.save();c.translate(sx+hd*26,sy-116);c.rotate(hd*.22);c.beginPath();c.ellipse(0,0,46,62,0,0,TAU);c.fill();
 if(o.gl>0){c.globalCompositeOperation='source-over';for(const s of[-1,1]){const x=hd*8+s*17,g=c.createRadialGradient(x,-4,1,x,-4,30);g.addColorStop(0,`rgba(255,246,214,${o.gl})`);g.addColorStop(.35,`rgba(255,220,150,${.55*o.gl})`);g.addColorStop(1,'rgba(255,200,110,0)');c.fillStyle=g;c.fillRect(x-30,-34,60,60);}}
 c.restore();c.restore();};
const shSit=(t,o={},p)=>{const m=M[6];noSh(m,()=>m.draw(p||V(-CT_[4][0],.04,PT[5][1]),c=>zsit(c,t,o),{sh:.6,lt:o.lt||RIMB,tint:'#fff'}));return m;};
// its shadow on the floor, growing in from the back door
{const c=w.shT.image.getContext('2d');c.clearRect(0,0,420,1200);c.save();c.filter='blur(5px)';c.translate(210,1190);c.scale(1.12,1.14);zill(c,{t:0,col:'#05041a'});c.restore();w.shT.needsUpdate=true;}
const flShadow=(L0,o={})=>{const m=w.shF;m.visible=L0>.02;m.position.set(o.x??-3.0,.034,o.z??-.25);m.rotation.set(-Math.PI/2,0,-Math.PI/2+(o.a||0));m.scale.set(o.w||1.05,Math.max(.02,L0),1);m.material.opacity=o.op??.86;};
// ================= the corridor
const krS=(t,o={})=>{look('krd',V(0,0,-1),8);inside('krd');cnA=0;const k=(o.k??1)*(1+.05*Math.sin(t*17)*Math.sin(t*5)),d=o.d??.35;w.kd.rotation.y=d;w.kCk.set(o.h??2.02);w.kvw.material.color.setScalar(.35+.85*k);w.kdG.material.opacity=.62*k;w.kdF.material.opacity=.85*k;w.kdS.material.opacity=k;w.kdF.scale.set(lerp(.35,1.25,Math.min(1,d/.8)),1,1);w.kdS.visible=d<.7;w.kL[0].intensity=18*k*Math.min(1,.4+d);w.kL[1].intensity=o.moon??8;w.kL[2].intensity=4;};
const bytS=t=>{look('byt',V(0,0,-1),7);inside('byt');cnA=0;w.byL.forEach(l=>l.intensity=l.userData.i);w.byP.material.color.setScalar(.95);w.wfG.material.opacity=.35;};
const salaS=(t,l='salaM')=>{look(l,V(0,0,-1),9);inside('sala');w.sP.material.map=w.pD;w.sP.material.color.setScalar(1.05);[.5,1,1,0].forEach((k,i)=>w.salaL[i].intensity=w.salaL[i].userData.i*k);w.lpG.material.opacity=.25;w.lpM.material.color.setScalar(1.05);w.hallM.material.color.setScalar(1);};
const jidS=(t,l,o={})=>{streetS(t,l,V(-3,0,37.5),o.ext||9);w.cars[2].visible=false;w.eid.visible=false;if(o.cane)w.cane.visible=true,w.cane.position.set(o.cane[0],.16,o.cane[1]),w.cane.rotation.set(.06,-.4,.10);};
const abwS=(t,l,o={})=>{look(l,V(o.x??0,0,2),o.e||9);inside('abw');if(o.n){w.abN.visible=true;const k=o.n;w.abG.material.opacity=.8*k;w.abF.material.opacity=.9*k;w.abL[0].intensity=16*k;w.abL[1].intensity=16;}};
const clk2=(t,a,b,K,o={})=>{clkS(t,2.0,{on:0,ck:o.ck??2.2,c:o.c});kc([[a,...K[0]],[b,...K[1],L1]],t,o.r||0,t,.004,.02*Math.exp(-8*((t-a)%1)));TC2(t,a+.10,b);near(t,.35);};
const TC2=(t,a,b)=>{const p=POP(t,a,.18)*(1-ss(b-.06,b,t)),k=.03*Math.exp(-7*((t-a)%1));over.push(c=>{if(p<=0)return;c.save();c.translate(540,430);c.scale(p*(1+k),p*(1+k));c.font='900 400px Cairo';c.direction='ltr';c.textAlign='center';c.lineJoin='round';c.lineWidth=74;c.strokeStyle='#120a18';c.strokeText('٢:٠٠',0,130);c.shadowColor='#ff5a3a';c.shadowBlur=70;c.fillStyle='#ffe2b0';c.fillText('٢:٠٠',0,130);c.restore();});};
const pot2=(c,x,y,s=1)=>{c.save();c.translate(x,y);c.scale(s,s);stroke2(c,()=>{c.beginPath();c.moveTo(-92,-54);c.lineTo(92,-54);c.quadraticCurveTo(96,58,58,66);c.lineTo(-58,66);c.quadraticCurveTo(-96,58,-92,-54);c.closePath();},'#d8543a',10);c.fillStyle='rgba(255,255,255,.28)';c.beginPath();c.ellipse(-52,0,12,38,.1,0,TAU);c.fill();stroke2(c,()=>{c.beginPath();c.roundRect(-104,-78,208,28,12);},'#e8745a',9);for(const k of[-1,1])stroke2(c,()=>{c.beginPath();c.roundRect(k*114-20,-44,40,22,8);},'#2a2438',8);c.restore();};
const steam2=(c,x,y,t,k=1)=>{c.save();c.lineCap='round';for(let i=0;i<4;i++){const q=(t*.5+i/4)%1;c.globalAlpha=Math.sin(q*Math.PI)*.42*k;c.strokeStyle='#fff4e4';c.lineWidth=16-q*6;c.beginPath();const X=x-48+i*32,Y=y-q*190;c.moveTo(X,Y);c.bezierCurveTo(X+26,Y-30,X-26,Y-56,X+4,Y-92);c.stroke();}c.restore();};
const plate2=(c,x,y,s=1,o={})=>{c.save();c.translate(x,y);c.scale(s,s);for(let i=(o.n||1)-1;i>=0;i--){c.save();c.translate(0,(i-(o.n||1)+1)*-13+ (o.n||1)*0);stroke2(c,()=>{c.beginPath();c.moveTo(-104,-10);c.quadraticCurveTo(-70,26,0,28);c.quadraticCurveTo(70,26,104,-10);c.closePath();},'#efe6da',8);stroke2(c,()=>{c.beginPath();c.ellipse(0,-10,104,20,0,0,TAU);},'#fffaf2',7);c.strokeStyle='#2c8f9a';c.lineWidth=5;c.beginPath();c.ellipse(0,-10,84,14,0,0,TAU);c.stroke();c.restore();}
 if(o.food)stroke2(c,()=>{c.beginPath();c.moveTo(-76,-14);c.quadraticCurveTo(-40,-72*o.food,0,-74*o.food);c.quadraticCurveTo(44,-72*o.food,76,-14);c.closePath();},'#f2c868',8);c.restore();};
{const m=w.jadP.material.map,c=m.image.getContext('2d'),g=c.createLinearGradient(0,0,0,780);g.addColorStop(0,'#5a8a8a');g.addColorStop(1,'#2a4a58');c.fillStyle=g;c.fillRect(0,0,600,780);c.save();c.translate(300,1110);c.scale(1.28,1.28);man(c,{...JADD,f:0,eyes:'happy',mouth:'smile',armL:[-60,-330],armR:[40,-392],bL:.8,bR:-.8});c.restore();c.fillStyle='rgba(150,96,40,.16)';c.fillRect(0,0,600,780);m.needsUpdate=true;}
