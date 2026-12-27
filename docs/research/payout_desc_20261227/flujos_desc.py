"""Tres reglas previas de #242, adaptadas a un historial exclusivamente DESC."""
import numpy as np
import pandas as pd
from evaluar import DIR, costos
from barras import leer
from edgelab.metasimu.roll_nt8 import CALENDARIO
from edgelab.sdk.calendario_japon import dias_de_pago


def elegible(s,m):
    meses,(a,b) = CALENDARIO[m]
    return not (s//100%100 in meses and a <= s%100 <= b)


def medir(m,contrato):
    x = leer(m,2008)
    pago = dias_de_pago(2008,2026)
    costo = costos.friccion_rt_usd(contrato)
    mult = costos.tick_value_usd(contrato)/costos.tick_size(contrato)
    g = x.groupby("ses").agg(hi=("high","max"),lo=("low","min"))
    fechas = pd.to_datetime(g.index.astype(str))
    seg = (fechas.to_series().diff().dt.days > 5).cumsum().values
    atr = (g.hi-g.lo).groupby(seg).transform(lambda z:z.shift(1).rolling(20).mean())
    rows = []
    for s,d in x.groupby("ses"):
        if not elegible(s,m) or not (atr[s]>0):
            continue
        fecha = pd.Timestamp(str(s))
        if fecha.weekday()>=5:
            continue
        if m=="6J":
            t = (fecha+pd.Timedelta(hours=9,minutes=55)).tz_localize("Asia/Tokyo").tz_convert("America/New_York").tz_localize(None)
            side = 1
        else:
            ref = fecha-pd.Timedelta(hours=5,minutes=55)
            if ref not in d.index:
                continue
            dev = d.close.loc[ref+pd.Timedelta(minutes=1):fecha-pd.Timedelta(hours=4)]-d.close.at[ref]
            hit = dev[dev.abs()>=.30*atr[s]]
            if hit.empty:
                continue
            t = hit.index[0]+pd.Timedelta(minutes=1)
            side = -np.sign(hit.iloc[0])
        e = fecha+pd.Timedelta(hours=2)
        if t not in d.index or e not in d.index:
            continue
        camino = d.loc[t:e].iloc[:-1]
        px = d.open.at[t]
        bruto = side*(d.open.at[e]-px)*mult
        mae = (camino.low.min()-px if side>0 else px-camino.high.max())*mult
        rows.append(dict(sesion=s,contrato=contrato,entrada=t,salida=e,lado=side,
                         evento=m!="6J" or s in pago, bruto=bruto,costo=costo,neto=bruto-costo,
                         minimo=min(mae,bruto,0)-costo))
    return pd.DataFrame(rows)


def main():
    data = pd.concat([medir(m,c) for m,c in [("GC","MGC"),("SI","SIL"),("6J","6J")]])
    data.to_csv(DIR/"NOCTURNAS.csv",index=False)
    for c,x in data.groupby("contrato"):
        e = x[x.evento]
        print(c, len(e), e.bruto.mean(), e.neto.mean(), e.minimo.min(),e.groupby(e.sesion>=20200101).neto.mean().to_dict())
        print("control",x[~x.evento].neto.mean() if c=="6J" else (-e.bruto-e.costo).mean())


if __name__ == "__main__":
    main()
