// Sets for «ورقة القواعد»: the power cut that walks through the حارة house by house, the candle in Rima's window, the note on the fridge, the dark stairs, and the candle everything is seen by.
import {T,pl,cvs,rnd} from './sets.js';
import {INK,TAU,stroke2} from './cast.js';
import {Kt} from './mizan.js';
import {sadu} from './kamera.js';
export const NT=[2.29,2.03,-2.075],STP=[.235,.36,-1.15,13],SW=1.18;// the note on the fridge door; one step: height, depth, where the first starts, how many; half the width of the stairs
export function buildWaraqa(scene,W){
 const sets=W.sets,glow=W.glow;
 const mk=n=>{const G=sets[n]=new T.Group();G.visible=false;scene.add(G);const K=new Kt(W.pm,2.8),B=new Kt(W.gm,1.6);const add=(w,h,t,x,y,z,col,k,o={})=>{const m=pl(o.G||G,w,h,t,x,y,z,{tr:1,add:1,fog:false,...o});m.material.color.set(col).multiplyScalar(k);m.renderOrder=6;return m;};const L=(c,i,d,x,y,z,q=1.4)=>{const l=new T.PointLight(c,i,d,q);l.position.set(x,y,z);l.userData.i=i;G.add(l);return l;};return{G,K,B,add,L,fin(){K.done(G);B.g.length&&B.done(G);}};};
 // ================= THE POWER CUT  W.cut 0: every window lit .. 1: all dark. Whole houses go at once, the far ones first, her side of the street last
 W.cut={value:0};
 const dark=(m,emis)=>{m.onBeforeCompile=s=>{s.uniforms.uCut=W.cut;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;uniform float uCut;\nfloat liveW(){vec2 h=floor(vec2(vWp.x/9.,vWp.z/6.5));float r=fract(sin(dot(h,vec2(12.9,78.2)))*4375.5);float d=length(vWp.xz-vec2(-2.5,42.))/70.;float o=.90*(1.-clamp(d,0.,1.))+.10*r;return step(uCut,o);}');
  s.fragmentShader=emis?s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance*=liveW();'):s.fragmentShader.replace('#include <opaque_fragment>','float lv=liveW();float gy=dot(outgoingLight,vec3(.33));outgoingLight=mix(vec3(.06,.08,.19)*(.35+gy*.5),outgoingLight,lv);\n#include <opaque_fragment>');};m.customProgramCacheKey=()=>'cut'+(emis?1:0);m.needsUpdate=true;};
 dark(W.litM,0);dark(W.city.material,1);
 // the candle that stays, upstairs in her house
 {const g=W.wnC=new T.Group();g.position.set(-2.55,6.05,44-.09);g.rotation.y=Math.PI;g.visible=false;W.street.add(g);
  const p=pl(g,1.06,1.36,cvs(424,544,(c,w,h)=>{const q=c.createRadialGradient(212,330,10,212,330,330);q.addColorStop(0,'#ffd890');q.addColorStop(.35,'#d8823a');q.addColorStop(.75,'#5a2a44');q.addColorStop(1,'#24183e');c.fillStyle=q;c.fillRect(0,0,w,h);c.fillStyle='#8a3a5a';for(const s of[0,1]){c.save();if(s){c.translate(w,0);c.scale(-1,1);}c.beginPath();c.moveTo(0,0);c.lineTo(110,0);c.quadraticCurveTo(90,300,26,h);c.lineTo(0,h);c.fill();c.restore();}
   c.fillStyle='#4a2436';c.fillRect(0,h-56,w,56);c.lineWidth=12;c.strokeStyle=INK;c.beginPath();c.moveTo(0,h-56);c.lineTo(w,h-56);c.stroke();stroke2(c,()=>{c.beginPath();c.ellipse(212,h-62,62,15,0,0,TAU);},'#e0a83a',9);stroke2(c,()=>{c.beginPath();c.roundRect(190,h-190,44,126,10);},'#fff6e2',9);c.lineWidth=6;c.beginPath();c.moveTo(212,h-190);c.lineTo(212,h-212);c.stroke();}),0,0,0,{fog:false});p.renderOrder=2;W.wnCp=p;
  W.wnF=pl(g,.15,.27,W.flT=cvs(100,180,(c,w,h)=>{const P=(k)=>{c.beginPath();c.moveTo(50,90-84*k);c.bezierCurveTo(50+20*k,90-34*k,50+46*k,90+6*k,50+38*k,90+44*k);c.bezierCurveTo(50+30*k,90+82*k,50-30*k,90+82*k,50-38*k,90+44*k);c.bezierCurveTo(50-46*k,90+6*k,50-20*k,90-34*k,50,90-84*k);};c.fillStyle='#ff9a2a';P(1);c.fill();c.translate(0,18);c.fillStyle='#ffe07a';P(.68);c.fill();c.translate(0,14);c.fillStyle='#fffbe8';P(.38);c.fill();}),0,-.03,.02,{tr:1,fog:false});W.wnF.renderOrder=3;W.wnF.material.color.setScalar(2);
  W.wnG=pl(g,3.8,3.8,glow,0,-.05,.05,{tr:1,add:1,fog:false});W.wnG.material.color.set('#ffa040').multiplyScalar(.9);W.wnG.renderOrder=6;}
 // ================= THE NOTE
 const KH=(c,s,x,y,z,col='#1a2f78',w=700,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.font=`${w} ${z}px Khat`;c.textAlign='right';c.direction='rtl';c.fillStyle=col;c.fillText(s,0,0);c.restore();};
 const note=W.ntT=cvs(1200,1560,(c,w,h)=>{const g=c.createLinearGradient(0,0,w,h);g.addColorStop(0,'#fffdf0');g.addColorStop(.6,'#fbf1cf');g.addColorStop(1,'#efdcae');c.fillStyle=g;c.fillRect(0,0,w,h);c.strokeStyle='rgba(90,140,200,.34)';c.lineWidth=4;for(let y=250;y<h-40;y+=118){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();}c.strokeStyle='rgba(220,80,90,.55)';c.beginPath();c.moveTo(w-110,0);c.lineTo(w-110,h);c.stroke();
  // folds
  for(const y of[h*.36,h*.68]){const q=c.createLinearGradient(0,y-26,0,y+26);q.addColorStop(0,'rgba(150,110,60,0)');q.addColorStop(.48,'rgba(150,110,60,.28)');q.addColorStop(.52,'rgba(255,255,255,.7)');q.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=q;c.fillRect(0,y-26,w,52);}
  const X=w-150;KH(c,'ريما،',X,232,150);KH(c,'إذا انقطعت الكهرباء:',X,410,128,'#1a2f78',700,.006);c.strokeStyle='#c8323a';c.lineWidth=8;c.lineCap='round';c.beginPath();c.moveTo(X-10,460);c.quadraticCurveTo(X-360,478,X-740,456);c.stroke();
  const n=(k,y)=>{c.strokeStyle='#c8323a';c.lineWidth=9;c.beginPath();c.ellipse(w-215,y-34,58,56,.1,.3,TAU+.1);c.stroke();c.font='700 104px Khat';c.fillStyle='#c8323a';c.textAlign='center';c.fillText(k,w-215,y+2);};
  n('١',640);KH(c,'لا تفتحين الباب لأحد.',X-150,640,118);n('٢',860);KH(c,'إذا سمعتي صوتي ينادي',X-150,860,112);KH(c,'من الدرج، لا تطلعين.',X-150,984,112);n('٣',1210);KH(c,'كل ساعة، عدّي أخوك.',X-150,1210,118);
  c.strokeStyle='#1a2f78';c.lineWidth=7;c.beginPath();c.moveTo(150,1400);c.bezierCurveTo(230,1330,270,1460,350,1390);c.bezierCurveTo(390,1360,420,1420,470,1384);c.stroke();c.lineWidth=12;c.strokeStyle='rgba(70,40,40,.55)';c.strokeRect(0,0,w,h);});
 {const G=sets.mat,g=W.nt=new T.Group();g.position.set(...NT);g.rotation.z=.035;G.add(g);const sh=pl(g,.60,.77,cvs(8,8,c=>{c.fillStyle='#5a3a3a';c.fillRect(0,0,8,8);}),.018,-.022,-.004,{tr:1});sh.material.opacity=.35;pl(g,.545,.71,cvs(8,8,c=>{c.fillStyle=INK;c.fillRect(0,0,8,8);}),0,0,-.002,{});W.ntP=pl(g,.53,.69,note,0,0,0,{lit:1});const k=new Kt(W.gm,1);k.sph(.045,.0,.30,.03,'#e2303a',.008,[1,1,.6]);k.tube([[0,.34,.03],[.02,.37,.03],[.05,.375,.03]],.008,'#3a8a3a',.004);k.done(g);
  // where the note was: the bare door, for the moment before it is found
  W.ntG=pl(G,1.9,2.1,glow,NT[0],NT[1],NT[2]+.10,{tr:1,add:1,fog:false});W.ntG.material.color.set('#ffb860').multiplyScalar(0);W.ntG.renderOrder=6;}
 // the wall behind the camera, for the shots that look back from the fridge
  {const G=W.bkW=new T.Group();sets.mat.add(G);G.visible=false;const k=new Kt(W.pm,2.6);k.box(8.6,4.6,.2,0,2.2,6.0,'#e8a45e',0);k.box(8.5,1.0,.08,0,.5,5.88,'#b0583e',0);k.box(1.3,2.8,.1,-.9,1.4,5.86,'#8a4e30',.02);k.done(G);}
 // the switch that dies, and the front door seen from inside the kitchen are drawn in the shots
 // ================= THE STAIRS   the foot of them is at z=-1.15; they climb away from the camera into the dark
 {const S=mk('drj'),{G,K,B,add,L}=S,[sh,sd,z0,n]=STP,up='#d9a878',lo='#7c3a4c',cr='#f6dfc0',top=n*sh,zt=z0-n*sd;
  const tile=cvs(512,512,(c,w,h)=>{for(let i=0;i<4;i++)for(let j=0;j<4;j++){c.fillStyle=(i+j)%2?'#f3e6cf':'#e2cba8';c.fillRect(i*128,j*128,128,128);c.strokeStyle='rgba(110,70,60,.35)';c.lineWidth=4;c.strokeRect(i*128,j*128,128,128);c.fillStyle='rgba(160,80,60,.55)';c.save();c.translate(i*128,j*128);c.rotate(Math.PI/4);c.fillRect(-9,-9,18,18);c.restore();}});tile.wrapS=tile.wrapT=T.RepeatWrapping;tile.repeat.set(2.6,3.4);pl(G,6.4,8,tile,0,0,2.4,{rx:-Math.PI/2,lit:1});
  for(let i=0;i<n;i++){const y=(i+1)*sh,z=z0-i*sd;K.box(SW*2,sh,sd,0,y-sh/2,z-sd/2,'#c98f62',.010);K.box(SW*2+.04,.05,sd+.05,0,y,z-sd/2+.015,'#a8683e',.008);}
  // a woven runner over the steps
  const rn=cvs(320,256,(c,w,h)=>{c.fillStyle='#9a2434';c.fillRect(0,0,w,h);sadu(c,0,0,44,h);sadu(c,w-44,0,44,h);c.fillStyle='#ffd76a';for(const x of[50,w-58])c.fillRect(x,0,8,h);c.save();c.translate(w/2,h/2);c.rotate(Math.PI/4);c.fillStyle='#ffd76a';c.fillRect(-42,-42,84,84);c.fillStyle='#1f6f7a';c.fillRect(-28,-28,56,56);c.fillStyle='#fff0d0';c.fillRect(-11,-11,22,22);c.restore();});
  for(let i=0;i<n;i++){const y=(i+1)*sh,z=z0-i*sd;pl(G,1.30,sh-.02,rn,0,y-sh/2-.01,z+.012,{lit:1});pl(G,1.30,sd+.03,rn,0,y+.030,z-sd/2+.02,{rx:-Math.PI/2,lit:1});}
  // walls: the left one runs all the way, the right one closes the stairwell above the rail
  const H=6.6;K.box(.2,H,12,-SW-.12,H/2,-1.6,up,0);K.box(.06,1.1,6.0,-SW+.0,.55,z0+3.0,lo,.01);K.box(.2,H,Math.abs(zt-z0)+3,SW+.12+.0,H/2,(z0+zt)/2-1.5,'#c99468',0);
  K.box(3.4,H,.2,SW+1.8,H/2,z0-.05,up,0);K.box(3.2,1.1,.08,SW+1.75,.55,z0+.08,lo,.012);K.box(3.2,.09,.13,SW+1.75,1.13,z0+.09,cr,.012);K.box(.06,1.1,.0+6.0,-SW+.0,.55,z0+3.0,lo,.0);K.box(.13,.09,6.0,-SW+.02,1.13,z0+3.0,cr,.012);K.box(.24,H,.30,SW+.12,H/2,z0+.02,cr,.018);
  // the skirting climbs with the stairs
  const ang=Math.atan2(sh,sd),len=Math.hypot(n*sh,n*sd);for(const s of[-1,1]){const g=new T.BoxGeometry(.06,.20,len);g.rotateX(ang);K.geo(g,s*(SW-.02),top/2+.30,(z0+zt)/2,'#8a4e30',.010);}
  // rail on the left wall, posts and rail on the right
  {const y=.95;B.tube([[-SW+.16,y+.05,z0+.25],[-SW+.16,y+sh*.6,z0-.1],[-SW+.16,y+top,zt]],.045,'#8a4e30',.012,24);for(let i=1;i<n;i+=3)B.sph(.035,-SW+.09,y+i*sh+.02,z0-i*sd,'#dd9230',.008);B.lathe([[.12,0],[.12,.12],[.07,.18],[.07,.95],[.12,1.0],[.13,1.12],[0,1.22]],SW-.06,0,z0+.22,'#8a4e30',.014,14);B.sph(.13,SW-.06,1.30,z0+.22,'#dd9230',.012);}
  // pictures that go up with the steps
  const fam=(a,b,q)=>cvs(300,360,(c,w,h)=>{c.fillStyle=q;c.fillRect(0,0,w,h);for(const[x,s,r,hc]of a){c.fillStyle=INK;c.beginPath();c.arc(x,h*.50,50*s+6,0,TAU);c.fill();c.fillStyle=hc;c.beginPath();c.arc(x,h*.49,50*s,0,TAU);c.fill();c.fillStyle='#efbd92';c.beginPath();c.arc(x,h*.52,37*s,0,TAU);c.fill();c.fillStyle=r;c.beginPath();c.roundRect(x-42*s,h*.52+38*s,84*s,190,28);c.fill();c.fillStyle=INK;for(const e of[-13,13]){c.beginPath();c.arc(x+e*s,h*.51,4.5,0,TAU);c.fill();}c.lineWidth=4;c.beginPath();c.arc(x,h*.53+4,11*s,.3,Math.PI-.3);c.strokeStyle=INK;c.stroke();}});
  const FR=[[z0-.75,2.35,fam([[105,1,'#f7f1e2','#f4efe4'],[205,.92,'#1f8a84','#7a2745']],0,'#ffe9bc')],[z0-1.95,3.15,fam([[150,1.1,'#f2799e','#2a1712']],0,'#d8efe6')],[z0-3.15,3.95,fam([[150,1.1,'#3f8fe0','#241512']],0,'#fbe0c8')]];
  for(const[z,y,t]of FR){K.box(.07,.92,.78,-SW+.03,y,z,'#a8683e',.014);pl(G,.62,.76,t,-SW+.075,y,z,{lit:1,ry:Math.PI/2});}
  // upstairs: a landing, a closed door one can only guess at, and the dark itself
  K.box(SW*2,.2,2.4,0,top-.1,zt-1.2,'#a8764e',0);K.box(SW*2,4,.2,0,top+2,zt-2.4,'#8a6a5a',0);K.box(1.1,2.5,.1,0,top+1.25,zt-2.26,'#5a3a34',.018);
  const veil=cvs(64,256,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'rgba(5,4,20,1)');g.addColorStop(.42,'rgba(5,4,20,.93)');g.addColorStop(.75,'rgba(5,4,20,.48)');g.addColorStop(1,'rgba(5,4,20,0)');c.fillStyle=g;c.fillRect(0,0,w,h);});W.veil=[];for(const[z,y,k]of[[zt+.9,top-.55,.96],[zt+2.0,top-1.35,.62],[z0-1.2,2.4,.30]]){const m=pl(G,SW*2.1,4.6,veil,0,y+2.3,z,{tr:1,fog:false});m.material.opacity=k;m.userData.k=k;m.renderOrder=4;W.veil.push(m);}
  // beside the foot of the stairs: a table with the telephone, a plant, coats
  K.box(1.2,.08,.46,SW+1.35,.86,z0+.40,'#a8683e',.016);for(const s of[-1,1])K.box(.07,.84,.40,SW+1.35+s*.52,.42,z0+.40,'#7a4326',.012);K.box(.36,.12,.28,SW+1.10,.97,z0+.42,'#c2412a',.014);B.tube([[SW+.92,1.10,z0+.42],[SW+1.10,1.17,z0+.42],[SW+1.28,1.10,z0+.42]],.045,'#c2412a',.01);B.lathe([[0,0],[.10,0],[.17,.16],[.13,.34],[.07,.44],[.10,.52]],SW+1.68,.90,z0+.40,'#2f8a9a',.012);
  {const q=rnd(8);K.lathe([[0,0],[.22,0],[.32,.42],[.36,.5]],SW+2.5,0,z0+.6,'#c8643a',.018,16);for(let i=0;i<14;i++){const g=new T.SphereGeometry(.13,8,6);g.scale(.5,3.2,.5);g.translate(0,.40,0);g.rotateZ((q()-.5)*1.7);g.rotateX((q()-.5)*1.5);K.geo(g,SW+2.5,.5,z0+.6,['#2f9a5a','#4ab86a','#257a4a'][i%3],.012);}}
  // the back of the hall, for when the camera is on the steps and looks down at her: a wall, a moonlit window
  K.box(6.8,4.6,.2,1.8,2.3,4.6,up,0);K.box(6.6,1.1,.08,1.8,.55,4.46,lo,.012);K.box(6.6,.09,.13,1.8,1.13,4.45,cr,.012);W.dP=pl(G,1.25,1.7,W.jSky[0],.35,2.55,4.44,{ry:Math.PI,fog:false});for(const s of[-1,1]){K.box(.12,1.94,.18,.35+s*.68,2.55,4.42,cr,.016);K.box(1.58,.13,.26,.35,2.55+s*.92,4.40,cr,.016);}K.box(.06,1.7,.1,.35,2.55,4.42,cr,.01);K.box(1.25,.06,.1,.35,2.80,4.42,cr,.01);
  K.box(.2,4.6,7,5.1,2.3,1.6,'#c08a60',0);W.dClk=W.mkClock(G,2.35,2.75,4.42,.42);W.dClk.g.rotation.y=Math.PI;
  W.dL=[L('#7f9cff',9,12,.4,3.2,3.2)];S.fin();}
 // ================= THE CANDLE'S LIGHT: one lamp that goes where the candle goes
 W.cn=new T.PointLight('#ffa24a',0,9,1.5);scene.add(W.cn);
 W.wrqReset=()=>{W.cut.value=0;W.wnC.visible=false;W.cn.intensity=0;W.nt.visible=true;W.ntG.material.color.setScalar(0);W.ntP.material.color.setScalar(1);};W.wrqReset();
}
