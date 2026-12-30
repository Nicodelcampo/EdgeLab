"""Spread y deslizamiento alrededor de las noticias, sin mirar ganancias. Uso: noticias_libro.py ES NQ GC …   (ES y NQ con ticks; el resto con la última punta del minuto)

K68: excluye — sesiones con contrato único; las del cambio de contrato no son usables."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import noticias
from edgelab.holdout import a5_bloque
from edgelab.sdk import ticks as TK
from edgelab.sdk.tanda import exigir_subido

ACA = Path(__file__).resolve().parent; RAIZ = ACA.parents[2]; HORAS = {"08:30": 510, "10:00": 600, "14:00": 840}; ANTES, DESPUES = 10, 30; DEMORA = 500_000_000


def de_ticks(sym):
    q = []
    for ses, X, _ in TK.leer(sym):
        cero = pd.Timestamp(str(ses), tz="America/New_York").value; ok = np.isfinite(X["b"]); t = X["t"][ok]; b, a = X["b"][ok], X["a"][ok]
        for h, m0 in HORAS.items():
            for d in range(-ANTES, DESPUES + 1):
                g = cero + (m0 + d) * 60 * 10**9 + np.arange(0, 60, 5) * 10**9; i, j = np.searchsorted(t, g, "right") - 1, np.searchsorted(t, g + DEMORA, "right") - 1; v = (i >= 0) & (g - t[np.maximum(i, 0)] < 30 * 10**9)
                if v.any(): i, j = i[v], j[v]; q.append((ses, h, d, float((a[i] - b[i]).mean()), float((np.abs(a[j] - a[i]) + np.abs(b[j] - b[i])).mean() / 2)))
    return pd.DataFrame(q, columns=["ses", "hora", "min", "spread", "desliza"])


def de_minutos(sym):
    d = pd.read_parquet(RAIZ / f"data/flujo_60s/{sym}__60s.parquet"); d["ses"] = d.session_date.astype(str).str.replace("-", "").astype(int); d = d[[a5_bloque(int(x)) == "DESC" for x in d.ses]]; t = pd.to_datetime(d.bucket_utc_ns, utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute; s = d.ask_ticks - d.bid_ticks; q = []
    for h, m0 in HORAS.items(): k = (m - m0).between(-ANTES, DESPUES) & (s > 0) & (s < 200); q.append(pd.DataFrame(dict(ses=d.ses[k], hora=h, min=(m - m0)[k], spread=s[k], desliza=np.nan)))
    return pd.concat(q)


def uno(sym):
    D = de_ticks(sym) if sym in ("ES", "NQ") else de_minutos(sym); N = noticias.cargar(); t = N.ts_utc.dt.tz_convert("America/New_York"); N = N.assign(ses=t.dt.strftime("%Y%m%d").astype(int), hora=t.dt.strftime("%H:%M")); con = {h: set(N.ses[N.hora == h]) for h in HORAS}; q = []
    for h, g in D.groupby("hora"):
        hay = g.ses.isin(con[h]); g = g.assign(tramo=pd.cut(g["min"], [-11, -6, -2, -1, 0, 1, 2, 5, 15, 30], labels=["-10 a -6", "-5 a -2", "-1", "0", "1", "2", "3 a 5", "6 a 15", "16 a 30"]))
        for tr, z in g.groupby("tramo", observed=True): e, n = z[hay[z.index]] if z.index.is_unique else z[z.ses.isin(con[h])], z[~z.ses.isin(con[h])]; q.append(dict(mercado=sym, hora=h, tramo=str(tr), dias_con=e.ses.nunique(), dias_sin=n.ses.nunique(), spread_con=e.spread.mean(), spread_sin=n.spread.mean(), desliza_con=e.desliza.mean(), desliza_sin=n.desliza.mean()))
    return q


def main():
    exigir_subido(ACA)
    with ProcessPoolExecutor(2) as ex: T = pd.DataFrame([r for q in ex.map(uno, sys.argv[1:]) for r in q])
    T["veces"] = T.spread_con / T.spread_sin; T.round(3).to_csv(ACA / "noticias_libro.csv", index=False, lineterminator="\n"); print(T.round(2).to_string(index=False))


if __name__ == "__main__": main()
