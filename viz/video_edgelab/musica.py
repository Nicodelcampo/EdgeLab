"""Música original (tango electrónico, Re menor, 100 BPM) escrita por eventos y tocada con FluidR3 GM."""
import json,mido,subprocess,random,math,os
from concurrent.futures import ThreadPoolExecutor
E=json.load(open("tl.json"))["E"];random.seed(3);os.makedirs("aud",exist_ok=True)
N=[]                                     # (stem,prog,nota,t,dur,vel,pan)
GM=dict(piano=0,cel=8,glock=9,caja=10,vib=11,marimba=12,band=23,cbajo=32,trem=44,pizz=45,arpa=46,tim=47,cuer=48,lento=49,coro=52,golpe=55,tpt=56,tuba=58,cor=60,brass=61,fag=70,clar=71,flauta=73,sub=38,bat=-1)
PAN=dict(piano=50,cel=80,glock=90,band=78,cbajo=64,pizz=40,arpa=30,cuer=54,lento=64,trem=60,tpt=80,clar=45,fag=85,marimba=70,vib=50,coro=64,flauta=40,cor=50)
def n(i,p,t,d=.3,v=80,st="mus"):
    if isinstance(p,(list,tuple)): [n(i,x,t,d,v,st) for x in p];return
    N.append((st,i,p,max(0,t+random.uniform(-.004,.004)),d,int(max(1,min(127,v+random.uniform(-4,4))))))
def bat(k,t,v=90): N.append(("rit","bat",dict(bombo=36,caja=38,aro=37,hh=42,ha=46,crash=49,shaker=70,palma=39,tom=45,tomb=41,claves=75,wb=76,ride=51,redo=38)[k],t,.2,int(v)))
Q=.6;C=Q/2;S=Q/4
AC=dict(Dm=(38,[62,65,69]),Bb=(34,[62,65,70]),Gm=(43,[62,67,70]),A7=(33,[61,64,67]),F=(41,[60,65,69]),C=(36,[60,64,67]),D=(38,[62,66,69]))
def tr(ac,k): b,c=AC[ac];return b+k,[x+k for x in c]
def compases(t0,t1,paso=2.4):
    t=t0
    while t<t1-.3: yield t,min(paso,t1-t);t+=paso
def groove(t0,t1,ch,k=0,v=78,cu=True,ba=True,dr=1,te=False,hats=True):
    for j,(t,L) in enumerate(compases(t0,t1)):
        for m in range(2):
            b,c=tr(ch[(2*j+m)%len(ch)],k);u=t+1.2*m
            for e,ac in ((0,1),(3,.86),(6,.92)):
                x=u+e*S*1.0
                if x>=t1-.05: continue
                if ba: n("cbajo",b if e<6 else b+7 if b<40 else b-5,x,.22,v+14);n("piano",[b,b+12],x,.18,v*ac)
                if cu: n("cuer",c,x,.16,v*ac+6);n("cuer",[y-12 for y in c[:2]],x,.16,v*ac)
                if dr>=1: bat("bombo",x,92*ac)
            if dr>=1 and u+Q<t1-.05: bat("caja" if dr>1 else "aro",u+Q,86)
            if hats and dr: 
                for q in range(8):
                    if u+q*S<t1-.05: bat("hh",u+q*S,(62 if q%2==0 else 38)+dr*6)
            if te:
                for q in range(8):
                    if u+q*S<t1-.05: n("pizz",[c[0],c[1],c[2],c[1]][q%4]+12,u+q*S,.12,v-18)
def mel(notas,t,i="band",v=92,k=0,esc=1):
    for p,d in notas:
        if p: n(i,p+k,t,d*Q*esc*.92,v)
        t+=d*Q*esc
    return t
# --- 1. la curva hermosa: Fa mayor, brillante
for j,(c,b) in enumerate((([65,69,72,77],41),([64,67,72,76],36),([65,69,74,77],38),([65,70,74,79],34))):
    t=j*1.2
    if t>=E["a2"]: break
    for q in range(8): n("arpa",c[q%4]+(12 if q>3 else 0),t+q*S,.5,64+q*2);n("cel",c[(q+2)%4]+12,t+q*S,.2,46+j*6)
    n("lento",c,t,1.3,58+j*9);n("cbajo",b,t,.9,78);n("pizz",[c[0],c[2]],t+Q,.2,64);bat("shaker",t+C,38);bat("shaker",t+Q+C,42)
mel([(77,1),(79,.5),(81,.5),(84,1.5),(82,.5),(81,1),(84,1),(89,2)],0,"flauta",70)
# --- 2. monedas: sigiloso
for k in range(5):
    t=E[f"c{k+1}"];n("pizz",[50,57][k%2],t,.2,84);n("cbajo",[38,45,38,43,45][k],t,.3,88)
n("trem",[50,57],E["b0"],E["veinte"]-E["b0"]+.1,46)
t=E["veinte"];T=E["linda"]-t;k=0
while k*.1<T-.15:
    x=t+k*.1;n("pizz",50+[0,3,7,10,12,15,19,22][k%8]+12*int(k*.1/T*2.2),x,.1,56+44*k*.1/T);k+=1
n("trem",[62,65,69,74],t+.2,T-.25,70);n("trem",[50,57],t+T/2,T/2-.05,88)
for q in range(int(T/.075)): bat("redo",t+q*.075,18+70*q*.075/T)
n("brass",[53,57,60,65],E["linda"],.7,96);n("tpt",[72,77,81],E["linda"],.75,92);n("cuer",[65,69,72,77],E["linda"],.8,90);n("tim",41,E["linda"],.6,110);bat("crash",E["linda"],84);n("glock",[89,93,96],E["linda"],.6,80)
# --- 2b. el azar, eminencia: marchita pomposa
t=E["b2s"]
for j in range(40):
    x=t+j*C
    if x>=E["genio"]-.25: break
    ch=[(41,[60,65,69]),(36,[60,64,70])][(j//8)%2]
    if j%2==0: n("tuba",ch[0]-(5 if j%4==2 else 0),x,.2,92)
    else: n("clar",ch[1],x,.14,60);bat("aro",x,48)
mm=[(72,1),(72,.5),(74,.5),(76,.5),(77,1),(72,.5),(70,.5),(69,.5),(67,1),(72,1),(74,.5),(76,.5),(77,1),(81,.5),(79,.5)];x=t
for p,d in mm:
    if x>=E["genio"]-.3: break
    n("clar",p,x,d*Q*.7,84);n("fag",p-24,x,d*Q*.7,72);x+=d*Q
x=E["genio"];n("tpt",[65,69,72,77],x,.9,108);n("brass",[53,60,65,69],x,.95,104);n("tim",[41,29],x,.6,118);bat("crash",x,100)
n("fag",[46],E["mira"]+.05,.42,88);n("pizz",[58],E["mira"]+.36,.1,70)
# --- 3. EdgeLab
t=E["c0"];n("sub",26,t,E["nobusca"]-t,70);n("lento",[50,57,62],t,E["nobusca"]-t,52)
groove(t+.0,E["nobusca"]-.1,["Dm","Bb"],v=62,cu=False,dr=1,hats=False);mel([(69,.75),(70,.25),(69,.5),(65,.5),(62,1.5)],E["contrario"]-.6,v=84)
def acento(x,c="Dm",v=112,k=0):
    b,a=tr(c,k);n("cbajo",[b,b-12] if b>36 else b,x,.5,v);n("piano",[b-12,b,b+12],x,.6,v);n("cuer",a+[a[0]+12],x,.35,v);n("brass",[y-12 for y in a],x,.4,v-6);n("tim",38+k,x,.6,v);bat("crash",x,v-14);bat("bombo",x,120)
x=E["nobusca"]
while x<E["smash"]-.15: n("cel",[77,81,84,81][int(round((x-E["nobusca"])/S))%4],x,.12,62);x+=S
acento(E["smash"],"A7",100)
x=E["smash"]+.45
while x<E["clang"]-.15: n("trem",[45,52,57],x,.16,80);bat("tomb",x,70);x+=S
acento(E["clang"],"Dm",122)
# --- 4. explicación
t=E["d0"];groove(t,E["destruir"]-.35,["Dm","Dm","Gm","Dm","Bb","Gm","A7","A7"],v=60,cu=False,dr=1,te=True,hats=True)
mel([(None,1),(62,.5),(65,.5),(69,1.5),(67,.5),(65,.5),(67,.5),(65,.5),(64,.5),(62,2),(None,.5),(70,.5),(69,.5),(67,.5),(64,1),(61,1.5)],t,"band",74)
x=E["destruir"]-.3;D=E["g1"]-x;n("trem",[38,44,50,56],x,D-.05,104);n("brass",[38,44],x+.3,D-.35,92)
for q in range(int(D/.075)): n("tim",38,x+q*.075,.1,40+76*q*.075/D);bat("tomb",x+q*.075,30+70*q*.075/D)
# --- 5. las tres pruebas: cada una sube un tono
for a,b,k,m in ((E["g1"],E["g2"],0,[(74,.75),(73,.75),(74,.5),(77,.75),(76,.75),(74,.5),(69,2)]),(E["g2"],E["g3"],2,[(74,.75),(77,.75),(81,.5),(79,.75),(77,.75),(76,.5),(74,2)])):
    acento(a,"Dm",112,k);groove(a,b,["Dm","Gm","A7","A7"],k=k,v=88,dr=2,te=True)
    x=a
    for p,d in m:
        if x<b-.1: n("band",[p+k,p+k-12],x,d*Q*.8,104);n("cuer",p+k+12,x,d*Q*.8,72)
        x+=d*Q
a,b=E["g3"],E["e0"];acento(a,"Dm",118,4);groove(a,b-.6,["Dm","Bb","Gm","A7"],k=4,v=92,dr=2,te=True)
n("coro",[66,69,73],a,b-a-.05,92);x=a
for p,d in [(78,1.5),(81,.5),(83,1.5),(85,.5),(86,1.5),(90,1.5)]:
    if x<b-.1: n("cuer",[p,p-12],x,min(d*Q,b-x-.05),100);n("band",p,x,min(d*Q,b-x-.05),96)
    x+=d*Q
for q in range(16): bat("redo",b-1.2+q*.075,30+90*q/16)
# --- 6. la bóveda
t=E["e0"];n("sub",26,t+.2,E["abre"]-t,84);n("lento",[38,45,50],t+.2,E["abre"]-t,60);n("coro",[50,57],t+1,E["abre"]-t-1,58)
x=t+.6
while x<E["cerr"][2]: bat("tomb",x,60);bat("tomb",x+.22,40);x+=1.2
for j,x in enumerate(E["cerr"]): n("piano",[26,38],x,.6,86+j*8);n("cuer",[[62,65],[64,67],[65,69]][j],x,.5,64+j*8)
x=E["abre"]
for j,p in enumerate([50,54,57,62,66,69,74,78,81,86,90,93]): n("arpa",p,x+j*.06,1.6,72+j*2)
n("lento",[50,57,62,66,69,74],x+.1,E["usa"]-x,88);n("coro",[62,66,69,74],x+.1,E["usa"]-x,96);n("cor",[50,57,62,66],x+.3,E["usa"]-x-.3,72);n("cbajo",38,x+.1,1.6,90)
x=E["usa"];n("trem",[50,53,56,62],x,E["cierra"]-x-.12,84);n("coro",[50,56],x,E["cierra"]-x-.12,70);n("sub",26,x,E["cierra"]-x-.1,80)
# --- 7. el archivo
t=E["f0"];T=E["cuenta"]-t;x=t;q=0
while x<E["cuenta"]-.05:
    f=(x-t)/T;b,c=AC[["Dm","Bb","Gm","A7"][int(f*3.99)]];ar=[c[0],c[1],c[2],c[0]+12]
    n("piano",ar[q%4]+12*int(f*1.9),x,.14,58+44*f);n("caja",ar[(q+1)%4]+24,x,.1,40+26*f)
    if q%8==0: n("cbajo",b,x,1,70+36*f);n("cuer",c,x,1.15,46+58*f)
    if f>.45: bat("hh",x,30+50*f)
    x+=S;q+=1
n("trem",[62,69,74],t+T*.4,T*.6-.05,80);x=E["cuenta"];acento(x,"Dm",120);n("lento",[62,65,69,74,77],x,E["f1b"]-x,96);n("coro",[62,65,69],x,E["f1b"]-x,84);mel([(81,1),(79,.5),(77,.5),(74,2)],x,v=106)
x=E["f1b"]+.3
for j,p in enumerate([62,None,65,62,69,None,68,None,69,None,None,62,61,62,None,None]):
    if x+j*C*1<E["g0"]-.2 and p: n("pizz",[p,p-12],x+j*C,.15,78);j%4==0 and n("fag",p-24,x+j*C,.2,70)
# --- 8. ping-pong
t=E["g0"];groove(t,E["muro"]-.1,["Dm","Gm","A7","Dm"],v=60,cu=False,dr=1)
for j,x in enumerate(E["golpes"]):
    if j%2==0: [n("clar",p,x+i*S*.95,.12,86) for i,p in enumerate([74,77,81])]
    else: [n("fag",p,x+i*S*.95,.12,100) for i,p in enumerate([45,41,38])];n("brass",[50,53],x,.12,84)
x=E["muro"];T=E["guarda"]-x;q=0;esc=[50,53,55,57,60,62,65,67,69,72,74,77,79,81,84,86]
groove(x,E["guarda"]-.1,["Bb","Gm","A7","A7"],v=78,cu=True,dr=2)
while q*S<T-.05: n("marimba",[esc[min(15,int(q*S/T*16))]]*1,x+q*S,.14,76+30*q*S/T);q+=1
x=E["guarda"];acento(x,"Dm",112);mel([(74,.5),(77,.5),(81,1)],x+.1,"tpt",84);groove(x+.6,E["bonk"]-.9,["Dm","A7"],v=64,cu=False,dr=1)
q=0
while E["bonk"]-.9+q*.1<E["bonk"]-.05: n("pizz",50+q*2,E["bonk"]-.9+q*.1,.08,70+5*q);q+=1
n("tuba",[29],E["bonk"]+.02,.4,112);n("fag",[41,44],E["bonk"]+.02,.4,90)
# --- 8b. el tamiz, la canasta y la caja de meses
t=E["j0"];T=E["apenas"]-t;q=0
n("trem",[50,57],t,T-.1,48)
while q*S<T-.1:
    x=t+q*S;f=q*S/T;bat("shaker",x,34+34*f);
    if q%2==0: n("marimba",[62,65,69,74,72,69,65,64][(q//2)%8]+(12 if f>.6 else 0),x,.14,56+30*f)
    if q%4==0: n("pizz",[38,45,41,45,43,50,45,37][(q//4)%8]+12,x,.2,66+20*f)
    if q%8==0: bat("bombo",x,58+30*f)
    q+=1
x=E["apenas"];acento(x,"D",108);n("glock",[86,90,93],x+.02,.8,84);n("lento",[50,57,62,66,69],x+.1,E["j2"]-x-.2,74);n("coro",[62,66,69],x+.3,E["j2"]-x-.4,56)
for j,p in enumerate([74,78,81,86,90]): n("arpa",p,x+.15+j*.07,1.2,66)
mel([(78,1),(76,.5),(74,.5),(81,2),(79,.5),(78,.5),(76,1),(78,2)],E["probables"]-.1,"cel",60)
t=E["j2"];x=t;q=0
while x<E["juntas"]-.35:
    n("clar",[69,68,69,65,64,65,62,61][q%8],x,.24,74);q%2==0 and n("fag",[50,49,46,45][(q//2)%4],x,.3,70);x+=C;q+=1
n("trem",[49,55,58],E["malos"]-.1,max(.3,E["juntas"]-E["malos"]-.15),84)
a,b=E["juntas"],E["j4"];AC["F2"]=(41,[60,65,69]);acento(a,"F",106);groove(a,b-.15,["F","C","Bb","C"] if b-a>4.2 else ["F","Bb","C","C"],v=72,dr=2,te=True)
n("lento",[53,60,65,69,72],a,b-a-.1,72);x=a
for p,d in [(72,1.5),(74,.5),(77,1.5),(76,.5),(74,1),(72,1),(69,2),(70,1),(72,1),(77,2)]:
    if x<b-.15: n("cuer",[p,p+12],x,min(d*Q,b-x)-.03,84);n("cor",p-12,x,min(d*Q,b-x)-.03,64)
    x+=d*Q
n("fag",[53,52,50],E["afloja"],.3,80);n("tpt",[72,77],E["sostiene"],.5,84)
a,b=E["j4"],E["pocas"];n("sub",29,a,E["doce"]-a,60);n("lento",[53,57,60,65],a,E["doce"]-a,58);P_=(E["doce"]-.05-E["mes0"])/12
for j in range(12): n("cel",[65,67,69,72,74,77,79,81,84,86,89,91][j],E["mes0"]+j*P_,.5,72+2*j);n("pizz",[53,55,57,60,62,65,67,69,72,74,77,79][j],E["mes0"]+j*P_,.2,74+2*j)
x=E["doce"];acento(x,"F",110);n("glock",[89,93,96],x,.8,84);n("lento",[53,60,65,69,72],x,b-x-.05,80)
for k,(z,c) in enumerate((("pocas",[58,62,65,70]),("buenas",[60,64,67,72]),("distintas",[60,65,69,77]))): n("brass",c,E[z],.4,88+8*k);n("cuer",[y+12 for y in c],E[z],.4,92+6*k);n("piano",[c[0]-24,c[0]-12],E[z],.5,96);n("tim",[34,36,41][k],E[z],.5,96+8*k);bat("bombo",E[z],100)
n("lento",[53,60,65,69,72],E["distintas"]+.1,max(.3,E["h0"]-E["distintas"]-.3),70)
# --- 9. adentro / afuera
t=E["h0"]
for j,(p,d) in enumerate([(74,1),(72,.5),(70,.5),(69,2)]): n("piano",p,t+.1+sum(y for _,y in [(74,1),(72,.5),(70,.5),(69,2)][:j])*Q,d*Q*1.6,64)
n("piano",[38,57,62],t+.1,2,52);n("lento",[50,57,65],t+.1,E["adentro"]-t,44)
x=E["adentro"];n("piano",[41,60,65,69,76],x,1.2,68);n("vib",[77,81],x+.05,1.2,66);n("lento",[53,60,65,69],x,max(.4,E["afuera"]-x),60)
x=E["afuera"];n("trem",[26,38,44,51],x,E["cierre"]-x,118);n("brass",[38,44,50],x+.05,E["cierre"]-x-.05,104);n("tim",38,x,.8,120)
# --- 10. chan-chan
x=E["chan1"]
n("piano",[33,45,57,61,64,67,73],x,.5,122);n("cuer",[57,61,64,67,73,76],x,.42,122);n("band",[57,61,67,69,73],x,.42,120);n("cbajo",[33,45],x,.45,122);n("brass",[45,52,55,61],x,.4,108);n("tim",33,x,.5,122);bat("bombo",x,124);bat("crash",x,96)
x=E["chan2"]
n("piano",[26,38,50,57,62,66,69,74],x,2.6,120);n("cuer",[50,57,62,66,69,74,78],x,.6,116);n("lento",[50,57,62,66,69,74],x,2.4,70);n("band",[62,66,69,74],x,.55,116);n("cbajo",[38,26],x,1.2,122);n("brass",[50,54,57,62],x,.5,104);n("tim",38,x,.8,122);bat("bombo",x,124);bat("crash",x,100)
for j,p in enumerate([86,90,93,98]): n("cel",p,x+.75+j*.15,1.5,62-j*4)
n("glock",[98],E["guino"],1.2,60)
def midi(nombre,ev):
    mf=mido.MidiFile(ticks_per_beat=1000,charset="utf8");tr_=mido.MidiTrack();mf.tracks.append(tr_);tr_.append(mido.MetaMessage("set_tempo",tempo=1000000))
    ins=sorted({e[1] for e in ev if e[1]!="bat"});ch={i:[c for c in range(16) if c!=9][k] for k,i in enumerate(ins)};ch["bat"]=9;m=[]
    for i in ins: m+=[(0,0,mido.Message("program_change",channel=ch[i],program=GM[i])),(0,0,mido.Message("control_change",channel=ch[i],control=10,value=PAN.get(i,64)))]
    for _,i,p,t,d,v in ev: m+=[(t,2,mido.Message("note_on",channel=ch[i],note=int(p),velocity=v)),(t+d,1,mido.Message("note_off",channel=ch[i],note=int(p)))]
    m.sort(key=lambda z:(z[0],z[1]));u=0
    for t,_,x in m: k=round(t*1000);tr_.append(x.copy(time=k-u));u=k
    mf.save(f"aud/{nombre}.mid")
grupos=dict(rit=lambda i:i in("bat",),bajo=lambda i:i in("cbajo","tuba","tim","sub"),cuerdas=lambda i:i in("cuer","lento","trem","coro","pizz","arpa"),color=lambda i:i in("piano","cel","glock","caja","vib","marimba","clar","fag","flauta"),frente=lambda i:i in("band","tpt","brass","cor"))
for k,f in grupos.items(): midi(k,[e for e in N if f(e[1])])
def ren(k): subprocess.run(["fluidsynth","-ni","-q","-g","0.35","-r","48000","-R","0","-C","0","-T","wav","-F",f"aud/{k}.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",f"aud/{k}.mid"],check=True,capture_output=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(ren,grupos))
print(len(N),"notas")
