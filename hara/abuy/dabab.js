// Sets for «ليلة الضباب»: the fog itself (slices of one drifting noise, stacked in front of whatever camera looks at it), the posters, the neighbours' door, hands from close up.
import {T,pl,cvs,rnd} from './sets.js';
import {INK,TAU,stroke2,man,lerp} from './cast.js';
import {Kt} from './mizan.js';
export const NAS=18;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
// ================= PEOPLE. Noura is one drawing in every shot: green dress, two braids, white ribbons
export const NOU={hat:'none',hairShape:'girl',tails:0,braid:1,bow:'#ffffff',hair:'#3a2115',dress:'frock',robe:'#35b463',robeD:'#176a38',skin:'#f0c096',skinD:'#c98a63',s:.86};
export const UMNO={hat:'hijab',hij:'#e0a53a',dress:'jalabiya',robe:'#7a4aa0',robeD:'#46246a',trim:'#ffe9b0',skin:'#d99a68',skinD:'#a5663f',brow:0};
// ================= HANDS, big, drawn straight on the picture. a: the one that comes from the left. b: from the right
// q: {x,y,s,r, gap (0 clasped), pull, a:{sl,sd,tr}, b:{sl,sd,tr}, cold, fog, grip, t}
const RIM_='#8d84b8';
export const PINK={sl:'#f2799e',sd:'#b8456f',tr:'#ffd76a'},BLUE={sl:'#3f8fe0',sd:'#1f569c',tr:'#8cc4ff'},GREEN={sl:'#35b463',sd:'#176a38',tr:'#ffffff'},PURP={sl:'#7a4aa0',sd:'#46246a',tr:'#ffe9b0'};
const armB=(c,x0,y0,x1,y1,wd,col,sl,k=.62,dark=INK)=>{const a=Math.atan2(y1-y0,x1-x0),L=Math.hypot(x1-x0,y1-y0);c.save();c.translate(x0,y0);c.rotate(a);c.lineCap='round';for(const[w,cc]of[[wd+11,RIM_],[wd,dark]]){c.lineWidth=w;c.strokeStyle=cc;c.beginPath();c.moveTo(L*k-40,0);c.quadraticCurveTo(L*.8,wd*.10,L,0);c.stroke();}
 const w1=wd*1.35,w2=wd*1.62,X=L*k,g=c.createLinearGradient(0,-w2,0,w2);g.addColorStop(0,sl.sl);g.addColorStop(.45,sl.sl);g.addColorStop(1,sl.sd);c.beginPath();c.moveTo(-60,-w1);c.lineTo(X-6,-w2);c.quadraticCurveTo(X+16,0,X-6,w2);c.lineTo(-60,w1);c.closePath();c.fillStyle=g;c.fill();c.lineWidth=15;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
 c.save();c.clip();c.strokeStyle='rgba(20,8,40,.25)';c.lineWidth=11;for(const u of[.16,.36,.56]){c.beginPath();c.moveTo(X*u,-w1);c.quadraticCurveTo(X*u+26,0,X*u-10,w1);c.stroke();}c.fillStyle='rgba(255,255,255,.22)';c.fillRect(-60,-w1*.82,X+60,w1*.22);c.restore();
 c.beginPath();c.moveTo(X-34,-w2-3);c.lineTo(X-2,-w2-5);c.quadraticCurveTo(X+20,0,X-2,w2+5);c.lineTo(X-34,w2+3);c.quadraticCurveTo(X-14,0,X-34,-w2-3);c.closePath();c.fillStyle=sl.tr;c.fill();c.lineWidth=10;c.strokeStyle=INK;c.stroke();c.restore();};
const finger=(c,p,wd,col=INK,rim=RIM_)=>{c.lineCap=c.lineJoin='round';for(const[w,cc]of[[wd+10,rim],[wd,col]]){c.lineWidth=w;c.strokeStyle=cc;c.beginPath();c.moveTo(...p[0]);c.quadraticCurveTo(...p[1],...p[2]);c.stroke();}};
const ball=(c,x,y,r,col=INK,rim=RIM_)=>{c.beginPath();c.ellipse(x,y,r,r*.92,0,0,TAU);c.fillStyle=col;c.fill();c.lineWidth=5.5;c.strokeStyle=rim;c.stroke();};
export const mixc=(a,b,k)=>'#'+new T.Color(a).lerp(new T.Color(b),clamp(k)).getHexString(T.SRGBColorSpace);
export const wisp=(c,x,y,r,a,col='235,242,255')=>{if(a<=.003||r<1)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(.45,`rgba(${col},${a*.55})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);};
export const hands=(c,q)=>{const t=q.t||0,S=q.s||1,gp=q.gap||0,cold=q.cold||0,A=q.a||PINK,B=q.b||BLUE,gr=q.grip||0,bs=q.bs||.80;c.save();c.translate(q.x??540,q.y??880);c.rotate(q.r||0);c.scale(S,S);
 const dx=gp*1.0,dy=gp*.25,col=mixc(INK,'#9fb4dc',cold*.62),rim=mixc(RIM_,'#ffffff',cold*.8);
 // the small one, behind
 if(!q.noB){c.save();c.translate(dx,dy);armB(c,q.bx??620,q.by??-760,46,-44,64*bs,null,B,.60,col);const br=74*bs+4;
  if(gp>40||q.open){for(let i=0;i<4;i++){const a=2.35+i*.27+(q.open||0)*0;finger(c,[[14+Math.cos(a)*30,-6+Math.sin(a)*30],[14+Math.cos(a)*(br+16),-6+Math.sin(a)*(br+16)],[14+Math.cos(a+.10)*(br+52),-6+Math.sin(a+.10)*(br+52)]],27*bs,col,rim);}}
  ball(c,18,-6,br,col,rim);if(q.noFg!==1&&!(gp>40))finger(c,[[60,-26],[42,48],[-20,66]],30*bs,col,rim);c.restore();}
 // hers, over it
 c.save();c.translate(-dx,-dy*.5);armB(c,q.ax??-640,q.ay??-800,-52,-50,64,null,A,.62);ball(c,-34,-6,80);
 const o=clamp(gp/120+(q.uncurl||0));for(let i=0;i<4;i++){const y=-50+i*37,k=1-gr*.10,fx=lerp(82-Math.abs(i-1.4)*9,64+i*2,o)*k,cx=lerp(48,30,o);finger(c,[[-38,y*.75],[cx,y-30*(1-o)-6],[lerp(fx-24,fx+34,o),lerp(y+16,y+6+i*9,o)]],35);}
 finger(c,[[-50,-46],[lerp(-6,10,o),-104],[lerp(48,70,o),lerp(-70,-108,o)]],35);c.restore();
 c.restore();};
// fog that comes off a hand
export const leak=(c,t,x,y,k=1,o={})=>{const n=o.n||16;for(let i=0;i<n;i++){const u=(t*(o.v||.42)+i/n)%1,s=Math.sin(i*7.3),px=x+s*(o.w||70)*(1+u*1.1)+Math.sin(t*1.7+i)*20*u,py=y-(o.dir??1)*u*(o.h||330)+Math.cos(i*3.1)*26;wisp(c,px,py,(34+u*105)*(o.s||1),.40*k*Math.sin(Math.min(1,u*1.25)*Math.PI)*(1-u*.35),o.col);}};
// one thin thread of it, rising
export const thread=(c,t,x,y,h,k=1,a0=0)=>{c.save();c.lineCap='butt';c.globalCompositeOperation='lighter';for(const[w,a]of[[74,.07],[40,.12],[17,.30],[6,.55]]){for(let i=0;i<60;i++){const u=i/60,v=(i+1.06)/60,f=z=>[x+Math.sin(z*5.2-t*2.4)*z*105+Math.sin(z*11-t*3.7)*z*26,y-z*h];if(u<a0)continue;c.globalAlpha=a*k*(1-u)**.8;c.lineWidth=w*(.7+u*1.7);c.strokeStyle='#e8f0ff';c.beginPath();c.moveTo(...f(u));c.lineTo(...f(v));c.stroke();}}c.restore();};
// ================= POSTERS
const POST=(who,name,age,old)=>cvs(620,860,(c,w,h)=>{const q=rnd(old?4:9);c.fillStyle=old?'#e9d9ba':'#fff8e8';c.fillRect(0,0,w,h);c.fillStyle=old?'#a8483e':'#d8262c';c.fillRect(0,0,w,176);c.textAlign='center';c.direction='rtl';c.font='900 138px Cairo';c.fillStyle='#fff';c.fillText('مفقودة',w/2,132);
 c.save();c.beginPath();c.roundRect(82,204,w-164,424,18);c.fillStyle=old?'#c8d0c0':'#cfe6f2';c.fill();c.clip();c.translate(w/2,1010);c.scale(1.16,1.16);man(c,{...who,s:1,f:0,look:[0,0],eyes:'soft',mouth:'smile',armL:[-92,-300],armR:[92,-300]});c.restore();c.lineWidth=9;c.strokeStyle=INK;c.beginPath();c.roundRect(82,204,w-164,424,18);c.stroke();
 c.fillStyle=INK;c.font='900 112px Cairo';c.fillText(name,w/2,738);c.font='900 60px Cairo';c.fillStyle='#8a2a2a';c.fillText(age,w/2,822);
 if(old){for(let i=0;i<46;i++){const x=q()*w,y=q()*h,r=10+q()*90,g=c.createRadialGradient(x,y,1,x,y,r);g.addColorStop(0,'rgba(120,80,40,.20)');g.addColorStop(1,'rgba(120,80,40,0)');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);}c.strokeStyle='rgba(90,60,30,.4)';c.lineWidth=5;c.beginPath();c.moveTo(0,h*.52);c.lineTo(w,h*.50);c.moveTo(w*.5,0);c.lineTo(w*.51,h);c.stroke();c.fillStyle='#6a5a50';c.beginPath();c.moveTo(w,h);c.lineTo(w-120,h);c.lineTo(w,h-90);c.fill();}
 c.lineWidth=12;c.strokeStyle=INK;c.strokeRect(5,5,w-10,h-10);});
const NV=`varying vec3 vP;varying vec2 vU;void main(){vU=uv;vec4 p=modelMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`;
const FV=`precision highp float;varying vec3 vP;varying vec2 vU;uniform sampler2D tN;uniform float t,dens,top,frontZ,frontW,frontOn,k,lo,hi,nz,wall,glow;uniform vec3 col,colD,warm;uniform vec4 L[8];uniform vec4 H[4];
float n3(vec3 p){float f=floor(p.y),q=p.y-f;q=q*q*(3.-2.*q);vec2 a=p.xz+f*vec2(.371,.173),b=a+vec2(.371,.173);return mix(texture2D(tN,a).r,texture2D(tN,b).r,q);}
void main(){vec3 P=vP;vec2 dr=vec2(t*.012,-t*.030);vec3 q=vec3(P.x*.055+P.y*.021+dr.x,P.y*.34-t*.05,P.z*.055+P.y*.013+dr.y);float n=n3(q)*.68+texture2D(tN,vec2(P.x*.17+P.y*.10-dr.x*2.,P.z*.17+P.y*.14+dr.y*2.2)).r*.32;
 float a=smoothstep(lo,hi,n)*dens;float hf=1.-smoothstep(top*.35,top,P.y+(n-.5)*nz);a*=hf*smoothstep(-.05,.9,P.y);
 if(wall>0.){float w=abs(P.x);a*=mix(1.,1.-smoothstep(3.6,4.55,w),wall*(1.-smoothstep(7.4,9.,P.y)));}
 float fr=1.;if(frontOn>0.){fr=smoothstep(0.,frontW,frontZ-P.z+(n-.5)*7.);a*=fr;}
 for(int i=0;i<4;i++){float d=distance(P.xz,H[i].xy);a*=1.-H[i].w*(1.-smoothstep(H[i].z*.45,H[i].z,d+(n-.5)*1.2));}
 vec3 c=mix(colD,col,smoothstep(.30,.72,n)*(.55+.45*clamp(P.y/3.,0.,1.)));float g=0.;for(int i=0;i<8;i++){vec3 e=P-L[i].xyz;e.y*=.62;float d=dot(e,e);g+=L[i].w*(1.25*exp(-d*.30)+.42*exp(-d*.060));}
 g*=glow;c=mix(c,warm*(.75+.5*n),clamp(g*.72,0.,.92))+warm*max(0.,g-.9)*.8;a=clamp(a*(1.+.35*g),0.,1.);vec2 u=abs(vU-.5)*2.;a*=k*(1.-smoothstep(.96,1.,max(u.x,u.y)));if(a<.003)discard;gl_FragColor=vec4(c,a);}`;
export function buildDabab(scene,W){
 const sets=W.sets,glow=W.glow;
 // ---- one tile of soft noise
 const N=512,q=rnd(71),lat=[];const D=new Uint8Array(N*N*4),acc=new Float32Array(N*N);let amp=1,tot=0;for(let o=0,g=4;o<6;o++,g*=2){const G=new Float32Array(g*g).map(()=>q());for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N*g,v=y/N*g,i=u|0,j=v|0;let a=u-i,b=v-j;a=a*a*(3-2*a);b=b*b*(3-2*b);const at=(m,n)=>G[(n%g)*g+m%g];acc[y*N+x]+=amp*((at(i,j)*(1-a)+at(i+1,j)*a)*(1-b)+(at(i,j+1)*(1-a)+at(i+1,j+1)*a)*b);}tot+=amp;amp*=.54;}
 let mn=9,mx=0;for(const v of acc){mn=Math.min(mn,v);mx=Math.max(mx,v);}for(let i=0;i<N*N;i++){const v=(acc[i]-mn)/(mx-mn)*255;D[i*4]=D[i*4+1]=D[i*4+2]=v;D[i*4+3]=255;}
 const tN=new T.DataTexture(D,N,N);tN.wrapS=tN.wrapT=T.RepeatWrapping;tN.magFilter=T.LinearFilter;tN.minFilter=T.LinearMipmapLinearFilter;tN.generateMipmaps=true;tN.needsUpdate=true;
 const U={tN:{value:tN},t:{value:0},dens:{value:.3},top:{value:6},frontZ:{value:0},frontW:{value:6},frontOn:{value:0},lo:{value:.30},hi:{value:.75},nz:{value:5},wall:{value:1},glow:{value:1},col:{value:new T.Color('#c4cfe6')},colD:{value:new T.Color('#7f8fbc')},warm:{value:new T.Color('#ffb045')},L:{value:[...Array(8)].map(()=>new T.Vector4())},H:{value:[...Array(4)].map(()=>new T.Vector4(0,0,1,0))}};
 const G=W.fogG=new T.Group();scene.add(G);const geo=new T.PlaneGeometry(1,1);const S=[];for(let i=0;i<16;i++){const m=new T.Mesh(geo,new T.ShaderMaterial({vertexShader:NV,fragmentShader:FV,uniforms:{...U,k:{value:1}},transparent:true,depthWrite:false}));m.renderOrder=5;m.visible=false;m.frustumCulled=false;G.add(m);S.push(m);}
 let F=null;
 W.fogReset=()=>{F=null;S.forEach(m=>m.visible=false);};
 // ask for fog: d density, n slices, a..b how far from the lens it starts and ends, top its height
 W.fog=(t,o={})=>{F={n:9,a:1.6,b:24,...o};U.t.value=t*(o.v??1);U.dens.value=o.d??.34;U.top.value=o.top??7;U.lo.value=o.lo??.30;U.hi.value=o.hi??.74;U.nz.value=o.nz??5;U.wall.value=o.wall??1;U.glow.value=o.glow??1;U.frontOn.value=o.front!==undefined?1:0;U.frontZ.value=o.front??0;U.frontW.value=o.fw??6;U.col.value.set(o.col||'#b9c5e2').multiplyScalar(o.br??1);U.colD.value.set(o.colD||'#6f80b4').multiplyScalar(o.br??1);U.warm.value.set(o.warm||'#ffb045');
  W.lampS.forEach((L,i)=>U.L.value[i].set(L.s*2.85,5.2,L.z,o.lamps?(o.lamps[i]||0):0));U.L.value[7].set(0,3.9,42.3,o.door||0);for(let i=0;i<4;i++){const h=o.H&&o.H[i];U.H.value[i].set(h?h[0]:0,h?h[1]:0,h?h[2]:1,h?(h[3]??1):0);}};
 const f=new T.Vector3();
 W.fogPlace=cam=>{if(!F)return;cam.getWorldDirection(f);const n=Math.min(F.n,16),th=Math.tan(cam.fov*Math.PI/360);for(let i=0;i<n;i++){const m=S[i],u=n>1?i/(n-1):0,d=F.a*Math.pow(F.b/F.a,u);m.visible=true;m.position.copy(cam.position).addScaledVector(f,d);m.quaternion.copy(cam.quaternion);m.scale.set(2*d*th*cam.aspect*1.25,2*d*th*1.22,1);m.material.uniforms.k.value=F.kf?F.kf(d):Math.min(1,(i+1.2)/3);}};
 // ================= POSTERS on the lamp posts
 const poster=(tex,s,z,y)=>{const g=new T.Group();g.position.set(s*3.75-s*.13,y,z);g.rotation.y=-s*Math.PI/2;W.street.add(g);const m=pl(g,.80,1.11,tex,0,0,.02,{});m.material.fog=true;g.userData.m=m;g.visible=false;return g;};
 document.fonts;W.pN_=POST(NOU,'نورة','العمر: ١٠ سنوات',0);W.pNo=POST(NOU,'نورة','العمر: ١٠ سنوات',1);W.pR_=POST(W.RIMA_,'ريما','مفقودة من سنة',1);
 W.po1=poster(W.pN_,-1,25,1.9);W.po2=poster(W.pR_,-1,33,1.9);
 // a sheet that can be shown face on, anywhere
 W.sheet=pl(scene,1.24,1.72,W.pN_,0,0,0,{});W.sheet.visible=false;
 // ================= THE NEIGHBOURS' DOOR, in the right-hand wall
 {const g=W.ngh=new T.Group();g.position.set(4.58,0,23.3);g.rotation.y=-Math.PI/2;W.street.add(g);const K=new Kt(W.pm,2.4),B=new Kt(W.gm,1);K.box(4.6,4.7,.30,0,2.35,-.12,'#d8a07a',.02);K.box(2.7,.22,1.1,0,.11,.42,'#e6d3b6',.02);for(const s of[-1,1])K.box(.28,3.5,.3,s*1.02,1.85,.10,'#f6dfc0',.02);K.box(2.5,.30,.36,0,3.62,.12,'#f6dfc0',.02);K.box(2.9,.10,.7,0,3.95,.30,'#3f8a6a',.02);for(let i=-3;i<=3;i++)K.box(.16,.16,.04,i*.32,3.62,.31,i%2?'#a83a2a':'#e8b84a',0);
  W.ngIn=pl(g,1.80,3.22,cvs(360,644,(c,w,h)=>{const k=c.createRadialGradient(w/2,h*.34,20,w/2,h*.4,h*.7);k.addColorStop(0,'#fff0c4');k.addColorStop(.5,'#ffc46e');k.addColorStop(1,'#c8743a');c.fillStyle=k;c.fillRect(0,0,w,h);c.fillStyle='#8a4456';c.fillRect(0,h*.63,w,h*.18);c.fillStyle='#ecd6b0';c.fillRect(0,h*.81,w,h);c.fillStyle='#7a3a22';c.fillRect(40,h*.30,92,h*.36);c.fillStyle='#ffe9b0';c.fillRect(226,h*.2,74,96);c.lineWidth=8;c.strokeStyle='#7a3a22';c.strokeRect(226,h*.2,74,96);}),0,1.84,.05,{fog:false});
  const d=new T.Group();d.position.set(-.88,.22,.10);d.rotation.y=-1.95;g.add(d);const k=new Kt(W.pm,2);k.box(1.72,3.16,.10,.86,1.6,0,'#2f7a72',.02);for(const y of[.75,2.3])k.box(1.2,1.0,.05,.86,y,.05,'#4aa396',.016);k.done(d);const b=new Kt(W.gm,1);b.sph(.06,1.52,1.5,.12,'#e0a03a',.01);b.done(d);K.done(g);if(B.g.length)B.done(g);
  W.ngG=pl(g,5.6,5.6,glow,0,2.0,.9,{tr:1,add:1,fog:false});W.ngG.material.color.set('#ffa848').multiplyScalar(.6);W.ngG.renderOrder=6;W.ngF=pl(g,4.4,4.4,glow,0,.04,2.2,{tr:1,add:1,fog:false,rx:-Math.PI/2});W.ngF.material.color.set('#ffa040').multiplyScalar(.7);W.ngL=new T.PointLight('#ffb45a',26,12,1.4);W.ngL.position.set(0,2.6,1.4);g.add(W.ngL);g.visible=false;}
 // ================= HOW TALL HE WAS: a strip on the wall of the hall, a line for every birthday
 {const m=W.tall=pl(sets.mamar,.62,1.9,cvs(496,1520,(c,w,h)=>{c.fillStyle='#fff4d8';c.fillRect(0,0,w,h);c.lineWidth=12;c.strokeStyle=INK;c.strokeRect(6,6,w-12,h-12);c.lineWidth=5;for(let i=0;i<30;i++){const y=h-i*50-20,l=i%5?46:96;c.beginPath();c.moveTo(8,y);c.lineTo(8+l,y);c.stroke();}c.textAlign='center';c.direction='rtl';c.font='900 78px Cairo';for(const[y,s,k]of[[1130,'٤ سنين','#35a35a'],[880,'٥ سنين','#e8902a'],[640,'٦ سنين','#d8262c']]){c.lineWidth=13;c.strokeStyle=k;c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();c.fillStyle=k;c.fillText(s,w*.60,y-24);}}),0,0,0,{lit:1});m.visible=false;}
 W.dabReset=()=>{W.fogReset();W.po1.visible=W.po2.visible=W.ngh.visible=W.tall.visible=W.sheet.visible=false;W.po1.userData.m.material.map=W.pN_;W.po1.rotation.z=W.po2.rotation.z=0;W.rhD.rotation.y=0;W.rhIn.visible=false;W.rhIn.material.color.setScalar(1);};
}
