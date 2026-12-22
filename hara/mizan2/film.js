import {T} from './sets.js';
import {buildMizan,AR} from './mizan.js';
import {Post,Mirror} from './post.js';
import {buildHome} from './home.js';
import {man,lerp,clamp,INK,TAU,stroke2,DAD,MOM,KS,KID,UMM,MAN2,RIMA,JADD,SAYD,NOURA,BRO,FAISAL} from './cast.js';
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
const env=t=>t?D.env[Math.max(0,Math.round(RT*30))]||0:0,talk=(t,a='flat')=>env(t)>.2?'open':env(t)>.07?'o':a;
const cv=document.getElementById('out');cv.width=W;cv.height=HH;const X=cv.getContext('2d');
const gc=document.createElement('canvas');const R=new T.WebGLRenderer({canvas:gc,antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,HH,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(50,W/HH,.1,700);const post=new Post(R,W,HH),mir=new Mirror(R,W,HH);
await document.fonts.load('900 72px Cairo','صيدلية ٣٠ 3:00');
const w=await buildMizan(scene,mir);buildHome(scene,w);scene.fog=new T.Fog('#223',10,60);
const K=2.3/700;
// ---- people: drawings on cards that face the camera; `lt` lays the light of the place over the drawing
class Bill{constructor(res=1.25){const cw=1160,ch=1440,ox=580,oy=1330;this.c=document.createElement('canvas');this.c.width=cw*res;this.c.height=ch*res;this.g=this.c.getContext('2d');Object.assign(this,{res,ox,oy});const t=this.t=new T.CanvasTexture(this.c);t.colorSpace=T.SRGBColorSpace;t.premultiplyAlpha=true;t.anisotropy=4;const g=new T.PlaneGeometry(cw*K,ch*K);g.translate((cw/2-ox)*K,(oy-ch/2)*K,0);
  this.m=new T.Mesh(g,new T.MeshBasicMaterial({map:t,transparent:true,premultipliedAlpha:true,alphaTest:.02,side:T.DoubleSide,fog:true}));this.m.castShadow=true;this.m.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:t,alphaTest:.5,side:T.DoubleSide});scene.add(this.m);}
 draw(pos,f,o={}){const g=this.g,lt=o.lt||Lk.lt;this.m.visible=true;g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-over';g.clearRect(0,0,this.c.width,this.c.height);g.setTransform(this.res,0,0,this.res,this.ox*this.res,this.oy*this.res);if(o.sh!==0){g.save();g.scale(1,.16);const r=g.createRadialGradient(0,0,10,0,0,150);r.addColorStop(0,'rgba(12,4,18,.6)');r.addColorStop(1,'rgba(12,4,18,0)');g.fillStyle=r;g.fillRect(-160,-160,320,320);g.restore();}f(g);
  if(lt){g.setTransform(this.res,0,0,this.res,this.ox*this.res,this.oy*this.res);g.globalCompositeOperation='source-atop';const s=(o.ls??lt[0])*(o.k||1),A=g.createLinearGradient(-150*s,-700,150*s,-250);A.addColorStop(0,lt[1]);A.addColorStop(.42,'rgba(255,255,255,0)');A.addColorStop(.58,'rgba(40,10,70,0)');A.addColorStop(1,lt[2]);g.fillStyle=A;g.fillRect(-580,-1330,1160,1440);g.globalCompositeOperation='source-over';}
  this.t.needsUpdate=true;this.m.position.copy(pos);this.m.material.color.set(o.tint||Lk.tint);this.m.renderOrder=o.ro||5;}}
const M=[0,1,2,3].map(()=>new Bill()),EX=[0,1,2,3,4,5,6].map(()=>new Bill(.55));
const LOOK={
 dusk:{sky:'dusk',yaw:.35,sun:'#ff9a66',si:2.1,sd:[-9,7,-6],hs:'#7a78e0',hg:'#7a4a8a',hi:2.0,fog:'#a2589c',fn:26,ff:165,tint:'#efe2f6',lt:[-1,'rgba(255,170,110,.34)','rgba(60,30,130,.46)'],pk:1,inn:1,dry:.36,pud:.95,
  p:{bloom:.36,ao:.9,sat:1.12,vig:.5,lo:new T.Color(.88,.9,1.2),hi:new T.Color(1.08,1,.93),expo:1.04}},
 inn:{sky:'dusk',yaw:.35,sun:'#ffd2a0',si:.5,sd:[3,9,7],hs:'#e8d2e0',hg:'#5a4a7a',hi:1.45,fog:'#8a4a5a',fn:14,ff:90,tint:'#fff6e8',lt:[-1,'rgba(255,214,140,.30)','rgba(90,30,80,.36)'],pk:1,inn:1,dry:.36,pud:.95,
  p:{bloom:.30,ao:.95,sat:1.1,vig:.5,lo:new T.Color(1,.9,1.05),hi:new T.Color(1.06,1.01,.93),expo:1.0}},
 eerie:{sky:'dusk',yaw:.35,sun:'#8a7aff',si:.35,sd:[3,9,7],hs:'#6a62d0',hg:'#4a2a6a',hi:.95,fog:'#3a1a3a',fn:8,ff:60,tint:'#d8c8ea',lt:[-1,'rgba(255,160,80,.42)','rgba(40,10,90,.55)'],pk:.8,inn:.28,dry:.36,pud:.95,
  p:{bloom:.46,ao:1,sat:1.15,vig:.72,lo:new T.Color(.9,.82,1.2),hi:new T.Color(1.1,1,.88),expo:1.0}},
 gold:{sky:'gold',yaw:2.4,sun:'#ffd08a',si:5.6,sd:[-7,9,8],hs:'#bcd0ff',hg:'#d08a5a',hi:2.7,fog:'#f6d2a2',fn:30,ff:170,tint:'#fffaf0',lt:[-1,'rgba(255,226,150,.30)','rgba(110,50,110,.32)'],pk:.16,inn:.8,dry:.10,pud:.55,
  p:{bloom:.2,ao:.85,sat:1.12,vig:.38,lo:new T.Color(.98,.92,1.1),hi:new T.Color(1.05,1.01,.94),expo:1.0}}};
let Lk,over=[],F={},np=0;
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
const spin=(t,a,b,from,to)=>{if(t<a)return from;if(t<b)return from+((t-a)*(t-a)*260);return to+34*spring(t,b,24,5.5);};
// ---- life of the street
const walkers=[[KS[0],-2.7,30,-1,1.5],[DAD,2.65,14,1,1.35],[UMM,-2.85,13,1,1.1],[KS[3],2.75,24,-1,1.7],[MAN2,1.7,9.6,1,.9],[KS[6],-1.4,22,-1,1.4],[FAISAL,2.2,34,-1,1.6]];
function crowd(t,o={}){const tc=two(t);walkers.forEach(([b,x,z,d,v],i)=>{if(o.skip&&o.skip.includes(i))return;const z1=z+d*v*(t+(o.t0||0)),y=-Math.abs(Math.sin(tc*8+i))*8;EX[i].draw(V(x,.02,z1),c=>man(c,{...b,f:d*-.5+(i%2?.3:-.3),look:[i%2?.4:-.4,0],walk:tc*8+i,y,sway:Math.sin(tc*8+i),eyes:'open',mouth:i%3?'smile':'flat',armL:[-88-Math.sin(tc*8+i)*22,-268],armR:[88-Math.sin(tc*8+i)*22,-268]}),{});});}
function town(t){w.palms.forEach((c,i)=>{c.rotation.z=Math.sin(t*1.3+i)*.035;c.rotation.x=Math.cos(t*1.7+i*2)*.03;});w.cloth.forEach((m,i)=>{m.rotation.x=Math.sin(t*2.6+i)*.22;m.rotation.z=Math.sin(t*1.9+i*1.7)*.05;});const f=.94+.06*Math.sin(t*23)*Math.sin(t*7.7);w.crossGlow.material.opacity*=f;for(const m of w.floors)m.material.userData.u.wt.value=t;w.motes.position.y=Math.sin(t*.6)*.18;w.motes.position.x=Math.sin(t*.4)*.2;
 smoke(-8.6,10.8,12.5,t+3,9,Lk.pk>.5?'#e8a8b8':'#fff6ea',{h:8,dx:2.6});smoke(9.4,11.8,24,t+7,7,Lk.pk>.5?'#c890c8':'#fff0e0',{h:7,dx:2});}
const saydAt=(i,t,o={})=>{const tc=two(t);who(i,V(1.1,.02,-6.5),SAYD,{f:-.25,look:[-.6,.1],eyes:blink(tc,.4)?'closed':'half',mouth:'flat',y:Math.sin(tc*2.2)*3,armL:[-80,-300],armR:[80,-300],...o});};
const tea=t=>{for(let i=0;i<4;i++){const q=(t*.5+i/4)%1;part(V(w.tea.x+Math.sin(q*6+i)*.05,w.tea.y+q*.55,w.tea.z),.14+q*.24,'#fff4e4',(1-q)*Math.min(1,q*5)*.4);}};
// ---- props drawn in a character's hand
const cane=a=>c=>{c.save();c.lineCap='round';for(const[wd,col]of[[24,INK],[12,'#9a5a2c']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(a[0]+16,-4);c.lineTo(a[0]+2,a[1]-26);c.bezierCurveTo(a[0]-6,a[1]-70,a[0]-54,a[1]-60,a[0]-46,a[1]-22);c.stroke();}c.restore();};
function bike(c,t,ph){c.save();c.lineJoin=c.lineCap='round';const wh=(x)=>{c.save();c.translate(x,-78);c.beginPath();c.arc(0,0,76,0,TAU);c.lineWidth=24;c.strokeStyle=INK;c.stroke();c.lineWidth=7;c.strokeStyle='#8a8498';c.stroke();c.lineWidth=3.5;c.strokeStyle='#e8e4f0';for(let i=0;i<9;i++){const a=ph+i*TAU/9;c.beginPath();c.moveTo(0,0);c.lineTo(Math.cos(a)*66,Math.sin(a)*66);c.stroke();}c.beginPath();c.arc(0,0,13,0,TAU);c.fillStyle='#ffd23f';c.fill();c.lineWidth=6;c.strokeStyle=INK;c.stroke();c.restore();};wh(-150);wh(165);
 const fr=[[-150,-78],[-62,-214],[96,-226],[6,-84],[-150,-78]];for(const[wd,col]of[[27,INK],[14,'#e2483c']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();fr.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.moveTo(-62,-214);c.lineTo(6,-84);c.moveTo(165,-78);c.lineTo(96,-226);c.lineTo(84,-272);c.stroke();}
 c.lineWidth=20;c.strokeStyle=INK;c.beginPath();c.moveTo(84,-272);c.quadraticCurveTo(124,-300,140,-268);c.stroke();stroke2(c,()=>{c.beginPath();c.roundRect(-112,-240,92,26,13);},'#2a2238',9);c.save();c.translate(6,-84);c.rotate(ph);stroke2(c,()=>{c.beginPath();c.arc(0,0,24,0,TAU);},'#ffd23f',8);c.lineWidth=13;c.beginPath();c.moveTo(-44,0);c.lineTo(44,0);c.stroke();c.restore();
 for(let i=0;i<4;i++){const a=['#ff6ad0','#ffd23f','#6ad0ff','#8aff9a'][i];c.lineWidth=7;c.strokeStyle=a;c.beginPath();c.moveTo(138,-268);c.quadraticCurveTo(120-i*4,-250+i*9,98-i*14+Math.sin(t*20+i)*12,-262+i*18);c.stroke();}c.restore();}
const melon=(c,x,y,s,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);stroke2(c,()=>{c.beginPath();c.ellipse(0,0,150,118,0,0,TAU);},'#3f9a3f',13);c.save();c.beginPath();c.ellipse(0,0,143,111,0,0,TAU);c.clip();c.lineWidth=20;c.strokeStyle='#1c5a2c';for(let i=-3;i<=3;i++){c.beginPath();for(let y=-120;y<=120;y+=14)c.lineTo(i*46*Math.sqrt(1-Math.min(.98,(y/125)**2))+(((y/14)&1)?8:-8),y);c.stroke();}c.fillStyle='rgba(255,255,220,.45)';c.beginPath();c.ellipse(-62,-52,34,18,-.6,0,TAU);c.fill();c.fillStyle='rgba(20,10,50,.28)';c.beginPath();c.ellipse(60,60,130,70,-.3,0,TAU);c.fill();c.restore();c.lineWidth=12;c.strokeStyle=INK;c.beginPath();c.moveTo(0,-116);c.quadraticCurveTo(10,-146,38,-146);c.stroke();c.restore();};
// ================= SHOTS
// one breath: the dial, out through the door, up over the whole حارة
function s0(t){look('dusk',V(0,0,12),26);town(t);crowd(t);tea(t);scaleSet(t,{v:9+Math.sin(t*9)*5+wob(t,.05,30,4)*10,rays:.55*(1-ss(.3,.8,t)),hot:.25});saydAt(3,t);
 fly([[0,[.18,3.0,-1.0],[0,3.04,-2.95],50],[.16,[.16,2.95,-.3],[0,3.0,-2.95],50],[.42,[.1,2.5,5.6],[0,3.4,-2.9],50],[.68,[-.6,8.5,17.5],[0,4.6,-2],52],[.98,[-1.6,19.5,28.5],[0,3.4,-1],54],[1.24,[-1.9,22.4,31.4],[-.1,4.2,0],54]],t,.05*ss(.4,1.1,t),t,.006);}
// crane down to the sign, in through the door, around the scale
function s1(t){look(t<2.2?'dusk':'inn',V(0,0,3),13);if(t<2.05){const k=ss(1.75,2.2,t);}town(t);crowd(t,{skip:[4]});tea(t);scaleSet(t,{v:46+Math.sin(t*2.4)*14,rays:.25+.3*ss(2.2,2.8,t)});saydAt(3,t,{look:[-.8,-.1]});F.dof=.8*ss(2.0,2.5,t);F.foc=2.6;F.rng=1.4;
 fly([[1.24,[2.6,15.5,21],[1.6,6.2,0],54],[1.52,[2.4,9.2,14.4],[.9,5.6,0],54],[1.8,[1.2,3.8,8.6],[.2,3.9,-1],50],[2.1,[-.3,2.3,3.2],[0,2.75,-3],50],[2.27,[-.42,2.2,1.2],[0,2.65,-2.9],54],[2.45,[-.95,2.15,-.25],[0,2.62,-2.8],57],[2.72,[-2.6,2.3,-.85],[.15,2.65,-2.85],58],[2.98,[-3.35,2.6,-1.2],[.2,2.7,-2.85],58]],t,-.04*ss(2,2.6,t),t,.008);}
// a water melon lands on it: it does not weigh kilos
function s2(t){look('inn',V(0,0,-2),9);town(t);tea(t);const hit=3.2,tc=two(t),fall=t<hit?lerp(3.4,0,ei(lin(2.9,hit,t))):0,sq=t<hit?-.12:.30*spring(t,hit,24,7);scaleSet(t,{v:50+3*wob(t,hit,30,5),dip:t<hit?0:-.07*(1+spring(t,hit,30,8)*.6),num:'؟',tilt:.03*wob(t,hit,26,6)});
 M[0].draw(V(PLATE.x,PLATE.y+fall+w.plate.position.y,PLATE.z),c=>{c.save();c.scale(1+sq*.6,1-sq);melon(c,0,-150,1.3,t<hit?t*2:.06);c.restore();},{});
 who(1,V(-1.65,.02,-2.9),BRO,{s:.72,robe:'#7ad0e8',robeD:'#3d86b0',f:.45,look:[.9,t<hit?-.7:-.9],eyes:t<hit?'wide':t<3.55?'squeeze':'wide',mouth:t<hit?'o':t<3.55?'grit':'wavy',browLift:1,squash:.12*spring(t,hit,20,8),y:-Math.max(0,wob(t,hit,14,5))*46,armL:t<hit?[-150,-560]:[-110,-330],armR:t<hit?[150,-590]:[100,-600],bL:-1,bR:1});
 saydAt(3,t,{look:[-.8,.2],mouth:t>3.5?'smug':'flat',browR:t>3.5,head:t>3.5?Math.sin(tc*9)*.07:0});burst(V(0,.35,-2.2),t,hit,16,'#ffe0b0',{flat:1,r:1.7,s:.55,a:.6,d:.7});
 over.push(c=>{const p=POP(t,3.62,.16);if(p>0){big(c,'كيلو',250,430,170,POP(t,3.58,.14),'#fff',-.08);const p2=POP(t,3.74,.14);if(p2>0){c.save();c.translate(250,440);c.rotate(-.06);c.scale(p2,p2);c.lineCap='round';for(const[wd,col]of[[66,INK],[40,'#ff3b30']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(-185,92);c.lineTo(185,-92);c.stroke();}c.restore();}}});
 kc([[2.98,[1.1,2.5,2.9],[-.55,2.2,-2.6],52],[hit,[.95,2.0,2.7],[-.5,1.95,-2.6],52],[4.1,[.4,1.75,2.4],[-.45,2.02,-2.6],49,L1]],t,.03,t,.008,pulse(t,hit,.28)*.05);}
// lights drop, the needle goes wild
function s3(t){look('eerie',V(0,0,-2),9);town(t);tea(t);const k=ss(4.1,4.5,t);scaleSet(t,{v:50+Math.sin(t*7)*46+Math.sin(t*17)*8,rays:.4+.9*k,hot:.3*k,red:1,num:['٣','٧٧','١٢','٤٠','٩١','٥','٦٦','٢٨'][Math.floor(t*14)%8],tilt:Math.sin(t*31)*.012});saydAt(3,t,{eyes:'open',look:[-.9,-.3],f:-.4});
 fly([[4.1,[-.62,.72,.25],[0,2.5,-2.9],58],[4.6,[-.2,.62,.2],[0,2.75,-2.9],57],[5.1,[.55,.9,.05],[0,3.0,-2.9],54],[5.3,[.68,1.1,0],[0,3.05,-2.9],53]],t,.10*Math.sin((t-4.1)*2.2),t,.01,.006);}
function s4(t){look('eerie',V(0,0,-2),9);town(t);const h=5.42;scaleSet(t,{v:t<h?lerp(80,4,ei(lin(5.2,h,t))):4+5*spring(t,h,30,5),rays:1.3,hot:.45+.4*pulse(t,h,.35),red:1,all:t>h,num:'؟',sc:1+.05*spring(t,h,22,7)});burst(V(0,3.3,-2.55),t,h,26,'#ff9a40',{r:1.9,s:.16,gl:1,k:3,d:.6,a:1,g:.8});
 kc([[5.2,[.7,2.7,.9],[0,3.25,-2.9],50],[h,[.10,3.05,-.95],[0,3.08,-2.9],50,eo],[6.2,[-.12,3.1,-1.3],[0,3.07,-2.9],48,L1]],t,-.07*ss(5.2,6.1,t),t,.008,pulse(t,h,.3)*.045);}
// Noura's grandfather
const jadd=(i,t,o={})=>{const y=o.up??PLATE.y;who(i,V(o.x||0,y+w.plate.position.y,PLATE.z),JADD,{f:.1,eyes:'half',mouth:'smile',sway:Math.sin(two(t)*5),armR:[104,-300],bR:-.5,armL:[-84,-290],...o,front:cane(o.armR||[104,-300])});};
function s5(t){look('inn',V(0,0,-2),9);town(t);tea(t);const tc=two(t),up=ss(6.35,6.72,tc),on=6.74;scaleSet(t,{v:spin(t,on,99,12+Math.sin(t*2)*3,0)%100,dip:t>on?-.05*(1+.8*spring(t,on,28,7)):0,num:t>on?AR(Math.floor(t*30*7)%90+10):'؟',rays:.2+.4*ss(on,7.3,t),tilt:.02*wob(t,on,26,6)});
 jadd(0,t,{x:lerp(-1.05,0,up),up:lerp(.02,PLATE.y,ss(.0,.55,up))+Math.sin(up*Math.PI)*.42,lean:-.10*Math.sin(up*Math.PI)+.05*wob(t,on,20,6),squash:.16*spring(t,on,22,8)*(t>on)-.08*Math.sin(up*Math.PI),step:up>0&&up<1?1:0,look:[.2,t>on?-1:.2],eyes:t>on?'open':'half',browLift:t>on?1:0,mouth:t>on?'o':'smile'});
 who(1,V(1.22,.02,-2.0),NOURA,{f:-.5,look:[-.8,-.7],eyes:t>on?'wide':'happy',mouth:t>on?'grin':'open',y:-Math.abs(Math.sin(tc*9))*16,sway:Math.sin(tc*9),armL:[-90,-470-Math.sin(tc*18)*14],armR:[40,-470+Math.sin(tc*18)*14],bL:.7,bR:-.7});saydAt(3,t,{look:[-.8,-.2]});burst(V(0,.35,-2.2),t,on,10,'#ffe0b0',{flat:1,r:1.4,s:.45,a:.5,d:.6});
 fly([[6.12,[-1.25,1.45,2.5],[.1,1.85,-2.4],53],[6.7,[-.95,1.45,2.45],[.15,2.05,-2.5],52],[7.4,[.6,1.65,2.2],[.05,2.35,-2.6],49],[7.6,[.8,1.7,2.1],[.05,2.4,-2.6],48]],t,.02,t,.008,pulse(t,on,.2)*.02);}
function s6(t){look('inn',V(0,0,-2),9);town(t);const h=7.9;scaleSet(t,{v:spin(t,7.4,h,30,9)%(t<h?100:999),dip:-.05,num:t<h?AR(Math.floor(t*200)%90+10):'٩',rays:.3+.9*ss(h-.1,h+.1,t),hot:.2+.7*pulse(t,h,.5),all:t>h,sc:1+.07*spring(t,h,22,7),red:t>h});jadd(0,t,{look:[0,-1.1],eyes:'wide',mouth:'o',browLift:1,head:-.05});burst(V(0,3.3,-2.6),t,h,24,'#ffc060',{r:1.7,s:.15,gl:1,k:3,d:.6,a:1,g:.7});
 kc([[7.4,[.5,1.8,1.25],[0,2.12,-2.8],52],[h,[.12,2.75,-.55],[0,3.12,-2.9],50,ei],[8.62,[-.10,2.8,-.75],[0,3.14,-2.9],47,L1]],t,.05*ss(h-.1,h+.5,t),t,.006,pulse(t,h,.3)*.05);}
function s7(t){look('inn',V(0,0,-2),9);town(t);const tc=two(t),lg=8.74,b=t>lg?Math.abs(Math.sin(tc*13)):0;scaleSet(t,{v:9,num:'٩',dip:-.05,all:1,red:1,rays:.35});jadd(0,t,{f:.05,eyes:t>lg?'squeeze':'open',mouth:t>lg?'laugh':'flat',browLift:t<lg?1:0,look:[0,0],y:-b*20,squash:b*.05,head:t>lg?.12*Math.sin(tc*6.5):0,lean:.03*Math.sin(tc*6.5),armL:t>lg?[-34,-330-b*20]:[-84,-290],bL:.9,sway:Math.sin(tc*13)});
 fly([[8.62,[.9,2.1,.2],[0,2.0,-2.6],44],[9.1,[.35,2.0,-.25],[0,2.02,-2.6],42],[9.5,[-.3,1.95,-.3],[0,2.0,-2.6],41],[9.6,[-.4,1.95,-.3],[0,2.0,-2.6],41]],t,-.05,t,.008);F.dof=.7;F.foc=2.4;F.rng=.7;}
function s8(t){look('inn',V(0,0,-2),9);town(t);tea(t);const tc=two(t),wv=Math.sin(tc*15);scaleSet(t,{v:9,num:'٩',dip:-.05,all:1,red:1,rays:.5});jadd(0,t,{f:.3,eyes:'happy',mouth:t>9.62?talk(t,'grin'):'smug',browR:1,look:[.6,0],armL:[-150+wv*34,-560],bL:-.7,head:-.06+wv*.03,y:-pulse(t,9.62,.25)*24,sway:wv});
 who(1,V(1.35,.02,-1.9),NOURA,{f:-.35,look:[-.7,-.8],eyes:'wide',mouth:'wavy',brow:-.7,browLift:1,sweat:(tc*1.4)%1+.01,armL:[-60,-470],armR:[60,-470],bL:1,bR:-1,y:Math.sin(tc*20)*3});saydAt(3,t,{eyes:'closed',mouth:'flat',head:.06});
 kc([[9.5,[-1.1,1.15,1.9],[.5,1.95,-2.5],54],[10.36,[-.5,1.2,2.2],[.5,2.0,-2.5],52,L1]],t,.05,t,.008);}
// the neighbours' boy
function s9(t){look('inn',V(0,0,-2),9);town(t);const tc=two(t),on=10.72,q=lin(10.36,on,t),y=t<on?Math.sin(q*Math.PI*.96)*1.3+lerp(.9,0,q):0;scaleSet(t,{v:t<on?20:(20+(t-on)**2*420)%100,num:t<on?'؟':AR(Math.floor(t*210)%90+10),dip:t>on?-.09*(1+.8*spring(t,on,26,6)):0,tilt:.05*wob(t,on,24,5),rays:.15+.4*ss(on,11.3,t)});
 who(0,V(lerp(1.6,0,q),PLATE.y+y+w.plate.position.y,PLATE.z),KID,{f:-.15,look:t>on+.2?[0,-1]:[-.4,.6],eyes:t<on+.2?'happy':'wide',mouth:t<on+.2?'laugh':'grin',browLift:1,squash:t<on?-.10:.30*spring(t,on,20,6.5),lean:t<on?.22*(1-q):.05*wob(t,on,18,5),step:t<on?1.4:.3,armL:t<on?[-160,-560]:[-120,-380+30*wob(t,on,16,5)],armR:t<on?[160,-560]:[120,-380+30*wob(t,on,16,5)],bL:-.8,bR:.8,sway:Math.sin(tc*8)});
 saydAt(3,t,{eyes:t>on?'wide':'half',mouth:t>on?'o':'flat',browLift:t>on?1:0,y:-pulse(t,on,.25)*26});burst(V(0,.35,-2.2),t,on,16,'#ffe0b0',{flat:1,r:1.8,s:.55,a:.65,d:.6});
 fly([[10.36,[1.0,3.3,2.2],[.4,2.7,-2.6],54],[10.72,[.95,1.9,2.2],[.1,1.8,-2.6],54],[11.2,[.1,1.5,2.0],[0,2.1,-2.6],51],[11.5,[-.5,1.45,1.9],[0,2.2,-2.6],50]],t,-.04,t,.008,pulse(t,on,.28)*.05);}
function s10(t){look('inn',V(0,0,-2),9);town(t);const h=11.66,tc=two(t);scaleSet(t,{v:t<h?(30+(t-11.4)*420)%100:70+18*spring(t,h,26,6),num:t<h?AR(Math.floor(t*210)%90+10):'٧٠',dip:-.08,all:t>h,rays:.3+1.1*ss(h-.08,h+.08,t),hot:.7*pulse(t,h,.4),sc:1+.08*spring(t,h,22,7)});
 who(0,V(0,PLATE.y-.08,PLATE.z),KID,{f:0,look:[0,t<h?-1:0],eyes:t<h?'wide':'happy',mouth:t<h?'o':'laugh',browLift:1,squash:.16*spring(t,h,20,7)*(t>h),y:t>h?-Math.abs(Math.sin((tc-h)*11))*52:0,armL:t>h?[-120,-620]:[-100,-330],armR:t>h?[120,-620]:[100,-330],bL:-.6,bR:.6});
 const cols=['#ffd23f','#ff5a7a','#5ad0ff','#7aff9a'];if(t>h)over.push(c=>{const r=rnd(9),q=t-h;for(let i=0;i<54;i++){const a=r()*TAU,s=700+r()*1500,x=540+Math.cos(a)*(230+s*q*1.1),y=560+Math.sin(a)*(200+s*q*.8)+900*q*q;c.save();c.translate(x,y);c.rotate(q*9*(r()-.5)+i);c.fillStyle=cols[i%4];c.scale(1,.35+.65*Math.abs(Math.sin(q*14+i)));c.fillRect(-22,-13,44,26);c.lineWidth=6;c.strokeStyle=INK;c.strokeRect(-22,-13,44,26);c.restore();}});
 kc([[11.4,[-.5,1.45,1.9],[0,2.2,-2.6],50],[h,[-.15,1.6,1.15],[0,2.12,-2.7],60,ei],[12.22,[.18,1.65,.95],[0,2.15,-2.7],58,L1]],t,.05*ss(h,h+.4,t),t,.006,pulse(t,h,.3)*.05);}
// and he stopped being afraid
function s11(t){look('gold',V(0,0,10),12);town(t);const tc=two(t),d=12.72,p=ss(12.46,d,tc);scaleSet(t,{});crowd(t,{t0:4,skip:[4,1]});
 who(0,V(.1,.02,10.4),KID,{f:.12,shades:1,shY:lerp(-190,0,p)+10*spring(t,d,26,8)*(t>d),eyes:'half',mouth:t>d?'grin':'smug',browR:1,head:-.05+.10*wob(t,d,16,6),lean:.03*Math.sin(tc*3),armR:t>d?[78,-318]:[lerp(120,78,p),lerp(-640,-560,p)],bR:t>d?-1:.6,armL:[-74,-318],bL:1,squash:.09*spring(t,d,22,8)*(t>d)});F.dof=.75;F.foc=3;F.rng=1.5;
 if(t>d&&t<d+.4)over.push(c=>{const[x,y]=proj(V(.42,1.98,10.45)),q=lin(d,d+.4,t);c.translate(x,y);c.rotate(q*1.2);c.beginPath();for(let i=0;i<8;i++){const r=i%2?14:92*Math.sin(q*Math.PI);c.lineTo(Math.cos(i*TAU/8)*r,Math.sin(i*TAU/8)*r);}c.closePath();c.fillStyle='#fffbe0';c.fill();});
 kc([[12.22,[-1.0,1.35,14.2],[.1,1.3,10.4],42],[13.12,[.5,1.5,13.0],[.12,1.4,10.4],40]],t,-.05,t,.01);}
const rider=(i,p,t,o={})=>{const ph=t*15;M[i].draw(p,c=>{c.save();c.rotate(o.rot||0);c.scale(o.fl||1,1);if(o.lines)0;bike(c,t,ph);c.save();c.translate(-30+(o.dx||0),-196+(o.up||0));c.scale(.98,.98);man(c,{...KID,s:.70,shades:1,f:.5,look:[1,0],eyes:'open',mouth:o.mouth||'laugh',hat:'none',step:.5,lean:o.lean||0,squash:o.sq||0,armL:o.aL||[-170,-470],armR:o.aR||[170,-470],bL:-.6,bR:.6,sway:Math.sin(two(t)*16)});c.restore();c.restore();},{k:o.fl||1});};
function s12(t){look('gold',V(0,0,14),14);town(t);const tc=two(t),z=lerp(27,13.2,lin(13.12,14.42,t)),x=Math.sin(t*3.1)*.75;scaleSet(t,{});
 rider(0,V(x,.02,z),t,{fl:-1,rot:Math.cos(t*3.1)*.10,lean:Math.sin(tc*7)*.10,aL:[-176,-480+Math.sin(tc*12)*34],aR:[176,-480-Math.sin(tc*12)*34],mouth:t>13.9?'laugh':'grin'});
 const sc=(n,b,px,pz,o)=>EX[n].draw(V(px,.02,pz),c=>man(c,{...b,eyes:'wide',mouth:'ah',browLift:1,...o}),{});const j1=Math.max(0,Math.sin(lin(13.35,13.75,t)*Math.PI)),j2=Math.max(0,Math.sin(lin(13.75,14.15,t)*Math.PI));sc(0,DAD,-1.7-j1*.9,20.5,{f:.4,lean:-.25*j1,y:-j1*120,armL:[-150,-590],armR:[150,-590],bL:-1,bR:1,step:j1});sc(1,UMM,1.75+j2*.8,17.2,{f:-.4,lean:.25*j2,y:-j2*130,armL:[-150,-590],armR:[150,-590],bL:-1,bR:1,step:j2});sc(2,KS[1],2.8,22,{mouth:'laugh',eyes:'happy',armR:[130,-600+Math.sin(tc*18)*20],bR:1});sc(3,KS[4],-2.9,24.5,{mouth:'laugh',eyes:'happy',armL:[-130,-600+Math.sin(tc*18)*20],bL:-1});sc(4,MAN2,2.9,28,{});
 for(let i=0;i<14;i++){const q=((t*2.2+i/14)%1);part(V(x-.1+Math.sin(i*7)*.3,.16+q*.5,z+.7+q*3.2),.4+q*1.5,'#ffe2b0',(1-q)*.5,1,0,i);}F.rays=.14;F.sun=new T.Vector2(.1,.95);
 setCam(V(-.9+Math.sin(t*1.6)*.7,.62,z-5.3),V(x*.75,1.75,z),52,.07*Math.sin(t*2.6),t,.02,.010);}
function ramp(){if(!w.ramp){const g=w.ramp=new T.Group(),mk=(a,b,c2,x,y,z,col,rx=0)=>{const m=new T.Mesh(new T.BoxGeometry(a,b,c2),new T.MeshLambertMaterial({color:col,map:w.pm.map}));m.position.set(x,y,z);m.rotation.z=rx;m.castShadow=m.receiveShadow=true;const e=new T.Mesh(new T.BoxGeometry(a+.05,b+.05,c2+.05),new T.MeshBasicMaterial({color:INK,side:T.BackSide}));m.add(e);g.add(m);};mk(2.3,.1,1.1,-3.1,.52,0,'#c98a4e',.42);mk(.7,.45,.9,-2.35,.23,0,'#e2483c');mk(.6,.4,.8,-2.3,.66,0,'#2f8ac4');g.position.set(0,0,19.4);scene.add(g);}w.ramp.visible=true;}
function s13(t){look('gold',V(0,0,18),14);town(t);const tc=two(t);scaleSet(t,{});ramp();w.cars.forEach((c,i)=>c.visible=i!==0&&!(c.position.x>0&&c.position.z>19));const k=w.cars[0];k.visible=true;const kp=k.position.clone(),kr=k.rotation.y;k.position.set(.9,0,19.4);k.rotation.y=0;restore.push(()=>{k.position.copy(kp);k.rotation.y=kr;});
 // ramp on the left, a parked car to clear, slow motion at the top
 const u=lin(14.42,15.85,t),q=u<.22?u*1.35:.297+(u-.22)*.62+(u>.7?(u-.7)*.25:0),x=lerp(-4.4,3.3,q),a=.86*Math.sin(clamp((q-.18)/.95)*Math.PI),y=q<.18?Math.max(0,(x+4.1)/2)*.9:.55+a*3.0,rot=q<.18?-.35:lerp(-.42,.20,(q-.18)/.7);
 rider(0,V(x,.05+y,19.4),t,{rot,up:q>.2?-46*Math.sin(clamp((q-.2)/.6)*Math.PI):0,dx:-10,aL:[-150,-610+Math.sin(tc*16)*24],aR:[165,-600-Math.sin(tc*16)*24],mouth:'laugh',lean:-.12});burst(V(-2.2,.9,19.7),t,14.68,14,'#ffe2b0',{r:1.5,s:.7,a:.65,d:.8});
 EX[0].draw(V(2.7,.02,16.9),c=>man(c,{...DAD,f:-.3,look:[-.5,-1],eyes:'wide',mouth:'ah',browLift:1,armL:[-110,-650],armR:[110,-650],bL:-.6,bR:.6}),{});EX[1].draw(V(-2.9,.02,16.6),c=>man(c,{...KS[1],f:.4,look:[.5,-1],eyes:'happy',mouth:'laugh',y:-Math.abs(Math.sin(tc*10))*30,armL:[-120,-600],armR:[120,-600],bL:-1,bR:1}),{});EX[2].draw(V(3.3,.02,17.6),c=>man(c,{...KS[3],f:-.4,look:[-.6,-1],eyes:'wide',mouth:'o'}),{});
 part(V(x-1.2,.6+y,19.2),.9,'#fff0d0',.35*(q>.2?1:0));F.rays=.16;F.sun=new T.Vector2(.2,.86);
 fly([[14.42,[-1.9,.8,27.4],[-2.7,1.6,19.4],54],[14.75,[-1.5,.75,27.2],[-1.7,2.3,19.4],54],[15.2,[-.4,.7,26.8],[-.2,2.7,19.4],52],[15.9,[.9,.8,26.2],[1.35,2.85,19.4],51]],t,.09*ss(14.6,15.4,t),t,.012,pulse(t,14.68,.2)*.03);}
// ================= ACT 2-5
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
const rima=(i,t,p,o={})=>who(i,p,RIMA,{...o});
const onPlate=(x=0)=>V(x,PLATE.y+w.plate.position.y,PLATE.z);
const bagD=(k=1,stuff=0)=>({back:c=>{c.save();c.translate(0,-350);c.scale(k,k);if(stuff){stroke2(c,()=>{c.beginPath();c.rect(-92,-170,44,110);},'#ffd23f',9);stroke2(c,()=>{c.beginPath();c.rect(-36,-196,38,120);},'#37b8b0',9);stroke2(c,()=>{c.beginPath();c.moveTo(20,-90);c.lineTo(58,-200);c.lineTo(84,-190);c.lineTo(60,-80);c.closePath();},'#ff8a3a',9);}stroke2(c,()=>{c.beginPath();c.roundRect(-118,-112,236,226,46);},'#4a6ad8',12);stroke2(c,()=>{c.beginPath();c.roundRect(-132,-10,264,100,30);},'#3a52b8',10);c.restore();},
 hold:c=>{for(const s of[-1,1])for(const[wd,col]of[[20,INK],[10,'#4a6ad8']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(s*44,-466);c.quadraticCurveTo(s*52,-380,s*66,-320);c.stroke();}}});
const slipD=(h,r=0,k=1,bk=0)=>c=>{c.save();c.translate(h[0],h[1]);c.rotate(r);c.scale(k,k);stroke2(c,()=>{c.beginPath();c.rect(-48,-78,96,68);},'#fff6dc',8);if(!bk){c.fillStyle='#0f6a58';c.fillRect(-43,-73,86,14);c.fillStyle='#c8202a';c.font='900 34px Cairo';c.textAlign='center';c.direction='rtl';c.fillText('سنتين',0,-24);}c.beginPath();c.arc(0,0,15.5,0,TAU);c.fillStyle=INK;c.fill();c.restore();};
const hammer=(h,r=0,k=1)=>c=>{c.save();c.translate(h[0],h[1]);c.rotate(r);c.scale(k,k);c.lineCap='round';for(const[wd,col]of[[32,INK],[17,'#c98a4e']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(0,40);c.lineTo(0,-210);c.stroke();}stroke2(c,()=>{c.beginPath();c.roundRect(-86,-276,150,84,14);},'#8a93b0',12);stroke2(c,()=>{c.beginPath();c.moveTo(62,-270);c.lineTo(112,-250);c.lineTo(112,-218);c.lineTo(62,-198);c.closePath();},'#a8b2cc',11);c.fillStyle='rgba(255,255,255,.55)';c.fillRect(-72,-264,120,14);c.beginPath();c.arc(0,0,16,0,TAU);c.fillStyle=INK;c.fill();c.restore();};
const sum=(...f)=>c=>f.forEach(q=>q&&q(c));
const confetti=(t,h,cx=540,cy=560,n=54,sd=9)=>{if(t<=h)return;over.push(c=>{const cols=['#ffd23f','#ff5a7a','#5ad0ff','#7aff9a'],r=rnd(sd),q=t-h;for(let i=0;i<n;i++){const a=r()*TAU,s=700+r()*1500,x=cx+Math.cos(a)*(230+s*q*1.1),y=cy+Math.sin(a)*(200+s*q*.8)+900*q*q;c.save();c.translate(x,y);c.rotate(q*9*(r()-.5)+i);c.fillStyle=cols[i%4];c.scale(1,.35+.65*Math.abs(Math.sin(q*14+i)));c.fillRect(-22,-13,44,26);c.lineWidth=6;c.strokeStyle=INK;c.strokeRect(-22,-13,44,26);c.restore();}});};
const lampSwing=t=>0;
// the condition: the old man
function s15(t){look('eerie',V(0,0,-4),9);town(t);tea(t);const tc=two(t);scaleSet(t,{v:30,rays:.3});saydAt(0,t,{f:-.05,look:[-.1,0],eyes:t>17.95?'open':'half',mouth:talk(t),browLift:t>17.95?1:0,armR:[170,-530+Math.sin(tc*9)*(t>18?14:0)],bR:-.8,armL:[-84,-300],head:t>18?Math.sin(tc*8)*.06:.03,lean:.02*Math.sin(tc*2)});
 F.dof=.7;F.foc=2.6;F.rng=1.4;kc([[16.95,[.35,1.75,-3.1],[1.08,1.8,-6.5],42],[18.67,[.85,1.85,-3.95],[1.1,1.88,-6.5],38,L1]],t,.03,t,.009);}
// years pass from one man to another as light
function s16(t){look('eerie',V(0,0,-2),9);town(t);const tc=two(t),k=ss(19.5,21.2,t),g=t>19.4;scaleSet(t,{v:lerp(10,20,k),num:AR(Math.round(lerp(10,20,k))),rays:.3+.8*k,hot:.2+.4*k,dip:-.05,all:g});const P=onPlate(.0),Q=V(-1.35,.02,-1.9);
 who(0,P,FAISAL,{s:.92,f:-.2,look:[-.7,.3],eyes:k>.1?'happy':'half',mouth:k>.1?'open':'sad',brow:k>.1?0:-.8,armL:[-70,-330],armR:[70,-330],y:-k*12+Math.sin(tc*9)*4*k});
 who(1,Q,DAD,{s:.98,f:.4,look:[.8,-.4],eyes:'happy',mouth:'smile',armR:[165,-470],bR:-.5,armL:[-60,-400],bL:.6,squash:.04*k});
 for(let i=0;i<30;i++){const q=(t*.9+i/30)%1,a=ss(19.35,19.7,t)*(1-ss(21.3,21.75,t));const x=lerp(Q.x+.35,P.x,q),y=lerp(1.45,1.75,q)+Math.sin(q*Math.PI)*.75+Math.sin(q*14+i)*.06;part(V(x,y,-1.7+Math.sin(i)*.1),.10+.09*Math.sin(q*3.1),'#ffb93a',a*Math.sin(q*Math.PI)*.8,1.5,1,0);}
 over.push(c=>{const a=proj(V(Q.x,2.62,Q.z));big(c,AR(Math.round(lerp(30,20,k)))+' سنة',Math.max(210,a[0]),a[1]-30,92,POP(t,18.85),k>.02&&k<.99?'#ff7a5a':'#fff');});
 kc([[18.67,[-.6,1.55,3.0],[-.62,2.1,-2.4],54],[20.3,[-.7,1.65,2.4],[-.62,2.2,-2.4],54],[21.85,[-.5,1.8,1.75],[-.55,2.25,-2.4],56,L1]],t,.03*Math.sin(t*1.4),t,.01);}
// here she comes
function s17(t){look('gold',V(0,0,8),12);town(t);crowd(t,{t0:6,skip:[4,1,2]});const tc=two(t),z=lerp(9.6,5.6,lin(21.85,23.35,t)),st=tc*12;scaleSet(t,{});const b=bagD(1);
 rima(0,t,V(.05,.02,z),{...b,f:.1,walk:st,y:-Math.abs(Math.sin(st))*16,sway:Math.sin(st),swing:Math.sin(st)*3,head:.05*Math.sin(st),look:[0,0],eyes:t>22.2&&t<22.55?'closed':'open',mouth:t>22.5?'grin':'smile',browR:1,armL:[-150,-330+Math.sin(st)*30],armR:t>22.55?[128,-610]:[150,-330-Math.sin(st)*30],bL:-.6,bR:t>22.55?-.8:.6});
 over.push(c=>{big(c,'ريما',540,300,210,POP(t,22.0,.16),'#ff8ab8',-.04);});F.dof=.7;F.foc=3.6;F.rng=1.4;
 {const d=z-4.05;setCam(V(-.45+Math.sin(t*1.3)*.3,1.15,d+7.6-3.55+.6),V(.03,1.55,z),44,.03*Math.sin(t*2),t,.014,.004);cam.position.z=z+3.5;cam.lookAt(.03,1.62,z);cam.updateMatrixWorld();}}
function s19(t){look('inn',V(0,0,-2),9);town(t);tea(t);const tc=two(t),on=25.95,up=ss(25.5,25.93,tc);scaleSet(t,{v:t<on?6:(6+(t-on)**2*300)%100,num:t<on?'؟':AR(Math.floor(t*210)%90+10),dip:t>on?-.05*(1+.8*spring(t,on,28,7)):0,rays:.2+.3*ss(on,26.5,t)});
 rima(0,t,V(lerp(.95,0,up),lerp(.02,PLATE.y,ss(0,.55,up))+w.plate.position.y+Math.sin(up*Math.PI)*.35,PLATE.z),{f:t<on?-.4:0,look:[t<on?-.5:0,t>on+.1?-1:.4],eyes:t>on?'wide':'happy',mouth:t>on?'grin':'open',browLift:1,squash:.18*spring(t,on,22,8)*(t>on),step:up>0&&up<1?1:0,armL:[-130,-420],armR:[130,-420],bL:-1,bR:1});saydAt(3,t,{look:[-.8,-.1]});burst(V(0,.35,-2.2),t,on,12,'#ffe0b0',{flat:1,r:1.5,s:.5,a:.55,d:.6});
 fly([[25.35,[1.3,.9,1.9],[.2,1.5,-2.5],54],[25.95,[.7,1.0,1.7],[.05,1.9,-2.5],54],[26.6,[-.7,1.3,1.5],[0,2.3,-2.6],54],[26.8,[-1,1.35,1.4],[0,2.35,-2.6],54]],t,.03,t,.01,pulse(t,on,.2)*.025);}
// the needle crawls down... and stops on two
const HIT=28.86;
function s21(t){look('eerie',V(0,0,-2),9);town(t);const q=lin(27.85,HIT,t);scaleSet(t,{v:lerp(64,2,eo(q))+(q<1?Math.sin(t*50)*.8*(1-q):0),num:AR(Math.max(2,Math.round(lerp(64,2,eo(q))))),rays:.5*(1-q),red:1,dip:-.05,chase:1-q*.7});rima(0,t,onPlate(),{look:[0,-1.1],eyes:'wide',mouth:'wavy',browLift:1});
 kc([[27.85,[.3,2.2,-.2],[0,2.95,-2.9],50],[HIT+.1,[.05,2.75,-.85],[0,3.1,-2.9],46,L1]],t,.05*q,t,.006,.003);}
function s22(t){look('eerie',V(0,0,-2),9);town(t);scaleSet(t,{v:2+7*spring(t,HIT,34,6),num:'٢',rays:1.2,hot:.5+.5*pulse(t,HIT,.4),red:1,all:1,dip:-.05,sc:1+.08*spring(t,HIT,22,7)});rima(0,t,onPlate(),{look:[0,-1.1],eyes:'wide',mouth:'o',browLift:1});burst(V(0,3.3,-2.6),t,HIT,22,'#ff5a3a',{r:1.8,s:.15,gl:1,k:3,d:.5,a:1,g:.7});
 kc([[HIT-.06,[.04,2.8,-1.0],[0,3.06,-2.9],50],[29.4,[-.05,2.9,-1.45],[0,3.05,-2.9],44,eo]],t,-.05*ss(HIT,29.3,t),t,.005,pulse(t,HIT,.35)*.06);}
function s23(t){look('eerie',V(0,0,-2),9);town(t);scaleSet(t,{v:2,num:'٢',rays:.7,red:1,all:1,dip:-.05});const h=29.42;hiD(onPlate(),c=>man(c,{...RIMA,look:[0,0],eyes:'wide',mouth:t>h+.05?'ah':'flat',brow:-.9,browLift:1,squash:.05*spring(t,h+.05,24,7),head:Math.sin(t*60)*.012}));F.dof=.6;F.foc=1.6;F.rng=.7;
 kc([[29.38,[.1,2.0,1.1],[0,1.98,-2.56],46],[29.72,[0,2.03,-.45],[0,2.0,-2.56],38,eo],[29.95,[0,2.03,-.55],[0,2.0,-2.56],38]],t,.06*ss(29.4,29.8,t),t,.004,pulse(t,29.45,.4)*.02);}
function s24(t){look('inn',V(0,0,-2),9);town(t);tea(t);const tc=two(t),bang=[31.05,31.28],b=bang.reduce((a,x)=>a+wob(t,x,30,9),0);scaleSet(t,{v:2+b*4,num:'٢',red:1,all:1,dip:-.03,tilt:b*.05});const no=t<30.8;
 rima(0,t,V(no?.0:.12,PLATE.y,PLATE.z),{f:no?Math.sin(tc*15)*.35:-.1,look:no?[0,0]:[-.4,-1],eyes:no?'closed':'wide',mouth:no?talk(t,'wavy'):'grit',brow:no?-.6:.9,head:no?Math.sin(tc*15)*.10:0,armL:no?[-150,-500+Math.sin(tc*20)*20]:[-60,-700+Math.abs(b)*50],armR:no?[120,-560]:[80,-700],bL:-.8,bR:.8,front:no?slipD([120,-560],.15+Math.sin(tc*15)*.1,1.2):null});saydAt(3,t,{eyes:'half',mouth:'flat',look:[-.7,.1]});for(const x of bang)burst(V(.1,2.4,-2.2),t,x,8,'#ffd23f',{r:.8,s:.16,gl:1,k:2,d:.3,a:1});
 kc([[29.9,[-.9,1.5,1.7],[.1,2.05,-2.6],52],[31.5,[.5,1.65,1.35],[.15,2.25,-2.6],52,L1]],t,.03,t,.01,(pulse(t,31.05,.15)+pulse(t,31.28,.15))*.03);}
// cheating: the bag, then the brother
function s25(t){look('inn',V(0,0,-2),9);town(t);tea(t);const tc=two(t),on=32.32,up=ss(31.75,32.3,tc);scaleSet(t,{v:t<on?50:(50+(t-on)**2*260)%100,num:t<on?'؟':AR(Math.floor(t*210)%90+10),dip:t>on?-.10*(1+.8*spring(t,on,24,5)):0,tilt:.05*wob(t,on,22,5)});const st=tc*13;
 rima(0,t,V(lerp(-1.25,0,up),lerp(.02,PLATE.y,ss(0,.5,up))+w.plate.position.y+Math.sin(up*Math.PI)*.18,PLATE.z),{...bagD(1.45,1),f:t<on?.4:0,walk:t<on?st:null,look:[.6,t>on?-1:.2],eyes:t>on?'open':'squeeze',mouth:t>on?'smug':'grit',browR:1,lean:t<on?.10+Math.sin(st)*.05:.04*wob(t,on,16,4),sweat:(tc*1.3)%1+.01,armL:[-66,-400],armR:[66,-400],bL:1,bR:-1,squash:.2*spring(t,on,22,7)*(t>on)});saydAt(3,t,{eyes:'half',look:[-.8,0],mouth:'smug'});burst(V(0,.35,-2.2),t,on,14,'#ffe0b0',{flat:1,r:1.8,s:.55,a:.6,d:.6});
 kc([[31.45,[-1.0,1.0,2.1],[-.4,1.7,-2.5],54],[32.32,[-.4,1.1,1.9],[-.05,1.95,-2.5],53],[33.2,[.5,1.35,1.7],[0,2.2,-2.6],52,L1]],t,-.03,t,.01,pulse(t,on,.25)*.04);}
const two2=(t,h,fn,a)=>{look('inn',V(0,0,-2),9);town(t);const b=t>h;scaleSet(t,{v:b?2+9*spring(t,h,32,6):(t*240)%100,num:b?'٢':AR(Math.floor(t*210)%90+10),red:b,all:b,dip:-.10,rays:b?.8:.3,hot:.6*pulse(t,h,.35),sc:1+.07*spring(t,h,22,7)});fn(b);burst(V(0,3.3,-2.6),t,h,14,'#ff5a3a',{r:1.6,s:.14,gl:1,k:3,d:.45,a:1,g:.7});};
function s26(t){const h=34.28,tc=two(t);two2(t,h,b=>rima(0,t,onPlate(),{...bagD(1.45,1),look:b?[0,0]:[0,-1],eyes:b?'half':'wide',mouth:b?'flat':'grin',brow:b?-.5:0,browLift:b?0:1,armL:[-66,-400],armR:[66,-400],squash:b?.10*spring(t,h,20,6)+.03:0,head:b?-.08:0,sweat:(tc*1.3)%1+.01}));
 kc([[33.15,[.6,1.3,1.6],[0,2.3,-2.6],52],[h,[.2,1.65,1.0],[0,2.08,-2.7],61,ei],[34.95,[-.1,1.7,.75],[0,2.1,-2.7],60,L1]],t,.03,t,.008,pulse(t,h,.3)*.05);}
const broLeg=c=>{c.lineCap='round';c.lineWidth=16;c.strokeStyle=INK;for(const s of[-1,1]){c.beginPath();c.moveTo(s*92,-350);c.quadraticCurveTo(s*112,-268,s*30,-292);c.stroke();c.beginPath();c.moveTo(s*72,-452);c.quadraticCurveTo(s*52,-392,0,-384);c.stroke();}c.beginPath();c.arc(0,-384,16,0,TAU);c.fillStyle=INK;c.fill();};
const broUp=(t,o={})=>c=>{c.save();c.translate(96,-250);c.rotate(.16+.04*Math.sin(two(t)*9));c.beginPath();c.rect(-400,-900,800,715);c.clip();man(c,{...BRO,s:.76,robe:'#7ad0e8',robeD:'#3d86b0',f:-.2,armL:[-150,-300],armR:[-90,-250],...o});c.restore();};
function s27(t){look('inn',V(0,0,-2),9);town(t);tea(t);const tc=two(t),st=tc*11;scaleSet(t,{v:50+Math.sin(t*3)*20});saydAt(3,t,{eyes:'half',mouth:'flat',look:[-.9,0],armR:[34,-560],bR:-1,head:.06});const x=lerp(1.5,.35,lin(34.95,36.0,t));
 rima(0,t,V(x,.02,-1.6),{front:broLeg,back:broUp(t,{eyes:'happy',mouth:'laugh',look:[-.4,-.4]}),f:-.4,walk:st,lean:-.10+Math.sin(st)*.05,look:[-.7,-.2],eyes:'squeeze',mouth:'grit',sweat:(tc*1.6)%1+.01,armL:[-70,-330],armR:[78,-330],y:-Math.abs(Math.sin(st))*10});
 kc([[34.92,[1.2,1.2,2.6],[.75,1.7,-1.8],54],[36.05,[.35,1.25,2.2],[.3,1.85,-2.0],54,L1]],t,.05*Math.sin(t*5),t,.01);}
function s28(t){const h=36.12;two2(t,h,b=>rima(0,t,onPlate(-.12),{front:broLeg,back:broUp(t,{eyes:b?'wide':'happy',mouth:b?'o':'grin',look:[-.2,b?0:-1]}),look:b?[0,0]:[0,-1],eyes:b?'half':'wide',mouth:b?'flat':'grin',brow:b?-.7:0,armL:[-70,-330],armR:[78,-330],squash:b?.12*spring(t,h,20,6)+.05:0}));
 kc([[35.98,[.3,1.5,1.4],[.05,2.35,-2.6],58],[36.35,[.05,1.65,1.15],[.05,2.02,-2.7],61,eo],[36.8,[0,1.68,1.0],[.05,2.03,-2.7],61,L1]],t,-.04,t,.008,pulse(t,h,.3)*.05);}
// nobody gives a year
function s30(t){look('gold',V(0,0,9),13);town(t);crowd(t,{t0:9,skip:[0,1,2,4]});const tc=two(t),z=lerp(3.4,11.0,lin(38.6,40.0,t)),st=tc*17;scaleSet(t,{});
 rima(0,t,V(.35+Math.sin(t*2)*.2,.02,z),{f:.15,walk:st,y:-Math.abs(Math.sin(st))*34,lean:.05*Math.sin(st),look:[0,0],eyes:'wide',mouth:'open',brow:-.7,browLift:1,sway:Math.sin(st)*1.6,swing:Math.sin(st)*6,armL:[-110-Math.sin(st)*60,-330-Math.sin(st)*60],armR:[110-Math.sin(st)*60,-330+Math.sin(st)*60],bL:-1,bR:1,front:slipD([110-Math.sin(st)*60,-330+Math.sin(st)*60],.4,1.1)});
 for(let i=0;i<10;i++){const q=((t*2.4+i/10)%1);part(V(.35+Math.sin(i*7)*.25,.12+q*.4,z-.4-q*2),.35+q*1.1,'#ffe2b0',(1-q)*.45,1,0,i);}
 setCam(V(-.35+Math.sin(t*2)*.4,.85,z+4.1),V(.3,1.45,z),50,.06*Math.sin(t*4),t,.018,.012);}
const FR=[[NOURA,.18,12.5,.80],[KS[1],.92,12.15,.84],[KS[3],1.6,12.6,.82]];
function s31(t){look('gold',V(0,0,13),12);town(t);const tc=two(t);scaleSet(t,{});const beg=t>40.0;
 rima(0,t,V(-1.0,.02,12.9),{f:.45,look:[.8,0],eyes:'wide',mouth:talk(t,'sad'),brow:-1,browLift:1,armL:t>40.9?[-172,-560]:[-88,-420],armR:[165,-450],bL:.8,bR:-.6,lean:.08,squash:t>40.9?.05:0,y:Math.sin(tc*18)*4,front:c=>{if(t>40.85){c.save();c.translate(-172,-560);c.lineWidth=15;c.lineCap='round';c.strokeStyle=INK;c.beginPath();c.moveTo(0,0);c.lineTo(0,-58);c.stroke();c.restore();}}});
 FR.forEach(([b,x,z,s],i)=>who(i+1,V(x,.02,z),b,{s,f:-.35,look:[-.8,.1],eyes:t>41.1?'half':blink(tc,i)?'closed':'open',mouth:t>41.1?'smug':'flat',browR:i%2,head:t>41.1?.05:0,armL:i===1?[-46,-400]:[-88,-290],armR:i===1?[46,-400]:[88,-290],bL:1,bR:-1,y:Math.sin(tc*3+i)*3}));
 over.push(c=>big(c,'سنة؟',330,360,170,POP(t,40.29,.16)*(t<41.5?1:0),'#ffd23f',-.07));
 kc([[40.0,[-.7,1.35,19.4],[.28,1.8,12.4],52],[41.55,[1.1,1.5,18.9],[.3,1.8,12.4],51,L1]],t,.02,t,.012);}
// home
const MUMSIT=(i,t,o={})=>who(i,V(.55,.10,-2.35),MOM,{sit:'box',f:-.2,armL:[-76,-300],armR:[70,-300],bL:.9,bR:-.9,...o});
// the slip drops from her hand; her mother's hand picks it up
function inBed(i,t,o={}){who(i,V(29.3,.72,-2.75),RIMA,{sit:'floor',tails:1,armL:[-62,-250],armR:[62,-250],...o});}
// what she imagines
// night
function s39(t){look('night',V(0,0,20),14);town(t);scaleSet(t,{v:50+Math.sin(t*3)*10});const tc=two(t),st=tc*9,z=lerp(23.5,20.4,lin(51.25,52.65,t));
 rima(0,t,V(-1.1,.02,z),{f:.35,walk:st,y:-Math.abs(Math.sin(st))*12,look:[Math.sin(tc*5)>0?.9:-.9,0],eyes:'wide',mouth:'wavy',browLift:1,squash:.06,head:.04*Math.sin(st),armL:[-90,-420],armR:[104,-330],bL:.8,bR:-.7,front:hammer([104,-330],.5,1.15)});
 kc([[51.25,[1.0,.6,25.9],[-.95,1.5,22],55],[52.65,[.9,.75,24.1],[-1.0,1.3,20.4],51,L1]],t,.05,t,.012);}
function s40(t){look('night',V(0,0,14),14);town(t);scaleSet(t,{});const tc=two(t),st=tc*10,z=lerp(17.5,14.0,lin(52.65,54.1,t));
 rima(0,t,V(.05,.02,z),{f:0,walk:st,y:-Math.abs(Math.sin(st))*16,look:[0,0],eyes:'open',mouth:'grit',brow:1.1,head:.03*Math.sin(st),armL:[-110-Math.sin(st)*30,-330],armR:[96,-430],bL:-.8,bR:.9,sway:Math.sin(st),front:hammer([96,-430],.62,1.3)});for(let i=0;i<6;i++)part(V(Math.sin(i*2.3)*2,.4+i*.12,z+1+Math.cos(i)*2),2.2,'#6a7ad0',.10,1,0,i+t*.1);
 setCam(V(.55,.42,z-3.5),V(.05,1.42,z),52,-.06+.05*Math.sin(t*2),t,.014,.006);cam.updateMatrixWorld();}
function s41(t){look('night',V(0,0,7),14);town(t);w.haze.material.opacity=.7;scaleSet(t,{v:50+Math.sin(t*2)*10,rays:.2});const tc=two(t),st=tc*8,mv=t<54.75,z=mv?lerp(12.8,11.2,lin(54.1,54.75,t)):11.2;const h=t>55.0?[96,-250]:[96,-430];
 rima(0,t,V(-.35,.02,z),{backv:1,walk:mv?st:null,armL:[-90,-280],armR:h,bL:.6,bR:-.7,front:hammer(h,t>55?2.5:.62,1.2),y:t>54.75?-pulse(t,54.78,.2)*18:-Math.abs(Math.sin(st))*10,squash:.04*spring(t,54.8,22,7)*(t>54.8)});
 fly([[54.1,[.7,1.3,16.8],[-.1,1.9,6],50],[54.9,[.5,1.6,15.9],[-.05,2.3,4],50],[55.7,[.45,2.0,12.9],[0,2.5,0],48],[56.35,[.4,2.1,10.3],[0,2.4,-1],46]],t,.02,t,.01);}
// hand in hand
const pair=(t,bk,o={})=>c=>{const tc=two(t),st=tc*7.2,J=[-16,-262+Math.sin(st)*8];const m=(b,dx,q)=>{c.save();c.translate(dx,0);man(c,{...b,...q});c.restore();};const k=.86;
 m(MOM,142,{backv:bk,walk:st,y:-Math.abs(Math.sin(st))*7,armL:[J[0]-142,J[1]],bL:.25,armR:[88+Math.sin(st)*18,-285],bR:-.7,sway:Math.sin(st),...o.m});m(RIMA,-150,{backv:bk,walk:st+Math.PI,y:-Math.abs(Math.sin(st))*9,armR:[(J[0]+150)/k,(J[1])/k],bR:-.25,armL:[-92-Math.sin(st)*18,-280],bL:.7,sway:Math.sin(st),swing:Math.sin(st)*3,...o.r});
 const s=o.sq||0;c.beginPath();c.arc(J[0]-7,J[1],16+s*2,0,TAU);c.arc(J[0]+8,J[1]+2,17+s*3,0,TAU);c.fillStyle=INK;c.fill();if(o.fing){c.strokeStyle='rgba(255,220,190,.55)';c.lineWidth=3;c.lineCap='round';for(let i=0;i<3;i++){c.beginPath();c.arc(J[0]+7,J[1]+2,6+i*4,2.2,3.7);c.stroke();}}};
// morning
function s50(t){look('morn',V(0,0,5),14);town(t);scaleSet(t,{v:50+Math.sin(t*3)*20});const tc=two(t),q=lin(65.75,66.72,t),st=tc*18,z=lerp(9.5,.6,q);rima(0,t,V(lerp(-.4,0,q),.02,z),{backv:1,walk:st,y:-Math.abs(Math.sin(st))*34,lean:.06*Math.sin(st),armL:[-110-Math.sin(st)*60,-360-Math.sin(st)*50],armR:[110-Math.sin(st)*60,-360+Math.sin(st)*50],bL:-1,bR:1,sway:Math.sin(st)*1.5});
 for(let i=0;i<8;i++){const u=((t*2.4+i/8)%1);part(V(Math.sin(i*7)*.25,.12+u*.4,z+.4+u*1.6),.3+u*1.0,'#ffe2b0',(1-u)*.4*(q>0?1:0),1,0,i);}saydAt(3,t,{eyes:'open'});F.rays=.10;F.sun=new T.Vector2(.3,.95);
 fly([[65.35,[1.6,10.6,20],[0,5.6,0],54],[65.9,[.9,5.2,14.5],[0,4.0,0],52],[66.4,[.4,2.2,9.6],[0,2.4,-1],50],[66.72,[.2,1.8,6.2],[0,2.2,-2],50]],t,.03*Math.sin(t*3),t,.012);}
function s51(t){look('morin',V(0,0,-2),9);town(t);const tc=two(t),on=67.02,q=lin(66.72,on,t),y=t<on?Math.sin(q*Math.PI*.96)*1.0+lerp(.5,0,q):0;scaleSet(t,{v:t<on?20:(20+(t-on)**2*420)%100,num:t<on?'؟':'٢',dip:t>on?-.07*(1+.8*spring(t,on,26,6)):0,tilt:.04*wob(t,on,24,5)});
 rima(0,t,V(lerp(1.3,0,q),PLATE.y+y+w.plate.position.y,PLATE.z),{f:-.1,look:[0,t>on?-1:.3],eyes:t>on?'wide':'squeeze',mouth:t>on?'wavy':'grit',browLift:1,brow:-.5,squash:t<on?-.08:.25*spring(t,on,20,6.5),lean:t<on?.18*(1-q):0,step:t<on?1.2:.2,armL:[-130,-480],armR:[130,-480],bL:-1,bR:1});saydAt(3,t,{look:[-.7,0],eyes:'half',mouth:'smile',brow:-.5});burst(V(0,.35,-2.2),t,on,14,'#ffe0b0',{flat:1,r:1.7,s:.5,a:.6,d:.6});
 kc([[66.7,[1.1,2.4,2.2],[.4,2.2,-2.6],54],[on,[.8,1.6,2.0],[.05,1.85,-2.6],54],[67.5,[.1,1.4,1.7],[0,2.2,-2.6],53,L1]],t,-.04,t,.01,pulse(t,on,.25)*.04);}
const UPN=t=>2+40*Math.pow(lin(67.75,69.27,t),1.5);
// behind her, in the light of the door, someone is watching
// the last weighing
const END=78.97;
// ================= NEW ENDING. Shots below run on film time directly.
const steak=(c,x,y,s,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);const P=()=>{c.beginPath();c.moveTo(-150,10);c.bezierCurveTo(-170,-90,-60,-120,20,-104);c.bezierCurveTo(120,-96,176,-40,150,30);c.bezierCurveTo(120,110,30,60,-30,84);c.bezierCurveTo(-90,110,-140,80,-150,10);c.closePath();};stroke2(c,P,'#ffe3cf',14);c.save();c.scale(.80,.76);P();c.fillStyle='#d8344a';c.fill();c.restore();c.save();c.scale(.80,.76);P();c.clip();c.strokeStyle='rgba(255,215,205,.85)';c.lineWidth=11;c.lineCap='round';for(const[a,b,d,e]of[[-120,-30,-60,10],[-50,-80,-20,-20],[60,-70,100,-10],[20,40,80,30]]){c.beginPath();c.moveTo(a,b);c.quadraticCurveTo((a+d)/2+20,(b+e)/2-16,d,e);c.stroke();}c.fillStyle='rgba(90,10,40,.28)';c.beginPath();c.ellipse(40,70,170,60,-.2,0,TAU);c.fill();c.restore();stroke2(c,()=>{c.beginPath();c.ellipse(6,-14,30,24,.2,0,TAU);},'#fff6e6',9);c.beginPath();c.ellipse(6,-14,11,8,.2,0,TAU);c.fillStyle='#e8a08a';c.fill();c.restore();};
const steakD=(h,s=.7,r=0)=>c=>{steak(c,h[0],h[1]-60*s,s,r);c.beginPath();c.arc(h[0],h[1],16,0,TAU);c.fillStyle=INK;c.fill();};
const glowUp=(t,a=1)=>{for(let i=0;i<16;i++){const q=(t*.35+i/16)%1;part(V(Math.sin(i*4.1)*.75,.6+q*3.4,-2.35+Math.cos(i*2.7)*.25),.07+.07*Math.sin(q*3.1),'#ffc24a',a*Math.sin(q*Math.PI)*.85,1.8,1);}};
const two70=t=>2+68*Math.pow(lin(67.75,69.27,t),1.5);
// the boy at the door: there, but never the subject
function nA(t){look('inn',V(0,0,0),12);town(t);const tc=two(t);scaleSet(t,{v:2,num:'٢',red:1,all:1});
 who(1,V(-.12,.02,.55),KID,{f:.12,look:[.35,.55],eyes:blink(tc,.7)?'closed':'half',mouth:'sad',brow:-.8,head:.08,armL:[-76,-290],armR:[70,-290],bL:.6,bR:-.6,y:Math.sin(tc*2)*2});
 rima(0,t,V(.92,.02,-2.0),{f:-.05,look:[-.1,.1],eyes:'wide',mouth:'wavy',brow:-1,browLift:1,armL:[-84,-300],armR:[112,-430],bR:-.8,bL:.7,head:Math.sin(tc*24)*.012,front:slipD([112,-430],.12,1.15)});F.dof=.55;F.foc=3.1;F.rng=1.5;
 kc([[23.68,[.75,1.7,-5.1],[.42,1.75,1],50],[25.35,[.45,1.72,-4.75],[.30,1.74,1],47,L1]],t,.03,t,.009);}
function nB(t){look('inn',V(0,0,0),12);town(t);const tc=two(t);scaleSet(t,{v:2,num:'٢',red:1,all:1,rays:.35});saydAt(3,t,{look:[-.6,.3],eyes:'half',mouth:'flat'});
 rima(0,t,V(.35,.02,-1.5),{f:-.1,look:[0,.8],eyes:'half',mouth:'sad',brow:-1,armL:[-60,-270],armR:[70,-270],bL:.6,bR:-.6,head:.08,front:slipD([70,-270],.2,1)});
 who(1,V(-.98,.02,.75),KID,{backv:1,f:0,armL:[-72,-290],armR:[72,-290],bL:.6,bR:-.6,head:.10,y:Math.sin(tc*2)*2},{tint:new T.Color('#a596c4')});F.dof=.5;F.foc=6.4;F.rng=2.2;
 kc([[25.35,[-.5,1.5,5.4],[.02,1.95,-2.4],50],[26.5,[-.3,1.52,4.9],[.05,1.97,-2.4],50,L1]],t,-.02,t,.01);}
// meat
function nC(t){look('inn',V(0,0,-4),9);town(t);tea(t);const tc=two(t),q=ss(31.8,32.15,t);scaleSet(t,{v:2,num:'٢',red:1});const h=[lerp(-90,-196,q),lerp(-300,-420,q)];saydAt(0,t,{f:-.08,look:t>32.1?[-.8,-.1]:[-.1,.1],eyes:'half',mouth:talk(t,'smile'),browR:1,head:.05*Math.sin(tc*6),armR:[84,-300],armL:h,bL:.8,front:steakD(h,.54,.12*Math.sin(tc*5))});
 F.dof=.6;F.foc=2.6;F.rng=1.4;kc([[31.56,[1.6,1.9,-3.2],[.86,1.85,-6.5],46],[33.0,[.6,1.8,-3.4],[.84,1.85,-6.5],44,L1]],t,-.03,t,.008);}
function nC2(t){look('inn',V(0,0,-2),9);town(t);tea(t);const hit=33.22,tc=two(t),fall=t<hit?lerp(3.0,0,ei(lin(32.95,hit,t))):0,sq=t<hit?-.12:.34*spring(t,hit,24,7);scaleSet(t,{v:50+4*wob(t,hit,30,5),dip:t<hit?0:-.06*(1+spring(t,hit,30,8)*.6),num:'؟',tilt:.03*wob(t,hit,26,6)});
 M[0].draw(V(PLATE.x,PLATE.y+fall+w.plate.position.y,PLATE.z),c=>{c.save();c.scale(1+sq*.6,1-sq);steak(c,0,-110,1.25,t<hit?t*3:.04);c.restore();},{});
 rima(1,t,V(-.98,.02,-1.9),{f:.35,look:[.8,t<hit?-.6:.1],eyes:t<hit?'wide':'half',mouth:t<hit?'o':'flat',browLift:t<hit?1:0,brow:t<hit?0:-.5,armL:[-70,-330],armR:[78,-330],bL:.8,bR:-.8,squash:.10*spring(t,hit,20,8)*(t>hit),y:-pulse(t,hit,.22)*24});
 who(2,V(1.0,.02,-2.0),SAYD,{f:-.35,look:[-.7,.1],eyes:'half',mouth:talk(t,'smug'),browR:1,armL:t<33.05?[-160,-600]:[-120,-360],armR:[80,-300],bL:.8,head:t>33.6?Math.sin(tc*9)*.07:0});burst(V(0,.4,-2.2),t,hit,14,'#ffe0b0',{flat:1,r:1.5,s:.5,a:.55,d:.6});
 kc([[32.95,[.2,1.7,3.2],[0,1.98,-2.6],54],[34.5,[-.12,1.65,2.9],[0,2.0,-2.6],54,L1]],t,.03,t,.008,pulse(t,hit,.28)*.05);}
// Noura laughs, Sara runs
const SARA=KS[3];
function nD(t){look('gold',V(0,0,13),12);town(t);const tc=two(t),l=Math.abs(Math.sin(tc*13));scaleSet(t,{});who(1,V(.78,.02,11.9),SARA,{s:.82,f:-.3,look:[-.7,.1],eyes:'wide',mouth:'wavy',brow:-.6,armL:[-50,-400],armR:[50,-400],bL:.9,bR:-.9});
 hiD(V(-.12,.02,12.8),c=>man(c,{...NOURA,s:.80,f:.05,eyes:Math.sin(tc*6)>0?'squeeze':'happy',mouth:'laugh',head:.13*Math.sin(tc*7),y:-l*22,squash:l*.05,sway:Math.sin(tc*13),armL:[-26,-335],armR:[150,-500+Math.sin(tc*16)*20],bL:.9,bR:-.5}));over.push(c=>big(c,'نورة',540,300,190,POP(t,36.74,.16),'#5fe0d4',-.05));F.dof=.6;F.foc=3.4;F.rng=1.2;
 kc([[36.65,[.35,1.45,16.6],[.06,1.62,12.6],42],[37.36,[-.15,1.45,16.0],[.04,1.60,12.6],42,L1]],t,.05,t,.012);}
function nE(t){look('gold',V(0,0,13),13);town(t);const tc=two(t),q=lin(37.36,38.3,t),st=tc*20,z=lerp(12.3,16.6,q*q*.55+q*.45),x=lerp(.35,.75,q);scaleSet(t,{});const l=Math.abs(Math.sin(tc*13));
 who(1,V(x,.02,z),SARA,{s:.82,f:.2,walk:st,y:-Math.abs(Math.sin(st))*40,lean:.08*Math.sin(st),look:[Math.sin(tc*9)*.5,-.1],eyes:'wide',mouth:'ah',browLift:1,brow:-.6,armL:[-165,-600+Math.sin(st)*36],armR:[165,-600-Math.sin(st)*36],bL:-1,bR:1,sway:Math.sin(st)*2,swing:Math.sin(st)*7});for(let k=0;k<12;k++){const u=(t*2.2+k/12)%1;part(V(x+Math.sin(k*5)*.35,.15+u*.55,z-.3-u*2.2),.4+u*1.5,'#ffe2b0',(1-u)*.6,1,0,k);}
 who(2,V(1.55,.02,11.2),NOURA,{s:.78,eyes:'squeeze',mouth:'laugh',head:.13*Math.sin(tc*7),y:-l*20,armL:[-30,-340],armR:[30,-340],bL:.9,bR:-.9});rima(0,t,V(-.95,.02,12.0),{f:.35,look:[.8,0],eyes:'wide',mouth:'o',brow:-1,browLift:1,armR:[165,-470],armL:[-80,-300],bR:-.5});
 over.push(c=>{const a=proj(V(x,2.35,z));big(c,'سارة',clamp(a[0],300,780),Math.max(250,a[1]-60),180,POP(t,37.44,.14),'#ffb84a',.05);});
 kc([[37.36,[-.5,1.1,20.6],[.25,1.55,12.4],46],[38.3,[-.2,.95,21.2],[.35,1.5,13],46,L1]],t,-.05*Math.sin((t-37)*3),t,.014,.008);}
// night: a dark figure by the scale, then her
function nM41(t){s41(t);const tc=two(t);who(2,V(.62,.02,-1.9),MOM,{backv:1,armL:[-140,-440],armR:[76,-290],bL:.5,bR:-.6,y:Math.sin(tc*2)*2},{tint:new T.Color('#3a2a60')});}
const nightIn=(t,o={})=>{look('night',V(0,0,-1),10);town(t);scaleSet(t,{v:50+Math.sin(t*2.2)*8,rays:.55,hot:.12,...o});glowUp(t,o.gl??.8);};
function nF(t){nightIn(t);const tc=two(t);who(3,V(-1.15,.02,-6.3),SAYD,{f:.3,look:[.7,.1],eyes:'half',mouth:'smile',brow:-.6});
 hiD(V(.72,.02,-1.75),c=>man(c,{...MOM,f:-.32,look:[-.6,-.75],eyes:blink(tc,1.1)?'closed':'wide',mouth:'sad',brow:-1,browLift:.7,armL:[-172,-500],armR:[34,-400],bL:.5,bR:-.9,y:Math.sin(tc*2)*2,head:-.04}));
 kc([[43.5,[-1.1,1.25,2.1],[.2,1.95,-2.5],52],[45.3,[-.55,1.5,1.35],[.28,2.12,-2.5],55,L1]],t,-.03,t,.009);}
function nG(t){nightIn(t,{gl:0,rays:0});const tc=two(t),q=ss(45.3,45.62,tc),x=lerp(-2.15,-1.42,q);
 rima(0,t,V(x,.02,.75),{f:.35,look:[.85,-.05],eyes:'wide',mouth:t>46.1?'o':'flat',brow:-1,browLift:1,lean:.10*q,armL:[-128,-566],bL:-.7,armR:[80,-300],head:.05*q,y:-pulse(t,45.62,.16)*10});F.dof=.35;F.foc=2.8;F.rng=1.6;
 kc([[45.3,[.55,1.65,-2.0],[-1.28,1.72,.6],46],[46.75,[.25,1.68,-1.7],[-1.32,1.76,.6],45,L1]],t,.03,t,.008);}
const duo=(t,p={},m={})=>{who(1,V(-.82,.02,-1.75),SAYD,{f:.32,look:[.75,-.05],eyes:'half',mouth:'flat',brow:-.6,armL:[-80,-300],armR:[80,-300],...p});who(2,V(.84,.02,-1.65),MOM,{f:-.32,look:[-.75,.05],eyes:'open',mouth:'flat',brow:-.9,browLift:.5,armL:[-84,-290],armR:[34,-400],bR:-.9,bL:.7,...m});};
function nI(t){nightIn(t,{rays:.9,hot:.25,gl:1});const tc=two(t),ok=t>47.95;duo(t,{mouth:talk(t,'smile'),head:ok?.10*Math.abs(Math.sin((tc-47.95)*7)):Math.sin(tc*3)*.03,armR:ok?[150,-430]:[128,-390+Math.sin(tc*6)*10],bR:-.6,eyes:ok?'closed':'half'},{eyes:ok?'closed':'wide',mouth:ok?'smile':'sad',armL:[-30,-392],bL:.9,head:ok?.06:0});
 kc([[46.75,[.25,1.45,4.4],[.02,1.9,-2.4],50],[48.8,[-.05,1.55,3.3],[.02,1.98,-2.4],50,L1]],t,.02,t,.01);}
function nJ(t){look('night',V(0,0,10),14);town(t);scaleSet(t,{v:50,rays:.3});const tc=two(t),q=lin(48.8,49.65,t),z=lerp(7,12,q),st=tc*18;const h=[112-Math.sin(st)*30,-330+Math.sin(st)*40];
 rima(0,t,V(.1+Math.sin(t*3)*.15,.02,z),{f:-.12,walk:st,y:-Math.abs(Math.sin(st))*32,lean:.05*Math.sin(st),look:[-.3,.1],eyes:'wide',mouth:'wavy',brow:-1,browLift:1,sway:Math.sin(st)*1.6,swing:Math.sin(st)*6,armL:[-112-Math.sin(st)*60,-330-Math.sin(st)*60],armR:h,bL:-1,bR:1,front:hammer(h,1.9,1.05)});
 setCam(V(-.5+Math.sin(t*2)*.3,.8,z+4.2),V(.1,1.45,z),50,.05*Math.sin(t*4),t,.018,.012);}
function nK(t){look('bed',V(29.5,0,-2),7);indoors();const tc=two(t),b=t>50.28&&t<50.38;inBed(0,t,{look:[tc%1.2<.6?-.35:.35,-.55],eyes:b?'closed':'wide',mouth:'flat',brow:-.9,browLift:1,head:-.03});w.moonB.material.opacity=.34;
 for(let i=0;i<9;i++)part(V(30.1+Math.sin(i*4+t*.4)*.8,.9+((i*.37+t*.08)%1)*2.4,-2+Math.cos(i*3)*.5),.05,'#bcd0ff',.6,2,1);
 kc([[49.6,[28.5,2.2,1.5],[29.35,1.62,-2.75],50],[51.0,[29.0,1.95,.75],[29.3,1.62,-2.75],47,L1]],t,-.05,t,.008);}
// seventy: the same shot as the boy's, with her in it
function n52(t){look('morin',V(0,0,-2),9);town(t);const n=two70(t);scaleSet(t,{v:n+Math.sin(t*46)*.8,num:AR(Math.floor(n)),rays:.2+n/70*.8,dip:-.05,tilt:Math.sin(t*44)*.01});rima(0,t,onPlate(),{look:[0,-1.1],eyes:'wide',mouth:'o',browLift:1});
 kc([[68.2,[.4,2.3,-.1],[0,3.0,-2.9],50],[68.8,[-.25,2.75,-.7],[0,3.1,-2.9],49,L1]],t,.06*Math.sin((t-67.4)*3),t,.006,.004);}
function n53(t){look('morin',V(0,0,-2),9);town(t);const n=two70(t),tc=two(t);scaleSet(t,{v:n+Math.sin(t*46)*.8,num:AR(Math.floor(n)),rays:.8+n/70*.5,hot:.3,dip:-.05});rima(0,t,onPlate(),{look:[0,-1.1],eyes:'wide',mouth:t>68.9?'ah':'grin',browLift:1,armL:[-70,-520-Math.sin(tc*20)*8],armR:[70,-520+Math.sin(tc*20)*8],bL:.9,bR:-.9,y:-Math.abs(Math.sin(tc*14))*8});
 fly([[68.7,[-1.1,1.4,1.0],[0,2.1,-2.7],60],[69.0,[-.4,1.45,1.15],[0,2.12,-2.7],60],[69.3,[-.2,1.55,1.15],[0,2.12,-2.7],60]],t,-.06,t,.01,.006);}
function n10(t){look('morin',V(0,0,-2),9);town(t);const h=11.66,tc=two(t);scaleSet(t,{v:70+18*spring(t,h,26,6)*(t>h),num:t<h?'٦٩':'٧٠',dip:-.08,all:t>h,rays:.3+1.1*ss(h-.08,h+.08,t),hot:.7*pulse(t,h,.4),sc:1+.08*spring(t,h,22,7)});
 rima(0,t,V(0,PLATE.y-.08,PLATE.z),{f:0,look:[0,0],eyes:'happy',mouth:'laugh',browLift:1,squash:.16*spring(t,h,20,7)*(t>h),y:t>h?-Math.abs(Math.sin((tc-h)*11))*40:0,armL:[-120,-620],armR:[120,-620],bL:-.6,bR:.6});confetti(t,h,540,560,54,9);
 kc([[11.4,[-.5,1.45,1.9],[0,2.2,-2.6],50],[h,[-.15,1.6,1.15],[0,2.12,-2.7],60,ei],[12.6,[.18,1.65,.95],[0,2.15,-2.7],58,L1]],t,.05*ss(h,h+.4,t),t,.006,pulse(t,h,.3)*.05);}
// she flies home
function nL(t){look('morn',V(0,0,18),24);town(t);const tc=two(t),q=lin(54.5,55.3,t),x=Math.sin(q*3.2)*.8-.2,y=5.0+Math.sin(q*2.6)*1.5,z=lerp(9,20,q);scaleSet(t,{});
 rima(0,t,V(x,y,z),{f:.15*Math.sin(q*6),eyes:'happy',mouth:'laugh',lean:-.22+.3*q,step:1.3,sway:Math.sin(tc*10)*2,swing:Math.sin(tc*10)*8,armL:[-190,-480+Math.sin(tc*14)*50],armR:[190,-480-Math.sin(tc*14)*50],bL:-.7,bR:.7},{sh:0});
 for(let i=0;i<30;i++){const u=(t*1.1+i/30)%1;part(V(x+Math.cos(i*2.4+t*3)*(.3+u*.8),y+1.0+Math.sin(i*3)*.5,z-.2-u*4.5),.22*(1-u)+.05,i%3?'#ffd060':'#ff8ab8',1-u,2.6,1);}F.rays=.12;F.sun=new T.Vector2(.3,.9);
 setCam(V(x*.4+.4,y-.9,z+4.3),V(x*.8,y+1.0,z),56,.12*Math.sin((t-54.4)*4),t,.014);}
const homeM=t=>{look('homem',V(0,0,-1),8);indoors();};
function nM(t){homeM(t);const tc=two(t),q=ss(55.25,55.72,t),hug=t>55.72,st=tc*15,j=hug?wob(t,55.72,14,5):0;
 who(1,V(.46+j*.05,.02,-.5),MOM,{f:-.3,look:hug?[-.4,.6]:[-.7,.3],eyes:hug?(t>56.35?'open':'happy'):'wide',mouth:hug?'smile':'o',brow:-.6,browLift:hug?.3:1,armL:hug?[-150,-430]:[-130,-430],armR:hug?[-110,-360]:[100,-340],bL:.6,bR:.8,lean:.04*j,squash:.05*spring(t,55.72,18,6)*hug});
 rima(0,t,V(lerp(-2.3,-.18,q)+j*.05,.02,lerp(.4,-.4,q)),{f:.4,look:[.6,-.6],walk:hug?null:st,y:hug?-Math.abs(Math.sin(tc*9))*8:-Math.abs(Math.sin(st))*30,eyes:hug?'happy':'happy',mouth:hug?talk(t,'grin'):'laugh',armL:hug?[40,-400]:[-150,-480],armR:hug?[120,-420]:[170,-500],bL:-.5,bR:-.5,lean:hug?.10:.10,head:hug?.08:0});
 kc([[55.25,[-.3,1.45,4.4],[-.05,1.72,-1],46],[55.75,[-.05,1.5,3.9],[.1,1.78,-1],44,eo],[56.95,[.12,1.5,3.5],[.14,1.78,-1],44,L1]],t,.03,t,.012,pulse(t,55.72,.2)*.03);}
function nN(t){homeM(t);const tc=two(t);hiD(V(.35,.02,-.5),c=>man(c,{...MOM,f:-.12+.08*Math.sin((t-56.9)*7),look:[-.5,.35],eyes:t>57.72&&t<57.84?'closed':'wide',mouth:env(t)>.07?'o':'smile',brow:-1,browLift:.7,head:t>57.2?.09*Math.sin((tc-57.2)*8):0,armL:[-120,-370],armR:[60,-400],bL:.7,bR:-.9}));F.dof=.75;F.foc=2.3;F.rng=.8;
 kc([[56.9,[-.05,1.72,2.1],[.33,1.80,-.5],42],[58.1,[.16,1.76,1.75],[.35,1.84,-.5],40,L1]],t,.03,t,.006);}
// what the old man really told her that night
function nO(t){nightIn(t,{rays:.8,gl:.9});const tc=two(t),k=t>58.76;duo(t,{mouth:k?'smile':talk(t),eyes:k?'closed':'half',armR:[158,-500],bR:-.8,armL:[-80,-300],front:c=>{c.lineWidth=15;c.lineCap='round';c.strokeStyle=INK;c.beginPath();c.moveTo(158,-500);c.lineTo(158,-558);c.stroke();}},{eyes:'wide',mouth:k?'o':'sad',browLift:k?1:.4,armR:k?[40,-486]:[34,-400],y:-pulse(t,58.78,.2)*18});
 over.push(c=>{const g=c.createRadialGradient(540,860,430,540,860,1130);g.addColorStop(0,'rgba(233,230,255,0)');g.addColorStop(.62,'rgba(233,230,255,.25)');g.addColorStop(1,'rgba(233,230,255,.98)');c.fillStyle=g;c.fillRect(0,0,W,HH);});
 kc([[58.1,[-.4,1.5,3.3],[.0,1.88,-2.3],54],[59.9,[.15,1.58,2.7],[.0,1.94,-2.3],55,L1]],t,.03,t,.009);}
function nP(t){look('morn',V(0,0,14),15);town(t);scaleSet(t,{});crowd(t,{t0:3,skip:[0,1,2,4,6]});const tc=two(t),q=lin(59.9,61.55,t),z=lerp(23,11.5,q),st=tc*18,x=.25;
 rima(0,t,V(x,.02,z),{f:-.3,walk:st,y:-Math.abs(Math.sin(st))*34,lean:-.06+.05*Math.sin(st),look:[-.3,0],eyes:'wide',mouth:'open',brow:-.8,browLift:1,sway:Math.sin(st)*1.8,swing:Math.sin(st)*7,armL:[-112-Math.sin(st)*62,-340-Math.sin(st)*60],armR:[112-Math.sin(st)*62,-340+Math.sin(st)*60],bL:-1,bR:1});
 for(let i=0;i<10;i++){const u=((t*2.4+i/10)%1);part(V(x+Math.sin(i*7)*.25,.12+u*.4,z+.4+u*2),.35+u*1.1,'#ffe2b0',(1-u)*.45,1,0,i);}F.rays=.12;F.sun=new T.Vector2(.6,.9);
 setCam(V(lerp(-.75,-.55,q),.95,z-3.7),V(x-.05,1.5,z),50,-.05*Math.sin(t*4),t,.018,.012);}
function nQ(t){look('morin',V(0,0,1),12);town(t);const tc=two(t),q=eo(lin(61.55,61.95,t)),on=61.95;scaleSet(t,{v:2,num:'٢',red:1,all:1});
 rima(0,t,V(.0,.02,lerp(4.5,.7,q)),{f:.05,look:[.15,.05],eyes:'wide',mouth:t>62.05?'o':'open',brow:-.6,browLift:1,walk:t<on?tc*18:null,lean:.10*wob(t,on,14,5),squash:.12*spring(t,on,18,6)*(t>on),armL:[-140,-400],armR:[140,-400],bL:-1,bR:1,y:-Math.abs(Math.sin(tc*8))*6});for(let i=0;i<8;i++){const u=lin(61.8,62.4,t);part(V(Math.sin(i*2)*.6*(1+u),.15+u*.3,.9+Math.cos(i)*.3),.3+u,'#ffe2b0',(1-u)*.5*(t>61.8),1,0,i);}
 kc([[61.55,[.85,1.55,-4.6],[.12,1.72,1],48],[62.35,[.72,1.6,-3.9],[.10,1.72,1],42,eo]],t,.02,t,.01,pulse(t,on,.2)*.03);}
const boy2={brow:-.8,browLift:.3,eyes:'half',mouth:'flat'};
function nQ2(t){look('morin',V(0,0,-2),9);town(t);const tc=two(t),dn=ss(62.75,63.3,tc);scaleSet(t,{v:2,num:'٢',red:1,dip:-.05*(1-dn),chase:.4});
 who(1,V(lerp(0,-.98,dn),lerp(PLATE.y+w.plate.position.y,.02,ss(.35,1,dn))+Math.sin(dn*Math.PI)*.10,lerp(PLATE.z,-1.75,dn)),KID,{...boy2,f:t<63.3?-.25:.2,look:t>63.45?[.6,-.1]:[-.2,.8],mouth:t>63.55?'smile':'flat',step:dn>0&&dn<1?.9:0,armL:dn>0&&dn<1?[-120,-360]:[-76,-290],armR:dn>0&&dn<1?[120,-360]:[76,-290],bL:.6,bR:-.6,head:t>63.45?0:.08,squash:.10*spring(t,63.3,20,7)*(t>63.3)});saydAt(3,t,{look:[-.8,.3],eyes:'half',mouth:'sad',brow:-1});
 rima(0,t,V(.92,.02,.35),{backv:1,armL:[-84,-290],armR:[84,-290],bL:.7,bR:-.7,y:Math.sin(tc*5)*3});F.dof=.25;F.foc=5;F.rng=3;
 kc([[62.35,[-.35,1.5,4.0],[.0,2.0,-2.4],52],[64.1,[-.1,1.55,3.4],[-.02,2.02,-2.4],52,L1]],t,.02,t,.009);}
function nR(t){look('morin',V(0,0,-2),9);F.vig=lerp(.42,.8,ss(64.9,65.4,t));F.expo=lerp(1,.88,ss(64.9,65.5,t));town(t);const h=64.93;scaleSet(t,{v:2,num:'٢',red:1,all:t>h?1:0,chase:t>h?.8:.4,rays:.15,hot:.35*pulse(t,h,.4)});const tc=two(t);
 who(1,V(-.72,.02,-1.9),KID,{...boy2,f:.1,look:[0,.7],mouth:'flat',armL:[-60,-280],armR:[60,-280],bL:.6,bR:-.6,head:.09});
 kc([[64.1,[-.35,1.7,1.7],[-.12,2.12,-2.6],56],[64.78,[-.28,1.75,1.5],[-.1,2.15,-2.6],56,L1],[65.0,[.02,2.82,-1.25],[0,2.98,-2.9],46,ei],[66.1,[0,2.84,-1.4],[0,2.97,-2.9],43,L1]],t,.02,t,.004,pulse(t,65.0,.2)*.02);}
// the roof
const ROOF={x:-4.62,y:10.6,z:12.6};
function nS(t){look('sunset',V(-4,8,12),20);town(t);const tc=two(t),bk=ss(67.3,67.85,tc),x=lerp(ROOF.x,ROOF.x-.95,bk),y=lerp(ROOF.y+.63,ROOF.y+.02,ss(.35,1,bk))+Math.sin(bk*Math.PI)*.10;scaleSet(t,{});
 who(0,V(x,y,ROOF.z),KID,{f:.38,look:t<67.1?[.6,.75]:[.3,.1],eyes:t>67.02&&t<67.2?'closed':'half',mouth:t>67.75?'smile':'flat',brow:-.7,browLift:.4,step:bk>0&&bk<1?.9:0,armL:bk>0&&bk<1?[-120,-340]:[-74,-285],armR:bk>0&&bk<1?[110,-340]:[74,-285],bL:.6,bR:-.6,lean:t<67.3?.03*Math.sin(tc*2.4):-.05*Math.sin(bk*Math.PI),sway:Math.sin(tc*3)});F.rays=.16;F.sun=new T.Vector2(.72,.62);
 kc([[66.0,[-3.6,12.3,19.6],[-4.3,12.55,12],46],[68.3,[-4.5,12.35,17.7],[-5.0,12.3,12],46,L1]],t,.02,t,.012);}
// line 7 of the new script: he leaps from roof to roof (the same ledge the film ends on)
function jA(t){look('gold',V(-4,8,12),20);town(t);const tc=two(t),d=12.62,p=ss(12.36,d,tc),cr=ss(12.95,13.2,tc)*(1-ss(13.28,13.4,tc)),go=lin(13.3,13.62,t);scaleSet(t,{});
 who(0,V(ROOF.x+go*1.5,ROOF.y+.63+Math.sin(go*1.4)*1.5,ROOF.z),KID,{f:.38,shades:1,shY:lerp(-190,0,p)+10*spring(t,d,26,8)*(t>d),eyes:'half',mouth:t>13.25?'laugh':t>d?'grin':'smug',browR:1,look:[.6,0],head:.10*wob(t,d,16,6)*(t>d),squash:.30*cr-.10*go,lean:.10*cr+.25*go,step:go>0?1.5:.3*cr,armL:go>0?[-170,-590]:[-120-20*cr,-330+50*cr],armR:go>0?[170,-590]:[lerp(100,130,p),lerp(-560,-330,p)+50*cr],bL:-.7,bR:.7,sway:go>0?-2:Math.sin(tc*9)});
 if(t>d&&t<d+.4)over.push(c=>{const[x,y]=proj(V(ROOF.x+.3,ROOF.y+2.6,ROOF.z+.05)),q=lin(d,d+.4,t);c.translate(x,y);c.rotate(q*1.2);c.beginPath();for(let i=0;i<8;i++){const r=i%2?14:92*Math.sin(q*Math.PI);c.lineTo(Math.cos(i*TAU/8)*r,Math.sin(i*TAU/8)*r);}c.closePath();c.fillStyle='#fffbe0';c.fill();});
 for(let i=0;i<8;i++)part(V(ROOF.x-.2+Math.sin(i*5)*.4,ROOF.y+.7+go*.3,ROOF.z+.1),.3+go*.8,'#ffe2b0',.5*Math.sin(go*Math.PI),1,0,i);F.rays=.12;F.sun=new T.Vector2(.75,.85);
 kc([[12.22,[-3.4,12.0,18.2],[-4.35,12.45,12],46],[13.1,[-3.8,12.2,17.2],[-4.45,12.45,12],45,L1],[13.62,[-3.5,12.2,17.6],[-3.7,12.9,12],48]],t,-.03,t,.01);}
function jB(t){look('gold',V(0,8,12),22);town(t);const tc=two(t),a=13.5,b=15.02,u=lin(a,b,t),land=t>=b,x=land?5.1:lerp(-3.9,5.1,u),y=land?9.6+.62:lerp(11.7,10.22,u)+Math.sin(u*Math.PI)*2.7,fl=Math.sin(u*Math.PI);scaleSet(t,{});
 who(0,V(x,y,12.6),KID,{f:.35,shades:1,look:[.6,.2],eyes:'open',mouth:'laugh',lean:land?.06*wob(t,b,18,6):lerp(-.22,.24,u),squash:land?.26*spring(t,b,20,7):-.10*fl,step:land?.4:1.7,armL:land?[-120,-620]:[-175,-600+Math.sin(tc*14)*34],armR:land?[120,-620]:[175,-600-Math.sin(tc*14)*34],bL:-.8,bR:.8,sway:land?0:-2.2},{sh:0});
 if(!land)for(let i=1;i<8;i++){const v=u-i*.045;if(v>0)part(V(lerp(-3.9,5.1,v),lerp(11.7,10.22,v)+Math.sin(v*Math.PI)*2.7+1.0,12.5),.62-i*.055,'#fff0d0',.42*(1-i/8),1,0,i);}
 burst(V(5.1,10.3,12.8),t,b,14,'#ffe2b0',{flat:1,r:1.3,s:.5,a:.65,d:.6});F.rays=.15;F.sun=new T.Vector2(.25,.9);
 fly([[13.5,[-2.2,10.2,21.0],[-3.1,12.7,12.6],54],[14.2,[-.5,10.0,20.6],[.1,13.6,12.6],56],[15.0,[2.0,10.4,20.2],[4.1,11.7,12.6],54],[15.8,[2.3,10.6,19.6],[4.4,11.3,12.6],52]],t,.10*Math.sin((t-13.5)*1.9),t,.012,pulse(t,b,.22)*.04);}
// (not in the film) the leap for «يقفز من السطوح», if line 7 of the opening may change
function nX(t){look('gold',V(-1,8,12),20);town(t);const tc=two(t);scaleSet(t,{});who(0,V(-1.6,12.0,13),KID,{f:.35,shades:1,look:[.6,.2],eyes:'open',mouth:'laugh',lean:.24,step:1.6,armL:[-170,-600+Math.sin(tc*14)*30],armR:[170,-600-Math.sin(tc*14)*30],bL:-.8,bR:.8,sway:-2},{sh:0});for(let i=0;i<9;i++){const u=i/9;part(V(-2.0-u*2.4,12.1+Math.sin(u*2)*.4,12.9),.7*(1-u*.4),'#fff0d0',.5*(1-u),1,0,i);}F.rays=.14;F.sun=new T.Vector2(.3,.85);
 setCam(V(-.9,10.3,18.6),V(-1.75,12.55,12.8),54,-.09,t,.01);}
// a kept shot runs on the clock it was drawn for: film time a = its own time b, at speed k
const at=(f,a,b,k=1)=>{if(k===1)b=a+Math.round((b-a)*30)/30;return t=>f(b+(t-a)*k);},BLACK=68.12;
const SH=[[0,1.24,s0],[1.24,2.98,s1],[2.98,4.1,s2],[4.1,5.2,s3],[5.2,6.12,s4],[6.12,7.4,s5],[7.4,8.62,s6],[8.62,9.5,s7],[9.5,10.36,s8],[10.36,11.4,s9],[11.4,12.22,s10],[12.22,13.5,jA],[13.5,15.66,jB],[15.66,17.23,at(s15,15.66,16.95)],[17.23,20.3,at(s16,17.23,18.67)],[20.3,20.95,at(s17,20.3,21.9)],[20.95,21.63,at(s19,20.95,25.55)],[21.63,22.58,at(s21,21.63,27.85)],[22.58,23.16,at(s22,22.58,28.8)],[23.16,23.68,at(s23,23.16,29.38)],[23.68,25.35,nA],[25.35,26.45,nB],[26.45,28.05,at(s24,26.45,30.0)],[28.05,29.0,at(s25,28.05,31.59)],[29.0,29.73,at(s26,29.0,33.87)],[29.73,30.79,at(s27,29.73,34.92)],[30.79,31.56,at(s28,30.79,35.98)],[31.56,32.95,nC],[32.95,34.45,nC2],[34.45,35.5,at(s30,34.45,38.65)],[35.5,36.65,at(s31,35.5,40.0)],[36.65,37.36,nD],[37.36,38.3,nE],[38.3,40.0,at(s39,38.3,51.25,.82)],[40.0,41.7,at(s40,40.0,52.65,.85)],[41.7,43.5,at(nM41,41.7,54.2)],[43.5,45.3,nF],[45.3,46.75,nG],[46.75,48.8,nI],[48.8,49.6,nJ],[49.6,50.95,nK],[50.95,52.0,at(s50,50.95,65.45,1.2)],[52.0,52.65,at(s51,52.0,66.72)],[52.65,53.1,at(n52,52.65,68.29)],[53.1,53.62,at(n53,53.1,68.74)],[53.62,54.5,at(n10,53.62,11.62)],[54.5,55.25,nL],[55.25,56.9,nM],[56.9,58.1,nN],[58.1,59.9,nO],[59.9,61.55,nP],[61.55,62.35,nQ],[62.35,64.1,nQ2],[64.1,66.0,nR],[66.0,999,nS],[1000,1001,nX]];
// quick whip pans: [cut time, x, y]; short ghost dissolves: [cut time, length]
const WHIP=[[1.24,1,0],[2.98,-1,0],[6.12,1,0],[10.36,-1,0],[12.22,1,0],[15.66,1,0],[20.3,-1,0],[28.05,1,0],[29.73,-1,0],[34.45,-1,0],[38.3,-1,0],[48.8,1,0],[52.0,0,1],[59.9,-1,0]],GHOST=[[5.2,.1],[9.5,.12],[17.23,.16],[23.68,.14],[49.6,.2],[50.95,.24],[55.25,.16],[58.1,.24],[66.0,.24]];

// ---- captions: at most two words, swapped on one frame at the word
const caps=[];for(let i=0;i<D.W.length;i++){const q=D.W[i];let j=0;while(j<q.length){let n=1;const a=q[j][1],b=q[j+1]&&q[j+1][1];if(b&&!/[،.:؟!…]$/.test(a)&&(a+b).length<=13&&q[j+1][0]-q[j][0]<.75)n=2;caps.push([q[j][0],q.slice(j,j+n).map(z=>z[1]).join(' ').replace(/[،.:]/g,'')]);j+=n;}if(!D.L[i+1]||D.L[i+1][0]-D.L[i][1]>.3)caps.push([D.L[i][1]+.2,'']);}
caps[0][0]=0;caps.sort((a,b)=>a[0]-b[0]);window.caps=caps;
function caption(t){let s='',t0=0;for(const[a,x]of caps)if(t>=a-.02){s=x;t0=a;}if(!s)return;X.save();const y=1376;let z=94;X.font=`900 ${z}px Cairo`;X.direction='rtl';X.textAlign='center';X.lineJoin='round';const m=X.measureText(s).width;if(m>900){z*=900/m;X.font=`900 ${z}px Cairo`;}X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=8;X.shadowOffsetX=5;X.shadowOffsetY=8;X.strokeStyle='#0d090c';X.lineWidth=25;X.strokeText(s,540,y);X.shadowColor='transparent';X.fillStyle='#fff';X.fillText(s,540,y);X.restore();}
const STORY_END=+(new URLSearchParams(location.search).get('end')||75.5);
const FAST=[[.12,1.1,7]];// camera flights that get true sub-frame blur
let restore=[];
function reset(){M.forEach(m=>m.m.visible=false);EX.forEach(m=>m.m.visible=false);HI.m.visible=false;w.slip.visible=false;w.street.visible=true;w.home.visible=false;w.parts.forEach(m=>m.visible=false);np=0;if(w.ramp)w.ramp.visible=false;w.cars.forEach(c=>c.visible=true);restore.forEach(f=>f());restore=[];over=[];}
function gl(fn,t,a){reset();fn(t);let wx=0,wy=0;for(const[c,x,y]of WHIP){const d=t-c,L=.15;if(Math.abs(d)<L){const k=(1-Math.abs(d)/L)**2,s=d<0?1:-1;cam.rotateY(-x*k*s*.75);cam.rotateX(y*k*s*.5);wx+=x*k*.42;wy+=y*k*.42;}}cam.updateMatrixWorld();
 for(const b of[...M,...EX,HI])if(b.m.visible)b.m.rotation.y=Math.atan2(cam.position.x-b.m.position.x,cam.position.z-b.m.position.z);
 const dir=V(0,0,-1).applyQuaternion(cam.quaternion).add(cam.position);R.shadowMap.needsUpdate=true;scene.background=null;mir.render(scene,cam,dir,[...w.floors,w.decal,w.motes]);post.render(scene,cam,{...F,whip:new T.Vector2(wx,wy),seed:Math.floor(t*30)%97});X.globalAlpha=a;X.drawImage(gc,0,0);X.globalAlpha=1;}
export function frame(n){RT=n/30;const t=story(RT),i=SH.findIndex(s=>t>=s[0]-1e-6&&t<s[1]-1e-6),s=SH[i];X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;const f=FAST.find(q=>t>=q[0]-1e-6&&t<q[1]),sub=f?f[2]:1,g=GHOST.find(q=>t>=q[0]&&t<q[0]+q[1]);
 if(g&&i>0&&sub===1){gl(SH[i-1][2],t,1);gl(s[2],t,clamp((t-g[0]+.034)/g[1]));}else for(let k=0;k<sub;k++)gl(s[2],t+(sub>1?(k/sub-.33)/30*.8:0),1/(k+1));
 over.forEach(f=>{X.save();f(X);X.restore();});if(t>=BLACK&&t<1000){X.fillStyle='#000';X.fillRect(0,0,W,HH);}caption(RT);}
window.shot=n=>{frame(n);return cv.toDataURL('image/jpeg',.93).slice(23);};window.TOTAL=Math.round(STORY_END*30);window.ready=1;
