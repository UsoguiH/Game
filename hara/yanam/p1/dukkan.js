// Am Saleh's shop seen from the حارة: a front for the building right of the pharmacy, with the real shop room behind its door and windows.
// The building is a solid block, so its front is cut open with clipping planes while this front is on show.
import {T,pl,cvs} from './sets.js';
import {INK,TAU} from './cast.js';
import {Kt} from './mizan.js';
import {sadu} from './kamera.js';
export const OFF=new T.Vector3(11.4,0,-4.1);
export function buildDukkan(scene,W,R){
 const G=W.duk=new T.Group();G.position.set(11.4,0,.5);G.visible=false;W.street.add(G);const K=new Kt(W.pm,2.4),B=new Kt(W.gm,1.6),wd='#6e3a22',wl='#94552f',au='#d9a441',glow=W.glow;
 const add=(w,h,t,x,y,z,col,k,o={})=>{const m=pl(G,w,h,t,x,y,z,{tr:1,add:1,fog:false,...o});m.material.color.set(col).multiplyScalar(k);m.renderOrder=6;return m;};
 const strip=(w,h,x,y,z)=>pl(G,w,h,cvs(Math.round(w*180),Math.round(h*180),(c,a,b)=>sadu(c,0,0,a,b)),x,y,z,{lit:1});
 for(const s of[-1,1]){K.box(.36,4.4,.5,s*1.5,2.2,.12,wd,.025);K.box(.6,4.7,.55,s*5.2,2.35,.12,wd,.025);K.box(3.5,.85,.42,s*3.3,.43,.1,wd,.02);strip(3.2,.34,s*3.3,.46,.33);K.box(3.6,.13,.7,s*3.3,.92,.12,au,.015);K.box(.09,3.3,.14,s*3.3,2.6,.1,wd,.01);K.box(3.5,.09,.14,s*3.3,2.95,.1,wd,.01);}
 K.box(11.1,.55,.6,0,4.4,.12,wd,.025);K.box(11.5,.15,.95,0,4.74,.25,au,.015);K.box(11.2,1.7,.34,0,5.62,.14,wl,.02);K.box(11.5,.2,1.0,0,6.55,.25,au,.015);K.box(3.3,.12,1.4,0,.06,.85,'#d8c0b0',.02);
 // the name of the shop between two woven bands, with a little old camera at each end
 W.dukS=pl(G,10.7,1.5,cvs(2140,300,(c,w,h)=>{const q=c.createLinearGradient(0,0,0,h);q.addColorStop(0,'#5a2416');q.addColorStop(1,'#35120c');c.fillStyle=q;c.fillRect(0,0,w,h);sadu(c,0,0,w,40);sadu(c,0,h-40,w,40);c.font='900 176px Cairo';c.textAlign='center';c.direction='rtl';c.lineJoin='round';c.shadowColor='#ffb84a';c.shadowBlur=34;c.fillStyle='#fff0c0';c.fillText('دكان العم صالح',w/2,212);c.shadowBlur=18;for(const x of[230,w-230]){c.save();c.translate(x,h/2);c.fillStyle='#ffd76a';c.beginPath();c.roundRect(-84,-46,168,104,16);c.fill();c.fillRect(-44,-66,50,26);c.shadowBlur=0;c.fillStyle='#35120c';c.beginPath();c.arc(0,6,38,0,TAU);c.fill();c.fillStyle='#ffd76a';c.beginPath();c.arc(0,6,22,0,TAU);c.fill();c.fillStyle='#35120c';c.fillRect(48,-34,22,14);c.restore();}}),0,5.64,.33,{fog:true});W.dukS.material.color.setScalar(1.5);
 // woven awnings over the two windows
 for(const s of[-1,1]){const a=pl(G,3.9,1.55,cvs(780,310,(c,w,h)=>{for(let i=0;i<13;i++){c.fillStyle=i%2?'#fff0d2':'#b3262e';c.fillRect(i*60,0,60,h);}c.fillStyle='rgba(30,8,20,.25)';c.fillRect(0,0,w,40);c.lineWidth=12;c.strokeStyle=INK;c.strokeRect(6,6,w-12,h-12);}),s*3.3,4.02,1.0,{lit:1,rx:-.98});a.material.side=T.DoubleSide;a.castShadow=true;}
 // what stands in the windows
 const lan=(x,y,z,k)=>{B.cyl(.16*k,.2*k,.08*k,x,y+.04*k,z,'#b87a2a',.012,8);const g=new T.Mesh(new T.CylinderGeometry(.13*k,.13*k,.32*k,8),new T.MeshBasicMaterial({color:new T.Color('#ffb84a').multiplyScalar(2.4),fog:false}));g.position.set(x,y+.24*k,z);G.add(g);B.lathe([[.2*k,0],[.12*k,.12*k],[.04*k,.2*k],[.05*k,.26*k],[0,.3*k]],x,y+.42*k,z,'#b87a2a',.012,8);add(2.6*k,2.6*k,glow,x,y+.25*k,z+.2,'#ffa840',.5);},
  jug=(x,y,z,c,k)=>B.lathe([[0,0],[.18*k,0],[.32*k,.26*k],[.28*k,.52*k],[.12*k,.72*k],[.18*k,.86*k]],x,y,z,c,.016);
 for(const s of[-1,1]){lan(s*4.4,1.0,.0,1.2);jug(s*2.3,1.0,.0,s>0?'#2f8a9a':'#c8504a',.9);}
 for(const s of[-1,1]){K.box(.05,.05,.6,s*1.5,3.75,.6,'#2a2238',.0);lan(s*1.5,3.0,.86,1.15);}
 jug(2.15,.12,1.25,'#c8643a',1.25);jug(2.75,.0,1.5,'#7a4a9a',.95);jug(-2.2,.0,1.35,'#2f7a6a',1.15);K.box(.8,.5,.55,-3.0,.25,1.35,'#b8703a',.02);K.box(.62,.42,.36,-3.0,.72,1.35,'#8a4a2a',.018);
 add(8.5,8,cvs(256,256,c=>{const g=c.createLinearGradient(0,0,0,256);g.addColorStop(0,'rgba(255,255,255,.8)');g.addColorStop(1,'rgba(255,255,255,0)');c.filter='blur(8px)';c.beginPath();c.moveTo(82,-10);c.lineTo(174,-10);c.lineTo(246,256);c.lineTo(10,256);c.closePath();c.fillStyle=g;c.fill();}),0,.05,4.2,'#ffa850',.55,{rx:-Math.PI/2});W.dukH=add(12,9,glow,0,3.2,1.5,'#ffb060',.42);
 W.dukF=add(26,26,glow,0,2.6,2.0,'#fff6dc',2.4);W.dukL=new T.PointLight('#ffb867',34,15,1.5);W.dukL.position.set(0,3.4,2.6);G.add(W.dukL);K.done(G);B.done(G);
 // the block opens only where x, y and z are all inside this box; whatever stands in the opening uses its own copy of the paint
 R.localClippingEnabled=true;const n=(x,y,z,d)=>new T.Plane(new T.Vector3(x,y,z),d),cut=[n(1,0,0,-11.4-5.05),n(-1,0,0,11.4-5.05),n(0,1,0,-4.25),n(0,0,1,-1.2),n(0,0,-1,-9.2)];
 const own=new Map(),copy=m=>{if(!own.has(m))own.set(m,m.clone());return own.get(m);};const mine=new Set([W.pm,W.gm]);W.street.traverse(o=>{if(o.isMesh&&o.material.side===T.BackSide&&!o.material.map)mine.add(o.material);});
 for(const g of[G,W.sets.shop,W.cam3])g.traverse(o=>{if(o.isMesh&&mine.has(o.material))o.material=copy(o.material);});
 // the first house on the right of the street stands in front of the shop: its triangles go to meshes of their own, so it can step aside
 const B0=W.LOT,lot=[],p0=new T.Vector3();for(const m of[...W.street.children]){if(!m.isMesh||m.isInstancedMesh||W.floors.includes(m)||!m.geometry.attributes.position||m===W.sky)continue;const g=m.geometry.index?m.geometry.toNonIndexed():m.geometry,p=g.attributes.position,n=p.count/3;if(n<40)continue;m.updateMatrix();const A=[],Bx=[];for(let i=0;i<n;i++){p0.set(0,0,0);for(let k=0;k<3;k++)p0.add(new T.Vector3(p.getX(i*3+k),p.getY(i*3+k),p.getZ(i*3+k)));p0.divideScalar(3).applyMatrix4(m.matrix);((p0.x>3.1||(p0.x>2.1&&p0.y>4.4&&p0.y<6.1))&&p0.x<B0[1]&&p0.z>7.7&&p0.z<B0[3]&&p0.y>.175?Bx:A).push(i);}if(!Bx.length)continue;
  const sub=ix=>{const o=new T.BufferGeometry();for(const k in g.attributes){const a=g.attributes[k],z=a.itemSize*3,r=new a.array.constructor(ix.length*z);ix.forEach((q,i)=>r.set(a.array.subarray(q*z,q*z+z),i*z));o.setAttribute(k,new T.BufferAttribute(r,a.itemSize,a.normalized));}return o;};
  const c=new T.Mesh(sub(Bx),m.material);c.position.copy(m.position);c.quaternion.copy(m.quaternion);c.scale.copy(m.scale);c.castShadow=m.castShadow;c.receiveShadow=m.receiveShadow;c.renderOrder=m.renderOrder;m.geometry=sub(A);W.street.add(c);lot.push(c);}
 W.lotShow=on=>lot.forEach(m=>m.visible=on);
 W.cutOpen=on=>{for(const m of mine){m.clippingPlanes=on?cut:null;m.clipIntersection=!!on;}};}
