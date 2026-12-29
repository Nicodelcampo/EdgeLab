"""Prueba de absorción en apertura y transmisión entre índices, exclusivamente DESC."""
import os
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
from evaluar import DIR, a5_bloque, costos, exigir_desc

MERCADOS = dict(YM="MYM", RTY="M2K", GC="MGC", **{"6E":"6E","6J":"6J","6B":"6B","ZB":"ZB","MBT":"MBT"})


def datos(m):
    src = ds.dataset(Path(os.environ["FLUJO_DIR"])/(m+"__60s.parquet"),format="parquet")
    meta = json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    contratos = {r["date"]: r["contract"] for r in meta["instruments"][m]["sessions"] if r["approved"]}
    fechas = list(contratos)
    fechas = [s for s in fechas if a5_bloque(s)=="DESC"]
    x = src.to_table(filter=ds.field("session_date").isin(fechas)).to_pandas()
    x = x[x.contract == x.session_date.map(contratos)].copy()
    x["sesion"] = x.session_date.str.replace("-","").astype(int)
    exigir_desc(x.sesion.unique())
    hora = pd.to_datetime(x.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York")
    x["minuto"] = hora.dt.hour*60+hora.dt.minute
    x = x[x.minuto.between(570,661)].sort_values(["sesion","minuto"])
    rows = []
    for s,d in x.groupby("sesion"):
        if d.contract.nunique()!=1 or d.minuto.duplicated().any():
            continue
        d = d.set_index("minuto")
        f = d.loc[570:599]
        if len(f)!=30 or not {601,661}.issubset(d.index) or f.volume.sum()<=0:
            continue
        v = f.signed_volume.sum()/f.volume.sum()
        a = d.open.at[601]
        b = d.open.at[661]
        rows.append(dict(sesion=s,delta=v,precio=np.sign(f.close.iloc[-1]-f.open.iloc[0]),
                         cambio=b-a,bajo=d.low.loc[601:660].min()-a,alto=d.high.loc[601:660].max()-a))
    return pd.DataFrame(rows,columns=["sesion","delta","precio","cambio","bajo","alto"]).set_index("sesion")


def comparar(m,x,regla,eventos,lado):
    c = MERCADOS[m]
    valor = costos.tick_value_usd(c)
    y = x.copy()
    y["lado"] = lado
    y["evento"] = eventos
    y = y[y.lado!=0].copy()
    y["bruto"] = y.lado*y.cambio*valor
    y["neto"] = y.bruto-costos.friccion_rt_usd(c)
    y["adverso"] = y.bruto-costos.friccion_rt_usd(c,"adverso")
    y["minimo"] = np.where(y.lado>0,y.bajo,-y.alto)*valor-costos.friccion_rt_usd(c)
    y["control"] = y.lado.map(y[~y.evento].groupby("lado").neto.mean())
    return y.assign(regla=regla,mercado=m,contrato=c).reset_index()


def main():
    D = {m:datos(m) for m in MERCADOS}
    partes = []
    for m,x in D.items():
        partes.append(comparar(m,x,"absorcion",x.precio*x.delta<0,x.precio))
    for m,l in (("YM","RTY"),("RTY","YM")):
        x = D[m].join(D[l].precio.rename("lider"),how="inner")
        x = x[x.lider*x.precio<0]
        partes.append(comparar(m,x,"relativo",x.lider*x.delta>0,x.lider))
    y = pd.concat(partes,ignore_index=True)
    orb = pd.read_csv(DIR/"OPERACIONES.csv.gz")
    y["sin_orb"] = ~y.sesion.isin(orb[orb.pata=="ORB_NQ"].sesion)
    y.to_csv(DIR/"FLUJO.csv",index=False)
    print(y[y.evento].groupby(["regla","mercado"]).agg(
        n=("neto","size"),bruto=("bruto","mean"),neto=("neto","mean"),
        adverso=("adverso","mean"),control=("control","mean"),libres=("sin_orb","sum")).round(2))


if __name__=="__main__":
    main()
