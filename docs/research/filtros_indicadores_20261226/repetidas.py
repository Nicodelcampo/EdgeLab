"""Paso 4: la pista de las noches sin contar dos veces la misma noche, y estrategia por estrategia. Uso: repetidas.py <carpeta del paso 1>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import filtros as FI

MIRAR = ["PIVOTES_M15:cuantas_adelante", "PIVOTES_M15:libre", "PIVOTES_M60:libre", "IGUALES_M5:libre", "PERFIL:poc_de_ayer", "PERFIL:falta_al_borde_del_area", "PRECIO:impulso_180", "PRECIO:vwap", "PRECIO:lugar_en_el_rango"]
c = Path(sys.argv[1]); s = sorted(f.stem[2:] for f in c.glob("T_*.parquet")); T, X = (pd.concat([pd.read_parquet(c / f"{p}_{q}.parquet") for q in s], ignore_index=True) for p in "TX"); pd.set_option("display.width", 220, "display.max_columns", 30)


def t_de(t, x, gr, quitar=None):
    y = t.bruto.clip(-2, 2); y = (y - y.groupby(gr).transform("mean")).to_numpy(); P = FI.puestos(x, gr)
    if quitar is not None: Z = np.c_[quitar, quitar ** 2]; y = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    return (*FI.examinar(P, y, t.ses.to_numpy(), 100), P)


for fam in ("noche o varios días", "reversión"):
    m = (T.tipo == "auditada") & (T.familia == fam); t, x = T[m], X.loc[m, MIRAR]; g = t.regla + t.mercado; filas = {"todas": t_de(t, x, g)[0]}; u = t.sort_values(["m_ent"]).drop_duplicates(["ses", "mercado", "lado"]).index; print("\n", fam, len(t), "operaciones;", len(u), "sin repetir;", t.lado.eq(1).mean().round(3), "compras")
    a, n, _ = t_de(t.loc[u], x.loc[u], t.mercado[u]); filas["sin repetir"] = a; print("límite del azar sin repetir", np.quantile(n, 0.95).round(2)); d = t.loc[u].groupby("ses"); q = t.loc[u].assign(**{k: x.loc[u, k] for k in MIRAR}); un = q.groupby("ses").agg({**{k: "mean" for k in MIRAR}, "bruto": "mean"}).reset_index(); a, n, _ = t_de(un, un[MIRAR], pd.Series("x", un.index)); filas["un dato por noche"] = a
    P = FI.puestos(x[["PRECIO:lugar_en_el_rango", "PRECIO:impulso_180"]].loc[u], t.mercado[u]).astype(float); filas["sin repetir, quitando rango e impulso"] = t_de(t.loc[u], x.loc[u], t.mercado[u], P)[0]
    for r, h in t.groupby("regla"):
        if len(h) >= 60: filas[r] = t_de(h, x.loc[h.index], h.mercado)[0]
    print(pd.DataFrame(filas, index=MIRAR).T.round(2).to_string())
