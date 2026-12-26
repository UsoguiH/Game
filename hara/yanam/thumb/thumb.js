function thumb(t){korN(3,{lamp:.12,moon:20});w.tlW.visible=w.tlS.visible=w.phF.visible=false;
 P('wj',3,V(.0,.02,-2.55),{f:0,armL:[-84,-262],armR:[84,-262],bL:.3,bR:-.3,d:{tint:'#dfe6ff'}},1);
 part(V(0,1.8,-3.1),5.0,'#8fb0ff',.75,1,1);part(V(0,2.2,-2.9),2.6,'#e8f0ff',.45,1,1);
 kc([[0,[.12,1.55,2.35],[-1.0,1.60,-2.55],36],[9,[.12,1.55,2.35],[-1.0,1.60,-2.55],36]],3);F.dof=0;F.bloom=.5;
 over.push(c=>{const g=c.createLinearGradient(0,0,1500,0);g.addColorStop(0,'rgba(120,10,30,.62)');g.addColorStop(.5,'rgba(60,6,40,.30)');g.addColorStop(1,'rgba(10,6,40,0)');c.fillStyle=g;c.fillRect(0,0,W,HH);
  c.save();c.shadowColor='rgba(0,0,0,.65)';c.shadowBlur=60;
  // her, behind him
  c.save();c.translate(775,1935);c.rotate(.05);c.scale(2.7,2.7);man(c,{...full('rim',1,{f:.10,look:[.75,.05],eyes:'wide',mouth:'ah',brow:-1,browLift:2.2,armL:[-60,-300],armR:[60,-300],sweat:.4,noL:1,noR:1}),s:1,tall:0});c.restore();
  // him
  c.save();c.translate(395,2240);c.rotate(-.04);c.scale(2.85,2.85);man(c,{...full('akh',1,{f:0,look:[.1,0],eyes:'wide',mouth:'wavy',brow:-1,browLift:3,tired:1.3,armL:[-60,-300],armR:[60,-300]}),s:1,tall:0});
  c.shadowColor='transparent';c.lineCap=c.lineJoin='round';
  for(const s of[-1,1]){const ex=s*40,ey=-566,sk='#e0a273',ink='#241310';
   // the lids, pulled apart: skin drawn up and down to where her fingers are
   for(const q of[-1,1]){c.fillStyle=q<0?'#eab585':'#d2925f';c.strokeStyle=ink;c.lineWidth=5;c.beginPath();c.moveTo(ex-33,ey+q*14);c.quadraticCurveTo(ex-20,ey+q*46,ex+s*10,ey+q*68);c.quadraticCurveTo(ex+20,ey+q*46,ex+33,ey+q*14);c.closePath();c.fill();c.lineWidth=2.6;c.strokeStyle='rgba(120,50,30,.7)';for(const d of[-12,0,12]){c.beginPath();c.moveTo(ex+d*1.4,ey+q*42);c.lineTo(ex+s*10+d*.5,ey+q*57);c.stroke();}}
   c.fillStyle='#fffdf4';c.strokeStyle=ink;c.lineWidth=9;c.beginPath();c.ellipse(ex,ey,33,42,0,0,TAU);c.fill();c.stroke();
   c.strokeStyle='rgba(222,24,36,.85)';c.lineWidth=2.1;for(let i=0;i<9;i++){const a=i*TAU/9+.3*s,x=q=>ex+Math.cos(a+q[1])*28*q[0],y=q=>ey+Math.sin(a+q[1])*37*q[0];c.beginPath();c.moveTo(x([1,0]),y([1,0]));c.lineTo(x([.78,.12]),y([.78,.12]));c.lineTo(x([.60,-.05]),y([.60,-.05]));c.stroke();}
   c.fillStyle=ink;c.beginPath();c.arc(ex+3,ey+2,9.5,0,TAU);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(ex+6,ey-2,3,0,TAU);c.fill();
   // her hands, round his head from behind
   for(const[w0,col]of[[25,'#8a68ba'],[18,'#1a0e12']]){c.lineWidth=w0;c.strokeStyle=col;c.beginPath();c.moveTo(s*(s>0?232:190),s>0?-428:-470);c.quadraticCurveTo(s*(s>0?205:170),-560,s*120,-572);c.stroke();
    c.lineWidth=w0*.80;for(const q of[-1,1]){c.beginPath();c.moveTo(s*118,-570);c.quadraticCurveTo(s*104,ey+q*62,s*56,ey+q*62);c.stroke();}
    c.beginPath();c.ellipse(s*120,-570,w0*.95,w0*1.15,0,0,TAU);c.fillStyle=col;c.fill();}
  }c.restore();c.restore();
  // two words
  c.direction='rtl';c.textAlign='center';c.lineJoin='round';const wd=(s,x,y,z,r)=>{c.save();c.translate(x,y);c.rotate(r);c.font=`900 ${z}px Cairo`;c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=40;c.shadowOffsetY=14;c.lineWidth=z*.20;c.strokeStyle='#14060a';c.strokeText(s,0,0);c.shadowColor='transparent';c.lineWidth=z*.085;c.strokeStyle='#fff';c.strokeText(s,0,0);c.fillStyle='#e8121f';c.fillText(s,0,0);c.restore();};
  wd('لا',1690,500,400,-.05);wd('ينام!',1520,900,345,-.05);});}
