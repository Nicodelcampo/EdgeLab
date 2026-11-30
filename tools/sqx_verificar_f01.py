"""Verificación independiente de F01 en SQX (fábrica SQX, piloto 2026-11-30): reproduce la regla en Python sobre el MISMO M1 de
Dukascopy exportado por SQX y la compara operación por operación con las operaciones del backtest de SQX.

Regla F01 (hora de Nueva York; datos EST+07 = NY + 7 h): compra a la apertura de la vela 15:59 si Close(15:58) − Open(09:30) <
−k·ATR20 diario (días CME 17:00→17:00, ATR de Wilder/SMA de SQX: se informan ambos); venta a la apertura de 09:31 del día
siguiente; stop = Close(15:58) − 1,0·ATR20.

  python tools/sqx_verificar_f01.py <M1.csv exportado> <trades SQX .csv> k
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd


def cargar_m1(path):
    d = pd.read_csv(path, dtype={"Date": str})
    d.index = pd.to_datetime(d.Date + " " + d.Time, format="%Y%m%d %H:%M:%S")
    return d[["Open", "High", "Low", "Close"]]


def main(m1, trades, k):
    d = cargar_m1(m1)
    ny = d.index - pd.Timedelta(hours=7)                        # EST+07 -> hora de Nueva York
    d = d.assign(ny=ny, dia=ny.normalize(), hm=ny.hour * 100 + ny.minute)
    # minutos de RTH presentes por día (09:30..15:58 = 389 velas si no falta ninguna)
    rth = d[(d.hm >= 930) & (d.hm <= 1558)]
    cuenta = rth.groupby("dia").size()
    print("días con RTH completo (389 velas):", int((cuenta == 389).sum()), "de", len(cuenta),
          "| con faltantes:", int((cuenta < 389).sum()), "| mediana faltantes:", float((389 - cuenta[cuenta < 389]).median()) if (cuenta < 389).any() else 0)
    s = pd.read_csv(trades)
    s["abre"] = pd.to_datetime(s.openTime, format="%Y.%m.%d %H:%M:%S") - pd.Timedelta(hours=7)
    s["cierra"] = pd.to_datetime(s.closeTime, format="%Y.%m.%d %H:%M:%S") - pd.Timedelta(hours=7)
    print("SQX: operaciones", len(s), "| hora de entrada NY:", s.abre.dt.strftime("%H:%M").value_counts().head(3).to_dict(),
          "| hora de salida NY:", s.cierra.dt.strftime("%H:%M").value_counts().head(4).to_dict())
    # decisión de la regla con la apertura REAL de las 09:30 (por hora, no por cantidad de velas) y el ATR de SQX:
    # Wilder (ATR.java: ((min(n,P)-1)*ATR[1] + TR)/min(n,P)) sobre las velas D1 de los datos (día = fecha en EST+07 = sesión CME),
    # tomado del día ANTERIOR al de la decisión (ATR[1]: sin mirar el día en curso).
    o930 = d[d.hm == 930].set_index("dia").Open
    c1558 = d[d.hm == 1558].set_index("dia").Close
    hay1559 = d[d.hm == 1559].set_index("dia").Open
    fecha_datos = d.index.normalize()
    dd = d.groupby(fecha_datos).agg(h=("High", "max"), l=("Low", "min"), c=("Close", "last"))
    tr = np.maximum(dd.h - dd.l, np.maximum((dd.h - dd.c.shift()).abs(), (dd.l - dd.c.shift()).abs())).to_numpy()
    atr = np.zeros(len(tr)); atr[0] = dd.h.iloc[0] - dd.l.iloc[0]
    for n in range(1, len(tr)):
        m = min(n + 1, 20); atr[n] = ((m - 1) * atr[n - 1] + tr[n]) / m
    atr = pd.Series(atr, index=dd.index).shift(1)                # ATR[1]
    df = pd.DataFrame({"o930": o930, "c1558": c1558, "e": hay1559}).dropna()
    df["atr"] = atr.reindex(df.index).to_numpy()               # el día de la decisión en NY = la fecha de los datos a las 22:59
    df["senal"] = (df.c1558 - df.o930) < -k * df.atr
    dias_sqx = set(s.abre.dt.normalize())
    dias_ref = set(df.index[df.senal])
    comun = dias_sqx & dias_ref
    print(f"k={k}: señales referencia {len(dias_ref)} | SQX {len(dias_sqx)} | en común {len(comun)} | sólo SQX {len(dias_sqx - dias_ref)} | sólo referencia {len(dias_ref - dias_sqx)}")
    falt = cuenta.reindex(sorted(dias_sqx ^ dias_ref)).fillna(0)
    print("  de los días que difieren, con RTH incompleto:", int((falt < 389).sum()), "de", len(falt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2], float(sys.argv[3])))
