/* Sección nueva: lo raro que es encontrar una buena, y lo que valen juntas */
const PROB=10,MESES=16,POS=12;
function S11(t){ // el tamiz: 997 entran, 10 quedan
  fondo('#1D5C46','#04100B',W/2,H*.42,1150);haz(W/2,-60,260,1660,980,'#FFE9A6',.16);polvo(t,50,.3);
  const T0=E.j0+.35,T1=E.apenas-.1,y0=560,sal=io(pr(t,E.j2-.55,E.j2)),mv=pr(t,E.j0,E.j0+.4)*(1-pr(t,T1-.1,T1+.25)),sx=Math.sin(t*13)*46*mv,sl=Math.sin(t*13+1)*.035*mv;
  con(()=>{sacudir(t,[[E.apenas,20,.45]]);
    // las que caen: cada una entra por arriba y atraviesa la malla
    for(let i=0;i<CAMP-PROB;i++){const a=hash(i*1.7),b=hash(i*3.1+2),c=hash(i*5.3+9),t0=T0+a*(T1-T0-.55),u=t-t0;if(u<0||u>2.2)continue;const xx=W/2+(b-.5)*980,ca=.36+.1*c,r=9+9*c;let x,y;
      if(u<ca){x=xx;y=lerp(-60,y0-r-6,(u/ca)*(u/ca))}else{const v=u-ca,q=.16+.5*c;if(v<q){x=xx+sx*1+Math.sin(v*40+i)*5;y=y0-r-6-30*Math.abs(Math.sin(v*17+i))}else{const z=v-q;x=xx+sx*.4;y=y0+30+1500*z*z/1.6+90*z}}
      if(y>H+30)continue;circ(x,y,r,['#7E9488','#93A79B','#6B8176','#A08F6A'][i%4]);if(r>14){circ(x-r*.3,y-r*.1,r*.17,INK);circ(x+r*.3,y-r*.1,r*.17,INK)}}
    // el tamiz
    con(()=>{g.translate(W/2+sx,y0);g.rotate(sl);const w=600;g.strokeStyle='#C9B98F';g.lineWidth=5;for(let i=0;i<=20;i++){const x=-w+30+i*(2*w-60)/20;g.beginPath();g.moveTo(x-10,12);g.lineTo(x+10,30);g.stroke();g.beginPath();g.moveTo(x+10,12);g.lineTo(x-10,30);g.stroke()}rr(-w,8,2*w,9,4,'#EBDDB6');rr(-w,27,2*w,7,3,'#A8925F');rr(-w-34,-70,44,120,14,'#B9793C');rr(w-10,-70,44,120,14,'#B9793C');rr(-w-150,-22,126,28,14,'#8A5527');rr(w+24,-22,126,28,14,'#8A5527');
      // las diez que quedan
      for(let i=0;i<PROB;i++){const ti=T0+.15+hash(i+70)*(T1-T0-.8),u=t-ti;if(u<0)continue;const x=(i-(PROB-1)/2)*112,r=46,ap=E.apenas+i*.045,li=pr(t,ap,ap+.18),q=t-ap,y=(u<.4?lerp(-700,0,(u/.4)**2):-Math.abs(Math.sin((u-.4)*9+i))*60*mv*(1-li))-(q>0&&q<.5?120*Math.sin(Math.PI*q/.5):0)-r+4;
        if(li>0)luz(x,y,150,ORO,.35*li);bola(x,y,r,{col:li>.5?ORO:'#8C9B8C',ojo:li>.5?1.15:.8,parp:parpadeo(t,i),boca:li>.5?1.3:.2,rubor:li>.5,feliz:t>E.probables&&t<E.probables+1.1&&i%3!=1?1:0,lx:li>.5?0:Math.sin(t*3+i)*.6});esquirlas(t,ap,x,y,5,[ORO,CREMA],{v:420,sz:10,s:i+31,forma:'c',vida:.5})}});
    // contador
    const n=Math.round(CAMP*Math.min(1,pr(t,T0,T1-.15))),ap=t>=E.apenas,b=1+.28*Math.exp(-Math.max(0,t-E.apenas)*7)*ap;
    con(()=>{g.globalAlpha=pr(t,E.j0+.1,E.j0+.35);g.translate(W/2,ap?300:270);g.scale(b,b);
      if(!ap){rr(-330,-170,660,250,34,'rgba(3,10,7,.72)');txt(String(n),0,0,185,{w:900,st:'expanded'});txt('campañas de investigación',0,56,34,{w:500,mono:true,col:MENTA})}
      else{txt(String(PROB),0,20,300,{w:900,st:'expanded',col:ORO});const a=pr(t,E.probables-.1,E.probables+.15);txt('de 997 campañas: ventaja probable',0,96,40,{w:600,mono:true,col:MENTA,a})}});
    // dos sellos que aparecen con la voz
    [['con costos incluidos',E.costos,-1],['en datos nunca vistos',E.vistos,1]].forEach(([s,k,l])=>{const p=ob(pr(t,k-.06,k+.18));if(p>0)con(()=>{g.translate(W/2+l*330,760);g.rotate(l*.03);g.scale(p,p);rr(-300,-46,600,92,20,CREMA);g.strokeStyle=INK;g.lineWidth=9;g.lineCap='round';g.lineJoin='round';circ(-248,0,27,'#2B8A63');g.strokeStyle=CREMA;g.beginPath();g.moveTo(-260,0);g.lineTo(-251,11);g.lineTo(-235,-11);g.stroke();txt(s,32,14,42,{w:800,col:INK})})})});
  if(sal>0)con(()=>{g.globalAlpha=sal;g.fillStyle='#8ED0D8';g.fillRect(0,0,W,H)})}
/* globo con cara: cada uno es una familia distinta */
const GL=[['#FF7A3D','BOLSAS','DE EE. UU.'],['#46B98A','ÍNDICES','DEL MUNDO'],[ORO,'CRIPTO','']];
function globo(x,y,r,k,o,af=0){const[c,a,b]=GL[k];con(()=>{g.translate(x,y);g.scale(1-.10*af,1-.30*af);g.rotate(af*.22*Math.sin(E.afloja+k));
  g.fillStyle=mix(c.startsWith('#')?c:ORO,INK,.3);g.beginPath();g.moveTo(-r*.34,r*.9);g.lineTo(r*.34,r*.9);g.lineTo(r*.16,r*1.3);g.lineTo(-r*.16,r*1.3);g.fill();
  bola(0,0,r,{col:c,rubor:1,...o});g.restore();g.save();g.translate(x,y)});}
function cesta(x,y,s,rot,dentro){con(()=>{g.translate(x,y);g.rotate(rot);g.scale(s,s);dentro&&dentro();
  g.beginPath();g.moveTo(-170,0);g.lineTo(170,0);g.lineTo(132,150);g.quadraticCurveTo(0,172,-132,150);g.closePath();g.fillStyle='#B9793C';g.fill();g.save();g.clip();for(let f=0;f<6;f++)for(let i=-7;i<8;i++){g.fillStyle=(i+f)%2?'#D99A55':'#A2662E';rr(i*27-12+(f%2)*4,f*27-2,24,21,7);g.fill()}g.restore();
  rr(-188,-20,376,34,17,'#8A5527');g.fillStyle='rgba(255,235,190,.28)';rr(-178,-15,356,8,4);g.fill()})}
function cielo(t,v=1){const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'#2A7F92');q.addColorStop(.55,'#8ED0D8');q.addColorStop(1,'#FBE6B4');g.fillStyle=q;g.fillRect(-100,-100,W+200,H+200);circ(1560,210,92,'#FFF1BE');luz(1560,210,420,'#FFE9A6',.35);
  for(let i=0;i<7;i++){const z=.5+hash(i+3)*.8,x=((hash(i)*2400-t*60*z*v)%2400+2400)%2400-240,y=90+hash(i+8)*420;con(()=>{g.globalAlpha=.75;for(const[a,b,r]of[[0,0,52],[56,10,42],[-58,12,40],[20,-26,44]])circ(x+a*z,y+b*z,r*z,'#FFFFFF')})}
  for(const[k,c,y,am]of[[.35,'#4E9C84',800,120],[.7,'#2C7359',890,100],[1.25,'#174A38',990,80]]){g.fillStyle=c;g.beginPath();g.moveTo(-60,1200);for(let x=-60;x<=W+60;x+=12){const m=(x+t*150*k*v)*.0042;g.lineTo(x,y-am*(ruido(m*1.3,k*10)+.45*ruido(m*3.7,k*20)))}g.lineTo(W+60,1200);g.fill()}}
function S12(t){ // sola se sacude; juntas, no
  cielo(t);const J=E.juntas,jn=io(pr(t,J-.25,J+.55)),en=ob(pr(t,E.j2-.1,E.j2+.45)),sola=1-jn,
    ba=sola*(Math.sin((t-E.j2)*3.1)*95+ruido(t*1.7,4)*80)*pr(t,E.j2+.3,E.j2+1)+pr(t,E.malos-.1,E.malos+.25)*(1-pr(t,J-.35,J))*190,
    af=k=>k==0?io(pr(t,E.afloja-.12,E.afloja+.25))*(1-io(pr(t,E.sostiene+.35,E.sostiene+.8))):k==2?.75*io(pr(t,E.sostiene+.95,E.sostiene+1.2))*(1-io(pr(t,E.sostiene+1.6,E.sostiene+2))):0,
    cx=lerp(W/2,W/2,jn),cy=lerp(690,700,jn)+ba*.8+jn*(Math.sin(t*1.9)*9+28*af(0)+18*af(2))+(1-en)*620;
  con(()=>{sacudir(t,[[E.malos,16,.35]]);
    // estela: la de sola salta, la de la canasta no
    g.lineCap='round';for(const[al,w]of[[.35,26],[.95,9]]){g.globalAlpha=al;g.strokeStyle=CREMA;g.lineWidth=w;g.beginPath();for(let i=0;i<=60;i++){const tt=t-i*.028,j2=io(pr(tt,J-.25,J+.55)),s2=1-j2,b2=s2*(Math.sin((tt-E.j2)*3.1)*95+ruido(tt*1.7,4)*80)*pr(tt,E.j2+.3,E.j2+1)+pr(tt,E.malos-.1,E.malos+.25)*(1-pr(tt,J-.35,J))*190,yy=lerp(690,700,j2)+b2*.8+j2*Math.sin(tt*1.9)*9+(1-ob(pr(tt,E.j2-.1,E.j2+.45)))*620+70,xx=cx-150-i*17;i?g.lineTo(xx,yy):g.moveTo(xx,yy)}g.stroke()}g.globalAlpha=1;
    const G=[[0,-430,150],[-350,-360,138],[350,-360,138]].map(([x,y,r],i)=>{const k=[1,0,2][i],sube=i==0?1:ob(pr(t,J-.12+i*.10,J+.35+i*.10)),f=af(k),yy=cy+y+Math.sin(t*2.3+i*2.1)*14*jn+190*f+(1-sube)*900;return{k,sube,x:cx+x*(i?1:1)+(i==0?sola*ruido(t*2,8)*46:0),y:yy,r,f}});
    g.strokeStyle='#5B3A18';g.lineWidth=5;for(const q of G)if(q.sube>.03)for(const l of[-1,1]){const fl=q.f*70;g.beginPath();g.moveTo(q.x+l*q.r*.14,q.y+q.r*(1.28-.35*q.f));g.quadraticCurveTo((q.x+cx+l*150)/2+l*fl,(q.y+q.r+cy)/2+fl,cx+l*150,cy-6);g.stroke()}
    for(const q of G){const ma=q.f>.4,solo=q.k==1&&jn<.5&&t>E.malos;globo(q.x,q.y,q.r,q.k,{ojo:ma||solo?.55:1.05,parp:parpadeo(t,q.k),boca:ma||solo?-.8:t>E.sostiene&&!ma?1.6:.9,sudor:(af(0)>.4||af(2)>.4)&&!ma&&q.k==1?.5:0,cejas:ma?0:(af(0)>.4&&q.k!=0?.7:0),lx:q.f?0:af(0)>.4?-.6:.15,ly:.2},q.f);
      const p=ob(pr(t,q.k==1?J+.05:J+.35+(q.k==2?.1:0),q.k==1?J+.3:J+.62));if(p>0)con(()=>{g.translate(q.x,Math.max(62,q.y-q.r*(1-.3*q.f)-52));g.scale(p,p);const[a,b]=GL[q.k].slice(1),s=(a+' '+b).trim(),w=ancho(s,34,{w:800})+48;rr(-w/2,-32,w,54,27,INK);txt(s,0,8,34,{w:800})})}
    cesta(cx,cy,1,jn*Math.sin(t*1.5)*.02-af(0)*.10+af(2)*.06+sola*ruido(t*2.2,5)*.16,()=>bola(0,-62,78,{col:ORO,ojo:t>E.malos&&t<J?1.4:1.05,boca:t>E.malos&&t<J?2.1:1.4,parp:parpadeo(t,2),feliz:t>E.sostiene+.5?1:0,rubor:1,lx:jn<.5?0:.4,sudor:t>E.malos&&t<J?.6:0}));
    if(t>E.malos&&t<J){for(let i=0;i<5;i++)txt('↓',cx+220+i*44,cy-40+((t*500+i*83)%240),64,{w:900,col:ROJO,a:.8*(1-pr(t,J-.2,J))})}
    const s1=pr(t,E.j2+.35,E.j2+.6)*(1-pr(t,J-.3,J-.1)),s2=ob(pr(t,J,J+.3))*(1-pr(t,E.j4-.4,E.j4-.15));if(s1>0)txt('SOLA',1610,640,130,{w:900,st:'expanded',a:s1,col:INK});if(s2>0)con(()=>{g.translate(1610,725);g.scale(s2,s2);txt('JUNTAS',0,0,112,{w:900,st:'expanded',col:INK})})});
  const s=io(pr(t,E.j4-.45,E.j4));if(s>0){g.fillStyle='#123E2F';g.fillRect(0,H*(1-s),W,H*s+2)}}
function S13(t){ // la caja de 16 meses
  fondo('#23705A','#07180F',W/2,H*.45,1150);polvo(t,40,.3);const R=8,cw=182,x0=W/2-(R-1)*cw/2,y0=560,dy=186,en=ob(pr(t,E.j4,E.j4+.4));
  con(()=>{sacudir(t,[[E.doce,22,.45]]);
    con(()=>{g.translate(0,(1-en)*700);rr(x0-128,y0-118,(R-1)*cw+256,dy+236,56,'#D8C59A');rr(x0-128,y0-118,(R-1)*cw+256,30,15,'#EFE0BA');for(let i=0;i<MESES;i++){const x=x0+(i%R)*cw,y=y0+(i/R|0)*dy;circ(x,y+10,76,'#A8925F');circ(x,y+16,68,'#7E6A3F')}});
    const ini=E.mes0,paso=(E.doce-.05-ini)/POS;for(let i=0;i<MESES;i++){const ok=i<POS,ti=ok?ini+i*paso:E.dieciseis-.2+(i-POS)*.075,u=t-ti;if(u<-.3)continue;const x=x0+(i%R)*cw,y=y0+(i/R|0)*dy-6,q=cl((u+.3)/.3),ap=u>0?.3*Math.exp(-u*8)*Math.cos(u*28):0,yy=lerp(-160,y,q*q);
      if(ok&&u>0)luz(x,y,120,ORO,.22);bola(x,yy+ap*16,62,{col:ok?ORO:'#8C9B9B',sy:1-ap*.7,sx:1+ap*.5,ojo:ok?1.1:.6,parp:parpadeo(t,i),boca:ok?1.3:-.7,rubor:ok,vendas:ok?0:1,feliz:ok&&t>E.doce&&t<E.doce+1&&i%2==0?1:0,lx:ok?.2*Math.sin(t*2+i):-.3});if(ok)onda(t,ti,x,y,110,CREMA,.3,9)}
    const c=t<ini?0:Math.min(POS,Math.floor((t-ini)/paso+1.001)),b=1+.22*Math.exp(-Math.max(0,t-E.doce)*7)*(t>=E.doce),a=pr(t,ini-.1,ini+.1);
    const pc=pr(t,E.pocas-.25,E.pocas-.05);con(()=>{g.globalAlpha=a*(1-pc);g.translate(W/2,300);g.scale(b,b);const d=pr(t,E.dieciseis-.1,E.dieciseis+.15);txt(d>0?`${c} de ${MESES}`:String(c),0,0,210,{w:900,st:'expanded',col:t>=E.doce?ORO:CREMA});txt('meses en positivo',0,66,42,{w:500,mono:true,col:MENTA})});
    {const F={w:900,st:'expanded'},z=84,P=[['POCAS',E.pocas],['BUENAS',E.buenas],['DISTINTAS',E.distintas]],w=P.map(p=>ancho(p[0],z,F)+70),ga=34;let x=W/2-(w.reduce((a,c)=>a+c)+2*ga)/2;P.forEach(([s,k],i)=>{const p=ob(pr(t,k-.07,k+.18)),c=x+w[i]/2;x+=w[i]+ga;if(p>0)con(()=>{g.translate(c,300);g.scale(p,p);g.rotate((i-1)*.025);rr(-w[i]/2,-86,w[i],128,26,[CREMA,ORO,'#FF8A4A'][i]);txt(s,0,10,z,{...F,col:INK})})})}
    txt('Canasta de tres, datos sellados, costos incluidos. Muestra corta: 16 meses. No garantiza resultados futuros.',W/2,908,28,{w:500,a:.9*pr(t,E.j4+.4,E.j4+.7)})});
  const s=ic(pr(t,E.h0-.25,E.h0));if(s>0){g.fillStyle='#0D2B20';g.globalAlpha=s;g.fillRect(0,0,W,H);g.globalAlpha=1}}
