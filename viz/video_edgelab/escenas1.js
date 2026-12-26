/* E: eventos en segundos (timeline.py) */
const cx0=170,cy0=860;                                   // origen del gráfico
const px=i=>cx0+i*6.05,py=v=>cy0-v*8.6;
function trazoCurva(C,n,fx,fy){g.beginPath();const m=Math.floor(n);for(let i=0;i<=m;i++)i?g.lineTo(fx(i),fy(C[i])):g.moveTo(fx(0),fy(C[0]));if(n>m&&m<C.length-1)g.lineTo(fx(n),fy(lerp(C[m],C[m+1],n-m)))}
const valC=(C,n)=>{const m=Math.min(C.length-1,Math.floor(n));return m>=C.length-1?C[C.length-1]:lerp(C[m],C[m+1],n-m)};
const suave=(C,n,k=6)=>{let s=0,w=0;for(let j=-k;j<=k;j++){const q=cl(n+j,0,C.length-1);s+=valC(C,q);w++}return s/w};

function S1(t){ // la curva perfecta
  const men=t>=E.a2-.06;const n=NP*(.02+.98*io(pr(t,.15,E.hermosa+.1)));
  if(!men){fondo('#FFF6E0','#F7D9A8',W*.72,H*.35);
    con(()=>{g.translate(1420,330);g.rotate(t*.07);g.globalAlpha=.32;g.fillStyle='#FFE9B8';for(let i=0;i<16;i++){g.rotate(TAU/16);g.beginPath();g.moveTo(0,0);g.lineTo(2100,-150);g.lineTo(2100,150);g.fill()}});
    con(()=>{g.translate(1420,330);circ(0,0,150+6*Math.sin(t*3),'#FFE08A');circ(0,0,118,'#FFEDB5')})}
  else{fondo('#3A0D05','#120502')}
  const bx=px(n),by=py(suave(MEJOR,n)),z=lerp(1.75,1,io(pr(t,.5,E.hermosa)));
  const camx=lerp(bx+140,W/2,io(pr(t,1.4,E.hermosa))),camy=lerp(by-40,H/2,io(pr(t,1.4,E.hermosa)));
  con(()=>{ sacudir(t,[[E.a2-.06,38,.7],[E.mentira,26,.6]]);
    g.translate(W/2,H/2);{const z2=z*(men?1+.035*(t-E.a2):1);g.scale(z2,z2)}g.translate(-camx,-camy);
    const tinta=men?'#8A2A17':'#C9A777';g.strokeStyle=tinta;g.globalAlpha=men?.35:.45;g.lineWidth=2;for(let i=0;i<=8;i++){g.beginPath();g.moveTo(cx0-900,cy0-i*100);g.lineTo(W+900,cy0-i*100);g.stroke()}g.globalAlpha=1;
    g.lineWidth=5;g.strokeStyle=men?'#B2432C':'#6B4A22';g.beginPath();g.moveTo(cx0,60);g.lineTo(cx0,cy0);g.lineTo(1840,cy0);g.stroke();
    // relleno
    con(()=>{trazoCurva(MEJOR,n,px,py);g.lineTo(bx,cy0);g.lineTo(cx0,cy0);const q=g.createLinearGradient(0,150,0,cy0);q.addColorStop(0,men?'rgba(255,74,38,.25)':'rgba(255,120,50,.55)');q.addColorStop(1,'rgba(255,150,80,.02)');g.fillStyle=q;g.fill()});
    if(!men){g.lineJoin='round';g.lineCap='round';g.strokeStyle='#FFB37A';g.lineWidth=26;g.globalAlpha=.35;trazoCurva(MEJOR,n,px,py);g.stroke();g.globalAlpha=1;g.strokeStyle='#FF6A2B';g.lineWidth=11;trazoCurva(MEJOR,n,px,py);g.stroke();
      for(let i=0;i<26;i++){const b=i*NP/26;if(b>n)continue;const u=(n-b)/NP*3.2+.02,yy=py(suave(MEJOR,b))-40-90*u-30*hash(i),xx=px(b)+(hash(i+3)-.5)*60,al=Math.sin(Math.min(1,u*1.4)*Math.PI);if(al<=0)continue;con(()=>{g.globalAlpha=al;g.translate(xx,yy);g.rotate(t*2+i);g.fillStyle=i%2?'#fff':'#FF8A3D';const s=8+12*hash(i+7);g.beginPath();for(let k=0;k<8;k++){const R=k%2?s*.35:s*1.3;g.lineTo(Math.cos(k*TAU/8)*R,Math.sin(k*TAU/8)*R)}g.fill()})}}
    else{ // la curva se quiebra
      const u=t-E.a2+.06;for(let s=0;s<25;s++){const a=s*10,b=a+10,r1=hash(s+40),r2=hash(s+80),dl=.12+r1*.35,q=Math.max(0,u-dl);con(()=>{const mx=px(a+5),my=py(MEJOR[a+5]);g.translate(mx+(r2-.5)*160*q,my+1500*q*q*.8);g.rotate((r1-.5)*5*q);g.translate(-mx,-my);g.strokeStyle='#FF4A26';g.lineWidth=11;g.lineCap='round';g.beginPath();for(let i=a;i<=b;i++)i==a?g.moveTo(px(i),py(MEJOR[i])):g.lineTo(px(i),py(MEJOR[i]));g.stroke()})}}
    const pend=(suave(MEJOR,Math.min(NP,n+3))-suave(MEJOR,Math.max(0,n-3)))/6*8.6/6.05;
    const gu=men?ob(pr(t,E.a2+.05,E.a2+.35)):0,posa=pr(t,E.hermosa-.15,E.hermosa+.12);
    if(men){bola(bx,by-62-26*Math.sin(Math.PI*pr(t,E.a2-.06,E.a2+.28)),66,{col:'#FF7A2E',ojo:1.35,anteojos:lerp(-.05,.62,gu),lx:-.35,ly:-.1,boca:-1,sudor:pr(t,E.a2+.2,E.a2+1),sy:1-.08*Math.sin(t*50)*pr(t,E.a2,E.a2+.2)})}
    else bola(bx,by-60-10*Math.abs(Math.sin(t*7)),66,{col:'#FF7A2E',rot:-Math.atan(pend)*.6+.06*Math.sin(t*7)-.14*posa,anteojos:-.05,boca:1.25,rubor:1,sx:1+.05*Math.sin(t*14),sy:1-.05*Math.sin(t*14)});
    if(!men&&posa>0){con(()=>{const k=1-pr(t,E.hermosa+.1,E.hermosa+.6);g.translate(bx+30,by-92);g.rotate(t*3);g.scale(k*posa*1.5,k*posa*1.5);g.fillStyle='#fff';g.beginPath();for(let i=0;i<8;i++){const R=i%2?7:52;g.lineTo(Math.cos(i*TAU/8)*R,Math.sin(i*TAU/8)*R)}g.fill()})}
  });
  if(men){const k=pr(t,E.mentira-.05,E.mentira+.16);if(k>0){con(()=>{g.translate(790,540);const s=lerp(2.6,1,oe(k));g.scale(s,s);g.rotate(-.05);g.globalAlpha=cl(k*3);txt('MENTIRA',10,96,252,{w:900,st:'expanded',col:'#000',a:.35});txt('MENTIRA',0,86,252,{w:900,st:'expanded',col:CREMA})})}
    const f=1-pr(t,E.a2-.06,E.a2+.1);if(f>0){g.fillStyle=`rgba(255,240,220,${f})`;g.fillRect(0,0,W,H)}}
}

function S2(t){ // monedas → 20.000 caminatas
  const z=lerp(13,1,io(pr(t,E.veinte-.25,E.veinte+1.7)));const nd=5;let k=0,ult=-9;for(let i=0;i<nd;i++)if(t>=E['c'+(i+1)]){k=i+1;ult=E['c'+(i+1)]}
  fondo(BOT,INK);polvo(t,40,.2);
  const fx=i=>210+i*6,fy=v=>640-v*6.2;
  const kk=t<E.veinte?k-1+oc(pr(t,ult,ult+.16)):lerp(nd,NP,io(pr(t,E.veinte-.1,E.linda-.5)));const n=Math.max(0,kk);
  const zc=t<E.veinte-.25?13:z,bx=fx(n),kz=(zc-1)/12,fxC=210-(lerp(210,713,kz)-W/2)/zc,fyC=640-(lerp(640,636,kz)-H/2)/zc;
  const sel=pr(t,E.linda-.75,E.linda-.15);
  con(()=>{sacudir(t,[[E.linda,14,.4]]);g.translate(W/2,H/2);g.scale(zc,zc);g.translate(-fxC,-fyC);
    g.save();g.beginPath();g.rect(fx(0),0,(n)*6,H*2);g.clip();
    const af=pr(t,E.veinte,E.veinte+.5);
    if(af>0){g.globalAlpha=af*lerp(1,.28,sel)*cl(1.6-zc/9);g.drawImage(DENS,210,640-500);
      g.globalAlpha=af*lerp(.5,.08,sel);g.lineWidth=1.3/Math.sqrt(zc);for(let i=0;i<MUESTRA.length;i+=1){g.strokeStyle=i%7==0?ORO:i%3?CREMA:MENTA;trazoCurva(MUESTRA[i],n,fx,fy);g.stroke()}}
    g.restore();
    g.lineJoin='round';g.lineCap='round';if(zc>3){g.globalAlpha=.25*cl((zc-3)/6);g.strokeStyle=CREMA;g.lineWidth=.25;for(let i=0;i<9;i++){g.setLineDash([1,1]);g.beginPath();g.moveTo(fx(i),fy(8));g.lineTo(fx(i),fy(-8));g.stroke()}g.setLineDash([]);g.globalAlpha=1}
    g.strokeStyle='#FF6A2B';g.lineWidth=zc>2?1.15*Math.pow(13/zc,.55):lerp(4.5,9,sel);if(sel>0&&zc<1.5){g.save();g.globalAlpha=.35*sel;g.lineWidth=26;trazoCurva(MEJOR,n,fx,fy);g.stroke();g.restore()}trazoCurva(MEJOR,n,fx,fy);g.stroke();
    const r=lerp(4.6,46,1-(zc-1)/12)*(zc>1.01?1:1),rb=60/Math.max(1,zc)+(zc<1.01?0:0),R=lerp(rb,48,sel),salto=t<E.veinte?Math.sin(Math.PI*pr(t,ult,ult+.2))*R*.9:0;
    bola(bx,fy(valC(MEJOR,n))-R*1.05-salto,R,{col:'#FF7A2E',ojo:t<E.veinte?1.1:1,lx:t<E.veinte?-.2:.4,ly:t<E.veinte?-.9:0,boca:sel>.5?1.4:.6,corona:sel>0?obo(pr(t,E.linda-.1,E.linda+.45)):0,feliz:t>E.linda+.5?1:0,sy:1+.12*Math.sin(Math.PI*pr(t,ult,ult+.2)),rubor:1});
  });
  // moneda grande
  const am=1-pr(t,E.veinte-.1,E.veinte+.25);if(am>0&&t>E.b0){let q=0;for(let i=0;i<nd;i++)if(t>=E['c'+(i+1)]-.34)q=i+1;const t1=E['c'+q]||0,u=pr(t,t1-.34,t1),cara=q>0?MEJOR[q]>MEJOR[q-1]:true;
    con(()=>{g.globalAlpha=am;const yy=300-190*Math.sin(Math.PI*u)*(q>0?1:0)-(1-ob(pr(t,E.b0,E.b0+.25)))*400,f=u<1?u*Math.PI*6+(cara?0:Math.PI):(cara?0:Math.PI);moneda(1450,yy,112,f,true,u>=1?{cara}:{});
      if(u>=1){onda(t,t1,1450,yy,190,cara?MENTA:ROJO,.4);txt(cara?'CARA: SUBE':'CECA: BAJA',1450,500,38,{w:600,mono:true,col:cara?MENTA:ROJO})}})}
  // lluvia de monedas
  const ll=pr(t,E.veinte-.1,E.veinte+.3)*(1-pr(t,E.linda-1.3,E.linda-.8));if(ll>0)for(let i=0;i<110;i++){const v=700+700*hash(i),y=((hash(i+3)*1500+(t-E.veinte)*v)%1500)-200,x=hash(i+8)*W;con(()=>{g.globalAlpha=ll*.85;moneda(x,y,14+26*hash(i+5),t*(9+8*hash(i))+i)})}
  const c=pr(t,E.veinte,E.linda-.9);if(c>0){const a=1-pr(t,E.b2-.5,E.b2-.2);txt(Math.round(NC*oc(c)).toLocaleString('es-AR'),250,250,150,{w:900,st:'expanded',al:'left',a});txt('curvas hechas con pura suerte',256,310,34,{w:500,mono:true,al:'left',col:MENTA,a})}
  if(sel>0){const p=ob(pr(t,E.linda,E.linda+.35)),bxf=fx(NP),byf=fy(MEJOR[NP]);if(p>0)con(()=>{g.translate(bxf-330,byf-120);g.scale(p,p);g.rotate(-.06);rr(-215,-48,430,96,48,CREMA);txt('LA MÁS LINDA',0,17,46,{w:850,st:'semi-expanded',col:INK});g.strokeStyle=CREMA;g.lineWidth=8;g.lineCap='round';g.beginPath();g.moveTo(222,30);g.quadraticCurveTo(262,52,268,42);g.stroke()})}
}

function S2b(t){ // el azar parece un genio, y después se cae
  const cae=pr(t,E.cae,E.cae+.75),mir=t>E.mira;
  fondo('#5B1D0E','#1B0703',W/2,H*.4);haz(300,-40,W/2-420,W/2+200,860,'#FFB070',.35);haz(1620,-40,W/2-200,W/2+420,860,'#FFB070',.35);
  con(()=>{sacudir(t,[[E.genio,12,.3]]);
    // cortinas
    for(const s of[-1,1])for(let i=0;i<7;i++){const x=s<0?i*52:W-i*52;con(()=>{const q=g.createLinearGradient(x-30,0,x+30,0);q.addColorStop(0,'#7A160A');q.addColorStop(.5,'#C4311A');q.addColorStop(1,'#5E0F06');g.fillStyle=q;g.beginPath();g.moveTo(x-30,0);g.lineTo(x+30,0);g.quadraticCurveTo(x+30+s*-14*Math.sin(t+i),500,x+30,1000);g.lineTo(x-30,1000);g.fill()})}
    const p=ob(pr(t,E.b2-.15,E.b2+.35));con(()=>{g.translate(W/2,205);g.scale(p,p);txt('EL AZAR',0,0,56,{w:500,mono:true,col:DURAZNO,ls:18});const k=pr(t,E.genio-.05,E.genio+.2);if(k>0){g.scale(lerp(1.8,1,oe(k)),lerp(1.8,1,oe(k)));txt('GENIO',0,190,230,{w:900,st:'expanded',col:CREMA,a:cl(k*3)})}});
    // tarima
    const ty=800;con(()=>{g.translate(0,cae>0?0:0);rr(W/2-230,ty,460,400,18,'#3A1209');rr(W/2-260,ty-26,520,50,14,'#8E3A20');txt('N.º 1',W/2,ty+110,64,{w:900,st:'expanded',col:DURAZNO});});
    // público
    for(let i=0;i<22;i++){const x=60+i*86+20*hash(i),b=Math.abs(Math.sin(t*(8+hash(i))+i))*26*(mir?0:1);con(()=>{g.globalAlpha=.95;circ(x,1010-b,48,'#2A0C05');if(!mir&&i%3==0){g.strokeStyle='#2A0C05';g.lineWidth=16;g.lineCap='round';g.beginPath();g.moveTo(x-34,990-b);g.lineTo(x-58,930-b);g.moveTo(x+34,990-b);g.lineTo(x+58,930-b);g.stroke()}})}
    // trampa: se abre el piso
    const ab=pr(t,E.mira,E.mira+.12);if(ab>0){g.fillStyle='#0A0201';g.beginPath();g.ellipse(W/2,ty-2,170*ob(ab),26*ob(ab),0,0,TAU);g.fill()}
    const y=ty-138+1500*cae*cae,b=mir?0:Math.abs(Math.sin((t-E.b2)*6.5))*18;
    con(()=>{if(cae>0){g.beginPath();g.rect(0,-200,W,ty+200);g.clip()}
      bola(W/2,y-b,122,{col:'#FF7A2E',birrete:mir?1:obo(pr(t,E.b2+.1,E.b2+.8)),ojo:mir?1.35:1,anteojos:null,lx:mir?0:.4*Math.sin(t*2),ly:mir?(t<E.mira+.33?1:0):-.2,boca:mir?-1:1.4,rubor:1,cejas:mir?-1:0,sy:1+cae*.35,sx:1-cae*.2,rot:cae*.0})});
    if(cae>.25)con(()=>{const u=t-E.cae-.2;bola(W/2+20,ty-250+260*u*0+Math.min(230,900*u*u*.4),.01,{});g.translate(W/2+Math.sin(u*9)*40,ty-300+240*oc(cl(u*1.3)));g.rotate(Math.sin(u*9)*.3);g.fillStyle='#16211c';g.beginPath();g.moveTo(-128,-12);g.lineTo(0,-58);g.lineTo(128,-12);g.lineTo(0,32);g.fill();g.strokeStyle=ORO;g.lineWidth=8;g.beginPath();g.moveTo(0,-12);g.lineTo(98,0);g.lineTo(100,60);g.stroke()});
    if(!mir)for(let i=0;i<60;i++){const u=(t-E.b2)*.55+hash(i)*2;if(t<E.genio-.1&&i>12)continue;const x=hash(i+2)*W+Math.sin(t*3+i)*30,yy=((hash(i+4)+u)%1)*900;con(()=>{g.translate(x,yy);g.rotate(t*4+i);g.fillStyle=[ORO,CREMA,'#FF8A5A'][i%3];g.fillRect(-9,-5,18,10)})}
  });
  const f=1-pr(t,E.genio,E.genio+.18);if(t>E.genio&&f>0){g.fillStyle=`rgba(255,250,240,${f*.7})`;g.fillRect(0,0,W,H)}
  const n=pr(t,E.cae+.45,E.c0);if(n>0){g.fillStyle=INK;g.globalAlpha=n;g.fillRect(0,0,W,H);g.globalAlpha=1}
}

function laboratorio(t,off=0){ // fondo de laboratorio
  fondo('#14402F',INK,W/2,H*.35,1300);
  g.save();g.strokeStyle='#1F5A44';g.lineWidth=3;for(let i=-1;i<9;i++){const x=((i*260-off*.3)%2340+2340)%2340-200;rr(x,130,200,560,16);g.globalAlpha=.4;g.stroke();g.globalAlpha=.55;for(let k=0;k<5;k++){const on=hash(i*7+k+Math.floor(t*1.3+k*.3))>.5;circ(x+40+k*30,170,6,on?MENTA:'#1F5A44')}
    g.globalAlpha=.25;g.beginPath();for(let q=0;q<=20;q++){const yy=420+ruido(q*.5+t*.6+i*9,i+3)*70;q?g.lineTo(x+20+q*8,yy):g.moveTo(x+20,yy)}g.stroke()}g.restore();
  g.fillStyle='#0A2118';g.fillRect(-300,820,W+600,500);g.fillStyle='#1E5641';g.fillRect(-300,820,W+600,6)}

function martillo(x,y,golpe){g.fillStyle='#24382F';g.fillRect(x-34,-300,68,y+110);g.fillStyle='#3B5A4C';g.fillRect(x-34,-300,18,y+110);rr(x-190,y-190,380,190,20,'#4A6A5B');rr(x-190,y-190,380,40,20,'#6C9080');rayasPeligro(x-190,y-50,380,50)}
function S3(t){ // laboratorio: la linda se rompe, la rugosa resiste
  const l=pr(t,E.c0,E.c0+.5);laboratorio(t);haz(W/2,-60,W/2-700,W/2+700,860,'#8FE3B8',.22*l);polvo(t,50,.3);
  const A=540,B=1380,pis=800;
  con(()=>{sacudir(t,[[E.smash,34,.6],[E.clang,46,.8]]);
    // título cinético
    const tt=1-pr(t,E.nobusca-.35,E.nobusca-.1),ti=pr(t,E.c0+.15,E.c0+.5);
    if(tt>0){con(()=>{g.globalAlpha=tt;txt('EdgeLab',W/2,lerp(420,390,oc(ti)),190,{w:850,st:'semi-expanded',a:ti});const k=pr(t,E.contrario-.1,E.contrario+.2);if(k>0)txt('nació para lo contrario',W/2,480+40*(1-oc(k)),62,{w:450,col:MENTA,a:k})})}
    const ped=ob(pr(t,E.nobusca-.3,E.nobusca+.1));
    if(ped>0){for(const[x,k]of[[A,0],[B,1]]){const p=k?ob(pr(t,E.busca-.35,E.busca)):ped;if(p<=0)continue;const y=pis+400*(1-p);rr(x-210,y-70,420,140,14,'#1D4A38');rr(x-230,y-96,460,44,12,'#2F6F55')}
      const pts=(x,y,rug)=>{g.beginPath();for(let i=0;i<=60;i++){const u=i/60,r=rug?ruido(i*.42,rug)*46+ruido(i*1.1,rug+1)*14:0,xx=x-180+360*u,yy=y-30-210*Math.pow(u,1.25)+r*Math.min(1,u*4);i?g.lineTo(xx,yy):g.moveTo(xx,yy)}};
      const yA=pis-110+400*(1-ped);g.lineCap='round';g.lineJoin='round';
      if(t<E.smash){g.strokeStyle='#FF8A5A';g.globalAlpha=.3;g.lineWidth=40;pts(A,yA);g.stroke();g.globalAlpha=1;g.lineWidth=20;g.strokeStyle='#FF6A2B';pts(A,yA);g.stroke();for(let i=0;i<5;i++)con(()=>{const s=Math.sin(t*4+i*2);g.translate(A-160+i*80,yA-190-30*(i%2));g.scale(s*.8,s*.8);g.fillStyle='#fff';g.beginPath();for(let k=0;k<8;k++){const R=k%2?5:24;g.lineTo(Math.cos(k*TAU/8)*R,Math.sin(k*TAU/8)*R)}g.fill()})}
      const pB=ob(pr(t,E.busca-.35,E.busca));if(pB>0){const yB=pis-110+400*(1-pB),v=t>E.clang?Math.sin((t-E.clang)*70)*14*Math.exp(-(t-E.clang)*6):0;con(()=>{g.translate(0,v);g.strokeStyle=ORO;g.globalAlpha=.25+.4*Math.exp(-Math.max(0,t-E.clang)*3)*(t>E.clang);g.lineWidth=56;pts(B,yB,5);g.stroke();g.globalAlpha=1;g.lineWidth=26;pts(B,yB,5);g.stroke();g.strokeStyle='#FFF0B0';g.lineWidth=7;pts(B,yB-6,5);g.stroke()})}
      // martillos
      const yh=(te,rest,hit,reb)=>{const u=t-te;if(u<-.7)return -260;if(u<-.13)return lerp(-260,rest,oc(pr(u,-.7,-.35)))-30*pr(u,-.35,-.13);if(u<0)return lerp(rest-30,hit,ic(pr(u,-.13,0)));return reb?lerp(hit-150*Math.abs(Math.sin(cl(u*4)*Math.PI))*Math.exp(-u*3),-260,io(pr(u,.75,1.2))):lerp(hit,-260,io(pr(u,.35,.8)))};
      const h1=yh(E.smash,430,pis-96,false);martillo(A,h1);
      const h2=yh(E.clang,380,pis-345,true);con(()=>{const u=t-E.clang;if(u>0){g.translate(B,h2);g.rotate(.10*oel(cl(u*1.4))*(1-pr(u,.75,1.2)));g.translate(-B,-h2)}martillo(B,h2)});
      esquirlas(t,E.smash,A,pis-150,46,['#FF6A2B','#FFB37A','#FF4A26',CREMA],{v:1100,sz:26,s:3});onda(t,E.smash,A,pis-100,420,'#FF8A5A');
      esquirlas(t,E.clang,B,pis-330,40,[ORO,'#FFF3C0','#fff'],{v:1300,sz:11,s:8,forma:'c',vida:.9});onda(t,E.clang,B,pis-300,620,ORO,.8,22);if(t>E.clang)luz(B,pis-280,520,ORO,.7*Math.exp(-(t-E.clang)*3))}
    // la idea despierta
    const ap=oc(pr(t,E.c0+.05,E.c0+.4)),ag=Math.max(Math.exp(-Math.max(0,t-E.smash)*3)*(t>E.smash-.1),(t>E.clang-.15)*Math.exp(-Math.max(0,t-E.clang)*2.5));
    const d=pr(t,E.c0+.4,E.c0+.75),lx=t<E.nobusca-.2?0:t<E.busca-.2?-.9:.95;sombra(W/2,832,64);luz(W/2,740,260,ORO,.25*ap);
    bola(W/2,768-8*Math.abs(Math.sin(t*4))+ag*8,58,{a:ap,ojo:t>E.smash-.05&&ag>.2?.12:lerp(.02,1.08,ob(d)),parp:parpadeo(t,2),lx,ly:t<E.nobusca-.2?-.7:-.25,sy:1-ag*.3,sx:1+ag*.22,boca:t>E.clang+.5?1.3:t>E.smash&&t<E.smash+1.1?2:.7,rubor:1})
  });
}
