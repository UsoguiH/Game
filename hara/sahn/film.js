import {T,ITEMS} from './sets.js';
import {buildMizan,AR} from './mizan.js';
import {Post,Mirror} from './post.js';
import {buildHome} from './home.js';
import {buildKamera,sadu} from './kamera.js';
import {buildBab,HZ} from './bab.js';
import {buildQatawa,gy,RY,NEST} from './qatawa.js';
import {kat,KATS,SUKKAR,JARA,MUDIR,ASWAD,head as katHead} from './cats.js';
import {buildDallah} from './dallah.js';
import {buildSaah,RUG,CH,DR,LT} from './saah.js';
import {buildMakan} from './makan.js';
import {buildJihaz} from './jihaz.js';
import {buildWaraqa,NT,STP,SW} from './waraqa.js';
import {buildSafirah,HARIS,haris,whis,lant,cord,zill,HWP,GR} from './safirah.js';
import {buildSahn,PT,CT_,PZ,PX,CX,TZ,TY,BDX,BDZ,HDX,HDZ,SX,SZ,RZ,JX} from './sahn.js';
import {man,lerp,clamp,INK,TAU,stroke2,DAD,MOM,KS,KID,UMM,MAN2,RIMA,JADD,SAYD,NOURA,BRO,FAISAL,SALEH,AKHO,ABOY,SAAD,ABLA,MOMN} from './cast.js';
import {rnd} from './sets.js';
const W=1080,HH=1920,V=(x,y,z)=>new T.Vector3(x,y,z);
const D=await(await fetch('audio/tl.json')).json(),REF=await(await fetch('audio/tl_ref.json')).json();
// story time (what the shots are written in) <-> real time (the voice actually used), pinned at every line's start and end
const PIN=D.PIN||[[0,0],...D.L.flatMap((q,i)=>[[q[0],REF.L[i][0]],[q[1],REF.L[i][1]]])].filter((q,i,a)=>!i||q[0]>a[i-1][0]);
const SL=(()=>{const n=PIN.length,h=[],d=[],m=Array(n);for(let i=0;i<n-1;i++){h.push(PIN[i+1][0]-PIN[i][0]);d.push((PIN[i+1][1]-PIN[i][1])/h[i]);}m[0]=d[0];m[n-1]=1;for(let i=1;i<n-1;i++){const a=2*h[i]+h[i-1],b=h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i]);}return m;})();
const story=t=>{const n=PIN.length;if(t>=PIN[n-1][0])return PIN[n-1][1]+t-PIN[n-1][0];let i=0;while(t>=PIN[i+1][0])i++;const h=PIN[i+1][0]-PIN[i][0],u=(t-PIN[i][0])/h,v=u*u,w=v*u;return PIN[i][1]*(2*w-3*v+1)+h*SL[i]*(w-2*v+u)+PIN[i+1][1]*(3*v-2*w)+h*SL[i+1]*(w-v);};let RT=0;
const ss=(a,b,x)=>{const k=clamp((x-a)/(b-a));return k*k*(3-2*k);},lin=(a,b,x)=>clamp((x-a)/(b-a)),eo=k=>1-Math.pow(1-k,3),ei=k=>k*k*k,io=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2,L1=k=>k;
const pulse=(t,a,d)=>t<a||t>a+d?0:1-(t-a)/d,two=t=>Math.floor(t*15+1e-6)/15,back=k=>{const c=1.9;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2);};
const spring=(t,a,f=16,d=6)=>t<a?0:Math.exp(-d*(t-a))*Math.cos(f*(t-a)),wob=(t,a,f=16,d=6)=>t<a?0:Math.exp(-d*(t-a))*Math.sin(f*(t-a));
const blink=(t,o=0)=>((t+o)%3.1)<.1;
let END0=0;const env=t=>t?D.env[Math.max(0,Math.round(RT*30))]||0:0,talk=(t,a='flat')=>env(t)>.2?'open':env(t)>.07?'o':a;
const cv=document.getElementById('out');cv.width=W;cv.height=HH;const X=cv.getContext('2d');
const gc=document.createElement('canvas');const R=new T.WebGLRenderer({canvas:gc,antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,HH,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(50,W/HH,.1,700);const post=new Post(R,W,HH),mir=new Mirror(R,W,HH);
await document.fonts.load('700 72px Khat','ريما');await document.fonts.load('400 72px Khat','ريما');await document.fonts.load('900 72px Cairo','صيدلية ٣٠ 3:00');
const w=await buildMizan(scene,mir);buildHome(scene,w);scene.fog=new T.Fog('#223',10,60);
const K=2.3/700;
// ---- people: drawings on cards that face the camera; `lt` lays the light of the place over the drawing
class Bill{constructor(res=1.25){const cw=1160,ch=1440,ox=580,oy=1330;this.c=document.createElement('canvas');this.c.width=cw*res;this.c.height=ch*res;this.g=this.c.getContext('2d');Object.assign(this,{res,ox,oy});const t=this.t=new T.CanvasTexture(this.c);t.colorSpace=T.SRGBColorSpace;t.premultiplyAlpha=true;t.anisotropy=4;const g=new T.PlaneGeometry(cw*K,ch*K);g.translate((cw/2-ox)*K,(oy-ch/2)*K,0);
  this.m=new T.Mesh(g,new T.MeshBasicMaterial({map:t,transparent:true,premultipliedAlpha:true,alphaTest:.02,side:T.DoubleSide,fog:true}));this.m.castShadow=true;this.m.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:t,alphaTest:.5,side:T.DoubleSide});scene.add(this.m);}
 draw(pos,f,o={}){const g=this.g,lt=o.lt||Lk.lt;this.m.visible=true;g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-over';g.clearRect(0,0,this.c.width,this.c.height);g.setTransform(this.res,0,0,this.res,this.ox*this.res,this.oy*this.res);if(o.sh!==0){g.save();g.scale(1,.16);const r=g.createRadialGradient(0,0,10,0,0,150);r.addColorStop(0,'rgba(12,4,18,.6)');r.addColorStop(1,'rgba(12,4,18,0)');g.fillStyle=r;g.fillRect(-160,-160,320,320);g.restore();}f(g);
  if(lt){g.setTransform(this.res,0,0,this.res,this.ox*this.res,this.oy*this.res);g.globalCompositeOperation='source-atop';const s=(o.ls??lt[0])*(o.k||1),A=g.createLinearGradient(-150*s,-700,150*s,-250);A.addColorStop(0,lt[1]);A.addColorStop(.42,'rgba(255,255,255,0)');A.addColorStop(.58,'rgba(40,10,70,0)');A.addColorStop(1,lt[2]);g.fillStyle=A;g.fillRect(-580,-1330,1160,1440);g.globalCompositeOperation='source-over';}
  this.t.needsUpdate=true;this.m.position.copy(pos);this.m.material.color.set(o.tint||Lk.tint);this.m.renderOrder=o.ro||5;}}
const M=[0,1,2,3,4,5,6,7,8].map(()=>new Bill()),EX=[0,1,2,3,4,5,6].map(()=>new Bill(.55));
const LOOK={
 dusk:{sky:'dusk',yaw:.35,sun:'#ff9a66',si:2.1,sd:[-9,7,-6],hs:'#7a78e0',hg:'#7a4a8a',hi:2.0,fog:'#a2589c',fn:26,ff:165,tint:'#efe2f6',lt:[-1,'rgba(255,170,110,.34)','rgba(60,30,130,.46)'],pk:1,inn:1,dry:.36,pud:.95,
  p:{bloom:.36,ao:.9,sat:1.12,vig:.5,lo:new T.Color(.88,.9,1.2),hi:new T.Color(1.08,1,.93),expo:1.04}},
 inn:{sky:'dusk',yaw:.35,sun:'#ffd2a0',si:.5,sd:[3,9,7],hs:'#e8d2e0',hg:'#5a4a7a',hi:1.45,fog:'#8a4a5a',fn:14,ff:90,tint:'#fff6e8',lt:[-1,'rgba(255,214,140,.30)','rgba(90,30,80,.36)'],pk:1,inn:1,dry:.36,pud:.95,
  p:{bloom:.30,ao:.95,sat:1.1,vig:.5,lo:new T.Color(1,.9,1.05),hi:new T.Color(1.06,1.01,.93),expo:1.0}},
 eerie:{sky:'dusk',yaw:.35,sun:'#8a7aff',si:.35,sd:[3,9,7],hs:'#6a62d0',hg:'#4a2a6a',hi:.95,fog:'#3a1a3a',fn:8,ff:60,tint:'#d8c8ea',lt:[-1,'rgba(255,160,80,.42)','rgba(40,10,90,.55)'],pk:.8,inn:.28,dry:.36,pud:.95,
  p:{bloom:.46,ao:1,sat:1.15,vig:.72,lo:new T.Color(.9,.82,1.2),hi:new T.Color(1.1,1,.88),expo:1.0}},
 gold:{sky:'gold',yaw:2.4,sun:'#ffd08a',si:5.6,sd:[-7,9,8],hs:'#bcd0ff',hg:'#d08a5a',hi:2.7,fog:'#f6d2a2',fn:30,ff:170,tint:'#fffaf0',lt:[-1,'rgba(255,226,150,.30)','rgba(110,50,110,.32)'],pk:.16,inn:.8,dry:.10,pud:.55,
  p:{bloom:.2,ao:.85,sat:1.12,vig:.38,lo:new T.Color(.98,.92,1.1),hi:new T.Color(1.05,1.01,.94),expo:1.0}}};
let restore=[],Lk,over=[],F={},np=0;
function look(n,c=V(0,0,0),ext=12){Lk=LOOK[n];w.sky.material.map=w.skies[Lk.sky];w.sun.color.set(Lk.sun);w.sun.intensity=Lk.si;w.sun.target.position.copy(c);w.sun.position.set(c.x+Lk.sd[0]*3,c.y+Lk.sd[1]*3,c.z+Lk.sd[2]*3);const s=w.sun.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=1;s.far=110;s.updateProjectionMatrix();w.hemi.color.set(Lk.hs);w.hemi.groundColor.set(Lk.hg);w.hemi.intensity=Lk.hi;scene.fog.color.set(Lk.fog);scene.fog.near=Lk.fn;scene.fog.far=Lk.ff;
 const p=Lk.pk,q=Lk.inn;w.litM.color.setScalar(.75+p*1.0);w.city.material.emissiveIntensity=p*1.6;w.signsM.forEach(([m,k])=>m.material.color.setScalar(lerp(.95,k,p)));w.sign.material.color.setScalar(lerp(1,1.6,p));w.cross.forEach(m=>m.material.color.setScalar(lerp(1.1,1.9,p)));w.crossGlow.material.opacity=p;w.pools.forEach(m=>m.visible=p>.5);w.minGlow.forEach(m=>m.visible=p>.5);w.lampL.forEach(l=>l.intensity=30*(p>.5?1:0));w.crossL.intensity=18*p;w.spillL.intensity=34*p;w.spill.material.opacity=p;w.haze.material.opacity=p*(n==='dusk'?1:.25);w.stL.forEach(m=>m.material.color.set('#ffd88a').multiplyScalar(p>.5?4.5:1));w.bulbStr.material.color.setScalar(p>.5?1:.32);w.flick.forEach((m,i)=>m.material.opacity=(i<3?q:p>.5?1:0));w.inL[0].intensity=22*q;w.inL[1].intensity=20*q;w.lamps.forEach(m=>m.material.color.set('#ffdf9a').multiplyScalar(.6+3.6*q));
 for(const m of w.floors){m.material.userData.u.dry.value=m===w.inFloor?.42:Lk.dry;m.material.userData.u.puddle.value=m===w.inFloor?.42:Lk.pud;}F={...Lk.p};}
const jit=(t,a)=>[Math.sin(t*2.1)*a+Math.sin(t*5.3)*a*.35,Math.cos(t*1.7)*a+Math.sin(t*4.1)*a*.4];
function setCam(p,l,f=50,roll=0,t=0,h=.012,shake=0){const j=jit(t,h);cam.fov=f;cam.position.set(p.x+j[0]+Math.sin(t*97)*shake,p.y+j[1]+Math.cos(t*83)*shake,p.z);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(l.x+j[0]*.6,l.y+j[1]*.6,l.z);cam.updateProjectionMatrix();cam.updateMatrixWorld();w.sky.position.set(cam.position.x,0,cam.position.z);w.sky.rotation.y=Lk.yaw+t*.004;}
// camera keys: [t,[pos],[look],fov,ease]
function key(ks,t){let i=0;while(i<ks.length-2&&t>=ks[i+1][0])i++;const a=ks[i],b=ks[i+1];const k=(b[4]||(x=>x*x*(3-2*x)))(clamp((t-a[0])/(b[0]-a[0])));return[V(...a[1]).lerp(V(...b[1]),k),V(...a[2]).lerp(V(...b[2]),k),lerp(a[3],b[3],k)];}
const kc=(ks,t,...r)=>{const[p,l,f]=key(ks,t);setCam(p,l,f,...r);};
// one long camera flight through several points without stopping at any of them
function fly(ks,t,...r){const n=ks.length,at=i=>[...ks[i][1],...ks[i][2],ks[i][3]];t=clamp(t,ks[0][0],ks[n-1][0]);let i=0;while(i<n-2&&t>=ks[i+1][0])i++;const h=ks[i+1][0]-ks[i][0],u=(t-ks[i][0])/h,A=at(i),B=at(i+1),sl=j=>{if(j===0||j===n-1)return A.map(()=>0);const a=at(j-1),b=at(j),c=at(j+1),h0=ks[j][0]-ks[j-1][0],h1=ks[j+1][0]-ks[j][0];return b.map((_,q)=>{const d0=(b[q]-a[q])/h0,d1=(c[q]-b[q])/h1;return d0*d1<=0?0:2*d0*d1/(d0+d1);});},m=sl(i),k=sl(i+1),u2=u*u,u3=u2*u,o=A.map((a,q)=>a*(2*u3-3*u2+1)+h*m[q]*(u3-2*u2+u)+B[q]*(3*u2-2*u3)+h*k[q]*(u3-u2));setCam(V(o[0],o[1],o[2]),V(o[3],o[4],o[5]),o[6],...r);}
const proj=v=>{const q=v.clone().project(cam);return[(q.x*.5+.5)*W,(-q.y*.5+.5)*HH];};
const who=(i,p,base,o={},d={})=>M[i].draw(p,c=>man(c,{...base,...o}),d);
const POP=(t,a,d=.18)=>t<a?0:Math.max(.01,back(lin(a,a+d,t)));
const big=(c,s,x,y,z,p,col='#ffd23f',r=0)=>{if(p<=0)return;c.save();c.translate(x,y);c.rotate(r);c.scale(p,p);c.font=`900 ${z}px Cairo`;c.direction=/[ا-ي]/.test(s)?'rtl':'ltr';c.textAlign='center';c.lineJoin='round';c.lineWidth=z*.2;c.strokeStyle=INK;c.strokeText(s,0,z*.33);c.fillStyle=col;c.fillText(s,0,z*.33);c.restore();};
// ---- soft particles
const part=(p,s,col,a,k=1,gl=0,rot=0)=>{if(np>=w.parts.length||a<=.004)return;const m=w.parts[np++];m.visible=true;m.position.copy(p);m.scale.set(s,s,1);m.material.map=gl?w.glow:w.puff;m.material.blending=gl?T.AdditiveBlending:T.NormalBlending;m.material.color.set(col).multiplyScalar(k);m.material.opacity=a;m.material.rotation=rot;};
const smoke=(x,y,z,t,n,col,o={})=>{for(let i=0;i<n;i++){const q=(t*(o.v||.16)+i/n)%1;part(V(x+Math.sin(q*5+i)*.35*q*(o.w||3)+q*(o.dx||1.6),y+q*(o.h||7),z),(.5+q*3.4)*(o.s||1),col,Math.min(1,q*6)*(1-q)*(o.a||.55),1,0,i+q);}};
const burst=(p,t,a,n,col,o={})=>{if(t<a||t>a+(o.d||.6))return;const q=(t-a)/(o.d||.6),r=rnd(o.seed||7);for(let i=0;i<n;i++){const an=r()*TAU,sp=(.5+r()*.7)*(o.r||1.4),e=eo(q);part(V(p.x+Math.cos(an)*sp*e,p.y+(o.flat?r()*.35*e+.08:Math.sin(an)*sp*e)+(o.g?-o.g*q*q:0),p.z+(o.flat?Math.sin(an)*sp*.6*e:.1)),(o.s||.6)*(.5+r()*.6)*(o.gl?1-q*.6:1+q*1.6),col,(1-q)*(o.a||.7),o.k||1,o.gl||0,i);}};
// ---- the scale
const PLATE=V(0,.31,-2.56),DIAL=V(0,3.32,-2.95);
let nv=0;function scaleSet(t,o={}){const v=o.v??(50+Math.sin(t*3)*4);w.needle.rotation.z=-(v*3-150)*Math.PI/180;w.setNum(o.num||'؟');w.plate.position.y=Math.max(-.055,o.dip||0);const m=o.chase??1;w.bulbs.forEach((b,i)=>{const on=o.all?1:((i+Math.floor(t*9))%4<2?1:.12);b.material.color.set(o.red?'#ff5a3a':'#ffd070').multiplyScalar(on*3.2*m);});const e=o.rays||0;w.raysG.visible=e>.01;w.raysG.rotation.z=t*.35;w.raysG.children.forEach((r,i)=>{r.material.opacity=e*(.22+.16*Math.sin(t*4+i*2.1));});w.dGlow.material.opacity=.35+e*.8;w.dGlow2.material.opacity=o.hot||0;w.dL.intensity=2+e*6;w.dial.rotation.z=o.tilt||0;w.dial.scale.setScalar(o.sc||1);w.scale.rotation.y=o.ry||0;}
const walkers=[[KS[0],-2.7,30,-1,1.5],[DAD,2.65,14,1,1.35],[UMM,-2.85,13,1,1.1],[KS[3],2.75,24,-1,1.7],[MAN2,1.7,9.6,1,.9],[KS[6],-1.4,22,-1,1.4],[FAISAL,2.2,34,-1,1.6]];
function crowd(t,o={}){const tc=two(t);walkers.forEach(([b,x,z,d,v],i)=>{if(o.skip&&o.skip.includes(i))return;const z1=z+d*v*(t+(o.t0||0)),y=-Math.abs(Math.sin(tc*8+i))*8;EX[i].draw(V(x,.02,z1),c=>man(c,{...b,f:d*-.5+(i%2?.3:-.3),look:[i%2?.4:-.4,0],walk:tc*8+i,y,sway:Math.sin(tc*8+i),eyes:'open',mouth:i%3?'smile':'flat',armL:[-88-Math.sin(tc*8+i)*22,-268],armR:[88-Math.sin(tc*8+i)*22,-268]}),{});});}
function town(t){w.palms.forEach((c,i)=>{c.rotation.z=Math.sin(t*1.3+i)*.035;c.rotation.x=Math.cos(t*1.7+i*2)*.03;});w.cloth.forEach((m,i)=>{m.rotation.x=Math.sin(t*2.6+i)*.22;m.rotation.z=Math.sin(t*1.9+i*1.7)*.05;});const f=.94+.06*Math.sin(t*23)*Math.sin(t*7.7);w.crossGlow.material.opacity*=f;for(const m of w.floors)m.material.userData.u.wt.value=t;w.motes.position.y=Math.sin(t*.6)*.18;w.motes.position.x=Math.sin(t*.4)*.2;
 smoke(-8.6,10.8,12.5,t+3,9,Lk.pk>.5?'#e8a8b8':'#fff6ea',{h:8,dx:2.6});smoke(9.4,11.8,24,t+7,7,Lk.pk>.5?'#c890c8':'#fff0e0',{h:7,dx:2});}
const saydAt=(i,t,o={})=>{const tc=two(t);who(i,V(1.1,.02,-6.5),SAYD,{f:-.25,look:[-.6,.1],eyes:blink(tc,.4)?'closed':'half',mouth:'flat',y:Math.sin(tc*2.2)*3,armL:[-80,-300],armR:[80,-300],...o});};
Object.assign(LOOK,{
 night:{sky:'night',yaw:1.2,sun:'#8fa8ff',si:1.5,sd:[-6,9,5],hs:'#6a7ce0',hg:'#3a2a6a',hi:1.55,fog:'#2c3470',fn:20,ff:120,tint:'#c6ccf4',lt:[-1,'rgba(150,180,255,.30)','rgba(20,14,80,.52)'],pk:1,inn:1,dry:.34,pud:.95,
  p:{bloom:.42,ao:.95,sat:1.14,vig:.6,lo:new T.Color(.82,.92,1.28),hi:new T.Color(1.06,1,.94),expo:1.05}},
 morn:{sky:'dawn',yaw:2.2,sun:'#ffd9a0',si:5.2,sd:[6,6,9],hs:'#b8c4ff',hg:'#d08a7a',hi:2.4,fog:'#f8c8a0',fn:26,ff:160,tint:'#fff6ec',lt:[1,'rgba(255,226,160,.34)','rgba(110,60,130,.34)'],pk:.2,inn:.8,dry:.14,pud:.6,
  p:{bloom:.26,ao:.85,sat:1.12,vig:.4,lo:new T.Color(.98,.92,1.12),hi:new T.Color(1.06,1.01,.93),expo:1.02}},
 morin:{sky:'dawn',yaw:2.2,sun:'#ffdca0',si:5.4,sd:[1.6,3.1,9],hs:'#ffe8d0',hg:'#8a6a7a',hi:1.7,fog:'#f0c0a0',fn:18,ff:120,tint:'#fff8ee',lt:[1,'rgba(255,230,170,.32)','rgba(100,50,100,.30)'],pk:.25,inn:.75,dry:.36,pud:.9,
  p:{bloom:.32,ao:.9,sat:1.1,vig:.42,lo:new T.Color(1,.93,1.06),hi:new T.Color(1.06,1.02,.94),expo:1.0}},
 home:{sky:'dusk',yaw:.3,sun:'#ffd0a0',si:.9,sd:[4,9,8],hs:'#f0e2ee',hg:'#7a5a7a',hi:1.5,fog:'#8a4a5a',fn:20,ff:90,tint:'#fff4e6',lt:[1,'rgba(255,214,140,.30)','rgba(90,30,80,.34)'],pk:0,inn:0,dry:.3,pud:.3,
  p:{bloom:.28,ao:.95,sat:1.1,vig:.5,lo:new T.Color(1,.92,1.06),hi:new T.Color(1.06,1.01,.93),expo:1.0}},
 bed:{sky:'night',yaw:.3,sun:'#8fa8ff',si:.7,sd:[5,9,4],hs:'#7a84e0',hg:'#4a3a7a',hi:1.15,fog:'#2a2a5a',fn:20,ff:90,tint:'#c8ccf6',lt:[1,'rgba(150,185,255,.40)','rgba(24,14,80,.50)'],pk:0,inn:0,dry:.3,pud:.3,
  p:{bloom:.34,ao:1,sat:1.12,vig:.62,lo:new T.Color(.85,.92,1.25),hi:new T.Color(1.04,1,.96),expo:1.05}}});
const HI=new Bill(2.3);
Object.assign(LOOK,{homem:{...LOOK.home,sky:'dawn',sun:'#ffe0b0',si:1.5,hs:'#fff0e4',hi:1.85,lt:[1,'rgba(255,236,180,.34)','rgba(110,60,110,.28)']},sunset:{...LOOK.dusk,sky:'dusk',sun:'#ff9a50',si:3.6,sd:[7,3.2,-7],hs:'#a890e8',hg:'#c06a6a',hi:2.0,lt:[1,'rgba(255,190,110,.46)','rgba(60,30,130,.50)'],pk:1}});
const indoors=()=>{w.street.visible=false;w.home.visible=true;};
const hiD=(p,f,o)=>HI.draw(p,f,o);
const hammer=(h,r=0,k=1)=>c=>{c.save();c.translate(h[0],h[1]);c.rotate(r);c.scale(k,k);c.lineCap='round';for(const[wd,col]of[[32,INK],[17,'#c98a4e']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(0,40);c.lineTo(0,-210);c.stroke();}stroke2(c,()=>{c.beginPath();c.roundRect(-86,-276,150,84,14);},'#8a93b0',12);stroke2(c,()=>{c.beginPath();c.moveTo(62,-270);c.lineTo(112,-250);c.lineTo(112,-218);c.lineTo(62,-198);c.closePath();},'#a8b2cc',11);c.fillStyle='rgba(255,255,255,.55)';c.fillRect(-72,-264,120,14);c.beginPath();c.arc(0,0,16,0,TAU);c.fillStyle=INK;c.fill();c.restore();};
// ================= «صحن زيادة»
buildKamera(scene,w);buildBab(scene,w);buildQatawa(scene,w);buildDallah(scene,w);buildSaah(scene,w);buildMakan(scene,w);buildJihaz(scene,w);buildWaraqa(scene,w);buildSafirah(scene,w);buildSahn(scene,w);scaleSet(0,{});
const SKY2={day:{sky:'day',yaw:.6,sun:'#fff0c8',si:5.4,sd:[-6,10,8],hs:'#cfe4ff',hg:'#d0a070',hi:2.7,fog:'#cfe4ee',fn:34,ff:190,tint:'#fffdf6',lt:[-1,'rgba(255,240,190,.28)','rgba(80,50,120,.28)'],pk:.1,inn:.7,dry:.08,pud:.42,
  p:{bloom:.17,ao:.85,sat:1.14,vig:.36,lo:new T.Color(.97,.95,1.1),hi:new T.Color(1.04,1.01,.95),expo:.98}}};
Object.assign(LOOK,SKY2,{
 shop:{...LOOK.home,sun:'#ffd29a',si:1.5,sd:[6,8,7],hs:'#f0d8c8',hg:'#6a4a5a',hi:1.05,tint:'#fff0dc',lt:[1,'rgba(255,214,130,.40)','rgba(60,20,70,.44)'],p:{bloom:.36,ao:1,sat:1.12,vig:.6,lo:new T.Color(.98,.88,1.1),hi:new T.Color(1.08,1.01,.9),expo:1.0}},
 shopE:{...LOOK.home,sun:'#a08aff',si:.55,sd:[6,8,7],hs:'#7a6ac8',hg:'#3a2450',hi:.72,tint:'#e4cfe4',lt:[-1,'rgba(255,150,80,.50)','rgba(30,8,80,.58)'],p:{bloom:.46,ao:1,sat:1.16,vig:.76,lo:new T.Color(.9,.82,1.22),hi:new T.Color(1.1,1,.88),expo:.98}},
 dineN:{...LOOK.home,sun:'#ffd0a0',si:1.0,sd:[2,9,7],hs:'#f0dcd8',hg:'#7a5a6a',hi:1.15,tint:'#fff2e0',dn:1},
 dineE:{...LOOK.home,sun:'#a0a0ff',si:.5,sd:[2,9,7],hs:'#7a78d0',hg:'#3a2a5a',hi:.95,tint:'#dccce8',lt:[-1,'rgba(255,180,110,.34)','rgba(30,14,90,.54)'],dn:.4,p:{bloom:.36,ao:1,sat:1.1,vig:.72,lo:new T.Color(.88,.86,1.22),hi:new T.Color(1.08,1,.92),expo:1.0}},
 dineM:{...LOOK.home,sun:'#ffeec8',si:3.2,sd:[5,8,8],hs:'#fff0e4',hg:'#b08a7a',hi:1.9,tint:'#fffaf0',lt:[1,'rgba(255,238,180,.34)','rgba(110,60,110,.26)'],dn:.12,day:1,p:{bloom:.24,ao:.9,sat:1.12,vig:.42,lo:new T.Color(1,.94,1.06),hi:new T.Color(1.05,1.02,.94),expo:1.0}},
 fasl:{...LOOK.home,sun:'#fff0c8',si:3.0,sd:[-6,8,7],hs:'#f4f0ff',hg:'#b09a8a',hi:1.8,tint:'#fffcf4',lt:[-1,'rgba(255,240,190,.32)','rgba(90,60,120,.26)'],p:{bloom:.2,ao:.9,sat:1.12,vig:.4,lo:new T.Color(1,.95,1.06),hi:new T.Color(1.04,1.02,.95),expo:.98}},
 dineX:{...LOOK.home,sun:'#c8d4ff',si:1.0,sd:[5,8,8],hs:'#c8ccf4',hg:'#6a5a7a',hi:1.15,tint:'#e6e2f4',lt:[1,'rgba(220,230,255,.32)','rgba(50,30,100,.44)'],dn:.06,day:1,p:{bloom:.28,ao:1,sat:1.0,vig:.7,lo:new T.Color(.92,.92,1.18),hi:new T.Color(1.02,1.01,1.0),expo:.98}},
 alley:{...LOOK.night,si:1.1,hi:1.35,fog:'#1a2050',fn:14,ff:85,tint:'#aab4ec',p:{...LOOK.night.p,vig:.78,expo:1.0,bloom:.5}},
 bedM:{...LOOK.home,sky:'dawn',sun:'#ffe6b8',si:2.8,sd:[4,8,7],hs:'#eaf2ff',hg:'#a08a9a',hi:2.0,tint:'#fffaf2',lt:[1,'rgba(255,236,180,.34)','rgba(90,60,130,.26)'],p:{bloom:.24,ao:.9,sat:1.12,vig:.42,lo:new T.Color(1,.95,1.08),hi:new T.Color(1.05,1.02,.95),expo:1.0}},
 storm:{...LOOK.dusk,sky:'gold',sun:'#ffb070',si:3.2,sd:[-7,6,7],hs:'#a89ad8',hg:'#b87a6a',hi:1.9,fog:'#d8a088',tint:'#fbeae0',pk:.4,p:{bloom:.26,ao:.95,sat:1.1,vig:.55,lo:new T.Color(.94,.9,1.16),hi:new T.Color(1.07,1,.92),expo:1.0}}});
const inside=n=>{w.street.visible=false;w.home.visible=false;for(const k in w.sets)w.sets[k].visible=k===n;};
const shopS=(t,l='shop')=>{look(l,V(0,0,-1),7);inside('shop');w.vase.visible=false;w.shard.visible=false;w.sets.shop.children.forEach(m=>{if(m.isPointLight)m.intensity=(m.userData.i??=m.intensity)*(l==='shopE'?.42:1)*(1+.05*Math.sin(t*17+m.id)*Math.sin(t*5));});for(let i=0;i<12;i++)part(V(-2+((i*1.37+t*.09)%1)*4+Math.sin(t*.7+i)*.2,1.2+((i*.61+t*.05)%1)*2.6,-1+Math.sin(i*3)*1.2),.05,'#ffdc9a',.55,2,1);};
const clockAt=h=>{w.hand[0].rotation.z=-h/12*TAU;w.hand[1].rotation.z=-(h%1)*TAU;};
const dineS=(t,l='dineN',o={})=>{look(l,V(0,0,-1),7);inside('dine');const k=Lk.dn;w.sets.dine.children.forEach(m=>{if(m.isPointLight){m.userData.i??=m.intensity;m.intensity=m.color.b>.95?(l==='dineE'?16:0):m.userData.i*k*(1+.015*Math.sin(t*19));}});w.dBulb.material.color.set('#ffdf9a').multiplyScalar(.7+3.4*k);w.dGl.material.opacity=.15+.4*k;w.dBm.material.opacity=.16*k+.02;w.dPane.material.map=w.dOut.material.map=Lk.day?PDAY:PNIGHT;w.food.din.visible=!o.bf&&!o.none;w.food.bf.visible=!!o.bf;w.food.med.visible=!!o.med;w.medG.material.opacity=o.med?.35+.25*Math.sin(t*5):0;w.dDoor.rotation.y=o.door||0;w.hang.visible=!o.worn;w.chair.dad.visible=!o.nod;w.chair.mom.visible=!o.nom;clockAt(o.h??20);};
const PNIGHT=w.dPane.material.map,PDAY=w.dayPane;
const faslS=t=>{look('fasl',V(0,0,-1),8);inside('fasl');};
const baitS=t=>{look('day',V(0,0,0),10);inside('bait');};
const homeS=(t,l)=>{look(l,V(0,0,-1),8);inside('');w.home.visible=true;};
const streetS=(t,l,c,e=14)=>{look(l,c,e);inside('');w.street.visible=true;town(t);w.roofX.visible=true;};
// ---- the camera in a hand: front or back view, drawn like the big one
const camD=(x,y,s=1,r=0,o={})=>c=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);const R=(a,b,w2,h,q,f,l=8)=>stroke2(c,()=>{c.beginPath();c.roundRect(a,b,w2,h,q);},f,l);
 if(o.ph)R(-46,-96-o.ph*52,92,60+o.ph*52,3,'#fffaf0',7);
 R(-62,-70,124,74,12,'#e9d5a8',9);R(-74,-6,148,58,9,'#7c4226',9);
 if(o.back){R(30,-60,24,18,4,'#243056',6);R(-40,-50,56,34,6,'#5a3018',6);c.fillStyle='#dd9230';c.fillRect(-70,8,140,7);}
 else{sadu(c,-68,24,136,20);c.lineWidth=5;c.strokeStyle=INK;c.strokeRect(-68,24,136,20);R(-54,-62,34,22,4,o.fl?'#ffffff':'#dfe8f4',6);R(24,-60,24,17,4,'#243056',6);stroke2(c,()=>{c.beginPath();c.arc(0,-16,36,0,TAU);},'#dd9230',8);stroke2(c,()=>{c.beginPath();c.arc(0,-16,24,0,TAU);},'#140e2c',6);c.fillStyle='rgba(255,255,255,.85)';c.beginPath();c.ellipse(-8,-25,7,4,-.7,0,TAU);c.fill();c.beginPath();c.arc(54,12,8,0,TAU);c.fillStyle='#d3222c';c.fill();c.lineWidth=4;c.stroke();}
 if(o.fl){const g=c.createRadialGradient(-37,-51,4,-37,-51,300);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,250,225,.6)');g.addColorStop(1,'rgba(255,250,225,0)');c.globalAlpha=o.fl;c.fillStyle=g;c.fillRect(-340,-350,640,640);}
 c.restore();c.beginPath();for(const s2 of[-1,1]){c.moveTo(x+s2*62*s+15,y+26*s);c.arc(x+s2*62*s,y+26*s,15.5,0,TAU);}c.fillStyle=INK;c.fill();};
const aim=(s=1,o={})=>({armL:[-62*s,-566+(o.y||0)+26*s],armR:[62*s,-566+(o.y||0)+26*s],bL:1,bR:-1,front:camD(0,-566+(o.y||0),s,0,o)});
// ---- the cat
function cat(c,o={}){const k=o.s||1;c.save();c.scale(k*(o.fl||1),k);c.lineJoin=c.lineCap='round';const f1='#f0983a',f2='#b8601a',S=(p,f,w2=9)=>stroke2(c,()=>{c.beginPath();p();},f,w2),head=(x,y,r=0)=>{c.save();c.translate(x,y);c.rotate(r);for(const s of[-1,1])S(()=>{c.moveTo(s*14,-40);c.lineTo(s*46,-76);c.lineTo(s*52,-20);c.closePath();},f1);S(()=>c.ellipse(0,0,58,48,0,0,TAU),f1);c.strokeStyle=f2;c.lineWidth=8;for(const x2 of[-15,0,15]){c.beginPath();c.moveTo(x2,-44);c.lineTo(x2,-26);c.stroke();}c.fillStyle='#fff3dc';c.beginPath();c.ellipse(0,20,28,19,0,0,TAU);c.fill();for(const s of[-1,1]){c.beginPath();c.arc(s*23,-6,o.wide?13:10,0,TAU);c.fillStyle='#fffbe0';c.fill();c.lineWidth=5;c.strokeStyle=INK;c.stroke();c.beginPath();c.ellipse(s*23+(o.lx||0)*5,-6,3.5,o.wide?9:7,0,0,TAU);c.fillStyle=INK;c.fill();c.lineWidth=3.5;for(const e of[-5,5]){c.beginPath();c.moveTo(s*30,16+e);c.lineTo(s*72,12+e*2.2);c.stroke();}}c.fillStyle='#e0607a';c.beginPath();c.moveTo(-7,8);c.lineTo(7,8);c.lineTo(0,16);c.fill();c.lineWidth=5;c.beginPath();c.moveTo(-12,24);c.quadraticCurveTo(-5,30,0,20);c.quadraticCurveTo(5,30,12,24);c.stroke();c.restore();};
 if(o.run!=null){const a=Math.sin(o.run),b=Math.cos(o.run);for(const[wd,col]of[[32,INK],[17,f1]]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(-100,-104);c.bezierCurveTo(-160,-130,-170,-190,-140-a*14,-226);c.stroke();}for(const[x,q]of[[-74,a],[-52,-b],[62,-a],[84,b]])for(const[wd,col]of[[27,INK],[13,f1]]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(x,-74);c.quadraticCurveTo(x+q*34,-46,x+q*62,-8-Math.max(0,-q)*24);c.stroke();}S(()=>c.ellipse(0,-96,112,46,-.06*a,0,TAU),f1);c.strokeStyle=f2;c.lineWidth=11;for(const x of[-54,-20,16]){c.beginPath();c.moveTo(x,-138);c.lineTo(x+6,-104);c.stroke();}head(112,-138,.08*a);}
 else{for(const[wd,col]of[[32,INK],[17,f1]]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(44,-22);c.bezierCurveTo(120,-10,126,-70,96+Math.sin(o.t||0)*12,-112);c.stroke();}S(()=>{c.moveTo(-46,0);c.bezierCurveTo(-70,-60,-44,-120,0,-122);c.bezierCurveTo(44,-120,70,-60,46,0);c.closePath();},f1);c.fillStyle='#fff3dc';c.beginPath();c.ellipse(0,-50,24,40,0,0,TAU);c.fill();for(const s of[-1,1])S(()=>c.ellipse(s*22,-8,20,12,0,0,TAU),f1,8);head(0,-156,o.r||0);}c.restore();}
const catAt=(i,p,o,d={})=>M[i].draw(p,c=>cat(c,o),{sh:.0,...d});
const flashK=(t,a,d=.34)=>t<a?0:t<a+.05?1:Math.max(0,1-(t-a-.05)/d);
const white=(t,a,k=.92,d=.4)=>{const f=flashK(t,a,d)*k;if(f>0)over.push(c=>{c.fillStyle=`rgba(255,252,240,${f})`;c.fillRect(0,0,W,HH);});};
// ---- people
const ROADC=k=>w.cars.forEach((c,i)=>c.visible=k.includes(i));
const bro=(i,p,o={},d)=>who(i,p,AKHO,o,d),ry2=(i,p,o={},d)=>who(i,p,RIMA,o,d),sal=(i,p,o={},d)=>who(i,p,SALEH,o,d);
const walkA=(st,k=22)=>({walk:st,y:-Math.abs(Math.sin(st))*9,armL:[-88-Math.sin(st)*k,-280],armR:[88-Math.sin(st)*k,-280],bL:.6,bR:-.6,sway:Math.sin(st)});
const runA=(st,k=1)=>({walk:st,y:-Math.abs(Math.sin(st))*26*k,armL:[-105-Math.sin(st)*46,-370-Math.sin(st)*46],armR:[105-Math.sin(st)*46,-370+Math.sin(st)*46],bL:-1,bR:1,sway:Math.sin(st)*1.4,lean:.05*Math.sin(st)});
const SEAT={dad:V(-1.58,.02,-.62),mom:V(-.60,.02,-1.60),bro:V(1.58,.02,-.62),rim:V(.60,.02,-1.60)};
// the family at the table; miss: whose chair is empty
function table(t,o={}){const tc=two(t),sit={sit:'box',armL:[-74,-330],armR:[74,-330],bL:.9,bR:-.9},m=o.miss;
 if(m!=='dad')who(0,SEAT.dad,ABOY,{...sit,f:.25,look:[.4,0],eyes:'happy',mouth:'smile',y:Math.sin(tc*2)*2,...o.dad});if(m!=='mom')who(1,SEAT.mom,MOM,{...sit,f:.05,eyes:'soft',mouth:'smile',brow:-.4,y:Math.sin(tc*2+1)*2,...o.mom});if(m!=='bro')bro(2,SEAT.bro.clone().add(V(0,.17,0)),{...sit,s:.76,f:-.25,look:[-.4,0],eyes:'happy',mouth:'laugh',y:Math.sin(tc*3+2)*3,...o.bro});if(m!=='rim'&&o.rim!==0)ry2(3,SEAT.rim.clone().add(V(0,.10,0)),{...sit,f:-.05,eyes:'soft',mouth:'smile',y:Math.sin(tc*2+3)*2,...o.rim});}
const poolsBack=()=>{w.pools.forEach(m=>m.material.opacity=1);w.lampS.forEach(L=>{L.g.material.opacity=1;L.g.visible=true;});};
let ns=0;
const speed=(t,n=22,col='rgba(255,250,235,.55)',ang=0)=>over.push(c=>{const r=rnd(Math.floor(t*30));c.save();c.translate(540,860);c.rotate(ang);c.lineCap='round';for(let i=0;i<n;i++){const a=r()*TAU,d=620+r()*420,l=140+r()*260;c.lineWidth=4+r()*9;c.strokeStyle=col;c.beginPath();c.moveTo(Math.cos(a)*d,Math.sin(a)*d*1.35);c.lineTo(Math.cos(a)*(d+l),Math.sin(a)*(d+l)*1.35);c.stroke();}c.restore();});
const LN={lo:new T.Color(.82,.9,1.28),hi:new T.Color(1.08,1,.92)};
Object.assign(LOOK,{
 roomN:{...LOOK.bed,si:.45,hi:.92,hs:'#6a74d8',tint:'#b8bef2',p:{bloom:.36,ao:1,sat:1.12,vig:.74,...LN,expo:1.02}},
 roomL:{...LOOK.home,hs:'#e8d0e0',hg:'#6a4a6a',hi:1.1,si:.7,p:{...LOOK.home.p,vig:.6}},
 roomD:{...LOOK.bedM},
});
const noSh=(m,f)=>{f();m.m.castShadow=false;restore.push(()=>m.m.castShadow=true);};
function bedR(n,t,l,o={}){look(l,V(0,0,-1),7);inside(n);const B=w[n==='rima'?'rima':n],d=o.day||0;B.P.material.map=d?w.pD:w.pN;B.P.material.color.setScalar(d?1.1:1);B.curt(o.curt??.3);B.beam.material.color.set(d?'#ffe2a0':'#8ab0ff').multiplyScalar(d?.55:.30);B.beam.visible=(o.curt??.3)<.7;B.L[0].intensity=o.lamp??2;B.L[1].color.set(d?'#ffe6b0':'#8ab0ff');B.L[1].intensity=(o.moon??16)*((o.curt??.3)<.7?1:.35);}
const blanket=(col,trim,y=-300,o={})=>c=>{c.save();c.lineJoin='round';stroke2(c,()=>{c.beginPath();c.moveTo(-250,-150);c.bezierCurveTo(-250,y+40,-150,y-6,-60,y);c.quadraticCurveTo(0,y-14,60,y);c.bezierCurveTo(150,y-6,250,y+40,250,-150);c.closePath();},col,11);c.save();c.clip();c.strokeStyle=trim;c.lineWidth=20;c.beginPath();c.moveTo(-250,y+70);c.bezierCurveTo(-150,y+20,150,y+20,250,y+70);c.stroke();c.fillStyle=trim;for(let i=0;i<5;i++){c.beginPath();c.arc(-150+i*75,y+110+(i%2)*26,10,0,TAU);c.fill();}c.restore();if(o.hands)for(const s of[-1,1]){c.beginPath();c.arc(s*52,y+4,17,0,TAU);c.fillStyle=INK;c.fill();}c.restore();};
// ================= the looks of this film: sunny
Object.assign(LOOK,{
 suq:{...LOOK.day,sun:'#fff0c4',si:5.0,sd:[-5,12,7],hs:'#fff0e4',hg:'#d8a070',hi:2.5,fog:'#ffe6c4',fn:26,ff:90,tint:'#fffaf0',p:{...LOOK.day.p,sat:1.16,vig:.40}},
 suqT:{...LOOK.day,sun:'#ffe0b0',si:4.2,sd:[-5,12,7],hs:'#e8e0f0',hg:'#b88a78',hi:1.9,fog:'#e8ccb8',fn:20,ff:75,tint:'#f6eee8',p:{...LOOK.day.p,sat:1.02,vig:.62}},
 zuq:{...LOOK.day,sun:'#fff0c0',si:5.4,sd:[-3.2,11,6],hs:'#dfeaff',hg:'#dba878',hi:2.6,fog:'#ffe8cc',fn:34,ff:140,tint:'#fffdf4'},
 zuqD:{...LOOK.day,sun:'#c8b8ff',si:1.5,sd:[-3.2,11,6],hs:'#b0a8e8',hg:'#7a5a8a',hi:1.55,fog:'#8a78b0',fn:12,ff:60,tint:'#e6def4',lt:[-1,'rgba(220,200,255,.34)','rgba(50,20,90,.40)'],p:{bloom:.26,ao:1,sat:1.04,vig:.66,lo:new T.Color(.9,.88,1.18),hi:new T.Color(1.05,1,.96),expo:.98}},
 sath:{...LOOK.gold,sun:'#ffdc96',si:5.0,sd:[-6,8,7],hs:'#dfe4ff',hg:'#e0a070',hi:2.5,fog:'#ffe2b8',fn:40,ff:190,tint:'#fffaf0',p:{...LOOK.gold.p,bloom:.26}},
 jabal:{...LOOK.day,sun:'#fff0c8',si:5.2,sd:[-8,9,8],hs:'#dfeaff',hg:'#e8b070',hi:2.4,fog:'#ffe2b8',fn:60,ff:330},
 roomN:{...LOOK.roomN,tint:'#f0e6fa'},
 majN:{...LOOK.home,sun:'#ffc890',si:.5,hs:'#e8c8d0',hg:'#6a4060',hi:1.05,p:{...LOOK.home.p,vig:.62,bloom:.34}}});
// ---- people of this film
const TIFL={hat:'none',hairShape:'boy',hair:'#2a1712',dress:'tee',robe:'#ffd23f',robeD:'#c98f1c',pants:'#4aa8e0',s:.50,skin:'#efbd92',skinD:'#c98a63'},
 UMN={...MOM,hij:'#3d7fc4',robe:'#e0596a',robeD:'#96304a',trim:'#ffe08a'},ABF={hat:'taqiyah',beard:'stache',beardC:'#2a1a16',hair:'#2a1a16',robe:'#bfe0f2',robeD:'#7aa4c4',skin:'#d99b69',skinD:'#a5663f'},
 UMF={...MOM,hij:'#6a2f8a',robe:'#f0a02e',robeD:'#a8621a',trim:'#fff0c8',brow:1},SARA={...KS[0],s:.80,robe:'#58b8e8'},TARHA={...SAAD};
const K7=2.3/700;
// dry sunny ground instead of the wet evening road
for(const k of['day','gold','suq','suqT','zuq'])Object.assign(LOOK[k],{dry:0,pud:0});w.road.material.color.set('#f0d2a2').multiplyScalar(2.5);w.nPr.visible=w.nPr2.visible=false;
// ---- one cat on a big card, and many on shared small ones
const ct=(i,p,C,o={},d={})=>noSh(M[i],()=>M[i].draw(p,c=>kat(c,C,o),{...d}));
const hc=(p,C,o={},d={})=>noSh(HI,()=>hiD(p,c=>kat(c,C,o),d));
const say=(t,a,b=1e9)=>t>=a&&t<b?clamp((env(t)-.03)*2.6):0;
const card=(tex,x,y,z,cw,ch,oy,s,fl=1,tint)=>{if(ns>=w.sp.length)return;const m=w.sp[ns++];m.visible=true;m.material.map=tex;m.material.color.set(tint||Lk.tint);m.scale.set(cw*K7*s*fl,ch*K7*s,1);m.position.set(x,y+(oy-ch/2)*K7*s,z);};
const shd=c=>{c.save();c.scale(1,.16);const r=c.createRadialGradient(0,0,10,0,0,150);r.addColorStop(0,'rgba(12,4,18,.5)');r.addColorStop(1,'rgba(12,4,18,0)');c.fillStyle=r;c.fillRect(-160,-160,320,320);c.restore();};
// k: index of the coat, pose, ph: phase 0..1 of its run
const kc2=(k,pose,ph,x,y,z,s=1,fl=1,o={},id='')=>{const n=pose==='run'||pose==='front'||pose==='back'?8:1,f=Math.floor(((ph%1)+1)%1*n);card(w.tex(`k${k}|${pose}|${f}|${id}`,.72,300,430,600,480,c=>{shd(c);kat(c,KATS[k],{pose,p:f/8*TAU,...o});}),x,y,z,600,480,430,s,fl);};
// people in the background: b = who, f = frame of a two- or four-step move
const PPL=[DAD,UMM,MAN2,KS[0],KS[3],MOM,FAISAL,KS[6],ABOY,KS[9],{...MOM,hij:'#c8503a',robe:'#5a8ad0',robeD:'#2f5a9a'},KS[1]];
const pp=(i,kind,ph,x,y,z,o={})=>{const n=kind==='stand'?1:4,f=Math.floor(((ph%1)+1)%1*n),a=f/n*TAU,B=PPL[i%PPL.length],S=Math.sin(a),q=kind==='walk'?{f:o.fl<0?-.5:.5,look:[.4,0],walk:a,y:-Math.abs(S)*9,armL:[-88-S*22,-280],armR:[88-S*22,-280],bL:.6,bR:-.6,eyes:'open',mouth:'smile'}:kind==='run'?{f:.4,look:[.6,0],eyes:'wide',mouth:'ah',brow:-1,browLift:1,...runA(a)}:kind==='clap'?{eyes:'happy',mouth:'laugh',armL:[f%2?-12:-74,-470],armR:[f%2?12:74,-470],bL:1,bR:-1,y:-(f%2)*14}:kind==='look'?{f:S*.8,look:[S,.1],eyes:'wide',mouth:'wavy',brow:-1,armR:[96,-556],armL:[-110,-400],bR:.8,bL:.6}:{eyes:'open',mouth:'smile',armL:[-80,-280],armR:[80,-280],bL:.6,bR:-.6};
 card(w.tex(`p${i%PPL.length}|${kind}|${f}|${o.fl<0?1:0}`,.5,300,860,600,940,c=>{shd(c);man(c,{...B,...q});}),x,y,z,600,940,860,1,o.fl||1);};
PPL[8]=ABOY;
// ---- words that pop: speech in a bubble, sounds without one
const rr=(c,x,y,W2,H2,r)=>{c.beginPath();c.roundRect(x,y,W2,H2,r);};
const bubble=(s,x,y,t,a,b,o={})=>over.push(c=>{const p=POP(t,a,.18)*(1-ss(b-.1,b,t));if(p<=0.01)return;const z=o.z||84;c.save();c.translate(x,y);c.scale(p,p);c.rotate((o.r||0)+.015*Math.sin(t*5));c.font=`900 ${z}px Cairo`;const L=s.split('|'),W2=Math.max(...L.map(q=>c.measureText(q).width))+z*1.0,H2=z*1.28*L.length+z*.55,tx=o.tx??0,ty=o.ty??1;c.lineJoin='round';const P=()=>{rr(c,-W2/2,-H2/2,W2,H2,z*.62);};c.fillStyle='#fffaf0';c.strokeStyle=INK;c.lineWidth=22;P();c.stroke();c.beginPath();c.moveTo(tx*W2*.32-26,ty*H2*.42);c.lineTo(tx*W2*.32+26,ty*H2*.42);c.lineTo(tx*W2*.32+(o.dx??tx*60),ty*(H2*.5+62));c.closePath();c.stroke();c.fill();P();c.fill();c.fillStyle=o.col||INK;c.textAlign='center';c.direction='rtl';L.forEach((q,i)=>c.fillText(q,0,(i-(L.length-1)/2)*z*1.28+z*.34));c.restore();});
const pop=(s,x,y,z,t,a,b,col,r=0)=>over.push(c=>{const p=POP(t,a,.16)*(1-ss(b-.12,b,t));big(c,s,x,y+Math.sin(t*7)*6,z,p,col,r+.02*Math.sin(t*9));});
const arcs=(p,t,a,o={})=>over.push(c=>{if(t<a||t>(o.b||1e9))return;const[x,y]=proj(p);c.lineCap='round';for(let i=0;i<3;i++){const q=((t-a)*(o.v||1.5)+i/3)%1,r=(o.r||60)+q*(o.R||190);c.globalAlpha=Math.sin(q*Math.PI);for(const[w2,col]of[[24,INK],[12,o.col||'#fff3b0']]){c.lineWidth=w2*(1-q*.4);c.strokeStyle=col;c.beginPath();c.arc(x,y,r,(o.an??-.6),(o.an??-.6)+(o.sp||1.2));c.stroke();}}c.globalAlpha=1;});
const star=(c,x,y,r,col,rot=0)=>{c.save();c.translate(x,y);c.rotate(rot);c.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,k=i%2?r*.46:r;c.lineTo(Math.cos(a)*k,Math.sin(a)*k);}c.closePath();c.lineJoin='round';c.lineWidth=r*.42;c.strokeStyle=INK;c.stroke();c.fillStyle=col;c.fill();c.restore();};
const dizzy=(t,x,y,rx=110)=>c=>{for(let i=0;i<4;i++){const a=t*5+i*TAU/4;star(c,x+Math.cos(a)*rx,y+Math.sin(a)*rx*.28,20,'#ffd23f',a);}};
const rays=(t,k,col='255,226,120',x=540,y=860,behind=0)=>over.push(c=>{if(k<=0)return;c.save();c.translate(x,y);c.rotate(t*.35);const g=c.createRadialGradient(0,0,behind||360,0,0,1300);g.addColorStop(0,`rgba(${col},${k})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;for(let i=0;i<14;i++){const a=i*TAU/14,z=behind||360;c.beginPath();c.moveTo(Math.cos(a)*z,Math.sin(a)*z);c.arc(0,0,1500,a,a+.2);c.lineTo(Math.cos(a+.2)*z,Math.sin(a+.2)*z);c.closePath();c.fill();}c.restore();});
const conf=(t,a,p,n=46,o={})=>{const r=rnd(12);for(let i=0;i<n;i++){const x=r(),y=r(),v=r(),q=t-a;if(q<0)return;part(V(p.x+(x-.5)*(o.w||7)+Math.sin(t*3+i)*.25,p.y+(o.h||6)-((q*(1.1+v)+y*6)%6),p.z+(v-.5)*(o.d||4)),.13+.08*v,['#ff4a6a','#ffd23f','#37c8e0','#5ad06a','#ffffff','#c86bff'][i%6],.95,1,0,t*3+i);}};
const shade=(t,k,col='4,4,24')=>over.push(c=>{c.fillStyle=`rgba(${col},${k})`;c.fillRect(0,0,W,HH);});
const R0=(i,p,o={},d={})=>noSh(M[i],()=>ry2(i,p,o,d)),hr=(p,o={},d={})=>noSh(HI,()=>hiD(p,c=>man(c,{...RIMA,...o}),d));
const nose=(c,x,y,s=1,o={})=>{c.save();c.translate(x,y);c.scale(s*(1+(o.sq||0)),s*(1-(o.sq||0)));c.rotate(o.r||0);stroke2(c,()=>{c.beginPath();c.moveTo(-13,-44);c.bezierCurveTo(-15,-18,-42,-8,-38,14);c.bezierCurveTo(-34,34,-14,28,0,32);c.bezierCurveTo(14,28,34,34,38,14);c.bezierCurveTo(42,-8,15,-18,13,-44);c.closePath();},'#f2b98c',10);c.fillStyle='rgba(255,235,205,.8)';c.beginPath();c.ellipse(-4,-8,7,15,.1,0,TAU);c.fill();c.fillStyle='#7a3a2a';for(const q of[-1,1]){c.beginPath();c.ellipse(q*15,19,7,5+(o.fl||0)*5,0,0,TAU);c.fill();}c.fillStyle='rgba(235,90,80,.35)';c.beginPath();c.ellipse(0,14,26,14,0,0,TAU);c.fill();c.restore();};
const cape=(t,k=1,col='#e2332c')=>c=>{const a=Math.sin(t*13)*16*k,b=Math.cos(t*11)*20*k;stroke2(c,()=>{c.beginPath();c.moveTo(-62,-452);c.bezierCurveTo(-110,-380,-130-a,-300,-150-a-60*k,-190+b);c.quadraticCurveTo(-60,-160+a,0,-186-b*.6);c.quadraticCurveTo(70,-160-a,150-b+60*k,-190-a);c.bezierCurveTo(130+b,-300,110,-380,62,-452);c.closePath();},col,11);c.strokeStyle='rgba(90,0,20,.4)';c.lineWidth=8;for(const x of[-60,0,60]){c.beginPath();c.moveTo(x*.6,-420);c.quadraticCurveTo(x*1.2+a*.5,-300,x*1.6+b*.4,-210);c.stroke();}};
const knot=c=>{stroke2(c,()=>{c.beginPath();c.ellipse(0,-446,20,15,0,0,TAU);},'#e2332c',8);};
const RL=[[0.12, 3.11], [3.41, 6.24], [6.79, 11.25], [11.7, 14.27], [15.07, 17.81], [18.26, 19.59], [20.14, 23.01], [24.21, 26.37], [26.97, 28.2], [29.2, 31.06], [33.26, 35.57], [36.57, 38.32], [38.77, 40.1], [41.2, 44.44], [46.24, 47.78], [49.38, 51.33], [53.03, 56.12], [56.52, 57.74], [58.74, 59.725], [60.225, 61.805], [63.805, 65.865], [66.365, 68.565], [69.315, 70.175], [71.275, 74.685], [75.135, 77.365], [77.715, 80.505], [81.305, 82.425], [83.125, 86.375], [86.825, 88.375], [89.975, 91.815], [92.265, 95.495], [96.595, 98.855], [99.355, 101.955], [102.655, 104.875], [105.675, 107.495], [108.295, 109.795], [112.195, 113.935], [114.635, 115.865], [116.965, 118.785], [120.785, 121.905], [123.005, 124.345], [125.345, 126.235], [126.635, 130.915], [131.715, 132.245], [133.745, 135.485], [136.285, 137.975], [139.875, 141.905], [142.455, 144.395]],RW=[[0.12, 0.24, 1.04, 1.22, 1.62, 2.32, 2.6], [3.41, 3.645, 3.985, 4.305, 5.085, 5.305, 5.785], [6.79, 7.16, 7.95, 8.41, 9.05, 9.69, 10.11, 10.63], [11.7, 11.975, 12.655, 12.955, 13.275, 13.575, 13.875], [15.07, 15.365, 15.605, 16.465, 17.105, 17.345], [18.26, 18.915], [20.14, 20.985, 21.485, 22.045, 22.325], [24.21, 24.56, 25.24, 25.58, 25.88], [26.97, 27.255, 27.675], [29.2, 29.55, 30.15, 30.53], [33.26, 34.12, 34.5, 34.94, 35.14], [36.57, 36.905, 37.725, 37.905], [38.77, 39.2, 39.36, 39.56], [41.2, 41.53, 42.37, 42.69, 43.1, 43.59], [46.24, 46.64, 47.14], [49.38, 49.715, 50.095, 50.755], [53.03, 53.82, 54.18, 54.78, 55.18, 55.6], [56.52, 56.715, 56.815, 57.415], [58.74], [60.225, 60.56, 60.96, 61.38], [63.805, 64.54, 64.76, 65.34, 65.6], [66.365, 66.73, 67.13, 67.65, 68.09], [69.315, 69.53, 69.73], [71.275, 71.42, 71.6, 71.92, 72.3, 72.5, 73.28, 73.78, 74.1, 74.3], [75.135, 75.375, 75.875, 76.215, 76.335, 76.695, 76.955], [77.715, 77.98, 78.36, 78.48, 78.78, 79.4, 79.66, 79.78, 80.02], [81.305, 81.88], [83.125, 83.33, 83.85, 84.03, 84.37, 84.65, 84.89, 85.07, 85.49, 85.91], [86.825, 87.045, 87.725], [89.975, 90.655, 91.015, 91.215, 91.395], [92.265, 92.635, 93.055, 93.215, 93.715, 94.175, 94.615, 95.095], [96.595, 97.385, 97.645, 97.805, 98.125, 98.265], [99.355, 99.635, 100.055, 100.435, 100.795, 101.095], [102.655, 103.44, 103.76, 103.92, 104.2, 104.5], [105.675, 106.06, 106.56, 106.96], [108.295, 108.71, 109.11, 109.27], [112.195, 112.83, 113.15, 113.45], [114.635, 114.91, 115.33], [116.965, 117.28, 117.9, 118.26], [120.785, 121.115], [123.005, 123.73], [125.345, 125.69], [126.635, 127.34, 128.16, 128.94, 129.64, 130.36], [131.715], [133.745, 134.145, 134.645, 134.965], [136.285, 137.005, 137.305], [139.875, 140.21, 140.75, 141.05, 141.35], [142.455, 143.09, 143.25, 143.37, 143.77, 143.99]];
const BLU={lo:new T.Color(.80,.88,1.28),hi:new T.Color(1.10,1.0,.88)},WARM={lo:new T.Color(1.04,.93,1.0),hi:new T.Color(1.10,1.02,.88)};
const DK={...LOOK.home,sky:'night',sun:'#7f98ff',si:.22,sd:[-3,8,7],hs:'#5a68c0',hg:'#241c4a',hi:.40,fog:'#0c0d28',fn:7,ff:34,tint:'#cdbccb',lt:[1,'rgba(150,170,255,.10)','rgba(12,8,56,.30)'],p:{bloom:.46,ao:1,sat:1.10,vig:.80,...BLU,expo:1.06}};
Object.assign(LOOK,{
 nit:{...LOOK.night,sun:'#9ab0ff',si:1.25,hs:'#6a80dc',hg:'#2c2a62',hi:1.35,fog:'#222c66',tint:'#bcc6f0',p:{...LOOK.night.p,sat:1.05,vig:.60}},
 nitX:{...LOOK.night,sun:'#8aa2f4',si:.85,hs:'#5468c4',hg:'#1c1c4a',hi:.92,fog:'#121a48',tint:'#a4b0e0',p:{...LOOK.night.p,sat:.98,vig:.72,expo:1.0}},
 dkM:{...DK},dkG:{...DK,hi:.44},dkS:{...DK,hi:.34,fn:5,ff:22,fog:'#07071c'},dkH:{...DK,hi:.36,sd:[-3,9,6]},dkC:{...DK,si:.6,sd:[-4,6,9],hs:'#5a5ab8',hg:'#2a1a4a',hi:.55},
 clk:{...LOOK.home,sky:'night',sun:'#ffdca8',si:1.6,sd:[-4,6,9],hs:'#b8a8f0',hg:'#5a3a7a',hi:1.15,tint:'#fff',p:{...LOOK.home.p,vig:.62,bloom:.34,sat:1.14}},
 hallL:{...LOOK.home,sun:'#ffd29a',si:.2,sd:[.5,10,1],hs:'#ecd0cc',hg:'#5a3850',hi:.95,tint:'#ffeed8',lt:[1,'rgba(255,214,130,.36)','rgba(60,20,70,.36)'],p:{bloom:.28,ao:1,sat:1.13,vig:.52,...WARM,expo:1.03}},
 matN:{...LOOK.home,sky:'night',sun:'#ffcf96',si:1.0,sd:[3,8,7],hs:'#ffe0bc',hg:'#b8703e',hi:1.06,fog:'#6a3424',tint:'#fff2dc',lt:[-1,'rgba(255,214,120,.36)','rgba(120,36,40,.28)'],p:{bloom:.32,ao:.95,sat:1.18,vig:.48,...WARM,expo:1.0}},
 matC:{...LOOK.home,sky:'night',sun:'#f0d2b0',si:.8,sd:[3,8,7],hs:'#e4d0cc',hg:'#7a5a5a',hi:.92,fog:'#4a3034',tint:'#efe0d6',lt:[-1,'rgba(255,214,150,.30)','rgba(50,24,70,.40)'],p:{bloom:.26,ao:1,sat:.88,vig:.68,lo:new T.Color(.96,.93,1.08),hi:new T.Color(1.05,1.0,.94),expo:.98}},
 ghaN:{...LOOK.home,sky:'night',sun:'#ffbe80',si:.5,sd:[3,8,7],hs:'#e8bcb8',hg:'#6a3c40',hi:.98,fog:'#3a1e34',tint:'#fbe6d0',lt:[-1,'rgba(255,196,110,.36)','rgba(50,16,70,.34)'],p:{bloom:.34,ao:1,sat:1.14,vig:.56,...WARM,expo:1.02}},
 matM:{...LOOK.home,sky:'dawn',sun:'#ffe4a8',si:2.6,sd:[4,8,7],hs:'#fff0d8',hg:'#c8885a',hi:1.55,tint:'#fffaf0',lt:[1,'rgba(255,236,170,.34)','rgba(140,60,60,.22)'],p:{bloom:.30,ao:.9,sat:1.2,vig:.40,...WARM,expo:1.0}}});
w.eid.visible=false;
// ================= when: every shot hangs on the words, so a new recording re-lays the film by itself
const S=i=>RL[i][0],E=i=>RL[i][1],A=(i,k)=>RW[i][k];
// ================= the family
const JADDA={hat:'hijab',hij:'#2a2236',dress:'old',robe:'#8a2f86',robeD:'#4c1552',glasses:1,wrinkle:1,skin:'#dba474',skinD:'#a5683f',brow:.1,hair:'#cfc8c0',s:.95};
const shawl=(f=0,x)=>c=>{const X=f*16;c.save();c.strokeStyle='#e8b84a';c.lineWidth=6;c.setLineDash([3,11]);c.lineCap='round';c.beginPath();c.ellipse(X,-560,108,101,0,0,TAU);c.stroke();c.setLineDash([]);c.fillStyle='#d8d2cc';c.strokeStyle=INK;c.lineWidth=5;c.beginPath();c.moveTo(X-52,-634);c.quadraticCurveTo(X-6,-650,X+50,-634);c.quadraticCurveTo(X+20,-618,X-4,-634);c.quadraticCurveTo(X-24,-616,X-52,-634);c.closePath();c.fill();c.stroke();c.restore();if(x)x(c);};
const CAST={rim:RIMA,mom:MOM,dad:ABOY,akh:AKHO,jad:JADDA,sal:SALEH,um:UMM,sd:SAAD,nr:NOURA},IX={rim:0,mom:1,dad:2,akh:3,jad:4,sal:5,um:1,sd:7,nr:8};
const hnd=(c,x,y,r=15.5)=>{c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=INK;c.fill();};
const ln=(c,p,wd=17)=>{c.beginPath();c.moveTo(...p[0]);if(p.length===3)c.quadraticCurveTo(...p[1],...p[2]);else p.slice(1).forEach(q=>c.lineTo(...q));c.lineWidth=wd;c.strokeStyle=INK;c.lineCap='round';c.stroke();};
const full=(n,t,o={})=>{const tc=two(t),q={y:Math.sin(tc*2+IX[n]*1.3)*2.5,eyes:blink(tc,IX[n]*.37)?'closed':'soft',mouth:'smile',...(o.sit?{armL:[-70,-322],armR:[70,-322],bL:.8,bR:-.8}:{armL:[-92,-300],armR:[92,-300],bL:.8,bR:-.8}),...o};if(n==='jad'&&!q.backv)q.onHead=shawl(q.f||0,o.onHead);return{...CAST[n],...q};};
const vh=(p,y)=>V(p.x,p.y+y,p.z);
// ---- the candle: a brass dish, a stick, a flame. (x,y) is the hand that holds the dish
const flame=(c,x,y,s,t,k=1)=>{const a=Math.sin(t*17)*.10+Math.sin(t*7.3)*.10,h=(1+.10*Math.sin(t*23)*Math.sin(t*5.1))*k;c.save();c.translate(x,y);c.scale(s,s*h);c.transform(1,0,a*.6,1,0,0);const P=(q,col,dy)=>{c.beginPath();c.moveTo(0,dy-66*q);c.bezierCurveTo(12*q,dy-36*q,27*q,dy-20*q,23*q,dy+2*q);c.bezierCurveTo(18*q,dy+24*q,-18*q,dy+24*q,-23*q,dy+2*q);c.bezierCurveTo(-27*q,dy-20*q,-12*q,dy-36*q,0,dy-66*q);c.fillStyle=col;c.fill();};c.shadowColor='#ff9a30';c.shadowBlur=36;P(1,'#ff9a2a',-20);c.shadowBlur=0;P(.68,'#ffd65a',-13);P(.36,'#fffdf0',-7);c.restore();};
const cndl=(c,x,y,s,t,k=1)=>{c.save();c.translate(x,y);c.scale(s,s);c.lineJoin='round';stroke2(c,()=>{c.beginPath();c.moveTo(-50,-20);c.quadraticCurveTo(-40,2,0,2);c.quadraticCurveTo(40,2,50,-20);c.closePath();},'#d8962e',8);stroke2(c,()=>{c.beginPath();c.ellipse(0,-20,50,11,0,0,TAU);},'#f4c45a',7);stroke2(c,()=>{c.beginPath();c.roundRect(-17,-104,34,86,8);},'#fff4dc',8);c.fillStyle='rgba(230,150,80,.35)';c.fillRect(4,-100,9,78);stroke2(c,()=>{c.beginPath();c.moveTo(-19,-100);c.quadraticCurveTo(-24,-70,-14,-68);c.quadraticCurveTo(-8,-74,-6,-92);c.lineTo(18,-100);c.closePath();},'#fffbf0',5);c.lineWidth=6;c.strokeStyle=INK;c.beginPath();c.moveTo(0,-104);c.lineTo(1,-118);c.stroke();c.restore();if(k>0)flame(c,x,y-122*s,s*1.0,t,k);};
// the light on whoever stands near the flame
const byFlame=(c,x,y,r=520,k=1)=>{c.save();c.globalCompositeOperation='source-atop';const g=c.createRadialGradient(x,y,8,x,y,r);g.addColorStop(0,`rgba(255,206,110,${.58*k})`);g.addColorStop(.26,`rgba(255,160,70,${.26*k})`);g.addColorStop(.55,'rgba(70,24,70,.36)');g.addColorStop(1,'rgba(10,8,46,.80)');c.fillStyle=g;c.fillRect(-1200,-1500,2400,1900);c.restore();};
let cnA=1;
const CN=(p,k=1)=>{const f=(1+.10*Math.sin(two(p.t||0)*11)+.05*Math.sin((p.t||0)*23))*k;w.cn.position.copy(p);w.cn.intensity=5.6*f*cnA;};
const cnAt=(v,t,k=1,g=1)=>{v.t=t;CN(v,k);if(g>0)over.push(c=>{const q=v.clone().project(cam);if(q.z>1)return;const[x,y]=proj(v),d=cam.position.distanceTo(v),r=1150/d*(1+.05*Math.sin(t*19))*.9;c.globalCompositeOperation='lighter';const a=c.createRadialGradient(x,y,4,x,y,r);a.addColorStop(0,`rgba(255,190,90,${.40*g})`);a.addColorStop(.25,`rgba(255,140,50,${.17*g})`);a.addColorStop(1,'rgba(255,110,30,0)');c.fillStyle=a;c.fillRect(0,0,W,HH);c.globalCompositeOperation='source-over';});};
// a person. o.cn=[x,y,size]: holds the candle there. o.lz=[x,y,r]: only lit by one that stands there. o.al: fades as one picture
const OC=document.createElement('canvas');OC.width=1160;OC.height=1440;const og=OC.getContext('2d');
const P=(n,t,p,o={},hi=0)=>{const m=hi?HI:M[o.i??IX[n]],B=CAST[n],s=o.s||B.s||1;noSh(m,()=>m.draw(p,c=>{man(c,full(n,t,o));if(o.cn){const[x,y,q=1]=o.cn;byFlame(c,x*s,(y-150*q)*s,560*s,o.ck??1);c.save();c.scale(s,s);c.translate(o.x||0,0);cndl(c,x,y,q,t,o.fk??1);hnd(c,x-16*q,y-2);hnd(c,x+18*q,y+2);if(o.aft)o.aft(c);c.restore();}else if(o.lz){byFlame(c,o.lz[0]*s,o.lz[1]*s,(o.lz[2]||520)*s,o.ck??1);}},{sh:o.sit?.25:1,...(o.d||{})}));
 if(o.cn)cnAt(V(p.x+o.cn[0]*s*K7,p.y-(o.cn[1]-150*(o.cn[2]||1))*s*K7,p.z+(o.cz??.22)),t,o.lk??1,o.gk??1);return m;};
const HC=[92,-372,.92];// where her hand usually carries it
const cnR=(x=HC[0],y=HC[1],q=HC[2])=>({cn:[x,y,q],armR:[x-4,y+4],bR:-.7});
const tearsC=(c,t,k=1)=>{for(const s of[-1,1])for(let i=0;i<2;i++){const u=(t*.6+i*.5+(s>0?.23:0))%1,x=s*41-4,yy=-548+u*76;c.beginPath();c.moveTo(x,yy-16);c.quadraticCurveTo(x+13,yy+5,x,yy+10);c.quadraticCurveTo(x-13,yy+5,x,yy-16);c.globalAlpha=(1-u*u)*k;c.fillStyle='#bfeaff';c.fill();c.lineWidth=4;c.strokeStyle='#2a5a86';c.stroke();c.globalAlpha=1;}};
const laughA=(t,k=0)=>{const a=Math.sin(two(t)*15+k)*.5+.5;return{eyes:'happy',mouth:'laugh',brow:-.4,head:-.10+.10*a,y:-a*12,lean:.03*Math.sin(two(t)*7+k)};};
const cl=(t,t0,t1,h,a,b,f=42,f1=f,roll=0,e=L1,dy=-.10)=>kc([[t0,[h.x+a[0],h.y+a[1],h.z+a[2]],[h.x,h.y+dy,h.z],f],[t1,[h.x+b[0],h.y+b[1],h.z+b[2]],[h.x,h.y+dy,h.z],f1,e]],t,roll,t,.006);
const talkS=(t,a)=>env(t)>.2?'ah':env(t)>.07?'o':a;
const dof=(z,r=.7,k=.75)=>{F.dof=k;F.foc=z;F.rng=r;};
const dust=(t,n,c,s,o={})=>{for(let i=0;i<n;i++){const q=(t*(o.v||.12)+i*.137)%1;part(V(c.x+(((i*.618)%1)-.5)*s.x,c.y+(q-.5)*s.y,c.z+(((i*.381)%1)-.5)*s.z),o.s||.045,o.col||'#ffdc9a',Math.sin(q*Math.PI)*(o.a||.7),2,1);}};
const cold=t=>Math.sin(t*62)*2.6;
const lit=(L,k)=>L.forEach((l,i)=>l.intensity=l.userData.i*(k[i]??1));
const beat=t=>{const q=t*1.45%1;return Math.exp(-9*q)+.6*Math.exp(-11*Math.abs(q-.24))*(q>.2?1:0);};
const heart=(t,k=1)=>over.push(c=>{const b=beat(t)*k,g=c.createRadialGradient(540,900,380,540,900,1180);g.addColorStop(0,'rgba(60,0,20,0)');g.addColorStop(1,`rgba(70,0,24,${.34+.40*b})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});
// ================= places. x: in the dark
const matS=(t,l='matN')=>{cnA=1;look(l,V(0,0,-1),8);inside('mat');const x=l==='dkM',c=l==='matC';w.kP.material.map=w.pV[1];w.kP.material.color.setScalar(x?.75:1);lit(w.mL,x?[0,0,0]:c?[.24,.30,.42]:[.42,.55,.7]);w.kGl.material.opacity=x?0:c?.5:1;w.kF.material.opacity=0;w.sets.mat.children.forEach(m=>{if(m.isMesh&&m.geometry.type==='SphereGeometry'){m.material.color.set('#ffdf9a').multiplyScalar(x?.10:c?2.2:4);}});};
const ghaS=(t,l='dkG',o={})=>{cnA=1;look(l,V(0,0,-1),7);inside('gha');const x=l==='dkG',lamp=x?0:1,hall=o.hall??0;w.gP.material.map=w.pV[1];w.gP.material.color.setScalar(x?.85:1);w.gL[0].intensity=10*lamp;w.gL[1].intensity=x?(o.moon??4.2):6;w.gL[1].color.set('#7f9cff');w.gL[2].intensity=11*hall;w.gL[3].intensity=x?0:10;w.gLm.visible=lamp>0;w.gLm.material.opacity=lamp;w.gLg.visible=lamp>0;w.gLg.material.opacity=.7*lamp;w.gpG.material.opacity=.34*hall;w.gpF.material.opacity=.8*hall;w.gpW.material.color.setScalar(x?.10+.9*hall:.9);w.gpC.d.material.color.setScalar(x?.25:.6);w.gpD.rotation.y=o.door??0;w.gpC.set(o.h??12);};
const drjS=(t,o={})=>{cnA=1;look('dkS',V(0,0,-1),7);inside('drj');w.dL[0].intensity=o.moon??3.6;w.dP.material.color.setScalar(.9);w.dClk.set(o.h??1.02,t/60);w.veil.forEach(m=>m.material.opacity=m.userData.k*(o.veil??1));};
const clkS=(t,h,o={})=>{cnA=1;const n=!o.on;look(n?'dkC':'clk',V(0,0,0),6);inside('clk');w.clk.set(h,Math.floor(t+.02)/60+.1+Math.min(1,((t+.02)%1)*9)/60-1/60);w.clkL[0].intensity=n?0:26;w.clkL[1].intensity=n?3.4:8;w.clkG.material.color.set('#ffc060').multiplyScalar(n?.0:.12);if(n){const v=V(...(o.c||[1.7,-1.5,1.35]));v.t=t;CN(v,o.ck??1.9);}};
// the hall with the front door, from the film about the door
const KN=[];const kn=()=>KN;
const hit=(t,T0=KN)=>{let s=0;for(const a of T0)if(t>=a&&t<a+.7)s+=Math.exp(-11*(t-a))*Math.cos(46*(t-a));return s;},hitE=(t,T0=KN)=>{let s=0;for(const a of T0)if(t>=a&&t<a+.7)s+=Math.exp(-9*(t-a));return Math.min(1.4,s);};
const MD=w.mD,DH=V(0,1.95,-2.8);
const rings=(p,t,o={})=>over.push(c=>{const[x,y]=proj(p);for(const a of o.T||KN){const q=(t-a)/(o.d||.42);if(q<0||q>1)continue;for(let i=0;i<3;i++){const r=(o.r||120)*(.35+eo(clamp(q*1.25-i*.14))*1.15);if(q*1.25-i*.14<=0)continue;c.globalAlpha=(1-q)*(.95-i*.2);c.lineCap='round';for(const[w2,col]of[[1.9,INK],[1,o.col||'#ffe9b0']]){c.lineWidth=(o.w||13)*(1-q*.6)*w2;c.strokeStyle=col;for(let k=0;k<4;k++){c.beginPath();c.arc(x,y,r,k*TAU/4+.35,k*TAU/4+1.15);c.stroke();}}}}c.globalAlpha=1;});
const hall=(t,o={})=>{const L=o.lamp??0;cnA=L>.5?0:.17;look(L>.5?'hallL':'dkH',V(0,0,0),7);inside('mamar');const f=L*(1+.02*Math.sin(t*23)*Math.sin(t*6.1));w.mL.intensity=19*f;w.mL2.intensity=o.blue??(L>.5?3:1.7);w.mL3.intensity=L>.5?2.5:.3;w.mFar.material.opacity=L>.5?.35:.03;w.mB.material.color.set('#ffdf9a').multiplyScalar(.12+4.3*f);w.mGl.material.opacity=.6*f;w.mBm.material.opacity=.2*f;w.mSh.visible=false;w.mGg.material.opacity=L>.5?.2:.12;w.mG.material.color.setScalar(o.glass??(L>.5?.55:.5));
 MD.userData.a=o.door||0;const h=hit(t);MD.position.x=-.85+h*.035;MD.position.z=-2.94+Math.abs(h)*.05;MD.rotation.y=(o.door||0)-Math.abs(h)*.035;MD.rotation.z=h*.012;MD.userData.b.position.x=1.2-(o.bolt??1)*.36+h*.01;MD.userData.h.rotation.z=o.handle||0;const sl=o.slit??(o.door?0:.55);w.slit.visible=w.slitS.visible=sl>0;w.slit.material.color.set(L>.5?'#ffc878':'#8fb0ff').multiplyScalar(1.7);w.slitS.material.color.set(L>.5?'#ffb860':'#7a9cff').multiplyScalar(.75);w.slit.material.opacity=sl;w.slitS.material.opacity=sl*(L>.5?.2:.8);w.slitF.forEach((g,i)=>{g.visible=sl>0&&o.feet!==undefined;g.position.x=(i?.17:-.17)+(o.feet||0)+(o.fs?(i?1:-1)*.10*Math.sin(o.fs):0);});
 w.stl.position.set(1.0,0,3.6);w.stSh.visible=false;w.mOut.visible=!!o.door;w.mCold.material.opacity=w.mColdF.material.opacity=o.cold??0;w.mColdF.visible=w.mCold.visible=!!o.door;
 const H=o.h??1.5;w.mH[0].rotation.z=-H/12*TAU;w.mH[1].rotation.z=-(H%1)*TAU;w.pend.rotation.z=.26*Math.sin(t*Math.PI);w.bag.rotation.z=.03*Math.sin(t*1.2)+h*.12;w.mLg.rotation.z=h*.03;if(hitE(t)>.05)for(const a of KN)burst(V(.1,3.2,-2.75),t,a,7,'#d8b890',{r:1.1,s:.10,g:1.6,d:.6,a:.4,seed:Math.round(a*10)});};
// ================= words on the screen
const TC=[];// the times: [from, to, digits, colour]
const timeCard=(c,t)=>{for(const[a,b,s,col,z=300]of TC){if(t<a||t>b)continue;const p=POP(t,a+.02,.20)*(1-ss(b-.10,b,t)),k=.02*Math.exp(-7*((t-a)%1));c.save();c.translate(540,372);c.scale(p*(1+k),p*(1+k));c.font=`900 ${z}px Cairo`;c.direction='ltr';c.textAlign='center';c.lineJoin='round';c.lineWidth=z*.19;c.strokeStyle='#120a18';c.strokeText(s,0,z*.33);c.shadowColor=col;c.shadowBlur=60;c.fillStyle=col;c.fillText(s,0,z*.33);c.restore();}};
const CT=[];// how many are in the bed: [from, to, digit, x, y, colour]
const countCard=(c,t)=>{for(const[a,b,s,x,y,col,z]of CT){if(t<a||t>b)continue;big(c,s,x,y+Math.sin(t*6)*5,z||230,POP(t,a,.16)*(1-ss(b-.10,b,t)),col,.03*Math.sin(t*5));}};
const streetN=(t,k,ext=40,o={})=>{const l=k>.55?'nitX':'nit';streetS(t,l,V(0,0,30),ext);const e=LOOK.nit,x=LOOK.nitX,q=ss(0,1,k);w.hemi.intensity=lerp(e.hi,x.hi,q);w.sun.intensity=lerp(e.si,x.si,q);F.expo=lerp(e.p.expo,x.p.expo,q);w.eid.visible=false;w.cut.value=k;restore.push(()=>{w.cut.value=0;});const on=z=>clamp((1-Math.min(1,Math.abs(42-z)/70)*1-.0-k)*30+0);
 w.lampS.forEach((L,i)=>{const f=k>(.30+.09*i)?0:1;L.g.material.opacity=f;L.g.visible=f>.02;const pi=w.pools[L.p];if(pi){pi.visible=f>.02;pi.material.opacity=f;}if(L.b)L.b.material.color.set('#ffd88a').multiplyScalar(.12+4.4*f);if(L.m)L.m.material.opacity=f;});
 if(k>.25){w.lampL.forEach(l=>l.intensity=0);w.crossL.intensity=0;w.crossGlow.material.opacity=0;w.cross.forEach(m=>m.material.color.setScalar(.3));w.signsM.forEach(([m])=>m.material.color.setScalar(.18));w.sign.material.color.setScalar(.25);w.spillL.intensity=0;w.spill.material.opacity=0;w.haze.material.opacity=0;if(w.shopGlow){w.shopGlow.material.opacity=0;restore.push(()=>w.shopGlow.material.opacity=1);}w.minGlow.forEach(m=>m.visible=false);w.inL.forEach(l=>l.intensity=0);w.flick.forEach(m=>m.material.opacity=0);w.lamps.forEach(m=>m.material.color.set('#ffdf9a').multiplyScalar(.08));}
 if(k>.12)w.bulbStr.material.color.setScalar(.04);w.pools.forEach((m,i)=>{if(!w.lampS.some(L=>L.p===i))m.visible=k<.3;});
 const rh=k<.96?1:0;w.rhB.material.color.set('#ffdf9a').multiplyScalar(.1+4.4*rh);w.rhGl.material.opacity=.9*rh;w.rhBm.material.opacity=.45*rh;w.rhPool.material.opacity=.7*rh;w.rhL.intensity=34*rh;restore.push(()=>{w.rhL.intensity=34;w.rhGl.material.opacity=.75;w.rhBm.material.opacity=.34;w.rhPool.material.opacity=.55;w.rhB.material.color.set('#ffdf9a').multiplyScalar(4.5);w.rhW.material.color.setScalar(0);w.rhW.material.opacity=1;});
 w.rhW.material.color.set('#ffb45a').multiplyScalar(rh&&!o.cw?1.3:0);w.rhW.material.opacity=1;w.rhW.visible=!!rh;restore.push(()=>w.rhW.visible=true);w.wnC.visible=!!(o.cw||!rh);const fl=1+.10*Math.sin(t*19)*Math.sin(t*7);w.wnF.scale.set(1,fl,1);w.wnG.material.opacity=fl*(o.wg??1);w.wnCp.material.color.setScalar(fl*1.15);};
const arcsD=(t,p,o={})=>over.push(c=>{const[x,y]=proj(p);c.lineCap='round';const k=o.k??1;for(let i=0;i<4;i++){const q=(t*.85+i/4)%1,r=70+q*430;c.globalAlpha=Math.sin(q*Math.PI)*.62*k;for(const[w2,col]of[[20,'rgba(10,8,40,.8)'],[9,o.col||'#cfe0ff']]){c.lineWidth=w2*(1-q*.35);c.strokeStyle=col;c.beginPath();c.arc(x,y,r,.95-.45,.95+1.25);c.stroke();}}c.globalAlpha=1;});
const dark=(k,x=540,y=860,r=520)=>{if(k>.004)over.push(c=>{const g=c.createRadialGradient(x,y,r*.35,x,y,r*2.1);g.addColorStop(0,`rgba(4,3,18,${k*k*.9})`);g.addColorStop(1,`rgba(4,3,18,${Math.min(1,k*1.25)})`);c.fillStyle=g;c.fillRect(0,0,W,HH);});};
const seq=(t,a)=>{let v=a[0][1];for(const[u,q]of a)if(t>=u)v=q;return v;};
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
const AB_=.45;
// ================= 0  the whole حارة at night, one lit kitchen window, and in through it to six plates
const ZX=()=>A(0,4)-.02,KWN=V(-2.95,2.35,46.9);
function a0(t,a,b){const zx=ZX();
 if(t<zx){streetN(t,.12,44);w.umW.visible=w.umG.visible=true;w.umW.position.z=.13;w.umD(two(t));w.umW.material.color.setScalar(1.35);w.umG.material.opacity=1.1;const d=zx;
  fly([[0,[-30,43,-22],[-1,1,24],50],[d*.28,[-15,34,2],[-1.2,1.5,33],50],[d*.55,[-3,20.5,21],[-2.2,2,42],50],[d*.78,[-.9,8.6,32.0],[-2.85,2.4,43.9],49],[d*.92,[-2.35,3.7,39.2],[-2.95,2.36,43.9],48],[zx,[-2.95,2.39,42.75],[-2.95,2.35,43.9],48]],t,-.10*Math.sin(t*1.6)*(1-ss(d*.7,d*.95,t)),t,.006);F.vig=.5;
  const g=ss(zx-.18,zx,t);if(g>0)over.push(c=>{const r=c.createRadialGradient(540,900,20,540,900,1100);r.addColorStop(0,`rgba(255,214,130,${.8*g})`);r.addColorStop(1,`rgba(255,150,60,${.5*g})`);c.fillStyle=r;c.fillRect(0,0,W,HH);});}
 else{sfS(t,'sfN',{st:'ffffff-',lamp:1.05});w.kFr.visible=true;w.kFr.position.set(0,1.72,4.3);restore.push(()=>w.kFr.visible=false);for(let i=0;i<6;i++){steam(t,i,.8);const u=A(0,5)+.02+i*.13,k=Math.max(0,spring(t,u,15,7))*(t>u?1:0);w.pt[i].scale.setScalar(1+.16*Math.max(0,Math.sin(Math.min(1,Math.max(0,t-u)/.26)*Math.PI)));w.pt[i].position.y+=.09*Math.max(0,Math.sin(Math.min(1,Math.max(0,t-u)/.26)*Math.PI));}
  kc([[zx,[.47,2.20,5.6],[.40,1.95,3.0],50],[zx+.30,[.46,2.15,3.9],[.10,1.10,.9],52],[lerp(zx,b,.62),[.32,1.98,2.75],[0,.86,.50],54],[b,[.42,1.90,2.35],[-.02,.86,.35],54,L1]],t,.04*ss(zx+.3,b,t),t,.005);
  const g=1-ss(zx,zx+.24,t);if(g>0)over.push(c=>{c.fillStyle=`rgba(255,170,80,${.52*g})`;c.fillRect(0,0,W,HH);});near(t,.45);}}
// a plate that should not be there
function a1(t,a,b){const h=A(1,3)+.02,q=clamp((t-(h-.22))/.22),fk=t>h&&t<h+.42&&Math.floor((t-h)*24)%3===1?1:0;sfS(t,'sfN',{st:'------f',lamp:.95,sw:.10*Math.sin(t*2.1)+.10*wob(t,h,9,2),fk,mid:false});for(let i=0;i<6;i++)w.ch[i].visible=true;
 const g=w.pt[6];g.position.y+=2.0*(1-q*q);g.visible=t>h-.22;g.rotation.y=.7*(1-q);if(t>h)g.position.y+=.05*Math.abs(Math.sin((t-h)*22))*Math.exp(-7*(t-h));if(t>h)steam(t,6,1.2);burst(V(PT[6][0],TY+.04,PT[6][1]),t,h,12,'#ffd9a0',{r:.6,s:.10,flat:1,d:.5,a:.5});
 kc([[a,[.62,1.42,2.35],[0,.95,-.4],50],[h,[.40,1.36,1.55],[0,.96,-.62],49],[b,[.30,1.33,1.20],[0,.98,-.64],47,L1]],t,-.04,t,.006,shk(t,h,.05,.5));near(t,.75);}
// nobody on the chair. somebody on the wall
function a2(t,a,b){const h=A(1,6)-.02;sfS(t,'sfN',{st:'------f',lamp:.85,sw:.16*Math.sin(t*2.1),mid:false,fk:t>h&&t<h+.3&&Math.floor(t*30)%4<2?1:0});steam(t,6,1);const q=ss(a+.1,h,t);const m=shSit(t,{lean:.04*Math.sin(t*2),sp:0,lt:[1,'rgba(0,0,0,0)','rgba(0,0,0,0)']},V(.06,.40,-2.02));m.m.scale.setScalar(.82);restore.push(()=>m.m.scale.setScalar(1));m.m.material.opacity=.85*q;
 kc([[a,[-.55,1.28,1.35],[.02,1.35,-1.4],48],[b,[-.26,1.40,.55],[.04,1.55,-1.6],50,L1]],t,.06,t,.006,shk(t,h,.045,.5));near(t,.85);heart(t,.6);}
// ================= 1  five of them
const FC=()=>A(2,1)-.04;
const five=(t,o={})=>{P('dad',t,V(-.80,.02,2.3),{f:.12,eyes:'happy',armR:[96,-300],...o});P('jad',t,V(0,.02,2.15),{f:0,...o});P('mom',t,V(.80,.02,2.3),{f:-.12,eyes:'happy',...o});P('rim',t,V(-.42,.02,3.0),{f:.08,eyes:'happy',mouth:'grin',armL:[-110,-520],bL:.4,...o},1);P('akh',t,V(.42,.02,3.05),{f:-.08,eyes:'happy',mouth:'laugh',armR:[120,-540],bR:-.4,...o});};
const num=(t,s,a,b,x=540,y=300,z=420,col='#ffd23f')=>over.push(c=>big(c,s,x,y+Math.sin(t*5)*6,z,POP(t,a,.18)*(1-ss(b-.08,b,t)),col,-.04+.03*Math.sin(t*4)));
function b0(t,a,b){sfS(t,'sfW',{st:'eeeee--'});five(t,{squash:.10*Math.max(0,spring(t,a+.08,18,7))});kc([[a,[-.5,2.0,7.4],[0,1.40,2.4],46],[b,[.2,1.75,6.7],[0,1.45,2.4],45,L1]],t,.02,t,.006);num(t,'٥',FC(),b+.1,540,250,430);}
const one=(n,t,a,b,p,o,c0,c1,s,al)=>{const j=Math.min(1,(t-a)/.2);P(n,t,p,{squash:.16*Math.max(0,spring(t,a+.10,20,8))-.05,...o,y:-46*Math.sin(Math.min(1,j)*Math.PI)},1);kc([[a,...c0],[b,...c1,L1]],t,s||0,t,.006);};
function b1(t,a,b){sfS(t,'sfW',{st:'eeeee--'});w.ch.forEach(g=>g.visible=false);one('rim',t,a,b,V(1.7,.02,-1.5),{f:-.05,eyes:'happy',mouth:'grin',armR:[34,-440],bR:-.9,armL:[-120,-540],bL:.4},[[.9,1.75,1.4],[1.65,1.42,-1.5],42],[[1.1,1.65,1.0],[1.68,1.45,-1.5],41],-.05);}
function b2(t,a,b){sfS(t,'sfW',{st:'eeeee--'});w.ch.forEach(g=>g.visible=false);one('mom',t,a,b,V(-1.72,.02,-1.6),{f:.12,eyes:'happy',mouth:'smile',armL:[-104,-372],armR:[104,-372],front:c=>{pot2(c,0,-352,.92);steam2(c,0,-430,t,.9);hnd(c,-104,-366);hnd(c,104,-366);}},[[-.6,1.55,1.5],[-1.68,1.55,-1.6],44],[[-.85,1.62,1.1],[-1.70,1.58,-1.6],43],.05);}
function b3(t,a,b){sfS(t,'sfW',{st:'eeeee--'});one('dad',t,a,b,V(1.95,.02,2.9),{f:-.12,eyes:'happy',mouth:'laugh',armL:[-150,-560],bL:.4,armR:[88,-352],front:c=>{stroke2(c,()=>{c.beginPath();c.roundRect(68,-404,44,50,8);},'#ffcf8a',7);hnd(c,88,-352);}},[[-.9,1.45,3.5],[1.95,1.62,2.9],42],[[-.55,1.55,3.4],[1.95,1.66,2.9],41],-.04);}
function b4(t,a,b){sfS(t,'sfW',{st:'eeeee--'});const k=ss(a,a+.22,t);w.ball.visible=true;w.ball.position.set(.62,.25+.4*Math.abs(Math.sin(t*9)),3.0);one('akh',t,a,b,V(-.05,.02,3.0),{f:.05,eyes:'happy',mouth:'laugh',armL:[-150,-520],armR:[150,-520],bL:.4,bR:-.4},[[.5,.85,5.7],[.05,1.05,3.0],44],[[.25,.95,5.2],[.02,1.08,3.0],42],.05);}
function b5(t,a,b){salaS(t);one('jad',t,a,b,V(CH[0],.10,-1.78),{sit:'box',f:.05,eyes:'happy',mouth:'smile',armL:[-60,-330],armR:[34,-380],bR:-1,front:c=>{stroke2(c,()=>{c.beginPath();c.roundRect(14,-424,40,46,8);},'#e8a05a',7);hnd(c,34,-380);}},[[CH[0]-.9,1.7,1.4],[CH[0],1.42,-1.78],44],[[CH[0]-.5,1.62,.9],[CH[0],1.46,-1.78],42],-.03);num(t,'٥',A(2,7)+.38,b+.1,540,330,420);}
// ================= 2  and six plates
function c1(t,a,b){sfS(t,'sfW',{st:'------'+'-',mid:true});const q=lin(a-.2,b+.2,t);P('mom',t,V(lerp(1.85,.92,q),.02,lerp(-1.4,-.9,q)),{f:-.2,look:[-.4,.4],eyes:'soft',mouth:'flat',...walkA(two(t)*8,8),armL:[-96,-372],armR:[96,-372],front:c=>{plate2(c,0,-372,1.0,{n:6});hnd(c,-100,-378);hnd(c,100,-378);}},1);
 kc([[a,[-.55,1.35,2.3],[1.1,1.45,-1.0],46],[b,[-.75,1.45,1.9],[.75,1.50,-1.0],44,L1]],t,.04,t,.006);}
function c2(t,a,b){const T0=A(3,4)-.10,n=i=>T0+i*.115;sfS(t,'sfW',{st:'eeeeee-',top:1});for(let i=0;i<6;i++){const u=n([0,1,2,3,4,5].indexOf(i)),q=clamp((t-u+.14)/.14);w.pt[i].visible=t>u-.14;w.pt[i].position.y+=1.1*(1-q*q);if(t>u)w.pt[i].position.y+=.035*Math.abs(Math.sin((t-u)*24))*Math.exp(-9*(t-u));w.pt[i].scale.setScalar(1+.10*Math.exp(-9*Math.max(0,t-u)));}
 const h=n(5);kc([[a,[.02,4.05,1.35],[0,.9,.50],48],[b,[-.02,3.65,1.15],[0,.9,.50],47,L1]],t,.12+.05*lin(a,b,t),t,.004,shk(t,h,.03,.4));num(t,'٦',h,b+.1,540,960,560,'#ffd23f');}
// the sixth, close
function c3(t,a,b){sfS(t,'sfW',{st:'eeeeee-',mid:false});const g=w.pt[5].position;kc([[a,[.62,1.52,.85],[g.x,.92,g.z],42],[b,[.36,1.34,.42],[g.x-.05,.95,g.z],38,L1]],t,-.05,t,.005);dof(1.0,.3,.7);near(t,.5);}
// ================= 3  the first night: she asks
const RQ=V(.52,.02,2.75),MQ=V(-.45,.02,2.35);
const plH=(o={})=>({armL:[-100,-372],armR:[100,-372],front:c=>{plate2(c,0,-366,.95,{food:1});hnd(c,-100,-374);hnd(c,100,-374);},...o});
function d1(t,a,b){sfS(t,'sfN',{st:'eeeee--',lamp:1.15});w.sfL[1].intensity=9;P('mom',t,MQ,{f:.18,look:[.4,.3],eyes:'soft',mouth:'flat',...plH()},1);P('rim',t,RQ,{f:-.35,look:[-.7,-.5],eyes:'open',mouth:'flat',brow:-.4,browLift:.6,armL:[-130,-440],bL:.5});
 kc([[a,[1.1,1.7,6.6],[0,1.45,2.4],42],[b,[.7,1.65,6.1],[0,1.48,2.4],41,L1]],t,.02,t,.006);near(t,.4);}
function d1b(t,a,b){sfS(t,'sfN',{st:'eeeee--',lamp:1.15});w.sfL[1].intensity=9;P('rim',t,RQ,{f:-.22,look:[-.6,-.7],eyes:'wide',mouth:talkS(t,'o'),brow:-.7,browLift:.9,armR:[92,-486],bR:-.8,armL:[-88,-310]},1);cl(t,a,b,vh(RQ,1.50),[-.55,.35,2.55],[-.42,.28,2.15],44,43,-.04,L1,.16);near(t,.45);}
function d2(t,a,b){sfS(t,'sfN',{st:'eeeee--',lamp:1.05});w.sfL[1].intensity=8;const s=ss(A(5,1)-.35,A(5,1)-.05,t),e=ss(A(5,1)+.35,A(5,1)+.6,t);P('mom',t,MQ,{f:lerp(.20,-.22,s),look:[lerp(.6,-.8,s),lerp(.4,.2,s)],eyes:'open',mouth:talkS(t,'flat'),brow:-.7-.3*e,browLift:.4,...plH(),y:cold(t)*.25*s},1);cl(t,a,b,vh(MQ,1.84),[.5,.02,2.7],[.35,.0,2.15],45,43,.04,L1,.10);near(t,.6);}
function d3(t,a,b){sfS(t,'sfN',{st:'ffffff-',lamp:1.0});const q=ss(A(6,1)-.05,A(6,2)+.25,t),p=CP_(4,.02);P('jad',t,p,{...SIT,f:lerp(-.18,-.05,q),look:[lerp(-.5,0,q),lerp(-.1,1,q)],eyes:q>.75?'closed':'open',mouth:'sad',brow:-.9,browLift:.3,hy:26*q,head:-.10*q,y:6*q},1);cl(t,a,b,vh(p,1.45),[-.62,.10,2.55],[-.46,.04,2.05],44,42,-.04,L1,.04);near(t,.6);}
function d4(t,a,b){sfS(t,'sfN',{st:'eeeeef-',lamp:lerp(1,.5,ss(b-1.0,b,t))});steam(t,5,1.4);const g=w.pt[5].position;kc([[a,[1.35,1.75,.25],[g.x-.25,1.02,g.z],46],[b,[.55,1.36,.02],[g.x-.35,1.0,g.z],43,io]],t,.03,t,.005);near(t,.8);dim(.25*ss(b-.8,b,t));}
// ================= 4  the second night
function e1(t,a,b){clk2(t,a,b,[[[1.35,-.75,3.6],[.0,.35,0],50],[[.85,-.35,2.7],[0,.38,0],48]],{r:-.06});}
function e2(t,a,b){ghaS(t,'dkG',{h:2.0,moon:6});const q=ss(a+.12,a+.42,t),lk=Math.sin(t*4)*.6;P('akh',t,V(AB_,.62,-2.45),{sit:'floor',noL:1,noR:1,eyes:'closed',mouth:'flat',head:.5,f:.1,al:1,d:{tint:'#8f98dc'}});P('rim',t,V(-1.72,.40,-1.75),{sit:'floor',f:lerp(-.1,.2,q),look:[q*.9*(lk>0?1:.4),-.1],eyes:q>.3?'wide':'half',mouth:q>.3?'o':'flat',brow:-1,browLift:q,armL:[-60,-330],armR:[62,-330],y:lerp(90,0,q)+cold(t)*.4*q},1);
 kc([[a,[-.6,1.9,1.5],[-1.6,1.25,-1.9],48],[b,[-1.0,1.65,.55],[-1.68,1.28,-1.85],44,L1]],t,.05,t,.006);near(t,.7);}
function e3(t,a,b){krS(t,{d:.30});const z=lerp(2.0,.6,lin(a-.1,b,t));P('rim',t,V(.05,.02,z),{backv:1,...walkA(two(t)*5,8),y:cold(t)*.4,d:{tint:'#9a92d8',lt:[1,'rgba(255,190,100,.34)','rgba(10,8,56,.55)']}},1);kc([[a,[-.35,2.15,5.6],[.05,1.35,-2.5],50],[b,[-.22,1.95,4.4],[.10,1.32,-3],50,L1]],t,-.03,t,.007);near(t,.6);}
function e4(t,a,b){krS(t,{d:.24+.02*Math.sin(t*2)});const h=knE(t,K1);w.kdS.material.color.set('#ffd080').multiplyScalar(1.4+h);kc([[a,[-.45,1.5,-.4],[.25,1.35,-4],46],[b,[-.12,1.42,-1.5],[.40,1.36,-4],42,L1]],t,.05,t,.005,h*.010);wist(t,V(.62,1.35,-3.9),K1,{r:30,R:430,w:12,d:.7});near(t,.75);}
// through the crack: a plate, a spoon, and nobody's hand
const slit=(t,x,wd,k=1)=>over.push(c=>{const x0=x-wd/2+Math.sin(t*2)*6,x1=x+wd/2+Math.sin(t*2)*6;c.fillStyle='#05040f';c.beginPath();c.moveTo(0,0);c.lineTo(x0+30,0);c.lineTo(x0-26,HH);c.lineTo(0,HH);c.fill();c.beginPath();c.moveTo(W,0);c.lineTo(x1-20,0);c.lineTo(x1+34,HH);c.lineTo(W,HH);c.fill();for(const[X0,X1,s]of[[x0+30,x0-26,1],[x1-20,x1+34,-1]]){const g=c.createLinearGradient(X0,0,X0+s*70,0);g.addColorStop(0,'rgba(5,4,15,.95)');g.addColorStop(1,'rgba(5,4,15,0)');c.save();c.beginPath();c.moveTo(X0-s*2,0);c.lineTo(X0+s*90,0);c.lineTo(X1+s*90,HH);c.lineTo(X1-s*2,HH);c.fillStyle=g;c.fill();c.restore();c.lineWidth=7;c.strokeStyle='rgba(255,190,96,.75)';c.beginPath();c.moveTo(X0,0);c.lineTo(X1,HH);c.stroke();}});
const tapT=(t,T0)=>{let u=1;for(const a of T0){const d=a-t;if(d>-.0&&d<.22)u=Math.min(u,d/.22);else if(t>=a&&t<a+.24)u=Math.min(u,(t-a)/.24);}return u;};
function e4b(t,a,b){sfS(t,'sfN',{st:'eeeeeh-',lamp:.9,sw:.04*Math.sin(t*2),mid:false});const h=tapT(t,K1),g=w.pt[5].position;spoon(5,.75,lerp(.16,-.52,1-Math.pow(1-h,2)),.20,.072);for(const u of K1)burst(V(g.x+.12,g.y+.07,g.z-.10),t,u,6,'#fff0c0',{r:.24,s:.03,gl:1,k:2.4,d:.3,seed:4});
 kc([[a,[g.x+.54,g.y+.66,g.z+.58],[g.x+.02,g.y+.03,g.z],36],[b,[g.x+.46,g.y+.56,g.z+.50],[g.x+.02,g.y+.03,g.z],34,L1]],t,.03,t,.004,knE(t,K1)*.006);wist(t,V(g.x+.12,g.y+.06,g.z-.1),K1,{r:50,R:380,w:12,d:.6});slit(t,560,560);near(t,.5);}
function e4c(t,a,b){krS(t,{d:.16});const p=V(.12,.02,-2.6);P('rim',t,p,{f:.10,look:[.7,-.05],eyes:'wide',mouth:'wavy',brow:-1,browLift:1.3,armL:[-30,-480],armR:[30,-480],bL:1,bR:-1,y:cold(t)+jumpK(t,K1[4],18),d:{tint:'#8c8ad4',lt:[1,'rgba(255,180,90,.75)','rgba(8,6,50,.55)']}},1);kc([[a,[-.35,1.60,.0],[.12,1.55,-2.6],42],[b,[-.12,1.60,-.75],[.12,1.58,-2.6],38,L1]],t,-.05,t,.007);heart(t,1);near(t,.85);wist(t,[1100,800],K1,{r:60,R:700,w:14,d:.7});}
function e5(t,a,b){sfS(t,'sfM',{st:'eeeeec-'});P('rim',t,V(.95,.02,-.95),{f:-.3,look:[-.7,.6],eyes:'open',mouth:'flat',brow:-.4,browLift:.5,...walkA(two(t)*7,8)});kc([[a,[1.5,2.6,3.3],[0,1.05,.1],50],[b,[1.0,2.1,2.5],[-.12,1.05,-.1],47,L1]],t,-.03,t,.006);dust(t,12,V(0,2.0,.6),V(3,1.6,2.4));}
function e5b(t,a,b){sfS(t,'sfM',{st:'eeeeec-'});const g=w.pt[5].position,q=ss(a,a+.35,t);P('rim',t,V(-1.18,lerp(-1.0,-.42,q),PZ[0]-.05),{f:.2,look:[.4,.9],eyes:'wide',mouth:'o',brow:-.9,browLift:1.2,armL:[-60,-400],armR:[60,-400]},1);w.ch[5].visible=false;
 kc([[a,[.62,1.48,-.02],[g.x-.30,1.02,g.z],46],[b,[.36,1.34,-.10],[g.x-.30,1.02,g.z],43,L1]],t,.04,t,.005,shk(t,A(10,4),.02,.4));}
// ================= 5  the third night: she waits for it
function f1(t,a,b){ghaS(t,'dkG',{h:1.6,moon:5});const q=lin(a,b,t);P('rim',t,V(-2.0,.40,-1.95),{sit:'floor',f:.06,look:[.3*Math.sin(t*2.4),-.2],eyes:'wide',mouth:'flat',brow:-1,browLift:.8,armL:[-40,-420],armR:[40,-420],bL:1,bR:-1,y:cold(t)*.4,front:c=>{stroke2(c,()=>{c.beginPath();c.moveTo(-190,-60);c.quadraticCurveTo(-170,-400,-60,-408);c.quadraticCurveTo(0,-420,60,-408);c.quadraticCurveTo(170,-400,190,-60);c.closePath();},'#8a4a9c',10);hnd(c,-46,-404);hnd(c,46,-404);}},1);
 kc([[a,[-2.5,2.35,.35],[-2.0,1.35,-1.9],44],[b,[-2.2,2.05,-.25],[-2.0,1.38,-1.9],41,L1]],t,-.08+.05*q,t,.005);near(t,.8);}
// her place: in the gap of the brown door
const HP=V(3.52,.02,1.02);
const hideS=(t,l,o={})=>sfS(t,l,{pas:2.2,...o,hd:o.hd??.62});
function f2(t,a,b){hideS(t,'sfD',{lamp:0,st:'eeeeef-',moon:7,hd:lerp(1.25,.62,ss(A(12,1),A(12,3)+.1,t)),pas:6});[0,2,4].forEach(i=>w.ch[i].visible=false);const q=ss(a,A(12,2)+.1,t);P('rim',t,V(lerp(1.75,3.45,q),.02,lerp(.0,1.02,q)),{f:lerp(.6,-.25,ss(.7,1,q)),look:[lerp(.8,-.8,ss(.7,1,q)),0],eyes:'wide',mouth:'flat',brow:-1,browLift:.8,...(q<.95?walkA(two(t)*10,12):{armL:[-60,-430],bL:.8})},1);kc([[a,[-.9,1.9,-.6],[2.4,1.25,.8],50],[b,[-.2,1.65,-.2],[3.0,1.35,1.05],46,L1]],t,.04,t,.006);near(t,.75);}
function f3(t,a,b){clk2(t,a,b,[[[-1.2,1.35,3.3],[.05,.42,0],50],[[-.7,.95,2.5],[0,.40,0],46]],{r:.08,ck:2.6,c:[-1.6,1.2,1.4]});}
const DO=()=>A(13,3)-.05;// the back door starts to move
const bdA=t=>1.75*Math.pow(ss(DO(),A(14,0)+.5,t),.9);
const glS=(t,x)=>w.bGd(c=>{c.save();c.translate(x,520);c.scale(.62,.52);zill(c,{t,col:'#0a0c34'});c.restore();});
function f4(t,a,b){hideS(t,'sfB',{lamp:.0,st:'eeeeef-',bd:bdA(t),moon:3.2,blue:3+15*Math.min(1,bdA(t)),mid:false});for(let i=0;i<5;i++)w.ch[i].visible=false;glS(t,lerp(330,150,ss(a,DO(),t)));restore.push(()=>w.bGd());if(bdA(t)>.35)tall_(t,V(-3.75,.0,-.25),{s:.84,al:Math.min(1,(bdA(t)-.35)*2)});
 kc([[a,[.15,1.35,1.6],[-3.0,1.75,-.25],46],[b,[-.55,1.45,1.0],[-3.0,1.75,-.25],44,L1]],t,-.05,t,.005);near(t,.75);heart(t,.7);}
function f4b(t,a,b){hideS(t,'sfB',{lamp:0,st:'eeeeef-',bd:bdA(t),hd:.60,moon:4});P('rim',t,HP,{f:-.15,look:[-.9,0],eyes:'wide',mouth:'wavy',brow:-1,browLift:1.3,armL:[-66,-440],bL:.9,armR:[30,-480],bR:-1,y:cold(t)*.8,d:{tint:'#a4acf0'}},1);kc([[a,[1.35,1.70,.35],[3.4,1.52,1.0],42],[b,[1.95,1.66,.52],[3.45,1.54,1.0],40,L1]],t,.05,t,.006);near(t,.85);heart(t,1);}
function f5(t,a,b){const q=eo(lin(a+.02,b+.35,t));hideS(t,'sfB',{lamp:0,st:'eeeeef-',bd:1.75,moon:2.2,blue:20});flShadow(lerp(.4,4.6,q),{a:-1.22,w:1.15});kc([[a,[-1.55,.95,3.9],[-2.55,.45,.2],50],[b,[-1.70,.75,3.5],[-2.6,.70,.1],50,L1]],t,.05,t,.005);near(t,.7);heart(t,1);}
function f5b(t,a,b){hideS(t,'sfB',{lamp:0,st:'eeeeef-',bd:1.75,moon:2.2,blue:20});flShadow(4.6,{a:-1.22,w:1.15});const q=ss(a+.3,b+.1,t);tall_(t,V(lerp(-2.98,-2.55,q),.0,-.25),{s:.96,walk:q>.02&&q<.98?t*3.4:0,hd:.2});kc([[a,[-1.62,.55,3.2],[-2.95,1.55,-.25],50],[b,[-1.55,.42,2.5],[-2.75,1.85,-.25],52,L1]],t,.08,t,.006,shk(t,a+.04,.07,.6));near(t,.7);heart(t,1);}
// from behind her: it pulls out the sixth chair
const chP=t=>ss(A(15,0)+.05,A(15,1)+.45,t);
const lampOn=0;
function f6(t,a,b){hideS(t,'sfB',{lamp:0,st:'eeeeef-',bd:1.75,moon:4,blue:16,hd:.95,pas:.8});const g=w.ch[5],k=chP(t);g.position.x-=.52*k;g.rotation.y+=.10*Math.sin(k*20)*(1-k);const q=lin(a-.4,A(15,1),t);tall_(t,V(lerp(-2.6,-1.95,q),.0,lerp(-.25,-.55,q)),{s:.90,walk:q<1?t*3.2:0,reach:k,lean:.05*k});
 [2,4].forEach(i=>w.ch[i].visible=false);P('rim',t,V(3.70,-.12,1.62),{backv:1,armL:[-104,-430],bL:.6,y:cold(t)*.5,d:{tint:'#6a6cc0'}},1);kc([[a,[5.3,2.05,1.72],[-1.3,1.38,-.40],41],[b,[5.05,2.0,1.66],[-1.4,1.36,-.40],38,L1]],t,.03,t,.006);near(t,.6);heart(t,.8);}
function f7(t,a,b){hideS(t,'sfB',{lamp:0,st:'eeeeef-',bd:1.6,moon:4.5,blue:15});const q=ss(a,a+.35,t),h=tapT(t,[E(15)+.75,E(15)+1.35]);w.ch[5].position.x-=.10;[0,2,4].forEach(i=>w.ch[i].visible=false);shSit(t,{lean:.05,eat:.75*(1-ss(E(15)+.2,E(15)+.6,t))*ss(E(15)-.1,E(15)+.2,t),turn:.2},V(-1.14,lerp(.35,.04,q),PZ[0]));spoon(5,1.2,lerp(-.05,-.45,h),.20,.075);steam(t,5,1);
 kc([[a,[2.2,1.35,2.0],[-.75,1.60,-.3],52],[b,[1.75,1.35,1.6],[-.85,1.62,-.3],50,L1]],t,-.05,t,.006);wist(t,V(-.35,1.0,PZ[0]),[E(15)+.75,E(15)+1.35],{r:40,R:360,w:11,d:.6});near(t,.7);heart(t,.9);}
function f8(t,a,b){hideS(t,'sfB',{lamp:0,st:'eeeeef-',bd:1.6,hd:.45,moon:4});P('rim',t,HP,{f:-.12,look:[-.6,.0],eyes:'wide',mouth:'wavy',brow:-1,browLift:1.4,armL:[-22,-500],armR:[22,-500],bL:1,bR:-1,y:cold(t),d:{tint:'#9aa4ee'}},1);kc([[a,[2.35,1.62,.62],[3.5,1.60,1.02],39],[b,[2.55,1.62,.70],[3.5,1.61,1.02],35,L1]],t,-.07,t,.006);near(t,.95);heart(t,1);}
// ================= 6  grandmother
const JW=V(-.35,.02,2.55);
function g1(t,a,b){const on=ss(A(16,0)-.05,A(16,0)+.2,t);hideS(t,'sfN',{lamp:.9*on,st:'eeeeef-',bd:1.6,blue:12});const q=lin(a,b,t);shSit(t,{lean:.03,turn:-.2+.4*on},V(-1.14,.04,PZ[0]));P('jad',t,V(lerp(1.25,.25,q),.02,lerp(4.0,2.7,q)),{backv:1,...walkA(two(t)*7,6),armL:[-112,-372],armR:[112,-372]},1);kc([[a,[.9,2.35,7.0],[-.35,1.25,.4],46],[b,[.7,2.2,6.2],[-.4,1.30,.3],46,L1]],t,.02,t,.007,shk(t,a+.05,.05,.5));near(t,.65);}
function g1b(t,a,b){sfS(t,'sfN',{st:'eeeeef-',bd:1.6,blue:10});w.sfL[1].intensity=5;const p=V(.1,.02,2.9);P('jad',t,p,{f:-.05,look:[-.2,.5],eyes:'soft',mouth:'flat',brow:-.5,armL:[-108,-376],armR:[108,-376],front:c=>{pot2(c,0,-352,1.0);steam2(c,0,-436,t,1);hnd(c,-114,-384);hnd(c,114,-384);}},1);kc([[a,[-.25,1.15,5.3],[.1,1.20,2.9],42],[b,[-.15,1.45,4.9],[.1,1.42,2.9],42,L1]],t,.05,t,.006);near(t,.6);}
function g1c(t,a,b){sfS(t,'sfN',{st:'eeeeef-',bd:1.6,blue:10});w.sfL[1].intensity=5;const p=V(.1,.02,2.9);P('jad',t,p,{f:-.25,look:[-.6,.3],eyes:'soft',mouth:talkS(t,'smile'),brow:-.7,armL:[-34,-470],bL:.9},1);cl(t,a,b,vh(p,1.76),[-.42,-.02,1.9],[-.32,-.02,1.6],44,43,-.05,L1,.06);near(t,.7);}
const JB=V(-.62,.02,-1.30);
function g2(t,a,b){sfS(t,'sfN',{st:'eeeeef-',lamp:.95,bd:1.6,blue:12});steam(t,5,1.4);shSit(t,{lean:.05,turn:.5},V(-1.14,.04,PZ[0]));const s=Math.sin(t*5)*6;P('jad',t,JB.clone().add(V(.72,0,.1)),{f:-.3,look:[-.7,.3],eyes:'happy',mouth:talkS(t,'smile'),brow:-.5,lean:-.06,armL:[-128,-400+s],bL:.7,armR:[96,-372],front:c=>{pot2(c,70,-340,.62);hnd(c,128,-360);}},1);
 kc([[a,[.55,1.75,3.7],[-.52,1.50,-.7],49],[b,[.30,1.68,3.25],[-.52,1.52,-.7],48,L1]],t,-.02,t,.006);near(t,.6);}
function g3(t,a,b){hideS(t,'sfN',{st:'eeeeef-',lamp:.9,bd:1.6,blue:6,hd:.80,pas:5});P('rim',t,HP,{f:-.10,look:[-.4,0],eyes:'wide',mouth:'o',brow:-1,browLift:1.6,armL:[-92,-500],armR:[92,-500],bL:.8,bR:-.8,y:jumpK(t,a+.04,46)+cold(t),squash:.12*Math.max(0,spring(t,a+.05,18,6))},1);kc([[a,[1.5,1.72,.45],[3.45,1.56,1.02],40],[a+.22,[2.15,1.66,.58],[3.45,1.58,1.02],37,eo],[b,[2.25,1.66,.62],[3.45,1.59,1.02],36,L1]],t,.06,t,.006,shk(t,a+.05,.05,.5));near(t,.8);speed(t,14,'rgba(200,210,255,.35)');}
function g4(t,a,b){const h=A(19,1)+.06,q=ss(h-.05,h+.09,t);sfS(t,'sfN',{st:'eeeeef-',lamp:lerp(.9,.45,q),fk:t>h&&t<h+.35&&Math.floor(t*30)%3===0?1:0,sw:.12*wob(t,h,8,1.5),bd:1.6,blue:14,mid:false});shSit(t,{lean:lerp(.05,.12,q),turn:lerp(-.9,1.0,q),gl:q*(t<h+.9?1:.6),sp:q<.5?1:0},V(-1.14,.04,PZ[0]));
 kc([[a,[1.65,1.55,1.5],[-.95,1.85,-.27],48],[h,[1.45,1.60,1.35],[-1.0,1.90,-.27],47],[h+.14,[.55,2.05,.65],[-1.02,2.42,-.27],42,eo],[b,[.40,2.10,.52],[-1.02,2.46,-.27],41,L1]],t,.05+.05*q,t,.006,shk(t,h,.10,.7));near(t,.75);heart(t,1);}
function g5(t,a,b){const q=lin(a,b-.15,t);sfS(t,'sfN',{st:'eeeeeh-',lamp:.75,sw:.10*Math.sin(t*4),bd:1.7,blue:18});w.ch[3].visible=w.ch[1].visible=false;const g=w.ch[5],k=ss(a,a+.30,t);g.position.set(-1.35,.0,-.05);g.rotation.set(-1.5*k,Math.PI/2,0,'YXZ');g.position.y=.10*k;tall_(t,V(lerp(-1.7,-4.2,q),.0,-.30),{s:.90,fl:-1,walk:t*13,lean:.12,hd:.4});flShadow(lerp(3.6,.6,q));
 kc([[a,[.75,1.75,2.9],[-1.7,1.05,-.2],52],[b,[.15,1.70,2.4],[-2.3,1.15,-.25],50,L1]],t,-.06,t,.012,shk(t,a+.28,.05,.4));near(t,.55);speed(t,12,'rgba(160,180,255,.3)');}
function g6(t,a,b){const d=t-a;sfS(t,'sfN',{st:'eeeeeh-',lamp:.8,bd:1.5+.22*Math.sin(d*4.2)*Math.exp(-.7*d),blue:12});const g=w.ch[5];g.position.set(-1.35,.10,-.05);g.rotation.set(-1.5,Math.PI/2,0,'YXZ');spoon(5,1.2,.05+.34*Math.sin(d*13)*Math.exp(-1.1*d),.205,.075);P('jad',t,V(.18,.02,-1.15),{f:.18,look:[.9,0],eyes:'wide',mouth:'flat',brow:-1,browLift:.6,armR:[96,-372],armL:[-90,-330],front:c=>{pot2(c,70,-340,.62);hnd(c,128,-360);}},1);
 kc([[a,[-.35,1.55,2.4],[-.32,1.15,-.6],50],[b,[-.10,1.60,2.0],[-.05,1.40,-.8],47,io]],t,.03,t,.006);near(t,.7);}
// ================= 7  in the morning she tells it all
const JCH=V(CH[0],.10,-1.78),RT_=V(.28,.02,-.75);
function h1(t,a,b){salaS(t);const s=Math.sin(two(t)*8);P('jad',t,JCH,{sit:'box',f:-.25,look:[-.6,.3],eyes:'open',mouth:'flat',brow:-.3,armL:[-60,-330],armR:[60,-330]});P('rim',t,RT_,{f:.35,look:[.7,-.1],eyes:'wide',mouth:s>.2?'ah':s>-.4?'o':'wavy',brow:-1,browLift:1,armL:[-120,-500-s*50],armR:[120,-510+s*50],bL:.6,bR:-.6,y:-Math.abs(s)*8},1);
 kc([[a,[-.5,2.3,4.4],[.85,1.30,-1.2],48],[b,[.05,2.05,3.5],[.88,1.36,-1.2],46,L1]],t,.03,t,.006);dust(t,10,V(.5,2.2,-.8),V(3,2,2));}
function h2(t,a,b){salaS(t);const q=ss(A(21,1),A(21,2)+.3,t),e=ss(A(21,3)-.1,A(21,4),t);P('jad',t,JCH,{sit:'box',f:lerp(-.25,.02,q),look:[lerp(-.6,.1,q),lerp(.1,.9,q)*(1-e)],eyes:q>.8&&e<.3?'closed':'soft',mouth:e>.4?talkS(t,'sad'):'sad',brow:-1,browLift:.3,hy:14*q*(1-e),armL:[-30,-350],armR:[30,-350],bL:1,bR:-1},1);cl(t,a,b,V(JCH.x,1.56,JCH.z),[-.6,.12,2.9],[-.38,.04,2.05],44,42,.03,L1,.0);near(t,.35+.25*q);}
// the black one again; and then the light finds him
const RV=()=>A(22,1)-.06;
function h3(t,a,b){const h=RV(),q=ss(h,h+.40,t),on=t>h;sfS(t,on?'sfW':'sfB',{st:'eeeeeh-',lamp:lerp(0,1.1,q),bd:1.5,blue:lerp(14,3,q),moon:lerp(4,0,q),mid:true});const p=V(-1.12,.06,PZ[0]);
 w.ch[5].visible=false;if(q<1){const m=shSit(t,{lean:.04,turn:.4,gl:.8*(1-q)},p);m.m.material.opacity=1-q*q;m.m.scale.setScalar(lerp(1,.72,q));restore.push(()=>m.m.scale.setScalar(1));}if(q>0){const m=P('sal',t,p,{...SIT,f:.18,look:[.35,.35],eyes:blink(two(t),.6)?'closed':'soft',mouth:'sad',brow:-.9,browLift:.3,armR:[76,-372],bR:-.7,front:c=>{ln(c,[[76,-372],[108,-420]],7);hnd(c,76,-372);}},1);m.m.material.opacity=q;}
 burst(V(-1.1,1.6,PZ[0]+.2),t,h,18,'#ffcf80',{r:1.4,s:.12,gl:1,k:1.6,d:.7});steam(t,5,.6);
 kc([[a,[1.6,1.55,2.5],[-.80,1.75,-.27],49],[h,[1.2,1.55,2.1],[-.90,1.70,-.27],48],[b,[.30,1.50,1.35],[-1.0,1.52,-.27],42,L1]],t,.02,t,.005,shk(t,h,.03,.4));near(t,lerp(.8,.3,q));white(t,h,.28,.35);}
// his room: two cushions, one of them empty
function h4(t,a,b){bytS(t);P('sal',t,V(-.75,.14,-1.02),{sit:'floor',f:.22,look:[.7,-.5],eyes:blink(two(t),.3)?'closed':'soft',mouth:'sad',brow:-1,browLift:.3,armL:[-50,-320],armR:[54,-320],y:3*Math.sin(t*1.6)});kc([[a,[-1.0,2.0,3.5],[-.12,1.32,-1.4],50],[b,[-.7,1.95,3.2],[.05,1.42,-1.5],49,L1]],t,.03,t,.005);dust(t,14,V(0,1.8,-.6),V(3,2,2),{col:'#c8d0ff',a:.5});near(t,.55);}
function h4a(t,a,b){bytS(t);kc([[a,[.35,1.95,.6],[.85,2.35,-2.3],40],[b,[.62,2.15,-.25],[.85,2.38,-2.3],38,L1]],t,-.03,t,.004);dust(t,8,V(.8,2.2,-1.2),V(1.4,1.4,1),{col:'#ffe0b0',a:.6});near(t,.5);}
const SPJ=V(SX,.10,SZ);
function h4b(t,a,b){jidS(t,'jid',{});const n=Math.sin(two(t)*9);P('sal',t,SPJ,{sit:'box',f:lerp(.3,-.1,ss(a+.3,a+.7,t)),look:[.2,.6],eyes:'closed',mouth:'smile',brow:-.9,head:.05*n,armL:[-30,-352],bL:1,armR:[124,-470+8*n],bR:-.5},1);P('sd',t,V(-1.42,.02,35.5),{f:.45,look:[.8,.1],eyes:'soft',mouth:'o',armR:[140,-420],armL:[-84,-300],front:c=>{plate2(c,146,-440,.62,{food:1});hnd(c,120,-430);}});kc([[a,[.0,1.75,31.6],[-2.45,1.30,36.4],45],[b,[-.25,1.65,32.0],[-2.5,1.32,36.4],44,L1]],t,.02,t,.006);}
// two of them know: a plate every night
function h5(t,a,b){sfS(t,'sfN',{st:'eeeeef-',lamp:1.1,sw:.0});w.sfL[1].intensity=6;const q=ss(A(24,2)-.1,A(24,3)+.1,t);const g=w.pt[5];g.position.y+=.34*(1-q);g.position.x+=.10*(1-q);steam(t,5,1.3);P('mom',t,V(.36,.02,-1.30),{f:-.15,look:[-.4,.7],eyes:'soft',mouth:'smile',brow:-.6,armL:[-120,lerp(-440,-330,q)],bL:.6});P('jad',t,V(-1.02,.02,-1.10),{f:.35,look:[.5,.6],eyes:'happy',mouth:'smile',brow:-.5,armR:[118,lerp(-430,-330,q)],bR:-.6},1);w.ch[3].visible=w.ch[5].visible=false;
 kc([[a,[.35,2.1,3.5],[-.34,1.32,-.5],48],[b,[.10,1.95,2.9],[-.34,1.32,-.5],48,L1]],t,-.03,t,.006);near(t,.5);}
function h6(t,a,b){abwS(t,'lanN',{n:1,x:-1});w.dr[1].rotation.y=-1.05;const q=lin(a-.1,b+.3,t);P('sal',t,V(lerp(1.9,-.55,q),.02,lerp(1.9,1.35,q)),{f:-.4,look:[-.7,0],eyes:'open',mouth:'flat',brow:-.8,...walkA(two(t)*6,10),lean:-.05,d:{tint:'#aeb4e8'}});kc([[a,[2.6,3.4,9.2],[-.6,1.7,.6],46],[b,[1.4,2.5,7.6],[-1.2,1.6,.6],45,L1]],t,-.03,t,.007);near(t,.65);}
function h6b(t,a,b){abwS(t,'lanN',{n:1,x:-1});w.dr[1].rotation.y=-1.05;const s=t<A(25,7)?-1:1;P('sal',t,V(-1.25,.10,.95),{f:.45*s,look:[.9*s,0],eyes:'open',mouth:'wavy',brow:-1,browLift:.4,armL:[-34,-470],bL:.9,d:{tint:'#d8c4c8'}},1);cl(t,a,b,V(-1.25,1.92,.95),[.55,.0,2.4],[.38,-.02,2.0],44,42,.04,L1,-.02);near(t,.7);}
// ================= 8  him
function i1(t,a,b){salaS(t);const q=ss(a+.2,A(26,1),t);P('rim',t,RT_,{f:.10,look:[.2,.5],eyes:q>.9&&Math.sin(t*3)<.2?'closed':'soft',mouth:'sad',brow:-1,browLift:.5,armL:[-26,-452],armR:[26,-452],bL:1,bR:-1,onHead:tr(t,q)},1);cl(t,a,b,V(RT_.x,1.62,RT_.z),[-.30,.04,2.1],[-.14,.0,1.55],43,41,-.03,L1,-.06);near(t,.4);}
function i2(t,a,b){jidS(t,'jid',{cane:[-3.72,35.75],ext:12});P('sal',t,SPJ,{sit:'box',f:.15,look:[.4,.1],eyes:blink(two(t))?'closed':'soft',mouth:'smile',brow:-.5});kc([[a,[2.3,3.2,27.6],[-1.9,1.6,38],52],[b,[.6,2.0,30.8],[-2.7,1.40,37.6],48,L1]],t,.02,t,.006);}
function i2b(t,a,b){jidS(t,'jid',{});const s=Math.sin(two(t)*11);P('sal',t,SPJ,{sit:'box',f:.25,look:[.5,.1],eyes:'happy',mouth:'smile',brow:-.5,armR:[118,-560+14*s],bR:-.4},1);const q=lin(a-.2,b+.4,t);P('akh',t,V(-1.55,.02,lerp(37.4,35.4,q)),{f:-.35,look:[-.7,0],eyes:'happy',mouth:'laugh',...walkA(two(t)*9,14),armL:[-126,-540-14*s],bL:.4});P('rim',t,V(-1.05,.02,lerp(38.1,36.1,q)),{f:-.35,look:[-.7,0],eyes:'happy',mouth:'smile',...walkA(two(t)*9+2,12)});
 kc([[a,[.75,1.75,31.2],[-2.3,1.30,36.7],47],[b,[.35,1.65,31.7],[-2.4,1.33,36.7],46,L1]],t,-.02,t,.006);}
function i3(t,a,b){jidS(t,'evC',{});P('sal',t,SPJ,{sit:'box',f:.04,look:[0,.8],eyes:blink(two(t),1)?'closed':'soft',mouth:'sad',brow:-1,browLift:.4,head:.05,hy:10,armL:[-26,-344],armR:[30,-350],bL:1,bR:-1,y:3*Math.sin(t*1.7)},1);cl(t,a,b,V(SX+.02,1.52,SZ),[1.15,.12,-2.5],[.95,.08,-2.1],43,42,.03,L1,-.05);near(t,.6);dust(t,10,V(SX,1.6,35.6),V(3,1.5,2),{col:'#ffcfa0',a:.4});}
function i3b(t,a,b){jidS(t,'evC',{ext:14});P('sal',t,SPJ,{sit:'box',f:.04,look:[0,.8],eyes:'closed',mouth:'sad',brow:-1,head:.05,hy:10,armL:[-26,-344],armR:[30,-350],bL:1,bR:-1});kc([[a,[-1.6,2.0,31.4],[-3.1,1.3,36.8],46],[b,[.8,5.2,25.2],[-2.6,1.5,37.2],48,io]],t,-.03,t,.005);near(t,.7);}
// ================= 9  she knocks
const kd3=()=>[A(29,1),A(29,1)+.22,A(29,1)+.44];
function j1(t,a,b){abwS(t,'aft',{x:-1.8});const k=hitE(t,kd3());P('rim',t,V(-1.72,.10,1.35),{backv:1,armR:[92-20*k,-520+10*k],bR:-.6,armL:[-92,-300],y:-10*k},1);rings(V(-1.75,1.85,.3),t,{T:kd3(),r:110,w:11});kc([[a,[1.0,2.3,6.4],[-1.8,1.6,.3],46],[b,[.1,1.95,5.0],[-1.9,1.62,.3],45,L1]],t,.03,t,.006,k*.010);}
const DR1=V(-1.98,.18,.30);
function j1b(t,a,b){abwS(t,'aft',{x:-1.8});const q=ss(a+.05,a+.45,t);w.dr[1].rotation.y=-1.75*q;P('sal',t,DR1,{f:.10,look:[.3,.6],eyes:'open',mouth:'o',brow:-.6,browLift:.9,armL:[-88,-310],armR:[88,-310]},1);P('rim',t,V(-.92,.02,1.2),{backv:1,f:-.2});kc([[a,[-1.35,1.95,6.3],[-1.55,1.60,.3],42],[b,[-1.45,1.9,5.6],[-1.58,1.62,.3],41,L1]],t,-.03,t,.006);}
function j2(t,a,b){abwS(t,'aft',{x:-1.8});w.dr[1].rotation.y=-1.75;const p=V(-.95,.10,1.5);const c5=t>A(30,6)-.1;P('rim',t,p,{f:-.18,look:[-.5,-.6],eyes:'happy',mouth:talkS(t,'smile'),brow:-.4,browLift:.6,armR:c5?[150,-480]:[40,-430],bR:c5?-.4:-.9,armL:c5?[-150,-480]:[-90,-310],bL:c5?.4:.8},1);cl(t,a,b,vh(p,1.52),[.35,.05,2.75],[.22,.0,2.3],45,44,.03,L1,.20);}
function j3(t,a,b){abwS(t,'aft',{x:-1.8});w.dr[1].rotation.y=-1.75;const q=ss(a+.25,a+.6,t);P('sal',t,DR1,{f:.12,look:[.3,.6],eyes:q>.6?'closed':'soft',mouth:lerp(-.2,1.0,q),brow:-1,browLift:.7,armL:[-30,-440],bL:1,onHead:tr(t,q)},1);cl(t,a,b,vh(DR1,1.90),[.35,.0,2.6],[.22,-.02,1.95],42,40,-.03,L1,-.05);dust(t,10,V(-1.9,1.9,1.0),V(2,1.6,1),{col:'#ffe6a8'});}
// ================= 10  the best supper
const LG=[0,1.3,2.4,3.1,4.2,5];
const SAK=()=>V(-1.0,.06,PZ[0]);
const warm=(t,o={})=>{sfS(t,'sfW',{st:'ffffff-',sw:.02*Math.sin(t*1.5),...o});w.sfL[0].color.set('#ffc070');for(let i=0;i<6;i++)steam(t,i,.7);dust(t,16,V(0,2.3,.8),V(3,1.6,3),{col:'#ffe0a0',a:.8});};
const lap=(t,o={})=>{P('sal',t,CP_(5),{...SIT,f:.16,...laughA(t,1),look:[.3,.2],armL:[-84,-352],armR:[84,-352],...(o.sal||{})});P('akh',t,V(CT_[5][0]+.46,.40,CT_[5][1]+.16),{sit:'box',s:.56,f:-.12,...laughA(t,3),armL:[-88,-400],armR:[88,-400],bL:.5,bR:-.5,...(o.akh||{})},o.hi||0);};
const table6=(t,o={})=>{lap(t,o);for(const[n,i,k,f,j]of[['mom',2,0,-.3,0],['dad',1,0,.3,2],['rim',0,.12,-.3,4],['jad',4,.02,-.3,5]])if(o[n]!==0)P(n,t,CP_(i,k).clone().add(n==='jad'?V(-.36,.20,0):n==='mom'?V(.06,.06,0):V(0,0,0)),{...SIT,f,look:[f>0?.5:-.5,.1],...laughA(t,j),...(o[n]||{})});};
function k1(t,a,b){warm(t);table6(t,{sal:{eyes:'soft',mouth:'smile',y:0,head:0,lean:0},rim:{armL:[-20,-470],armR:[20,-470]},akh:{al:1}});kc([[a,[2.2,3.7,7.0],[-.05,1.05,.5],50],[b,[1.9,3.4,6.4],[-.08,1.08,.45],49,L1]],t,.03,t,.006);}
function k2(t,a,b){warm(t);const s=Math.sin(two(t)*13);P('sal',t,V(-.62,.06,2.2),{...SIT,f:.22,...laughA(t,1),look:[.5,0],armL:[-60,-338],armR:[20,-392],bR:-1},1);P('dad',t,V(.42,.06,2.2),{...SIT,f:-.25,...laughA(t,3),look:[-.5,0],armL:[-128,-446+s*8],bL:.5,armR:[70,-338]});w.ch[0].visible=w.ch[1].visible=false;kc([[a,[.5,1.65,6.4],[-.1,1.40,2.2],45],[b,[.15,1.56,5.85],[-.1,1.42,2.2],44,L1]],t,-.04,t,.007);}
function k3(t,a,b){warm(t);const s=Math.sin(two(t)*12);P('sal',t,V(-.06,.12,2.2),{...SIT,f:.22,...laughA(t,1),look:[.5,.4],armL:[-60,-360],armR:[128,-392],bL:.8,bR:-.5});P('akh',t,V(.10,.34,2.36),{sit:'box',s:.56,f:-.06,front:c=>{ln(c,[[-128,-300],[-60,-232],[34,-226]],20);hnd(c,40,-226);},...laughA(t,2),armL:[-128,-520-s*16],armR:[128,-520+s*16],bL:.4,bR:-.4},1);w.ch[0].visible=w.ch[1].visible=false;kc([[a,[.55,1.50,5.3],[.0,1.30,2.2],44],[b,[.22,1.50,4.75],[.0,1.34,2.2],43,L1]],t,.04,t,.007);}
function k4(t,a,b){warm(t);const q=lin(A(33,1),A(33,5),t),lv=.7+1.5*q,s=Math.sin(two(t)*10)*10;P('sal',t,V(-.62,.06,2.2),{...SIT,f:.15,look:[.2,.8],eyes:t>A(33,5)-.1?'happy':'wide',mouth:t>A(33,5)-.1?'laugh':'o',brow:-.4,browLift:1,armL:[-92,-360],armR:t>A(33,5)-.15?[120,-500]:[92,-360],bR:-.5,front:c=>{plate2(c,0,-352,.92,{food:lv});hnd(c,-94,-364);}},1);P('jad',t,V(.62,.02,2.15),{f:-.3,look:[-.6,.4],eyes:'happy',mouth:'laugh',armL:[-138,-452+s],bL:.6,armR:[70,-352],front:c=>{pot2(c,70,-330,.55);ln(c,[[-138,-452+s],[-186,-418+s]],9);c.beginPath();c.ellipse(-192,-412+s,24,13,-.2,0,TAU);c.fillStyle='#e6ebf5';c.fill();c.lineWidth=6;c.strokeStyle=INK;c.stroke();hnd(c,-138,-452+s);}});w.ch[0].visible=w.ch[1].visible=false;
 kc([[a,[-.35,1.60,6.4],[.0,1.42,2.2],45],[b,[-.15,1.55,5.9],[.0,1.44,2.2],44,L1]],t,.03,t,.006);}
function k5(t,a,b){warm(t,{top:1});kc([[a,[.0,4.2,1.7],[0,.9,.52],48],[b,[.12,3.75,1.35],[0,.9,.52],47,L1]],t,-.14+.06*lin(a,b,t),t,.004);num(t,'٦',A(34,1)-.02,b+.02,540,960,520);}
function k5b(t,a,b){warm(t);table6(t,{});kc([[a,[-.35,4.15,7.3],[0,1.35,.6],48],[b,[-.05,3.95,6.8],[0,1.38,.6],47,L1]],t,-.03,t,.006);num(t,'٦',A(34,3)-.05,b+.02,540,270,400);}
function k6(t,a,b){warm(t);const p=V(.35,.12,2.4);P('sal',t,V(-.75,.06,.9),{...SIT,f:.2,...laughA(t,1)});P('akh',t,V(-.36,.42,1.02),{sit:'box',s:.56,f:-.1,...laughA(t,3)});P('rim',t,p,{...SIT,f:-.05,look:[-.2,0],eyes:'happy',mouth:'smile',brow:-.4,armL:[-28,-470],armR:[28,-470],bL:1,bR:-1},1);w.ch[0].visible=w.ch[1].visible=false;cl(t,a,b,vh(p,1.28),[-.22,.06,2.5],[-.14,.02,2.0],44,42,.03,L1,.02);dof(2.1,.6,.7);}
// everybody laughs. the camera leaves them, and the lamp goes out
function k7(t,a,b){const c0=b-.30;warm(t);table6(t,{});kc([[a,[.55,1.75,5.3],[0,1.25,.6],50],[b,[.9,3.0,7.4],[0,1.20,.6],50,L1]],t,.02,t,.006);}
// ================= 11  two in the morning again
function l1(t,a,b){ghaS(t,'dkG',{h:2.0,moon:4});const p=V(-1.95,.40,-1.90);P('rim',t,p,{sit:'floor',f:.0,look:[.0,-.1],eyes:t<a+.12?'closed':'wide',mouth:'flat',brow:-1,browLift:.9,armL:[-46,-392],armR:[46,-392],bL:1,bR:-1,y:cold(t)*.3},1);cl(t,a,b,V(p.x,1.48,p.z),[.10,.10,1.75],[.06,.06,1.35],42,40,.0,L1,-.02);near(t,.95);}
function l1b(t,a,b){clk2(t,a,b,[[[.05,.45,2.1],[0,.42,0],48],[[.0,.42,2.9],[0,.40,0],48]],{r:.0,c:[.3,-1.7,1.6],ck:2.0});}
function l2(t,a,b){krS(t,{d:.22});const q=lin(a,b,t);P('rim',t,V(-.05,.02,lerp(.9,.4,q)),{backv:1,y:cold(t)*.4,armL:[-100,-430],bL:.6,d:{tint:'#8a84cc',lt:[1,'rgba(255,190,100,.34)','rgba(10,8,56,.55)']}},1);kc([[a,[.55,.38,3.6],[.12,1.45,-3.2],52],[b,[.42,.55,2.9],[.16,1.42,-3.4],51,L1]],t,.07,t,.006);near(t,.75);}
function l3(t,a,b){krS(t,{d:.20});const h=knE(t,K2);kc([[a,[.42,.80,-1.6],[.55,1.35,-4],44],[b,[.60,1.10,-2.5],[.58,1.36,-4],40,L1]],t,-.06,t,.005,h*.012);w.kdS.material.color.set('#ffd080').multiplyScalar(1.4+1.2*h);wist(t,V(.62,1.35,-3.9),K2,{r:30,R:470,w:13,d:.7});near(t,.85);}
function l3b(t,a,b){const p=V(-1.95,.02,-1.0);krS(t,{d:.18});const q=V(-.28,.02,-2.0);P('rim',t,q,{f:.22,look:[.8,-.1],eyes:'wide',mouth:'wavy',brow:-1,browLift:1.4,armL:[-22,-496],armR:[22,-496],bL:1,bR:-1,y:cold(t)+jumpK(t,K2[4],22)+jumpK(t,K2[5],22),d:{tint:'#8c8ad4',lt:[1,'rgba(255,180,90,.72)','rgba(8,6,50,.55)']}},1);kc([[a,[.55,1.70,.15],[-.24,1.56,-2.0],42],[b,[.22,1.66,-.45],[-.26,1.58,-2.0],38,L1]],t,.06,t,.006);heart(t,1);near(t,.9);wist(t,[1120,760],K2,{r:60,R:720,w:14,d:.7});}
function l4(t,a,b){drjS(t,{h:2.05,moon:5});const q=lin(a-.2,b+.2,t),[sh,sd,z0]=STP,k=lerp(6.4,3.4,q);P('rim',t,V(-.12,k*sh+.02,z0-(k-.4)*sd),{f:.05,look:[.2,.7],eyes:'wide',mouth:'flat',brow:-1,browLift:1,...walkA(two(t)*5,6),armL:[-124,-452],bL:.5,y:cold(t)*.4,d:{tint:'#a8aeea'}},1);over.push(c=>{const g=c.createLinearGradient(0,HH,0,HH*.55);g.addColorStop(0,'rgba(255,160,70,.34)');g.addColorStop(1,'rgba(255,160,70,0)');c.fillStyle=g;c.fillRect(0,0,W,HH);});
 kc([[a,[.85,.75,2.9],[-.1,2.05,-1.8],50],[b,[.6,.95,2.4],[-.1,1.85,-1.6],49,L1]],t,-.05,t,.006);near(t,.8);heart(t,.7);}
const fin=(t,o={})=>sfS(t,'sfN',{st:'ffffffh',lamp:.95,mid:false,sw:.05*Math.sin(t*1.9),moon:2,...o});
const allSteam=t=>{for(let i=0;i<6;i++)steam(t,i,.8);};
function l5(t,a,b){const d=ss(a+.1,b-.1,t);fin(t,{hd:lerp(.12,1.25,d),pas:.8});allSteam(t);w.ch[0].visible=w.ch[2].visible=false;P('rim',t,V(3.70,-.14,1.74),{backv:1,armL:[-120,-440],bL:.5,y:cold(t)*.4,d:{tint:'#6a62ae'}},1);kc([[a,[5.35,2.2,1.12],[.3,1.0,.62],44],[b,[5.05,2.12,1.10],[.2,.98,.55],42,L1]],t,.02,t,.006);near(t,.7);heart(t,.7);}
function l5b(t,a,b){fin(t,{bd:.22,blue:4});allSteam(t);kc([[a,[-1.9,2.7,4.4],[.05,.95,.35],50],[b,[-1.35,2.35,3.7],[.05,.95,.30],48,L1]],t,.06,t,.005);near(t,.75);}
const RF=V(.0,.02,2.95);
function l6(t,a,b){fin(t,{bw:1});P('rim',t,RF,{f:lerp(-.2,.2,ss(a,b,t)),look:[Math.sin(t*6)*.8,.8],eyes:'wide',mouth:'flat',brow:-1,browLift:1.2,armL:[-60,-430],bL:.9,armR:[70,-470],bR:-.8,y:cold(t)*.5},1);kc([[a,[-.35,1.05,.6],[0,1.45,2.95],52],[b,[.10,1.12,1.0],[0,1.48,2.95],50,L1]],t,-.04,t,.006);near(t,.8);}
// one to six, each from somewhere else, and then the seventh
const CAMN=[[[.62,.38,.52],38,.10],[[-.10,.80,.12],40,-.22],[[.70,.22,-.10],36,.05],[[-.66,.46,.30],38,.12],[[.20,.62,.60],38,-.10],[[-.62,.30,-.30],37,.14]];
const NM='١٢٣٤٥٦٧';
const cnt=i=>function(t,a,b){fin(t,{fk:0});steam(t,i,1.6);const g=w.pt[i].position,[d,f,r]=CAMN[i],q=lin(a,b,t),k=lerp(1.12,.92,q);kc([[a,[g.x+d[0]*1.12,g.y+d[1]*1.12,g.z+d[2]*1.12],[g.x,g.y+.04,g.z],f],[b,[g.x+d[0]*.92,g.y+d[1]*.92,g.z+d[2]*.92],[g.x,g.y+.04,g.z],f,L1]],t,r,t,.004);near(t,.65);num(t,NM[i],A(42,i)-.02,b+.02,540,420,440,'#fff2d8');};
const l71=cnt(0),l72=cnt(1),l73=cnt(2),l74=cnt(3),l75=cnt(4),l76=cnt(5);
const swg=t=>{const h=A(43,0);return .20*Math.sin((t-h)*7.2);};
const sp7=(t,k=1)=>spoon(6,.9,.02+swg(t)*k,.205,.074);
function l8(t,a,b){const h=A(43,0)-.02;fin(t,{fk:t>h&&t<h+.5&&Math.floor(t*30)%4<2?.9:0,sw:.14*wob(t,h,7,1.2),lamp:.85});sp7(t,1);const g=w.pt[6].position;kc([[a,[g.x+.75,g.y+.75,g.z+1.35],[g.x,g.y+.05,g.z],44],[h+.16,[g.x+.22,g.y+.42,g.z+.62],[g.x,g.y+.03,g.z],40,eo],[b,[g.x+.17,g.y+.38,g.z+.54],[g.x,g.y+.03,g.z],39,L1]],t,.04,t,.005,shk(t,h,.14,.8));near(t,.8);heart(t,1);
 over.push(c=>{const p=POP(t,h,.16)*(1-ss(b-.06,b,t));if(p<=0)return;c.save();c.translate(540+(t<h+.5?Math.sin(t*90)*14*Math.exp(-6*(t-h)):0),470);c.scale(p,p);c.font='900 820px Cairo';c.textAlign='center';c.lineJoin='round';c.lineWidth=120;c.strokeStyle='#14060c';c.strokeText('٧',0,270);c.shadowColor='#ff2a2a';c.shadowBlur=90;c.fillStyle='#ff4a3c';c.fillText('٧',0,270);c.restore();});}
function l8b(t,a,b){fin(t,{bw:1,lamp:.8,sw:.08*Math.sin(t*2.4)});P('rim',t,RF,{f:0,look:[0,.55],eyes:'wide',mouth:'o',brow:-1,browLift:1.6,armL:[-26,-506],armR:[26,-506],bL:1,bR:-1,y:cold(t)},1);cl(t,a,b,V(0,1.58,2.95),[.12,-.05,-1.75],[.06,-.05,-1.30],42,38,.05,L1,-.02);near(t,.92);heart(t,1);}
function l9(t,a,b){fin(t,{lamp:.9});sp7(t,.7);const g=w.pt[6].position;kc([[a,[g.x-.60,g.y+.50,g.z+.75],[g.x,g.y+.02,g.z],42],[b,[g.x-.42,g.y+.38,g.z+.52],[g.x,g.y+.03,g.z],40,L1]],t,-.10,t,.004);near(t,.75);heart(t,.7);}
function l9b(t,a,b){fin(t,{lamp:.9});sp7(t,.8);const g=w.pt[6].position;kc([[a,[g.x+.02,g.y+.62,g.z+.16],[g.x,g.y,g.z],36],[b,[g.x+.01,g.y+.50,g.z+.10],[g.x,g.y,g.z],34,L1]],t,.22,t,.003);near(t,.75);}
// the spoon, still going
const CLK=()=>{const o=[],h=A(43,0);for(let n=0;n<60;n++){const u=h+(1.5*Math.PI+n*2*Math.PI)/7.2;if(u>S(45)-.3&&u<BLACK-.2)o.push(u);}return o;};
function l10(t,a,b){fin(t,{lamp:.85});sp7(t,1.15);const g=w.pt[6].position;kc([[a,[g.x+.46,g.y+.10,g.z+.36],[g.x+.09,g.y+.07,g.z-.05],38],[b,[g.x+.38,g.y+.09,g.z+.26],[g.x+.10,g.y+.07,g.z-.06],35,L1]],t,.05,t,.003);wist(t,V(g.x+.12,g.y+.07,g.z-.14),CLK(),{r:40,R:320,w:9,d:.7,k:.8});near(t,.8);heart(t,.8);}
// and the chair in front of it: nobody. it moves
function l11(t,a,b){const h=E(45)+.75,q=ss(h,h+.50,t);fin(t,{lamp:.75,sw:.10*Math.sin(t*2.1),fk:t>h&&t<h+.4&&Math.floor(t*30)%4===1?.8:0});sp7(t,.9);const g=w.ch[6];g.position.z-=.24*q;g.rotation.y=.42*q+(q>0&&q<1?.03*Math.sin(t*70):0);const pg=w.pt[6].position;
 kc([[a,[-.42,1.55,1.65],[0,1.10,-1.2],46],[b,[-.20,1.42,.75],[0,1.12,-1.3],46,L1]],t,.04,t,.005,shk(t,h,.05,.6));near(t,.88);heart(t,1);}
// mother
const MF=V(.52,.02,3.95);
function l12(t,a,b){const q=ss(A(46,1)-.15,A(46,1)+.25,t);fin(t,{bw:1,lamp:.9});P('mom',t,MF,{f:-.12,look:[-.3,.2],eyes:'half',mouth:'flat',brow:.1,d:{tint:mixT('#0a0a26','#cdb8c4',q)}});P('rim',t,V(-.18,.02,2.85),{f:.02,look:[0,.4],eyes:'wide',mouth:'wavy',brow:-1,browLift:1.4,armL:[-26,-500],armR:[26,-500],bL:1,bR:-1,y:cold(t)+jumpK(t,A(46,1),36)},1);
 kc([[a,[-.15,1.35,-.45],[.05,1.55,2.9],46],[b,[-.05,1.42,.25],[.08,1.62,2.9],45,L1]],t,.03,t,.005,shk(t,A(46,1),.05,.4));near(t,.85);}
function l13(t,a,b){fin(t,{bw:1,lamp:1});P('mom',t,MF,{f:-.05,look:[-.1,.2],eyes:Math.sin(t*3.1)>.75?'closed':'half',mouth:talkS(t,'flat'),brow:.3,browLift:-.2,browR:1,head:.05*Math.sin(t*1.4),armR:[40,-500],bR:-1,d:{tint:'#dcc6c8'}},1);cl(t,a,b,V(MF.x,1.90,MF.z),[-.30,.0,-2.3],[-.20,.0,-1.9],43,42,.03,L1,-.02);near(t,.8);}
function l14(t,a,b){fin(t,{bw:1,lamp:.95});const k=ss(A(47,2)-.1,A(47,3)+.1,t);P('mom',t,MF,{f:lerp(-.05,-.10,k),look:[lerp(-.1,-.5,k),lerp(.2,.7,k)],eyes:k>.4?'open':'half',mouth:talkS(t,'flat'),brow:lerp(.2,-.9,k),browR:1,browLift:.9*k,armR:[lerp(88,40,k),-300],d:{tint:'#dcc6c8'}},1);cl(t,a,b,V(MF.x,1.88,MF.z),[.42,.10,-2.75],[.28,.06,-2.35],45,44,-.04,L1,.30);near(t,.8);}
// her face, her mother behind her, and the spoon in front of them both
function l15(t,a,b){fin(t,{bw:1,lamp:.9,sw:.08*Math.sin(t*2.1)});P('mom',t,MF,{f:-.1,look:[-.4,.6],eyes:'open',mouth:talkS(t,'flat'),brow:-.8,browLift:.8,browR:1,d:{tint:'#a898bc'}});P('rim',t,V(-.12,.02,2.75),{f:0,look:[0,.1],eyes:'wide',mouth:'o',brow:-1,browLift:1.7,armL:[-20,-506],armR:[20,-506],bL:1,bR:-1,y:cold(t)*1.2},1);
 kc([[a,[-.02,1.50,.55],[-.04,1.62,2.75],44],[b,[-.08,1.56,1.35],[-.10,1.62,2.75],40,io]],t,.03,t,.006);near(t,.95);heart(t,1);}
const mixT=(a,b,k)=>new T.Color(a).lerp(new T.Color(b),k).getStyle();
// ================= the table
const BLACK=E(47)-.03,END_=E(47)+1.5;
const T_=[[0,a0],[S(1)-.14,a1],[A(1,4)-.12,a2],[S(2)-.16,b0],[A(2,2)-.10,b1],[A(2,3)-.10,b2],[A(2,4)-.10,b3],[A(2,5)-.10,b4],[A(2,7)-.12,b5],
 [S(3)-.16,c1],[A(3,4)-.26,c2],[E(3)+.36,c3],
 [S(4)-.18,d1],[A(4,3)-.14,d1b],[S(5)-.18,d2],[S(6)-.18,d3],[E(6)+.14,d4],
 [S(7)-.32,e1],[A(7,2)-.12,e2],[S(8)-.22,e3],[S(9)-.24,e4],[A(9,2)-.14,e4b],[E(9)+.72,e4c],[S(10)-.10,e5],[A(10,1)-.10,e5b],
 [S(11)-.30,f1],[S(12)-.18,f2],[S(13)-.26,f3],[A(13,2)-.14,f4],[E(13)+.62,f4b],[S(14)-.16,f5],[A(14,2)-.14,f5b],
 [S(15)-.30,f6],[A(15,3)-.20,f7],[E(15)+.72+.35,f8],
 [S(16)-.12,g1],[A(16,3)-.16,g1b],[A(16,5)-.14,g1c],[S(17)-.12,g2],[S(18)-.18,g3],[S(19)-.18,g4],[A(19,3)-.14,g5],[E(19)+.78,g6],
 [S(20)-.18,h1],[S(21)-.18,h2],[S(22)-.36,h3],[S(23)-.30,h4],[A(23,3)-.10,h4a],[A(23,6)-.12,h4b],[S(24)-.16,h5],[S(25)-.16,h6],[A(25,5)-.12,h6b],
 [S(26)-.26,i1],[S(27)-.22,i2],[A(27,6)-.12,i2b],[S(28)-.18,i3],[A(28,2)-.12,i3b],
 [S(29)-.40,j1],[E(29)+.02,j1b],[A(30,2)-.16,j2],[E(30)+.12,j3],
 [S(31)-.22,k1],[S(32)-.20,k2],[A(32,3)-.12,k3],[S(33)-.24,k4],[S(34)-.24,k5],[A(34,2)-.06,k5b],[S(35)-.24,k6],[E(35)+.55,k7],
 [S(36)-.35,l1],[A(36,2)-.14,l1b],[S(37)-.20,l2],[S(38)-.22,l3],[E(38)+.22,l3b],[S(39)-.24,l4],[S(40)-.34,l5],[A(40,1)-.12,l5b],[S(41)-.22,l6],
 [A(42,0)-.10,l71],[A(42,1)-.08,l72],[A(42,2)-.08,l73],[A(42,3)-.08,l74],[A(42,4)-.08,l75],[A(42,5)-.08,l76],[S(43)-.16,l8],[E(43)+.62,l8b],
 [S(44)-.16,l9],[A(44,2)-.10,l9b],[S(45)-.18,l10],[E(45)+.12,l11],[S(46)-.20,l12],[A(46,2)-.12,l13],[S(47)-.18,l14],[A(47,3)-.10,l15]];
const SH=T_.map(([a,f],i)=>{const b=i+1<T_.length?T_[i+1][0]:BLACK;return[a,i+1<T_.length?b:9999,t=>f(t,a,b),f.name||'cnt'];});
window.SHOTS=SH.map(s=>[s[0],Math.min(s[1],BLACK),s[3]]);
const at=f=>T_.find(q=>q[1]===f)[0];
bub(4,3,6,640,400,{tx:-.4,br:1,z:112});
bub(5,1,2,520,380,{tx:.0,z:124});
bub(17,0,4,560,380,{tx:.3,br:3,z:112});
bub(22,0,3,540,360,{tx:-.3,z:120,b:E(22)+.8});
bub(30,2,8,540,400,{tx:-.1,br:3,z:96,b:E(30)+.12});
bub(33,5,6,340,420,{tx:.2,z:150,b:E(33)+.4});
bub(47,0,6,540,380,{tx:.2,br:3,z:104,b:BLACK+1,ink:'#5a0a14'});
function cards(c,t){if(t<BLACK)bubs(c,t);}
const WHIP=[[at(b1),1,0],[at(b2),-1,0],[at(b3),1,0],[at(b4),-1,0],[at(b5),1,0],[at(g1),-1,0]],GHOST=[[at(a1),.14],[at(c1),.18],[at(d1),.24],[at(d4),.22],[at(e2),.2],[at(e5),.30],[at(f1),.28],[at(h1),.34],[at(h4),.24],[at(h5),.26],[at(h6),.22],[at(i1),.24],[at(i2),.24],[at(i3),.30],[at(j1),.34],[at(k1),.34],[at(l2),.2],[at(l4),.24]];
// ---- captions: at most two words, swapped on one frame at the word
const caps=[];for(let i=0;i<D.W.length;i++){const q=D.W[i];let j=0;while(j<q.length){let n=1;const a=q[j][1],b=q[j+1]&&q[j+1][1];if(b&&!/[،.:؟!…]$/.test(a)&&(a+b).length<=13&&q[j+1][0]-q[j][0]<.75)n=2;caps.push([q[j][0],q.slice(j,j+n).map(z=>z[1]).join(' ').replace(/[،.:\-–—ـ]/g,'')]);j+=n;}if(!D.L[i+1]||D.L[i+1][0]-D.L[i][1]>.3)caps.push([D.L[i][1]+.2,'']);}
caps[0][0]=0;caps.sort((a,b)=>a[0]-b[0]);window.caps=caps;
function caption(t){let s='',t0=0;for(const[a,x]of caps)if(t>=a-.02){s=x;t0=a;}if(!s)return;X.save();const y=1376;let z=94;X.font=`900 ${z}px Cairo`;X.direction='rtl';X.textAlign='center';X.lineJoin='round';const m=X.measureText(s).width;if(m>900){z*=900/m;X.font=`900 ${z}px Cairo`;}X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=8;X.shadowOffsetX=5;X.shadowOffsetY=8;X.strokeStyle='#0d090c';X.lineWidth=25;X.strokeText(s,540,y);X.shadowColor='transparent';X.fillStyle='#fff';X.fillText(s,540,y);X.restore();}
const STORY_END=+(new URLSearchParams(location.search).get('end')||END_);
const FAST=[[.05,2.4,2]];// camera flights that get true sub-frame blur
function reset(){M.forEach(m=>m.m.visible=false);EX.forEach(m=>m.m.visible=false);HI.m.visible=false;w.slip.visible=false;w.street.visible=true;w.home.visible=false;w.parts.forEach(m=>m.visible=false);np=0;w.moonG.visible=false;w.chair.dad.visible=w.chair.mom.visible=true;w.cam3.visible=w.gcar.visible=w.shade.visible=false;w.silReset();w.dalReset();w.sahReset();w.makReset();w.jihReset();w.wrqReset();w.safReset();w.sahReset2();w.sets.mamar.position.set(0,0,0);w.nOut.visible=false;w.sp.forEach(m=>m.visible=false);ns=0;w.ten.visible=w.desk.visible=w.hDoor.visible=false;for(const k in w.sets)w.sets[k].visible=false;[...M,HI].forEach(m=>m.m.material.opacity=1);poolsBack();w.cars.forEach(c=>c.visible=true);restore.forEach(f=>f());restore=[];over=[];}
const bills=()=>{for(const b of[...M,...EX,HI])if(b.m.visible)b.m.rotation.y=Math.atan2(cam.position.x-b.m.position.x,cam.position.z-b.m.position.z);for(const m of w.sp)if(m.visible)m.rotation.y=Math.atan2(cam.position.x-m.position.x,cam.position.z-m.position.z);};
function gl(fn,t,a){reset();fn(t);let wx=0,wy=0;for(const[c,x,y]of WHIP){const d=t-c,L=.10;if(Math.abs(d)<L){const k=(1-Math.abs(d)/L)**2,s=d<0?1:-1;cam.rotateY(-x*k*s*.75);cam.rotateX(y*k*s*.5);wx+=x*k*.42;wy+=y*k*.42;}}cam.updateMatrixWorld();
 bills();
 const dir=V(0,0,-1).applyQuaternion(cam.quaternion).add(cam.position);R.shadowMap.needsUpdate=true;scene.background=null;mir.render(scene,cam,dir,[...w.floors,w.decal,w.motes]);post.render(scene,cam,{...F,whip:new T.Vector2(wx,wy),seed:Math.floor(t*30)%97});X.globalAlpha=a;X.drawImage(gc,0,0);X.globalAlpha=1;}
export function frame(n){RT=n/30;const t=story(RT),i=SH.findIndex(s=>t>=s[0]-1e-6&&t<s[1]-1e-6),s=SH[i];X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;const f=FAST.find(q=>t>=q[0]-1e-6&&t<q[1]),sub=f?f[2]:1,g=GHOST.find(q=>t>=q[0]&&t<q[0]+q[1]);
 if(g&&i>0&&sub===1){gl(SH[i-1][2],t,1);gl(s[2],t,clamp((t-g[0]+.034)/g[1]));}else for(let k=0;k<sub;k++)gl(s[2],t+(sub>1?(k/sub-.33)/30*.7:0),1/(k+1));
 over.forEach(f=>{X.save();f(X);X.restore();});if(t>=BLACK&&t<1000){X.fillStyle='#000';X.fillRect(0,0,W,HH);}X.save();cards(X,t);X.restore();if(t<BLACK&&!NOCAP.some(q=>t>=q[0]-.02&&t<q[1]))caption(RT);}
window.shot=n=>{frame(n);return cv.toDataURL('image/jpeg',.93).slice(23);};window.TOTAL=Math.round(STORY_END*30);window.ready=1;
