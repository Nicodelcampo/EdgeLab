"""Seguimiento descriptivo y escenarios históricos de los dos planes de evaluar."""
import numpy as np
import pandas as pd
from evaluar import DIR,base_causal,calendario,exigir_desc,metricas,PLANES,rt,serie
from cuenta_fuentes import extra_neto
from matriz14 import filtrar,TRIO


def preparar(x,base):
    ocupado=base[base.contrato=="MNQ"]
    assert ocupado.entra_ny.str[-5:].lt("15:02").all()
    tarde=ocupado[ocupado.sale_ny.str[-5:]>="15:02"]
    nq=x[(x.mercado=="NQ")&(x.regla=="cierre")&filtrar(x,"union")].copy()
    nq["pata"]="cierre"
    libre=nq[~nq.sesion.isin(tarde.sesion)]
    oro=x[x.mercado.isin(TRIO)&(x.regla=="revierte")&x.alto].copy()
    oro["pata"]="trio"
    assert not set(oro.contrato)&set(base.contrato)
    return {"trio":oro,"cierre_libre":libre,"venta_libre":libre[libre.lado==-1],
            "cierre_unico":nq[~nq.sesion.isin(ocupado.sesion)],
            "juntos":pd.concat([oro,libre]),"juntos_venta":pd.concat([oro,libre[libre.lado==-1]])}


def main():
    dias=calendario()
    base=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    exigir_desc(base.sesion)
    exigir_desc(x.sesion)
    grupos=preparar(x[x.sesion.isin(dias)],base)
    b=base.groupby("sesion").neto.sum().reindex(dias,fill_value=0)
    filas=[]
    for nombre,g in grupos.items():
        d=g.groupby("sesion").neto.sum()
        z=d.reindex(dias,fill_value=0)
        comunes=d.index.intersection(base.sesion)
        r=(g.neto/g.riesgo).groupby(g.sesion//100).sum().reindex(np.unique(dias//100),fill_value=0)
        filas.append(dict(grupo=nombre,n=len(g),dias=len(d),mes=len(g)/len(r),proy=len(g)*14/len(r),
            saldo=d.sum(),sin5=d.sort_values()[:-5].sum(),rho=b.corr(z),rho_comun=b.loc[comunes].corr(z.loc[comunes]),
            dias_rojos=(b.loc[comunes]<0).sum(),aporte_rojos=z[b<0].sum(),nuevos=len(d)-len(comunes),
            R_mes=r.mean(),t=r.mean()/r.std()*np.sqrt(len(r)),positivos=(r>0).sum(),activos=(r!=0).sum(),
            **g[["bruto","neto","estres","demora","opuesto"]].mean().to_dict()))
    pd.DataFrame(filas).round(5).to_csv(DIR/"APORTE14.csv",index=False)
    cuentas=[]
    for sem in [5,77]:
        J=rt.indices(4000,253,len(dias),sem)
        for ret in [.3,.5]:
            p,lo=serie(base,dias,ret,0)
            for nombre,g in [("base",None),*grupos.items()]:
                for factor in ([0,ret] if g is not None else [0]):
                    a,h=p.copy(),lo.copy()
                    if g is not None:
                        for _,u in g.groupby("pata"):
                            v,w=serie(extra_neto(u,factor),dias,1,0)
                            a+=v
                            h+=w
                    assert (h<=np.minimum(a,0)+1e-6).all()
                    for plan,regla in PLANES.items():
                        cuentas.append(dict(semilla=sem,ret=ret,grupo=nombre,extra=factor,plan=plan,
                                             **metricas(J,a,h,regla)))
            print(sem,ret,flush=True)
    pd.DataFrame(cuentas).round(6).to_csv(DIR/"CUENTAS14.csv",index=False)


if __name__=="__main__":
    main()
