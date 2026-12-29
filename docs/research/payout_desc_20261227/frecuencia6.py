"""K68: usa ventanas de roll excluidas de HUECOS_OPS. Conteo antes de resultados."""
import numpy as np
import pandas as pd
from evaluar import DIR, exigir_desc, costos, a5_bloque
from complementos import apertura
from barras import leer
from fuentes import preparar
from edgelab.research import encaje, movimiento_costo
from edgelab.sdk import regla_fija, stats

INICIO={"GC":"2008-01","RTY":"2018-01","YM":"2006-01"}


def contar():
    x=pd.read_csv(DIR/"HUECOS_OPS.csv.gz",usecols=["sesion","pata","contrato"])
    exigir_desc(x.sesion)
    filas=[]
    marcas=[]
    for m,desde in INICIO.items():
        g=x[x.pata==m+"_inventario"].set_index("sesion")
        z=apertura(m,g.index)
        c=g.contrato.iloc[0]
        b=leer(m,2015)
        fechas=pd.to_datetime(g.index.astype(str))
        a,j=[b.open.reindex(fechas+pd.Timedelta(minutes=n)).to_numpy() for n in (602,861)]
        ok=np.isfinite(a+j)
        sd=2*np.median(movimiento_costo.costo_pb(c,a[ok]))/np.std(np.log(j[ok]/a[ok])*1e4,ddof=1)
        for modo,signo in [("revierte",-1),("sigue",1)]:
            ev=z.am*z.noche*signo>0
            marca=m+"_"+modo
            marcas.append(pd.DataFrame(dict(sesion=g.index,pata=m+"_inventario",regla=marca,evento=ev.values,lado=np.sign(z.am.values))))
            for ini in [desde,"2020-01"]:
                n=int(ev[g.index>=int(ini.replace("-",""))*100+1].sum())
                q=encaje.proyectar_a5(n,ini,"2026-09")
                r=encaje.evaluar("intradia_prop",q["ops_mes"],q["ops_rep"],bruto_sd=sd)
                filas.append(dict(regla=marca,desde=ini,n=n,**q,bruto_sd=sd,estado=r["veredicto"]))
    tabla=pd.DataFrame(filas)
    tabla.to_csv(DIR/"CONTEO6.csv",index=False)
    pd.concat(marcas).query("lado == 1 or lado == -1").to_csv(DIR/"MARCAS6.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    print(tabla.round(3).to_string(index=False))


def medir():
    tabla=pd.read_csv(DIR/"CONTEO6.csv")
    x=pd.read_csv(DIR/"MARCAS6.csv.gz")
    exigir_desc(x.sesion)
    operaciones=[]
    pares={}
    filas=[]
    for nombre,g in x.groupby("regla"):
        m=nombre.split("_")[0]
        checks=tabla[tabla.regla==nombre]
        if len(checks)!=2 or not checks.estado.eq("ENCAJA").all():
            continue
        for r in checks.itertuples():
            n=g.loc[g.sesion>=int(r.desde.replace("-",""))*100+1,"evento"].sum()
            q=encaje.proyectar_a5(int(n),r.desde,"2026-09")
            if encaje.evaluar("intradia_prop",q["ops_mes"],q["ops_rep"],bruto_sd=r.bruto_sd)["veredicto"]!="ENCAJA":
                raise ValueError("Cambió el encaje")
        if m not in pares:
            pares[m]=pd.concat([y for reloj,_,y in preparar(m,pd.Index(g.sesion),continuo=False) if reloj=="am"])
        o=g.merge(pares[m],on=["sesion","lado"],validate="one_to_one")
        assert len(o)==len(g)
        operaciones.append(o)
        o=o.assign(fecha=o.sesion,bloque="DESC",clase=np.where(o.evento,"EVENTO","NADA"),
                   R=o.neto/o.riesgo,R_adv=o.estres/o.riesgo,bruto=o.bruto/o.riesgo,costo=o.costo/o.riesgo)
        t=regla_fija.medir(o,"EVENTO","DESC")
        meses=np.array([int(d.strftime("%Y%m")) for d in pd.date_range(INICIO[m],"2026-09-01",freq="MS")
                        if a5_bloque(d.strftime("%Y%m15"))=="DESC"])
        e=o[o.evento]
        v=regla_fija.mensual(e,meses)
        assert len(v)==checks.iloc[0].meses_desc
        filas.append(dict(regla=nombre,n=len(e),bruto=(e.neto+e.costo*e.riesgo).mean(),neto=e.neto.mean(),
                          adverso=e.estres.mean(),control=o[~o.evento].neto.mean(),R_mes=v.mean(),
                          t_mes=v.mean()/v.std(ddof=1)*np.sqrt(len(v)),positivos=(v>0).mean(),
                          p=stats.bootstrap_p_mensual(v),placebo=t["p_placebo"]))
    if filas:
        pd.concat(operaciones).to_csv(DIR/"OPERACIONES6.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        a=pd.DataFrame(filas)
        a["q"]=stats.bh_fdr(a.p.tolist())[1]
        a.round(6).to_csv(DIR/"RESULTADOS6.csv",index=False)
        print(a.round(4).to_string(index=False))


if __name__=="__main__":
    contar()
