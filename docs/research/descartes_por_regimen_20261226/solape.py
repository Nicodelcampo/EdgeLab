"""Solape de la regla con las reversiones ya conocidas y prueba con stop. Uso: PYTHONPATH=. python solape.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
TMP="/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/ag/descartes_por_regimen/"; A=[]
for m in("ES","YM"):
    d=pd.read_pickle(TMP+f"vol_{m}.pq"); M=Q.cargar(m); r=((d["v0.7"]==1)&(d.ret.abs()>.3)&(d.rel>1.6)&np.isfinite(d.g)).to_numpy(); lad=-np.sign(d.ret.to_numpy()); u=np.asarray(Q.ancho_sesion(M),float); e=M.primera(M.O,571,5); h,l=M.rango(571,955); y=lad*d.g.to_numpy(); o=dict(m=m,ses=M.ses,r=r,y=y-d.c)
    for k in(.35,.5,1.): o[f"st{k}"]=np.where(np.where(lad>0,l<=e-k*u,h>=e+k*u),-k,y)-d.c
    for n,f in(("DEVUELVE",Q.devuelve),("REVERSION",Q.reversion_de_dia),("PANICO",Q.panico)):
        z=f(M); a=np.asarray(z["activa"])&np.asarray(z["valida"]); s=np.asarray(z["lado"],float)*np.ones(len(a)); o[n]=a&(s==lad)
    A.append(pd.DataFrame(o)); del M
d=pd.concat(A); z=d[d.r]; t=lambda x:round(x.mean()/x.std()*len(x)**.5,2) if len(x)>5 else None; p=lambda q,c="y":(lambda x:(len(x),round(x.mean(),3),t(x)))(q.groupby("ses")[c].mean()); print("ES+YM regla",p(z)); [print(n,"coincide",round(z[n].mean(),2),"con",p(z[z[n]]),"sin",p(z[~z[n]])) for n in("DEVUELVE","REVERSION","PANICO")]; q=z.DEVUELVE|z.REVERSION|z.PANICO; print("sin ninguna",p(z[~q])); [print("stop",k,p(z,f"st{k}")) for k in(.35,.5,1.)]
