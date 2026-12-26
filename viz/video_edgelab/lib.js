const W=1920,H=1080,TAU=Math.PI*2;
const INK='#07130E',BOT='#0D2B20',BOT2='#1A4A37',BOT3='#2C6B52',CREMA='#F5EBD6',ORO='#FFD23F',ROJO='#FF4A26',MENTA='#8FE3B8',DURAZNO='#FFC79A';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t;
const pr=(t,a,b)=>cl((t-a)/(b-a));
const io=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,oc=t=>1-Math.pow(1-t,3),ic=t=>t*t*t,oe=t=>t>=1?1:1-Math.pow(2,-10*t);
const ob=t=>{const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
const oel=t=>t<=0?0:t>=1?1:Math.pow(2,-10*t)*Math.sin((t*10-.75)*TAU/3)+1;
const obo=t=>{const n=7.5625,d=2.75;if(t<1/d)return n*t*t;if(t<2/d)return n*(t-=1.5/d)*t+.75;if(t<2.5/d)return n*(t-=2.25/d)*t+.9375;return n*(t-=2.625/d)*t+.984375};
const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const ruido=(x,s=0)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(hash(i+s*57),hash(i+1+s*57),u)*2-1};
function rng(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const mix=(a,b,t)=>{const p=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)),x=p(a),y=p(b);return'rgb('+x.map((v,i)=>Math.round(lerp(v,y[i],t))).join(',')+')'};
let g;                                   // contexto activo
const con=(f)=>{g.save();f();g.restore()};
function txt(s,x,y,sz,{w=800,st='normal',col=CREMA,al='center',base='alphabetic',mono=false,ls=0,a=1,trazo=0}={}){
  g.save();g.globalAlpha*=a;g.fontStretch=st;g.font=`${w} ${sz}px ${mono?'Martian':'Archivo'}`;g.letterSpacing=ls+'px';g.textAlign=al;g.textBaseline=base;
  if(trazo){g.lineWidth=trazo;g.strokeStyle=col;g.lineJoin='round';g.strokeText(s,x,y)}else{g.fillStyle=col;g.fillText(s,x,y)}g.restore()}
const ancho=(s,sz,{w=800,st='normal',mono=false,ls=0}={})=>{g.save();g.fontStretch=st;g.font=`${w} ${sz}px ${mono?'Martian':'Archivo'}`;g.letterSpacing=ls+'px';const m=g.measureText(s).width;g.restore();return m};
const rr=(x,y,w,h,r,c)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(c){g.fillStyle=c;g.fill()}};
const circ=(x,y,r,c)=>{g.beginPath();g.arc(x,y,Math.max(0,r),0,TAU);if(c){g.fillStyle=c;g.fill()}};
function luz(x,y,r,col,a=1){g.save();g.globalCompositeOperation='lighter';g.globalAlpha*=a;const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,col);q.addColorStop(.35,col+'55');q.addColorStop(1,col+'00');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r);g.restore()}
function sombra(x,y,w,a=.35){g.save();g.globalAlpha*=a;g.fillStyle='#000';g.beginPath();g.ellipse(x,y,w,w*.16,0,0,TAU);g.fill();g.restore()}
/* Personaje: bola con ojos, piernas y accesorios */
function bola(x,y,r,o={}){
  const {col=ORO,sx=1,sy=1,rot=0,lx=0,ly=0,ojo=1,feliz=0,cejas=0,boca=0,piernas=null,anteojos=null,birrete=0,corona=0,vendas=0,sudor=0,a=1,parp=null,oscuro=0,rubor=0,chicas=0}=o;
  g.save();g.globalAlpha*=a;g.translate(x,y);g.rotate(rot);g.scale(sx,sy);
  if(piernas!==null){g.strokeStyle=oscuro?'#333':INK;g.lineWidth=r*.13;g.lineCap='round';
    for(const k of[0,1]){const f=piernas+k*Math.PI,px=(k?.32:-.32)*r,fx=px+Math.sin(f)*r*.55,fy=r*1.42-Math.max(0,Math.cos(f))*r*.35;
      g.strokeStyle=mix(col.startsWith('#')?col:ORO,INK,.35);g.beginPath();g.moveTo(px,r*.75);g.quadraticCurveTo(px+Math.sin(f)*r*.45,r*1.05,fx,fy);g.stroke();
      g.fillStyle=CREMA;g.beginPath();g.ellipse(fx+r*.1,fy+r*.04,r*.24,r*.13,Math.sin(f)*.3,0,TAU);g.fill()}}
  const q=g.createRadialGradient(-r*.35,-r*.45,r*.1,0,0,r*1.05);const c2=col.startsWith('#')?col:ORO;
  q.addColorStop(0,mix(c2,'#FFFFFF',.45));q.addColorStop(.45,col);q.addColorStop(1,mix(c2,'#5A1500',.38));circ(0,0,r,q);
  if(chicas){g.restore();return}
  if(rubor){g.globalAlpha*=.5;circ(-r*.58,r*.22,r*.16,ROJO);circ(r*.58,r*.22,r*.16,ROJO);g.globalAlpha/=.5}
  const ex=r*.33,ey=-r*.12,er=r*.29,off=lx*r*.16,ofy=ly*r*.12;
  for(const k of[-1,1]){const cx=k*ex+off*.6,cy=ey+ofy*.6;
    if(feliz>.5){g.strokeStyle=INK;g.lineWidth=r*.09;g.lineCap='round';g.beginPath();g.arc(cx,cy+er*.35,er*.7,Math.PI*1.12,Math.PI*1.88);g.stroke();continue}
    const h=er*1.18*ojo*(parp??1);
    if(h<er*.16){g.strokeStyle=INK;g.lineWidth=r*.08;g.lineCap='round';g.beginPath();g.moveTo(cx-er*.7,cy);g.lineTo(cx+er*.7,cy);g.stroke();continue}
    g.fillStyle='#FFFDF6';g.beginPath();g.ellipse(cx,cy,er*Math.min(1.1,.92+.08*ojo),h,0,0,TAU);g.fill();
    g.save();g.clip();circ(cx+off,cy+ofy,er*(ojo>1.15?.36:.55),INK);circ(cx+off-er*.18,cy+ofy-er*.2,er*.17,'#fff');g.restore();
    if(cejas){g.strokeStyle=INK;g.lineWidth=r*.1;g.lineCap='round';g.beginPath();g.moveTo(cx-er*.8,cy-h-r*.1+k*cejas*r*.12);g.lineTo(cx+er*.8,cy-h-r*.1-k*cejas*r*.12);g.stroke()}}
  g.strokeStyle=INK;g.fillStyle=INK;g.lineWidth=r*.075;g.lineCap='round';const my=r*.42+ofy*.5,mx=off*.7;g.beginPath();
  if(boca>=2){g.ellipse(mx,my+r*.06,r*.15*(boca-1),r*.2*(boca-1),0,0,TAU);g.fill()}
  else if(boca>0){g.arc(mx,my-r*.22,r*.34,Math.PI*(.5-.32*boca),Math.PI*(.5+.32*boca));g.stroke()}
  else if(boca<0){g.arc(mx,my+r*.28,r*.3,Math.PI*(1.5+.3*boca),Math.PI*(1.5-.3*boca));g.stroke()}
  if(anteojos!==null){const d=anteojos*r;g.fillStyle=INK;for(const k of[-1,1])rr(k*ex-er*1.15,ey-er*.85+d,er*2.3,er*1.75,er*.6,INK);g.fillRect(-ex,ey-er*.5+d,ex*2,er*.35);
    g.fillStyle='rgba(255,255,255,.55)';for(const k of[-1,1]){g.beginPath();g.moveTo(k*ex-er*.6,ey-er*.6+d);g.lineTo(k*ex-er*.1,ey-er*.6+d);g.lineTo(k*ex-er*.6,ey+er*.2+d);g.fill()}}
  if(birrete){g.save();g.translate(0,-r*.86-(1-birrete)*r*3);g.rotate(-.12);g.fillStyle='#16211c';rr(-r*.55,-r*.05,r*1.1,r*.36,r*.1,'#16211c');g.beginPath();g.moveTo(-r*1.05,-r*.1);g.lineTo(0,-r*.48);g.lineTo(r*1.05,-r*.1);g.lineTo(0,r*.26);g.fill();g.strokeStyle=ORO;g.lineWidth=r*.07;g.beginPath();g.moveTo(0,-r*.1);g.lineTo(r*.8,0);g.lineTo(r*.82,r*.5);g.stroke();circ(r*.82,r*.55,r*.11,ORO);g.restore()}
  if(corona){g.save();g.translate(0,-r*.88-(1-corona)*r*3.5);g.rotate(.1);g.fillStyle=ORO;g.beginPath();g.moveTo(-r*.55,r*.12);g.lineTo(-r*.65,-r*.55);g.lineTo(-r*.28,-r*.2);g.lineTo(0,-r*.7);g.lineTo(r*.28,-r*.2);g.lineTo(r*.65,-r*.55);g.lineTo(r*.55,r*.12);g.fill();circ(0,-r*.05,r*.1,ROJO);g.restore()}
  if(vendas){g.save();g.rotate(-.5);g.fillStyle=CREMA;rr(-r*.42,-r*.93,r*.84,r*.24,r*.08,CREMA);g.fillStyle=mix(CREMA,INK,.25);for(const k of[-1,0,1])circ(k*r*.12,-r*.81,r*.03,mix(CREMA,INK,.35));g.restore()}
  if(sudor){g.fillStyle='#9FE8FF';g.beginPath();const sxx=r*.95,syy=-r*.7+sudor*r*.7;g.moveTo(sxx,syy-r*.26);g.quadraticCurveTo(sxx+r*.2,syy+r*.05,sxx,syy+r*.1);g.quadraticCurveTo(sxx-r*.2,syy+r*.05,sxx,syy-r*.26);g.fill()}
  g.restore()}
const parpadeo=(t,s=0)=>{const p=2.6+hash(s)*1.4,u=(t+s*1.7)%p;return u<.14?Math.abs(u/.07-1):1};
/* trozos que vuelan: determinista */
function esquirlas(t,t0,x,y,n,col,{v=900,gr=1700,sz=14,s=1,vida=1.4,arriba=.5,forma='r'}={}){const u=t-t0;if(u<0||u>vida)return;const r=rng(s*977+n);
  for(let i=0;i<n;i++){const an=r()*TAU,ve=v*(.25+.75*r()),vx=Math.cos(an)*ve,vy=Math.sin(an)*ve-v*arriba,z=sz*(.4+r()),gi=(r()-.5)*18,c=Array.isArray(col)?col[i%col.length]:col;
    g.save();g.globalAlpha*=1-ic(u/vida);g.translate(x+vx*u,y+vy*u+gr*u*u/2);g.rotate(gi*u);
    if(forma=='c')circ(0,0,z*.6,c);else if(forma=='m')moneda(0,0,z,u*14+i,true);else{g.fillStyle=c;g.fillRect(-z/2,-z*.3,z,z*.6)}g.restore()}}
function onda(t,t0,x,y,R,col,dur=.6,lw=14){const u=(t-t0)/dur;if(u<0||u>1)return;g.save();g.globalAlpha*=1-u;g.strokeStyle=col;g.lineWidth=lw*(1-u);circ(x,y,R*oe(u));g.stroke();g.restore()}
function moneda(x,y,r,f,arr=true,{cara=null}={}){const c=Math.cos(f),k=Math.max(.06,Math.abs(c)),up=cara===null?c>0:cara;
  g.save();g.translate(x,y);g.fillStyle='#A8761A';g.beginPath();g.ellipse(0,r*.12*(1-k)+r*.05,r,r*k,0,0,TAU);g.fill();g.fillStyle=ORO;g.beginPath();g.ellipse(0,0,r,r*k,0,0,TAU);g.fill();
  g.scale(1,k);g.strokeStyle='#C98F1E';g.lineWidth=r*.09;circ(0,0,r*.8);g.stroke();g.fillStyle=up?'#1E7A55':ROJO;g.beginPath();const d=up?-1:1;g.moveTo(0,d*r*.45);g.lineTo(r*.42,-d*r*.25);g.lineTo(-r*.42,-d*r*.25);g.fill();g.restore()}
function fondo(a,b,cx=W/2,cy=H*.45,R=1250){const q=g.createRadialGradient(cx,cy,0,cx,cy,R);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(-400,-400,W+800,H+800)}
function haz(x,y,x1,x2,yb,col,a){g.save();g.globalCompositeOperation='lighter';g.globalAlpha*=a;const q=g.createLinearGradient(0,y,0,yb);q.addColorStop(0,col);q.addColorStop(1,col+'00');g.fillStyle=q;g.beginPath();g.moveTo(x-18,y);g.lineTo(x+18,y);g.lineTo(x2,yb);g.lineTo(x1,yb);g.fill();g.restore()}
const polvo=(t,n=60,a=.35,col=CREMA)=>{for(let i=0;i<n;i++){const z=.3+hash(i)*1.2,x=((hash(i+9)*W+t*14*z)%W),y=((hash(i+5)*H-t*9*z)%H+H)%H;g.save();g.globalAlpha*=a*(.3+.7*Math.abs(Math.sin(t*.7+i)));circ(x,y,1.3*z+.4,col);g.restore()}};
function sacudir(t,lst){let x=0,y=0,r=0;for(const[t0,A,d=.45]of lst){const u=t-t0;if(u>=0&&u<d){const k=A*Math.pow(1-u/d,2);x+=ruido(u*38,1+t0)*k;y+=ruido(u*38,2+t0)*k;r+=ruido(u*30,3+t0)*k*.00035}}g.translate(W/2+x,H/2+y);g.rotate(r);g.translate(-W/2,-H/2)}
function rayasPeligro(x,y,w,h,p=0){g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle=ORO;g.fillRect(x,y,w,h);g.fillStyle=INK;for(let i=-2;i<w/h+3;i++){const q=x+(i+p%1)*h*1.1;g.beginPath();g.moveTo(q,y+h);g.lineTo(q+h*.55,y+h);g.lineTo(q+h*1.05,y);g.lineTo(q+h*.5,y);g.fill()}g.restore()}
/* 20.000 caminatas al azar de verdad: 250 tiradas de moneda cada una */
const NC=20000,NP=250;let MEJOR,MUESTRA=[],DENS;
function azar(){const r=rng(20261221);let best=-1;const X=new Int16Array(NP+1),AN=1500,AL=1000,D=new Uint32Array(AN*AL);
  for(let c=0;c<NC;c++){let v=0,sy=0,sxy=0,syy=0,mx=0;for(let i=1;i<=NP;i++){v+=r()<.5?-1:1;X[i]=v;if(v>mx)mx=v;sy+=v;sxy+=v*i;syy+=v*v}
    const n=NP+1,sx=NP*(NP+1)/2,sxx=NP*(NP+1)*(2*NP+1)/6,cov=sxy-sx*sy/n,vx=sxx-sx*sx/n,vy=syy-sy*sy/n,r2=cov*cov/(vx*vy||1),b=cov/vx,p=b>0?b*NP*Math.pow(r2,6)*(v>=mx-2?1:.2):0;
    if(p>best){best=p;MEJOR=Array.from(X)}if(c%80==0)MUESTRA.push(Array.from(X));
    for(let k=0;k<AN;k++){const u=k/AN*NP,i=u|0,q=X[i]+(X[i+1]-X[i])*(u-i),yy=(AL/2-q*6.2)|0;if(yy>=0&&yy<AL)D[yy*AN+k]++}}
  {const F=new Float32Array(D.length);for(let k=0;k<AN;k++){let s=0;for(let y=0;y<AL;y++){s+=D[y*AN+k];if(y>=13)s-=D[(y-13)*AN+k];if(y>=6)F[(y-6)*AN+k]=s/13}}for(let i=0;i<D.length;i++)D[i]=F[i]*8}
  DENS=new OffscreenCanvas(AN,AL);const c=DENS.getContext('2d'),im=c.createImageData(AN,AL);
  for(let i=0;i<D.length;i++){const d=D[i];if(!d)continue;const k=Math.min(1,Math.log1p(d)/7.6);im.data[i*4]=lerp(60,245,k*k);im.data[i*4+1]=lerp(150,235,k);im.data[i*4+2]=lerp(115,205,k*k);im.data[i*4+3]=255*Math.min(1,.10+k*.8)}
  c.putImageData(im,0,0)}
