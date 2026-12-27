// Procedural "folded light" gradient: flared wedges, each carrying a phase offset, under a cyclic colour
// ramp whose wrap-around draws the crisp arcs. Parameters were fitted against the reference video.
import { hex } from './util.js';
const FS = `precision highp float;
uniform vec4 uR; uniform vec2 uPx; uniform vec4 uA, uB, uC; uniform float uOff[7]; uniform vec3 uCol[9]; uniform float uK[9]; uniform float uT;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float off(float i){int k=int(clamp(i+3.,0.,6.));float r=0.;for(int j=0;j<7;j++)if(j==k)r=uOff[j];return r;}
vec3 rampc(float c){vec3 o=uCol[0];for(int i=0;i<8;i++){float t=clamp((c-uK[i])/(uK[i+1]-uK[i]),0.,1.);t=mix(t,t*t*(3.-2.*t),.6);if(c>=uK[i])o=mix(uCol[i],uCol[i+1],t);}return o;}
float room(float c){return smoothstep(0.,.14,c)*(1.-smoothstep(.86,1.,c));}
vec3 shade(float c,float nz){c=fract(c);return rampc(clamp(c+nz*room(c),0.,1.));}
vec3 field(vec2 p){
  float dx=p.x-uA.x, yy=max(p.y+20.,0.)/640.;
  float w=dx/(1.+uA.w*yy*yy*(1.+uB.x*dx*dx/250000.));
  float u=w/uA.y+uA.z, q=u-.5, j=floor(q), fr=q-j;
  float s=smoothstep(.5-uC.x,.5+uC.x,fr);
  float st=n(vec2(w*.022,uT*.35+p.y*.0012))*.62+n(vec2(w*.058+9.,uT*.5+p.y*.002))*.38-.5;
  float bl=n(p*.0052+vec2(uT*.4,-uT*.25))-.5;
  float base=(p.y+uB.y*dx*dx*.001)/(uB.z*100.)+uB.w*(u-floor(u)-.5)+uC.w, nz=uC.y*st+uC.z*bl;
  // shade each wedge on its own phase, then blend colours, so arcs and seams stay clean
  vec3 a=shade(base+off(j),nz), b=shade(base+off(j+1.),nz); return mix(a,b,s);
}
void main(){vec2 p=mix(uR.xy,uR.zw,vec2(gl_FragCoord.x/uPx.x,1.-gl_FragCoord.y/uPx.y));vec2 d=(uR.zw-uR.xy)/uPx*.25;
  vec3 c=(field(p+d*vec2(1,.4))+field(p+d*vec2(-1,-.4))+field(p+d*vec2(-.4,1))+field(p+d*vec2(.4,-1)))*.25;
  c+=(h(gl_FragCoord.xy+uT)-.5)*.012; gl_FragColor=vec4(c,1);}`;
const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080;
const gl = cv.getContext('webgl', { preserveDrawingBuffer: true, antialias: false });
const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
const pr = gl.createProgram();
gl.attachShader(pr, mk(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}')); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
const U = n => gl.getUniformLocation(pr, n), L = { R: U('uR'), Px: U('uPx'), A: U('uA'), B: U('uB'), C: U('uC'), Off: U('uOff[0]'), Col: U('uCol[0]'), K: U('uK[0]'), T: U('uT') };

const pal = (pos, cols) => ({ pos: new Float32Array(pos), col: new Float32Array(cols.flatMap(hex)) });
export const PAL = {
  // reference role:      violet     indigo     navy       teal       mint       mint-lt    pale       lime       pale
  brand: pal([0, .08, .20, .33, .48, .62, .76, .90, 1], ['#a21bd6', '#3d17b4', '#1d1072', '#4a2ff0', '#7f70ff', '#a99fff', '#ffe0ec', '#ff9c3f', '#ffdcc9']),
  iris: pal([0, .15, .30, .42, .50, .60, .74, .90, 1], ['#0f0545', '#150858', '#4322f4', '#9d91ff', '#bcb4ff', '#9184ff', '#4a27fb', '#2a11aa', '#250e96']),
  coral: pal([0, .16, .34, .46, .54, .66, .78, .90, 1], ['#8e1466', '#a5156c', '#f43f93', '#ff8a9c', '#ffc7a4', '#ff9a8f', '#ff5a97', '#d62a86', '#c42580']),
  badge: pal([0, .14, .28, .42, .55, .68, .8, .9, 1], ['#2a13a8', '#3a1fd1', '#533afd', '#7f70ff', '#b9b0ff', '#8d7dff', '#5b43fb', '#3f22d8', '#a99fff']),
};
const DEF = { cx: 578, S: 250, ph: .6, a: .85, b: .9, k: .6, L: 18, tw: .02, soft: .004, streak: .05, blob: .1, g: 0, t: 0, off: [.17, .93, 1.1, .31, 1.18, .24, .4] };
// Draw the field region [x0,y0,x1,y1] into `target` canvas (whose pixel size sets the resolution).
export function paint(target, region, p, palette = PAL.brand) {
  p = { ...DEF, ...p }; const w = target.width, h = target.height; if (!w || !h) return;
  gl.viewport(0, 0, w, h); gl.uniform2f(L.Px, w, h); gl.uniform4f(L.R, ...region);
  gl.uniform4f(L.A, p.cx, p.S, p.ph, p.a); gl.uniform4f(L.B, p.b, p.k, p.L, p.tw); gl.uniform4f(L.C, p.soft, p.streak, p.blob, p.g);
  gl.uniform1fv(L.Off, p.off); gl.uniform3fv(L.Col, palette.col); gl.uniform1fv(L.K, palette.pos); gl.uniform1f(L.T, p.t);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  const c = target.getContext('2d'); c.globalCompositeOperation = 'copy'; c.drawImage(cv, 0, cv.height - h, w, h, 0, 0, w, h); c.globalCompositeOperation = 'source-over';
}
