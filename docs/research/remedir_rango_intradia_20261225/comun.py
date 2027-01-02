"""Rango por tramo y tabla común. Sólo DESC."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]; AQUI = Path(__file__).resolve().parent; TMP = Path(os.environ["S"]); sys.path.insert(0, str(R.parents[1]))
from edgelab.holdout import a5_bloque  # noqa: E402


def tramo(ses):
    """Número de tramo: empieza otro si pasaron más de 5 días."""
    return (pd.Series(pd.to_datetime(np.asarray(ses).astype(str))).diff() > pd.Timedelta(days=5)).cumsum().to_numpy()


def media(x, g, n=20, minimo=15): return pd.Series(np.asarray(x, float)).groupby(g).transform(lambda y: y.rolling(n, min_periods=minimo).mean().shift(1)).to_numpy()


def t(v): v = np.asarray(v, float); return v.mean() / v.std(ddof=1) * len(v) ** .5 if len(v) > 10 else np.nan


def fila(nombre, version, d):
    """d: f, g (bruto ATR), c (costo ATR), esc (precio de entonces / precio de hoy)."""
    d = d.dropna(subset=["g", "c"]); assert all(a5_bloque(int(x)) == "DESC" for x in d.f.unique()); n = (d.g - d.c); dia = n.groupby(d.f).sum(); a = d.f // 10000; hoy = d.g - d.c * d.esc; m = lambda k, x=n: round(float(x[k].mean()), 4)
    mes = n.groupby(d.f // 100).sum(); anio = n.groupby(a).sum(); quita = dia.nlargest(10).index
    return dict(regla=nombre, version=version, ops=len(d), dias=len(dia), bruto=round(d.g.mean(), 4), neto=round(n.mean(), 4), t_dia=round(t(dia), 2), t_dia_media=round(t(n.groupby(d.f).mean()), 2), t_mes_activo=round(t(mes), 2), pares=m(a % 2 == 0), impares=m(a % 2 == 1), desde2019=m(a >= 2019), t2019=round(t(dia[dia.index > 20190000]), 2),
                sin10=m(~d.f.isin(quita)), hoy=m(a > 0, hoy), hoy_sin_2025_26=m(a < 2025, hoy), t_hoy_sin_2025_26=round(t(hoy[a < 2025].groupby(d.f[a < 2025]).sum()), 2), mitad_bruto_menos_costo_hoy=round(float((d.g / 2 - d.c * d.esc).mean()), 4), anios=f"{(anio > 0).sum()}/{len(anio)}")
