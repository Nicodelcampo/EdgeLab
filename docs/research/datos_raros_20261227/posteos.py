"""Revisión del hallazgo de MINUTOS.csv: posteos de Trump y seguimiento hasta el cierre en índices, con la palabra «dow» corregida, una operación por día y fechas corridas como control.
Uso: posteos.py carpeta_descargas pres.parquet → POSTEOS.csv

K68: excluye — entrada y salida en la misma sesión; empalme, siguiente y tras hueco afuera."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import minutos as MI  # noqa: E402
import series as SR  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

GRUPO = {"como_se_midio": r"stock market|dow|nasdaq|s&p|stocks", "bolsa_bien": r"stock market|\bdow\b|nasdaq|s&p|\bstocks\b", "solo_down": r"down", "todos": r""}


def _mercado(a):
    sym, H = a; M, ok, C, u, co = MI._base(sym); lim = np.flatnonzero(ok & (M.ses >= 20170120)); lim = lim[(M.ses[lim] < 20210109) | (M.ses[lim] >= 20220214)]; pos = {int(s): k for k, s in enumerate(M.ses[lim])}; rng = np.random.default_rng(1); out = []

    def ops(k, m, vent, corte, sal):
        """Primera operación del día: el movimiento de `vent` minutos supera `corte`; entra al minuto siguiente y sale en `sal`."""
        i = lim[k]; j = m - S.M0; e = C[i, j + vent]; mov = (e - C[i, j - 1]) / u[i]; fin = 955 - S.M0 if sal == 0 else j + vent + sal; r = np.sign(mov) * (C[i, fin] - e) / u[i]; q = np.isfinite(r) & (np.abs(mov) >= corte) & (mov != 0) & (np.asarray(fin) > j + vent + 15); d = pd.DataFrame(dict(k=k[q], m=m[q], r=r[q], c=(co / u[i])[q])).sort_values(["k", "m"]).drop_duplicates("k"); return d
    for g, h in H.items():
        q = np.array([int(f) in pos for f in h[:, 0]]) & (h[:, 1] > S.M0 + 5) & (h[:, 1] < 920); k = np.array([pos[int(f)] for f in h[q, 0]]); m = h[q, 1]
        for vent in (3, 5, 10):
            for corte in (0., .03, .05, .1):
                for sal in (60, 0):
                    o = ops(k, m, vent, corte, sal)
                    if len(o) < 25: continue
                    nul = np.array([ops((k + s) % len(lim), m, vent, corte, sal).r.mean() for s in rng.integers(5, len(lim) - 5, 200)]); y = M.ses[lim[o.k]] // 10000
                    out.append(dict(grupo=g, mercado=sym, ventana=vent, corte=corte, salida=sal or "15:55", dias=len(o), bruto=o.r.mean(), costo=o.c.mean(), neto=(o.r - o.c).mean(), t=o.r.mean() / o.r.std() * len(o) ** .5, control=nul.mean(), p=(1 + (nul >= o.r.mean()).sum()) / 201, par=o.r[y % 2 == 0].mean(), impar=o.r[y % 2 == 1].mean(), hasta_2021=o.r[y < 2022].mean(), desde_2022=o.r[y >= 2022].mean(), sin_3_mejores=np.sort(o.r)[:-3].mean()))
    return out


if __name__ == "__main__":
    p = SR.posteos(); SR.PALABRAS = GRUPO; H = {k.removeprefix("trump_"): v for k, v in MI.hechos(sys.argv[2]).items() if k.removeprefix("trump_") in GRUPO}; print({k: len(v) for k, v in H.items()})
    with ProcessPoolExecutor(4) as ex: T = pd.DataFrame(sum(ex.map(_mercado, [(s, H) for s in ("NQ", "ES", "YM", "RTY")]), []))
    T.round(3).to_csv(DIR / "POSTEOS.csv", index=False, lineterminator="\n"); print(T[(T.ventana == 5) & T.corte.isin([0, .05, .1])].round(3).to_string()); print(T.groupby(["grupo", "salida"], sort=False)[["neto", "p"]].agg(["mean", "min", "max"]).round(3).to_string())
