"""Sólo índices: ¿es volumen o es miedo ya conocido? Lee lo que guardó volumen.py. Uso: PYTHONPATH=. python indices.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
TMP="/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/ag/descartes_por_regimen/"
d=pd.concat([pd.read_pickle(TMP+f"vol_{m}.pq") for m in("ES","NQ","YM","RTY")]).dropna(subset=["rel","ret","g","v0.7"]); vx=Q._cboe()["vix_close"].dropna(); f=pd.to_datetime(d.ses.astype(str)); k=np.searchsorted(vx.index.to_numpy(),f.to_numpy())-1; d["vix"]=vx.to_numpy()[k]; d["lad"]=-np.sign(d.ret); d["y"]=d.lad*d.g-d.c
roll=f.dt.month.isin([3,6,9,12])&f.dt.day.between(6,20); t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan
def fila(n,q):
    x=d[q].groupby("ses").y.mean(); a,b=x[x.index<20200000],x[x.index>=20200000]; return dict(corte=n,dias=len(x),neto=x.mean(),t=t(x),n_a=len(a),antes20=a.mean(),n_d=len(b),desde20=b.mean(),sin10=x.sort_values().iloc[:-10].mean(),anios_pos=f"{(x.groupby(x.index//10000).mean()>0).sum()}/{x.groupby(x.index//10000).ngroups}")
al=d["v0.7"]==1; mv=d.ret.abs()>.3; vo=d.rel>1.6; r=al&mv&vo
F=[fila("indices, regla",r),fila("vol baja",~al&mv&vo),fila("sin filtro",mv&vo),fila("alta, mismo golpe, volumen <1,3",al&mv&(d.rel<1.3)),fila("alta, golpe >1, volumen <1,3",al&(d.ret.abs()>1)&(d.rel<1.3)),fila("alta, golpe >1, volumen >1,6",al&(d.ret.abs()>1)&vo),fila("regla con VIX>22",r&(d.vix>22)),fila("regla con VIX<=22",r&(d.vix<=22)),fila("VIX>22 y golpe, volumen <1,3",mv&(d.vix>22)&(d.rel<1.3)),fila("fuera de semanas de vencimiento",r&~roll),fila("compras",r&(d.lad>0)),fila("ventas",r&(d.lad<0))]+[fila(m,r&(d.m==m)) for m in("ES","NQ","YM","RTY")]
N=[fila(f"vol>{p} rel>{a} mov>{w}",(d[f"v{p}"]==1)&(d.rel>a)&(d.ret.abs()>w)) for p in(.6,.7,.8) for a in(1.3,1.5,1.6,1.8,2.) for w in(.2,.3,.5)]
F=pd.DataFrame(F+N).round(3); F.to_csv(__file__.replace(".py",".csv"),index=False); pd.set_option("display.width",220); print(F.iloc[:16].to_string(index=False)); v=F.iloc[16:]; print("vecinas",len(v),"ganan",(v.neto>0).sum(),"las dos mitades",((v.antes20>0)&(v.desde20>0)).sum(),"media",v.neto.mean().round(3))
G=d.pivot_table(index="ses",columns="m",values="g"); C=d.pivot_table(index="ses",columns="m",values="c"); S=d.assign(s=np.where(r,d.lad,0)).pivot_table(index="ses",columns="m",values="s").reindex(G.index).fillna(0).to_numpy(); g,c=G.to_numpy(),C.to_numpy()
def est(S): a=np.where(S!=0,S*g-c,np.nan); return np.nanmean(np.nanmean(a,1))
o=np.array([est(np.roll(S,j,0)) for j in range(20,len(S)-20,3)]); print("real",round(est(S),3),"fechas corridas media",o.mean().round(3),"p",(o>=est(S)).mean().round(4),"n",len(o))
