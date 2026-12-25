"""Módulo DEVUELVE_CON_MIEDO por el motor de fichas: meseta de los dos umbrales, por época, mercado y contra sortear qué días se prenden."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q,fichas as F
from edgelab.sdk.fichas import costo_puntos
print("costo ida y vuelta en puntos NQ mini",costo_puntos("NQ","base"),"micro",costo_puntos("MNQ","base"))
MM={m:Q.cargar(m) for m in ("ES","NQ","YM","RTY")}; t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan; r=np.random.default_rng(5)
def corre(sen,par,fil,**k):
    f=dict(id="x",senal=sen,parametros=par,mercados=list(MM),ventana=["09:31","15:55"],unidad="tr20",filtro=fil,**k); return pd.concat([F.operar(M,f) for M in MM.values()]).query("clase=='EVENTO'")
def linea(n,D):
    d=D.groupby("fecha").R.mean(); y=d.index//10000; a,b=d[d.index<20190601],d[d.index>=20190601]; print(f"{n:34} ops {len(D):4} dias {len(d):3} neto {d.mean():+.3f} t{t(d):+.1f} | antes jun19 {a.mean():+.3f} t{t(a):+.1f} después {b.mean():+.3f} t{t(b):+.1f} | años+ {(d.groupby(y).sum()>0).sum()}/{d.groupby(y).ngroups} sin10 {d.drop(d.nlargest(10).index).mean():+.3f} | "+" ".join(f"{m}:{g:+.2f}" for m,g in D.groupby('mercado').R.mean().items())); return d
base=linea("DEVUELVE sin filtro",corre("DEVUELVE",{},None))
print("\nmeseta umbral del cierre x VIX (neto por día, t)")
for u in (.08,.11,.14,.18,.22):
    s=f"{u:.2f} "
    for v in (0,16,18,20,22,24,26,30):
        d=corre("DEVUELVE",dict(umbral=u),dict(senal="MIEDO",parametros=dict(desde=v))).groupby("fecha").R.mean(); s+=f"| >{v} {d.mean():+.3f} ({t(d):+.1f}) {len(d)} "
    print(s)
print(); si=corre("DEVUELVE",{},dict(senal="MIEDO")); d=linea("DEVUELVE + MIEDO",si); linea("DEVUELVE sin miedo (no)",corre("DEVUELVE",{},dict(senal="MIEDO",no=True)))
for l,n in ((1,"compras"),(-1,"ventas")): linea("  "+n,si[si.lado==l])
linea("  un minuto tarde",corre("DEVUELVE",{},dict(senal="MIEDO"),espera=1)); linea("  cinco minutos tarde",corre("DEVUELVE",{},dict(senal="MIEDO"),espera=5)); linea("REVERSION_DE_DIA + MIEDO",corre("REVERSION_DE_DIA",{},dict(senal="MIEDO")))
for nom,p in (("VIX/media 20 >1.1",("ESTRES_VIX",dict(veces=1.1))),("VIX/media 20 >1.0",("ESTRES_VIX",dict(veces=1.0)))): linea("  otro termómetro: "+nom,corre("DEVUELVE",{},dict(senal=p[0],parametros=p[1])))
# placebo: correr el calendario del miedo (conserva rachas) sobre todos los días de DEVUELVE
on=base.index.isin(d.index); x=base.to_numpy(); o=x[on].mean(); P=[x[np.roll(on,k)].mean() for k in range(5,len(on)-5)]; print("placebo: mismas rachas de miedo en otras fechas p=",round((1+sum(np.array(P)>=o))/(len(P)+1),3),"| neto por año",{int(k):(round(v.mean(),2),len(v)) for k,v in d.groupby(d.index//10000)})
