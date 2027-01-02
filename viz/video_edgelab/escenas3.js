const TOTAL=538668476,CAMP=997,NOREP=162,GUARDAS=72;
function ficha(x,y,w,h,i,a){g.globalAlpha=a;g.fillStyle=['#1B4B39','#20553F','#173F31'][i%3];g.fillRect(x,y,w,h);g.fillStyle=i%9==4?ORO:'#3F8E70';g.fillRect(x+w*.12,y+h*.2,w*.42,h*.12);g.strokeStyle=ROJO;g.lineWidth=Math.max(1,w*.045);if(i%9!=4){const q=h*.16,cx=x+w*.8,cy=y+h*.62;g.beginPath();g.moveTo(cx-q,cy-q);g.lineTo(cx+q,cy+q);g.moveTo(cx+q,cy-q);g.lineTo(cx-q,cy+q);g.stroke()}g.globalAlpha=1}
function S7(t){ // el archivo infinito
  const u=t-E.f0;fondo('#10362A','#020705',W/2,H/2,1100);const vx=W/2,vy=H/2-20,cam=(1-Math.pow(1-cl(u/(E.f1b-E.f0)),2.2))*46;
  const ce=io(pr(t,E.f1b-.1,E.f1b+.5));
  con(()=>{ if(ce>0){g.globalAlpha=1-ce*.75}
    for(let k=34;k>=0;k--){const z=k*.62+(cam%.62)+.12-.0,idx=Math.floor(cam/.62)-k+4000;if(z<.34)continue;const s=1/z,a=cl(1-z/19)*cl((z-.34)*5);
      for(let f=0;f<6;f++)for(const l of[-1,1]){const h=150*s,w=70*s,x=vx+l*640*s,y=vy+(f-3)*165*s;if(Math.abs(x-vx)>W*.62+w)continue;g.save();g.globalAlpha=1;g.beginPath();const z2=z+.52,s2=1/z2,x2=vx+l*640*s2,y1=y,yb=y+h,y2=vy+(f-3)*165*s2,yb2=y2+150*s2;g.moveTo(x,y1);g.lineTo(x2,y2);g.lineTo(x2,yb2);g.lineTo(x,yb);g.closePath();const id=(idx*13+f*7+(l>0?3:0))%97,oro=id%19==0;
        g.globalAlpha=a*(1-ce*.7);g.fillStyle=oro?'#6B5613':['#1C4F3C','#225C46','#194433'][id%3];g.fill();g.strokeStyle=oro?ORO:'#3C8467';g.lineWidth=Math.max(.6,1.6*s);g.stroke();
        if(!oro&&z<9){const mx=(x+x2)/2,my=(y1+yb+y2+yb2)/4,qx=(x2-x)*.22,qy=22*(s+s2)/2;g.strokeStyle=ROJO;g.lineWidth=Math.max(1,5*(s+s2)/2);g.beginPath();g.moveTo(mx-qx,my-qy);g.lineTo(mx+qx,my+qy);g.moveTo(mx+qx,my-qy);g.lineTo(mx-qx,my+qy);g.stroke()}g.restore()}}
    luz(vx,vy,420,'#FFE9A6',.22)});
  const cu=oe(pr(t,E.f0+.15,E.cuenta))*0+Math.pow(pr(t,E.f0+.15,E.cuenta),2.4),nn=Math.round(TOTAL*cu),p=pr(t,E.f0+.1,E.f0+.4)*(1-pr(t,E.f1b-.15,E.f1b+.1));
  con(()=>{sacudir(t,[[E.cuenta,26,.5]]);if(p>0){const b=1+.08*Math.exp(-Math.max(0,t-E.cuenta)*7)*(t>=E.cuenta);g.translate(W/2,vy+70);g.scale(b,b);g.globalAlpha=p;const s=nn.toLocaleString('es-AR');const sz=205;g.fillStyle='rgba(3,10,7,.62)';rr(-800,-205,1600,350,40);g.fill();txt(s,0,0,sz,{w:900,st:'expanded',col:t>=E.cuenta?ORO:CREMA});const an=pr(t,E.anot-.25,E.anot);txt(an>0?`${CAMP} campañas · todas anotadas`:'pruebas hechas',0,92,46,{w:500,mono:true,col:MENTA})}});
  onda(t,E.cuenta,W/2,vy,900,ORO,.8,18);
  if(ce>0){ // un cajón
    con(()=>{sacudir(t,[[E.f1b+.35,16,.3]]);const q=ob(pr(t,E.f1b,E.f1b+.45)),ab=ob(pr(t,E.f1b+.3,E.f1b+.7));g.translate(W/2,520);g.scale(q,q);rr(-560,-330,1120,680,34,'#143C2D');g.strokeStyle='#3C8467';g.lineWidth=8;g.stroke();
      rr(-480,-250,960,250,22,'#040E0A');
      for(let i=0;i<7;i++){const x=-390+i*130,s=ob(pr(t,E.f1b+.45+i*.05,E.f1b+.85+i*.05));con(()=>{g.beginPath();g.rect(-480,-420,960,450+ab*60);g.clip();const sal=i==3?1:0;bola(x,90-s*(135+(sal?70:0))-10*Math.abs(Math.sin(t*5+i)),sal?72:50,{col:sal?'#FF9A4A':['#9FB3A6','#C9A84A','#B9785A'][i%3],vendas:i%2==1||sal?1:0,ojo:sal?1.1:.6+.3*hash(i),parp:parpadeo(t,i),lx:sal?0:.5*Math.sin(t+i),boca:sal?1.4:-.5+.9*(i%2),rubor:sal})})}
      con(()=>{g.translate(0,40+ab*50);const k=1+ab*.05;g.scale(k,k);rr(-490,-60,980,280,24,'#1F5A44');g.strokeStyle='#57A98A';g.lineWidth=6;g.stroke();rr(-330,-22,660,118,12,CREMA);txt('NO REPETIR',0,54,70,{w:900,st:'expanded',col:ROJO});txt(`${NOREP} ideas descartadas`,0,160,40,{w:600,mono:true,col:CREMA})});});
  }
}
function robot(x,y,col,o={}){const{giro=0,lx=0,brazo=0,enojo=0,t=0,tool='',flip=1}=o;con(()=>{g.translate(x,y+Math.sin(t*3+x)*5);g.scale(flip,1);sombra(0,232,130,.4);
  rr(-52,150,34,80,10,'#22372E');rr(18,150,34,80,10,'#22372E');rr(-70,215,64,24,10,CREMA);rr(8,215,64,24,10,CREMA);
  rr(-110,-10,220,180,38,col);g.fillStyle='rgba(255,255,255,.14)';rr(-110,-10,220,56,38);g.fill();circ(0,85,34,INK);for(let i=0;i<8;i++){const a=i*TAU/8+t*2;circ(Math.cos(a)*22,85+Math.sin(a)*22,4,CREMA)}
  g.save();g.translate(0,-70);g.rotate(giro);rr(-130,-100,260,160,46,col);rr(-104,-74,208,108,32,INK);for(const k of[-1,1]){g.fillStyle=enojo?ORO:MENTA;g.save();g.translate(k*46+lx*14,-20);if(enojo){g.beginPath();g.rect(-30,-30,60,70);g.clip();g.rotate(0);g.beginPath();g.ellipse(0,0,24,26,0,0,TAU);g.fill();g.fillStyle=INK;g.beginPath();g.moveTo(-32,-34);g.lineTo(32,-34);g.lineTo(32,k>0?-26:-6);g.lineTo(-32,k>0?-6:-26);g.fill()}else{g.beginPath();g.ellipse(0,0,22,26*parpadeo(t,x),0,0,TAU);g.fill()}g.restore()}
  g.strokeStyle=enojo?ORO:MENTA;g.lineWidth=7;g.lineCap='round';g.beginPath();enojo?(g.moveTo(-16,20),g.lineTo(16,20)):g.arc(0,8,16,.3,Math.PI-.3);g.stroke();g.strokeStyle=col;g.lineWidth=10;g.beginPath();g.moveTo(0,-100);g.lineTo(0,-140);g.stroke();circ(0,-148,15,Math.sin(t*8)>0?ORO:ROJO);g.restore();
  g.save();g.translate(100,40);g.rotate(brazo);g.strokeStyle=col;g.lineWidth=30;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.lineTo(86,-20);g.stroke();
  if(tool=='paleta'||tool=='no'){g.translate(100,-26);g.rotate(.2);g.fillStyle='#C98F4A';g.fillRect(-9,0,18,60);g.beginPath();g.ellipse(0,-50,58,66,0,0,TAU);g.fillStyle=tool=='no'?ROJO:'#2F7BC4';g.fill();if(flip<0)g.scale(-1,1);txt(tool=='no'?'NO':'¿Y SI?',0,-32,tool=='no'?50:25,{w:900,st:'semi-expanded'})}g.restore()})}
function S8(t){ // ping-pong de agentes, después el muro
  const R=E.golpes,mu=io(pr(t,E.muro-.15,E.muro+.35));laboratorio(t);
  if(mu<1)con(()=>{g.translate(-W*mu,0);sacudir(t,R.map((r,i)=>[r,i%2?12:5,.2]));
    const xi=560,xd=1360,yb=520;let k=-1;for(let i=0;i<R.length;i++)if(t>=R[i])k=i;
    g.fillStyle='#2F6F55';g.fillRect(420,790,1080,22);g.fillStyle='#1D4A38';g.fillRect(520,812,26,200);g.fillRect(1374,812,26,200);g.fillStyle=CREMA;g.globalAlpha=.85;g.fillRect(956,716,8,76);g.globalAlpha=1;
    const sw=(j)=>{let m=0;R.forEach((r,i)=>{if(i%2==j){const q=t-r;if(q>-.2&&q<.3)m=q<0?-.9*pr(q,-.2,-.06)*(1-pr(q,-.06,0))+.7*pr(q,-.06,0):.7*(1-q/.3)}});return m};
    robot(330,610,'#2F7BC4',{t,brazo:-.55+sw(0),lx:.8,giro:.05*Math.sin(t*4),tool:'paleta'});robot(1590,610,'#C4482C',{t,brazo:-.55+sw(1)*1.15,lx:.8,enojo:1,giro:-.05*Math.sin(t*4),tool:'no',flip:-1});
    if(k>=0){const t0=R[k],t1=R[k+1]??t0+.6,q=cl((t-t0)/(t1-t0)),de=k%2?xd:xi,a=k%2?xi:xd,fin=k==R.length-1;let x=lerp(de,a,q),y=yb-Math.sin(Math.PI*q)*230;
      if(fin){const v=t-t0;x=de-300*v;y=yb-300*v+1500*v*v}
      const c=[ORO,'#FFE27A','#F6B73C'][Math.floor(k/2)%3];for(let i=5;i>0;i--){const qq=cl(q-i*.045);if(!fin)con(()=>{g.globalAlpha=.09*(6-i);circ(lerp(de,a,qq),yb-Math.sin(Math.PI*qq)*230,44-i*4,c)})}
      bola(x,y,48,{col:c,rot:t*9*(k%2?-1:1),ojo:1.3,boca:2,vendas:k%2,lx:.4});
      R.forEach((r,i)=>{onda(t,r,i%2?xd:xi,yb,i%2?260:150,i%2?ROJO:'#6FB4F0',.35,18);if(i%2)esquirlas(t,r,xd,yb,12,[ORO,CREMA],{v:800,sz:14,s:i,forma:'c',vida:.5})})}
    const p1=ob(pr(t,E.g0+.1,E.g0+.4)),p2=ob(pr(t,E.otros-.15,E.otros+.15));con(()=>{g.translate(330,190);g.scale(p1,p1);txt('PROPONE',0,0,64,{w:900,st:'expanded',col:'#8CC6F7'})});if(p2>0)con(()=>{g.translate(1590,190);g.scale(p2,p2);txt('REFUTA',0,0,64,{w:900,st:'expanded',col:'#FF8A6E'})});
  });
  if(mu>0)con(()=>{g.translate(W*(1-mu),0);sacudir(t,[[E.guarda,20,.4],[E.bonk,30,.5]]);
    // muro 12x6=72
    const cols=12,fil=6,bw=112,bh=78,x0=W/2+30,y0=832,caidos=lerp(6,GUARDAS,io(pr(t,E.muro+.05,E.guarda)));
    for(let i=0;i<GUARDAS;i++){const f=Math.floor(i/cols),c=i%cols,k=cl(caidos-i);if(k<=0)continue;const x=x0-120+c*bw*.72+(f%2?0:18),y=y0-(f+1)*bh-(1-obo(k))*500;con(()=>{g.globalAlpha=cl(k*3);rr(x,y,bw*.72-6,bh-6,8,['#C4482C','#A93A22','#D65A3A'][(i*7)%3]);txt('K'+(i+1),x+bw*.36-3,y+48,24,{w:700,mono:true,col:CREMA,a:.9})})}
    const p=pr(t,E.muro+.1,E.muro+.4);txt(String(Math.round(caidos)),470,440,250,{w:900,st:'expanded',a:p});txt('errores con su guarda',470,510,38,{w:500,mono:true,col:MENTA,a:p});
    // el error que quiere volver
    const vi=t-E.bonk,xg=vi<0?lerp(-120,x0-190,ic(pr(t,E.bonk-.9,E.bonk))):x0-190-420*oc(cl(vi/.7)),yg=vi<0?740-20*Math.abs(Math.sin(t*20)):740-260*Math.sin(Math.PI*cl(vi/.7))+30*0;
    if(t>E.bonk-.9){bola(xg,yg+(vi>.7?14:0),62,{col:ROJO,cejas:vi<0?1.6:-1,ojo:vi<0?1:vi>.2?.5:.1,boca:vi<0?1:-1,rot:vi<0?.25:-TAU*oc(cl(vi/.7)),piernas:vi<0?t*20:0,sx:vi>0&&vi<.1?.6:1,sy:vi>0&&vi<.1?1.3:1,lx:.8,vendas:vi>.6});onda(t,E.bonk,x0-130,730,260,CREMA,.4);esquirlas(t,E.bonk,x0-130,730,14,[CREMA,ORO],{v:700,sz:13,s:5,vida:.6});if(vi>.5)for(let i=0;i<3;i++){const a=t*6+i*TAU/3;txt('✦',xg+Math.cos(a)*80,yg-80+Math.sin(a)*20,34,{col:ORO})}}
    const f=ob(pr(t,E.guarda-.05,E.guarda+.25));if(f>0){const x=x0+cols*bw*.36-120;con(()=>{g.translate(x,y0-fil*bh-90);g.scale(f,f);g.fillStyle=ORO;g.beginPath();g.moveTo(0,-62);g.quadraticCurveTo(38,-40,62,-44);g.quadraticCurveTo(62,30,0,66);g.quadraticCurveTo(-62,30,-62,-44);g.quadraticCurveTo(-38,-40,0,-62);g.fill();g.strokeStyle=INK;g.lineWidth=13;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(-24,0);g.lineTo(-6,20);g.lineTo(28,-20);g.stroke()})}
  });
}
function mar(t,y0,amp,col,k){g.fillStyle=col;g.beginPath();g.moveTo(900,1200);for(let x=900;x<=2000;x+=10)g.lineTo(x,y0+Math.sin(x*.012*k+t*2.6*k)*amp+Math.sin(x*.027+t*3.7)*amp*.4);g.lineTo(2000,1200);g.fill()}
function S9(t){ // que falle acá adentro, no allá afuera
  const af=t>E.afuera-.35,p=io(pr(t,E.afuera-.75,E.afuera-.2)),X=lerp(W+60,900,p),ci=ic(pr(t,E.cierre-.2,E.cierre)),XX=lerp(X,W+80,ci);
  laboratorio(t);haz(560,-60,200,920,860,'#FFE9A6',.25);polvo(t,40,.3);
  con(()=>{sacudir(t,[[E.adentro,10,.3],[E.trueno,30,.7],[E.cierre,34,.5]]);
    const cx=lerp(W/2,480,p*(1-ci)),q=t-E.adentro,ap=q>0?.55*Math.exp(-q*4)*Math.cos(q*16):0;
    // colchón
    const mt=ob(pr(t,E.h0+.1,E.h0+.5));con(()=>{g.translate(cx,820+400*(1-mt));const hh=150*(1-Math.max(0,ap)*.75);sombra(0,20,330,.4);rr(-300,-hh,600,hh+10,60,'#8FE3B8');g.fillStyle='#6FC79B';rr(-300,-hh*.45,600,hh*.45+10,40);g.fill();for(let i=-3;i<4;i++){g.fillStyle='rgba(7,19,14,.25)';g.fillRect(i*80-2,-hh+18,4,hh-20)}});
    // la idea cae
    const t0=E.adentro-.72,eq=t<t0,wob=Math.sin(t*7)*(.10+.12*pr(t,E.h0,t0)),ta=ob(pr(t,E.h0+.05,E.h0+.45)),py_=300-420*(1-ta),ced=pr(t,t0-.05,t0+.3);if(ced<1)con(()=>{g.globalAlpha=1-ic(ced);g.translate(cx-330,py_);g.rotate(wob*.35+1.25*ic(ced));rr(-60,0,500,30,8,'#C98F4A');g.fillStyle='#A8713A';for(let i=0;i<5;i++)g.fillRect(-30+i*96,9,58,4);circ(0,15,13,'#22372E')});
    const y=eq?py_-78+wob*100:q<0?lerp(222,612,Math.pow(pr(t,t0,E.adentro),2)):612+ap*110-(q<1.1?170*Math.sin(Math.PI*cl(q/.55))*(q<.55)+50*Math.sin(Math.PI*cl((q-.55)/.35))*(q>.55&&q<.9):0);
    luz(cx,y,240,ORO,.3);bola(cx+(eq?wob*70:0),y,80,{sudor:eq?pr(t,E.fallar-.3,t0):0,ojo:q<0?1.35:q<.3?.15:1.05,parp:q>1?parpadeo(t,8):1,feliz:q>.95&&t<E.afuera-.4?1:0,boca:eq?-.7:q<0?2.3:q>.9?(af&&ci<.5?2:1.4):.3,lx:af&&ci<1?.95:.1,ly:q<0?.7:-.1,rot:eq?wob*1.6:q<0?Math.sin(t*9)*.6:0,sy:q<0?1.12:1-ap*.45,sx:q<0?.92:1+ap*.35,rubor:1,vendas:q>1?1:0});
    if(q>0)for(let i=0;i<10;i++){const r1=hash(i+60),k=q*1.1;if(k<1)con(()=>{g.globalAlpha=1-k;g.translate(cx+(r1-.5)*700*oc(k),690-260*Math.sin(k*2.4)*hash(i+70));g.rotate(k*5+i);g.fillStyle='#fff';g.beginPath();g.ellipse(0,0,20,6,0,0,TAU);g.fill()})}
    // afuera: tormenta
    if(XX<W+50){con(()=>{g.beginPath();g.rect(XX,-60,W-XX+200,H+120);g.clip();const ra=Math.exp(-Math.max(0,t-E.trueno)*5)*(t>=E.trueno)+.7*Math.exp(-Math.max(0,t-E.trueno-.22)*7)*(t>=E.trueno+.22);fondo(mix('#2B1230','#F7E4FF',cl(ra)),'#0A0410',1450,300,900);
        for(let i=0;i<9;i++)circ(900+i*140+30*Math.sin(t+i),90+40*hash(i),130+50*hash(i+2),mix('#1A0B22','#8D6FA0',cl(ra*.6)));
        if(t>=E.trueno&&t<E.trueno+.42){g.strokeStyle='#FFF7D6';g.lineWidth=13;g.lineJoin='bevel';g.beginPath();let x=1500,yy=130;g.moveTo(x,yy);for(let i=0;i<8;i++){x+=(hash(i+90)-.45)*150;yy+=72;g.lineTo(x,yy)}g.stroke();luz(1500,400,700,'#D9B8FF',.6)}
        mar(t,770,46,'#5A1220',1);mar(t+3,830,54,'#8E1D1D',1.3);
        for(let i=0;i<16;i++){const x=940+i*66,hh=60+130*hash(i+Math.floor(t*3)*.0+3)+30*Math.sin(t*5+i),y=600+i*13+40*ruido(t*1.6+i,2);g.globalAlpha=.85;g.fillStyle=ROJO;g.fillRect(x+16,y-34,5,hh+68);g.fillRect(x,y,37,hh);g.globalAlpha=1}
        mar(t+6,900,60,'#C4311A',1.6);
        g.strokeStyle='rgba(220,210,255,.35)';g.lineWidth=2.5;g.beginPath();for(let i=0;i<130;i++){const x=900+((hash(i)*1200-t*620*(.7+hash(i+2)*.6))%1200+1200)%1200,yy=((hash(i+5)*1200+t*1900*(.7+hash(i+2)*.6))%1200);g.moveTo(x,yy);g.lineTo(x-20,yy+58)}g.stroke()});
      g.fillStyle='#3B5A4C';g.fillRect(XX-34,-60,40,H+120);g.fillStyle='#6C9080';g.fillRect(XX-34,-60,9,H+120);rayasPeligro(XX-34,430,40,200,0)}
    if(ci>=1)onda(t,E.cierre,W-20,500,500,CREMA,.4);
    const a1=pr(t,E.adentro-.1,E.adentro+.12),a2=pr(t,E.afuera-.1,E.afuera+.12)*(1-pr(t,E.cierre-.25,E.cierre-.1));if(a1>0)txt('ACÁ ADENTRO',cx,250,92,{w:900,st:'expanded',a:a1});if(a2>0)txt('ALLÁ AFUERA',1430,250,92,{w:900,st:'expanded',a:a2});
  });
  const n=pr(t,E.negro-.35,E.negro);if(n>0){g.fillStyle='#020504';g.globalAlpha=n;g.fillRect(0,0,W,H);g.globalAlpha=1}
}
function S10(t){ // chan-chan
  const on=t>=E.chan1;g.fillStyle='#020504';g.fillRect(0,0,W,H);if(!on)return;const L=oe(pr(t,E.chan1,E.chan1+.8));fondo(mix('#020504','#1B5641',L),mix('#020504',INK,L),W/2,H*.44,1250);polvo(t,70,.35);
  con(()=>{sacudir(t,[[E.chan1,30,.5],[E.chan2,24,.5]]);
    const sz=300,o={w:850,st:'semi-expanded',ls:-6},s='EdgeLab',w=ancho(s,sz,o),x0=W/2-w/2-48;luz(W/2,440,900,'#2C8A66',.5*L);
    const k=pr(t,E.chan1,E.chan1+.14),e=lerp(1.5,1,oe(k));con(()=>{g.translate(W/2,430);g.scale(e,e);g.translate(-W/2,-430);let x=x0;[...s].forEach((c,i)=>{const b=t-E.chan2,h=b>0?-22*Math.exp(-b*5)*Math.sin(cl(b*3-(6-i)*.13,0,9)*9):0;txt(c,x0+ancho(s.slice(0,i),sz,o),520+h,sz,{...o,al:'left',a:cl(k*4)})})});
    onda(t,E.chan1,W/2,430,1200,CREMA,.8,22);
    const cae=pr(t,E.chan2-.42,E.chan2),r=47,xp=x0+w+r*1.45,yp=520-r+4;if(cae>0){const q=t-E.chan2,yy=q<0?lerp(-120,yp,cae*cae):yp-70*Math.abs(Math.sin(cl(q/.42)*Math.PI))*(q<.42),ap=q>0&&q<.12?Math.sin(q/.12*Math.PI)*.35:0;luz(xp,yy,300,ORO,.45);
      bola(xp,yy+ap*r*.6,r,{sy:1-ap,sx:1+ap*.7,ojo:1.1,parp:parpadeo(t,4),lx:q<.7?-.8:0,ly:q<0?.6:0,boca:q>.5?1.5:.8,feliz:t>E.guino&&t<E.guino+.55?1:0,rubor:1});onda(t,E.chan2,xp,yp,330,ORO,.5,16);esquirlas(t,E.chan2,xp,yp+30,22,[ORO,CREMA],{v:700,sz:12,s:21,forma:'c',vida:.8})}
    const f=oc(pr(t,E.chan2+.45,E.chan2+.95));txt('Que falle acá adentro.',W/2,660+24*(1-f),58,{w:450,col:MENTA,a:f});
    const h=pr(t,E.chan2+1.1,E.chan2+1.6);txt('Animación ilustrativa. No es una recomendación ni promete resultados. Cifras internas de investigación, diciembre de 2026. Voz sintética.',W/2,1010,25,{w:450,a:h*.75});
  });
  const n=pr(t,E.fin-.35,E.fin);if(n>0){g.fillStyle='#020504';g.globalAlpha=n;g.fillRect(0,0,W,H);g.globalAlpha=1}
}
