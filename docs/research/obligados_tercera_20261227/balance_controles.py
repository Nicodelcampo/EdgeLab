"""Controles del día posterior al balance en las dos rupturas del Nasdaq (DESC 2018+): días vecinos, temporada de balances, sin los mejores días, por época y por lado. Uso: balance_controles.py → BALANCE_CONTROLES.csv

K68: excluye — lo mismo que reglas.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR))
import balance_y_ruptura as BR  # noqa: E402
from reglas import BAL, F, S  # noqa: E402


def _m(k):
    M = S.cargar_con_pasado("NQ", ("DESC",)); o = F.operar(M, dict(BR.E[k], id=k, mercados=["NQ"], costo="hora")); o = o[(o.clase == "EVENTO") & (o.fecha >= 20180101)]; b = np.isin(M.ses, list(BAL)); i = np.flatnonzero(b); n = np.arange(len(b))
    j = np.searchsorted(i, n, side="left"); prev = np.where(j > 0, n - i[np.maximum(j - 1, 0)], 999)                      # sesiones desde el último balance ya presentado
    prox = np.where(j < len(i), i[np.minimum(j, len(i) - 1)] - n, 999); d = o.groupby("fecha").agg(R=("R", "sum"), lado=("lado", "first")).reset_index(); q = np.searchsorted(M.ses, d.fecha); return d.assign(regla=k, desde=prev[q], falta=prox[q])


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: D = pd.concat(ex.map(_m, ["ORB_NQ", "RUPTURA_PREVIA"]))
    f = []
    for k, d in D.groupby("regla"):
        e = d[d.desde == 1]; r = d[d.desde != 1]; y = lambda q, a, b: q[(q.fecha // 10000 >= a) & (q.fecha // 10000 <= b)]; g = lambda n, q: f.append(dict(regla=k, caso=n, dias=len(q), neto=q.R.mean(), t=q.R.mean() / q.R.std(ddof=1) * len(q) ** .5 if len(q) > 2 else np.nan))
        g("día posterior", e); g("sin sus 3 mejores", e.nlargest(len(e), "R").iloc[3:]); g("los demás días", r); g("víspera o mismo día", r[r.falta <= 1]); g("dos o tres días después", r[r.desde.isin([2, 3])]); g("resto de la temporada (cuatro a diez)", r[r.desde.between(4, 10)]); g("lejos de balances", r[(r.desde > 10) & (r.falta > 3)])
        for a, b in ((2018, 2020), (2021, 2023), (2024, 2026)): g(f"día posterior {a}-{b}", y(e, a, b)); g(f"los demás {a}-{b}", y(r, a, b))
        g("día posterior, compras", e[e.lado > 0]); g("día posterior, ventas", e[e.lado < 0])
    T = pd.DataFrame(f).round(3); T.to_csv(DIR / "BALANCE_CONTROLES.csv", index=False, lineterminator="\n"); print(T.to_string())
