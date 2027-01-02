"""Rehace de cero «contra ayer con volumen extremo y volatilidad propia alta» y la lee en EMD, que no participó en elegirla. Uso: PYTHONPATH=. python volumen_control.py"""
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
t=lambda x:x.mean()/x.std()*len(x)**.5; R={}; P={}
for m,k in (("ES","MES"),("NQ","MNQ"),("YM","MYM"),("RTY","M2K"),("EMD","EMD")):
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); a=M.primera(M.O,571,5); c=M.ultimo(955); g=c-a; v=np.nansum(M.V[:,571+360:955+360],1).astype(float); v[v<=0]=np.nan
    med=pd.Series(v).shift(1).rolling(20,min_periods=15).mean().to_numpy(); ay=M.previo(g/u); vr=M.previo(v/med); alta=Q.volatilidad_propia(M); alta=alta["activa"]&alta["valida"]
    try: co=costo_puntos(k,"base")
    except Exception as e: co=2*costo_puntos("M2K","base"); print(m,"sin costo canónico: uso el doble del M2K",round(co,3))
    b=-np.sign(ay)*g/u; ok=np.isfinite(b)&np.isfinite(vr); q=ok&(abs(ay)>.3)
    for n,z in (("extremo+vol alta",q&(vr>1.6)&alta),("sin volumen, vol alta",q&(vr<=1.6)&alta),("extremo+vol baja",q&(vr>1.6)&~alta)): R[m,n]=pd.Series((b-co/u)[z],M.ses[z])
for n in ("extremo+vol alta","sin volumen, vol alta","extremo+vol baja"):
    for g in (["ES","NQ","YM","RTY"],["EMD"],["NQ"]):
        x=pd.concat([R[m,n] for m in g],axis=1).mean(axis=1).sort_index(); s=x.sort_values(); print(f"{n:22} {'+'.join(g):14} dias {len(x):4} neto {x.mean():+.3f} t {t(x):4.1f} | <2020 {x[x.index<20200000].mean():+.3f} >=2020 {x[x.index>=20200000].mean():+.3f} ({(x.index>=20200000).sum()}) | sin 10 mejores {s[:-10].mean():+.3f} mediana {x.median():+.3f} gana {(x>0).mean():.0%} peor {x.min():+.2f}")
x=pd.concat([R[m,"extremo+vol alta"] for m in ("ES","NQ","YM","RTY")],axis=1).mean(axis=1).sort_index(); print("por año\n",x.groupby(x.index//10000).agg(["size","mean","sum"]).round(2).T.to_string())
