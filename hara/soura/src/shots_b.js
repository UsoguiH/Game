// ================= the pictures. each is a place in this house and a place to stand in it
const PHC=(p,l,f=52,r=0)=>{setCam(V(...p),V(...l),f,r,0,0,0);F.dof=0;};
const rimBk=(t,o={})=>P('rim',t,V(RB.x,RB.y,RB.z),{backv:1,sit:'floor',f:.05,armL:[-58,-392],armR:[58,-392],bL:.7,bR:-.7,...o},1);
Object.assign(PHF,{
 door(){front(0,{lamp:.85,z:40,e:11});PHC([.7,1.6,33.4],[-.78,1.95,44],55,-.04);},
 hall(){hallN(0,{door:1.15,blue:9,cold:.7,bolt:0});PHC([.55,1.35,3.3],[-.15,1.75,-3],58,.05);F.expo*=1.35;},
 drj(){drjS(0,{h:2.4,veil:.35,moon:9});w.hemi.intensity*=3.4;PHC([.35,.75,1.7],[-.05,2.15,-3.4],60,-.06);phAt(V(.2,1.2,.6),0,1.6,0);F.expo*=1.5;},
 bib(){biS(0,'biN',{door:1.0,hall:.25});beb(0,{empty:1});w.kora.visible=true;PHC([.10,2.15,3.4],[-.42,.95,-1.7],54,.04);F.expo*=1.15;},
 krd(){krN(0,{moon:12,k:9});PHC([-.28,1.30,.55],[.10,1.62,-4],52,-.05);F.expo*=1.35;},
 me(){rmS(0,'rmX',{moon:12});w.hemi.intensity*=1.3;rimP(0,{bl:-430,px:0,py:-452,f:.05,look:[0,.75],head:.03,gk:0,pr:470},1);PHC([1.75,1.45,1.85],[-.95,1.30,-1.75],46,.06);F.expo*=1.2;},
 bell(){biS(0,'biN',{door:.45,hall:.9,bell:0});beb(0);w.bel.visible=true;PHC([-.1,1.95,3.6],[.20,1.45,-2.4],60,-.03);F.expo*=1.25;},
 back(){rmS(0,'rmX',{crn:1,moon:14});w.hemi.intensity*=1.5;rimBk(0,{front:c=>{},armR:[136,-372],bR:-.4,ov:c=>{phn(c,146,-420,.98,.14,{scr:1,gl:1});hnd(c,132,-366);},pz:[146,-430,460],pk:.9,d:{tint:'#dfe6ff'}});phAt(V(RB.x-.2,1.75,RB.z+.75),0,1.6,.3);PHC([-1.42,2.40,-2.93],[-1.24,1.50,-1.0],80,.05);F.expo*=1.45;}});
// one picture over the whole screen, from one framing to another
const phoS=(t,k,a,b,o={})=>{povS(t);const q=(o.e||L1)(lin(a[0],b[0],t));pho(t,k,lerp(a[1],b[1],q),lerp(a[2],b[2],q),lerp(a[3],b[3],q),o);};
const L3=x=>x*x*(3-2*x);
// a telephone buzzes: when each message comes in
const D0=.40;
// ================= 1  a dark quarter, and then every window at once
const wGrp=(t,a,d=[0,.10,.24])=>phW(d.map((q,i)=>{const u=t-a-q;return u<0?0:u<.07?1.5:1;}));
const Z0=3.25,WNP=V(-2.55,6.05,44);
function a0(t,a,b){
 if(t<Z0){front(t,{z:18,e:46,lamp:.8,lit:.30,city:t<D0?.03:1.7*Math.min(1,(t-D0)*8),cityC:'#cfe6ff',win:t>D0+.05?1.7:0,glass:t<D0?.12:.5});wGrp(t,D0);const pk=t<D0?0:Math.exp(-3*(t-D0));F.expo*=1+.22*pk;F.bloom=(F.bloom||.5)+.25*pk;
  fly([[0,[3.2,28,-8],[-.4,4.5,27],58],[.65,[2.2,20.5,1],[-.6,4.4,33],58],[1.55,[1.0,11.6,12],[-1.0,4.8,41],55],[2.30,[-.4,8.3,25],[-2.3,5.8,44],52],[2.80,[-2.3,6.7,37.4],[-2.55,6.05,44],51],[Z0,[-2.55,6.05,41.65],[-2.55,6.05,44],50]],t,-.09*Math.sin(t*1.3)*(1-ss(1.8,2.8,t)),t,.006,shk(t,D0,.10,.5));
  if(t>D0)over.push(c=>{let n=0;for(let i=0;i<w.wins.length;i+=1){const[x,y,z,ry]=w.wins[i];if((i*37)%5>1||z<cam.position.z+7||z>43)continue;const v=V(x+Math.sin(ry)*.5,y+.9,z+Math.cos(ry)*.5),d=cam.position.distanceTo(v),q=v.clone().project(cam);if(Math.abs(q.x)>.95||Math.abs(q.y)>.9||n++>13)continue;const[X0,Y0]=proj(v),s=POP(t,D0+.04+((i*13)%7)*.04,.18)*Math.min(1.15,17/d)*(1-ss(2.2,2.6,t));if(s<=.02)continue;c.save();c.translate(X0,Y0-38*s+4*Math.sin(t*9+i));c.scale(s,s);c.shadowColor='#7ab4ff';c.shadowBlur=26;stroke2(c,()=>{c.beginPath();c.roundRect(-44,-34,88,60,20);c.moveTo(-10,24);c.lineTo(0,44);c.lineTo(12,24);},'#f2f8ff',9);c.shadowColor='transparent';c.fillStyle='#4a78d8';for(const k of[-20,0,20]){c.beginPath();c.arc(k,-4,7,0,TAU);c.fill();}c.beginPath();c.arc(40,-32,17,0,TAU);c.fillStyle='#ff3a44';c.fill();c.lineWidth=5;c.strokeStyle=INK;c.stroke();c.restore();}});
  if(t>D0)part(V(WNP.x,WNP.y,WNP.z-.5),4.0,'#6ab0ff',.30,1.2,1);return;}
 rmS(t,'rmN',{ph:1,bz:t<4.1||t>5.1?1:0});w.rmW.visible=true;w.rmP.visible=t<Z0+.3;w.rmP.material.opacity=1-ss(Z0+.03,Z0+.30,t);const c=A(0,8);
 fly([[Z0,[WX,WY,FZ+2.35],[WX,WY,FZ],50],[Z0+.42,[WX,WY-.02,FZ+.70],[WX,WY-.12,FZ-2.2],50],[Z0+.95,[WX+.10,2.05,1.9],[.20,1.55,-2.3],48],[Math.max(c+.15,Z0+1.5),[.44,1.95,.35],[.32,1.14,-2.5],44],[b,[.46,1.70,.0],[.34,1.20,-2.55],42]],t,0,t,.005);
 P('rim',t,RB,{...slpR});phAt(vh(w.ph3.position,.25),t,.55,.45);}
const LK=(n,a,o={})=>({n:'x',p:n,a,...o});
function a1(t,a,b){povS(t);const q=A(1,1);chat(t,[{n:'x',p:'door',lock:1,bl:99}],{y:20,s:lerp(.96,1.12,lin(a,b,t)),r:.02*Math.sin(t*2),hands:0,bz:t>A(1,0)?0:0,fg:c=>{const k=eo(lin(a,A(1,2)-.05,t)),sh=t>A(1,2)?Math.sin(t*95)*7:0;thumb(c,lerp(620,120,k)+sh,lerp(1150,90,k)+sh*.6,1.15);}});near(t,.7);heart(t,.7);
 over.push(c=>{const s=POP(t,A(1,0)-.04,.16);if(s<=0)return;c.save();c.translate(540,520);c.rotate(-.06+.03*Math.sin(t*40)*Math.exp(-5*(t-A(1,0))));c.scale(s,s);c.lineCap='round';for(const[wd,col]of[[96,INK],[62,'#ff3a34']]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(-170,-170);c.lineTo(170,170);c.moveTo(170,-170);c.lineTo(-170,170);c.stroke();}c.restore();});}
function b0(t,a,b){clkS(t,2.37,{on:0,ck:2.3,c:[-1.6,1.4,1.5]});kc([[a,[-1.0,-.5,3.0],[0,.1,0],46],[b,[-.55,-.25,2.3],[0,.15,0],46,L1]],t,-.06,t,.004,.03*Math.exp(-8*((t-a)%.6)));near(t,.45);}
// the pictures fall one on another
const PIL=[['door',-.10,-70,-60],['hall',.08,60,-10],['drj',-.04,-30,40],['krd',.11,40,70]];
function b1(t,a,b){povS(t);dim(.45);const dT=(b-a-.35)/4;over.push(c=>PIL.forEach(([k,r,x,y],i)=>{const u=a+.02+i*dT,q=lin(u,u+.20,t);if(t<u)return;const s=lerp(2.1,.64+.03*i,eo(q));c.save();c.translate(540+x,690+y);c.rotate(r*(2-eo(q)));c.scale(s,s);c.globalAlpha=Math.min(1,q*3);c.shadowColor='rgba(0,0,0,.7)';c.shadowBlur=50;c.fillStyle='#f2efe8';c.beginPath();c.roundRect(-570,-770,1140,1640,30);c.fill();c.shadowColor='transparent';c.drawImage(PHO[k],-520,-720,1040,1387);c.font='900 130px Cairo';c.textAlign='center';c.direction='ltr';c.fillStyle='#34344e';c.fillText(['٢:٢٢','٢:٢٣','٢:٢٤','٢:٢٥'][i],0,812);c.restore();}));}
// nearer, and nearer
function c1(t,a,b){front(t,{lamp:.9,z:38,win:1.3});kc([[a,[2.6,3.6,29.5],[-.4,2.6,44],52],[b,[1.6,2.4,35],[-.7,2.2,44],50,x=>x*x]],t,.05,t,.008);near(t,.6);}
function c2(t,a,b){drjS(t,{h:2.4,veil:.5,moon:8});w.hemi.intensity*=2.4;phAt(V(.2,1.2,.7),t,1.4,0);kc([[a,[.0,1.35,1.4],[0,2.4,-3.6],56],[b,[0,2.35,-.9],[0,3.0,-4.6],56,x=>x*x]],t,.03,t,.010);near(t,.6);}
function c3(t,a,b){krN(t,{moon:9,k:7});kc([[a,[.2,1.6,2.4],[.02,1.75,-4],52],[b,[.02,1.80,-2.35],[.02,1.98,-4],50,x=>x*x*x]],t,-.03,t,.010,shk(t,b-.35,.04,.6));near(t,.75);heart(t,.8);}
// ================= 2  last night
const SLO=(t,o={},hi=0)=>P('rim',t,RB,{...slpR,y:-3*Math.sin(two(t)*2.2),...o},hi);
function d1(t,a,b){const h=A(4,3)-.05,k=t>h?1:0;rmS(t,'rmN',{ph:k,bz:k});SLO(t);if(k)phAt(vh(w.ph3.position,.25),t,1.1,.9);kc([[a,[2.15,3.75,2.6],[-.55,.95,-1.9],54],[b,[1.55,3.15,1.7],[-.45,1.0,-2.0],52,L1]],t,.04,t,.005);}
function d2(t,a,b){rmS(t,'rmN',{ph:1,bz:t<a+1.0?1:0});const o=t>a+.35,q=ss(a+.35,a+.6,t);P('rim',t,RB,{...slpR,eyes:o?(blink(two(t),.2)?'closed':q<1?'half':'open'):'closed',mouth:o?'flat':'smile',look:[.8*q,.3],f:.12+.2*q,d:{lt:[1,'rgba(150,200,255,.62)',NV]}},1);phAt(vh(w.ph3.position,.25),t,1.2,.3);cl(t,a,b,RHH,[.55,.05,1.75],[.42,.02,1.42],42,41,.05);}
function d3(t,a,b){rmS(t,'rmN',{ph:1});phAt(vh(w.ph3.position,.25),t,.35,.2);kc([[a,[1.10,1.38,-.75],[.57,1.20,-2.55],42],[b,[.96,1.30,-1.08],[.59,1.20,-2.55],41,L1]],t,-.05,t,.004,shk(t,a,.03,.4));}
function e1(t,a,b){rmS(t);const q=ss(a,a+.35,t);rimP(t,{eyes:'half',mouth:'flat',brow:.2,browLift:0,py:lerp(-330,-398,q),head:.06*(1-q)});kc([[a,[.9,2.0,1.9],[-.85,1.35,-1.7],48],[b,[.55,1.85,1.3],[-.92,1.42,-1.7],46,L1]],t,.03,t,.006);}
function e2(t,a,b){povS(t);const M0=[{n:'sal',s:'تصبحون على خير',z:52},{n:'um',s:'وأنتم من أهله',z:52},LK('door',A(6,3)-.05,{bl:A(6,4)+.1})];chat(t,M0,{bz:A(6,3)-.05,s:lerp(1.0,1.06,lin(a,b,t))});}
function e3(t,a,b){phoS(t,'door',[a,.5,.5,1.0],[b,.48,.52,1.16]);}
// ================= 3  the neighbours are awake
function f1(t,a,b){front(t,{z:22,e:36,lamp:.6,win:1.4,lit:.30});const u=t-a;phW([u>.0?1:0,u>.22?1:0,u>.42?1:0]);kc([[a,[2.2,4.6,6],[-5,5.4,24],56],[b,[1.8,4.9,9.5],[-5,5.6,27],55,L1]],t,.05,t,.006);}
const phH=(t,o={})=>({armL:[-44,-404],armR:[44,-404],bL:.7,bR:-.7,pz:[0,-478,430],pk:o.pk??.95,ov:c=>{phn(c,0,-428,.92,0,{gl:1});hnd(c,-40,-402);hnd(c,40,-402);}});
const nbr=(t,room,n,p,o={},cm)=>{paS(t,room,'paX',{moon:10});P(n,t,p,{f:.05,look:[0,.7],...phH(t),...o},1);phAt(V(p.x,p.y+(o.sit?1.35:1.75)*(CAST[n].s||1),p.z+.5),t,.9,.5);cm(vh(p,(o.sit?1.05:1.60)*(CAST[n].s||1)));};
function f2(t,a,b){nbr(t,'umm','um',V(-.55,.64,-1.75),{sit:'floor',eyes:blink(two(t),.5)?'closed':'open',mouth:'o',brow:-.6,browLift:.8,front:blanket('#8c2a48','#e8b04a',-300)},h=>cl(t,a,b,h,[.55,.20,2.4],[.35,.10,1.8],44,43,-.03));}
const CH8=[LK('door'),{n:'sd',s:'بيت مين ذا؟',a:0,m:'scared'},{n:'um',s:'بيت مين ذا؟؟',a:0,m:'scared'},{n:'nr',s:'يا ربي وش ذا؟',a:0,m:'scared'}];
function f3(t,a,b){povS(t);const T0=[A(8,2)-.10,A(8,3)+.05,A(8,4)+.25];chat(t,CH8.map((m,i)=>i?{...m,a:T0[i-1],z:66}:m),{r:-.02,s:lerp(1.02,1.10,lin(a,b,t))});}
nocap(A(8,2)-.05,E(8)+.2);
function g1(t,a,b){povS(t);const q=ei(lin(a+.35,b,t));chat(t,[LK('door')],{s:lerp(1.1,2.1,q),y:lerp(40,300,q),hands:0,fg:c=>{const k=lin(a,b,t);for(const s of[-1,1]){const x=s*lerp(40,230,eo(k)),y=lerp(-60,-60+s*-150,eo(k));c.lineCap='round';for(const[wd,col]of[[88,'#5a68b0'],[68,INK]]){c.lineWidth=wd;c.strokeStyle=col;c.beginPath();c.moveTo(s*560,1100);c.quadraticCurveTo(s*480,420,x,y);c.stroke();}}}});}
function g2(t,a,b){phoS(t,'door',[a,.42,.52,1.55],[b,.36,.56,1.95],{j:7,lit:spotP(.6,.36,.56,460)});}
function g3(t,a,b){phoS(t,'door',[a,.36,.56,1.95],[b,.78,.55,2.3],{j:7,e:x=>eo(Math.min(1,x*2.2)),lit:spotP(.75,.78,.55,360)});}
function h1(t,a,b){front(t,{lamp:.7,z:38,win:1.5});const s=t>A(11,1)-.05;kc([[a,[-2.4,1.5,33.4],[-.5,3.1,44],56],[b,[-1.9,1.4,35.0],[-.6,3.2,44],55,L1]],t,.05,t,.006,shk(t,A(11,1),.10,.5));near(t,.6);}
function h2(t,a,b){rmS(t,'rmX');const q=ss(a,a+.25,t);rimC(t,a,b,{eyes:'wide',mouth:q>.5?'o':'flat',brow:-1,browLift:1.6*q,look:[0,.75-.6*q],y:cold(two(t))+jumpK(t,a+.05,16)},[.05,-.06,1.75],[.02,-.06,1.12],42);heart(t,1);near(t,.85);}
