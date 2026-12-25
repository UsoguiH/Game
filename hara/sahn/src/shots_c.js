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
