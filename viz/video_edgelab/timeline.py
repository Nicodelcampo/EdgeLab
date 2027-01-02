"""Voces elegidas -> línea de tiempo única (tl.json / tl.js) para imagen, música y efectos."""
import json,re,sys,os,soundfile as sf,unicodedata
from guion import L
B=2.4                                   # compás a 100 BPM
PAL=json.load(open("palabras.json"))    # {id:{"arch":..., "dur":..., "pal":[[ini,fin],...]}}
def norm(s): return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode())
def arriba(t,p=B/2): 
    import math; return math.ceil(t/p-1e-6)*p
E={};V={};LIN=[]
def pone(i,t):
    txt=next(x[2] for x in L if x[0]==i);w=txt.split();q=PAL[i];n=len(q["pal"]);assert n==len(w),(i,n,len(w))
    V[i]=dict(arch=q["arch"],t=t,dur=q["dur"]);p=[dict(t=a,i=round(t+b[0],3),f=round(t+b[1],3)) for a,b in zip(w,q["pal"])]
    bl=[];cur=[]
    for a in p:
        cur.append(a);c=sum(len(x["t"])+1 for x in cur)
        if re.search(r"[.:!?]$",a["t"]) and c>12 or a["t"].endswith(",") and c>34 or c>50: bl.append(cur);cur=[]
    if cur: bl.append(cur)
    if len(bl)>1 and len(bl[-1])==1 and sum(len(x["t"]) for x in bl[-2])<45: bl[-2]+=bl.pop()
    bs=[dict(pal=b,ini=b[0]["i"],sale=(bl[k+1][0]["i"]-.05 if k+1<len(bl) else b[-1]["f"]+.28)) for k,b in enumerate(bl)]
    LIN.append(dict(id=i,ini=p[0]["i"],fin=p[-1]["f"],bloques=bs));return t+q["dur"]
def W(i,pal,n=0,fin=False):
    l=next(x for x in LIN if x["id"]==i);c=[p for b in l["bloques"] for p in b["pal"] if norm(p["t"])==norm(pal)];return c[n]["f" if fin else "i"]
def W0(i,pal):
    w=next(x[2] for x in L if x[0]==i).split();return PAL[i]["pal"][[norm(x) for x in w].index(norm(pal))][0]
E["a0"]=0.0
f=pone("a1",.7);E["hermosa"]=W("a1","hermosa")+.15
E["a2"]=arriba(f+.15,.6);f=pone("a2",E["a2"]+.45);E["mentira"]=W("a2","mentira")
E["b0"]=arriba(f+.45,1.2);
f=pone("b1",E["b0"]+.35);E["veinte"]=W("b1","Veinte")
for k in range(5): E[f"c{k+1}"]=E["b0"]+.42+k*(E["veinte"]-.12-E["b0"]-.42)/4.6
E["linda"]=W("b1","linda");E["b2s"]=arriba(f+.5,1.2);E["b2"]=E["b2s"]+.25
f=pone("b2",E["b2"]+.05);E["genio"]=W("b2","genio");E["mira"]=f+.25;E["cae"]=E["mira"]+.62
E["c0"]=arriba(E["cae"]+.9,1.2);f=pone("c1",E["c0"]+.45);E["contrario"]=W("c1","contrario");E["nobusca"]=W("c1","No");E["smash"]=W("c1","lindas",0,True)+.02;E["busca"]=W("c1","busca",1);E["clang"]=W("c1","resisten",0,True)+.05
E["d0"]=arriba(E["clang"]+.75,1.2);f=pone("d1",E["d0"]+.3);E["antes"]=W("d1","antes")+.12;E["destruir"]=W("d1","destruirla");E["espia"]=round((E["antes"]+E["destruir"])/2-.25,3)
def bloque(k,i,mini):
    global f
    E[k]=arriba(f+.35,.6);f=pone(i,E[k]+.3);f=max(f,E[k]+mini)
bloque("g1","d2",2.35);E["mord"]=[round(E["g1"]+.6+j*.3,3) for j in range(6)]
bloque("g2","d3",2.6);E["bote"]=[round(E["g2"]+x,3) for x in (.6,1.2,1.8)];E["g2b"]=E["g2"]+2.4
bloque("g3","d4",2.9)
E["e0"]=arriba(f+.2,1.2);f=pone("e1",E["e0"]+.35);z=W("e1","bóveda");E["cerr"]=[round(z-.6+j*.4,3) for j in range(3)];E["abre"]=E["cerr"][2]+.25;E["sola"]=W("e1","sola");E["usa"]=W("e1","Sin");E["cierra"]=W("e1","oportunidad",0,True)+.12
E["f0"]=arriba(E["cierra"]+.85,1.2);f=pone("f1",E["f0"]+.35);E["cuenta"]=W("f1","pruebas",0,True)+.05;E["anot"]=W("f1","anotadas");E["f1b"]=W("f1","Sobre")-.1
E["g0"]=arriba(f+.6,1.2);f=pone("g1",E["g0"]+.35);E["otros"]=W("g1","Otros");E["muro"]=W("g1","Y");
g=[E["g0"]+.6];
while g[-1]+.6<E["muro"]-.05: g.append(round(g[-1]+.6,3))
E["golpes"]=g if len(g)%2==0 else g[:-1]
E["guarda"]=W("g1","guarda");E["bonk"]=W("g1","pasar",0,True)+.05
E["j0"]=arriba(E["bonk"]+.7,1.2);f=pone("j1",E["j0"]+.35);E["apenas"]=W("j1","diez")-.02;E["probables"]=W("j1","ventaja");E["costos"]=W("j1","costos");E["vistos"]=W("j1","datos")
E["j2"]=arriba(f+.4,1.2);f=pone("j2",E["j2"]+.4);E["malos"]=W("j2","meses")
E["juntas"]=arriba(f+.45,.6);f=pone("j3",E["juntas"]-W0("j3","juntas"));E["afloja"]=W("j3","afloja");E["sostiene"]=W("j3","sostiene");E["canasta"]=W("j3","canasta")
E["j4"]=arriba(f+.45,1.2);f=pone("j4",E["j4"]+.3);E["doce"]=W("j4","doce");E["dieciseis"]=W("j4","dieciséis");E["mes0"]=max(E["j4"]+.7,E["doce"]-2.4);E["pocas"]=W("j4","Pocas");E["buenas"]=W("j4","buenas");E["distintas"]=W("j4","distintas")
E["h0"]=arriba(f+.5,1.2);f=pone("h1",E["h0"]+.35);E["fallar"]=W("h1","fallar");E["adentro"]=W("h1","adentro")+.12;E["afuera"]=W("h1","allá");E["trueno"]=E["afuera"]+.12;E["cierre"]=W("h1","afuera",0,True)+.45
E["negro"]=E["cierre"]+.75
q=PAL["i1"]["pal"][2][0];E["chan1"]=arriba(E["negro"]+.35+q,.6);f=pone("i1",E["chan1"]-q-.02)
z=LIN[-1];p=z["bloques"][0]["pal"][:2];p[1]["t"]="es…";z["bloques"]=[dict(pal=p,ini=p[0]["i"],sale=E["chan1"]-.03)];z["fin"]=E["chan1"]
E["chan2"]=E["chan1"]+1.2
E["guino"]=E["chan2"]+1.5;E["fin"]=E["chan2"]+4.4
E={k:([round(x,3) for x in v] if isinstance(v,list) else round(v,3)) for k,v in E.items()}
json.dump(dict(E=E,V=V,LIN=LIN),open("tl.json","w"),ensure_ascii=False,indent=1)
open("tl.js","w").write("const E="+json.dumps(E)+",LIN="+json.dumps(LIN,ensure_ascii=False)+";")
if __name__=="__main__": print(json.dumps(E));print("total",E["fin"])
