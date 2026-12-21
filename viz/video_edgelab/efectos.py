"""Efectos de sonido sintetizados desde cero y colocados en los mismos eventos que la imagen."""
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;E=json.load(open("tl.json"))["E"];R=np.random.default_rng(4);TOT=int((E["fin"]+1)*SR);SECO=np.zeros((TOT,2));SALA=np.zeros((TOT,2))
tt=lambda d:np.arange(int(d*SR))/SR
def fil(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],"band",fs=SR,output="sos")
    elif lo: s=butter(o,lo,"high",fs=SR,output="sos")
    else: s=butter(o,hi,"low",fs=SR,output="sos")
    return sosfilt(s,x)
rui=lambda d:R.standard_normal(int(d*SR));env=lambda t,a,k:np.minimum(1,t/a)*np.exp(-t*k)
def nz(x): return x/(np.abs(x).max()+1e-9)
def pon(x,t,g=0,pan=0,sala=.15,hasta=None):
    """g en dB; pan -1..1"""
    i=int(t*SR);x=nz(x)*10**(g/20);
    if i<0: x=x[-i:];i=0
    x=x[:TOT-i];l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4);s=np.stack([x*l,x*r],1)*1.25;SECO[i:i+len(x)]+=s;SALA[i:i+len(x)]+=s*sala
def barrido(d,f0,f1,pico=.6,q=.5):
    """soplido: ruido por banda móvil, pico de volumen en la fracción `pico`"""
    n=int(d*SR);x=rui(d);t=np.arange(n)/n;out=np.zeros(n);B=24
    for b in range(B):
        fc=f0*(f1/f0)**((b+.5)/B);w=np.exp(-((t-(b+.5)/B)*B/2.2)**2);out+=nz(fil(x,fc*(1-q*.5),min(fc*(1+q*.6),SR*.45)))*w
    e=np.where(t<pico,(t/pico)**2.2,((1-t)/(1-pico))**1.6);return out*e
def moneda(f=3900,d=.7):
    t=tt(d);return sum(a*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k) for r,a,k,p in((1,1,9,0),(1.47,.7,12,1),(2.09,.55,16,2),(2.56,.35,22,.5),(3.3,.2,30,1)))*(1+.25*np.sin(2*np.pi*23*t))
def golpe(f0=130,f1=42,d=.5,k=9,r=.35): t=tt(d);f=f1+(f0-f1)*np.exp(-t*28);return np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.002,k)+r*fil(rui(d),None,1800)*np.exp(-t*45)
def metal(f=190,d=2.2,k=2.2): t=tt(d);return sum(a*np.sin(2*np.pi*f*r*t+i)*np.exp(-t*k*(1+.45*i)) for i,(r,a) in enumerate(((1,1),(1.52,.8),(2.31,.75),(2.93,.6),(3.77,.5),(4.61,.42),(5.83,.35),(7.1,.25),(9.3,.18))))+.6*fil(rui(d),2500)*np.exp(-t*38)
def pop(f=420,d=.13): t=tt(d);return np.sin(2*np.pi*np.cumsum(f*(1+1.6*t/d))/SR)*env(t,.003,26)
def boing(f=170,d=.55): t=tt(d);return np.sin(2*np.pi*np.cumsum(f*(1+.55*np.sin(2*np.pi*(15-9*t/d)*t)*np.exp(-t*4)))/SR)*env(t,.004,6)+.3*np.sin(4*np.pi*np.cumsum(f*(1+.4*np.sin(2*np.pi*12*t)))/SR)*env(t,.004,9)
def silbato(f0,f1,d): t=tt(d);u=t/d;f=f0*(f1/f0)**(u**1.25)*(1+.014*np.sin(2*np.pi*6.5*t));p=2*np.pi*np.cumsum(f)/SR;return (np.sin(p)+.18*np.sin(2*p)+.04*fil(rui(d),1000,6000))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
def vidrio(d=1.1): 
    x=fil(rui(d),3000)*np.exp(-tt(d)*16)*.8
    for _ in range(46):
        a=int(R.uniform(0,.55)**1.6*SR);q=moneda(R.uniform(2600,8800),.3)*R.uniform(.08,.5);q=q[:len(x)-a];x[a:a+len(q)]+=q
    return x
def tic(f=2100,d=.03): t=tt(d);return np.sin(2*np.pi*f*t)*np.exp(-t*190)+.4*rui(d)*np.exp(-t*420)
def madera(f=620,d=.16): t=tt(d);return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.41*t)*np.exp(-t*25))*env(t,.001,34)+.3*rui(d)*np.exp(-t*260)
def cierre(d=.12): return fil(rui(d),900,5200)*env(tt(d),.004,34)
def brillo(d=1.1,b=2100): 
    x=np.zeros(int(d*SR))
    for i in range(9): q=moneda(b*2**([0,2,4,7,9,12,14,16,19][i]/12),.5)*.5;a=int(i*.045*SR);q=q[:len(x)-a];x[a:a+len(q)]+=q*(1-i*.07)
    return x
def palmas(d=2.2):
    x=np.zeros(int(d*SR))
    for _ in range(520):
        a=int(R.uniform(0,d-.05)*SR);q=fil(rui(.03),R.uniform(700,1100),R.uniform(1900,3600))*np.exp(-tt(.03)*R.uniform(120,240))*R.uniform(.2,1);q=q[:len(x)-a];x[a:a+len(q)]+=q
    t=tt(d);return x*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.5)
def viento(d,f=500): 
    t=tt(d);x=fil(rui(d),f*.5,f*2.2);return x*(.6+.4*np.sin(2*np.pi*.9*t+1)*np.sin(2*np.pi*.37*t))*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.2)
def trueno(d=2.4): t=tt(d);x=np.cumsum(rui(d));x=nz(fil(x,28,220));return x*(np.exp(-t*1.6)*(1+.6*np.sin(2*np.pi*3.1*t)))+.8*nz(fil(rui(d),600,7000))*np.exp(-t*13)
def lapiz(d): 
    x=fil(rui(d),1800,7000);t=tt(d);return x*np.clip(np.interp(t,np.arange(0,d+.1,.055),R.uniform(0,1,len(np.arange(0,d+.1,.055)))**1.6),0,1)
def grito(f=700,d=.18,s=1.5): t=tt(d);p=2*np.pi*np.cumsum(f*(s**(t/d)))/SR;return (np.sin(p)+.35*np.sin(2*p)+.2*np.sin(3*p))*np.minimum(1,t/.015)*np.minimum(1,(d-t)/.05)
def subida(d,a=140,b=1300): t=tt(d);f=a*(b/a)**(t/d);return (.5*np.sin(2*np.pi*np.cumsum(f)/SR)+nz(barrido(d,300,7000,.97)))*(t/d)**2
# --- 1
pon(barrido(.9,400,3500,.5),.05,-24);[pon(pop(500+j*90),.45+j*.5,-27,-.5+j*.17,.2) for j in range(6)]
pon(brillo(),E["hermosa"]-.1,-17,.4,.5)
x=E["a2"]-.06;pon(golpe(150,36,1.1,4,.7),x,-5,0,.3);pon(nz(fil(rui(.35),300,6000))*np.sin(np.linspace(0,60,int(.35*SR))**1.4)*np.exp(-tt(.35)*6),x-.02,-13,.2,.1)
pon(pop(260,.2)[::-1],x+.3,-17,.4,.1);pon(golpe(170,40,.9,5,.9),E["mentira"]-.02,-5,0,.35);pon(vidrio(),E["mentira"]+.02,-15,.2,.4)
# --- 2
for k in range(5):
    c=E[f"c{k+1}"];pon(moneda(4300,.35)*np.minimum(1,tt(.35)/.1),c-.33,-25,.4);pon(moneda([3500,3100,3700,3900,4100][k],.8),c,-14,.4,.25);pon(pop(420 if k!=0 else 300),c+.05,-21,-.1)
x=E["veinte"];pon(barrido(1.9,200,5000,.75),x-.2,-15,0,.3);T=E["linda"]-1-x
for j in range(120): u=R.uniform(0,1);pon(moneda(R.uniform(2900,6500),.4),x+u*T,-32+10*np.sin(np.pi*u),R.uniform(-1,1),.2)
pon(brillo(1,1600),E["linda"]+.05,-19,.6,.5);pon(golpe(110,50,.4),E["linda"],-14);pon(pop(700),E["linda"]+.3,-20,.6)
# --- 2b
pon(barrido(.6,300,2500,.5),E["b2s"]-.3,-19);pon(palmas(E["mira"]-E["genio"]+.35),E["genio"]-.05,-17,0,.4);pon(cierre(.09)*1.,E["genio"],-13,-.5,.3)
pon(madera(300,.2),E["mira"],-11,0,.3);pon(tic(900,.05),E["mira"]+.42,-20);pon(silbato(1500,230,.95),E["cae"],-15,0,.3);pon(golpe(120,40,.5,8,.8),E["cae"]+.98,-13,0,.6)
# --- 3
x=E["c0"];pon(golpe(75,30,1.6,2.4,.1),x,-10,0,.5);pon(pop(520),x+.55,-20,0,.3);pon(cierre(.2),E["nobusca"]-.3,-22);pon(barrido(.5,200,900,.5),E["nobusca"]-.32,-21,-.3);pon(barrido(.5,200,900,.5),E["busca"]-.35,-21,.3)
pon(barrido(.32,900,180,.92),E["smash"]-.32,-15,-.4);pon(golpe(160,34,.9,5,1),E["smash"],-4,-.35,.3);pon(vidrio(1.3),E["smash"]+.01,-9,-.35,.3)
pon(barrido(.32,900,180,.92),E["clang"]-.32,-13,.4);pon(metal(172,2.6,1.7),E["clang"],-6,.35,.45);pon(golpe(120,36,.7,6,.6),E["clang"],-7,.3,.2);pon(brillo(.9,2600),E["clang"]+.25,-24,.4,.4)
# --- 4
x=E["d0"];pon(barrido(.55,500,3500,.6),x,-18,-.3);pon(lapiz(max(.4,E["antes"]-.2-x-.55)),x+.55,-21,-.3,.05);pon(cierre(.06),x+.7,-20,.5);pon(golpe(170,60,.3,14,1.2),E["antes"]+.01,-6,-.1,.25);pon(madera(240,.15),E["antes"]+.01,-13,-.1)
pon(boing(230,.35),E["espia"]-.5,-24,.1);[pon(tic(1500,.06),E["espia"]+j*.075,-17+-2*j,.4,.2) for j in range(5)];pon(grito(620,.13,1.4),E["espia"]+.05,-24,.2)
x=E["destruir"];pon(barrido(.6,3000,250,.45),x-.35,-14);pon(golpe(90,30,1.5,2.4,.5),x,-6,0,.4)
for j in range(4): t=tt(.22);pon(np.sign(np.sin(2*np.pi*233*t))*np.minimum(1,(.22-t)/.05)*np.minimum(1,t/.01),x+.1+j*.3,-31,(-1)**j*.5,.3)
pon(grito(520,.14,.6),x+.35,-22,0,.2)
# --- 5
for a in ("g1","g2","g3"): pon(barrido(.55,250,4200,.72),E[a]-.4,-14,0,.2);pon(golpe(150,40,.5,8,.5),E[a]+.02,-10)
for j,m in enumerate(E["mord"]):
    pon(madera(410+20*(j%3),.14),m,-13,.05,.15);pon(golpe(200,70,.16,22,1),m,-13,.05,.1)
    for q in range(4): pon(moneda(R.uniform(3000,5200),.5),m+.03+q*.045,-23,R.uniform(-.2,.6),.2)
    if j%2: pon(silbato(900,300,.3),m+.12,-29,.5)
for j,b in enumerate(E["bote"]):
    p=[.5,-.05,-.65][j];pon(golpe(125,33,.6,7,1),b,-4,p,.25);pon(madera(190,.22),b,-10,p,.2);pon(vidrio(.5),b+.01,-25,p);[pon(pop(R.uniform(500,900),.1),b+.02+q*.03,-21,p) for q in range(4)];pon(barrido(.4,350,1100,.5),b+.08,-22,p)
pon(boing(200,.45),E["bote"][1]-.36,-16,-.1,.2)
d=E["e0"]-E["g3"];pon(viento(d,600)*np.linspace(.5,1,int(d*SR)),E["g3"],-16,0,.3);pon(subida(1.5),E["e0"]-1.5,-11,0,.3)
for q in range(9): pon(grito(R.uniform(600,1100),.35,.35),E["g3"]+.27+q*.17,-27,(1 if q%2 else -1)*.7,.5);pon(barrido(.3,600,2500,.4),E["g3"]+.25+q*.17,-24,(1 if q%2 else -1)*.7)
for q in range(7): pon(barrido(.5,300,1500,.55),E["g3"]+.3+q*.45,-20,(-1)**q*.8,.2)
# --- 6
for j,c in enumerate(E["cerr"]): pon(metal(118+j*9,.9,5),c,-13,-.2+.2*j,.55);pon(golpe(140,48,.4,10,.9),c,-10,0,.4)
for j in range(14): pon(tic(1300,.03),E["cerr"][0]-.35+j*.085,-23,-.1+.02*j,.3)
x=E["abre"];t=tt(1.1);cr=np.sin(2*np.pi*np.cumsum(70+25*np.sin(2*np.pi*3*t)+R.standard_normal(len(t))*20)/SR);pon(fil(np.sign(cr),80,900)*np.sin(np.pi*t/1.1)**.7,x,-22,-.3,.6);pon(brillo(1.5,1300),x+.4,-19,0,.7);pon(barrido(1.4,200,6000,.55),x+.1,-19,0,.5)
pon(tic(1500,.05),E["usa"],-12,.5,.3);pon(madera(350,.2),E["usa"]+.09,-13,.5,.3)
x=E["cierra"];pon(barrido(.4,1500,160,.95),x-.4,-12,-.2);pon(golpe(120,27,2,2.6,.9),x,-2,0,.6);pon(metal(96,3.2,1.6),x,-6,0,.6);[pon(metal(230,.5,9),x+.16+j*.07,-19,.3*j-.4,.5) for j in range(3)]
# --- 7
x,y=E["f0"]+.15,E["cuenta"];k=0;t=x
while t<y: u=(t-x)/(y-x);pon(tic(1500+1700*u,.025),t,-27+6*u,.3*(-1)**k,.15);t+=.085-.05*u;k+=1
pon(subida(min(2.2,y-x)),y-min(2.2,y-x),-15,0,.3);pon(golpe(140,32,1.3,3.5,.8),y,-4,0,.4);pon(brillo(1.2,1900),y+.04,-17,0,.5);pon(tic(1200,.04),E["anot"]-.05,-14,0,.2);pon(golpe(220,90,.15,24,1),E["anot"],-15)
x=E["f1b"];pon(barrido(.5,400,2200,.6),x-.15,-18);pon(cierre(.3),x+.25,-18,0,.2);pon(madera(210,.25),x+.38,-11,0,.25)
for j in range(7): pon(pop(420+60*j,.12),x+.5+j*.055,-21,-.6+.2*j,.2)
pon(grito(560,.16,1.45),x+1.05,-24,0,.3)
# --- 8
for j,c in enumerate(E["golpes"]):
    if j%2==0: pon(madera(980,.09),c,-9,-.6,.2);pon(pop(640,.1),c,-19,-.6)
    else: pon(madera(690,.12),c,-7,.6,.2);pon(golpe(180,75,.2,18,1),c,-12,.6);pon(grito(900,.12,.6),c+.03,-25,.6)
    pon(barrido(.45,500,1500,.4),c+.03,-27,0)
pon(barrido(.6,350,3200,.6),E["muro"]-.3,-16,0);T=E["guarda"]-E["muro"]-.05
for j in range(66): 
    u=j/66;v=(u/4)**(1/3) if u<.5 else 1-((1-u)*2)**(1/3)/2;pon(madera(R.uniform(330,560),.08),E["muro"]+.05+v*T+.1,-23,R.uniform(-.1,.7),.1)
pon(golpe(150,45,.6,7,.6),E["guarda"],-9);pon(brillo(1,1700),E["guarda"]+.03,-20,.4,.4)
x=E["bonk"];[pon(tic(700,.04),x-.9+j*.075,-21,-.8+j*.08) for j in range(12)];pon(madera(260,.3),x,-3,0,.35);pon(boing(150,.7),x+.03,-11,-.1,.2);[pon(moneda(2300+500*(j%3),.3),x+.55+j*.14,-28,-.4+.1*j,.4) for j in range(5)]
# --- 8b
x,y=E["j0"]+.35,E["apenas"]-.1;d=y-x;arena=fil(rui(d),1500,8000)*(.55+.45*np.sin(13*tt(d)))**2;pon(arena*np.minimum(1,tt(d)/.2),x,-22,0,.1)
for j in range(110): u=R.uniform(0,1);pon(pop(R.uniform(260,900),.07) if j%3 else madera(R.uniform(300,700),.07),x+u*(d-.2),-31,R.uniform(-.7,.7),.1)
for i in range(10): pon(moneda(3000+170*i,.6),E["apenas"]+i*.045,-20,-.8+.17*i,.3)
pon(golpe(140,40,.8,6,.5),E["apenas"],-7,0,.3);pon(brillo(1.1,1700),E["probables"],-25,0,.5)
for k,p in(("costos",-.4),("vistos",.4)): pon(golpe(210,80,.18,20,1),E[k],-13,p,.15);pon(madera(300,.12),E[k],-17,p)
pon(barrido(.8,300,2600,.6),E["j2"]-.45,-17,0,.3);d=E["h0"]-E["j2"];pon(viento(E["j4"]-E["j2"],700),E["j2"],-29,0,.2)
pon(silbato(1100,380,.6),E["malos"],-23,0,.3);pon(barrido(.6,900,200,.4),E["malos"],-19)
for j,z in enumerate((.05,.25,.4)): pon(barrido(.5,250,1700,.6),E["juntas"]+z-.3,-19,[0,-.6,.6][j]);pon(pop(420+90*j,.16),E["juntas"]+z,-15,[0,-.6,.6][j],.3);pon(boing(230+30*j,.3),E["juntas"]+z+.02,-25,[0,-.6,.6][j])
pon(barrido(.55,3500,900,.15)*1.,E["afloja"]-.05,-18,-.5);pon(silbato(900,480,.45),E["afloja"],-24,-.5,.2);pon(boing(180,.4),E["sostiene"],-18,0,.2);pon(pop(560,.16),E["sostiene"]+.6,-19,-.5,.3)
pon(barrido(.6,250,2400,.6),E["j4"]-.4,-17);P_=(E["doce"]-.05-E["mes0"])/12
for i in range(12): pon(pop(420+45*i,.12),E["mes0"]+i*P_,-16,-.7+.2*(i%8),.15);pon(golpe(170,80,.12,26,.6),E["mes0"]+i*P_,-20,-.7+.2*(i%8))
for i in range(4): pon(madera(230-14*i,.14),E["dieciseis"]-.2+i*.075,-17,.1+.18*i,.15)
pon(brillo(1.1,2000),E["doce"],-19,0,.5);[pon(golpe(170,60,.3,12,1),E[k],-9,p,.25) for k,p in(("pocas",-.4),("buenas",0),("distintas",.4))]
# --- 9
x=E["adentro"];d=.72;[pon(fil(np.sign(np.sin(2*np.pi*np.cumsum(90+30*np.sin(2*np.pi*4*tt(.35)))/SR)),150,1100)*np.sin(np.pi*tt(.35)/.35),E["h0"]+.7+j*.55,-27,-.1,.3) for j in range(3)];pon(madera(280,.25),x-d,-11,0,.3);pon(silbato(1250,330,d),x-d,-20,0,.3);pon(fil(rui(.7),None,700)*env(tt(.7),.012,8),x,-8,0,.2);pon(golpe(80,42,.4,9,.1),x,-13);pon(boing(120,.5),x+.05,-20)
a,b=E["afuera"],E["cierre"];pon(barrido(.6,250,2600,.7),a-.7,-15,.4);d=b-a+.35;llu=fil(rui(d),1200,9000)*np.minimum(1,tt(d)/.2);pon(llu,a-.3,-24,.5,.1);pon(viento(d,420),a-.3,-13,.4,.2);pon(trueno(max(.8,b-E["trueno"]+.05)),E["trueno"],-4,.3,.4)
pon(golpe(130,35,1,5,1),b,-4,.4,.4);pon(metal(140,.8,6),b,-15,.5,.4)
# --- 10
x=E["chan1"];pon(golpe(130,36,1,4.5,.5),x,-8,0,.3);x=E["chan2"];pon(silbato(1700,900,.38),x-.42,-27,.5);pon(golpe(150,38,.9,5,.5),x,-9,0,.3);pon(boing(260,.45),x+.02,-19,.5,.2);pon(pop(520),x+.42,-22,.5);pon(brillo(1.3,2350),E["guino"],-24,.5,.6)
sf.write("aud/fx_seco.wav",SECO,SR,subtype="FLOAT");sf.write("aud/fx_sala.wav",SALA,SR,subtype="FLOAT");print("pico",np.abs(SECO).max())
