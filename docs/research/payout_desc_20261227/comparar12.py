import pandas as pd
import numpy as np
from origen12 import K, DIR, exigir_desc


def anterior():
    x=pd.read_csv(DIR/"VISITAS11.csv")
    y=pd.read_csv(DIR/"EVENTOS11.csv")
    exigir_desc(x.sesion)
    exigir_desc(y.sesion)
    a=x[(x.vol<.5)&(x.frente>=1)&(x.huella=="larga")].assign(rama="A")
    z=y[(y.hacia==1)&(y.vol>=.5)&(y.vol<.75)].copy()
    z["rama"]=np.where(z.tendencia==1,"B","C")
    return pd.concat([a,z])[K+["avance10"]]


def comparar(x):
    exigir_desc(x.sesion)
    base=x[x.origen==0]
    match=anterior().merge(base,on=K,validate="one_to_one",how="outer",indicator=True)
    assert match._merge.eq("both").all(),match[match._merge!="both"][K+["_merge"]]
    assert np.allclose(match.avance10_x,match.avance10_y)
    filas=[]
    for (r,s),g in x.groupby(["rama","origen"]):
        b=base[base.rama==r]
        n=len(g.merge(b,on=K,validate="one_to_one"))
        estable=(b["menos" if s<0 else "mas"]==r).sum() if s else len(b)
        for k,h in [("todo",g),("previa",g[g.sesion<20200101]),("reciente",g[g.sesion>=20200101]),
                    ("nuevas",g[~g.sesion.isin(base.sesion)])]:
            if h.empty:
                continue
            d=h.groupby("sesion")[["avance3","avance10"]].mean()
            v=d.avance10*(-1 if r=="B" else 1)
            filas.append(dict(rama=r,origen=s,corte=k,n=len(h),fechas=len(d),**d.mean().to_dict(),
                              mediana=d.avance10.median(),favorable=(v>0).mean(),
                              firmado_sin5=v.sort_values()[:-5].mean(),
                              exactas=n if k=="todo" else None,clasificadas=estable if k=="todo" else None))
    return pd.DataFrame(filas)


if __name__=="__main__":
    comparar(pd.read_csv(DIR/"EVENTOS12.csv")).round(5).to_csv(DIR/"ORIGEN12.csv",index=False)
