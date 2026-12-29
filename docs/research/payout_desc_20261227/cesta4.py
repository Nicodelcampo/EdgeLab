"""Diagnósticos posteriores. K68, mismos filtros de empalme que complementos."""
import numpy as np
import pandas as pd
from complementos import apertura, reglas, aporte
from cuenta_fuentes import extra_neto
from evaluar import DIR, calendario, exigir_desc, base_causal, serie, rt, PLANES, metricas, mcal, a5_bloque
from fuentes import preparar, evaluar


def intervalo(a,b):
    j=np.random.default_rng(117).integers(len(a),size=(4000,len(a)))
    x,y=a[j],b[j]
    x=x-x.mean(axis=1,keepdims=True)
    y=y-y.mean(axis=1,keepdims=True)
    rho=(x*y).sum(1)/np.sqrt((x*x).sum(1)*(y*y).sum(1))
    return np.quantile(rho,[.025,.975])


def medir_cesta(x,b,dias,tipo):
    e=x[x.evento & x.sesion.isin(dias)]
    assert not e.duplicated(["contrato","sesion"]).any()
    assert not set(e.contrato)&set(b.contrato)
    filas=[]
    for ret in (.30,.50):
        p,l=serie(b,dias,ret,0)
        for factor in (ret,0):
            y=pd.concat([extra_neto(g,factor) for _,g in e.groupby("pata")])
            a,c=serie(y,dias,1.,0)
            for sem in (5,77):
                J=rt.indices(4000,253,len(dias),sem)
                filas.append(dict(muestra=tipo,semilla=sem,retencion=ret,extra=factor,
                    **metricas(J,p+a,l+c,PLANES["Flex50_50"])))
    return filas


def main():
    tabla=pd.read_csv(DIR/"COMPLEMENTOS.csv")
    patas=tabla.query("neto>0 and diversifica").pata.tolist()
    x=pd.read_csv(DIR/"COMPLEMENTOS_OPS.csv.gz")
    x=x[x.pata.isin(patas)]
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    exigir_desc(x.sesion)
    exigir_desc(b.sesion)
    base=b.groupby("sesion").neto.sum()
    dias=calendario()
    cal=mcal.get_calendar("NYSE").valid_days("2006-01-01","2026-09-30")
    idx=pd.Index([int(d) for d in cal.strftime("%Y%m%d") if a5_bloque(d)=="DESC"],name="sesion")
    extra=[]
    for pata in patas:
        m,n=pata.split("_")
        z=apertura(m,idx)
        pares={(r,k):y for r,k,y in preparar(m,idx,continuo=False)}
        for caso in reglas(m,z,None,None):
            if caso[0]==n:
                y,_=evaluar(m,*caso,pares[None,None],pares)
                extra.append(y)
                break
    ampliada=pd.concat(extra,ignore_index=True)
    exigir_desc(ampliada.sesion)
    ampliada.to_csv(DIR/"HUECOS_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    filas,cuentas=[],[]
    for tipo,t in [("continua",x),("huecos",ampliada)]:
        cuentas.extend(medir_cesta(t,b,dias,tipo))
        for nombre,g in list(t.groupby("pata"))+[("juntas",t)]:
            e=g[g.evento].groupby("sesion",as_index=False)[["neto","bruto","estres"]].sum()
            e["evento"]=True
            f=aporte(e,base,dias)
            a=e.set_index("sesion").neto
            j=base.index.intersection(a.index)
            inf,sup=intervalo(a.loc[j].values,base.loc[j].values)
            filas.append(dict(muestra=tipo,pata=nombre,n=len(e),bruto=e.bruto.mean(),neto=a.mean(),
                estres=e.estres.mean(),sin5=a.sort_values()[:-5].mean(),reciente=a[a.index>=20200101].mean(),
                inf=inf,sup=sup,**f))
    pd.DataFrame(filas).round(6).to_csv(DIR/"ROBUSTEZ4.csv",index=False)
    pd.DataFrame(cuentas).round(6).to_csv(DIR/"CESTA4.csv",index=False)


if __name__=="__main__":
    main()
