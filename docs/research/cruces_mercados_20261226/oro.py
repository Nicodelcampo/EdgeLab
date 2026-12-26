"""Remate de la única familia que asoma: ES de noche -> oro al revés de 09:31 en adelante, con volatilidad alta del oro. ¿Es el ES o es el oro solo? Uso: PYTHONPATH=. python oro.py <precios.pkl>"""
import sys; sys.argv=[sys.argv[0],sys.argv[1]]
import numpy as np,pandas as pd
from cruces import P,CO,mov,t
G=P["GC"]; c=CO["GC"]; own=mov("GC","noche"); y={s:(G[s]-G.p571)/G.u for s in ("p720","p955")}
def caso(x,signo,s,th,reg,extra=None):
    x=x.dropna(); sd=x.rolling(60,min_periods=30).std().shift(1); x=x[np.abs(x)>th*sd]; p=G.reindex(x.index); q={"alta":p.alta==1,"vix>22":p.vix>22,"alta60":p.alta==1}[reg]
    if extra is not None: q&=extra.reindex(x.index).fillna(False).astype(bool)
    b=(signo*np.sign(x)*y[s].reindex(x.index))[q].dropna(); return b,c.reindex(b.index)
def fila(n,b,k):
    z=b-k; a=z.index<20200000; print(f"{n:52s} n {len(z):4d} bruto {b.mean():+.3f} neto {z.mean():+.3f} t {t(z):+.2f} antes20 {z[a].mean():+.3f} desde20 {z[~a].mean():+.3f} (n {int((~a).sum())}) sin10 {z.sort_values()[:-10].mean():+.3f}")
E=mov("ES","noche"); s="p955"
for reg in ("alta","vix>22"):
    for th in (0,.25,.5,.75,1.,1.25,1.5): fila(f"ES noche al reves th{th} {reg}",*caso(E,-1,s,th,reg))
for m in ("NQ","YM"): fila(f"{m} noche al reves th.5 alta",*caso(mov(m,"noche"),-1,s,.5,"alta"))
fila("CONTROL oro solo: noche del oro, seguir, alta",*caso(own,1,s,.5,"alta")); fila("CONTROL oro solo: noche del oro, al reves, alta",*caso(own,-1,s,.5,"alta"))
ac=(np.sign(E)!=np.sign(own.reindex(E.index))); fila("oro ya fue refugio de noche",*caso(E,-1,s,.5,"alta",ac)); fila("oro fue junto con ES de noche",*caso(E,-1,s,.5,"alta",~ac))
fila("ES cae: compra oro",*caso(E,-1,s,.5,"alta",E<0)); fila("ES sube: vende oro",*caso(E,-1,s,.5,"alta",E>0))
al=G.alta==1; b=y[s][al].dropna(); fila("comprar oro siempre, alta",b,c.reindex(b.index))
for k in (1,2,3,5): fila(f"CONTROL ES de {k} sesiones antes",*caso(E.shift(k),-1,s,.5,"alta"))
b,k=caso(E,-1,s,.5,"alta"); z=b-k; print((z.groupby(z.index//10000).agg(["size","mean"]).round(3)).T.to_string())
r=np.random.default_rng(3); e=E.dropna(); q=[]
for _ in range(1000): k0=int(r.integers(20,len(e)-20)); q.append(caso(pd.Series(np.roll(e.to_numpy(),k0),e.index),-1,s,.5,"alta")[0].mean())
print("fechas corridas en bloque: bruto real",round(b.mean(),3),"azar media y 95%",round(np.mean(q),3),np.quantile(q,.95).round(3),"p",(np.array(q)>=b.mean()).mean())
