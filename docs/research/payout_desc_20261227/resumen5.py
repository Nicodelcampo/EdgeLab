"""Comparación emparejada por semilla y escenario con ambas referencias."""
import pandas as pd
from evaluar import DIR


def resumen():
    q=pd.read_csv(DIR/"CUENTAS5.csv")
    base=pd.read_csv(DIR/"COMPLEMENTOS_CUENTA.csv").query("grupo=='base'")
    idx=["retencion","semilla"]
    cols=["cobra_63","pierde_252"]
    b=base.set_index(idx)[cols]
    d=q.query("muestra=='original' and extra>0").set_index(idx)[cols]
    rows=[]
    for (f,r),g in q.groupby(["muestra","retencion"]):
        x=g[g.extra>0].set_index(idx)
        cero=g[g.extra==0].set_index(idx)
        ok=True
        for ref in (b,d):
            diff=x[cols]-ref.loc[x.index,cols]
            ok=ok and (diff.cobra_63>0).all() and (diff.pierde_252<0).all()
        rows.append(dict(filtro=f,retencion=r,cobra=x.cobra_63.mean(),sin_ventaja=cero.cobra_63.mean(),
            pierde=x.pierde_252.mean(),media=x.media_252.mean(),supera=ok,
            **x.iloc[0][["comunes","nuevos","rho_comun","dias_rojos","media_rojos","diversifica"]].to_dict()))
    return pd.DataFrame(rows)


if __name__=="__main__":
    r=resumen()
    r.round(6).to_csv(DIR/"RESUMEN5.csv",index=False)
    print(r.round(4).to_string(index=False))
