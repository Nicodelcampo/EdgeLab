function S4(t){ // la explicación, antes del resultado
  const rj=pr(t,E.destruir-.25,E.destruir+.1);fondo(mix('#17483A','#5A1609',rj),mix(INK,'#120301',rj),W/2,H*.4);
  // máquinas acechando
  if(rj>0){for(let i=0;i<5;i++){const x=200+i*380,al=ob(pr(t,E.destruir-.2+i*.09,E.destruir+.3+i*.09)),h=[520,640,720,600,540][i]*al;con(()=>{g.fillStyle='#1E0703';rr(x-150,H-h-120,300,h+300,30);g.fill();g.translate(x,H-h-60);
      if(i%2){g.rotate(t*2.5*(i-2));g.fillStyle='#2F0C05';g.beginPath();for(let k=0;k<24;k++){const R=k%2?150:200;g.lineTo(Math.cos(k*TAU/24)*R,Math.sin(k*TAU/24)*R)}g.fill();circ(0,0,50,'#1E0703');g.rotate(-t*2.5*(i-2))}
      for(const s of[-1,1]){g.save();g.translate(s*44,40);g.rotate(s*.35);g.fillStyle=ROJO;g.beginPath();g.ellipse(0,0,34,17*(.75+.25*Math.sin(t*9+i)),0,0,TAU);g.fill();circ(lerp(-10,10,.5),0,8,INK);g.restore();luz(s*44,40,110,ROJO,.5)}})}}
  con(()=>{sacudir(t,[[E.antes,16,.35],[E.destruir,24,1.2]]);const z=1.06-.06*oc(pr(t,E.d0,E.antes));g.translate(W/2,H/2);g.scale(z,z);g.translate(-W/2,-H/2);
    const p=ob(pr(t,E.d0+.05,E.d0+.55));
    // hoja
    con(()=>{g.translate(690-1250*io(pr(t,E.destruir-.35,E.destruir+.15)),470+900*(1-p));g.rotate(-.035);g.fillStyle='rgba(0,0,0,.35)';g.fillRect(-388,-338,800,710);rr(-400,-350,800,700,10,CREMA);
      txt('MI IDEA',-340,-262,38,{w:900,st:'expanded',al:'left',col:INK});txt('Debería funcionar porque…',-340,-196,42,{w:500,al:'left',col:'#4B5A50'});g.fillStyle='#D9CBAE';for(let i=0;i<6;i++)g.fillRect(-340,-110+i*62,680,2);
      const tot=pr(t,E.d0+.55,E.antes-.15)*6;g.strokeStyle='#1E5FA8';g.lineWidth=6;g.lineCap='round';g.lineJoin='round';for(let l=0;l<6;l++){const k=cl(tot-l);if(k<=0)break;const L=[640,600,655,520,630,380][l];g.beginPath();for(let x=0;x<=L*k;x+=7){const pal=ruido(x*.021+l*9,4)>.52,y=-124+l*62+ruido(x*.11+l*31,2)*15+Math.sin(x*.16)*7;pal||!x?g.moveTo(-336+x,y):g.lineTo(-336+x,y)}g.stroke()}
      const s=pr(t,E.antes-.1,E.antes+.02);if(s>0)con(()=>{g.translate(150,190);const q=lerp(2.6,1,ic(s));g.scale(q,q);g.rotate(-.18);g.globalAlpha=cl(s*2)*.92;g.strokeStyle=ROJO;g.lineWidth=12;rr(-235,-80,470,160,14);g.stroke();txt('ESCRITO ANTES',0,10,50,{w:900,st:'semi-expanded',col:ROJO});txt('SIN MIRAR EL RESULTADO',0,52,23,{w:600,mono:true,col:ROJO})});
    });
    // caja del resultado
    con(()=>{const q=ob(pr(t,E.d0+.25,E.d0+.75));g.translate(1420+900*io(pr(t,E.destruir-.35,E.destruir+.15)),430+800*(1-q));g.rotate(.03+.012*Math.sin(t*2)+.05*Math.sin((t-E.espia)*42)*(t>E.espia)*Math.exp(-(t-E.espia)*3.5));rr(-210,-190,420,380,26,'#102F24');g.strokeStyle='#3C8467';g.lineWidth=7;g.stroke();txt('RESULTADO',0,-120,38,{w:700,mono:true,col:MENTA});g.strokeStyle=CREMA;g.lineWidth=20;g.beginPath();g.arc(0,-8,50,Math.PI,0);g.stroke();rr(-80,-10,160,130,20,ORO);circ(0,44,17,INK);g.fillStyle=INK;g.fillRect(-6,46,12,38)});
    // la idea con lápiz
    const wr=t<E.antes-.15,l=Math.min(5.99,pr(t,E.d0+.55,E.antes-.15)*6),li=Math.floor(l),L=[640,600,655,520,630,380][li],xx=690-336+(l-li)*L,yy=470-124+li*62;
    const sus=pr(t,E.destruir-.1,E.destruir+.12),bx=wr?xx+82:lerp(lerp(xx+82,1020,io(pr(t,E.antes-.15,E.antes+.4))),W/2,io(pr(t,E.destruir-.35,E.destruir+.1))),by=wr?yy+40+6*Math.sin(t*22):lerp(yy+40,760,io(pr(t,E.antes-.15,E.antes+.4)));
    if(p>.9||t>E.d0+.4)con(()=>{const ent=ob(pr(t,E.d0+.3,E.d0+.6));g.translate(bx,by);g.scale(ent,ent);
      if(wr){con(()=>{g.translate(-82,-40);g.rotate(.7+.1*Math.sin(t*22));g.fillStyle='#F2A33A';g.fillRect(20,-9,100,18);g.fillStyle='#F6D9A8';g.beginPath();g.moveTo(20,-9);g.lineTo(0,0);g.lineTo(20,9);g.fill();g.fillStyle=ROJO;g.fillRect(118,-9,18,18)})}
      const es=sus>0?0:io(pr(t,E.espia-.55,E.espia-.05));if(es>0)g.translate(215*es,-60*es-60*Math.sin(Math.PI*pr(t,E.espia-.55,E.espia-.05))+(t>E.espia?70*oc(pr(t,E.espia+.25,E.espia+.6)):0));bola(0,0,62+34*sus,{ojo:sus>0?1.32:1,parp:sus>0?1:parpadeo(t,3),lx:wr?-.8:sus>0?0:.6,ly:wr?.3:sus>0?-.9:-.3,boca:sus>0?-1:wr?.4:t>E.espia&&t<E.espia+.5?2.2:1.2,cejas:sus>0?-1:0,sudor:sus>0?pr(t,E.destruir+.2,E.destruir+1.3):0,rubor:1,sx:1+.04*Math.sin(t*46)*sus,sy:1-.04*Math.sin(t*46)*sus})});
    {const k=pr(t,E.destruir-.02,E.destruir+.16);if(k>0)con(()=>{g.translate(W/2,430);const s=lerp(2.2,1,oe(k))*(1+.05*(t-E.destruir));g.scale(s,s);txt('DESTRUIRLA',8,8,215,{w:900,st:'expanded',col:'#000',a:.4*cl(k*3)});txt('DESTRUIRLA',0,0,215,{w:900,st:'expanded',col:CREMA,a:cl(k*3)})})}
  });
}

const COMP=Array.from({length:26},(_,i)=>({dx:-120-i*62+40*hash(i),r:30+14*hash(i+4),c:[ORO,'#F6B73C','#FFE27A','#EFA94A'][i%4],s:i,cae1:i%3==0,cae2:i%3==1}));
function pasillo(t,v){laboratorio(t,t*v);g.save();for(let i=-1;i<18;i++){const x=((i*140-t*v)%2520+2520)%2520-200;g.fillStyle='#143A2B';g.fillRect(x,832,90,12)}g.restore()}
function cartel(s,k,t,col=ROJO){const p=ob(cl(k));con(()=>{g.translate(W/2,170);g.rotate(-.02);g.scale(p,p);const w=ancho(s,92,{w:900,st:'expanded'})+120;rr(-w/2,-78,w,132,18,col);txt(s,0,22,92,{w:900,st:'expanded',col:CREMA})})}
function S5a(t){ // costos: el molinete que cobra
  pasillo(t,620);const u=t-E.g1,gx=lerp(W+350,W/2+60,oc(pr(t,E.g1,E.g1+.45))),pas=2.75,yy=770;
  con(()=>{sacudir(t,E.mord.map(m=>[m,13,.25]));
    const abr=(()=>{let k=1;for(const m of E.mord){const q=t-m;if(q>-.12&&q<0)k=1-ic((q+.12)/.12);else if(q>=0&&q<.16)k=q/.16}return k})();
    const salida=(b,i)=>{const xb=lerp(-260-i*95,W+900-i*95,(u)/pas);return xb};
    const bichos=[{hero:1,r:64,c:ORO,i:3}].concat(COMP.slice(0,17).map((b,j)=>({...b,i:j<3?j:j+1})));
    // maquina detrás
    con(()=>{rr(gx-190,250,380,620,30,'#5B1D0E');rr(gx-160,280,320,110,14,'#2A0B04');txt('$',gx,372,100,{w:900,col:ORO});rayasPeligro(gx-190,410,380,36,t*.8)});
    for(const b of bichos){const x=salida(b,b.i);if(x<-150||x>W+150)continue;const pasado=x>gx,q=(x-gx)/((W+1160)/pas),chico=b.hero?.86:.74;let y=yy+64-b.r*(pasado?chico:1)-14*Math.abs(Math.sin(t*13+b.i)),rot=0,a=1,ojo=1.1;
      const muere=!b.hero&&b.cae1&&pasado;if(muere){y+=900*q*q*2.2;rot=q*7}
      if(b.hero)luz(x,y,230,ORO,.28);bola(x,y,b.r*(pasado?chico:1),{col:muere?'#B9A46A':b.c,piernas:muere?null:t*13+b.i,rot,ojo:pasado?.75:ojo,lx:.8,boca:muere?2:pasado?-.8:b.hero?.8:1,cejas:pasado&&!muere?-1:0})
      if(pasado&&q<.7)for(let k=0;k<4;k++){const r1=hash(b.i*9+k),x0=gx+(r1-.5)*120+q*(r1-.5)*900,y0=yy-40-650*q*(.6+r1)+1500*q*q;moneda(x0,y0,17,t*16+k)}}
    // mandíbula delante
    con(()=>{const d=170*abr;g.fillStyle='#8E2B14';rr(gx-200,446-d*.15,400,200-d*.4,16);g.fill();g.fillStyle=CREMA;for(let i=0;i<7;i++){const x=gx-188+i*56;g.beginPath();g.moveTo(x,640-d);g.lineTo(x+40,640-d);g.lineTo(x+20,706-d);g.fill()}rr(gx-200,840,400,60,10,'#8E2B14')});
  });cartel('COSTOS REALES',u/.3,t)}
function dado(x,y,s,rot,cara,col=CREMA){con(()=>{g.translate(x,y);g.rotate(rot);g.fillStyle='#C9B991';rr(-s+10,-s+12,2*s,2*s,s*.28);g.fill();const q=g.createLinearGradient(-s,-s,s,s);q.addColorStop(0,'#FFF9EA');q.addColorStop(1,col);rr(-s,-s,2*s,2*s,s*.28,q);const P={1:[[0,0]],3:[[-1,-1],[0,0],[1,1]],5:[[-1,-1],[1,-1],[0,0],[-1,1],[1,1]],6:[[-1,-1],[-1,0],[-1,1],[1,-1],[1,0],[1,1]]}[cara];for(const[a,b]of P)circ(a*s*.52,b*s*.52,s*.17,cara==1?ROJO:INK)})}
function S5b(t){ // azar: dado gigante
  pasillo(t,560);const u=t-E.g2,piso=832;
  con(()=>{sacudir(t,E.bote.map((b,i)=>[b,34,.45]));
    const B=E.bote;let dx=W+500,dy=0;const X=[W+520,1420,860,330,-420];const T=[E.g2,...B,E.g2b];let k=0;while(k<T.length-2&&t>=T[k+1])k++;const q=pr(t,T[k],T[k+1]);dx=lerp(X[k],X[k+1],q);const alt=[420,470,400,300][k];dy=k==0?-lerp(620,0,ic(q)):-4*alt*q*(1-q);
    const s=185,hx=760,salto=Math.sin(Math.PI*pr(t,B[1]-.34,B[1]+.36));
    const hy=piso-56-salto*455;
    for(const b of COMP.slice(3,20)){const x=140+((b.s*173)%1500),muere=b.cae2||b.s%2==0;let tm=9e9;for(let i=0;i<B.length;i++)if(Math.abs(x-X[i+1])<230)tm=B[i];const m=muere&&t>=tm;if(m){esquirlas(t,tm,x,piso-30,12,[b.c,'#FFE9A0'],{v:900,sz:15,s:b.s,forma:'c',vida:.7});const e=pr(t,tm,tm+.12);bola(x,piso-b.r*.18,b.r,{col:'#C9A84A',sy:lerp(1,.16,e),sx:lerp(1,1.6,e),ojo:.1,a:1-pr(t,tm+.5,tm+.9)});continue}
      const susto=Math.abs(x-dx)<420;bola(x,piso-b.r*1.45-(susto?60*Math.abs(Math.sin(t*11+b.s)):10*Math.abs(Math.sin(t*13+b.s))),b.r,{col:b.c,piernas:t*13+b.s,lx:susto?.9:.5,ly:susto?-.8:0,ojo:susto?1.3:1,boca:susto?2:.8})}
    sombra(dx,piso+8,lerp(230,120,cl(-dy/470)),.5);
    for(let i=1;i<5;i++){con(()=>{g.globalAlpha=.10*(5-i);dado(dx+i*34,piso-s-dy*-1-i*6*Math.sign(1),s,-(t-i*.018)*5,1)})}
    dado(dx,piso-s+dy,s,-t*5,[6,3,5,1][k]);
    B.forEach((b,i)=>{onda(t,b,X[i+1],piso,430,CREMA,.5,20);esquirlas(t,b,X[i+1],piso,16,['#2F6F55','#4C8F73'],{v:700,sz:20,s:i+50,vida:.8})});
    luz(hx,hy,260,ORO,.3);bola(hx,hy,62,{piernas:salto>.05?.9:t*13,ojo:1.2,lx:salto>.1?.2:.9,ly:salto>.3?.9:-.4,boca:salto>.3?2:.6,rot:salto*TAU*(t>B[1]?0:0)+salto*.25,sy:1+salto*.08})
  });cartel('AZAR',u/.3,t,'#1E7A55')}
function S5c(t){ // años nunca vistos: túnel de tiempo
  const u=t-E.g3,D=E.e0-E.g3;fondo('#123B3A','#020807',W/2,H*.44,1100);const vx=W/2+60*Math.sin(t*1.3),vy=H*.44,sp=u*4.2+u*u*.7;
  const anios=[2007,2008,2010,2011,2013,2015,2016,2018,2019,2020,2022,2023,2024,2025];
  con(()=>{sacudir(t,[[E.g3,20,.5],[E.g3+.9,14,D]]);g.lineJoin='round';
    for(let i=46;i>=0;i--){const z=(i-(sp*2.2%1))*.42+.18;if(z<=.16)continue;const s=1/z,a=cl(1-z/16)*cl((z-.16)*4);con(()=>{g.translate(vx+(ruido(i*.3+Math.floor(sp*2.2)*.3,1))*30*z,vy);g.rotate(.12*Math.sin((i+Math.floor(sp*2.2))*.22+t*.5));g.globalAlpha=a*.5;g.strokeStyle=(i+Math.floor(sp*2.2))%4==0?ORO:'#3FA887';g.lineWidth=Math.min(26,5*s);rr(-430*s,-270*s,860*s,540*s,70*s);g.stroke()})}
    for(let i=anios.length-1;i>=0;i--){const z=(i+1)*1.15-sp*.66+.4;if(z<.16||z>9)continue;const s=1/z,lado=i%2?1:-1;con(()=>{g.globalAlpha=cl(1.15-z/8)*cl((z-.16)*6);txt(anios[i],vx+lado*250*s,vy+(i%3-.55)*95*s,Math.min(900,120*s),{w:900,st:'expanded',col:z<1.4?CREMA:MENTA})})}
    for(let i=0;i<70;i++){const z=((hash(i)*8-sp*3)%8+8)%8+.15,an=hash(i+3)*TAU,R=(180+300*hash(i+6))/z;const c=Math.cos(an),s=Math.sin(an);g.globalAlpha=cl(1-z/8)*.8;g.strokeStyle=CREMA;g.lineWidth=2.5/Math.sqrt(z);g.beginPath();g.moveTo(vx+c*R,vy+s*R);g.lineTo(vx+c*R*1.12,vy+s*R*1.12);g.stroke()}g.globalAlpha=1;
    for(let i=0;i<9;i++){const t0=E.g3+.25+i*.17,q=t-t0,x0=W/2+(i%2?1:-1)*(170+70*(i%4)),y0=800+20*(i%3);if(q<0)bola(x0,y0-12*Math.abs(Math.sin(t*13+i)),42,{col:COMP[i].c,piernas:t*14+i,ojo:1.2,boca:2,ly:-.4});else if(q<.8){const k=q/.8;bola(x0+(x0-W/2)*2.4*k*k*2,y0-300*k+300*k*k,42*(1+2.4*k*k),{col:COMP[i].c,rot:k*9*(i%2?1:-1),ojo:1.35,boca:2.4,a:1-ic(k)})}}
    const hy=770-12*Math.abs(Math.sin(t*13))-14*Math.sin(t*2);luz(W/2,hy,420,ORO,.45);sombra(W/2,880,90,.4);bola(W/2,hy,84,{piernas:t*14,ojo:.85,lx:.25*Math.sin(t*2.2),ly:-.5,cejas:1,boca:.3,rot:.07*Math.sin(t*5),sx:1+.03*Math.sin(t*40),sy:1})
  });cartel('AÑOS QUE NUNCA VIO',u/.3,t,'#B87A12');const f=pr(t,E.e0-.25,E.e0);if(f>0){g.fillStyle=`rgba(245,235,214,${ic(f)})`;g.fillRect(0,0,W,H)}}

function bovedaPuerta(ang,ab,cer){ // puerta circular; ab 0..1 apertura, cer cerrojos fuera 0..1
  const R=330;for(let i=0;i<12;i++){con(()=>{g.rotate(i*TAU/12);rr(R-40+cer*62,-24,90,48,10,'#B9C7BE')})}
  con(()=>{const k=Math.cos(ab*1.25);g.translate(-R*(1-k),0);g.scale(k,1+.10*Math.sin(ab*1.25));if(ab>0){circ(Math.sin(ab*1.25)*-46/Math.max(.3,k),0,R,'#0E1F18')}
    const q=g.createLinearGradient(-R,-R,R,R);q.addColorStop(0,'#6E8E80');q.addColorStop(.5,'#3E5C4F');q.addColorStop(1,'#22372E');circ(0,0,R,q);g.strokeStyle='#93B3A4';g.lineWidth=10;circ(0,0,R-22);g.stroke();g.strokeStyle='#1B2E26';g.lineWidth=6;circ(0,0,R-70);g.stroke();for(let i=0;i<24;i++){const a=i*TAU/24;circ(Math.cos(a)*(R-46),Math.sin(a)*(R-46),8,'#1B2E26')}
    con(()=>{g.rotate(ang);g.strokeStyle='#D9E4DD';g.lineWidth=24;g.lineCap='round';for(let i=0;i<5;i++){const a=i*TAU/5;g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(a)*165,Math.sin(a)*165);g.stroke();circ(Math.cos(a)*165,Math.sin(a)*165,26,ORO)}circ(0,0,54,'#D9E4DD');circ(0,0,30,'#22372E')});});
}
function S6(t){ // la bóveda
  const u=t-E.e0;fondo('#133A2D','#030A07',W/2,H*.42,1150);const z=lerp(.82,1.16,io(pr(t,E.e0,E.cierra)));
  con(()=>{sacudir(t,[...E.cerr.map(c=>[c,14,.3]),[E.cierra,60,.9]]);g.translate(W/2,470);g.scale(z,z);
    g.strokeStyle='#1D4B39';g.lineWidth=4;for(let i=0;i<9;i++){g.globalAlpha=.7-i*.06;circ(0,0,430+i*95);g.stroke()}for(let i=0;i<32;i++){const a=i*TAU/32;g.globalAlpha=.35;g.beginPath();g.moveTo(Math.cos(a)*430,Math.sin(a)*430);g.lineTo(Math.cos(a)*1300,Math.sin(a)*1300);g.stroke()}g.globalAlpha=1;
    g.fillStyle='#06140E';g.fillRect(-1400,400,2800,700);g.fillStyle='#1D4B39';g.fillRect(-1400,400,2800,5);
    circ(0,0,424,'#2A4539');g.strokeStyle='#4F7867';g.lineWidth=12;circ(0,0,418);g.stroke();circ(0,0,342,'#04100B');
    const nc=E.cerr.filter(c=>t>=c).length,cer=t<E.abre-.1?1-(nc?((nc-1)+ob(pr(t,E.cerr[nc-1],E.cerr[nc-1]+.2)))/3:0):t<E.cierra?0:ob(pr(t,E.cierra,E.cierra+.15));
    const ang=t<E.abre?io(pr(t,E.cerr[0]-.3,E.cerr[2]+.1))*TAU*1.1:TAU*1.1+(t>E.cierra?-oc(pr(t,E.cierra,E.cierra+.8))*TAU*.8:0);
    const ab=t<E.cierra?io(pr(t,E.abre,E.abre+.9))*(1-ic(pr(t,E.cierra-.32,E.cierra))):0;
    if(ab>0){con(()=>{circ(0,0,342);g.clip();const q=g.createRadialGradient(0,0,0,0,0,360);q.addColorStop(0,'#FFFDF2');q.addColorStop(.5,'#FFE9A6');q.addColorStop(1,'#D89A25');g.globalAlpha=cl(ab*1.6);g.fillStyle=q;g.fillRect(-360,-360,720,720)})}
    const hz=pr(t,E.abre+.55,E.cierra-.34),hx=lerp(-540,40,io(pr(t,E.abre+.35,E.cierra-.7))),hy=lerp(330,238,io(pr(t,E.abre+.6,E.cierra-.5))),hs=lerp(60,40,hz),mira=t>E.cierra-.75;
    const heroe=()=>{if(t<E.cierra-.02){sombra(hx,hy+hs*1.6,hs*1.1);luz(hx,hy,170,ORO,.3);bola(hx,hy-8*Math.abs(Math.sin(t*(hz>0&&!mira?12:4))),hs,{piernas:hz>0&&!mira?t*12:0,lx:mira?-.4:.7,ly:mira?.1:-.6,ojo:1.12,parp:parpadeo(t,6),boca:mira?.8:t<E.abre?.2:2,rubor:1})}};
    if(hz>.5)heroe();bovedaPuerta(ang,ab,cer);if(hz<=.5)heroe();
    if(ab>0){con(()=>{g.globalCompositeOperation='lighter';for(let i=0;i<14;i++){const a=i*TAU/14+t*.08,w=.07+.05*hash(i);g.globalAlpha=.10*ab*(.6+.4*Math.sin(t*2+i));g.fillStyle='#FFE08A';g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(a-w)*1500,Math.sin(a-w)*1500);g.lineTo(Math.cos(a+w)*1500,Math.sin(a+w)*1500);g.fill()}});luz(0,0,800,ORO,.42*ab)}
    onda(t,E.cierra,0,0,1100,CREMA,.8,30);if(t>E.cierra)esquirlas(t,E.cierra,0,300,40,['#7FA895','#C8D8CF'],{v:900,sz:12,s:77,forma:'c'});
    // contador de aperturas
    con(()=>{const q=ob(pr(t,E.sola-.55,E.sola-.2));if(q<=0)return;g.translate(575,-285);g.scale(q,q);g.rotate(.03);rr(-170,-130,340,260,24,'#0C2219');g.strokeStyle=ORO;g.lineWidth=7;g.stroke();txt('APERTURAS',0,-76,28,{w:600,mono:true,col:MENTA});const k=pr(t,E.usa,E.usa+.18);con(()=>{g.translate(0,20);g.scale(1,Math.abs(1-2*k)||.01);txt(k<.5?'1':'0',0,64,170,{w:900,st:'expanded',col:k<.5?CREMA:ROJO})});});
  });
  const f=1-pr(t,E.e0,E.e0+.35);if(f>0){g.fillStyle=`rgba(245,235,214,${f})`;g.fillRect(0,0,W,H)}
}
