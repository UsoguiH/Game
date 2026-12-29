// Sets for «أبوي رجع مرتين»: the sofa and the wet window in the hall, the neighbours' door in the street, the plate and the cup on the breakfast table.
import {T,pl,cvs,rnd} from './sets.js';
import {INK,TAU,stroke2,lerp} from './cast.js';
import {Kt} from './mizan.js';
export const SOF=[1.42,.10,[.30,1.46]];// the sofa: x, y and the two places on it
export const WNW=[-2.27,2.28,2.55,1.70,2.10];// the window in the hall: x, y, z, width, height
export const NBD=[4.02,31.2];// the neighbours' door in the street
export const CUP=[-.78,.866,-.14];
export function buildAbuy(scene,W){
 const sets=W.sets,glow=W.glow,sm=new T.MeshLambertMaterial({vertexColors:true});
 const add=(G,w,h,t,x,y,z,col,k,o={})=>{const m=pl(G,w,h,t,x,y,z,{tr:1,add:1,fog:false,...o});m.material.color.set(col).multiplyScalar(k);m.renderOrder=6;return m;};
 // ---- a window with rain on it, painted anew for each picture
 const rc=document.createElement('canvas');rc.width=340;rc.height=420;const rg=rc.getContext('2d'),rt=W.rgT=new T.CanvasTexture(rc);rt.colorSpace=T.SRGBColorSpace;
 const Q=rnd(21),BD=Array.from({length:120},()=>[Q()*340,Q()*420,1.4+Q()*4.2]),RN=Array.from({length:15},()=>[Q()*340,Q(),.10+Q()*.22,4+Q()*4,Q()*9]);
 W.rainG=(t,o={})=>{const c=rg,f=o.fl||0;const g=c.createLinearGradient(0,0,0,420);if(o.day){g.addColorStop(0,'#7cc4f4');g.addColorStop(.7,'#d8f0fa');g.addColorStop(1,'#ffe8b8');}else{g.addColorStop(0,'#0a1236');g.addColorStop(.6,'#1f3a78');g.addColorStop(1,'#141a44');}c.globalAlpha=1;c.fillStyle=g;c.fillRect(0,0,340,420);
  if(!o.day){for(const[x,y,r,a]of[[80,250,60,.8],[250,215,46,.65],[180,320,38,.5],[300,340,30,.4]]){const h=c.createRadialGradient(x,y,2,x,y,r);h.addColorStop(0,`rgba(255,196,110,${a})`);h.addColorStop(1,'rgba(255,150,70,0)');c.fillStyle=h;c.fillRect(x-r,y-r,2*r,2*r);}c.strokeStyle='rgba(190,214,255,.30)';c.lineWidth=2;for(let i=0;i<34;i++){const x=(i*97)%360,y=((t*1.7+i*.317)%1)*520-60;c.beginPath();c.moveTo(x,y);c.lineTo(x-7,y+46);c.stroke();}}
  if(f>0){c.fillStyle=`rgba(220,232,255,${f})`;c.fillRect(0,0,340,420);}
  for(const[x,y,r]of BD){c.fillStyle=o.day?'rgba(255,255,255,.55)':'rgba(170,200,255,.50)';c.beginPath();c.arc(x,y,r,0,TAU);c.fill();c.fillStyle='rgba(255,255,255,.8)';c.beginPath();c.arc(x-r*.3,y-r*.3,r*.3,0,TAU);c.fill();}
  if(!o.day)for(const[x,p,v,r,k]of RN){const y=((p+t*v)%1.2)*420-30,X=x+Math.sin(y*.05+k)*6;const h=c.createLinearGradient(0,y-110,0,y);h.addColorStop(0,'rgba(200,222,255,0)');h.addColorStop(1,'rgba(200,222,255,.55)');c.strokeStyle=h;c.lineWidth=r*.9;c.beginPath();for(let i=0;i<=8;i++){const q=y-110+i*13.7;c.lineTo(x+Math.sin(q*.05+k)*6,q);}c.stroke();c.fillStyle='rgba(222,236,255,.9)';c.beginPath();c.ellipse(X,y,r,r*1.35,0,0,TAU);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(X-r*.3,y-r*.4,r*.3,0,TAU);c.fill();}
  rt.needsUpdate=true;};W.rainG(0);
 // ================= the hall gets a sofa, a rug and a window
 {const G=W.abS=new T.Group();sets.mamar.add(G);const K=new Kt(sm,2.6),B=new Kt(W.gm,1.4),[x,,zz]=SOF,c0='#1f6f7a',c1='#2b8a94',zc=(zz[0]+zz[1])/2,L=3.0;
  K.box(1.02,.34,L,1.52,.30,zc,c0,.022);K.box(1.0,.20,L-.5,1.46,.52,zc,c1,.022);K.box(.42,1.02,L,2.06,.70,zc,c0,.022);for(const s of[-1,1])K.box(1.06,.62,.30,1.54,.52,zc+s*(L/2-.02),c0,.022);for(const s of[-1,1])K.box(.20,.52,.62,1.80,.84,zc+s*.93,s>0?'#ffc25a':'#e8704a',.018);for(const s of[-1,1])for(const e of[1.12,2.1])K.cyl(.05,.04,.16,e,.08,zc+s*(L/2-.14),'#7a4326',.01,8);
  const r=pl(G,2.5,3.7,cvs(500,740,(c,w,h)=>{c.fillStyle='#8a2436';c.fillRect(0,0,w,h);c.lineWidth=14;c.strokeStyle=INK;c.strokeRect(7,7,w-14,h-14);c.lineWidth=10;c.strokeStyle='#ffd076';c.strokeRect(34,34,w-68,h-68);for(let i=0;i<2;i++)for(let j=0;j<4;j++){c.save();c.translate(155+i*190,125+j*164);c.rotate(Math.PI/4);c.fillStyle='#ffd076';c.fillRect(-52,-52,104,104);c.fillStyle='#2f6a72';c.fillRect(-35,-35,70,70);c.fillStyle='#fff0d0';c.fillRect(-13,-13,26,26);c.restore();}}),-.10,.014,zc+.05,{rx:-Math.PI/2,lit:1});r.renderOrder=1;
  const[wx,wy,wz,ww,wh]=WNW,g=new T.Group();g.position.set(wx,wy,wz);g.rotation.y=Math.PI/2;G.add(g);W.abW=pl(g,ww,wh,rt,0,0,.02,{fog:false});const k=new Kt(sm,2),b=new Kt(W.gm,1.2);for(const s of[-1,1]){k.box(.13,wh+.26,.20,s*(ww/2+.05),0,.06,'#fff0da',.016);k.box(ww+.24,.13,.20,0,s*(wh/2+.05),.06,'#fff0da',.016);}k.box(.08,wh,.10,0,0,.06,'#fff0da',.012);k.box(ww,.07,.10,0,.42,.06,'#fff0da',.012);k.box(ww+.5,.10,.40,0,-wh/2-.12,.18,'#fff0da',.016);b.box(ww+1.3,.07,.07,0,wh/2+.34,.30,'#dd9230',.012);for(const s of[-1,1]){b.sph(.09,s*(ww/2+.70),wh/2+.34,.30,'#ffc25a',.012);for(let i=0;i<4;i++)k.cyl(.08,.12,wh+.75,s*(ww/2+.18+i*.13),-.06,.28+(i%2)*.05,i%2?'#e0a83a':'#c98a2a',.014,8);}k.done(g);b.done(g);
  W.abWg=add(g,3.4,3.8,glow,0,0,.30,'#6a90ff',.28);W.abWf=add(G,2.4,4.6,glow,-1.05,.03,wz,'#7a9cff',.22,{rx:-Math.PI/2});W.abWl=new T.PointLight('#8aa8ff',0,9,1.4);W.abWl.position.set(-1.4,2.3,wz);G.add(W.abWl);K.done(G);B.done(G);}
 W.abOR=null;
 // ================= what one sees through the open door: the street in the rain, and the rain itself
 {const p=W.abO=pl(sets.mamar,9,7,cvs(1080,840,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#070c26');g.addColorStop(.55,'#16244f');g.addColorStop(.72,'#24386e');g.addColorStop(.721,'#1a2450');g.addColorStop(1,'#101634');c.fillStyle=g;c.fillRect(0,0,w,h);
  const q=rnd(6);for(let s=0;s<2;s++)for(let i=4;i>=0;i--){const d=1-i*.18,bw=190*d,x=s?w/2+52+(4-i)*74:w/2-52-(4-i)*74-bw,y=h*.725+26*d,H=430*d;c.fillStyle=['#0c1230','#101839','#152046','#1b2852','#22315e'][i];c.fillRect(x,y-H,bw,H);for(let k=0;k<4;k++)for(let j=0;j<2;j++){if(q()<.55)continue;c.fillStyle=q()<.6?'#ffb860':'#ffd99a';c.fillRect(x+bw*(.18+j*.42),y-H*(.9-k*.21),bw*.2,H*.10);}}
  for(const[x,y,r]of[[w*.40,h*.47,150],[w*.615,h*.42,190]]){const m=c.createRadialGradient(x,y,4,x,y,r);m.addColorStop(0,'rgba(255,220,150,.95)');m.addColorStop(.12,'rgba(255,184,90,.55)');m.addColorStop(1,'rgba(255,150,60,0)');c.fillStyle=m;c.fillRect(x-r,y-r,2*r,2*r);c.fillStyle='#0a0e28';c.fillRect(x-3,y+6,7,h*.74-y);const n=c.createLinearGradient(0,h*.74,0,h);n.addColorStop(0,'rgba(255,190,100,.55)');n.addColorStop(1,'rgba(255,170,80,0)');c.fillStyle=n;for(let i=0;i<9;i++)c.fillRect(x-26+q()*30,h*(.745+i*.027),24+q()*30,7);}}),0,2.4,-7.7,{fog:false});p.renderOrder=-1;
  const k=document.createElement('canvas');k.width=256;k.height=384;const g=k.getContext('2d'),t_=new T.CanvasTexture(k);t_.colorSpace=T.SRGBColorSpace;const m=W.abR=pl(sets.mamar,2.6,3.9,t_,0,1.7,-3.75,{tr:1,fog:false});m.renderOrder=3;
  const f=pl(sets.mamar,3.4,3.2,cvs(64,128,(c,w,h)=>{const z=c.createLinearGradient(0,0,0,h);z.addColorStop(0,'#1a2450');z.addColorStop(1,'#3a4470');c.fillStyle=z;c.fillRect(0,0,w,h);}),0,.012,-4.7,{rx:-Math.PI/2,fog:false});f.renderOrder=0;W.abOf=f;
  W.rainR=t=>{const c=g;c.clearRect(0,0,256,384);c.lineCap='round';for(let i=0;i<110;i++){const z=.35+((i*.618)%1),x=((i*.7548777)%1)*270,y=((t*(1.9+z*.7)+i*.5698403)%1)*470-60;c.globalAlpha=.24+.36*z*.6;c.strokeStyle='#cfe0ff';c.lineWidth=.6+z*.7;c.beginPath();c.moveTo(x,y);c.lineTo(x-3*z,y+34*z);c.stroke();}c.globalAlpha=1;t_.needsUpdate=true;};}
 // ================= the neighbours' door
 {const G=W.nb=new T.Group();G.position.set(NBD[0],0,NBD[1]);G.rotation.y=-Math.PI/2;W.street.add(G);const K=new Kt(W.pm,2.4),cr='#f6dfc0';
  K.box(3.6,5.0,.5,0,2.5,-.22,'#c98a5e',.03);K.box(3.8,.22,.7,0,5.05,-.18,cr,.02);K.box(3.64,.6,.56,0,.3,-.2,'#8a4e40',.02);K.box(2.5,.18,1.1,0,.09,.5,'#dccab4',.02);for(const s of[-1,1])K.box(.26,3.3,.30,s*.90,1.75,.10,cr,.02);K.box(2.2,.26,.36,0,3.42,.12,cr,.02);
  W.nbIn=pl(G,1.6,3.1,cvs(320,620,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#ffd590');g.addColorStop(.75,'#f0a25a');g.addColorStop(1,'#c87a4a');c.fillStyle=g;c.fillRect(0,0,w,h);c.fillStyle='rgba(120,50,50,.5)';c.fillRect(0,h*.64,w,h*.17);}),0,1.75,.05,{fog:false});
  const d=W.nbD=new T.Group();d.position.set(-.78,.18,.10);G.add(d);{const k=new Kt(W.pm,2),m=new Kt(W.gm,1);k.box(1.56,3.08,.10,.78,1.55,0,'#2f7a5e',.018);for(const e of[.40,1.16])for(const y of[.66,1.52,2.42])k.box(.56,.66,.05,e,y,.06,'#48a07e',.012);m.tor(.09,.022,1.34,1.50,.12,'#ffd76a',.008);k.done(d);m.done(d);}
  W.nbG=add(G,3.4,4.6,glow,0,1.7,.45,'#ffa840',.0);W.nbF=add(G,2.4,4.4,glow,0,.20,1.9,'#ffb050',.0,{rx:-Math.PI/2});W.nbL=new T.PointLight('#ffb050',0,9,1.4);W.nbL.position.set(0,1.9,1.4);G.add(W.nbL);
  {const k=new Kt(W.gm,1.2);k.tube([[0,3.96,.02],[0,4.06,.3],[0,3.95,.5]],.03,'#2a2238',.01);k.lathe([[.05,0],[.10,-.05],[.26,-.2],[.28,-.24]],0,3.95,.5,'#8a3a2a',.014);k.done(G);}K.done(G);}
 W.nbO=k=>{W.nbD.rotation.y=-1.75*k;W.nbG.material.color.set('#ffa840').multiplyScalar(.8*k);W.nbF.material.color.set('#ffb050').multiplyScalar(.7*k);W.nbL.intensity=22*k;W.nbIn.material.color.setScalar(.25+.75*Math.min(1,k*2));};
 // ================= breakfast: his full plate and his cup
 {const G=W.abB=new T.Group();sets.dine.add(G);const K=new Kt(sm,1.6),B=new Kt(W.gm,1.1),[x,y,z]=CUP;
  B.lathe([[0,0],[.10,0],[.13,.018],[.13,.026]],x,y,z,'#fff6e6',.006,24);B.lathe([[0,.02],[.050,.02],[.066,.06],[.050,.115],[.062,.175]],x,y,z,'#b8401c',.007,22);B.lathe([[.060,.16],[.066,.195]],x,y,z,'#fff2dc',.004,22);B.sph(.012,x+.10,y+.035,z+.02,'#ffd060',.003);
  {const q=rnd(4),X=-.95,Z=-.5;for(let i=0;i<5;i++)B.sph(.075,X+(q()-.5)*.14,.915+i*.012,Z+(q()-.5)*.13,['#c8742a','#e0a24a','#b8642a'][i%3],.008,[1.2,.55,1]);for(const[x,z,r]of[[-.10,.05,.3],[.09,-.05,-.5]]){const g=new T.CylinderGeometry(.10,.10,.022,3);g.rotateY(r);g.rotateZ(.35);B.geo(g,X+x,.955,Z+z,'#f0cf92',.008);}for(let i=0;i<6;i++)B.sph(.020,X+Math.cos(i*1.7)*.11,.915,Z+Math.sin(i*1.7)*.10,i%2?'#3a2a4a':'#4a8a3a',.004);}
  K.done(G);B.done(G);G.visible=false;}
 W.abReset=()=>{W.abO.visible=W.abR.visible=W.abOf.visible=false;W.abS.visible=true;W.abWl.intensity=0;W.abWg.material.opacity=1;W.nb.visible=true;W.nbO(0);W.abB.visible=false;};
 W.abReset();
}
