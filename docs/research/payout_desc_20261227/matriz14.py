"""Agrupar por fecha antes de medir carteras. No sumar señales simultáneas de un mismo mercado."""
import numpy as np
import pandas as pd
from transferencia14 import TRIO,NUEVOS,OTROS,DIR,exigir_desc,a5_bloque
from edgelab.sdk import stats

FILTROS=["base","alto","curva","union","ambos"]
REGLAS=["revierte","continua","ruptura","barrido","cierre"]
GRUPOS={"trio":TRIO,"nuevos":NUEVOS,"ocho":TRIO+NUEVOS}
MESES=np.array([int(d.strftime("%Y%m")) for d in pd.date_range("2012-01-01","2026-09-01",freq="MS") if a5_bloque(d.strftime("%Y%m15"))=="DESC"])


def filtrar(x,k):
    return {"base":x.alto.notna(),"alto":x.alto,"curva":x.curva,
            "union":x.alto|x.curva,"ambos":x.alto&x.curva}[k]


def seleccionar(x,r):
    reglas={"apertura":["revierte","continua"],"dos_turnos":["revierte","cierre"]}
    return x[x.regla.isin(reglas.get(r,[r]))]


def resumen(g,k,meses):
    mask=filtrar(g,k)
    a=g[mask]
    if not len(a):
        return {}
    d=a.groupby("sesion").neto.sum()
    r=(a.neto/a.riesgo).groupby(a.sesion//100).sum().reindex(meses,fill_value=0)
    return dict(n=len(a),dias=len(d),mes=len(a)/len(meses),proy=len(a)*14/len(meses),
        **a[["bruto","costo","neto","estres","demora","opuesto"]].mean().to_dict(),
        fuera=g[~mask].neto.mean(),saldo=d.sum(),sin5=d.sort_values()[:-5].sum() if len(d)>5 else np.nan,
        R_mes=r.mean(),t=r.mean()/r.std()*np.sqrt(len(r)) if r.std() else 0,positivos=(r>0).sum(),
        activos=a.sesion.floordiv(100).nunique(),meses=len(meses),p=stats.bootstrap_p_mensual(r.values))


def calcular(x):
    exigir_desc(x.sesion)
    filas=[]
    for grupo,mercados in [(m,[m]) for m in TRIO+NUEVOS+OTROS]+list(GRUPOS.items()):
        y=x[x.mercado.isin(mercados)]
        for regla in REGLAS+(["apertura","dos_turnos"] if grupo in GRUPOS else []):
            g=seleccionar(y,regla)
            assert not g.duplicated(["sesion","mercado","inicio"]).any()
            for epoca,rec in [("previa",False),("reciente",True)]:
                u=g[(g.sesion>=20200101)==rec]
                if u.empty:
                    continue
                for k in FILTROS:
                    s=resumen(u,k,MESES[(MESES>=202001)==rec])
                    if s:
                        filas.append(dict(grupo=grupo,regla=regla,epoca=epoca,filtro=k,**s))
    a=pd.DataFrame(filas)
    for e,i in a.groupby("epoca").groups.items():
        a.loc[i,"q"]=stats.bh_fdr(a.loc[i,"p"].tolist())[1]
    return a


if __name__=="__main__":
    calcular(pd.read_csv(DIR/"OPERACIONES14.csv.gz")).round(6).to_csv(DIR/"MATRIZ14.csv",index=False)
