"""K68: intrasesión. Veto sólo si CL está agitado y acompaña a NQ."""
from energia22 import rango
from calendario20 import DIR,pd,np,panel,preparar,azar,exigir_desc
from aporte21 import retraso


def calcular():
    a=preparar(panel(),"NQ")
    exigir_desc(a.sesion)
    a["rango"]=a.sesion.map(rango("CL"))
    assert np.isfinite(a.rango).all()
    a["neto"]=np.where(a.NQ>0,a.largo,a.corto)-a.costo
    a["demora"]=retraso(a)-a.costo
    a["peor"]=np.where(a.NQ>0,a.largo_min,a.corto_min)-a.costo
    a["fin"]=632+np.where(a.NQ>0,a.largo_dur,a.corto_dur)
    a["lado"]=a.NQ
    a["bruto"]=a.neto+a.costo
    a["estres"]=a.bruto-a.adverso
    filas=[]
    for k in [.008,.01,.012]:
        a["alto"]=a.rango>k
        a["veto"]=a.alto&(a.crudo!=a.NQ)
        a["exceso"]=a.neto-a.groupby(["mes","franja","NQ","alto"]).neto.transform("mean")
        if k==.01:
            a.to_csv(DIR/"OPS23.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        rec=a[a.anio>=2020]
        for etapa,g in [("antes",a[a.anio<2020]),("reciente",rec),("sin2022",rec[rec.anio!=2022]),
                        ("2020_22",rec[rec.anio<2023]),("desde2023",rec[rec.anio>=2023]),
                        ("centro",rec[rec.centro]),("bordes",rec[~rec.centro]),*rec.groupby("anio")]:
            for nombre,t in [("veto",g[~g.veto]),("sin_altas",g[~g.alto]),("nq",g),("pareja",g[g.NQ==g.crudo])]:
                saldo=np.r_[0,t.neto.cumsum()]
                filas.append(dict(umbral=k,etapa=etapa,regla=nombre,n=len(t),bruto=t.bruto.mean(),
                  neto=t.neto.mean(),estres=t.estres.mean(),demora=t.demora.mean(),total=t.neto.sum(),
                  sin5=t.neto.sort_values().iloc[:-5].mean(),caida=(np.maximum.accumulate(saldo)-saldo).max(),
                  delta=t.neto.sum()-g.neto.sum(),extra=t.exceso.mean(),
                  p_extra=azar(t.groupby("mes").exceso.sum()) if nombre=="veto" else np.nan))
    pd.DataFrame(filas).to_csv(DIR/"VETO23.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    calcular()
