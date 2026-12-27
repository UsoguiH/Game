const BLU={lo:new T.Color(.80,.88,1.28),hi:new T.Color(1.10,1.0,.88)},WRM={lo:new T.Color(1.04,.93,1.0),hi:new T.Color(1.10,1.02,.88)},SCK={lo:new T.Color(.84,.95,1.10),hi:new T.Color(1.05,1.03,.86)};
Object.assign(LOOK,{
 // the desert by night; the same with the thing behind them; the last stretch, when it is over
 rdN:{...LOOK.alley,yaw:1.0,sun:'#9ab0ff',si:1.7,sd:[-7,8,-4],hs:'#7684e8',hg:'#5a3c70',hi:1.25,fog:'#2b2f6e',fn:46,ff:430,tint:'#b4bcf0',p:{...LOOK.night.p,vig:.62,expo:1.10,bloom:.50}},
 rdX:{...LOOK.alley,yaw:1.0,sun:'#8a9af0',si:1.0,sd:[-7,8,-4],hs:'#5c66c8',hg:'#3c2858',hi:.95,fog:'#171a4a',fn:14,ff:170,tint:'#a4acea',p:{...LOOK.night.p,vig:.80,expo:1.06,bloom:.55}},
 rdE:{...LOOK.alley,yaw:1.0,sun:'#b8c4ff',si:2.0,sd:[-7,8,-4],hs:'#8c92ee',hg:'#7a4c70',hi:1.45,fog:'#4a3c80',fn:60,ff:460,tint:'#ccd0f6',p:{...LOOK.night.p,vig:.48,expo:1.12,bloom:.46}},
 cbN:{...LOOK.home,sky:'night',yaw:1.0,sun:'#8fa4ff',si:.35,sd:[-6,8,-4],hs:'#7a80e0',hg:'#4a2e58',hi:.78,fog:'#23286a',fn:40,ff:400,tint:'#b8b4ea',lt:[-1,'rgba(150,175,255,.26)','rgba(24,12,70,.44)'],p:{bloom:.42,ao:.95,sat:1.14,vig:.62,...BLU,expo:1.10}},
 cbX:{...LOOK.home,sky:'night',yaw:1.0,sun:'#7f90e8',si:.18,sd:[-6,8,-4],hs:'#565ec0',hg:'#2a1c44',hi:.62,fog:'#12153e',fn:10,ff:150,tint:'#a09cdc',lt:[-1,'rgba(150,180,255,.28)','rgba(14,8,56,.56)'],p:{bloom:.50,ao:1,sat:1.06,vig:.84,...BLU,expo:1.08}},
 hmD:{...LOOK.dusk,si:1.7,hi:1.75,fog:'#8a4e94',tint:'#f0dcec',p:{...LOOK.dusk.p,vig:.46}},
 hmN:{...LOOK.alley,si:1.1,hi:1.45,fog:'#2a2a64',fn:26,ff:140,tint:'#d8cdec',lt:[1,'rgba(255,214,140,.36)','rgba(40,20,90,.42)'],p:{...LOOK.night.p,vig:.52,expo:1.12,bloom:.44}},
 hmX:{...LOOK.alley,si:1.15,sd:[5,9,-5],hi:1.05,fog:'#141a46',fn:22,ff:110,tint:'#a8b0ea',p:{...LOOK.night.p,vig:.74,expo:1.08,bloom:.52}}});
const NOCAP=[],nocap=(a,b)=>NOCAP.push([a,b]);
const S=i=>RL[i][0],E=i=>RL[i][1],A=(i,k)=>RW[i][k];
const near=(t,k)=>{if(k>=.45){F.sat*=.90;grain(t,.13);}over.push(c=>{const g=c.createRadialGradient(540,900,300,540,900,1080);g.addColorStop(0,'rgba(4,3,18,0)');g.addColorStop(1,`rgba(4,3,18,${k})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});};
const dim=(k,col='4,4,24')=>{if(k>.004)over.push(c=>{c.fillStyle=`rgba(${col},${k})`;c.fillRect(0,0,W,HH);});};
const shk=(t,a,k=.05,d=.5)=>t<a?0:k*Math.exp(-(t-a)/d*4);
const jumpK=(t,a,k=30)=>t<a||t>a+.35?0:-Math.sin((t-a)/.35*Math.PI)*k;
const seq=(t,a)=>{let v=a[0][1];for(const[u,q]of a)if(t>=u)v=q;return v;};
const dof=(z,r=.7,k=.75)=>{F.dof=k;F.foc=z;F.rng=r;};
const dust=(t,n,c,s,o={})=>{for(let i=0;i<n;i++){const q=(t*(o.v||.12)+i*.137)%1;part(V(c.x+(((i*.618)%1)-.5)*s.x+Math.sin(t*.7+i)*.06,c.y+(.5-q)*s.y,c.z+(((i*.381)%1)-.5)*s.z),o.s||.04,o.col||'#d8dcc8',Math.sin(q*Math.PI)*(o.a||.6),o.k||1.4,1);}};
const cold=t=>Math.sin(t*62)*2.6;
const beat=t=>{const q=t*1.45%1;return Math.exp(-9*q)+.6*Math.exp(-11*Math.abs(q-.24))*(q>.2?1:0);};
const heart=(t,k=1)=>over.push(c=>{const b=beat(t)*k,g=c.createRadialGradient(540,900,380,540,900,1180);g.addColorStop(0,'rgba(60,0,20,0)');g.addColorStop(1,`rgba(70,0,24,${.30+.40*b})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});
const redG=(k,x=540,y=700)=>{if(k>.01)over.push(c=>{c.globalCompositeOperation='screen';const g=c.createRadialGradient(x,y,30,x,y,1300);g.addColorStop(0,`rgba(255,40,24,${.34*k})`);g.addColorStop(1,`rgba(120,0,20,${.10*k})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});};
const NZ=(()=>{const k=document.createElement('canvas');k.width=k.height=256;const c=k.getContext('2d'),d=c.createImageData(256,256),q=rnd(77);for(let i=0;i<d.data.length;i+=4){const v=q()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255;}c.putImageData(d,0,0);return k;})();
const grain=(t,k=.2,s=3)=>over.push(c=>{const r=rnd(Math.floor(t*15)*7+3),ox=-r()*256*s,oy=-r()*256*s;c.globalAlpha=k;c.globalCompositeOperation='overlay';c.imageSmoothingEnabled=false;for(let x=ox;x<W;x+=256*s)for(let y=oy;y<HH;y+=256*s)c.drawImage(NZ,x,y,256*s,256*s);});
// ================= people
const CAST={rim:RIMA,mom:MOM,dad:ABOY,akh:AKHO,jad:JADDA,shb:SHB},IX={rim:0,mom:1,dad:2,akh:3,jad:4,shb:5};
const shawl=(f=0,x)=>c=>{const X=f*16;c.save();c.strokeStyle='#e8b84a';c.lineWidth=6;c.setLineDash([3,11]);c.lineCap='round';c.beginPath();c.ellipse(X,-560,108,101,0,0,TAU);c.stroke();c.setLineDash([]);c.fillStyle='#d8d2cc';c.strokeStyle=INK;c.lineWidth=5;c.beginPath();c.moveTo(X-52,-634);c.quadraticCurveTo(X-6,-650,X+50,-634);c.quadraticCurveTo(X+20,-618,X-4,-634);c.quadraticCurveTo(X-24,-616,X-52,-634);c.closePath();c.fill();c.stroke();c.restore();if(x)x(c);};
const hnd=(c,x,y,r=15.5)=>{c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=INK;c.fill();};
const ln=(c,p,wd=17)=>{c.beginPath();c.moveTo(...p[0]);if(p.length===3)c.quadraticCurveTo(...p[1],...p[2]);else p.slice(1).forEach(q=>c.lineTo(...q));c.lineWidth=wd;c.strokeStyle=INK;c.lineCap='round';c.stroke();};
const full=(n,t,o={})=>{const tc=two(t);return{...CAST[n],y:Math.sin(tc*2+IX[n]*1.3)*2.5,eyes:blink(tc,IX[n]*.37)?'closed':'soft',mouth:'smile',...(o.sit?{armL:[-70,-322],armR:[70,-322],bL:.8,bR:-.8}:{armL:[-92,-300],armR:[92,-300],bL:.8,bR:-.8}),...o,...(n==='jad'?{onHead:shawl(o.f||0,o.onHead)}:{})};};
const P=(n,t,p,o={},hi=0)=>{const m=hi?HI:M[o.i??IX[n]];noSh(m,()=>m.draw(p,c=>{man(c,full(n,t,o));const s=o.s||CAST[n].s||1;if(o.rd){c.save();c.globalCompositeOperation='source-atop';const[x,y,r,k=1]=o.rd,g=c.createRadialGradient(x*s,y*s,8,x*s,y*s,r*s);g.addColorStop(0,`rgba(${o.rc||'255,60,40'},${.72*k})`);g.addColorStop(.5,`rgba(${o.rc||'220,20,40'},${.34*k})`);g.addColorStop(1,`rgba(10,4,40,${o.re??.30})`);c.fillStyle=g;c.fillRect(-900,-1500,1800,1900);c.restore();}if(o.cut!=null){c.save();c.globalCompositeOperation='destination-out';c.fillRect(-900,o.cut,1800,1900);c.restore();}if(o.wm){c.save();c.globalCompositeOperation='source-atop';c.fillStyle=o.wm;c.fillRect(-900,-1500,1800,1900);c.restore();}},{sh:o.sit?.25:1,...(o.d||{})}));if(o.al!=null){m.m.material.opacity=o.al;}return m;};
const tearsC=(c,t,k=1,f=0)=>{for(const s of[-1,1])for(let i=0;i<2;i++){const u=(t*.6+i*.5+(s>0?.23:0))%1,x=s*41-4+f*30,yy=-548+u*76;c.beginPath();c.moveTo(x,yy-16);c.quadraticCurveTo(x+13,yy+5,x,yy+10);c.quadraticCurveTo(x-13,yy+5,x,yy-16);c.globalAlpha=(1-u*u)*k;c.fillStyle='#bfeaff';c.fill();c.lineWidth=4;c.strokeStyle='#2a5a86';c.stroke();c.globalAlpha=1;}};
const laughA=(t,k=0)=>{const a=Math.sin(two(t)*15+k)*.5+.5;return{eyes:'happy',mouth:'laugh',brow:-.4,head:-.10+.10*a,y:-a*12,lean:.03*Math.sin(two(t)*7+k)};};
const talkS=(t,a)=>env(t)>.2?'ah':env(t)>.07?'o':a;
// a finger that comes to a button: v where it touches, k 0..1 how near it is, from which corner
const fing=(v,k,o={})=>over.push(c=>{const[x,y]=proj(v),s=o.s||1,ax=o.ax??1240,ay=o.ay??2160,dx=ax-x,dy=ay-y,d=Math.hypot(dx,dy),ux=dx/d,uy=dy/d,q=(1-k)*(o.far||520)*s,px=x+ux*q,py=y+uy*q;c.lineCap='round';c.strokeStyle=INK;c.fillStyle=INK;const hx=px+ux*96*s,hy=py+uy*96*s;c.lineWidth=30*s;c.beginPath();c.moveTo(px+ux*16*s,py+uy*16*s);c.lineTo(hx,hy);c.stroke();c.beginPath();c.arc(hx+ux*22*s,hy+uy*22*s,58*s,0,TAU);c.fill();c.lineWidth=50*s;c.beginPath();c.moveTo(hx,hy);c.quadraticCurveTo(hx+ux*300*s-uy*70*s,hy+uy*300*s+ux*70*s,ax+ux*200,ay+uy*200);c.stroke();c.fillStyle='rgba(255,255,255,.20)';c.beginPath();c.arc(hx+ux*6*s-18*s,hy+uy*6*s-20*s,14*s,0,TAU);c.fill();});
const TC=[];const timeCard=(c,t)=>{for(const[a,b,s,col,z=300]of TC){if(t<a||t>b)continue;const p=POP(t,a+.02,.20)*(1-ss(b-.10,b,t));c.save();c.translate(540,372);c.scale(p,p);c.font=`900 ${z}px Cairo`;c.direction='ltr';c.textAlign='center';c.lineJoin='round';c.lineWidth=z*.19;c.strokeStyle='#120a18';c.strokeText(s,0,z*.33);c.shadowColor=col;c.shadowBlur=60;c.fillStyle=col;c.fillText(s,0,z*.33);c.restore();}};
// ding: a ring that opens round the number
const ding=(v,T0,o={})=>over.push(c=>{const[x,y]=proj(v);for(const a of T0){const q=(RT0-a)/.5;if(q<0||q>1)continue;for(let i=0;i<2;i++){const r=(o.r||150)*(.5+eo(clamp(q*1.2-i*.2))*1.3);if(q*1.2-i*.2<=0)continue;c.globalAlpha=(1-q)*.9;for(const[w2,col]of[[20,INK],[10,o.col||'#ffe6a0']]){c.lineWidth=w2*(1-q*.6);c.strokeStyle=col;for(let k=0;k<6;k++){c.beginPath();c.arc(x,y,r,k*TAU/6+.2,k*TAU/6+.75);c.stroke();}}}}});let RT0=0;

// ================= things in a hand
const G2=(c,a,b,d,x0=-90,x1=90)=>{const g=c.createLinearGradient(x0,0,x1,0);g.addColorStop(0,a);g.addColorStop(.35,b);g.addColorStop(1,d);return g;};
function dal2(c,x,y,s=1,r=0,fl=1){c.save();c.translate(x,y);c.rotate(r);c.scale(s*fl,s);c.translate(0,-100);c.lineJoin=c.lineCap='round';const g=G2(c,'#b87420','#ffdc7a','#9a5a18'),S2=(p,f=g,w2=10)=>stroke2(c,()=>{c.beginPath();p();},f,w2);
 for(const[wd,col]of[[32,INK],[16,'#e0a63a']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(-46,-58);c.bezierCurveTo(-126,-70,-138,30,-78,68);c.stroke();}
 S2(()=>{c.moveTo(26,-2);c.bezierCurveTo(72,-6,108,-50,138,-102);c.bezierCurveTo(108,-90,72,-84,44,-80);c.closePath();});
 S2(()=>{c.moveTo(-60,122);c.lineTo(60,122);c.lineTo(62,112);c.bezierCurveTo(108,84,92,30,36,-6);c.lineTo(32,-28);c.lineTo(56,-74);c.lineTo(-56,-74);c.lineTo(-32,-28);c.lineTo(-36,-6);c.bezierCurveTo(-92,30,-108,84,-62,112);c.closePath();});
 S2(()=>{c.moveTo(-58,-74);c.quadraticCurveTo(-34,-118,-10,-124);c.lineTo(-10,-134);c.arc(0,-146,14,2.4,.74);c.lineTo(10,-124);c.quadraticCurveTo(34,-118,58,-74);c.closePath();});
 c.lineWidth=6;c.strokeStyle='#7a3f10';c.beginPath();c.moveTo(-36,-14);c.quadraticCurveTo(0,-6,36,-14);c.moveTo(-78,48);c.quadraticCurveTo(0,66,78,48);c.moveTo(-80,86);c.quadraticCurveTo(0,104,80,86);c.stroke();c.fillStyle='#7a3f10';for(let i=-2;i<=2;i++){c.beginPath();c.moveTo(i*30-11,84);c.lineTo(i*30,60);c.lineTo(i*30+11,84);c.fill();}
 c.strokeStyle='rgba(255,255,235,.9)';c.lineWidth=9;c.beginPath();c.moveTo(-52,34);c.quadraticCurveTo(-74,56,-68,80);c.moveTo(-34,-66);c.lineTo(-24,-46);c.stroke();c.restore();}
const lant=(c,x,y,s,k=1,t=0)=>{c.save();c.translate(x,y);c.scale(s,s);c.lineJoin=c.lineCap='round';if(k>0){const g=c.createRadialGradient(0,62,6,0,62,190);g.addColorStop(0,`rgba(255,206,110,${.75*k})`);g.addColorStop(.4,`rgba(255,160,60,${.25*k})`);g.addColorStop(1,'rgba(255,140,40,0)');c.fillStyle=g;c.fillRect(-200,-140,400,400);}
 c.lineWidth=9;c.strokeStyle=INK;c.beginPath();c.arc(0,16,26,Math.PI,0);c.stroke();stroke2(c,()=>{c.beginPath();c.moveTo(-14,8);c.lineTo(14,8);c.lineTo(30,28);c.lineTo(-30,28);c.closePath();},'#c9862a',7);stroke2(c,()=>{c.beginPath();c.moveTo(-28,28);c.lineTo(28,28);c.lineTo(34,94);c.lineTo(-34,94);c.closePath();},k>0?`rgb(${Math.round(120+135*k)},${Math.round(90+130*k)},${Math.round(80+60*k)})`:'#4a4a6a',7);
 if(k>0){const h=(1+.12*Math.sin(t*19))*k;c.fillStyle='#ff8a2a';c.beginPath();c.ellipse(0,68,12,22*h,0,0,TAU);c.fill();c.fillStyle='#fffbe0';c.beginPath();c.ellipse(0,73,6,12*h,0,0,TAU);c.fill();}
 c.lineWidth=5;c.beginPath();c.moveTo(0,28);c.lineTo(0,94);c.globalAlpha=.55;c.stroke();c.globalAlpha=1;stroke2(c,()=>{c.beginPath();c.roundRect(-40,92,80,18,6);},'#a8661c',7);c.restore();};

// ================= fright: faces that are almost ours, hands on glass, lights that go out
// white eyes, a pin for a pupil, a smile that is too wide. k: how wide (0: none)
const uf=(k=1)=>(c,p)=>{c.save();c.translate(0,-462);c.rotate(p.head||0);c.translate((p.f||0)*30,462+(p.fy||0)*12);c.lineJoin=c.lineCap='round';const L=p.look||[0,0];
 for(const s of[-1,1]){const g=c.createRadialGradient(s*39,-570,12,s*39,-566,58);g.addColorStop(0,'rgba(18,4,38,.92)');g.addColorStop(.55,'rgba(24,6,46,.55)');g.addColorStop(1,'rgba(24,6,46,0)');c.fillStyle=g;c.beginPath();c.arc(s*39,-566,58,0,TAU);c.fill();}
 for(const s of[-1,1]){c.beginPath();c.arc(s*39,-571,27,0,TAU);c.fillStyle='#f6f8ff';c.fill();c.lineWidth=6;c.strokeStyle=INK;c.stroke();c.beginPath();c.arc(s*39+L[0]*10,-571+L[1]*10,4.6,0,TAU);c.fillStyle=INK;c.fill();}
 if(k>.04){const w2=lerp(20,74,k),y=-520-14*k,lo=-505+66*k,M=new Path2D(`M${-w2} ${y}Q0 ${-508+6*k} ${w2} ${y}Q0 ${lo} ${-w2} ${y}Z`);c.fillStyle='#fffdf2';c.fill(M);c.save();c.clip(M);c.lineWidth=3.4;c.beginPath();for(let x=-66;x<=66;x+=13){c.moveTo(x,-560);c.lineTo(x*.92,-440);}c.stroke();c.restore();c.lineWidth=7;c.stroke(M);c.lineWidth=6;for(const s of[-1,1]){c.beginPath();c.moveTo(s*(w2-3),y-9);c.quadraticCurveTo(s*(w2+8),y-1,s*(w2+5),y+9);c.stroke();}}
 c.restore();};
const UFO=(k=1,o={})=>({eyes:'closed',mouth:'flat',brow:.15,browLift:.5,look:[0,0],f:0,onHead:uf(k),...o});
const FAMU=(k=1,o={})=>({rim:UFO(k,o),mom:UFO(k,{head:0,lean:0,...o}),dad:UFO(k,o),akh:UFO(k,{head:-.25,...o})});
// the four of them as a shadow on a wall
let SHM=null;const famSh=(x,y,z,wd)=>{if(!SHM){const k=document.createElement('canvas');k.width=1500;k.height=1000;const c=k.getContext('2d');[['dad',250,1.18],['mom',600,1.08],['rim',930,1.02],['akh',1240,.90]].forEach(([n,X,s])=>{c.save();c.translate(X,970);man(c,{...CAST[n],s,eyes:'closed',mouth:'flat',armL:[-92,-300],armR:[92,-300],bL:.8,bR:-.8});c.restore();});c.globalCompositeOperation='source-in';c.fillStyle='#1c0a34';c.fillRect(0,0,1500,1000);const t=new T.CanvasTexture(k);t.colorSpace=T.SRGBColorSpace;SHM=new T.Mesh(new T.PlaneGeometry(1,2/3),new T.MeshBasicMaterial({map:t,transparent:true,opacity:.86,depthWrite:false,fog:false}));SHM.renderOrder=3;scene.add(SHM);}
 SHM.visible=true;SHM.position.set(x,y,z);SHM.scale.set(wd,wd,1);restore.push(()=>{SHM.visible=false;});};
// lights out from a for d seconds; what=.. how black
const blk=(t,a,d=.08,k=1)=>{if(t>=a&&t<a+d)over.push(c=>{c.fillStyle=`rgba(2,1,8,${k})`;c.fillRect(0,0,W,HH);});};
// the blow itself: one white frame or two, then a red edge that sinks
const hit=(t,a,k=1)=>{const d=t-a;if(d<0||d>.7)return;F.sat*=.72;over.push(c=>{if(d<.07){c.fillStyle=`rgba(235,240,255,${.62*k})`;c.fillRect(0,0,W,HH);}const e=k*Math.exp(-d*4.2),g=c.createRadialGradient(540,900,360,540,900,1120);g.addColorStop(0,'rgba(120,0,16,0)');g.addColorStop(1,`rgba(130,0,20,${.75*e})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});};
// a hand laid flat on the glass
const palm=(c,x,y,s=1,r=0,col=INK,al=1)=>{c.save();c.globalAlpha=al;c.translate(x,y);c.rotate(r);c.scale(s,s);c.strokeStyle=c.fillStyle=col;c.lineCap='round';c.beginPath();c.ellipse(0,0,62,70,0,0,TAU);c.fill();for(const[x0,y0,x1,y1,w2]of[[-44,-34,-74,-134,31],[-15,-52,-24,-172,33],[17,-52,28,-168,33],[45,-32,76,-126,30],[-52,22,-122,-22,33]]){c.lineWidth=w2;c.beginPath();c.moveTo(x0,y0);c.lineTo(x1,y1);c.stroke();}c.restore();};
const slap=(t,a,x,y,s,r)=>{if(t<a)return;const k=eo(lin(a,a+.07,t));over.push(c=>{c.save();palm(c,x,y,s*lerp(1.5,1,k),r);c.globalAlpha=.16;palm(c,x+4,y+8,s*.80,r,'#8f9cff',.20);c.restore();});};
const KSL=E(22)+.46,MR=E(31)+.62,RS=E(37)+1.40,HP=E(27)+.16,G0=A(1,7)-.02,JN=A(20,4)-.06,SGT=E(13)+.30,S3=A(39,4)-.05;
const Z0=A(64,1)-.03,Z1=Z0+.16,Z2=Z0+1.02,V6=A(6,12)-.03;
