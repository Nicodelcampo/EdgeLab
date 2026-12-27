"""Cuatro hipótesis fijas por mercado. Sólo DISCOVERY. No se generan órdenes."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
from evaluar import DIR, costos, exigir_desc
from barras import leer
from flujos_desc import elegible

PARES = (("NQ","ES"),("YM","RTY"),("NG","CL"),("GC","SI"),("6E","6B"),
         ("ZN","ZB"),("NKD","6J"),("EMD","HG"))
HERMANO = {m:h for a,b in PARES for m,h in ((a,b),(b,a))}
MICRO = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", CL="MCL", GC="MGC", SI="SIL", HG="MHG")


def salida(o,h,l,lado,r,tick,valor):
    """Primer toque. Un hueco cruza al precio de apertura; salida horaria al open final."""
    px = o[0]
    sl = px - lado*r*tick
    hits = np.flatnonzero(l[:-1]<=sl if lado==1 else h[:-1]>=sl)
    j = int(hits[0]) if hits.size else len(o)-1
    mov = lado*(o[j]-px)
    if hits.size:
        mov = min(-r*tick,mov)
    peor = min(0.,mov)
    if j:
        peor = min(peor,l[:j].min()-px if lado==1 else px-h[:j].max())
    return mov*valor/tick,peor*valor/tick,j


def preparar(m):
    c = MICRO.get(m,m)
    tick, valor = costos.tick_size(c), costos.tick_value_usd(c)
    fee, adv = (costos.friccion_rt_usd(c,k) for k in ("base","adverso"))
    r = int((240-fee)/valor)
    assert r>=1
    b = leer(m,2006)
    minutos = b.index.hour*60+b.index.minute
    b = b.loc[(minutos>=510)&(minutos<=861)].copy()
    b["min"] = b.index.hour*60+b.index.minute
    rows=[]
    for s,d in b.groupby("ses",sort=True):
        if not elegible(s,m):continue
        t=d["min"].to_numpy()
        if not np.isin([510,600,660,666,861],t).all():continue
        o,h,l=d.open.to_numpy(),d.high.to_numpy(),d.low.to_numpy()
        mid,end,i=t.searchsorted([600,660,666])
        if end<120 or not np.isfinite(o).all():continue
        hi,lo=h[:end].max(),l[:end].min()
        if hi<=lo:continue
        row=dict(sesion=s,mercado=m,contrato=c,prim=o[mid]-o[0],seg=o[end]-o[mid],
                 cambio=o[end]-o[0],pos=(o[end]-lo)/(hi-lo),entrada=o[i],costo=fee,
                 adverso=adv,riesgo=r*valor+fee)
        for lado in (1,-1):
            g,low,j=salida(o[i:],h[i:],l[i:],lado,r,tick,valor)
            row[f"g{lado}"],row[f"lo{lado}"],row[f"fin{lado}"]=g,low,t[i+j]
        rows.append(row)
    return pd.DataFrame(rows).set_index("sesion").sort_index()


def reglas(x):
    a,b=x.prim,x.seg
    s=np.sign(x.cambio)
    giro=(a*b<0)&(b.abs()>=.5*a.abs())
    fechas=pd.to_datetime(x.index.astype(str))
    fin=(fechas+pd.offsets.BDay(2)).month!=fechas.month
    return {"continuidad":(s,((x.pos>=.8)&(s>0))|((x.pos<=.2)&(s<0))),
            "inventario":(np.sign(b),giro),
            "relativa":(np.sign(x.par),giro&(x.par*a>0)),
            "fin_mes":(-s,fin)}


def main():
    datos={}
    for m in HERMANO:
        datos[m]=preparar(m)
        print(m,len(datos[m]),flush=True)
    out=[]
    for m,x in datos.items():
        x=x.join(datos[HERMANO[m]].cambio.rename("par"))
        for regla,(lado,evento) in reglas(x).items():
            z=x.assign(lado=lado,evento=evento).dropna(subset=["lado"])
            z=z[z.lado!=0].copy()
            for col,pref in [("bruto","g"),("minimo","lo"),("fin","fin")]:
                z[col]=np.where(z.lado>0,z[pref+"1"],z[pref+"-1"])
            z["minimo"]-=z.costo
            z["neto"]=z.bruto-z.costo
            z["estres"]=z.bruto-z.adverso
            z["anio"]=z.index//10000
            ctl=z[~z.evento].groupby(["anio","lado"]).neto.mean()
            z=z[z.evento].join(ctl.rename("control"),on=["anio","lado"])
            out.append(z.assign(pata=m+"_"+regla).reset_index())
    y=pd.concat(out,ignore_index=True)
    exigir_desc(y.sesion)
    y.to_csv(DIR/"M1_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    rows=[]
    for nombre,g in y.groupby("pata"):
        n=g.neto
        a=n[g.anio<2020];b=n[g.anio>=2020]
        rows.append(dict(pata=nombre,N=len(n),bruto=g.bruto.mean(),neto=n.mean(),estres=g.estres.mean(),
            antes=a.mean(),reciente=b.mean(),n_reciente=len(b),control=g.control.mean(),
            cobertura=g.control.notna().mean(),sin5=n.sort_values().iloc[:-5].mean(),
            t=n.mean()/n.std()*np.sqrt(len(n)),pasa=bool(len(n)>=60 and min(len(a),len(b))>=15 and
            min(g.estres.mean(),a.mean(),b.mean(),(n-g.control).mean())>0 and g.control.notna().mean()>=.90)))
    q=pd.DataFrame(rows).sort_values("t",ascending=False)
    q.round(4).to_csv(DIR/"M1.csv",index=False)
    print(q.head(6).round(2).to_string(),q.pasa.sum())


if __name__=="__main__":
    main()
