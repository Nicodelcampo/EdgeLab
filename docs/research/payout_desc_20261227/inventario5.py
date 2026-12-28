"""K68. Sólo operaciones DESC guardadas, sin variar ejecución ni incluir empalmes."""
import csv
import os
import numpy as np
import pandas as pd
from evaluar import DIR, mcal, exigir_desc, calendario, base_causal, a5_bloque
from complementos import apertura, aporte
from fuentes import leer, bh_fdr
from cesta4 import medir_cesta

FILTROS=["miedo","volumen","recorrido","macro","barrido"]


def vispera(dias):
    fechas=mcal.get_calendar("NYSE").valid_days("2006-01-01","2026-09-30")
    todas=pd.Index(fechas.strftime("%Y%m%d").astype(int))
    prev=pd.Series(todas,index=todas).shift().reindex(dias)
    permitidas={int(s) for s in prev.dropna() if a5_bloque(int(s))=="DESC"}
    valores={}
    with open(os.environ["VIX_CSV"],encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            mes,dia,anio=fila["DATE"].split("/")
            s=int(anio)*10000+int(mes)*100+int(dia)
            if s in permitidas:
                valores[s]=float(fila["CLOSE"])
    exigir_desc(valores)
    return prev.map(valores)


def volumen(m,dias):
    b=leer(m,2006,volumen=True)
    i=b.index.get_indexer(pd.to_datetime(dias.astype(str))+pd.Timedelta(minutes=570))
    assert (i>=0).all() and (b.index[i+30]-b.index[i]==pd.Timedelta(minutes=30)).all()
    v=b.volume.to_numpy()[i[:,None]+np.arange(30)]
    return pd.Series(v[:,15:].sum(1)>v[:,:15].sum(1),index=dias).where(np.isfinite(v).all(1))


def indicadores(x):
    dias=pd.Index(sorted(x.sesion.unique()),name="sesion")
    nq,zn,eur=[apertura(m,dias) for m in ("NQ","ZN","6E")]
    v=vispera(dias)
    partes=[]
    for pata,g in x.groupby("pata"):
        m=pata.split("_")[0]
        y=g.set_index("sesion").sort_index()
        d=y.index
        z=apertura(m,d)
        assert (z.noche*y.lado<0).all() and (z.am*y.lado>0).all()
        y["vix_previo"]=v
        y["miedo"]=(v>22).where(v.notna())
        y["volumen"]=volumen(m,d)
        y["recorrido"]=z.am.abs()*(1+z.noche)>=.5*z.noche.abs()
        bono=zn.am.reindex(d)*(1 if m=="GC" else -1)
        fx=eur.am.reindex(d)
        y["macro"]=((bono*y.lado>0)&(fx*y.lado>0)).where((bono+fx).notna())
        y["barrido"]=((nq.arriba.eq(True)|nq.abajo.eq(True))&nq.dentro.eq(True)).where(nq.am.notna())
        votos=y[FILTROS].astype(float).sum(axis=1,min_count=5)
        y["consenso"]=(votos>=3).where(votos.notna())
        partes.append(y.reset_index())
    return pd.concat(partes,ignore_index=True)


def contraste(x,f,estratos=()):
    a=x[x[f].notna()]
    e=a[a[f].eq(True)]
    rng=np.random.default_rng(518)
    sim=np.zeros(10000)
    for _,g in a.groupby(["pata","anio","lado",*estratos]):
        k=int(g[f].sum())
        if k:
            j=np.argsort(rng.random((len(sim),len(g))),axis=1)[:,:k]
            sim+=g.neto.to_numpy()[j].sum(axis=1)
    n=len(e)
    ant=e[e.anio<2020].neto
    rec=e[e.anio>=2020].neto
    return dict(pata=x.pata.iloc[0],filtro=f,disponibles=len(a),n=n,recientes=len(rec),
        bruto=e.bruto.mean(),neto=e.neto.mean(),control=sim.mean()/max(n,1),
        p=(1+(sim>=e.neto.sum()-1e-7).sum())/(len(sim)+1),antes=ant.mean(),
        reciente=rec.mean(),adverso=e.estres.mean(),demora=e.demora.mean(),
        sin5=e.neto.sort_values().iloc[:-5].mean(),cantidad=n>=60 and min(len(ant),len(rec))>=15)


def main():
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    x=pd.read_csv(DIR/"HUECOS_OPS.csv.gz")
    exigir_desc(x.sesion)
    exigir_desc(b.sesion)
    x=indicadores(x[x.evento & x.pata.isin(["GC_inventario","RTY_inventario"])])
    x.to_csv(DIR/"SENALES5.csv",index=False)
    filtros=FILTROS+["consenso"]
    r=pd.DataFrame([contraste(g,f) for _,g in x.groupby("pata") for f in filtros])
    r["q"]=bh_fdr(r.p.tolist())[1]
    r["pasa"]=r.cantidad & (r.q<=.10) & (r[["antes","reciente","adverso","demora","sin5"]]>0).all(axis=1)
    r.round(6).to_csv(DIR/"FILTROS5.csv",index=False)
    print(r.round(2).to_string(index=False),flush=True)
    dias=calendario()
    tablas=[]
    for f in ["original"]+filtros:
        g=x if f=="original" else x[x[f].eq(True)]
        a=g.groupby("sesion",as_index=False).neto.sum().assign(evento=True)
        info=aporte(a,b.groupby("sesion").neto.sum(),dias)
        if info["dias_rojos"]<15:
            info["diversifica"]=False
        for fila in medir_cesta(g,b,dias,f):
            tablas.append({**fila,**info})
    pd.DataFrame(tablas).round(6).to_csv(DIR/"CUENTAS5.csv",index=False)


if __name__=="__main__":
    main()
