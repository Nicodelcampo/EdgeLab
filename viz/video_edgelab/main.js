let C,GR,BL,bg;
async function init(){const f=[new FontFace('Archivo','url(fonts/archivo.woff2)',{weight:'100 900',stretch:'62% 125%'}),new FontFace('Martian','url(fonts/martian.woff2)',{weight:'100 800',stretch:'75% 112%'})];for(const x of f){await x.load();document.fonts.add(x)}
  C=document.getElementById('c');g=C.getContext('2d',{alpha:false});azar();
  GR=new OffscreenCanvas(640,640);{const q=GR.getContext('2d'),im=q.createImageData(640,640),r=rng(5);for(let i=0;i<im.data.length;i+=4){const v=r()*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=20}q.putImageData(im,0,0)}
  BL=new OffscreenCanvas(480,270);bg=BL.getContext('2d')}
const ORD=[['a0',S1],['b0',S2],['b2s',S2b],['c0',S3],['d0',S4],['g1',S5a],['g2',S5b],['g3',S5c],['e0',S6],['f0',S7],['g0',S8],['j0',S11],['j2',S12],['j4',S13],['h0',S9],['negro',S10]];
function subt(t){for(const l of LIN){if(t<l.ini-.05||t>l.fin+.28)continue;
    for(const b of l.bloques){if(t<b.ini-.05||t>b.sale)continue;const sz=46,o={w:650},ps=b.pal,gap=ancho(' ',sz,o)+2,ws=ps.map(p=>ancho(p.t,sz,o)),tot=ws.reduce((a,c)=>a+c,0)+gap*(ps.length-1);let x=W/2-tot/2;const y=1000,a=pr(t,b.ini-.05,b.ini+.07);
      con(()=>{g.globalAlpha=a*.80;rr(x-34,y-56,tot+68,82,22,'#050D09')});ps.forEach((p,i)=>{const on=t>=p.i-.04,ac=on&&t<(ps[i+1]?ps[i+1].i:p.f+.2)-.04;txt(p.t,x,y,sz,{...o,al:'left',col:ac?ORO:CREMA,a:a*(on?1:.5)});x+=ws[i]+gap})}}}
function render(t){let s=ORD[0];for(const o of ORD)if(t>=E[o[0]])s=o;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.save();s[1](t);g.restore();
  const claro=t<E.a2-.06;if(!claro){bg.filter='blur(7px) brightness(.8)';bg.drawImage(C,0,0,480,270);g.save();g.globalCompositeOperation='screen';g.globalAlpha=.30;g.imageSmoothingQuality='high';g.drawImage(BL,0,0,W,H);g.restore()}
  const q=g.createRadialGradient(W/2,H/2,H*.55,W/2,H/2,H*1.12);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,claro?'rgba(90,40,0,.22)':'rgba(0,0,0,.5)');g.fillStyle=q;g.fillRect(0,0,W,H);
  const fr=Math.round(t*30),ox=(hash(fr)*640)|0,oy=(hash(fr+.5)*640)|0;g.save();g.globalCompositeOperation='overlay';for(let x=-ox;x<W;x+=640)for(let y=-oy;y<H;y+=640)g.drawImage(GR,x,y);g.restore();
  if(t<E.chan1)subt(t)}
