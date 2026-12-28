// ريما's home: the majlis where her mother sits, and her bedroom at night (x = 30).
import {T,pl,cvs,rnd} from './sets.js';
import {INK,TAU,stroke2} from './cast.js';
import {Kt} from './mizan.js';
export function buildHome(scene,W){
 const G=W.home=new T.Group();G.visible=false;scene.add(G);const K=new Kt(W.pm,2.8),B=new Kt(W.gm,1.6),glow=W.glow;
 const add=(w,h,t,x,y,z,col,k,o={})=>{const m=pl(G,w,h,t,x,y,z,{tr:1,add:1,fog:false,...o});m.material.color.set(col).multiplyScalar(k);m.renderOrder=6;return m;};
 const rug=(a,b,d)=>cvs(1024,768,(c,w,h)=>{c.fillStyle=a;c.fillRect(0,0,w,h);c.lineWidth=14;c.strokeStyle=INK;c.strokeRect(7,7,w-14,h-14);c.fillStyle=b;c.fillRect(44,44,w-88,h-88);c.fillStyle=d;for(let i=0;i<30;i++){for(const y of[72,h-72]){c.save();c.translate(80+i*30,y);c.rotate(Math.PI/4);c.fillRect(-9,-9,18,18);c.restore();}}c.fillStyle=a;c.fillRect(110,110,w-220,h-220);for(let k=0;k<3;k++){c.save();c.translate(w/2+(k-1)*250,h/2);c.rotate(Math.PI/4);for(const[s,q]of[[210,INK],[196,d],[150,b],[100,a],[52,d]]){c.fillStyle=q;c.fillRect(-s/2,-s/2,s,s);}c.restore();}const q=rnd(4);c.fillStyle='rgba(20,5,20,.10)';for(let i=0;i<700;i++)c.fillRect(q()*w,q()*h,14,2);});
 // window with an arch: dusk outside or night with the moon
 const pane=n=>cvs(512,768,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);(n?[['0','#0b1640'],['.6','#23407e'],['1','#4a6aa8']]:[['0','#5a3a9a'],['.55','#e0709a'],['1','#ffc27a']]).forEach(([a,q])=>g.addColorStop(+a,q));c.fillStyle=g;c.fillRect(0,0,w,h);const q=rnd(6);if(n){c.fillStyle='#fff';for(let i=0;i<60;i++)c.fillRect(q()*w,q()*h*.8,3,3);const m=c.createRadialGradient(330,210,10,330,210,190);m.addColorStop(0,'rgba(200,220,255,.9)');m.addColorStop(.3,'rgba(150,180,255,.35)');m.addColorStop(1,'rgba(150,180,255,0)');c.fillStyle=m;c.fillRect(0,0,w,h);c.fillStyle='#fffbe8';c.beginPath();c.arc(330,210,56,0,TAU);c.fill();}
   c.fillStyle=n?'#0a1030':'#4a2a5a';for(let x=0,i=0;x<w;i++){const bw=60+q()*80,bh=120+q()*190;c.fillRect(x,h-bh,bw,bh);c.fillStyle='#ffc860';for(let y=h-bh+20;y<h-20;y+=38)for(let k=x+12;k<x+bw-18;k+=28)if(q()<.4)c.fillRect(k,y,12,18);c.fillStyle=n?'#0a1030':'#4a2a5a';x+=bw+6;}});
 const winFr=(x,y,z,w,h,n)=>{const m=pl(G,w,h,pane(n),x,y,z,{fog:false});m.material.color.setScalar(1.15);for(const s of[-1,1])K.box(.12,h+.2,.2,x+s*w/2,y,z+.04,'#f4dcc0',.02);for(const s of[-1,0,1])K.box(w+(s?.3:0),s?.14:.06,.2,x,y+s*h/2,z+.04,'#f4dcc0',.02);K.box(.06,h,.12,x,y,z+.04,'#f4dcc0',.012);
  const cu=n?'#5a4aa0':'#2f8a82';for(const s of[-1,1])for(let i=0;i<4;i++)K.cyl(.13,.17,h+.7,x+s*(w/2+.18+i*.2),y-.1,z+.18,i%2?cu:n?'#7060b8':'#3aa89c',.015,8);B.box(w+2,.07,.07,x,y+h/2+.32,z+.25,'#dd9230',.012);return m;};
 const frame=(x,y,z,w,h,f)=>{K.box(w+.16,h+.16,.08,x,y,z,'#a8683e',.02);pl(G,w,h,cvs(256,Math.round(256*h/w),f),x,y,z+.05,{lit:1});};
 // ================= majlis
 {const z=-4;K.box(12,.2,9,0,-.1,0,'#b07a56',0);K.box(12,5.2,.2,0,2.6,z,'#ecd0a4',0);K.box(.2,5.2,9,-5.6,2.6,0,'#d8a878',0);K.box(.2,5.2,9,5.6,2.6,0,'#d8a878',0);K.box(12,.2,9,0,5.25,0,'#c89a72',0);
  K.box(12,1.1,.08,0,.55,z+.12,'#2f8a82',.015);K.box(12,.09,.14,0,1.13,z+.13,'#f4dcc0',.012);for(let i=-9;i<=9;i++)K.box(.05,1.0,.03,i*.6,.55,z+.18,'#236a66',0);K.box(12,.16,.16,0,4.55,z+.12,'#f4dcc0',.015);
  const r=pl(G,6.6,4.4,rug('#7c3350','#d9a05a','#f3e2c0'),.6,.012,-.6,{rx:-Math.PI/2,lit:1});r.renderOrder=1;
  // door to the street, standing open
  K.box(2.1,3.7,.12,-3.5,1.85,z+.12,'#8a4e30',.025);const o=pl(G,1.75,3.45,pane(0),-3.5,1.75,z+.19,{fog:false});o.material.color.setScalar(.9);K.box(.1,3.45,1.5,-4.35,1.75,z+.95,'#c8743e',.025);for(const y of[.9,2.4])K.box(.13,1.1,.9,-4.33,y,z+.95,'#a85a2e',.012);B.sph(.08,-4.24,1.7,z+1.5,'#dd9230',.012);
  winFr(2.9,3.0,z+.13,1.7,2.1,0);
  // sofa and cushions
  K.box(5.2,.5,1.2,1.9,.27,z+.85,'#7a2745',.03);K.box(5.2,.95,.34,1.9,.85,z+.34,'#8f3154',.03);for(let i=0;i<3;i++)K.box(1.62,.2,1.05,.2+i*1.7,.6,z+.92,'#a8406a',.022);for(const s of[-1,1])K.box(.36,.85,1.25,1.9+s*2.72,.45,z+.87,'#7a2745',.03);for(const[x,c]of[[-.1,'#ffc25a'],[3.9,'#37b8b0']])K.box(.62,.55,.2,x,1.0,z+.72,c,.025,x>1?.3:-.2);
  // tea table
  K.box(1.7,.1,.85,1.3,.52,-1.1,'#c8743e',.022);for(const a of[-.7,.7])for(const b of[-.3,.3])K.box(.09,.5,.09,1.3+a,.25,-1.1+b,'#8a4e30',.012);B.lathe([[0,0],[.13,0],[.16,.12],[.08,.26],[.1,.36],[.03,.46],[0,.5]],1.75,.57,-1.1,'#dd9230',.012);for(const x of[.85,1.1])K.cyl(.06,.045,.09,x,.62,-.95,'#fffaf0',.01,12);K.lathe([[0,0],[.16,0],[.24,.08]],1.35,.57,-1.25,'#37b8b0',.012);for(const[a,b]of[[0,0],[.08,.04],[-.08,.03]])K.sph(.06,1.35+a,.66,-1.25+b,'#7a3a20',.01);
  // lamp, shelf, pictures, plant
  B.cyl(.04,.04,2.5,4.9,1.3,z+1.0,'#dd9230',.012,10);B.cyl(.26,.3,.07,4.9,.05,z+1.0,'#dd9230',.015);K.lathe([[.3,.55],[.52,0]],4.9,2.4,z+1.0,'#ffe0a0',.02);W.hl=add(3.6,3.6,glow,4.9,2.6,z+1.2,'#ffb868',.55);
  frame(-.1,3.1,z+.14,1.0,1.25,(c,w,h)=>{c.fillStyle='#bfe0ea';c.fillRect(0,0,w,h);c.fillStyle='#e6bd8c';c.fillRect(0,h*.62,w,h);c.fillStyle='#2f9a5a';for(const x of[70,180]){c.fillRect(x-6,h*.3,12,h*.4);for(let i=0;i<7;i++){c.save();c.translate(x,h*.3);c.rotate(i*.9);c.fillRect(0,-5,62,10);c.restore();}}});
  frame(1.15,3.3,z+.14,.8,.8,(c,w,h)=>{c.fillStyle='#fff3d8';c.fillRect(0,0,w,h);for(const[x,s,q,b]of[[92,1,'#1f8a84','#7a2745'],[172,.74,'#f2799e','#2a1712']]){c.fillStyle=b;c.beginPath();c.arc(x,h*.42+(1-s)*70,48*s,0,TAU);c.fill();c.fillStyle='#efbd92';c.beginPath();c.arc(x,h*.44+(1-s)*70,35*s,0,TAU);c.fill();c.fillStyle=q;c.beginPath();c.roundRect(x-38*s,h*.62+(1-s)*52,76*s,150,26);c.fill();c.fillStyle=INK;for(const e of[-12,12]){c.beginPath();c.arc(x+e*s,h*.43+(1-s)*70,4,0,TAU);c.fill();}}});
  K.lathe([[0,0],[.24,0],[.34,.5],[.38,.6]],-1.75,0,z+.7,'#c8643a',.02,16);const q=rnd(5);for(let i=0;i<14;i++){const g=new T.SphereGeometry(.13,8,6);g.scale(.5,3.4,.5);g.translate(0,.42,0);g.rotateZ((q()-.5)*1.7);g.rotateX((q()-.5)*1.5);K.geo(g,-1.75,.6,z+.7,['#2f9a5a','#4ab86a','#257a4a'][i%3],.012);}}
 // ================= bedroom
 {const X=30,z=-4;K.box(9,.2,9,X,-.1,0,'#8a6a90',0);K.box(9,5.2,.2,X,2.6,z,'#6f9ab8',0);K.box(.2,5.2,9,X-4,2.6,0,'#5f88a8',0);K.box(.2,5.2,9,X+4,2.6,0,'#5f88a8',0);K.box(9,.16,.14,X,.1,z+.12,'#e8dcff',.012);
  winFr(X+1.75,3.0,z+.13,1.7,2.2,1);
  // bed: headboard on the wall, blanket towards us
  K.box(2.7,1.7,.2,X-.7,.95,z+.25,'#e8e0ff',.03);for(const s of[-1,0,1])K.sph(.16,X-.7+s*1.15,1.9,z+.25,'#ffc25a',.015);K.box(2.6,.55,3.7,X-.7,.32,z+2.2,'#c8b8e8',.03);K.box(1.5,.34,.62,X-.7,.78,z+.75,'#fffaf4',.025);
  const bl=pl(G,2.72,2.7,cvs(512,512,c=>{c.fillStyle='#2f78c8';c.fillRect(0,0,512,512);c.fillStyle='#ffd76a';const s=(x,y,r)=>{c.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,k=i%2?r*.45:r;c.lineTo(x+Math.cos(a)*k,y+Math.sin(a)*k);}c.fill();};for(let i=0;i<5;i++)for(let j=0;j<5;j++)s(56+i*100+(j%2)*46,50+j*100,24);c.fillStyle='#eaf4ff';c.fillRect(0,0,512,46);}),X-.7,.86,z+2.75,{rx:-Math.PI/2,lit:1});bl.receiveShadow=true;K.box(2.74,.4,2.7,X-.7,.65,z+2.75,'#245fa6',.025);
  // toys, shelf, stars
  K.box(1.3,.1,.42,X-2.9,2.9,z+.3,'#ffc25a',.02);for(const[a,c,h]of[[-.45,'#e2483c',.5],[-.3,'#37b8b0',.44],[-.16,'#ffd23f',.52],[-.02,'#4a6ad8',.4]])K.box(.12,h,.3,X-2.9+a,2.95+h/2,z+.3,c,.014);K.sph(.19,X-2.55,3.12,z+.32,'#f2799e',.016);K.box(.8,.75,.6,X+.95,.38,z+.6,'#ffc25a',.025);B.cyl(.03,.16,.3,X+.95,.9,z+.6,'#dd9230',.012);K.lathe([[.14,.3],[.27,0]],X+.95,1.05,z+.6,'#fff0c8',.015);
  const r=pl(G,4,3,rug('#4a6ad8','#8ad0ff','#fff0c8'),X+.6,.012,.8,{rx:-Math.PI/2,lit:1});r.renderOrder=1;
  const st=cvs(128,128,c=>{c.fillStyle='#fff';c.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,k=i%2?26:58;c.lineTo(64+Math.cos(a)*k,64+Math.sin(a)*k);}c.fill();});for(const[x,y,s]of[[-2.2,4.2,.3],[-1.2,3.6,.2],[-.3,4.4,.26],[-1.6,2.7,.16],[.3,3.6,.18],[3.2,4.5,.24]]){const m=pl(G,s,s,st,X+x,y,z+.12,{tr:1,fog:false});m.material.color.set('#fff0a0').multiplyScalar(1.5);}
  W.moonB=add(3.4,5.4,cvs(256,256,c=>{const g=c.createLinearGradient(0,0,0,256);g.addColorStop(0,'rgba(255,255,255,.75)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.filter='blur(6px)';c.beginPath();c.moveTo(150,0);c.lineTo(230,0);c.lineTo(130,256);c.lineTo(10,256);c.fill();}),X+.9,2.0,z+1.6,'#8ab0ff',.30);}
 W.homeL=[new T.PointLight('#ffc07a',26,14,1.4),new T.PointLight('#8ab0ff',18,14,1.4),new T.PointLight('#ffb06a',10,10,1.5)];W.homeL[0].position.set(2.6,3.6,-.4);W.homeL[1].position.set(31.6,3.4,-1.6);W.homeL[2].position.set(-2.6,3.0,1.0);G.add(...W.homeL);
 K.done(G);B.done(G);
 // the slip the scale prints: little card with a red number
 W.slipT=cvs(320,220,(c,w,h)=>{c.fillStyle='#fff6dc';c.fillRect(0,0,w,h);c.lineWidth=14;c.strokeStyle=INK;c.strokeRect(7,7,w-14,h-14);c.fillStyle='#0f6a58';c.fillRect(14,14,w-28,44);c.textAlign='center';c.direction='rtl';c.fillStyle='#fff';c.font='900 30px Cairo';c.fillText('ميزان الصيدلية',w/2,47);c.fillStyle='#c8202a';c.font='900 104px Cairo';c.fillText('سنتين',w/2,166);});
 W.slip=new T.Mesh(new T.PlaneGeometry(.52,.36),new T.MeshLambertMaterial({map:W.slipT,side:T.DoubleSide}));W.slip.castShadow=true;W.slip.visible=false;scene.add(W.slip);
}
