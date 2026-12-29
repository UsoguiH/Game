// Sets for «ليلة الغبار»: the orange dust behind every window, the sala with the tall window (its handle, the glass, the print of a small hand), her window seen from the street.
import {T,pl,cvs,rnd} from './sets.js';
import {INK,TAU,stroke2,lerp,clamp,man} from './cast.js';
import {Kt} from './mizan.js';
export const GZ=-2,GX=0,GY=2.28,GW=1.96,GH=2.36;// the wall of the window; the middle of the glass, its size
export const HND=[.02,2.10,-1.80];// the handle
export const PLM_=[.46,2.52];// where the small hand is, on the glass
// a small hand, the way a child spreads it. (0,0) is the middle of the palm; about 200 high
export const kidHand=(c,s=1)=>{c.save();c.scale(s,s);c.lineCap='round';c.beginPath();c.ellipse(0,18,44,48,0,0,TAU);c.fill();for(const[x0,y0,x1,y1,w]of[[-28,-10,-52,-70,23],[-9,-22,-17,-98,24],[13,-22,17,-96,24],[31,-8,49,-66,22],[-34,30,-80,2,24]]){c.lineWidth=w;c.beginPath();c.moveTo(x0,y0);c.lineTo(x1,y1);c.stroke();}c.restore();};
export function buildGhubar(scene,W){
 const sets=W.sets,glow=W.glow,sm=new T.MeshLambertMaterial({vertexColors:true}),N=512;
 // ---- soft noise that tiles, painted once: banks of dust
 const bank=(seed,n,r0,r1,col)=>{const k=document.createElement('canvas');k.width=k.height=N;const c=k.getContext('2d'),q=rnd(seed);for(let i=0;i<n;i++){const x=q()*N,y=q()*N,r=r0+q()*(r1-r0),a=.10+q()*.22;for(const ox of[-N,0,N])for(const oy of[-N,0,N]){if(x+ox+r<0||x+ox-r>N||y+oy+r<0||y+oy-r>N)continue;const g=c.createRadialGradient(x+ox,y+oy,0,x+ox,y+oy,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(x+ox-r,y+oy-r,2*r,2*r);}}return k;};
 const dk=bank(5,90,40,130,'96,34,14'),lt=bank(8,80,30,110,'255,206,120');
 const dc=document.createElement('canvas');dc.width=400;dc.height=500;const dg=dc.getContext('2d'),dt=W.dsT=new T.CanvasTexture(dc);dt.colorSpace=T.SRGBColorSpace;
 // the air outside. k 0..1: how thick, day: morning after it
 W.dust=(t,k=1)=>{const c=dg,g=c.createLinearGradient(0,0,0,500);g.addColorStop(0,'#c4581c');g.addColorStop(.45,'#ef8c34');g.addColorStop(1,'#a8481a');c.globalCompositeOperation='source-over';c.globalAlpha=1;c.fillStyle=g;c.fillRect(0,0,400,500);
  for(const[im,v,vy,a,s]of[[dk,-95,14,.95,1.1],[lt,-150,-10,.62,.9],[dk,-260,20,.6,1.7]]){const z=N*s,ox=((t*v)%z+z)%z-z,oy=((t*vy)%z+z)%z-z;c.globalAlpha=a*k;for(let x=ox;x<400;x+=z)for(let y=oy;y<500;y+=z)c.drawImage(im,x,y,z,z);}
  c.lineCap='round';for(let i=0;i<46;i++){const v=420+(i*97)%360,x=460-((t*v+i*131)%560),y=(i*0.618%1)*500+Math.sin(t*3+i)*9,l=16+(i*7)%34;c.globalAlpha=(.20+.35*((i*.37)%1))*k;c.strokeStyle=i%3?'#ffdc9a':'#7a2c10';c.lineWidth=1.5+(i%3);c.beginPath();c.moveTo(x,y);c.lineTo(x+l,y-3);c.stroke();}
  c.globalAlpha=1;dt.needsUpdate=true;};W.dust(0);
 // ================= THE SALA WITH THE TALL WINDOW   x ±3.4, window wall z=-2, the wall behind the camera z=4.4
 {const G=sets.shb=new T.Group();G.visible=false;scene.add(G);const K=new Kt(sm,2.6),B=new Kt(W.gm,1.4),H=4.7,z=GZ,cr='#f4e2cc',up='#4f7f8e',lo='#2f5360';
  const add=(w,h,t,x,y,z2,col,k,o={})=>{const m=pl(o.G||G,w,h,t,x,y,z2,{tr:1,add:1,fog:false,...o});m.material.color.set(col).multiplyScalar(k);m.renderOrder=6;return m;},L=(c,i,d,x,y,z2,q=1.4)=>{const l=new T.PointLight(c,i,d,q);l.position.set(x,y,z2);l.userData.i=i;G.add(l);return l;};
  const wpT=cvs(512,512,c=>{c.fillStyle=up;c.fillRect(0,0,512,512);c.strokeStyle='rgba(255,226,170,.20)';c.lineWidth=7;for(let i=0;i<4;i++)for(let j=0;j<4;j++){const x=i*128+(j%2)*64+32,y=j*128+64;c.save();c.translate(x,y);c.rotate(Math.PI/4);c.strokeRect(-24,-24,48,48);c.fillStyle='rgba(255,226,170,.16)';c.fillRect(-9,-9,18,18);c.restore();}});wpT.wrapS=wpT.wrapT=T.RepeatWrapping;
  const wall=(w,h,x,y,z2,ry=0)=>{const t=wpT.clone();t.needsUpdate=true;t.repeat.set(w/1.9,h/1.9);return pl(G,w,h,t,x,y,z2,{ry,lit:1});};
  const fl=cvs(512,512,c=>{const q=rnd(9);for(let i=0;i<8;i++){c.fillStyle=i%2?'#a06a48':'#94603f';c.fillRect(i*64,0,64,512);c.fillStyle='rgba(50,20,30,.38)';c.fillRect(i*64,0,3,512);c.fillRect(i*64,q()*512,64,3);}});fl.wrapS=fl.wrapT=T.RepeatWrapping;fl.repeat.set(3,3);pl(G,7,7,fl,0,0,1.2,{rx:-Math.PI/2,lit:1});
  // the wall with the hole in it
  const a=GX-GW/2-.12,b=GX+GW/2+.12,y0=GY-GH/2-.12,y1=GY+GH/2+.12;for(const[w,h,x,y]of[[a+3.4,H,(a-3.4)/2,H/2],[3.4-b,H,(b+3.4)/2,H/2],[b-a,y0,GX,y0/2],[b-a,H-y1,GX,(H+y1)/2]]){wall(w,h,x,y,z+.01);K.box(w,h,.26,x,y,z-.13,'#6a4a44',0);}
  for(const s of[-1,1]){wall(6.6,H,s*3.4,H/2,1.2,-s*Math.PI/2);K.box(.2,H,6.6,s*3.54,H/2,1.2,up,0);}K.box(7.1,.2,6.8,0,H+.1,1.2,'#7a90a0',0);
  for(const[p,q]of[[-3.4,a-.06],[b+.06,3.4]]){K.box(q-p,.95,.07,(p+q)/2,.475,z+.05,lo,.012);K.box(q-p,.09,.12,(p+q)/2,.99,z+.07,cr,.012);}K.box(b-a+.2,.92,.06,GX,.46,z+.05,lo,.012);for(const s of[-1,1]){K.box(.07,.95,6.6,s*3.36,.475,1.2,lo,.012);K.box(.12,.09,6.6,s*3.34,.99,1.2,cr,.012);}
  // the frame, the deep sill, two leaves that meet in the middle
  for(const s of[-1,1])K.box(.17,GH+.34,.30,GX+s*(GW/2+.10),GY,z+.05,cr,.018);K.box(GW+.50,.17,.32,GX,GY+GH/2+.10,z+.05,cr,.018);K.box(GW+.66,.12,.66,GX,GY-GH/2-.10,z+.22,cr,.018);
  const lf=W.shL=new T.Group();G.add(lf);{const k=new Kt(sm,2);for(const s of[-1,1]){k.box(.09,GH,.10,GX+s*.052,GY,z+.02,'#fff0da',.012);k.box(.09,GH,.10,GX+s*(GW/2-.04),GY,z+.02,'#fff0da',.012);k.box(GW/2,.09,.10,GX+s*GW/4,GY+GH/2-.04,z+.02,'#fff0da',.012);k.box(GW/2,.09,.10,GX+s*GW/4,GY-GH/2+.04,z+.02,'#fff0da',.012);k.box(GW/2-.1,.05,.07,GX+s*GW/4,GY+.62,z+.02,'#fff0da',.010);}k.done(lf);}
  {const g=W.shH=new T.Group();g.position.set(...HND);G.add(g);const k=new Kt(W.gm,1);k.box(.10,.42,.05,0,0,-.10,'#c98a2a',.012);k.done(G===g?G:g);const h=new T.Group();g.add(h);W.shHn=h;const k2=new Kt(W.gm,1);k2.sph(.055,0,0,-.03,'#ffd060',.012);k2.tube([[0,0,-.02],[.02,-.10,.03],[.01,-.27,.04]],.034,'#ffc23a',.012,8);k2.done(h);}
  // the dust behind it, the glass with dust in its corners, the hand
  W.shP=pl(G,GW+.3,GH+.3,dt,GX,GY,z-.34,{fog:false});
  W.shGl=pl(G,GW,GH,cvs(490,590,(c,w,h)=>{const g=c.createRadialGradient(w/2,h*.44,h*.16,w/2,h/2,h*.66);g.addColorStop(0,'rgba(255,214,150,0)');g.addColorStop(1,'rgba(222,150,80,.62)');c.fillStyle=g;c.fillRect(0,0,w,h);const q=rnd(3);for(let i=0;i<900;i++){const y=h-Math.pow(q(),2.4)*h*.55;c.fillStyle=`rgba(255,220,160,${.10+.3*q()})`;c.fillRect(q()*w,y,1+q()*2.4,1+q()*2.4);}c.fillStyle='rgba(255,255,255,.16)';c.beginPath();c.moveTo(60,0);c.lineTo(130,0);c.lineTo(30,h*.6);c.lineTo(0,h*.6);c.lineTo(0,h*.2);c.fill();}),GX,GY,z-.05,{tr:1,fog:false});W.shGl.renderOrder=1;
  const hT=cvs(420,480,(c,w,h)=>{const k=document.createElement('canvas');k.width=w;k.height=h;const d=k.getContext('2d');d.translate(w/2,h/2+34);d.fillStyle=d.strokeStyle='#ffe9c0';kidHand(d,1.75);d.setTransform(1,0,0,1,0,0);d.globalCompositeOperation='source-atop';const q=rnd(12);for(let i=0;i<2600;i++){d.fillStyle=q()<.5?'rgba(150,70,24,.38)':'rgba(255,250,226,.55)';d.fillRect(q()*w,q()*h,1+q()*4,1+q()*4);}d.strokeStyle='rgba(150,72,26,.42)';d.lineWidth=5;for(const[x0,y0,x1,y1,x2,y2]of[[-54,40,0,10,60,46],[-46,74,4,50,48,86]]){d.beginPath();d.moveTo(w/2+x0,h/2+34+y0);d.quadraticCurveTo(w/2+x1,h/2+34+y1,w/2+x2,h/2+34+y2);d.stroke();}
   c.shadowColor='rgba(70,20,6,.95)';c.shadowBlur=26;c.drawImage(k,0,0);c.shadowBlur=9;c.drawImage(k,0,0);c.shadowColor='transparent';for(let i=0;i<420;i++){const u=q()*TAU,r=120+q()*90;c.fillStyle=`rgba(255,232,190,${.5*q()})`;c.fillRect(w/2+Math.cos(u)*r*.8,h/2+20+Math.sin(u)*r,2+q()*2,2+q()*2);}});
  W.shK=pl(G,.60,.686,hT,PLM_[0],PLM_[1],z-.03,{tr:1,fog:false});W.shK.renderOrder=2;W.shK.material.side=T.DoubleSide;W.hdT=hT;
  // curtains, a rod
  B.box(3.6,.07,.07,GX,GY+GH/2+.42,z+.34,'#dd9230',.012);for(const s of[-1,1]){B.sph(.10,GX+s*1.84,GY+GH/2+.42,z+.34,'#ffc25a',.012);for(let i=0;i<5;i++)K.cyl(.09,.14,3.3,GX+s*(1.24+i*.145),GY-.18,z+.32+(i%2)*.05,i%2?'#c8443a':'#a8302f',.014,8);K.box(.78,.10,.22,GX+s*1.52,1.62,z+.36,'#ffd076',.012);}
  // on the left the sofa, on the right a table with a candle's place, over it the clock; a rug
  K.box(1.5,.50,2.6,-2.66,.30,.9,'#7a2f52',.022);K.box(.46,1.15,2.7,-3.14,.72,.9,'#8f3a62',.022);for(const q of[-.44,2.24])K.box(1.5,.78,.30,-2.66,.46,q,'#8f3a62',.022);for(const q of[.2,1.55])K.box(.16,.55,.6,-2.82,.88,q,'#ffc25a',.018);
  K.box(1.10,.09,.60,2.64,.98,z+.46,'#a8623c',.016);K.box(1.0,.88,.52,2.64,.50,z+.46,'#8a4a2a',.016);for(const y of[.34,.70]){K.box(.84,.28,.05,2.64,y,z+.74,'#a8623c',.010);B.sph(.04,2.64,y,z+.78,'#ffd060',.008);}
  const r=pl(G,3.6,2.5,cvs(720,500,(c,w,h)=>{c.fillStyle='#8a2436';c.fillRect(0,0,w,h);c.lineWidth=14;c.strokeStyle=INK;c.strokeRect(7,7,w-14,h-14);c.lineWidth=10;c.strokeStyle='#ffd076';c.strokeRect(36,36,w-72,h-72);for(let i=0;i<4;i++)for(let j=0;j<2;j++){c.save();c.translate(130+i*154,160+j*180);c.rotate(Math.PI/4);c.fillStyle='#ffd076';c.fillRect(-48,-48,96,96);c.fillStyle='#2f6a72';c.fillRect(-32,-32,64,64);c.fillStyle='#fff0d0';c.fillRect(-12,-12,24,24);c.restore();}}),0,.012,.9,{rx:-Math.PI/2,lit:1});r.renderOrder=1;
  W.shC=W.mkClock(G,2.62,3.05,z+.10,.50);
  const fam=cvs(460,360,(c,w,h)=>{c.fillStyle='#f4e2c0';c.fillRect(0,0,w,h);for(const[x,s,r2,hc,sk]of[[92,1.05,'#f7f1e2','#f4efe4','#d9a070'],[196,1.0,'#1f8a84','#7a2745','#efbd92'],[296,.86,'#f2799e','#2a1712','#efbd92'],[380,.70,'#3f8fe0','#241512','#efbd92']]){const y=h-34-150*s;c.fillStyle=INK;c.beginPath();c.arc(x,y,48*s+5,0,TAU);c.fill();c.fillStyle=hc;c.beginPath();c.arc(x,y-3,48*s,0,TAU);c.fill();c.fillStyle=sk;c.beginPath();c.arc(x,y+7,37*s,0,TAU);c.fill();c.fillStyle=r2;c.beginPath();c.roundRect(x-40*s,y+44*s,80*s,200,24);c.fill();c.fillStyle=INK;for(const e of[-12,12]){c.beginPath();c.arc(x+e*s,y+4,4.2,0,TAU);c.fill();}c.lineWidth=4;c.strokeStyle=INK;c.beginPath();c.arc(x,y+10,11*s,.3,Math.PI-.3);c.stroke();}});
  K.box(1.24,1.0,.06,-2.52,2.92,z+.05,'#dd9230',.016);pl(G,1.10,.86,fam,-2.52,2.92,z+.09,{lit:1});
  // behind the camera: the dark door to the stairs
  wall(6.8,H,0,H/2,4.4,Math.PI);K.box(6.8,.95,.07,0,.475,4.36,lo,.012);K.box(6.8,.09,.12,0,.99,4.34,cr,.012);K.box(1.5,3.2,.14,1.3,1.6,4.33,'#160c1c',.02);for(const s of[-1,1])K.box(.16,3.3,.24,1.3+s*.80,1.62,4.30,cr,.018);K.box(1.78,.18,.26,1.3,3.30,4.30,cr,.018);for(const[x,y,c0]of[[-1.2,2.7,'#ffd076'],[-2.3,2.45,'#e88a5a']]){K.box(.86,1.05,.06,x,y,4.34,'#a8623c',.016);K.box(.70,.88,.05,x,y,4.31,c0,0);}
  // light: the window's, the bulb's
  const beam=cvs(128,256,c=>{const g=c.createLinearGradient(0,0,0,256);g.addColorStop(0,'rgba(255,255,255,.85)');g.addColorStop(1,'rgba(255,255,255,0)');c.filter='blur(6px)';c.beginPath();c.moveTo(34,0);c.lineTo(94,0);c.lineTo(126,256);c.lineTo(2,256);c.closePath();c.fillStyle=g;c.fill();});
  W.shBm=add(3.4,4.6,beam,GX,.03,z+2.4,'#ff9a40',.5,{rx:-Math.PI/2});W.shWg=add(4.4,4.8,glow,GX,GY,z+.5,'#ff8a30',.30);
  K.cyl(.015,.015,.9,.6,4.25,1.0,'#241310',0,6);W.shB=new T.Mesh(new T.SphereGeometry(.13,18,14),new T.MeshBasicMaterial({color:'#ffdf9a',fog:false}));W.shB.position.set(.6,3.72,1.0);G.add(W.shB);K.cyl(.09,.30,.20,.6,3.92,1.0,'#ffc25a',.014,18);W.shBg=add(3.2,3.2,glow,.6,3.7,1.1,'#ffb050',.6);
  W.sL=[L('#ff8c38',26,13,GX,2.6,z+2.5),L('#ffc27a',26,13,.6,3.3,1.2),L('#ff8a3a',9,9,0,1.2,2.6)];
  K.done(G);B.done(G);}
 // ================= HER WINDOW FROM THE STREET, the second storey. she is in it
 {const g=W.ghW=new T.Group();g.position.set(-2.55,6.05,43.90);g.rotation.y=Math.PI;g.visible=false;W.street.add(g);
  const pic=(f)=>cvs(530,680,(c,w,h)=>{const q=c.createRadialGradient(w*.5,h*.7,20,w*.5,h*.6,h*.72);q.addColorStop(0,'#ffc070');q.addColorStop(.4,'#a85a34');q.addColorStop(1,'#2a1830');c.fillStyle=q;c.fillRect(0,0,w,h);c.fillStyle='#8a2c30';for(const s of[0,1]){c.save();if(s){c.translate(w,0);c.scale(-1,1);}c.beginPath();c.moveTo(0,0);c.lineTo(120,0);c.quadraticCurveTo(96,h*.55,30,h);c.lineTo(0,h);c.fill();c.restore();}
   if(f){c.save();c.translate(w/2,h+440);c.scale(1.32,1.32);man(c,{...W.RIMA_,s:1,f:0,look:[0,.2],eyes:'wide',mouth:'flat',brow:-1,browLift:.8,armL:[-60,-430],armR:[60,-430],bL:.8,bR:-.8});c.restore();const g2=c.createLinearGradient(0,0,0,h);g2.addColorStop(0,'rgba(30,12,40,.55)');g2.addColorStop(1,'rgba(255,170,80,.10)');c.fillStyle=g2;c.fillRect(0,0,w,h);}
   c.fillStyle='#f0dcc0';c.fillRect(w/2-9,0,18,h);c.fillRect(0,h*.26,w,12);c.lineWidth=16;c.strokeStyle='#f0dcc0';c.strokeRect(0,0,w,h);});
  W.ghP0=pic(0);W.ghP1=pic(1);W.ghP=pl(g,1.06,1.36,W.ghP1,0,0,0,{fog:false});W.ghP.renderOrder=2;W.ghK=pl(g,.30,.343,W.hdT,.20,.16,.02,{tr:1,fog:false});W.ghK.renderOrder=3;W.ghG=pl(g,3.6,3.6,glow,0,0,.06,{tr:1,add:1,fog:false});W.ghG.material.color.set('#ff9a40').multiplyScalar(.55);W.ghG.renderOrder=6;}
 W.ghbReset=()=>{W.ghW.visible=false;W.ghK.visible=false;W.ghP.material.map=W.ghP1;W.shK.visible=false;W.shK.material.opacity=1;W.shHn.rotation.z=0;W.shL.position.set(0,0,0);W.shP.visible=true;W.shC.set(23);W.sL.forEach(l=>l.intensity=l.userData.i);if(W.bP&&W.bPm0)W.bP.material.map=W.bPm0;};
 W.bPm0=W.bP&&W.bP.material.map;W.ghbReset();
}
