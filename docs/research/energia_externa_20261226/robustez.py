"""Robustez de externa.py: diferencia entre volatilidad alta y baja, vecinas (no para elegir), parte de la gasolina que no es petróleo y unidad sin el hueco. Uso: PYTHONPATH=. python robustez.py <carpeta x> <parte 1|2>
Parte 1: diferencias y vecinas de Brent y UGA. Parte 2: el resto."""
import sys,runpy; P=sys.argv[2]; sys.argv=sys.argv[:2]; E=runpy.run_path(__file__.replace("robustez","externa"),run_name="x"); import numpy as np,pandas as pd
Q,R,W,t=E["Q"],E["R"],E["W"],E["t"]
for n,T in R.items():
    a=T.g[T.on&T.alta]; b=T.g[T.on&~T.alta]; print(f"{n:6s} alta menos baja {a.mean()-b.mean():+.3f} t {(a.mean()-b.mean())/(a.var()/len(a)+b.var()/len(b))**.5:.2f} | alta sin señal, al revés: n {(~T.on&T.alta).sum()} {T.g[~T.on&T.alta].mean():+.3f}")
for n,f in(("BRENT",E["brent"]),("UGA",lambda:E["etf"]("UGA")),("BNO",lambda:E["etf"]("BNO")),("UGA sin hueco",lambda:E["etf"]("UGA",False)),("UNG sin hueco",lambda:E["etf"]("UNG",False)))[:2 if P=="1" else 5][0 if P=="1" else 2:]:
    M=f(); u=np.asarray(Q.ancho_sesion(M),float); en=M.primera(M.O,571,5); sa=M.primera(M.O,955,5) if n=="BRENT" else M.ultimo(955); r=(sa-en)/u; B=[]
    for th in(.5,.75,1.,1.25,1.5):
        a=Q.ayer_al_reves(M,th)
        for p in(.5,.6,.7,.8,.85):
            v=Q.volatilidad_propia(M,p); k=M.contigua&a["activa"]&a["valida"]&v["activa"]&v["valida"]&np.isfinite(r); g=(a["lado"]*r)[k]; s=M.ses[k]; B.append((th,p,len(g),g.mean(),g[s<20200000].mean(),g[s>=20200000].mean()))
    B=pd.DataFrame(B,columns="th p n bruto a d".split()); x=B[(B.th==.75)&(B.p==.7)].iloc[0]; print(f"{n:14s} bruto regla {x.bruto:+.3f} (n {x.n:.0f}) | 25 vecinas: media {B.bruto.mean():+.3f}, positivas {(B.bruto>0).sum()}, antes 2020 {B.a.mean():+.3f} ({(B.a>0).sum()}/25), desde 2020 {B.d.mean():+.3f} ({(B.d>0).sum()}/25)")
if P=="1": sys.exit()
# gasolina sin petróleo: movimiento de UGA menos beta por el de USO (beta de toda la muestra DESC, sólo descriptivo)
T=R["UGA"]; o=R["USO"].r.reindex(T.index); k=o.notna(); b=np.polyfit(o[k],T.r[k],1)[0]; res=(T.r-b*o)*np.sign(T.g/T.r); q=k&T.on&T.alta
for c,m in(("todo",q),("antes 2020",q&(T.index<20200000)),("desde 2020",q&(T.index>=20200000))): print(f"UGA sin la parte de USO (beta {b:.2f}) {c}: n {m.sum()} bruto {res[m].mean():+.3f} t {t(res[m]):.2f}")
z=T[T.on&T.alta]; y=z.g.groupby(z.index//10000).agg(["size","mean"]).round(3); print("UGA bruto por año",{int(i):(int(v["size"]),float(v["mean"])) for i,v in y.iterrows()}); print("costo medio en rangos",{n:round(v.c[v.on&v.alta].mean(),4) for n,v in R.items()})
# UGA y UNG/NG: unidos, sólo lo que no eligió la regla
for m,ab in(("UGA+BRENT",("UGA","BRENT")),("UGA+BNO",("UGA","BNO"))): z=pd.concat([(R[a].g)[R[a].on&R[a].alta] for a in ab],axis=1).mean(axis=1).sort_index(); print(m,"bruto por día",round(z.mean(),3),"t",round(t(z),2),"n",len(z),"desde 2020",round(z[z.index>=20200000].mean(),3))
