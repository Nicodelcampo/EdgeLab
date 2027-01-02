"""Tablas de medir.py. Uso: PYTHONPATH=. python leer.py <r.pkl>"""
import sys,numpy as np,pandas as pd
R=pd.read_pickle(sys.argv[1]); R["n"]=R.b-R.c; R["rg"]=np.select([R.p<=.35,R.p<=.7],["baja","media"],"alta"); R["mer"]=R.m; R["y"]=R.ses//10000; pd.set_option("display.width",250); pd.set_option("display.max_rows",300)
t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>19 and x.std()>0 else np.nan
def fila(d):
    o=d.dropna(subset=["n"]); k=len(d[["mer","var"]].drop_duplicates()); x=o.groupby("ses").n.sum()/k; dia=o.groupby("ses").n.mean(); q=lambda z:z.n.mean() if len(z) else np.nan; v=o.groupby(["mer","var"]).n.mean()
    return pd.Series(dict(var=k,ops=len(o)/k,dias=o.ses.nunique(),bruto=o.b.mean(),placebo=d.pl.mean(),neto=o.n.mean(),t=t(x[x!=0]),antes20=q(o[o.y<2020]),desde20=q(o[o.y>=2020]),pares=q(o[o.y%2==0]),impares=q(o[o.y%2==1]),ganan=(v>0).mean(),sin10=(x.sum()-x.nlargest(10).sum())*k/len(o)))
for por in (["fam","rg"],["m","fam","rg"]): print(R.groupby(por).apply(fila).round(3).to_string())
if len(sys.argv)>2: sys.exit()
A=R[R.rg=="alta"]; A["v"]=A["var"]; V=A.groupby(["m","fam","v"]).apply(fila); print("variantes",len(V),"netas en alta",(V.neto>0).mean().round(2),"en pares e impares",((V.pares>0)&(V.impares>0)).sum()); print(V.sort_values("t").tail(12).round(3).to_string())
